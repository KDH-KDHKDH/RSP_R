from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Sequence

import pandas as pd


REPO_ROOT = Path(__file__).resolve().parents[1]
PROJECT_REPORT_GLOB = "*_R/artifacts/official/benchmarks/*/*/benchmark_report.json"
COMPARISON_OUTPUT_GLOB = "comparison/outputs/*.json"

PROJECT_REPORT_COLUMNS = [
    "project",
    "benchmark_name",
    "benchmark_family",
    "dataset_family",
    "report_kind",
    "is_aggregate",
    "row_index",
    "row_count",
    "run_name",
    "scenario",
    "task_family",
    "algorithm",
    "variant",
    "status",
    "primary_metric_name",
    "primary_metric_value",
    "metric_name",
    "metric_value",
    "comparison_metric_name",
    "metric_direction",
    "metric_semantics",
    "record_count",
    "od_pair_count",
    "environment_name",
    "requested_device",
    "resolved_device",
    "training_device_requested",
    "training_device_resolved",
    "online_eval_device_requested",
    "online_eval_device_resolved",
    "config_path",
    "result_path",
    "log_path",
    "report_path",
    "report_exists",
    "result_exists",
    "log_exists",
    "report_mtime",
    "report_mtime_iso",
    "result_mtime",
    "result_mtime_iso",
    "log_mtime",
    "log_mtime_iso",
    "latest_artifact_time",
    "latest_artifact_time_iso",
]

COMPARISON_TRACK_COLUMNS = [
    "track",
    "benchmark_name",
    "benchmark_family",
    "generated_at",
    "generated_at_dt",
    "row_count",
    "project_count",
    "projects",
    "json_path",
    "json_exists",
    "json_mtime",
    "json_mtime_iso",
]

OVERVIEW_COLUMNS = [
    "project",
    "dataset_family",
    "benchmark_name",
    "run_name",
    "status",
    "primary_metric_name",
    "primary_metric_value",
    "latest_artifact_time_iso",
    "result_exists",
    "log_exists",
    "report_path",
]

BENCHMARK_COMPARISON_COLUMNS = [
    "project",
    "task_family",
    "run_name",
    "status",
    "primary_metric_name",
    "primary_metric_value",
    "metric_name",
    "metric_value",
    "latest_artifact_time_iso",
    "requested_device",
    "resolved_device",
    "report_path",
]

PROJECT_HISTORY_COLUMNS = [
    "benchmark_name",
    "dataset_family",
    "run_name",
    "status",
    "primary_metric_name",
    "primary_metric_value",
    "latest_artifact_time_iso",
    "result_exists",
    "log_exists",
    "report_path",
]


def build_project_report_catalog(repo_root: str | Path | None = None) -> pd.DataFrame:
    resolved_repo_root = _resolve_repo_root(repo_root)
    rows: list[dict[str, object]] = []
    for report_path in sorted(resolved_repo_root.glob(PROJECT_REPORT_GLOB)):
        rows.extend(_project_report_rows(report_path=report_path, repo_root=resolved_repo_root))
    return _finalize_frame(rows, PROJECT_REPORT_COLUMNS, sort_columns=["latest_artifact_time", "project", "benchmark_name"])


def latest_project_reports(
    catalog: pd.DataFrame,
    *,
    group_keys: Sequence[str] = ("project", "benchmark_name"),
) -> pd.DataFrame:
    frame = _coerce_frame(catalog, PROJECT_REPORT_COLUMNS)
    if frame.empty:
        return frame
    sort_columns = list(group_keys) + ["latest_artifact_time", "report_mtime", "row_index"]
    ascending = [True] * len(group_keys) + [False, False, False]
    ordered = frame.sort_values(sort_columns, ascending=ascending, kind="mergesort")
    deduplicated = ordered.drop_duplicates(subset=list(group_keys), keep="first")
    return deduplicated.reset_index(drop=True)


def build_latest_overview(catalog: pd.DataFrame) -> pd.DataFrame:
    latest = latest_project_reports(catalog, group_keys=("project",))
    return _select_columns(latest, OVERVIEW_COLUMNS)


def build_status_matrix(
    catalog: pd.DataFrame,
    *,
    benchmark_order: Sequence[str] | None = None,
) -> pd.DataFrame:
    latest = latest_project_reports(catalog)
    if latest.empty:
        return pd.DataFrame(columns=["project"])
    matrix_source = latest.copy()
    matrix_source["status_with_time"] = (
        matrix_source["status"].fillna("unknown")
        + " @ "
        + matrix_source["latest_artifact_time_iso"].fillna("missing")
    )
    pivot = matrix_source.pivot(index="project", columns="benchmark_name", values="status_with_time")
    ordered_columns = list(pivot.columns)
    if benchmark_order:
        ordered_columns = [name for name in benchmark_order if name in pivot.columns] + [
            name for name in pivot.columns if name not in benchmark_order
        ]
    pivot = pivot.reindex(columns=ordered_columns)
    return pivot.reset_index()


