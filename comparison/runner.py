from __future__ import annotations

import csv
import json
import platform
import sys
from dataclasses import replace
from datetime import datetime
from importlib import import_module, metadata
from pathlib import Path
from typing import Any, Mapping

import yaml

from comparison.mappers import SCHEMA_VERSION, map_project_result


REPO_ROOT = Path(__file__).resolve().parents[1]


def run_track_config(track_config_path: str | Path) -> dict[str, object]:
    config_path = _resolve_repo_path(track_config_path)
    raw_config = _load_yaml_mapping(config_path)
    track_name = str(raw_config["track"])
    benchmark_name = raw_config.get("benchmark_name")
    entries = _resolve_track_entries(raw_config=raw_config, config_path=config_path)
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

    rows: list[dict[str, object]] = []
    for entry in entries:
        if not isinstance(entry, Mapping):
            raise TypeError("comparison entry must be a mapping")
        project = str(entry["project"])
        project_config_path = _resolve_repo_path(entry["config_path"])
        result = _execute_project_entry(
            project=project,
            config_path=project_config_path,
            overrides=_mapping_or_empty(entry.get("overrides")),
        )
        entry_rows = map_project_result(
            track=track_name,
            project=project,
            config_path=project_config_path,
            result=result,
        )
        row_metadata = _mapping_or_empty(entry.get("row_metadata"))
        if row_metadata:
            for row in entry_rows:
                row.update(row_metadata)
        if benchmark_name is not None:
            for row in entry_rows:
                row["benchmark_name"] = str(benchmark_name)
        rows.extend(entry_rows)

    aggregates = _build_track_aggregates(track_name=track_name, rows=rows)

    payload = {
        "schema_version": SCHEMA_VERSION,
        "track": track_name,
        "benchmark_name": benchmark_name,
        "description": raw_config.get("description"),
        "benchmark": raw_config.get("benchmark"),
        "environment_name": raw_config.get("environment_name", "wangdao"),
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "environment": collect_environment_metadata(),
        "rows": rows,
        "aggregates": aggregates,
    }
    _write_json(json_path, payload)
    _write_csv(csv_path, rows)
    payload["json_path"] = str(json_path)
    payload["csv_path"] = str(csv_path)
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
    review_path = resolved_output_root / "comparison_review.md"
    total_table_json_path = resolved_output_root / "comparison_total_table.json"
    total_table_csv_path = resolved_output_root / "comparison_total_table.csv"
    total_review_path = resolved_output_root / "comparison_total_review.md"
    total_rows = _build_total_table_rows(track_payloads)
    total_summary = _build_total_table_summary(total_rows)

    index_payload = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "environment": track_payloads[0].get("environment"),
        "tracks": [
            {
                "track": payload.get("track"),
                "benchmark_name": payload.get("benchmark_name"),
                "benchmark": payload.get("benchmark"),
                "json_path": payload.get("json_path"),
                "csv_path": payload.get("csv_path"),
                "summary_json_path": payload.get("summary_json_path"),
                "summary_csv_path": payload.get("summary_csv_path"),
                "row_count": len(payload.get("rows", [])),
            }
            for payload in track_payloads
        ],
        "total_table": {
            "json_path": str(total_table_json_path),
            "csv_path": str(total_table_csv_path),
            "review_path": str(total_review_path),
            "row_count": len(total_rows),
        },
    }
    _write_json(index_path, index_payload)
    review_path.parent.mkdir(parents=True, exist_ok=True)
    review_path.write_text(_build_review_markdown(track_payloads), encoding="utf-8")
    _write_json(
        total_table_json_path,
        {
            "schema_version": SCHEMA_VERSION,
            "generated_at": index_payload["generated_at"],
            "environment": index_payload["environment"],
            "rows": total_rows,
            "summary": total_summary,
        },
    )
    _write_csv(total_table_csv_path, total_rows)
    total_review_path.write_text(
        _build_total_review_markdown(track_payloads=track_payloads, total_rows=total_rows, total_summary=total_summary),
        encoding="utf-8",
    )
    return {
        "index_path": str(index_path),
        "review_path": str(review_path),
        "total_table_json_path": str(total_table_json_path),
        "total_table_csv_path": str(total_table_csv_path),
        "total_review_path": str(total_review_path),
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
        "- Environment name: `wangdao`",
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
            lines.append(f"- `{payload.get('track')}` (`{benchmark_name}`): {payload.get('benchmark')}")
        else:
            lines.append(f"- `{payload.get('track')}`: {payload.get('benchmark')}")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- No unified total score is reported because track-level metrics are not directly comparable.",
            "- `FMA_R` now runs as a dedicated probability-style track with `prob_true` as the public comparison metric; it is not merged into the `competitive_ratio` routing table.",
            "- `DDP_R` routing rows now explicitly record `setup_time_s`, `policy_fit_time_s`, `simulation_time_s`, `evaluation_contract`, and `simulation_episodes` so the Monte Carlo evaluation stage is auditable.",
            "- `GP3_R` currently reports no separate online time because the public single-run path is a single solve stage. Routing outputs now also record `dataset_mode`, `covariance_mode`, `evaluation_contract`, and `time_contract` to make that contract explicit.",
            "- `CTD_R` now exposes a post-train `success_rate` for comparison, but it is still a fixed-path Monte Carlo audit under a LET-derived budget rather than the exact same training semantics used by `SEGAC_R`.",
            "- `SEGAC_R` public learning timing still uses the CPU-only comparison path. Hardware-inspection runs such as `auto/cuda` remain outside the official learning benchmark.",
            "- `GE_DDRL_R` public rows use the repository-aligned `training_core` path and report `success_rate` under a training-plus-evaluation contract; these rows should not be read as identical to `CTD_R` or `SEGAC_R` learning semantics.",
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
        "- Compare rows only when `benchmark_name`, `metric_name`, `dataset_mode`, `evaluation_contract`, and `time_contract` are compatible.",
        f"- Row count: `{len(total_rows)}`",
        f"- Python: `{environment.get('python_version', 'unknown')}`",
        "",
        "## Track Summary",
        "",
        "| track | projects | rows | metrics | benchmarks |",
        "| --- | --- | --- | --- | --- |",
    ]
    track_summaries = total_summary.get("track_summaries")
    if isinstance(track_summaries, list):
        for row in track_summaries:
            if not isinstance(row, Mapping):
                raise TypeError("total track summary row must be a mapping")
            lines.append(
                "| {track} | {projects} | {row_count} | {metrics} | {benchmarks} |".format(
                    track=row.get("track"),
                    projects=row.get("projects"),
                    row_count=row.get("row_count"),
                    metrics=row.get("metric_names") or "-",
                    benchmarks=row.get("benchmark_names") or "-",
                )
            )
    lines.extend(
        [
            "",
            "## Project Summary",
            "",
            "| project | track | rows | metrics | mean_total_s | evaluation_contracts | time_contracts |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    project_summaries = total_summary.get("project_summaries")
    if isinstance(project_summaries, list):
        for row in project_summaries:
            if not isinstance(row, Mapping):
                raise TypeError("total project summary row must be a mapping")
            lines.append(
                "| {project} | {track} | {row_count} | {metrics} | {mean_total} | {eval_contracts} | {time_contracts} |".format(
                    project=row.get("project"),
                    track=row.get("track"),
                    row_count=row.get("row_count"),
                    metrics=row.get("metric_names") or "-",
                    mean_total=_format_float(row.get("mean_total_time_s")),
                    eval_contracts=row.get("evaluation_contracts") or "-",
                    time_contracts=row.get("time_contracts") or "-",
                )
            )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- Read `metric_name` before reading `metric_value`; this table does not normalize across projects.",
            "- Read `benchmark_name` before comparing rows from different tracks; the total table keeps one shared index across multiple benchmark contracts.",
            "- Read `evaluation_contract` and `time_contract` before comparing time numbers across projects.",
            "",
        ]
    )
    return "\n".join(lines) + "\n"


