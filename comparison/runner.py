from __future__ import annotations

import csv
import glob
import json
import platform
import sys
from dataclasses import replace
from datetime import datetime
from importlib import import_module, metadata
from pathlib import Path
from typing import Any, Mapping

import yaml

from comparison.mappers import CORE_ROW_FIELDS, NORMALIZED_STATUSES, SCHEMA_VERSION, map_project_result, normalize_status


REPO_ROOT = Path(__file__).resolve().parents[1]
REUSABLE_RESULT_STATUSES = {"completed", "converged"}
UNIFIED_COMPARISON_METRIC_NAME = "project_primary_metric"
DEFAULT_ENVIRONMENT_NAME = "uv-py312"
SUPPORTED_TRACK_FIELDS = frozenset(
    {
        "track",
        "benchmark_name",
        "benchmark_family",
        "track_group",
        "paper_role",
        "maturity_level",
        "environment_name",
        "benchmark",
        "description",
        "entries",
        "output",
    }
)
SUPPORTED_ENTRY_FIELDS = frozenset({"project", "report_glob", "report_paths", "row_metadata", "include_aggregate_reports"})


def run_track_config(track_config_path: str | Path, *, resume: bool = False) -> dict[str, object]:
    config_path = _resolve_repo_path(track_config_path)
    raw_config = _load_yaml_mapping(config_path)
    _validate_track_config_shape(config_path=config_path, raw_config=raw_config)
    track_name = str(raw_config["track"])
    benchmark_name = raw_config.get("benchmark_name")
    benchmark_family = raw_config.get("benchmark_family")
    track_group = raw_config.get("track_group")
    paper_role = raw_config.get("paper_role")
    maturity_level = raw_config.get("maturity_level")
    environment_name = str(raw_config.get("environment_name", DEFAULT_ENVIRONMENT_NAME))
    entries = list(raw_config.get("entries") or [])
    if not entries:
        raise ValueError("comparison track must provide a non-empty entries list")

    output_mapping = dict(raw_config.get("output") or {})
    output_root = _resolve_repo_path(output_mapping.get("output_root", "comparison/outputs"))
    json_path = output_root / str(output_mapping.get("json_name", f"{track_name}_track.json"))
    csv_path = output_root / str(output_mapping.get("csv_name", f"{track_name}_track.csv"))
    summary_json_path = (
        output_root / str(output_mapping["summary_json_name"])
        if output_mapping.get("summary_json_name") is not None
        else None
    )
    summary_csv_path = (
        output_root / str(output_mapping["summary_csv_name"])
        if output_mapping.get("summary_csv_name") is not None
        else None
    )
    manifest_json_path = output_root / str(output_mapping.get("manifest_json_name", f"{track_name}_manifest.json"))

    rows: list[dict[str, object]] = []
    manifest_rows: list[dict[str, object]] = []
    for entry in entries:
        if not isinstance(entry, Mapping):
            raise TypeError("comparison entry must be a mapping")
        _validate_entry_shape(config_path=config_path, entry=entry)
        project = str(entry["project"])
        report_mappings = _load_project_reports(entry=entry)
        if not report_mappings:
            raise FileNotFoundError(f"comparison entry produced no report files for project={project}")
        row_metadata = _mapping_or_empty(entry.get("row_metadata"))
        for report_path, report_payload in report_mappings:
            report_rows = report_payload.get("benchmark_rows")
            if not isinstance(report_rows, list) or not report_rows:
                raise ValueError(f"benchmark report missing non-empty benchmark_rows: {report_path}")
            entry_rows: list[dict[str, object]] = []
            for report_row in report_rows:
                if not isinstance(report_row, Mapping):
                    raise TypeError(f"benchmark row must be a mapping: {report_path}")
                normalized_row = dict(report_row)
                normalized_row["track"] = track_name
                normalized_row["project"] = project
                normalized_row["benchmark_name"] = None if benchmark_name is None else str(benchmark_name)
                normalized_row["benchmark_family"] = None if benchmark_family is None else str(benchmark_family)
                normalized_row["environment_name"] = environment_name
                normalized_row["track_group"] = None if track_group is None else str(track_group)
                normalized_row["paper_role"] = None if paper_role is None else str(paper_role)
                normalized_row["maturity_level"] = None if maturity_level is None else str(maturity_level)
                normalized_row["report_path"] = str(report_path)
                if row_metadata:
                    normalized_row.update(row_metadata)
                _annotate_metric_metadata(normalized_row)
                entry_rows.append(normalized_row)
            _validate_core_rows(track_name=track_name, project=project, rows=entry_rows)
            rows.extend(entry_rows)
            manifest_rows.append(
                {
                    "project": project,
                    "report_path": str(report_path),
                    "report_kind": report_payload.get("report_kind"),
                    "is_aggregate": bool(report_payload.get("is_aggregate", False)),
                    "run_name": str(report_payload.get("run_name", "")),
                    "status": _summarize_manifest_status(entry_rows=entry_rows, cache_hit=False),
                    "row_count": len(entry_rows),
                }
            )

    aggregates = _build_track_aggregates(track_name=track_name, rows=rows)

    payload = {
        "schema_version": SCHEMA_VERSION,
        "track": track_name,
        "benchmark_name": benchmark_name,
        "benchmark_family": benchmark_family,
        "track_group": track_group,
        "paper_role": paper_role,
        "maturity_level": maturity_level,
        "description": raw_config.get("description"),
        "benchmark": raw_config.get("benchmark"),
        "environment_name": environment_name,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "environment": collect_environment_metadata(),
        "resume_enabled": False,
        "rows": rows,
        "aggregates": aggregates,
    }
    _write_json(json_path, payload)
    _write_csv(csv_path, rows)
    _write_json(
        manifest_json_path,
        {
            "schema_version": SCHEMA_VERSION,
            "track": track_name,
            "generated_at": payload["generated_at"],
            "resume_enabled": False,
            "entries": manifest_rows,
        },
    )
    payload["json_path"] = str(json_path)
    payload["csv_path"] = str(csv_path)
    payload["manifest_json_path"] = str(manifest_json_path)
    if summary_json_path is not None and summary_csv_path is not None and aggregates is not None:
        summary_payload = {
            "schema_version": SCHEMA_VERSION,
            "track": track_name,
            "generated_at": payload["generated_at"],
            "benchmark": payload["benchmark"],
            "aggregates": aggregates,
        }
        _write_json(summary_json_path, summary_payload)
        _write_csv(summary_csv_path, _flatten_aggregate_rows(aggregates))
        payload["summary_json_path"] = str(summary_json_path)
        payload["summary_csv_path"] = str(summary_csv_path)
    return payload


def write_index_and_review(
    *,
    track_payloads: list[Mapping[str, object]],
    output_root: str | Path = "comparison/outputs",
) -> dict[str, str]:
    if not track_payloads:
        raise ValueError("track_payloads must be non-empty")
    resolved_output_root = _resolve_repo_path(output_root)
    index_path = resolved_output_root / "comparison_index.json"
    total_table_json_path = resolved_output_root / "comparison_total_table.json"
    total_table_csv_path = resolved_output_root / "comparison_total_table.csv"
    total_rows = _build_total_table_rows(track_payloads)
    total_summary = _build_total_table_summary(total_rows)
    scientific_layer_artifacts = _write_scientific_layer_artifacts(
        output_root=resolved_output_root,
        generated_at=str(index_payload_generated_at := datetime.now().isoformat(timespec="seconds")),
        environment=track_payloads[0].get("environment"),
        total_rows=total_rows,
        total_summary=total_summary,
    )

    index_payload = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": index_payload_generated_at,
        "environment": track_payloads[0].get("environment"),
        "tracks": [
            {
                "track": payload.get("track"),
                "benchmark_name": payload.get("benchmark_name"),
                "benchmark_family": payload.get("benchmark_family"),
                "track_group": payload.get("track_group"),
                "paper_role": payload.get("paper_role"),
                "maturity_level": payload.get("maturity_level"),
                "benchmark": payload.get("benchmark"),
                "json_path": payload.get("json_path"),
                "csv_path": payload.get("csv_path"),
                "manifest_json_path": payload.get("manifest_json_path"),
                "summary_json_path": payload.get("summary_json_path"),
                "summary_csv_path": payload.get("summary_csv_path"),
                "row_count": len(payload.get("rows", [])),
            }
            for payload in track_payloads
        ],
        "total_table": {
            "json_path": str(total_table_json_path),
            "csv_path": str(total_table_csv_path),
            "row_count": len(total_rows),
            "scientific_layer_artifacts": scientific_layer_artifacts,
        },
    }
    _write_json(index_path, index_payload)
    _write_json(
        total_table_json_path,
        {
            "schema_version": SCHEMA_VERSION,
            "generated_at": index_payload_generated_at,
            "environment": index_payload["environment"],
            "rows": total_rows,
            "summary": total_summary,
        },
    )
    _write_csv(total_table_csv_path, total_rows)
    return {
        "index_path": str(index_path),
        "total_table_json_path": str(total_table_json_path),
        "total_table_csv_path": str(total_table_csv_path),
    }


def collect_environment_metadata() -> dict[str, object]:
    return {
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "package_versions": {
            "numpy": _package_version("numpy"),
            "scipy": _package_version("scipy"),
            "pandas": _package_version("pandas"),
            "pyyaml": _package_version("PyYAML"),
            "qpsolvers": _package_version("qpsolvers"),
            "torch": _package_version("torch"),
        },
    }


def _validate_track_config_shape(*, config_path: Path, raw_config: Mapping[str, object]) -> None:
    unsupported_fields = sorted(key for key in raw_config.keys() if key not in SUPPORTED_TRACK_FIELDS)
    if unsupported_fields:
        raise ValueError(
            "comparison config only supports the read-only report aggregation contract; unsupported fields in "
            f"{config_path}: {', '.join(unsupported_fields)}"
        )


def _validate_entry_shape(*, config_path: Path, entry: Mapping[str, object]) -> None:
    unsupported_fields = sorted(key for key in entry.keys() if key not in SUPPORTED_ENTRY_FIELDS)
    if unsupported_fields:
        raise ValueError(
            "comparison entries only support project-side report scanning; unsupported fields in "
            f"{config_path}: {', '.join(unsupported_fields)}"
        )


def _resolve_report_paths(*, entry: Mapping[str, object]) -> list[Path]:
    explicit_paths = entry.get("report_paths")
    if isinstance(explicit_paths, list) and explicit_paths:
        return [_resolve_repo_path(str(path)) for path in explicit_paths]
    report_glob = entry.get("report_glob")
    if report_glob is None:
        raise KeyError("comparison entry must provide report_paths or report_glob")
    raw_pattern = str(report_glob)
    pattern = raw_pattern if Path(raw_pattern).is_absolute() else str((REPO_ROOT / raw_pattern).resolve())
    return [Path(path) for path in sorted(glob.glob(pattern))]


def _load_project_reports(*, entry: Mapping[str, object]) -> list[tuple[Path, dict[str, object]]]:
    include_aggregate_reports = bool(entry.get("include_aggregate_reports", False))
    project_reports: list[tuple[Path, dict[str, object]]] = []
    for report_path in _resolve_report_paths(entry=entry):
        report_payload = _load_report_mapping(report_path)
        is_aggregate = bool(report_payload.get("is_aggregate", False))
        if is_aggregate and not include_aggregate_reports:
            continue
        project_reports.append((report_path, report_payload))
    return project_reports


