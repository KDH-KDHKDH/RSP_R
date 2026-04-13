from __future__ import annotations

import json
import os
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from comparison.catalog import (
    build_benchmark_comparison,
    build_comparison_track_catalog,
    build_project_history,
    build_project_report_catalog,
    build_status_matrix,
    latest_project_reports,
)


def _write_project_report(
    report_path: Path,
    *,
    project: str,
    benchmark_name: str,
    benchmark_family: str,
    run_name: str,
    metric_name: str,
    metric_value: float,
    status: str = "completed",
    report_mtime: int = 1_710_000_000,
    result_mtime: int | None = None,
    log_mtime: int | None = None,
) -> None:
    result_path = report_path.parent / "result.json"
    log_path = report_path.parent / "logs" / "run.log"
    result_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps({"ok": True}), encoding="utf-8")
    log_path.write_text("log", encoding="utf-8")
    payload = {
        "schema_version": "project_benchmark.v1",
        "report_kind": "batch",
        "is_aggregate": True,
        "project": project,
        "benchmark_name": benchmark_name,
        "benchmark_family": benchmark_family,
        "metric_name": metric_name,
        "run_name": run_name,
        "scenario": run_name,
        "result_path": str(result_path),
        "log_path": str(log_path),
        "benchmark_rows": [
            {
                "schema_version": "benchmark_row.v1",
                "track": benchmark_name,
                "benchmark_name": benchmark_name,
                "benchmark_family": benchmark_family,
                "environment_name": "uv-py312",
                "track_group": "benchmark",
                "paper_role": "project_report",
                "maturity_level": "project_side",
                "algorithm": "stub",
                "project": project,
                "variant": "stub",
                "run_name": run_name,
                "scenario": run_name,
                "seed": 0,
                "status": status,
                "metric_name": metric_name,
                "metric_value": metric_value,
                "primary_metric_name": metric_name,
                "primary_metric_value": metric_value,
                "task_family": "SOTA",
                "requested_device": "cpu",
                "resolved_device": "cpu",
                "config_path": str(report_path.parent / "config.yaml"),
                "record_count": 5,
                "od_pair_count": 5,
            }
        ],
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    os.utime(report_path, (report_mtime, report_mtime))
    result_time = report_mtime if result_mtime is None else result_mtime
    log_time = report_mtime if log_mtime is None else log_mtime
    os.utime(result_path, (result_time, result_time))
    os.utime(log_path, (log_time, log_time))


def test_build_project_report_catalog_reads_top_level_reports_only(tmp_path: Path) -> None:
    report_path = (
        tmp_path
        / "DDP_R"
        / "artifacts"
        / "official"
        / "benchmarks"
        / "siouxfalls_shared_v1"
        / "run_a"
        / "benchmark_report.json"
    )
    _write_project_report(
        report_path,
        project="DDP_R",
        benchmark_name="siouxfalls_shared_v1",
        benchmark_family="siouxfalls_shared",
        run_name="run_a",
        metric_name="empirical_mean_std_objective",
        metric_value=12.3,
        report_mtime=1_710_000_000,
        result_mtime=1_710_000_010,
        log_mtime=1_710_000_020,
    )
    nested_report = report_path.parent / "children" / "od_1_22" / "benchmark_report.json"
    _write_project_report(
        nested_report,
        project="DDP_R",
        benchmark_name="siouxfalls_shared_v1",
        benchmark_family="siouxfalls_shared",
        run_name="child",
        metric_name="empirical_mean_std_objective",
        metric_value=99.0,
    )

    catalog = build_project_report_catalog(tmp_path)

    assert len(catalog) == 1
    row = catalog.iloc[0]
    assert row["project"] == "DDP_R"
    assert row["dataset_family"] == "siouxfalls"
    assert bool(row["result_exists"]) is True
    assert bool(row["log_exists"]) is True
    assert row["latest_artifact_time"] == row["log_mtime"]


def test_latest_project_reports_and_views_pick_newest_run(tmp_path: Path) -> None:
    old_report = (
        tmp_path
        / "SEGAC_R"
        / "artifacts"
        / "official"
        / "benchmarks"
        / "chengdu_weekday_peak_tuned5_v1"
        / "run_old"
        / "benchmark_report.json"
    )
    new_report = old_report.parent.parent / "run_new" / "benchmark_report.json"
    _write_project_report(
        old_report,
        project="SEGAC_R",
        benchmark_name="chengdu_weekday_peak_tuned5_v1",
        benchmark_family="chengdu_multi_od",
        run_name="run_old",
        metric_name="empirical_sota_at_T",
        metric_value=0.1,
        report_mtime=1_710_000_000,
    )
    _write_project_report(
        new_report,
        project="SEGAC_R",
        benchmark_name="chengdu_weekday_peak_tuned5_v1",
        benchmark_family="chengdu_multi_od",
        run_name="run_new",
        metric_name="empirical_sota_at_T",
        metric_value=0.2,
        report_mtime=1_710_000_100,
    )

    catalog = build_project_report_catalog(tmp_path)
    latest = latest_project_reports(catalog)
    comparison = build_benchmark_comparison(catalog, benchmark_name="chengdu_weekday_peak_tuned5_v1")
    history = build_project_history(catalog, project="SEGAC_R")
    matrix = build_status_matrix(catalog)

    assert len(latest) == 1
    assert latest.iloc[0]["run_name"] == "run_new"
    assert comparison.iloc[0]["primary_metric_value"] == 0.2
    assert history.iloc[0]["run_name"] == "run_new"
    assert matrix.iloc[0]["chengdu_weekday_peak_tuned5_v1"].startswith("completed @ ")


def test_build_comparison_track_catalog_reads_generated_track_outputs(tmp_path: Path) -> None:
    outputs_root = tmp_path / "comparison" / "outputs"
    outputs_root.mkdir(parents=True, exist_ok=True)
    track_payload = {
        "schema_version": "comparison.v2",
        "track": "siouxfalls_shared_v1",
        "benchmark_name": "siouxfalls_shared_v1",
        "benchmark_family": "siouxfalls_shared",
        "generated_at": "2026-04-13T17:30:00",
        "rows": [
            {"project": "CTD_R"},
            {"project": "GP3_R"},
        ],
    }
    (outputs_root / "siouxfalls_shared_v1.json").write_text(
        json.dumps(track_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (outputs_root / "siouxfalls_shared_v1_summary.json").write_text(
        json.dumps({"track": "siouxfalls_shared_v1", "aggregates": {}}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    track_catalog = build_comparison_track_catalog(tmp_path)

    assert len(track_catalog) == 1
    row = track_catalog.iloc[0]
    assert row["track"] == "siouxfalls_shared_v1"
    assert row["row_count"] == 2
    assert row["project_count"] == 2
    assert row["projects"] == "CTD_R, GP3_R"
    assert row["generated_at"] == "2026-04-13T17:30:00"