def build_benchmark_comparison(
    catalog: pd.DataFrame,
    *,
    benchmark_name: str,
    latest_only: bool = True,
) -> pd.DataFrame:
    frame = latest_project_reports(catalog) if latest_only else _coerce_frame(catalog, PROJECT_REPORT_COLUMNS)
    filtered = frame.loc[frame["benchmark_name"] == benchmark_name].copy()
    filtered = filtered.sort_values(["project", "latest_artifact_time"], ascending=[True, False], kind="mergesort")
    return _select_columns(filtered, BENCHMARK_COMPARISON_COLUMNS)


def build_project_history(
    catalog: pd.DataFrame,
    *,
    project: str,
    limit: int | None = None,
) -> pd.DataFrame:
    frame = _coerce_frame(catalog, PROJECT_REPORT_COLUMNS)
    filtered = frame.loc[frame["project"] == project].copy()
    filtered = filtered.sort_values(
        ["latest_artifact_time", "benchmark_name", "run_name"],
        ascending=[False, True, True],
        kind="mergesort",
    )
    if limit is not None:
        filtered = filtered.head(limit)
    return _select_columns(filtered, PROJECT_HISTORY_COLUMNS)


def build_comparison_track_catalog(repo_root: str | Path | None = None) -> pd.DataFrame:
    resolved_repo_root = _resolve_repo_root(repo_root)
    rows: list[dict[str, object]] = []
    for output_path in sorted(resolved_repo_root.glob(COMPARISON_OUTPUT_GLOB)):
        payload = _read_json(output_path)
        if not isinstance(payload, Mapping):
            continue
        track = payload.get("track")
        track_rows = payload.get("rows")
        if not track or not isinstance(track_rows, list):
            continue
        generated_at = _timestamp_from_iso(payload.get("generated_at"))
        projects = sorted(
            {
                str(row.get("project"))
                for row in track_rows
                if isinstance(row, Mapping) and row.get("project") is not None
            }
        )
        output_mtime = _timestamp_from_path(output_path)
        rows.append(
            {
                "track": str(track),
                "benchmark_name": payload.get("benchmark_name"),
                "benchmark_family": payload.get("benchmark_family"),
                "generated_at": payload.get("generated_at"),
                "generated_at_dt": generated_at,
                "row_count": len(track_rows),
                "project_count": len(projects),
                "projects": ", ".join(projects),
                "json_path": str(output_path),
                "json_exists": output_path.exists(),
                "json_mtime": output_mtime,
                "json_mtime_iso": _isoformat_timestamp(output_mtime),
            }
        )
    return _finalize_frame(rows, COMPARISON_TRACK_COLUMNS, sort_columns=["generated_at_dt", "track"])


def _project_report_rows(*, report_path: Path, repo_root: Path) -> list[dict[str, object]]:
    payload = _read_json(report_path)
    if not isinstance(payload, Mapping):
        raise TypeError(f"benchmark report must be a mapping: {report_path}")
    benchmark_rows = payload.get("benchmark_rows")
    if not isinstance(benchmark_rows, list) or not benchmark_rows:
        raise ValueError(f"benchmark report missing non-empty benchmark_rows: {report_path}")
    result_path = _resolve_payload_path(payload.get("result_path"), repo_root)
    log_path = _resolve_payload_path(payload.get("log_path"), repo_root)
    report_mtime = _timestamp_from_path(report_path)
    result_mtime = _timestamp_from_path(result_path)
    log_mtime = _timestamp_from_path(log_path)
    latest_artifact_time = _latest_timestamp(report_mtime, result_mtime, log_mtime)
    rows: list[dict[str, object]] = []
    for row_index, benchmark_row in enumerate(benchmark_rows):
        if not isinstance(benchmark_row, Mapping):
            raise TypeError(f"benchmark row must be a mapping: {report_path}")
        benchmark_name = _pick_value(benchmark_row, payload, key="benchmark_name")
        benchmark_family = _pick_value(benchmark_row, payload, key="benchmark_family")
        dataset_family = _infer_dataset_family(
            benchmark_name=benchmark_name,
            benchmark_family=benchmark_family,
            scenario=_pick_value(benchmark_row, payload, key="scenario"),
            run_name=_pick_value(benchmark_row, payload, key="run_name"),
            report_path=report_path,
        )
        rows.append(
            {
                "project": _pick_value(benchmark_row, payload, key="project"),
                "benchmark_name": benchmark_name,
                "benchmark_family": benchmark_family,
                "dataset_family": dataset_family,
                "report_kind": payload.get("report_kind"),
                "is_aggregate": bool(payload.get("is_aggregate", False)),
                "row_index": row_index,
                "row_count": len(benchmark_rows),
                "run_name": _pick_value(benchmark_row, payload, key="run_name"),
                "scenario": _pick_value(benchmark_row, payload, key="scenario"),
                "task_family": _pick_value(benchmark_row, payload, key="task_family"),
                "algorithm": benchmark_row.get("algorithm"),
                "variant": benchmark_row.get("variant"),
                "status": benchmark_row.get("status"),
                "primary_metric_name": benchmark_row.get("primary_metric_name"),
                "primary_metric_value": benchmark_row.get("primary_metric_value"),
                "metric_name": benchmark_row.get("metric_name"),
                "metric_value": benchmark_row.get("metric_value"),
                "comparison_metric_name": benchmark_row.get("comparison_metric_name"),
                "metric_direction": benchmark_row.get("metric_direction"),
                "metric_semantics": benchmark_row.get("metric_semantics"),
                "record_count": benchmark_row.get("record_count"),
                "od_pair_count": benchmark_row.get("od_pair_count"),
                "environment_name": benchmark_row.get("environment_name"),
                "requested_device": benchmark_row.get("requested_device"),
                "resolved_device": benchmark_row.get("resolved_device"),
                "training_device_requested": benchmark_row.get("training_device_requested"),
                "training_device_resolved": benchmark_row.get("training_device_resolved"),
                "online_eval_device_requested": benchmark_row.get("online_eval_device_requested"),
                "online_eval_device_resolved": benchmark_row.get("online_eval_device_resolved"),
                "config_path": benchmark_row.get("config_path"),
                "result_path": None if result_path is None else str(result_path),
                "log_path": None if log_path is None else str(log_path),
                "report_path": str(report_path),
                "report_exists": report_path.exists(),
                "result_exists": False if result_path is None else result_path.exists(),
                "log_exists": False if log_path is None else log_path.exists(),
                "report_mtime": report_mtime,
                "report_mtime_iso": _isoformat_timestamp(report_mtime),
                "result_mtime": result_mtime,
                "result_mtime_iso": _isoformat_timestamp(result_mtime),
                "log_mtime": log_mtime,
                "log_mtime_iso": _isoformat_timestamp(log_mtime),
                "latest_artifact_time": latest_artifact_time,
                "latest_artifact_time_iso": _isoformat_timestamp(latest_artifact_time),
            }
        )
    return rows