def _load_report_mapping(path: Path) -> dict[str, object]:
    if not path.is_file():
        raise FileNotFoundError(f"comparison report file does not exist: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError(f"comparison report payload must be a mapping: {path}")
    return payload


def _execute_project_entry(*, project: str, config_path: Path, overrides: Mapping[str, object]) -> Mapping[str, object]:
    if project == "FMA_R":
        _prepare_project_imports(project)
        runner_module = import_module("fma_r.app.runner")
        config_module = import_module("fma_r.app.config")
        resolved_config = config_module.load_run_config(config_path)
        if overrides:
            resolved_config = _apply_fma_overrides(config=resolved_config, overrides=overrides)
        return runner_module.execute_single_config(resolved_config)
    if project == "DDP_R":
        _prepare_project_imports(project)
        runner_module = import_module("ddp_r.app.runner")
        config_module = import_module("ddp_r.app.config")
        resolved_config = config_module.load_run_config(config_path)
        if overrides:
            resolved_config = _apply_ddp_overrides(config=resolved_config, overrides=overrides)
        return runner_module.run_single(resolved_config)
    if project == "GP3_R":
        _prepare_project_imports(project)
        runner_module = import_module("gp3_r.app.runner")
        config_module = import_module("gp3_r.app.config")
        resolved_config = config_module.load_single_run_config(config_path)
        if overrides:
            resolved_config = _apply_gp3_overrides(config=resolved_config, overrides=overrides)
        return runner_module.run_single(resolved_config)
    if project == "CTD_R":
        _prepare_project_imports(project)
        runner_module = import_module("ctd_r.app.runner")
        config_module = import_module("ctd_r.app.config")
        resolved_config = config_module.load_single_run_config(config_path)
        if overrides:
            resolved_config = _apply_ctd_overrides(config=resolved_config, overrides=overrides)
        return runner_module.execute_single_config(resolved_config)
    if project == "SEGAC_R":
        _prepare_project_imports(project)
        runner_module = import_module("segac_r.app.runner")
        config_module = import_module("segac_r.app.config")
        resolved_config = config_module.load_run_config(str(config_path))
        if overrides:
            resolved_config = _apply_segac_overrides(config=resolved_config, overrides=overrides)
        return runner_module.execute_run_config(resolved_config)
    if project == "GP4_R":
        _prepare_project_imports(project)
        runner_module = import_module("gp4_r.app.runner")
        config_module = import_module("gp4_r.app.config")
        resolved_config = config_module.load_run_config(config_path)
        if overrides:
            resolved_config = _apply_gp4_overrides(config=resolved_config, overrides=overrides)
        return runner_module.run_single(resolved_config)
    if project == "GE_DDRL_R":
        _prepare_project_imports(project)
        runner_module = import_module("ge_ddrl_r.app.runner")
        config_module = import_module("ge_ddrl_r.app.config")
        resolved_config = config_module.load_run_config(config_path)
        if overrides:
            resolved_config = _apply_ge_ddrl_overrides(config=resolved_config, overrides=overrides)
        return runner_module.run_single(resolved_config)
    raise ValueError("unsupported comparison project: %s" % project)


def _resolve_cached_result_path(*, overrides: Mapping[str, object]) -> Path | None:
    output_path = overrides.get("output_path")
    if output_path in {None, ""}:
        return None
    return _resolve_repo_path(str(output_path))


def _load_cached_result(path: Path) -> Mapping[str, object] | None:
    if not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, Mapping):
        return None
    normalized_status = normalize_status(payload.get("status"), fallback="")
    if normalized_status not in REUSABLE_RESULT_STATUSES:
        return None
    return payload


def _summarize_manifest_status(*, entry_rows: list[Mapping[str, object]], cache_hit: bool) -> str:
    if cache_hit:
        return "skipped_cached"
    normalized_statuses = {normalize_status(row.get("status"), fallback="completed") for row in entry_rows}
    if "failed" in normalized_statuses:
        return "failed"
    if "partial" in normalized_statuses:
        return "partial"
    if "converged" in normalized_statuses:
        return "converged"
    if "completed" in normalized_statuses:
        return "completed"
    return "completed"


def _validate_core_rows(*, track_name: str, project: str, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"comparison rows must be non-empty for track={track_name} project={project}")
    missing_errors: list[str] = []
    status_errors: list[str] = []
    for index, row in enumerate(rows):
        missing_fields = [field for field in CORE_ROW_FIELDS if field not in row]
        if missing_fields:
            missing_errors.append(f"row[{index}] missing {', '.join(missing_fields)}")
        normalized_status = normalize_status(row.get("status"), fallback="completed")
        if normalized_status not in NORMALIZED_STATUSES:
            status_errors.append(f"row[{index}] invalid status {row.get('status')!r}")
        row["status"] = normalized_status
    if missing_errors:
        raise ValueError(
            f"comparison core schema incomplete for track={track_name} project={project}: " + "; ".join(missing_errors)
        )
    if status_errors:
        raise ValueError(
            f"comparison status normalization failed for track={track_name} project={project}: " + "; ".join(status_errors)
        )


def _metric_direction(metric_name: str) -> str:
    lower_is_better = {
        "competitive_ratio",
        "empirical_mean",
        "empirical_std",
        "empirical_t_alpha",
        "empirical_mean_std_objective",
        "sota_bound_gap",
        "distribution_train_loss",
    }
    higher_is_better = {
        "on_time_rate",
        "on_time_arrival_probability",
        "success_rate",
        "prob_true",
        "mean_score",
        "final_policy_objective",
        "empirical_sota_at_T",
        "sota_lower_bound",
    }
    if metric_name in lower_is_better:
        return "lower_is_better"
    if metric_name in higher_is_better:
        return "higher_is_better"
    return "unknown"


def _metric_semantics(metric_name: str) -> str:
    semantics_by_metric = {
        "competitive_ratio": "mean_plus_risk_over_let_ratio",
        "on_time_rate": "on_time_arrival_probability",
        "on_time_arrival_probability": "on_time_arrival_probability",
        "success_rate": "on_time_arrival_probability",
        "prob_true": "feasibility_probability",
        "mean_score": "policy_score_expectation",
        "final_policy_objective": "policy_objective_value",
        "empirical_sota_at_T": "on_time_arrival_probability",
        "empirical_mean": "empirical_mean_travel_time",
        "empirical_std": "empirical_travel_time_std",
        "empirical_t_alpha": "empirical_alpha_quantile_time_budget",
        "empirical_mean_std_objective": "empirical_mean_plus_risk_std_objective",
        "sota_lower_bound": "lower_bound_on_time_arrival_probability",
        "sota_bound_gap": "empirical_minus_bound_probability_gap",
        "distribution_train_loss": "distribution_training_loss",
    }
    return semantics_by_metric.get(metric_name, "project_defined_primary_metric")


def _annotate_metric_metadata(row: dict[str, object]) -> None:
    metric_name = str(row.get("metric_name", "") or "")
    row.setdefault("comparison_metric_name", UNIFIED_COMPARISON_METRIC_NAME)
    row.setdefault("native_metric_name", metric_name)
    row.setdefault("metric_direction", _metric_direction(metric_name))
    row.setdefault("metric_semantics", _metric_semantics(metric_name))
    _annotate_capability_metadata(row)
    _annotate_scientific_comparison_fields(row)


def _annotate_capability_metadata(row: dict[str, object]) -> None:
    supports_unseen_destination = row.get("supports_unseen_destination")
    if row.get("paper_supports_unseen_destination") is None:
        row["paper_supports_unseen_destination"] = supports_unseen_destination
    if row.get("reproduction_supports_unseen_destination") is None:
        row["reproduction_supports_unseen_destination"] = supports_unseen_destination


def _annotate_scientific_comparison_fields(row: dict[str, object]) -> None:
    benchmark_name = str(row.get("benchmark_name") or "")
    project = str(row.get("project") or "")
    if benchmark_name != "siouxfalls_shared_v1":
        return
    scientific_mapping = {
        "CTD_R": {
            "group_kind": "strict_leaderboard",
            "group_name": "strict_mean_std_rsp",
            "comparison_view_role": "strict_core",
            "strictly_comparable": True,
            "shared_metric_comparable": False,
        },
        "GP3_R": {
            "group_kind": "strict_leaderboard",
            "group_name": "strict_mean_std_rsp",
            "comparison_view_role": "strict_core",
            "strictly_comparable": True,
            "shared_metric_comparable": False,
        },
        "SEGAC_R": {
            "group_kind": "shared_metric_view",
            "group_name": "shared_on_time_view",
            "comparison_view_role": "shared_on_time_core",
            "strictly_comparable": False,
            "shared_metric_comparable": True,
        },
        "GP4_R": {
            "group_kind": "shared_metric_view",
            "group_name": "shared_on_time_view",
            "comparison_view_role": "shared_on_time_core",
            "strictly_comparable": False,
            "shared_metric_comparable": True,
        },
        "GE_DDRL_R": {
            "group_kind": "shared_metric_view",
            "group_name": "shared_on_time_view",
            "comparison_view_role": "universal_context_row",
            "strictly_comparable": False,
            "shared_metric_comparable": True,
        },
        "FMA_R": {
            "group_kind": "observation_group",
            "group_name": "observation_only",
            "comparison_view_role": "observation_only",
            "strictly_comparable": False,
            "shared_metric_comparable": False,
        },
        "DDP_R": {
            "group_kind": "observation_group",
            "group_name": "observation_only",
            "comparison_view_role": "observation_only",
            "strictly_comparable": False,
            "shared_metric_comparable": False,
        },
    }
    group_info = scientific_mapping.get(project)
    if group_info is None:
        return
    row.setdefault("scientific_group_kind", group_info["group_kind"])
    row.setdefault("scientific_group_name", group_info["group_name"])
    row.setdefault("comparison_view_role", group_info["comparison_view_role"])
    row.setdefault("strictly_comparable", group_info["strictly_comparable"])
    row.setdefault("shared_metric_comparable", group_info["shared_metric_comparable"])
    row.setdefault("capability_portrait_group", "siouxfalls_shared_v1_all_projects")


def _prepare_project_imports(project: str) -> None:
    project_root = REPO_ROOT / project
    candidate_paths = [project_root / "src"]
    if project == "SEGAC_R":
        candidate_paths.append(project_root)
    for candidate_path in reversed(candidate_paths):
        candidate_text = str(candidate_path)
        if candidate_path.exists() and candidate_text not in sys.path:
            sys.path.insert(0, candidate_text)