def _render_track_section(payload: Mapping[str, object]) -> list[str]:
    rows = payload.get("rows")
    if not isinstance(rows, list):
        raise TypeError("comparison payload rows must be a list")
    lines = [f"## {str(payload.get('track', 'track')).title()} Track", ""]
    lines.append("| project | variant | scenario | od | seed | zeta | budget_alpha | setup_s | offline_s | online_s | total_s | metric | device | status |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for row in rows:
        if not isinstance(row, Mapping):
            raise TypeError("comparison row must be a mapping")
        lines.append(
            "| {project} | {variant} | {scenario} | {od} | {seed} | {zeta} | {budget_alpha} | {setup} | {offline} | {online} | {total} | {metric_name}={metric_value} | {device} | {status} |".format(
                project=row.get("project"),
                variant=row.get("variant"),
                scenario=row.get("scenario"),
                od=_format_od(row.get("origin"), row.get("destination")),
                seed=_format_scalar(row.get("seed")),
                zeta=_format_scalar(row.get("zeta")),
                budget_alpha=_format_scalar(row.get("budget_alpha")),
                setup=_format_float(row.get("setup_time_s")),
                metric_name=row.get("metric_name"),
                metric_value=_format_float(row.get("metric_value")),
                offline=_format_float(row.get("offline_time_s")),
                online=_format_float(row.get("online_time_s")),
                total=_format_float(row.get("total_time_s")),
                device=row.get("resolved_device"),
                status=row.get("status"),
            )
        )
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
            lines.append("- `FMA_R` timing contract: `offline_time_s` covers reproduction solve time only, while `total_time_s` includes both baseline reference time and reproduction solve time.")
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
            lines.append("- `solve-only interpretation` should read `mean_offline_time_s` as RFMA reproduction time.")
            lines.append("- `full-audit interpretation` should read `mean_total_time_s`, which includes the original baseline reference pass.")
            lines.append("")
    if str(payload.get("track")) == "learning":
        aggregates = payload.get("aggregates")
        if isinstance(aggregates, Mapping):
            project_rows = aggregates.get("project_summaries")
            if isinstance(project_rows, list) and project_rows:
                lines.append("### Learning Project Summary")
                lines.append("")
                lines.append("| project | rows | seeds | metric | metric_mean | metric_std | mean_offline_s | std_offline_s | mean_total_s | std_total_s | devices |")
                lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
                for row in project_rows:
                    if not isinstance(row, Mapping):
                        raise TypeError("learning project summary row must be a mapping")
                    lines.append(
                        "| {project} | {row_count} | {seed_count} | {metric_name} | {metric_mean} | {metric_std} | {offline_mean} | {offline_std} | {total_mean} | {total_std} | {devices} |".format(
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
                            devices=row.get("resolved_devices") or "-",
                        )
                    )
                lines.append("")
            lines.append("- `CTD_R success_rate` and `SEGAC_R mean_score` are aligned post-train comparison metrics, but they are not identical training semantics.")
            lines.append("- Official learning timing conclusions should read the CPU-only `SEGAC_R` rows and the seed-aggregated summary, not any single best seed.")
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
    return None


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
    resolved_devices = sorted({str(row.get("resolved_device")) for row in rows if row.get("resolved_device") is not None})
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
        "resolved_devices": ", ".join(resolved_devices),
    }