def _pick_value(*mappings: Mapping[str, object], key: str) -> object:
    for mapping in mappings:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return None


def _infer_dataset_family(
    *,
    benchmark_name: object,
    benchmark_family: object,
    scenario: object,
    run_name: object,
    report_path: Path,
) -> str:
    combined = " ".join(
        str(value).lower()
        for value in (benchmark_name, benchmark_family, scenario, run_name, report_path.as_posix())
        if value is not None
    )
    if "sioux" in combined:
        return "siouxfalls"
    if "chengdu" in combined:
        return "chengdu"
    if "anaheim" in combined:
        return "anaheim"
    return "unknown"


def _resolve_repo_root(repo_root: str | Path | None) -> Path:
    if repo_root is None:
        return REPO_ROOT
    return Path(repo_root).resolve()


def _resolve_payload_path(value: object, repo_root: Path) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        return None
    path = Path(value)
    return path if path.is_absolute() else (repo_root / path).resolve()


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _timestamp_from_path(path: Path | None) -> pd.Timestamp | None:
    if path is None or not path.exists():
        return None
    return pd.Timestamp(datetime.fromtimestamp(path.stat().st_mtime))


def _timestamp_from_iso(value: object) -> pd.Timestamp | None:
    if not isinstance(value, str) or not value.strip():
        return None
    return pd.Timestamp(value)


def _latest_timestamp(*timestamps: pd.Timestamp | None) -> pd.Timestamp | None:
    valid_timestamps = [timestamp for timestamp in timestamps if timestamp is not None]
    if not valid_timestamps:
        return None
    return max(valid_timestamps)


def _isoformat_timestamp(value: pd.Timestamp | None) -> str | None:
    if value is None:
        return None
    return value.isoformat(timespec="seconds")


def _coerce_frame(frame: pd.DataFrame, columns: Sequence[str]) -> pd.DataFrame:
    if frame.empty:
        return pd.DataFrame(columns=list(columns))
    coerced = frame.copy()
    for column in columns:
        if column not in coerced.columns:
            coerced[column] = None
    return coerced.loc[:, list(columns)]


def _finalize_frame(
    rows: list[dict[str, object]],
    columns: Sequence[str],
    *,
    sort_columns: Sequence[str],
) -> pd.DataFrame:
    frame = pd.DataFrame(rows, columns=list(columns))
    if frame.empty:
        return frame
    frame = frame.sort_values(list(sort_columns), ascending=[False] + [True] * (len(sort_columns) - 1), kind="mergesort")
    return frame.reset_index(drop=True)


def _select_columns(frame: pd.DataFrame, columns: Sequence[str]) -> pd.DataFrame:
    if frame.empty:
        return pd.DataFrame(columns=list(columns))
    available_columns = [column for column in columns if column in frame.columns]
    return frame.loc[:, available_columns].reset_index(drop=True)