def _build_review_markdown(track_payloads: list[Mapping[str, object]]) -> str:
    environment = dict(track_payloads[0].get("environment") or {})
    package_versions = dict(environment.get("package_versions") or {})
    lines = [
        "# Comparison Review",
        "",
        "## Environment",
        "",
        f"- Environment name: `{track_payloads[0].get('environment_name', DEFAULT_ENVIRONMENT_NAME)}`",
        f"- Python: `{environment.get('python_version', 'unknown')}` via `{environment.get('python_executable', 'unknown')}`",
        f"- Platform: `{environment.get('platform', 'unknown')}`",
        "- Key packages: " + ", ".join(f"`{name}={version or 'missing'}`" for name, version in package_versions.items()),
        "",
        "## Benchmarks",
        "",
    ]
    for payload in track_payloads:
        benchmark_name = payload.get("benchmark_name")
        if benchmark_name:
            benchmark_family = payload.get("benchmark_family")
            if benchmark_family:
                lines.append(f"- `{payload.get('track')}` (`{benchmark_name}`, family=`{benchmark_family}`): {payload.get('benchmark')}")
            else:
                lines.append(f"- `{payload.get('track')}` (`{benchmark_name}`): {payload.get('benchmark')}")
        else:
            lines.append(f"- `{payload.get('track')}`: {payload.get('benchmark')}")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- Comparison is read-only. It only scans project-side `benchmark_report.json` files and never executes project runners.",
            "- The shared surface now keeps one unified label `comparison_metric_name = project_primary_metric` plus native metric annotations and unified timing fields.",
            "- Aggregate reports such as matrix-level summaries are skipped by default. The current shared batch comparison surface opts in explicitly because each project contributes one project-level batch benchmark report.",
            "- Read `native_metric_name`, `metric_direction`, and `metric_semantics` before reading `metric_value`.",
            "- Compare rows only when `benchmark_name`, `metric_semantics`, `evaluation_contract`, and `time_contract` are compatible.",
            "- `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` are the current shared benchmark sample projects. They share one public comparison surface while preserving project-native semantics in `native_metrics` and contract fields.",
            "",
        ]
    )
    for payload in track_payloads:
        lines.extend(_render_track_section(payload))
    return "\n".join(lines) + "\n"


