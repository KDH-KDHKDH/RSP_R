from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from comparison.runner import run_track_config, write_index_and_review


def _make_local_tmp_dir() -> Path:
    tmp_dir = REPO_ROOT / "comparison" / "tests" / ".tmp_compare" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def _write_report(
    path: Path,
    *,
    project: str,
    run_name: str,
    metric_value: float,
    metric_name: str = "on_time_rate",
    task_family: str = "SOTA",
    primary_metric_name: str | None = None,
    is_aggregate: bool = False,
    setup_time_s: float | None = 0.1,
    offline_time_s: float | None = 1.0,
    online_time_s: float | None = 0.2,
    train_time_s: float | None = 1.0,
    decision_time_s: float | None = 0.2,
    extra_row_fields: dict[str, object] | None = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": "project_benchmark.v1",
        "report_kind": "matrix" if is_aggregate else "single",
        "is_aggregate": is_aggregate,
        "project": project,
        "benchmark_name": "siouxfalls_shared_v1",
        "benchmark_family": "siouxfalls_shared",
        "metric_name": metric_name,
        "run_name": run_name,
        "scenario": run_name,
        "result_path": str(path.parent / "result.json"),
        "log_path": str(path.parent / "logs" / "run.log"),
        "benchmark_rows": [
            {
                "schema_version": "benchmark_row.v1",
                "track": "siouxfalls_shared_v1",
                "benchmark_name": "siouxfalls_shared_v1",
                "benchmark_family": "siouxfalls_shared",
                "environment_name": "wangdao",
                "track_group": "benchmark",
                "paper_role": "project_report",
                "maturity_level": "project_side",
                "algorithm": "stub",
                "project": project,
                "variant": "stub",
                "run_name": run_name,
                "scenario": run_name,
                "origin": 1,
                "destination": 24,
                "seed": 0,
                "requested_device": "cpu",
                "resolved_device": "cpu",
                "setup_time_s": setup_time_s,
                "offline_time_s": offline_time_s,
                "online_time_s": online_time_s,
                "train_time_s": train_time_s,
                "decision_time_s": decision_time_s,
                "total_time_s": 1.2,
                "status": "completed",
                "metric_name": metric_name,
                "metric_value": metric_value,
                "task_family": task_family,
                "primary_metric_name": primary_metric_name or metric_name,
                "primary_metric_value": metric_value,
                "empirical_sota_at_T": metric_value if metric_name in {"on_time_rate", "empirical_sota_at_T"} else None,
                "prior_knowledge": "samples",
                "output_type": "policy_network",
                "supports_dynamic_policy": True,
                "supports_unseen_destination": False,
                "paper_supports_unseen_destination": False,
                "reproduction_supports_unseen_destination": False,
                "project_specific_metric_name": "stub_metric",
                "project_specific_metric_value": 1.0,
                "episodes_to_within_1pct": None,
                "best_metric": None,
                "episodes_ran": 10,
                "budget_alpha": 1.05,
                "config_path": str(path.parent / "result.json"),
                "dataset_mode": "root_siouxfalls_canonical_edges",
                "evaluation_contract": "project_side_eval",
                "time_contract": "train_plus_decision",
            }
        ],
        "native_metrics": {},
    }
    if extra_row_fields:
        payload["benchmark_rows"][0].update(extra_row_fields)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def test_run_track_config_reads_project_reports_only() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        report_root = tmp_path / "reports"
        _write_report(
            report_root / "CTD_R" / "run_a" / "benchmark_report.json",
            project="CTD_R",
            run_name="run_a",
            metric_value=8.71,
            metric_name="empirical_mean_std_objective",
            task_family="Mean-Std",
            extra_row_fields={
                "empirical_mean": 8.0,
                "empirical_std": 0.71,
                "empirical_sota_at_T": 0.63,
                "zeta": 1.0,
                "primary_evaluation_contract": "single_od_empirical_mean_plus_zeta_std_from_post_train_policy_rollouts",
                "supplementary_success_eval_contract": "single_od_post_train_success_rate_at_let_path_mean_cost_times_budget_alpha",
            },
        )
        _write_report(
            report_root / "SEGAC_R" / "run_b" / "benchmark_report.json",
            project="SEGAC_R",
            run_name="run_b",
            metric_value=0.73,
            metric_name="empirical_sota_at_T",
            task_family="SOTA",
            extra_row_fields={
                "paper_supports_unseen_destination": True,
                "reproduction_supports_unseen_destination": False,
                "capability_mismatch_note": "paper_claim_only",
            },
        )
        _write_report(
            report_root / "FMA_R" / "run_c" / "benchmark_report.json",
            project="FMA_R",
            run_name="run_c",
            metric_value=0.81,
            metric_name="sota_lower_bound",
            task_family="Bound/Approximation",
        )
        _write_report(
            report_root / "GP4_R" / "run_d" / "benchmark_report.json",
            project="GP4_R",
            run_name="run_d",
            metric_value=0.67,
            metric_name="empirical_sota_at_T",
            task_family="SOTA",
        )
        _write_report(
            report_root / "GE_DDRL_R" / "run_e" / "benchmark_report.json",
            project="GE_DDRL_R",
            run_name="run_e",
            metric_value=0.77,
            metric_name="empirical_sota_at_T",
            task_family="Universal",
        )
        _write_report(
            report_root / "DDP_R" / "run_f" / "benchmark_report.json",
            project="DDP_R",
            run_name="run_f",
            metric_value=12.25,
            metric_name="empirical_mean_std_objective",
            task_family="CTP",
            extra_row_fields={
                "empirical_mean": 11.0,
                "empirical_std": 1.25,
                "empirical_sota_at_T": 0.5,
                "zeta": 1.0,
                "uncertainty_contract": "edge_traversability_plus_gaussian_travel_time",
                "mean_std_objective_source": "empirical_policy_rollout_mean_plus_zeta_std",
                "project_specific_metric_name": "competitive_ratio",
                "project_specific_metric_value": 1.11,
            },
        )
        _write_report(
            report_root / "GP3_R" / "run_g" / "benchmark_report.json",
            project="GP3_R",
            run_name="run_g",
            metric_value=12.1,
            metric_name="empirical_mean_std_objective",
            task_family="Mean-Std",
            extra_row_fields={
                "empirical_mean": 11.0,
                "empirical_std": 1.1,
                "zeta": 1.0,
                "mean_std_objective_source": "empirical_path_rollout_mean_plus_zeta_std",
                "project_specific_metric_name": "max_relative_gap",
                "project_specific_metric_value": 0.02,
                "output_type": "a_priori_path",
                "supports_dynamic_policy": False,
                "prior_knowledge": "covariance",
            },
        )

        track_config_path = tmp_path / "track.yaml"
        track_config_path.write_text(
            "\n".join(
                [
                    "track: siouxfalls_shared_v1",
                    "benchmark_name: siouxfalls_shared_v1",
                    "benchmark_family: siouxfalls_shared",
                    "track_group: benchmark",
                    "paper_role: read_only_aggregate",
                    "maturity_level: project_side_reports",
                    "environment_name: wangdao",
                    "benchmark: Shared Sioux",
                    "entries:",
                    f"  - project: CTD_R",
                    f"    report_glob: {report_root.as_posix()}/CTD_R/*/benchmark_report.json",
                    f"  - project: SEGAC_R",
                    f"    report_glob: {report_root.as_posix()}/SEGAC_R/*/benchmark_report.json",
                    f"  - project: FMA_R",
                    f"    report_glob: {report_root.as_posix()}/FMA_R/*/benchmark_report.json",
                    f"  - project: GP4_R",
                    f"    report_glob: {report_root.as_posix()}/GP4_R/*/benchmark_report.json",
                    f"  - project: GE_DDRL_R",
                    f"    report_glob: {report_root.as_posix()}/GE_DDRL_R/*/benchmark_report.json",
                    f"  - project: DDP_R",
                    f"    report_glob: {report_root.as_posix()}/DDP_R/*/benchmark_report.json",
                    f"  - project: GP3_R",
                    f"    report_glob: {report_root.as_posix()}/GP3_R/*/benchmark_report.json",
                    "output:",
                    f"  output_root: {tmp_path.as_posix()}/outputs",
                    "  json_name: track.json",
                    "  csv_name: track.csv",
                    "  manifest_json_name: track_manifest.json",
                    "  summary_json_name: track_summary.json",
                    "  summary_csv_name: track_summary.csv",
                ]
            ),
            encoding="utf-8",
        )

        payload = run_track_config(track_config_path)
        assert payload["track"] == "siouxfalls_shared_v1"
        assert len(payload["rows"]) == 7
        assert {row["project"] for row in payload["rows"]} == {"CTD_R", "SEGAC_R", "FMA_R", "GP4_R", "GE_DDRL_R", "DDP_R", "GP3_R"}
        assert {row["task_family"] for row in payload["rows"]} == {"Mean-Std", "SOTA", "Bound/Approximation", "Universal", "CTP"}
        assert {row["comparison_metric_name"] for row in payload["rows"]} == {"project_primary_metric"}
        ctd_row = next(row for row in payload["rows"] if row["project"] == "CTD_R")
        assert ctd_row["native_metric_name"] == "empirical_mean_std_objective"
        assert ctd_row["metric_direction"] == "lower_is_better"
        assert ctd_row["metric_semantics"] == "empirical_mean_plus_risk_std_objective"
        assert ctd_row["primary_metric_name"] == "empirical_mean_std_objective"
        assert ctd_row["primary_metric_value"] == 8.71
        assert ctd_row["empirical_sota_at_T"] == 0.63
        assert ctd_row["primary_evaluation_contract"] == "single_od_empirical_mean_plus_zeta_std_from_post_train_policy_rollouts"
        assert (
            ctd_row["supplementary_success_eval_contract"]
            == "single_od_post_train_success_rate_at_let_path_mean_cost_times_budget_alpha"
        )
        assert ctd_row["scientific_group_kind"] == "strict_leaderboard"
        assert ctd_row["scientific_group_name"] == "strict_mean_std_rsp"
        assert ctd_row["strictly_comparable"] is True
        assert ctd_row["capability_portrait_group"] == "siouxfalls_shared_v1_all_projects"
        ddp_row = next(row for row in payload["rows"] if row["project"] == "DDP_R")
        assert ddp_row["task_family"] == "CTP"
        assert ddp_row["native_metric_name"] == "empirical_mean_std_objective"
        assert ddp_row["project_specific_metric_name"] == "competitive_ratio"
        assert ddp_row["project_specific_metric_value"] == 1.11
        assert ddp_row["mean_std_objective_source"] == "empirical_policy_rollout_mean_plus_zeta_std"
        assert ddp_row["uncertainty_contract"] == "edge_traversability_plus_gaussian_travel_time"
        assert ddp_row["scientific_group_kind"] == "observation_group"
        assert ddp_row["scientific_group_name"] == "observation_only"
        assert ddp_row["strictly_comparable"] is False
        gp3_row = next(row for row in payload["rows"] if row["project"] == "GP3_R")
        assert gp3_row["task_family"] == "Mean-Std"
        assert gp3_row["native_metric_name"] == "empirical_mean_std_objective"
        assert gp3_row["mean_std_objective_source"] == "empirical_path_rollout_mean_plus_zeta_std"
        assert gp3_row["project_specific_metric_name"] == "max_relative_gap"
        assert gp3_row["scientific_group_name"] == "strict_mean_std_rsp"
        assert gp3_row["output_type"] == "a_priori_path"
        segac_row = next(row for row in payload["rows"] if row["project"] == "SEGAC_R")
        assert segac_row["scientific_group_name"] == "shared_on_time_view"
        assert segac_row["comparison_view_role"] == "shared_on_time_core"
        assert segac_row["paper_supports_unseen_destination"] is True
        assert segac_row["reproduction_supports_unseen_destination"] is False
        ge_row = next(row for row in payload["rows"] if row["project"] == "GE_DDRL_R")
        assert ge_row["scientific_group_name"] == "shared_on_time_view"
        assert ge_row["comparison_view_role"] == "universal_context_row"
        assert all("report_path" in row for row in payload["rows"])
        assert Path(payload["json_path"]).is_file()
        assert Path(payload["csv_path"]).is_file()
        assert Path(payload["manifest_json_path"]).is_file()
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_run_track_config_reads_explicit_report_paths_only() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        report_root = tmp_path / "reports"
        report_a = report_root / "CTD_R" / "run_a" / "benchmark_report.json"
        report_b = report_root / "CTD_R" / "run_b" / "benchmark_report.json"
        _write_report(report_a, project="CTD_R", run_name="run_a", metric_value=0.71)
        _write_report(report_b, project="CTD_R", run_name="run_b", metric_value=0.73)

        track_config_path = tmp_path / "track.yaml"
        track_config_path.write_text(
            "\n".join(
                [
                    "track: siouxfalls_shared_v1",
                    "benchmark_name: siouxfalls_shared_v1",
                    "benchmark_family: siouxfalls_shared",
                    "track_group: benchmark",
                    "paper_role: read_only_aggregate",
                    "maturity_level: project_side_reports",
                    "environment_name: wangdao",
                    "benchmark: Shared Sioux",
                    "entries:",
                    "  - project: CTD_R",
                    "    report_paths:",
                    f"      - {report_b.as_posix()}",
                    "output:",
                    f"  output_root: {tmp_path.as_posix()}/outputs",
                    "  json_name: track.json",
                    "  csv_name: track.csv",
                    "  manifest_json_name: track_manifest.json",
                ]
            ),
            encoding="utf-8",
        )

        payload = run_track_config(track_config_path)
        assert len(payload["rows"]) == 1
        assert payload["rows"][0]["run_name"] == "run_b"
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_run_track_config_preserves_null_time_fields_and_blank_csv_cells() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        report_root = tmp_path / "reports"
        report_path = report_root / "FMA_R" / "run_a" / "benchmark_report.json"
        _write_report(
            report_path,
            project="FMA_R",
            run_name="run_a",
            metric_value=0.81,
            setup_time_s=None,
            online_time_s=None,
            train_time_s=None,
        )

        track_config_path = tmp_path / "track.yaml"
        track_config_path.write_text(
            "\n".join(
                [
                    "track: siouxfalls_shared_v1",
                    "benchmark_name: siouxfalls_shared_v1",
                    "benchmark_family: siouxfalls_shared",
                    "track_group: benchmark",
                    "paper_role: read_only_aggregate",
                    "maturity_level: project_side_reports",
                    "environment_name: wangdao",
                    "benchmark: Shared Sioux",
                    "entries:",
                    "  - project: FMA_R",
                    "    report_paths:",
                    f"      - {report_path.as_posix()}",
                    "output:",
                    f"  output_root: {tmp_path.as_posix()}/outputs",
                    "  json_name: track.json",
                    "  csv_name: track.csv",
                    "  manifest_json_name: track_manifest.json",
                ]
            ),
            encoding="utf-8",
        )

        payload = run_track_config(track_config_path)
        assert payload["rows"][0]["setup_time_s"] is None
        assert payload["rows"][0]["online_time_s"] is None
        assert payload["rows"][0]["train_time_s"] is None
        csv_text = Path(payload["csv_path"]).read_text(encoding="utf-8")
        assert "None" not in csv_text
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_run_track_config_rejects_legacy_generated_entries() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        track_config_path = tmp_path / "track.yaml"
        track_config_path.write_text(
            "\n".join(
                [
                    "track: siouxfalls_shared_v1",
                    "benchmark_name: siouxfalls_shared_v1",
                    "benchmark_family: siouxfalls_shared",
                    "track_group: benchmark",
                    "paper_role: read_only_aggregate",
                    "maturity_level: project_side_reports",
                    "environment_name: wangdao",
                    "benchmark: Shared Sioux",
                    "generated_entries:",
                    "  seed_list_path: comparison/configs/seed_lists/legacy.yaml",
                    "output:",
                    f"  output_root: {tmp_path.as_posix()}/outputs",
                ]
            ),
            encoding="utf-8",
        )

        with pytest.raises(ValueError, match="unsupported fields"):
            run_track_config(track_config_path)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_run_track_config_skips_aggregate_reports_by_default() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        report_root = tmp_path / "reports"
        _write_report(report_root / "SEGAC_R" / "leaf" / "benchmark_report.json", project="SEGAC_R", run_name="leaf", metric_value=0.73)
        _write_report(
            report_root / "SEGAC_R" / "matrix" / "benchmark_report.json",
            project="SEGAC_R",
            run_name="matrix",
            metric_value=0.99,
            is_aggregate=True,
        )

        track_config_path = tmp_path / "track.yaml"
        track_config_path.write_text(
            "\n".join(
                [
                    "track: siouxfalls_shared_v1",
                    "benchmark_name: siouxfalls_shared_v1",
                    "benchmark_family: siouxfalls_shared",
                    "track_group: benchmark",
                    "paper_role: read_only_aggregate",
                    "maturity_level: project_side_reports",
                    "environment_name: wangdao",
                    "benchmark: Shared Sioux",
                    "entries:",
                    f"  - project: SEGAC_R",
                    f"    report_glob: {report_root.as_posix()}/SEGAC_R/*/benchmark_report.json",
                    "output:",
                    f"  output_root: {tmp_path.as_posix()}/outputs",
                    "  json_name: track.json",
                    "  csv_name: track.csv",
                    "  manifest_json_name: track_manifest.json",
                ]
            ),
            encoding="utf-8",
        )

        payload = run_track_config(track_config_path)
        assert len(payload["rows"]) == 1
        assert payload["rows"][0]["run_name"] == "leaf"
        manifest_payload = json.loads(Path(payload["manifest_json_path"]).read_text(encoding="utf-8"))
        assert len(manifest_payload["entries"]) == 1
        assert manifest_payload["entries"][0]["run_name"] == "leaf"
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_run_track_config_reads_aggregate_reports_when_enabled() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        report_root = tmp_path / "reports"
        report_path = report_root / "CTD_R" / "batch" / "benchmark_report.json"
        _write_report(
            report_path,
            project="CTD_R",
            run_name="sioux_shared_benchmark_batch",
            metric_value=0.71,
            is_aggregate=True,
        )

        track_config_path = tmp_path / "track.yaml"
        track_config_path.write_text(
            "\n".join(
                [
                    "track: siouxfalls_shared_v1",
                    "benchmark_name: siouxfalls_shared_v1",
                    "benchmark_family: siouxfalls_shared",
                    "track_group: benchmark",
                    "paper_role: read_only_aggregate",
                    "maturity_level: project_side_reports",
                    "environment_name: wangdao",
                    "benchmark: Shared Sioux",
                    "entries:",
                    "  - project: CTD_R",
                    "    include_aggregate_reports: true",
                    "    report_paths:",
                    f"      - {report_path.as_posix()}",
                    "output:",
                    f"  output_root: {tmp_path.as_posix()}/outputs",
                    "  json_name: track.json",
                    "  csv_name: track.csv",
                    "  manifest_json_name: track_manifest.json",
                ]
            ),
            encoding="utf-8",
        )

        payload = run_track_config(track_config_path)
        assert len(payload["rows"]) == 1
        assert payload["rows"][0]["run_name"] == "sioux_shared_benchmark_batch"
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_write_index_and_review_collects_total_table() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        payload = {
            "track": "siouxfalls_shared_v1",
            "benchmark_name": "siouxfalls_shared_v1",
            "benchmark_family": "siouxfalls_shared",
            "track_group": "benchmark",
            "paper_role": "read_only_aggregate",
            "maturity_level": "project_side_reports",
            "benchmark": "Shared Sioux",
            "environment": {
                "python_version": "3.11.0",
                "python_executable": "python",
                "platform": "test",
                "package_versions": {},
            },
            "rows": [
                {
                    "schema_version": "comparison.v2",
                    "track": "siouxfalls_shared_v1",
                    "benchmark_name": "siouxfalls_shared_v1",
                    "benchmark_family": "siouxfalls_shared",
                    "environment_name": "wangdao",
                    "track_group": "benchmark",
                    "paper_role": "read_only_aggregate",
                    "maturity_level": "project_side_reports",
                    "algorithm": "stub",
                    "project": "CTD_R",
                    "variant": "stub",
                    "task_family": "SOTA",
                    "run_name": "run_a",
                    "scenario": "run_a",
                    "origin": 1,
                    "destination": 24,
                    "seed": 0,
                    "metric_name": "on_time_rate",
                    "metric_value": 0.71,
                    "primary_metric_name": "on_time_rate",
                    "primary_metric_value": 0.71,
                    "prior_knowledge": "samples",
                    "output_type": "policy_network",
                    "supports_dynamic_policy": True,
                    "supports_unseen_destination": False,
                    "paper_supports_unseen_destination": True,
                    "reproduction_supports_unseen_destination": False,
                    "capability_mismatch_note": "paper_claim_only",
                    "status": "completed",
                    "evaluation_contract": "project_side_eval",
                    "time_contract": "train_plus_decision",
                    "offline_time_s": 1.0,
                    "online_time_s": 0.2,
                    "total_time_s": 1.2,
                    "config_path": "stub.json",
                    "train_time_s": 1.0,
                    "decision_time_s": 0.2,
                }
            ],
            "json_path": str(tmp_path / "track.json"),
            "csv_path": str(tmp_path / "track.csv"),
            "manifest_json_path": str(tmp_path / "track_manifest.json"),
        }

        artifact_paths = write_index_and_review(track_payloads=[payload], output_root=tmp_path)
        assert Path(artifact_paths["index_path"]).is_file()
        assert Path(artifact_paths["total_table_json_path"]).is_file()
        total_payload = json.loads(Path(artifact_paths["total_table_json_path"]).read_text(encoding="utf-8"))
        index_payload = json.loads(Path(artifact_paths["index_path"]).read_text(encoding="utf-8"))
        assert len(total_payload["rows"]) == 1
        assert total_payload["rows"][0]["metric_name"] == "on_time_rate"
        assert total_payload["rows"][0]["comparison_metric_name"] == "project_primary_metric"
        assert total_payload["rows"][0]["native_metric_name"] == "on_time_rate"
        assert total_payload["rows"][0]["task_family"] == "SOTA"
        assert total_payload["rows"][0]["scientific_group_name"] == "strict_mean_std_rsp"
        assert total_payload["summary"]["scientific_layers"]["strict_mean_std_rsp"]["scientific_group_name"] == "strict_mean_std_rsp"
        assert total_payload["summary"]["scientific_layers"]["capability_portrait"][0]["project"] == "CTD_R"
        assert total_payload["summary"]["scientific_layers"]["capability_portrait"][0]["paper_supports_unseen_destination"] is True
        assert (
            total_payload["summary"]["scientific_layers"]["capability_portrait"][0][
                "reproduction_supports_unseen_destination"
            ]
            is False
        )
        total_review_text = Path(artifact_paths["total_review_path"]).read_text(encoding="utf-8")
        assert "paper_unseen_destination" in total_review_text
        assert "reproduction_unseen_destination" in total_review_text
        assert "time_contract" in total_review_text
        assert "mismatch_note" in total_review_text
        layer_artifacts = index_payload["total_table"]["scientific_layer_artifacts"]
        assert set(layer_artifacts) == {
            "strict_mean_std_rsp",
            "shared_on_time_view",
            "observation_only",
            "capability_portrait",
        }
        strict_payload = json.loads(Path(layer_artifacts["strict_mean_std_rsp"]["json_path"]).read_text(encoding="utf-8"))
        assert strict_payload["layer_name"] == "strict_mean_std_rsp"
        assert strict_payload["rows"][0]["project"] == "CTD_R"
        capability_payload = json.loads(Path(layer_artifacts["capability_portrait"]["json_path"]).read_text(encoding="utf-8"))
        assert capability_payload["layer_name"] == "capability_portrait"
        assert capability_payload["rows"][0]["project"] == "CTD_R"
        assert capability_payload["rows"][0]["paper_supports_unseen_destination"] is True
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)