def _flatten_aggregate_rows(aggregates: Mapping[str, object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for section_name in ("project_summaries", "project_zeta_summaries"):
        section_rows = aggregates.get(section_name)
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
            total_row.setdefault("benchmark", payload.get("benchmark"))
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
    project_groups = _group_rows(rows=total_rows, key_fn=lambda row: (str(row.get("project")), str(row.get("track"))))
    return {
        "track_summaries": [
            {
                "track": group_key[0],
                "row_count": len(group_rows),
                "projects": ", ".join(sorted({str(row.get("project")) for row in group_rows if row.get("project")})),
                "metric_names": ", ".join(sorted({str(row.get("metric_name")) for row in group_rows if row.get("metric_name")})),
                "benchmark_names": ", ".join(sorted({str(row.get("benchmark_name")) for row in group_rows if row.get("benchmark_name")})),
            }
            for group_key, group_rows in sorted(track_groups.items())
        ],
        "project_summaries": [
            {
                "project": group_key[0],
                "track": group_key[1],
                "row_count": len(group_rows),
                "metric_names": ", ".join(sorted({str(row.get("metric_name")) for row in group_rows if row.get("metric_name")})),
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
    }


def _write_json(output_path: Path, payload: Mapping[str, object]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_csv(output_path: Path, rows: list[dict[str, object]]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    base_fields = [
        "schema_version",
        "track",
        "benchmark_name",
        "algorithm",
        "project",
        "variant",
        "run_name",
        "scenario",
        "origin",
        "destination",
        "zeta",
        "budget_alpha",
        "seed",
        "requested_device",
        "resolved_device",
        "setup_time_s",
        "offline_time_s",
        "online_time_s",
        "total_time_s",
        "status",
        "metric_name",
        "metric_value",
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


def _std_present(values) -> float | None:
    present_values = [float(value) for value in values if value is not None]
    if not present_values:
        return None
    mean_value = sum(present_values) / len(present_values)
    variance = sum((value - mean_value) ** 2 for value in present_values) / len(present_values)
    return variance ** 0.5