def _build_total_review_markdown(
    *,
    track_payloads: list[Mapping[str, object]],
    total_rows: list[dict[str, object]],
    total_summary: Mapping[str, object],
) -> str:
    environment = dict(track_payloads[0].get("environment") or {})
    lines = [
        "# Comparison Total Review",
        "",
        "## Scope",
        "",
        "- The repository-wide total table is an annotated index, not a unified ranking.",
        "- Compare rows only when `benchmark_name`, `metric_semantics`, `evaluation_contract`, and `time_contract` are compatible.",
        f"- Row count: `{len(total_rows)}`",
        f"- Python: `{environment.get('python_version', 'unknown')}`",
        "",
        "## Track Summary",
        "",
        "| track | group | paper_role | maturity | projects | rows | metrics | benchmarks |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    track_summaries = total_summary.get("track_summaries")
    if isinstance(track_summaries, list):
        for row in track_summaries:
            if not isinstance(row, Mapping):
                raise TypeError("total track summary row must be a mapping")
            lines.append(
                "| {track} | {track_group} | {paper_role} | {maturity} | {projects} | {row_count} | {metrics} | {benchmarks} |".format(
                    track=row.get("track"),
                    track_group=row.get("track_group") or "-",
                    paper_role=row.get("paper_role") or "-",
                    maturity=row.get("maturity_level") or "-",
                    projects=row.get("projects"),
                    row_count=row.get("row_count"),
                    metrics=row.get("metric_names") or "-",
                    benchmarks=row.get("benchmark_names") or "-",
                )
            )
    lines.extend(
        [
            "",
            "## Benchmark Family Summary",
            "",
            "| benchmark_family | tracks | projects | task_families | rows | primary_metrics | metrics | benchmarks |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    benchmark_family_summaries = total_summary.get("benchmark_family_summaries")
    if isinstance(benchmark_family_summaries, list):
        for row in benchmark_family_summaries:
            if not isinstance(row, Mapping):
                raise TypeError("benchmark family summary row must be a mapping")
            lines.append(
                "| {benchmark_family} | {tracks} | {projects} | {task_families} | {row_count} | {primary_metrics} | {metrics} | {benchmarks} |".format(
                    benchmark_family=row.get("benchmark_family") or "-",
                    tracks=row.get("tracks") or "-",
                    projects=row.get("projects") or "-",
                    task_families=row.get("task_families") or "-",
                    row_count=row.get("row_count"),
                    primary_metrics=row.get("primary_metric_names") or "-",
                    metrics=row.get("metric_names") or "-",
                    benchmarks=row.get("benchmark_names") or "-",
                )
            )
    lines.extend(
        [
            "",
            "## Project Summary",
            "",
            "| project | track | task_family | group | paper_role | maturity | rows | primary_metrics | metrics | mean_total_s | evaluation_contracts | time_contracts |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    project_summaries = total_summary.get("project_summaries")
    if isinstance(project_summaries, list):
        for row in project_summaries:
            if not isinstance(row, Mapping):
                raise TypeError("total project summary row must be a mapping")
            lines.append(
                "| {project} | {track} | {task_family} | {track_group} | {paper_role} | {maturity} | {row_count} | {primary_metrics} | {metrics} | {mean_total} | {eval_contracts} | {time_contracts} |".format(
                    project=row.get("project"),
                    track=row.get("track"),
                    task_family=row.get("task_families") or "-",
                    track_group=row.get("track_group") or "-",
                    paper_role=row.get("paper_role") or "-",
                    maturity=row.get("maturity_level") or "-",
                    row_count=row.get("row_count"),
                    primary_metrics=row.get("primary_metric_names") or "-",
                    metrics=row.get("metric_names") or "-",
                    mean_total=_format_float(row.get("mean_total_time_s")),
                    eval_contracts=row.get("evaluation_contracts") or "-",
                    time_contracts=row.get("time_contracts") or "-",
                )
            )
    lines.extend(
        [
            "",
            "## Cross-Project Benchmark View",
            "",
            "| benchmark_family | project | tracks | task_family | rows | primary_metrics | metrics | mean_total_s | evaluation_contracts | time_contracts |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    benchmark_project_summaries = total_summary.get("benchmark_project_summaries")
    if isinstance(benchmark_project_summaries, list):
        for row in benchmark_project_summaries:
            if not isinstance(row, Mapping):
                raise TypeError("benchmark project summary row must be a mapping")
            lines.append(
                "| {benchmark_family} | {project} | {tracks} | {task_family} | {row_count} | {primary_metrics} | {metrics} | {mean_total} | {eval_contracts} | {time_contracts} |".format(
                    benchmark_family=row.get("benchmark_family") or "-",
                    project=row.get("project"),
                    tracks=row.get("tracks") or "-",
                    task_family=row.get("task_families") or "-",
                    row_count=row.get("row_count"),
                    primary_metrics=row.get("primary_metric_names") or "-",
                    metrics=row.get("metric_names") or "-",
                    mean_total=_format_float(row.get("mean_total_time_s")),
                    eval_contracts=row.get("evaluation_contracts") or "-",
                    time_contracts=row.get("time_contracts") or "-",
                )
            )
    scientific_layers = total_summary.get("scientific_layers")
    if isinstance(scientific_layers, Mapping):
        layer_rows = [
            scientific_layers.get("strict_mean_std_rsp"),
            scientific_layers.get("shared_on_time_view"),
            scientific_layers.get("observation_only"),
        ]
        if any(isinstance(row, Mapping) for row in layer_rows):
            lines.extend(
                [
                    "",
                    "## Layered Views",
                    "",
                    "| view | projects | primary_metrics | task_families | comparison_roles | reason |",
                    "| --- | --- | --- | --- | --- | --- |",
                ]
            )
            for row in layer_rows:
                if not isinstance(row, Mapping):
                    continue
                if not row.get("row_count"):
                    continue
                lines.append(
                    "| {group_name} | {projects} | {primary_metrics} | {task_families} | {comparison_roles} | {reason} |".format(
                        group_name=row.get("scientific_group_name"),
                        projects=row.get("projects") or "-",
                        primary_metrics=row.get("primary_metric_names") or "-",
                        task_families=row.get("task_families") or "-",
                        comparison_roles=row.get("comparison_view_roles") or "-",
                        reason=row.get("reason") or "-",
                    )
                )
        capability_rows = scientific_layers.get("capability_portrait")
        if isinstance(capability_rows, list) and capability_rows:
            lines.extend(
                [
                    "",
                    "## Capability Portrait",
                    "",
                    "| project | task_family | view_role | prior_knowledge | output_type | dynamic_policy | public_unseen_destination | paper_unseen_destination | reproduction_unseen_destination | primary_metric | evaluation_contract | time_contract | mismatch_note |",
                    "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
                ]
            )
            for row in capability_rows:
                if not isinstance(row, Mapping):
                    raise TypeError("capability portrait row must be a mapping")
                paper_unseen = row.get("paper_supports_unseen_destination")
                if paper_unseen is None:
                    paper_unseen = "-"
                reproduction_unseen = row.get("reproduction_supports_unseen_destination")
                if reproduction_unseen is None:
                    reproduction_unseen = "-"
                mismatch_note = row.get("capability_mismatch_note")
                if mismatch_note is None:
                    mismatch_note = "-"
                lines.append(
                    "| {project} | {task_family} | {comparison_view_role} | {prior_knowledge} | {output_type} | {supports_dynamic_policy} | {supports_unseen_destination} | {paper_supports_unseen_destination} | {reproduction_supports_unseen_destination} | {primary_metric_name} | {evaluation_contract} | {time_contract} | {capability_mismatch_note} |".format(
                        project=row.get("project"),
                        task_family=row.get("task_family") or "-",
                        comparison_view_role=row.get("comparison_view_role") or "-",
                        prior_knowledge=row.get("prior_knowledge") or "-",
                        output_type=row.get("output_type") or "-",
                        supports_dynamic_policy=row.get("supports_dynamic_policy"),
                        supports_unseen_destination=row.get("supports_unseen_destination"),
                        paper_supports_unseen_destination=paper_unseen,
                        reproduction_supports_unseen_destination=reproduction_unseen,
                        primary_metric_name=row.get("primary_metric_name") or "-",
                        evaluation_contract=row.get("evaluation_contract") or "-",
                        time_contract=row.get("time_contract") or "-",
                        capability_mismatch_note=mismatch_note,
                    )
                )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- Read `task_family`, `primary_metric_name`, `comparison_metric_name`, `native_metric_name`, `metric_direction`, and `metric_semantics` together before reading `metric_value`.",
            "- Read `benchmark_name` before comparing rows from different tracks; the total table keeps one shared index across multiple benchmark contracts.",
            "- Read `evaluation_contract` and `time_contract` before comparing time numbers across projects.",
            "- Read `supports_unseen_destination` as the current public reproduction fact. When paper claims and reproduced capability differ, use `paper_supports_unseen_destination`, `reproduction_supports_unseen_destination`, and `capability_mismatch_note` together.",
            "- `strict_mean_std_rsp` is the only maintained strictly comparable Mean-Std RSP leaderboard on the shared SiouxFalls surface and currently includes `CTD_R` plus `GP3_R`.",
            "- `shared_on_time_view` is the maintained shared on-time comparison view on the shared SiouxFalls surface. `SEGAC_R` and `GP4_R` are its SOTA-style core rows, while `GE_DDRL_R` remains a `Universal` context row instead of being flattened into a pure SOTA method.",
            "- `observation_only` keeps heterogeneous rows such as `FMA_R` and `DDP_R` visible without misrepresenting them as a unified leaderboard.",
            "- `capability_portrait_group = siouxfalls_shared_v1_all_projects` is the maintained cross-project horizontal view over task family, prior knowledge, output type, and evaluation or time contracts.",
        ]
    )
    ddp_rows = [row for row in total_rows if isinstance(row, Mapping) and row.get("project") == "DDP_R"]
    if ddp_rows:
        lines.append(
            "- `DDP_R` stays tagged as `CTP`: its public primary metric is `empirical_mean_std_objective`, but this row represents Mean-Std CTP rather than plain Mean-Std RSP and should only be read when the contract is compatible."
        )
    gp3_rows = [row for row in total_rows if isinstance(row, Mapping) and row.get("project") == "GP3_R"]
    ctd_rows = [row for row in total_rows if isinstance(row, Mapping) and row.get("project") == "CTD_R"]
    if gp3_rows and ctd_rows:
        lines.append(
            "- `GP3_R` and `CTD_R` both appear under `Mean-Std`, but `GP3_R` is a planning-style `a_priori_path` method while `CTD_R` is sample-based policy learning. Do not treat them as the same implementation family."
        )
    segac_rows = [row for row in total_rows if isinstance(row, Mapping) and row.get("project") == "SEGAC_R"]
    if segac_rows:
        lines.append(
            "- `SEGAC_R` keeps `supports_unseen_destination = false` on the current public row because the maintained shared reproduction does not validate unseen-destination evaluation, even though the paper claims destination generalization."
        )
    ge_rows = [row for row in total_rows if isinstance(row, Mapping) and row.get("project") == "GE_DDRL_R"]
    if ge_rows:
        lines.append(
            "- `GE_DDRL_R` participates in the shared on-time view through `empirical_sota_at_T`, but its primary task family remains `Universal` and should stay visible in both machine-readable output and review text."
        )
    lines.extend(["", ""])
    return "\n".join(lines) + "\n"


def _render_track_section(payload: Mapping[str, object]) -> list[str]:
    rows = payload.get("rows")
    if not isinstance(rows, list):
        raise TypeError("comparison payload rows must be a list")
    lines = [f"## {str(payload.get('track', 'track')).title()} Track", ""]
    lines.append("| project | task_family | variant | scenario | od | seed | zeta | budget_alpha | setup_s | offline_s | online_s | total_s | primary_metric | train_device | eval_device | cpu_after_load_s | status |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for row in rows:
        if not isinstance(row, Mapping):
            raise TypeError("comparison row must be a mapping")
        lines.append(
            "| {project} | {task_family} | {variant} | {scenario} | {od} | {seed} | {zeta} | {budget_alpha} | {setup} | {offline} | {online} | {total} | {metric_name}={metric_value} | {train_device} | {eval_device} | {cpu_after_load} | {status} |".format(
                project=row.get("project"),
                task_family=row.get("task_family") or "-",
                variant=row.get("variant"),
                scenario=row.get("scenario"),
                od=_format_od(row.get("origin"), row.get("destination")),
                seed=_format_scalar(row.get("seed")),
                zeta=_format_scalar(row.get("zeta")),
                budget_alpha=_format_scalar(row.get("budget_alpha")),
                setup=_format_float(row.get("setup_time_s")),
                metric_name=row.get("primary_metric_name") or row.get("metric_name"),
                metric_value=_format_float(row.get("primary_metric_value", row.get("metric_value"))),
                offline=_format_float(row.get("offline_time_s")),
                online=_format_float(row.get("online_time_s")),
                total=_format_float(row.get("total_time_s")),
                train_device=row.get("training_device_resolved", row.get("resolved_device")),
                eval_device=row.get("online_eval_device_resolved") or "-",
                cpu_after_load=_format_float(row.get("cpu_after_load_eval_time_s")),
                status=row.get("status"),
            )
        )
    lines.append("")
    if str(payload.get("track")) == "siouxfalls_shared_v1":
        aggregates = payload.get("aggregates")
        if isinstance(aggregates, Mapping):
            project_rows = aggregates.get("project_metric_summaries")
            if isinstance(project_rows, list) and project_rows:
                lines.append("### Shared Benchmark Summary")
                lines.append("")
                lines.append("| project | metric | rows | metric_mean | metric_std | mean_offline_s | mean_total_s | ddp_policy_iter |")
                lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
                for row in project_rows:
                    if not isinstance(row, Mapping):
                        raise TypeError("shared benchmark summary row must be a mapping")
                    lines.append(
                        "| {project} | {metric_name} | {row_count} | {metric_mean} | {metric_std} | {offline} | {total} | {ddp_policy_iterations} |".format(
                            project=row.get("project"),
                            metric_name=row.get("metric_name"),
                            row_count=row.get("row_count"),
                            metric_mean=_format_float(row.get("mean_metric_value")),
                            metric_std=_format_float(row.get("std_metric_value")),
                            offline=_format_float(row.get("mean_offline_time_s")),
                            total=_format_float(row.get("mean_total_time_s")),
                            ddp_policy_iterations=_format_float(row.get("mean_ddp_policy_iterations")),
                        )
                    )
                lines.append("")
            lines.append("- Read `task_family` and `primary_metric_name` before comparing rows on this shared surface; not every project keeps the same public primary metric.")
            lines.append("- `GE_DDRL_R` stays tagged as `Universal` while still exposing supplementary fields that can be reused in other paper tables.")
            lines.append("- Read `evaluation_contract` and `time_contract` before drawing timing conclusions; some public timing fields may be empty when a phase is not applicable.")
            lines.append("- `FMA_R` keeps `train_time_s` and `online_time_s` empty on this surface, while `offline_time_s` and `total_time_s` both include the baseline-reference pass plus reproduction.")
            ddp_rows = [row for row in rows if isinstance(row, Mapping) and row.get("project") == "DDP_R"]
            if ddp_rows:
                lines.append("- `DDP_R` stays tagged as `CTP`: its public primary metric is `empirical_mean_std_objective`, but this row represents Mean-Std CTP rather than plain Mean-Std RSP and should only be read when the contract is compatible.")
            gp3_rows = [row for row in rows if isinstance(row, Mapping) and row.get("project") == "GP3_R"]
            ctd_rows = [row for row in rows if isinstance(row, Mapping) and row.get("project") == "CTD_R"]
            if gp3_rows and ctd_rows:
                lines.append("- `GP3_R` and `CTD_R` both stay on the `Mean-Std` surface, but `GP3_R` is a planning-style `a_priori_path` method while `CTD_R` is sample-based policy learning.")
            lines.append("")
    if str(payload.get("track")) == "routing":
        aggregates = payload.get("aggregates")
        ddp_rows = [row for row in rows if isinstance(row, Mapping) and row.get("project") == "DDP_R"]
        if ddp_rows:
            episode_values = ", ".join(sorted({str(row.get("simulation_episodes")) for row in ddp_rows if row.get("simulation_episodes") is not None}))
            lines.append(f"- `DDP_R` evaluation_contract: `policy_fit_plus_monte_carlo_evaluation`")
            lines.append(f"- `DDP_R` simulation_episodes: `{episode_values or 'unknown'}`")
            lines.append("- `DDP_R` timing contract: `setup_time_s` covers network and OD loading, `offline_time_s` covers policy fit, and `online_time_s` covers Monte Carlo evaluation.")
            lines.append("")
        gp3_rows = [row for row in rows if isinstance(row, Mapping) and row.get("project") == "GP3_R"]
        if gp3_rows:
            dataset_modes = ", ".join(sorted({str(row.get("dataset_mode")) for row in gp3_rows if row.get("dataset_mode")}))
            covariance_modes = ", ".join(sorted({str(row.get("covariance_mode")) for row in gp3_rows if row.get("covariance_mode")}))
            lines.append(f"- `GP3_R` dataset_mode: `{dataset_modes or 'unknown'}`")
            lines.append(f"- `GP3_R` covariance_mode: `{covariance_modes or 'unknown'}`")
            lines.append("- `GP3_R` timing contract: public routing rows use `single_stage_solve_only`, so `offline_time_s == total_time_s` and `online_time_s` stays empty.")
            lines.append("")
        if isinstance(aggregates, Mapping):
            project_rows = aggregates.get("project_summaries")
            if isinstance(project_rows, list) and project_rows:
                lines.append("### Routing Project Summary")
                lines.append("")
                lines.append("| project | rows | od_pairs | metric_mean | metric_std | mean_offline_s | mean_total_s |")
                lines.append("| --- | --- | --- | --- | --- | --- | --- |")
                for row in project_rows:
                    if not isinstance(row, Mapping):
                        raise TypeError("routing project summary row must be a mapping")
                    lines.append(
                        "| {project} | {row_count} | {od_pairs} | {metric_mean} | {metric_std} | {offline} | {total} |".format(
                            project=row.get("project"),
                            row_count=row.get("row_count"),
                            od_pairs=row.get("od_pair_count"),
                            metric_mean=_format_float(row.get("mean_metric_value")),
                            metric_std=_format_float(row.get("std_metric_value")),
                            offline=_format_float(row.get("mean_offline_time_s")),
                            total=_format_float(row.get("mean_total_time_s")),
                        )
                    )
                lines.append("")
            zeta_rows = aggregates.get("project_zeta_summaries")
            if isinstance(zeta_rows, list) and zeta_rows:
                lines.append("### Routing Project-Zeta Summary")
                lines.append("")
                lines.append("| project | zeta | rows | metric_mean | metric_std | mean_offline_s | mean_total_s |")
                lines.append("| --- | --- | --- | --- | --- | --- | --- |")
                for row in zeta_rows:
                    if not isinstance(row, Mapping):
                        raise TypeError("routing zeta summary row must be a mapping")
                    lines.append(
                        "| {project} | {zeta} | {row_count} | {metric_mean} | {metric_std} | {offline} | {total} |".format(
                            project=row.get("project"),
                            zeta=_format_scalar(row.get("zeta")),
                            row_count=row.get("row_count"),
                            metric_mean=_format_float(row.get("mean_metric_value")),
                            metric_std=_format_float(row.get("std_metric_value")),
                            offline=_format_float(row.get("mean_offline_time_s")),
                            total=_format_float(row.get("mean_total_time_s")),
                        )
                    )
                lines.append("")
            lines.append("- `solve-only comparison` should read `mean_offline_time_s` first.")
            lines.append("- `full-pipeline comparison` can read `mean_total_time_s`, but `DDP_R` and `GP3_R` still use different execution contracts.")
            lines.append("")
    if str(payload.get("track")) == "fma":
        aggregates = payload.get("aggregates")
        fma_rows = [row for row in rows if isinstance(row, Mapping) and row.get("project") == "FMA_R"]
        if fma_rows:
            metric_names = ", ".join(sorted({str(row.get("metric_name")) for row in fma_rows if row.get("metric_name")}))
            tf_values = ", ".join(sorted({str(row.get("tf")) for row in fma_rows if row.get("tf") is not None}))
            kappa_values = ", ".join(sorted({str(row.get("kappa")) for row in fma_rows if row.get("kappa") is not None}))
            lines.append(f"- `FMA_R` public metric: `{metric_names or 'prob_true'}`")
            lines.append(f"- `FMA_R` benchmark budget contract: `tf={tf_values or 'unknown'}`, `kappa={kappa_values or 'unknown'}`")
            lines.append("- `FMA_R` timing contract: `train_time_s` and `online_time_s` stay empty, `decision_time_s` isolates reproduction solve time, and `offline_time_s` plus `total_time_s` both include baseline reference time and reproduction solve time.")
            lines.append("")
        if isinstance(aggregates, Mapping):
            project_rows = aggregates.get("project_summaries")
            if isinstance(project_rows, list) and project_rows:
                lines.append("### FMA Project Summary")
                lines.append("")
                lines.append("| project | rows | od_pairs | metric | metric_mean | metric_std | mean_offline_s | mean_total_s |")
                lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
                for row in project_rows:
                    if not isinstance(row, Mapping):
                        raise TypeError("fma project summary row must be a mapping")
                    lines.append(
                        "| {project} | {row_count} | {od_pairs} | {metric_name} | {metric_mean} | {metric_std} | {offline} | {total} |".format(
                            project=row.get("project"),
                            row_count=row.get("row_count"),
                            od_pairs=row.get("od_pair_count"),
                            metric_name=row.get("metric_name"),
                            metric_mean=_format_float(row.get("mean_metric_value")),
                            metric_std=_format_float(row.get("std_metric_value")),
                            offline=_format_float(row.get("mean_offline_time_s")),
                            total=_format_float(row.get("mean_total_time_s")),
                        )
                    )
                lines.append("")
            lines.append("- `solve-only interpretation` should read `decision_time_s` first; `offline_time_s` and `total_time_s` keep the full reference-plus-reproduction audit path.")
            lines.append("- `full-audit interpretation` should read `mean_total_time_s`, which includes the original baseline reference pass.")
            lines.append("")
    if str(payload.get("track")) == "learning":
        aggregates = payload.get("aggregates")
        if isinstance(aggregates, Mapping):
            project_rows = aggregates.get("project_summaries")
            if isinstance(project_rows, list) and project_rows:
                lines.append("### Learning Project Summary")
                lines.append("")
                lines.append("| project | rows | seeds | metric | metric_mean | metric_std | mean_offline_s | std_offline_s | mean_total_s | std_total_s | mean_cpu_after_load_s | train_devices | eval_devices |")
                lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
                for row in project_rows:
                    if not isinstance(row, Mapping):
                        raise TypeError("learning project summary row must be a mapping")
                    lines.append(
                        "| {project} | {row_count} | {seed_count} | {metric_name} | {metric_mean} | {metric_std} | {offline_mean} | {offline_std} | {total_mean} | {total_std} | {cpu_after_load_mean} | {train_devices} | {eval_devices} |".format(
                            project=row.get("project"),
                            row_count=row.get("row_count"),
                            seed_count=row.get("seed_count"),
                            metric_name=row.get("metric_name"),
                            metric_mean=_format_float(row.get("mean_metric_value")),
                            metric_std=_format_float(row.get("std_metric_value")),
                            offline_mean=_format_float(row.get("mean_offline_time_s")),
                            offline_std=_format_float(row.get("std_offline_time_s")),
                            total_mean=_format_float(row.get("mean_total_time_s")),
                            total_std=_format_float(row.get("std_total_time_s")),
                            cpu_after_load_mean=_format_float(row.get("mean_cpu_after_load_eval_time_s")),
                            train_devices=row.get("training_devices") or "-",
                            eval_devices=row.get("online_eval_devices") or "-",
                        )
                    )
                lines.append("")
            lines.append("- `CTD_R success_rate` and `SEGAC_R mean_score` are aligned post-train comparison metrics, but they are not identical training semantics.")
            lines.append("- Learning rows now distinguish `training_device` from `online_eval_device`; read `cpu_after_load_eval_time_s` when you want the CPU loaded-model planning cost.")
            lines.append("")
    if str(payload.get("track")) == "gp4":
        aggregates = payload.get("aggregates")
        gp4_rows = [row for row in rows if isinstance(row, Mapping) and row.get("project") == "GP4_R"]
        if gp4_rows:
            graph_names = ", ".join(sorted({str(row.get("graph_name")) for row in gp4_rows if row.get("graph_name")})) or "unknown"
            eval_contracts = ", ".join(sorted({str(row.get("evaluation_contract")) for row in gp4_rows if row.get("evaluation_contract")})) or "unknown"
            lines.append(f"- `GP4_R` graph_name: `{graph_names}`")
            lines.append(f"- `GP4_R` evaluation_contract: `{eval_contracts}`")
            lines.append("- `GP4_R` decision audit fields: `selected_edge_id`, `time_budget`, and `decision_value` are emitted per row.")
            lines.append("")
            lines.append("### GP4 Decision Audit")
            lines.append("")
            lines.append("| run_name | od | zeta | selected_edge_id | time_budget | decision_value | metric |")
            lines.append("| --- | --- | --- | --- | --- | --- | --- |")
            for row in gp4_rows:
                lines.append(
                    "| {run_name} | {od} | {zeta} | {selected_edge_id} | {time_budget} | {decision_value} | {metric} |".format(
                        run_name=row.get("run_name"),
                        od=_format_od(row.get("origin"), row.get("destination")),
                        zeta=_format_scalar(row.get("zeta")),
                        selected_edge_id=_format_scalar(row.get("selected_edge_id")),
                        time_budget=_format_float(row.get("time_budget")),
                        decision_value=_format_float(row.get("decision_value")),
                        metric=_format_float(row.get("metric_value")),
                    )
                )
            lines.append("")
        if isinstance(aggregates, Mapping):
            project_rows = aggregates.get("project_summaries")
            if isinstance(project_rows, list) and project_rows:
                lines.append("### GP4 Project Summary")
                lines.append("")
                lines.append("| project | rows | od_pairs | metric_mean | metric_std | mean_offline_s | mean_total_s |")
                lines.append("| --- | --- | --- | --- | --- | --- | --- |")
                for row in project_rows:
                    if not isinstance(row, Mapping):
                        raise TypeError("gp4 project summary row must be a mapping")
                    lines.append(
                        "| {project} | {row_count} | {od_pairs} | {metric_mean} | {metric_std} | {offline} | {total} |".format(
                            project=row.get("project"),
                            row_count=row.get("row_count"),
                            od_pairs=row.get("od_pair_count"),
                            metric_mean=_format_float(row.get("mean_metric_value")),
                            metric_std=_format_float(row.get("std_metric_value")),
                            offline=_format_float(row.get("mean_offline_time_s")),
                            total=_format_float(row.get("mean_total_time_s")),
                        )
                    )
                lines.append("")
    if str(payload.get("track")) == "ge_ddrl":
        aggregates = payload.get("aggregates")
        ge_ddrl_rows = [row for row in rows if isinstance(row, Mapping) and row.get("project") == "GE_DDRL_R"]
        if ge_ddrl_rows:
            policy_backends = ", ".join(sorted({str(row.get("policy_backend")) for row in ge_ddrl_rows if row.get("policy_backend")})) or "unknown"
            eval_contracts = ", ".join(sorted({str(row.get("evaluation_contract")) for row in ge_ddrl_rows if row.get("evaluation_contract")})) or "unknown"
            lines.append(f"- `GE_DDRL_R` policy_backend: `{policy_backends}`")
            lines.append(f"- `GE_DDRL_R` evaluation_contract: `{eval_contracts}`")
            lines.append("- `GE_DDRL_R` decision audit fields: `rsp_parameter`, `time_budget`, `sample_count`, and `decision_step_count` are emitted per row.")
            lines.append("")
            lines.append("### GE_DDRL Decision Audit")
            lines.append("")
            lines.append("| run_name | od | rsp_type | rsp_parameter | time_budget | sample_count | decision_steps | metric |")
            lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
            for row in ge_ddrl_rows:
                lines.append(
                    "| {run_name} | {od} | {rsp_type} | {rsp_parameter} | {time_budget} | {sample_count} | {decision_steps} | {metric} |".format(
                        run_name=row.get("run_name"),
                        od=_format_od(row.get("origin"), row.get("destination")),
                        rsp_type=row.get("rsp_type"),
                        rsp_parameter=_format_float(row.get("rsp_parameter")),
                        time_budget=_format_float(row.get("time_budget")),
                        sample_count=_format_scalar(row.get("sample_count")),
                        decision_steps=_format_scalar(row.get("decision_step_count")),
                        metric=_format_float(row.get("metric_value")),
                    )
                )
            lines.append("")
        if isinstance(aggregates, Mapping):
            project_rows = aggregates.get("project_summaries")
            if isinstance(project_rows, list) and project_rows:
                lines.append("### GE_DDRL Project Summary")
                lines.append("")
                lines.append("| project | rows | od_pairs | metric_mean | metric_std | mean_offline_s | mean_total_s |")
                lines.append("| --- | --- | --- | --- | --- | --- | --- |")
                for row in project_rows:
                    if not isinstance(row, Mapping):
                        raise TypeError("ge_ddrl project summary row must be a mapping")
                    lines.append(
                        "| {project} | {row_count} | {od_pairs} | {metric_mean} | {metric_std} | {offline} | {total} |".format(
                            project=row.get("project"),
                            row_count=row.get("row_count"),
                            od_pairs=row.get("od_pair_count"),
                            metric_mean=_format_float(row.get("mean_metric_value")),
                            metric_std=_format_float(row.get("std_metric_value")),
                            offline=_format_float(row.get("mean_offline_time_s")),
                            total=_format_float(row.get("mean_total_time_s")),
                        )
                    )
                lines.append("")
    return lines


def _resolve_track_entries(*, raw_config: Mapping[str, object], config_path: Path) -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    raw_entries = raw_config.get("entries")
    if raw_entries is not None:
        if not isinstance(raw_entries, list):
            raise TypeError("comparison entries must be a list")
        entries.extend(dict(entry) for entry in raw_entries)
    generated_entries = raw_config.get("generated_entries")
    if generated_entries is not None:
        if not isinstance(generated_entries, Mapping):
            raise TypeError("generated_entries must be a mapping")
        entries.extend(_expand_generated_entries(config_path=config_path, generated_entries=generated_entries))
    return entries


def _expand_generated_entries(*, config_path: Path, generated_entries: Mapping[str, object]) -> list[dict[str, object]]:
    if generated_entries.get("seed_list_path") is not None:
        return _expand_generated_seed_entries(config_path=config_path, generated_entries=generated_entries)
    od_list_path = generated_entries.get("od_list_path")
    if od_list_path is None:
        raise KeyError("generated_entries is missing od_list_path or seed_list_path")
    od_list_payload = _load_yaml_mapping(_resolve_repo_path(od_list_path))
    od_list_name = str(od_list_payload.get("name", "od_list"))
    pairs = od_list_payload.get("pairs")
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("generated_entries od list must provide a non-empty pairs list")
    templates = generated_entries.get("templates")
    if not isinstance(templates, list) or not templates:
        raise ValueError("generated_entries must provide a non-empty templates list")

    entries: list[dict[str, object]] = []
    for template in templates:
        if not isinstance(template, Mapping):
            raise TypeError("generated_entries template must be a mapping")
        project = str(template["project"])
        template_config_path = str(template["config_path"])
        zetas = template.get("zetas")
        run_name_pattern = str(template.get("run_name_pattern", "{project}_od_{origin}_{destination}"))
        output_path_pattern = str(template["output_path_pattern"])
        template_overrides = _mapping_or_empty(template.get("overrides"))
        if zetas is not None and (not isinstance(zetas, list) or not zetas):
            raise ValueError("generated_entries template zetas must be a non-empty list when provided")
        for od_index, pair in enumerate(pairs):
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("od list pairs must contain exactly two integers")
            origin = int(pair[0])
            destination = int(pair[1])
            zeta_values = [None] if zetas is None else [float(zeta) for zeta in zetas]
            for zeta_value in zeta_values:
                format_context = {
                    "project": project,
                    "origin": origin,
                    "destination": destination,
                    "od_index": od_index,
                    "zeta": zeta_value,
                    "zeta_label": "" if zeta_value is None else _format_zeta_label(zeta_value),
                    "od_list_name": od_list_name,
                }
                overrides = dict(template_overrides)
                overrides.update(
                    {
                        "origin": origin,
                        "destination": destination,
                        "run_name": run_name_pattern.format(**format_context),
                        "output_path": output_path_pattern.format(**format_context),
                    }
                )
                if zeta_value is not None:
                    overrides["zeta"] = zeta_value
                entries.append(
                    {
                        "project": project,
                        "config_path": template_config_path,
                        "overrides": overrides,
                        "row_metadata": {
                            "od_list_name": od_list_name,
                            "od_index": od_index,
                        },
                    }
                )
    return entries


def _expand_generated_seed_entries(*, config_path: Path, generated_entries: Mapping[str, object]) -> list[dict[str, object]]:
    seed_list_path = generated_entries.get("seed_list_path")
    if seed_list_path is None:
        raise KeyError("generated_entries is missing seed_list_path")
    seed_list_payload = _load_yaml_mapping(_resolve_repo_path(seed_list_path))
    seed_list_name = str(seed_list_payload.get("name", "seed_list"))
    seeds = seed_list_payload.get("seeds")
    if not isinstance(seeds, list) or not seeds:
        raise ValueError("generated_entries seed list must provide a non-empty seeds list")
    templates = generated_entries.get("templates")
    if not isinstance(templates, list) or not templates:
        raise ValueError("generated_entries must provide a non-empty templates list")

    entries: list[dict[str, object]] = []
    for template in templates:
        if not isinstance(template, Mapping):
            raise TypeError("generated_entries template must be a mapping")
        project = str(template["project"])
        template_config_path = str(template["config_path"])
        run_name_pattern = str(template.get("run_name_pattern", "{project}_{seed_list_name}_seed_{seed}"))
        output_path_pattern = str(template["output_path_pattern"])
        template_overrides = _mapping_or_empty(template.get("overrides"))
        for seed_index, seed in enumerate(seeds):
            seed_value = int(seed)
            format_context = {
                "project": project,
                "seed": seed_value,
                "seed_index": seed_index,
                "seed_list_name": seed_list_name,
            }
            overrides = dict(template_overrides)
            overrides.update(
                {
                    "seed": seed_value,
                    "run_name": run_name_pattern.format(**format_context),
                    "output_path": output_path_pattern.format(**format_context),
                }
            )
            entries.append(
                {
                    "project": project,
                    "config_path": template_config_path,
                    "overrides": overrides,
                    "row_metadata": {
                        "seed_list_name": seed_list_name,
                        "seed_index": seed_index,
                    },
                }
            )
    return entries


def _apply_ddp_overrides(*, config, overrides: Mapping[str, object]):
    updated_config = config
    if "run_name" in overrides:
        updated_config.run_name = str(overrides["run_name"])
    if "output_path" in overrides:
        updated_config.output_path = _resolve_repo_path(str(overrides["output_path"]))
    if "zeta" in overrides:
        updated_config.zeta = float(overrides["zeta"])
    if "origin" in overrides:
        updated_config.origin_node = int(overrides["origin"])
    if "destination" in overrides:
        updated_config.destination_node = int(overrides["destination"])
    updated_config.od_pair_index = None
    return updated_config


def _apply_gp3_overrides(*, config, overrides: Mapping[str, object]):
    updated_config = config
    if "run_name" in overrides:
        updated_config = replace(updated_config, run_name=str(overrides["run_name"]))
    if "output_path" in overrides:
        updated_config = replace(updated_config, output_path=_resolve_repo_path(str(overrides["output_path"])))
    if "zeta" in overrides:
        updated_config = replace(updated_config, zeta=float(overrides["zeta"]))
    if "origin" in overrides:
        updated_config = replace(updated_config, origin=int(overrides["origin"]))
    if "destination" in overrides:
        updated_config = replace(updated_config, destination=int(overrides["destination"]))
    return updated_config


def _apply_ctd_overrides(*, config, overrides: Mapping[str, object]):
    replace_kwargs: dict[str, object] = {}
    if "run_name" in overrides:
        replace_kwargs["run_name"] = str(overrides["run_name"])
    if "output_path" in overrides:
        replace_kwargs["output_path"] = _resolve_repo_path(str(overrides["output_path"]))
    if "seed" in overrides:
        replace_kwargs["seed"] = int(overrides["seed"])
    if "zeta" in overrides:
        replace_kwargs["zeta"] = float(overrides["zeta"])
    if "origin" in overrides:
        replace_kwargs["origin"] = int(overrides["origin"])
    if "destination" in overrides:
        replace_kwargs["destination"] = int(overrides["destination"])
    if not replace_kwargs:
        return config
    return replace(config, **replace_kwargs)


def _apply_segac_overrides(*, config: Mapping[str, object], overrides: Mapping[str, object]) -> dict[str, object]:
    updated_config = dict(config)
    if "run_name" in overrides:
        updated_config["run_name"] = str(overrides["run_name"])
    if "seed" in overrides:
        updated_config["seed"] = int(overrides["seed"])
    if "output_path" in overrides:
        output_mapping = dict(updated_config.get("output") or {})
        output_mapping["result_path"] = _resolve_repo_path(str(overrides["output_path"])).as_posix()
        updated_config["output"] = output_mapping
    if "origin" in overrides or "destination" in overrides:
        dataset_mapping = dict(updated_config.get("dataset") or {})
        if "origin" in overrides:
            dataset_mapping["origin"] = int(overrides["origin"])
        if "destination" in overrides:
            dataset_mapping["destination"] = int(overrides["destination"])
        updated_config["dataset"] = dataset_mapping
    return updated_config


def _apply_fma_overrides(*, config: Mapping[str, object], overrides: Mapping[str, object]) -> dict[str, object]:
    updated_config = dict(config)
    if "run_name" in overrides:
        updated_config["run_name"] = str(overrides["run_name"])
    if "seed" in overrides:
        updated_config["seed"] = int(overrides["seed"])
    if "origin" in overrides:
        updated_config["origin"] = int(overrides["origin"])
    if "destination" in overrides:
        updated_config["destination"] = int(overrides["destination"])
    if "kappa" in overrides:
        updated_config["kappa"] = float(overrides["kappa"])
    if "tf" in overrides:
        updated_config["tf"] = float(overrides["tf"])
    if "K" in overrides:
        updated_config["K"] = int(overrides["K"])
    if "output_path" in overrides:
        output_mapping = dict(updated_config.get("output") or {})
        output_mapping["result_path"] = _resolve_repo_path(str(overrides["output_path"])).as_posix()
        updated_config["output"] = output_mapping
    return updated_config


def _apply_gp4_overrides(*, config: Mapping[str, object], overrides: Mapping[str, object]) -> dict[str, object]:
    updated_config = dict(config)
    if "run_name" in overrides:
        updated_config["run_name"] = str(overrides["run_name"])
    if "seed" in overrides:
        updated_config["seed"] = int(overrides["seed"])
    if "zeta" in overrides:
        updated_config["zeta"] = float(overrides["zeta"])
    if "origin" in overrides:
        updated_config["origin"] = int(overrides["origin"])
    if "destination" in overrides:
        updated_config["destination"] = int(overrides["destination"])
    if "output_path" in overrides:
        output_mapping = dict(updated_config.get("output") or {})
        output_mapping["result_path"] = _resolve_repo_path(str(overrides["output_path"])).as_posix()
        updated_config["output"] = output_mapping
    return updated_config


def _apply_ge_ddrl_overrides(*, config: Mapping[str, object], overrides: Mapping[str, object]) -> dict[str, object]:
    updated_config = dict(config)
    if "run_name" in overrides:
        updated_config["run_name"] = str(overrides["run_name"])
    if "seed" in overrides:
        updated_config["seed"] = int(overrides["seed"])
    if "origin" in overrides:
        updated_config["origin"] = int(overrides["origin"])
    if "destination" in overrides:
        updated_config["destination"] = int(overrides["destination"])
    if "rsp_parameter" in overrides:
        updated_config["rsp_parameter"] = float(overrides["rsp_parameter"])
    if "output_path" in overrides:
        output_mapping = dict(updated_config.get("output") or {})
        output_mapping["result_path"] = _resolve_repo_path(str(overrides["output_path"])).as_posix()
        updated_config["output"] = output_mapping
    return updated_config


def _build_track_aggregates(*, track_name: str, rows: list[dict[str, object]]) -> dict[str, object] | None:
    if not rows:
        return None
    if track_name == "routing":
        project_groups = _group_rows(rows=rows, key_fn=lambda row: (str(row.get("project")),))
        project_zeta_groups = _group_rows(rows=rows, key_fn=lambda row: (str(row.get("project")), row.get("zeta")))
        return {
            "project_summaries": [
                _summarize_routing_group_rows(group_rows, project=group_key[0], zeta=None)
                for group_key, group_rows in sorted(project_groups.items())
            ],
            "project_zeta_summaries": [
                _summarize_routing_group_rows(group_rows, project=group_key[0], zeta=group_key[1])
                for group_key, group_rows in sorted(project_zeta_groups.items(), key=lambda item: (item[0][0], float(item[0][1])))
            ],
        }
    if track_name == "learning":
        project_groups = _group_rows(rows=rows, key_fn=lambda row: (str(row.get("project")),))
        return {
            "project_summaries": [
                _summarize_learning_group_rows(group_rows, project=group_key[0])
                for group_key, group_rows in sorted(project_groups.items())
            ],
        }
    if track_name == "fma":
        project_groups = _group_rows(rows=rows, key_fn=lambda row: (str(row.get("project")),))
        return {
            "project_summaries": [
                _summarize_routing_group_rows(group_rows, project=group_key[0], zeta=None)
                for group_key, group_rows in sorted(project_groups.items())
            ],
        }
    if track_name == "gp4":
        project_groups = _group_rows(rows=rows, key_fn=lambda row: (str(row.get("project")),))
        project_zeta_groups = _group_rows(rows=rows, key_fn=lambda row: (str(row.get("project")), row.get("zeta")))
        return {
            "project_summaries": [
                _summarize_routing_group_rows(group_rows, project=group_key[0], zeta=None)
                for group_key, group_rows in sorted(project_groups.items())
            ],
            "project_zeta_summaries": [
                _summarize_routing_group_rows(group_rows, project=group_key[0], zeta=group_key[1])
                for group_key, group_rows in sorted(project_zeta_groups.items(), key=lambda item: (item[0][0], float(item[0][1])))
            ],
        }
    if track_name == "ge_ddrl":
        project_groups = _group_rows(rows=rows, key_fn=lambda row: (str(row.get("project")),))
        return {
            "project_summaries": [
                _summarize_routing_group_rows(group_rows, project=group_key[0], zeta=None)
                for group_key, group_rows in sorted(project_groups.items())
            ],
        }
    project_groups = _group_rows(rows=rows, key_fn=lambda row: (str(row.get("project")),))
    project_metric_groups = _group_rows(rows=rows, key_fn=lambda row: (str(row.get("project")), str(row.get("metric_name"))))
    aggregates = {
        "project_summaries": [
            _summarize_generic_project_rows(group_rows, project=group_key[0])
            for group_key, group_rows in sorted(project_groups.items())
        ],
        "project_metric_summaries": [
            _summarize_shared_benchmark_group_rows(group_rows, project=group_key[0], metric_name=group_key[1])
            for group_key, group_rows in sorted(project_metric_groups.items())
        ],
    }
    if track_name == "siouxfalls_shared_v1":
        scientific_layers = _build_scientific_layer_summary(rows)
        aggregates["strict_mean_std_rsp_summary"] = scientific_layers["strict_mean_std_rsp"]
        aggregates["shared_on_time_view_summary"] = scientific_layers["shared_on_time_view"]
        aggregates["observation_only_summary"] = scientific_layers["observation_only"]
        aggregates["capability_portrait_rows"] = scientific_layers["capability_portrait"]
    return aggregates


def _group_rows(*, rows: list[dict[str, object]], key_fn):
    grouped: dict[tuple[object, ...], list[dict[str, object]]] = {}
    for row in rows:
        group_key = tuple(key_fn(row))
        grouped.setdefault(group_key, []).append(row)
    return grouped


def _summarize_routing_group_rows(rows: list[dict[str, object]], *, project: str, zeta: object) -> dict[str, object]:
    if not rows:
        raise ValueError("cannot summarize empty routing group")
    return {
        "project": project,
        "zeta": _float_or_none(zeta),
        "row_count": len(rows),
        "od_pair_count": len({(row.get("origin"), row.get("destination")) for row in rows}),
        "metric_name": str(rows[0].get("metric_name")),
        "mean_metric_value": _mean_present(row.get("metric_value") for row in rows),
        "std_metric_value": _std_present(row.get("metric_value") for row in rows),
        "mean_setup_time_s": _mean_present(row.get("setup_time_s") for row in rows),
        "mean_offline_time_s": _mean_present(row.get("offline_time_s") for row in rows),
        "mean_online_time_s": _mean_present(row.get("online_time_s") for row in rows),
        "mean_total_time_s": _mean_present(row.get("total_time_s") for row in rows),
        "mean_policy_fit_time_s": _mean_present(row.get("policy_fit_time_s") for row in rows),
        "mean_simulation_time_s": _mean_present(row.get("simulation_time_s") for row in rows),
    }


def _summarize_learning_group_rows(rows: list[dict[str, object]], *, project: str) -> dict[str, object]:
    if not rows:
        raise ValueError("cannot summarize empty learning group")
    training_devices = sorted(
        {str(row.get("training_device_resolved", row.get("resolved_device"))) for row in rows if row.get("resolved_device") is not None}
    )
    online_eval_devices = sorted(
        {str(row.get("online_eval_device_resolved")) for row in rows if row.get("online_eval_device_resolved") is not None}
    )
    return {
        "project": project,
        "row_count": len(rows),
        "seed_count": len({row.get("seed") for row in rows if row.get("seed") is not None}),
        "metric_name": str(rows[0].get("metric_name")),
        "mean_metric_value": _mean_present(row.get("metric_value") for row in rows),
        "std_metric_value": _std_present(row.get("metric_value") for row in rows),
        "mean_setup_time_s": _mean_present(row.get("setup_time_s") for row in rows),
        "std_setup_time_s": _std_present(row.get("setup_time_s") for row in rows),
        "mean_offline_time_s": _mean_present(row.get("offline_time_s") for row in rows),
        "std_offline_time_s": _std_present(row.get("offline_time_s") for row in rows),
        "mean_online_time_s": _mean_present(row.get("online_time_s") for row in rows),
        "std_online_time_s": _std_present(row.get("online_time_s") for row in rows),
        "mean_total_time_s": _mean_present(row.get("total_time_s") for row in rows),
        "std_total_time_s": _std_present(row.get("total_time_s") for row in rows),
        "mean_cpu_after_load_eval_time_s": _mean_present(row.get("cpu_after_load_eval_time_s") for row in rows),
        "training_devices": ", ".join(training_devices),
        "online_eval_devices": ", ".join(online_eval_devices),
    }


def _summarize_shared_benchmark_group_rows(
    rows: list[dict[str, object]],
    *,
    project: str,
    metric_name: str,
) -> dict[str, object]:
    if not rows:
        raise ValueError("cannot summarize empty shared benchmark group")
    return {
        "project": project,
        "metric_name": metric_name,
        "row_count": len(rows),
        "mean_metric_value": _mean_present(row.get("metric_value") for row in rows),
        "std_metric_value": _std_present(row.get("metric_value") for row in rows),
        "mean_offline_time_s": _mean_present(row.get("offline_time_s") for row in rows),
        "mean_total_time_s": _mean_present(row.get("total_time_s") for row in rows),
        "mean_ddp_policy_iterations": _mean_present(row.get("ddp_mean_policy_iterations") for row in rows),
        "evaluation_contracts": ", ".join(
            sorted({str(row.get("evaluation_contract")) for row in rows if row.get("evaluation_contract")})
        ),
        "time_contracts": ", ".join(
            sorted({str(row.get("time_contract")) for row in rows if row.get("time_contract")})
        ),
    }


def _summarize_generic_project_rows(rows: list[dict[str, object]], *, project: str) -> dict[str, object]:
    if not rows:
        raise ValueError("cannot summarize empty project group")
    return {
        "project": project,
        "row_count": len(rows),
        "metric_names": ", ".join(sorted({str(row.get("metric_name")) for row in rows if row.get("metric_name")})),
        "mean_metric_value": _mean_present(row.get("metric_value") for row in rows),
        "mean_offline_time_s": _mean_present(row.get("offline_time_s") for row in rows),
        "mean_online_time_s": _mean_present(row.get("online_time_s") for row in rows),
        "mean_total_time_s": _mean_present(row.get("total_time_s") for row in rows),
        "evaluation_contracts": ", ".join(
            sorted({str(row.get("evaluation_contract")) for row in rows if row.get("evaluation_contract")})
        ),
        "time_contracts": ", ".join(
            sorted({str(row.get("time_contract")) for row in rows if row.get("time_contract")})
        ),
    }


def _flatten_aggregate_rows(aggregates: Mapping[str, object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for section_name in (
        "project_summaries",
        "project_zeta_summaries",
        "project_metric_summaries",
        "strict_mean_std_rsp_summary",
        "shared_on_time_view_summary",
        "observation_only_summary",
        "capability_portrait_rows",
    ):
        section_rows = aggregates.get(section_name)
        if isinstance(section_rows, Mapping):
            section_rows = [section_rows]
        if not isinstance(section_rows, list):
            continue
        for row in section_rows:
            if not isinstance(row, Mapping):
                raise TypeError("aggregate row must be a mapping")
            flattened_row = {"section": section_name}
            flattened_row.update(dict(row))
            rows.append(flattened_row)
    return rows


def _build_total_table_rows(track_payloads: list[Mapping[str, object]]) -> list[dict[str, object]]:
    total_rows: list[dict[str, object]] = []
    for payload in track_payloads:
        rows = payload.get("rows")
        if not isinstance(rows, list):
            raise TypeError("comparison payload rows must be a list")
        for row in rows:
            if not isinstance(row, Mapping):
                raise TypeError("comparison total-table row must be a mapping")
            total_row = dict(row)
            total_row.setdefault("algorithm", row.get("variant"))
            total_row.setdefault("benchmark_name", payload.get("benchmark_name"))
            total_row.setdefault("benchmark_family", payload.get("benchmark_family"))
            total_row.setdefault("benchmark", payload.get("benchmark"))
            _annotate_metric_metadata(total_row)
            total_rows.append(total_row)
    return sorted(
        total_rows,
        key=lambda row: (
            str(row.get("track", "")),
            str(row.get("project", "")),
            str(row.get("run_name", "")),
        ),
    )


def _build_total_table_summary(total_rows: list[dict[str, object]]) -> dict[str, object]:
    track_groups = _group_rows(rows=total_rows, key_fn=lambda row: (str(row.get("track")),))
    benchmark_family_groups = _group_rows(
        rows=total_rows,
        key_fn=lambda row: (str(row.get("benchmark_family")) if row.get("benchmark_family") not in {None, ""} else "-",),
    )
    project_groups = _group_rows(rows=total_rows, key_fn=lambda row: (str(row.get("project")), str(row.get("track"))))
    benchmark_project_groups = _group_rows(
        rows=total_rows,
        key_fn=lambda row: (
            str(row.get("benchmark_family")) if row.get("benchmark_family") not in {None, ""} else "-",
            str(row.get("project")),
        ),
    )
    return {
        "track_summaries": [
            {
                "track": group_key[0],
                "benchmark_family": _single_distinct_value(group_rows, "benchmark_family"),
                "track_group": _single_distinct_value(group_rows, "track_group"),
                "paper_role": _single_distinct_value(group_rows, "paper_role"),
                "maturity_level": _single_distinct_value(group_rows, "maturity_level"),
                "row_count": len(group_rows),
                "projects": ", ".join(sorted({str(row.get("project")) for row in group_rows if row.get("project")})),
                "task_families": ", ".join(sorted({str(row.get("task_family")) for row in group_rows if row.get("task_family")})),
                "metric_names": ", ".join(sorted({str(row.get("metric_name")) for row in group_rows if row.get("metric_name")})),
                "primary_metric_names": ", ".join(
                    sorted({str(row.get("primary_metric_name")) for row in group_rows if row.get("primary_metric_name")})
                ),
                "benchmark_names": ", ".join(sorted({str(row.get("benchmark_name")) for row in group_rows if row.get("benchmark_name")})),
            }
            for group_key, group_rows in sorted(track_groups.items())
        ],
        "benchmark_family_summaries": [
            {
                "benchmark_family": group_key[0],
                "row_count": len(group_rows),
                "tracks": ", ".join(sorted({str(row.get("track")) for row in group_rows if row.get("track")})),
                "projects": ", ".join(sorted({str(row.get("project")) for row in group_rows if row.get("project")})),
                "task_families": ", ".join(sorted({str(row.get("task_family")) for row in group_rows if row.get("task_family")})),
                "metric_names": ", ".join(sorted({str(row.get("metric_name")) for row in group_rows if row.get("metric_name")})),
                "primary_metric_names": ", ".join(
                    sorted({str(row.get("primary_metric_name")) for row in group_rows if row.get("primary_metric_name")})
                ),
                "benchmark_names": ", ".join(sorted({str(row.get("benchmark_name")) for row in group_rows if row.get("benchmark_name")})),
            }
            for group_key, group_rows in sorted(benchmark_family_groups.items())
        ],
        "project_summaries": [
            {
                "project": group_key[0],
                "track": group_key[1],
                "benchmark_family": _single_distinct_value(group_rows, "benchmark_family"),
                "track_group": _single_distinct_value(group_rows, "track_group"),
                "paper_role": _single_distinct_value(group_rows, "paper_role"),
                "maturity_level": _single_distinct_value(group_rows, "maturity_level"),
                "row_count": len(group_rows),
                "task_families": ", ".join(sorted({str(row.get("task_family")) for row in group_rows if row.get("task_family")})),
                "metric_names": ", ".join(sorted({str(row.get("metric_name")) for row in group_rows if row.get("metric_name")})),
                "primary_metric_names": ", ".join(
                    sorted({str(row.get("primary_metric_name")) for row in group_rows if row.get("primary_metric_name")})
                ),
                "benchmark_names": ", ".join(sorted({str(row.get("benchmark_name")) for row in group_rows if row.get("benchmark_name")})),
                "mean_total_time_s": _mean_present(row.get("total_time_s") for row in group_rows),
                "evaluation_contracts": ", ".join(
                    sorted({str(row.get("evaluation_contract")) for row in group_rows if row.get("evaluation_contract")})
                ),
                "time_contracts": ", ".join(
                    sorted({str(row.get("time_contract")) for row in group_rows if row.get("time_contract")})
                ),
            }
            for group_key, group_rows in sorted(project_groups.items())
        ],
        "benchmark_project_summaries": [
            {
                "benchmark_family": group_key[0],
                "project": group_key[1],
                "row_count": len(group_rows),
                "tracks": ", ".join(sorted({str(row.get("track")) for row in group_rows if row.get("track")})),
                "task_families": ", ".join(sorted({str(row.get("task_family")) for row in group_rows if row.get("task_family")})),
                "metric_names": ", ".join(sorted({str(row.get("metric_name")) for row in group_rows if row.get("metric_name")})),
                "primary_metric_names": ", ".join(
                    sorted({str(row.get("primary_metric_name")) for row in group_rows if row.get("primary_metric_name")})
                ),
                "benchmark_names": ", ".join(sorted({str(row.get("benchmark_name")) for row in group_rows if row.get("benchmark_name")})),
                "mean_total_time_s": _mean_present(row.get("total_time_s") for row in group_rows),
                "evaluation_contracts": ", ".join(
                    sorted({str(row.get("evaluation_contract")) for row in group_rows if row.get("evaluation_contract")})
                ),
                "time_contracts": ", ".join(
                    sorted({str(row.get("time_contract")) for row in group_rows if row.get("time_contract")})
                ),
            }
            for group_key, group_rows in sorted(benchmark_project_groups.items())
        ],
        "scientific_layers": _build_scientific_layer_summary(total_rows),
    }


def _write_scientific_layer_artifacts(
    *,
    output_root: Path,
    generated_at: str,
    environment: object,
    total_rows: list[dict[str, object]],
    total_summary: Mapping[str, object],
) -> dict[str, dict[str, str]]:
    scientific_layers = total_summary.get("scientific_layers")
    if not isinstance(scientific_layers, Mapping):
        return {}
    artifacts: dict[str, dict[str, str]] = {}
    layer_names = ("strict_mean_std_rsp", "shared_on_time_view", "observation_only")
    for layer_name in layer_names:
        layer_rows = [row for row in total_rows if str(row.get("scientific_group_name")) == layer_name]
        layer_summary = scientific_layers.get(layer_name)
        artifacts[layer_name] = _write_scientific_layer_payload(
            output_root=output_root,
            layer_name=layer_name,
            generated_at=generated_at,
            environment=environment,
            rows=layer_rows,
            summary=layer_summary,
        )
    capability_rows = scientific_layers.get("capability_portrait")
    if isinstance(capability_rows, list):
        artifacts["capability_portrait"] = _write_scientific_layer_payload(
            output_root=output_root,
            layer_name="capability_portrait",
            generated_at=generated_at,
            environment=environment,
            rows=[dict(row) for row in capability_rows if isinstance(row, Mapping)],
            summary={"row_count": len(capability_rows), "group_name": "capability_portrait"},
        )
    return artifacts


def _write_scientific_layer_payload(
    *,
    output_root: Path,
    layer_name: str,
    generated_at: str,
    environment: object,
    rows: list[dict[str, object]],
    summary: object,
) -> dict[str, str]:
    json_path = output_root / f"comparison_total_table_{layer_name}.json"
    csv_path = output_root / f"comparison_total_table_{layer_name}.csv"
    _write_json(
        json_path,
        {
            "schema_version": SCHEMA_VERSION,
            "generated_at": generated_at,
            "environment": environment,
            "layer_name": layer_name,
            "rows": rows,
            "summary": summary,
        },
    )
    _write_csv(csv_path, rows)
    return {
        "json_path": str(json_path),
        "csv_path": str(csv_path),
    }


def _write_json(output_path: Path, payload: Mapping[str, object]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_csv(output_path: Path, rows: list[dict[str, object]]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    base_fields = [
        "schema_version",
        "track",
        "track_group",
        "paper_role",
        "maturity_level",
        "benchmark_name",
        "benchmark_family",
        "environment_name",
        "algorithm",
        "project",
        "variant",
        "task_family",
        "run_name",
        "scenario",
        "origin",
        "destination",
        "zeta",
        "budget_alpha",
        "seed",
        "requested_device",
        "resolved_device",
        "training_device_requested",
        "training_device_resolved",
        "online_eval_device_requested",
        "online_eval_device_resolved",
        "setup_time_s",
        "offline_time_s",
        "online_time_s",
        "train_time_s",
        "decision_time_s",
        "cpu_after_load_eval_time_s",
        "total_time_s",
        "status",
        "metric_name",
        "comparison_metric_name",
        "native_metric_name",
        "metric_direction",
        "metric_semantics",
        "scientific_group_kind",
        "scientific_group_name",
        "comparison_view_role",
        "strictly_comparable",
        "shared_metric_comparable",
        "capability_portrait_group",
        "metric_value",
        "primary_metric_name",
        "primary_metric_value",
        "empirical_mean",
        "empirical_std",
        "empirical_t_alpha",
        "empirical_sota_at_T",
        "empirical_mean_std_objective",
        "prior_knowledge",
        "output_type",
        "supports_unseen_destination",
        "paper_supports_unseen_destination",
        "reproduction_supports_unseen_destination",
        "capability_mismatch_note",
        "supports_dynamic_policy",
        "project_specific_metric_name",
        "project_specific_metric_value",
        "episodes_to_within_1pct",
        "best_metric",
        "episodes_ran",
        "config_path",
    ]
    extra_fields = sorted({key for row in rows for key in row.keys() if key not in base_fields})
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=base_fields + extra_fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _load_yaml_mapping(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError("comparison config does not exist: %s" % path)
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle) or {}
    if not isinstance(payload, dict):
        raise TypeError("comparison config must be a mapping: %s" % path)
    return payload


def _resolve_repo_path(raw_path: str | Path) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    return (REPO_ROOT / path).resolve()


def _package_version(distribution_name: str) -> str | None:
    try:
        return metadata.version(distribution_name)
    except metadata.PackageNotFoundError:
        return None


def _format_float(value: object) -> str:
    if value is None:
        return "-"
    return f"{float(value):.6f}"


def _format_od(origin: object, destination: object) -> str:
    if origin is None or destination is None:
        return "-"
    return f"{int(origin)}->{int(destination)}"


def _format_scalar(value: object) -> str:
    if value is None:
        return "-"
    return str(value)


def _format_zeta_label(zeta: float) -> str:
    return ("%g" % zeta).replace(".", "p")


def _single_distinct_value(rows: list[dict[str, object]], field_name: str) -> str | None:
    present_values = sorted({str(row.get(field_name)) for row in rows if row.get(field_name) not in {None, ""}})
    if not present_values:
        return None
    if len(present_values) == 1:
        return present_values[0]
    return ", ".join(present_values)


def _mapping_or_empty(value: object) -> dict[str, object]:
    if value is None:
        return {}
    if not isinstance(value, Mapping):
        raise TypeError("expected mapping")
    return dict(value)


def _float_or_none(value: object) -> float | None:
    if value is None:
        return None
    return float(value)


def _mean_present(values) -> float | None:
    present_values = [float(value) for value in values if value is not None]
    if not present_values:
        return None
    return sum(present_values) / len(present_values)


def _build_scientific_layer_summary(rows: list[dict[str, object]]) -> dict[str, object]:
    scientific_rows = [
        row
        for row in rows
        if str(row.get("capability_portrait_group") or "") == "siouxfalls_shared_v1_all_projects"
    ]
    capability_groups = _group_rows(rows=scientific_rows, key_fn=lambda row: (str(row.get("project")),))
    return {
        "strict_mean_std_rsp": _summarize_scientific_group_rows(
            [row for row in scientific_rows if str(row.get("scientific_group_name")) == "strict_mean_std_rsp"],
            scientific_group_name="strict_mean_std_rsp",
        ),
        "shared_on_time_view": _summarize_scientific_group_rows(
            [row for row in scientific_rows if str(row.get("scientific_group_name")) == "shared_on_time_view"],
            scientific_group_name="shared_on_time_view",
        ),
        "observation_only": _summarize_scientific_group_rows(
            [row for row in scientific_rows if str(row.get("scientific_group_name")) == "observation_only"],
            scientific_group_name="observation_only",
        ),
        "capability_portrait": [
            _summarize_capability_portrait_rows(group_rows, project=group_key[0])
            for group_key, group_rows in sorted(capability_groups.items())
        ],
    }


def _summarize_scientific_group_rows(
    rows: list[dict[str, object]],
    *,
    scientific_group_name: str,
) -> dict[str, object]:
    if not rows:
        return {
            "scientific_group_name": scientific_group_name,
            "scientific_group_kind": None,
            "row_count": 0,
            "projects": "",
            "task_families": "",
            "primary_metric_names": "",
            "evaluation_contracts": "",
            "time_contracts": "",
            "comparison_view_roles": "",
            "strictly_comparable_projects": "",
            "shared_metric_comparable_projects": "",
            "reason": None,
        }
    reason_by_group = {
        "strict_mean_std_rsp": "Strict Mean-Std RSP leaderboard; compare only the shared empirical mean-plus-zeta-std objective rows.",
        "shared_on_time_view": "Shared on-time view over `empirical_sota_at_T`; `SEGAC_R` and `GP4_R` are the SOTA-style core rows, while `GE_DDRL_R` remains a Universal context row.",
        "observation_only": "Observation-only bucket for heterogeneous objective or task-contract rows that should remain visible without being ranked together.",
    }
    return {
        "scientific_group_name": scientific_group_name,
        "scientific_group_kind": _single_distinct_value(rows, "scientific_group_kind"),
        "row_count": len(rows),
        "projects": ", ".join(sorted({str(row.get("project")) for row in rows if row.get("project")})),
        "task_families": ", ".join(sorted({str(row.get("task_family")) for row in rows if row.get("task_family")})),
        "primary_metric_names": ", ".join(
            sorted({str(row.get("primary_metric_name")) for row in rows if row.get("primary_metric_name")})
        ),
        "evaluation_contracts": ", ".join(
            sorted({str(row.get("evaluation_contract")) for row in rows if row.get("evaluation_contract")})
        ),
        "time_contracts": ", ".join(
            sorted({str(row.get("time_contract")) for row in rows if row.get("time_contract")})
        ),
        "comparison_view_roles": ", ".join(
            sorted({str(row.get("comparison_view_role")) for row in rows if row.get("comparison_view_role")})
        ),
        "strictly_comparable_projects": ", ".join(
            sorted({str(row.get("project")) for row in rows if row.get("strictly_comparable")})
        ),
        "shared_metric_comparable_projects": ", ".join(
            sorted({str(row.get("project")) for row in rows if row.get("shared_metric_comparable")})
        ),
        "reason": reason_by_group.get(scientific_group_name),
    }


def _summarize_capability_portrait_rows(rows: list[dict[str, object]], *, project: str) -> dict[str, object]:
    if not rows:
        raise ValueError("cannot summarize empty capability portrait row")
    row = rows[0]
    return {
        "project": project,
        "task_family": row.get("task_family"),
        "comparison_view_role": row.get("comparison_view_role"),
        "prior_knowledge": row.get("prior_knowledge"),
        "output_type": row.get("output_type"),
        "supports_dynamic_policy": row.get("supports_dynamic_policy"),
        "supports_unseen_destination": row.get("supports_unseen_destination"),
        "paper_supports_unseen_destination": row.get("paper_supports_unseen_destination"),
        "reproduction_supports_unseen_destination": row.get("reproduction_supports_unseen_destination"),
        "capability_mismatch_note": row.get("capability_mismatch_note"),
        "primary_metric_name": row.get("primary_metric_name"),
        "evaluation_contract": row.get("evaluation_contract"),
        "time_contract": row.get("time_contract"),
        "scientific_group_name": row.get("scientific_group_name"),
    }


def _std_present(values) -> float | None:
    present_values = [float(value) for value in values if value is not None]
    if not present_values:
        return None
    mean_value = sum(present_values) / len(present_values)
    variance = sum((value - mean_value) ** 2 for value in present_values) / len(present_values)
    return variance ** 0.5
