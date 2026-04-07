from __future__ import annotations

import sys
import shutil
import uuid
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from comparison.mappers import map_project_result
from comparison.runner import run_track_config, write_index_and_review


def _make_local_tmp_dir() -> Path:
    tmp_dir = REPO_ROOT / "comparison" / "tests" / ".tmp_compare" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def test_project_result_mappers_normalize_rows() -> None:
    fma_rows = map_project_result(
        track="fma",
        project="FMA_R",
        config_path=Path("FMA_R/configs/runs/sioux_compare_public.yaml"),
        result={
            "algorithm": "FMA_COMPARE",
            "run_name": "fma_run",
            "scenario": "sioux_compare_public",
            "map_name": "SiouxFalls",
            "origin": 1,
            "destination": 24,
            "seed": 808,
            "kappa": 0.3,
            "tf": 1.05,
            "K": 20,
            "dataset_mode": "root_siouxfalls_canonical_edges",
            "variance_mode": "variance_npy",
            "evaluation_contract": "baseline_reference_plus_reproduction_recompute",
            "time_contract": "offline_is_reproduction_total_includes_reference",
            "metric_name": "prob_true",
            "metric_value": 0.72,
            "status": "completed",
            "timing": {
                "setup_time_s": 0.0,
                "reference_time_s": 0.4,
                "reproduction_time_s": 0.6,
                "offline_time_s": 0.6,
                "online_time_s": None,
                "total_time_s": 1.0,
            },
            "baseline": {"prob_true": 0.7, "g_delay_bound": 0.2, "on_time_lower": 0.8},
            "reproduction": {"metrics": {"prob_true": 0.72, "g_delay_bound": 0.19, "on_time_lower": 0.81}},
            "diff": {"prob_true_diff": 0.02},
        },
    )
    assert fma_rows[0]["metric_name"] == "prob_true"
    assert fma_rows[0]["reference_time_s"] == 0.4
    assert fma_rows[0]["variance_mode"] == "variance_npy"
    assert fma_rows[0]["tf"] == 1.05
    assert fma_rows[0]["dataset_mode"] == "root_siouxfalls_canonical_edges"

    ddp_rows = map_project_result(
        track="routing",
        project="DDP_R",
        config_path=Path("DDP_R/configs/runs/chengdu_compare_zeta_1.yaml"),
        result={
            "algorithm": "DDP",
            "run_name": "ddp_run",
            "scenario": "chengdu_weekday_peak",
            "origin": 1,
            "destination": 81,
            "zeta": 1.0,
            "seed": 0,
            "dataset_mode": "ddp_source_xlsx",
            "evaluation_contract": "policy_fit_plus_monte_carlo_evaluation",
            "time_contract": "setup_plus_offline_plus_online",
            "simulation_episodes": 200,
            "competitive_ratio": 1.2,
            "ddp_converged": True,
            "timing": {
                "setup_time_s": 0.1,
                "policy_fit_time_s": 0.5,
                "simulation_time_s": 0.7,
                "offline_time_s": 0.5,
                "online_time_s": 0.7,
                "total_time_s": 1.3,
            },
        },
    )
    assert ddp_rows[0]["metric_name"] == "competitive_ratio"
    assert ddp_rows[0]["resolved_device"] == "cpu"
    assert ddp_rows[0]["setup_time_s"] == 0.1
    assert ddp_rows[0]["simulation_episodes"] == 200
    assert ddp_rows[0]["policy_fit_time_s"] == 0.5
    assert ddp_rows[0]["simulation_time_s"] == 0.7

    gp3_rows = map_project_result(
        track="routing",
        project="GP3_R",
        config_path=Path("GP3_R/configs/runs/chengdu_compare_zeta_1.yaml"),
        result={
            "algorithm": "GP3",
            "run_name": "gp3_run",
            "scenario": "chengdu_weekday_peak_stub",
            "origin": 1,
            "destination": 81,
            "zeta": 1.0,
            "status": "converged",
            "competitive_ratio": 1.1,
            "source_alignment_mode": "dual_source_approx",
            "dataset_mode": "chengdu_stub_from_ddp_xlsx",
            "covariance_mode": "diagonal_from_sigma",
            "evaluation_contract": "single_stage_solve_only",
            "time_contract": "offline_equals_total",
            "timing": {"offline_time_s": 2.0, "online_time_s": None, "total_time_s": 2.0},
        },
    )
    assert gp3_rows[0]["status"] == "converged"
    assert gp3_rows[0]["dataset_mode"] == "chengdu_stub_from_ddp_xlsx"
    assert gp3_rows[0]["covariance_mode"] == "diagonal_from_sigma"
    assert gp3_rows[0]["time_contract"] == "offline_equals_total"

    ctd_rows = map_project_result(
        track="learning",
        project="CTD_R",
        config_path=Path("CTD_R/configs/runs/sioux_compare_1_24.json"),
        result={
            "run_name": "ctd_compare",
            "scenario": "sioux_falls_compare_1_24",
            "origin": 1,
            "destination": 24,
            "zeta": 1.0,
            "seed": 0,
            "dataset_mode": "root_siouxfalls_canonical_tables",
            "evaluation_contract": "training_core_plus_post_train_success_eval",
            "time_contract": "reference_prep_plus_offline_train_plus_online_eval",
            "config": {"episodes": 2500},
            "timing": {"reference_prep_time_s": 0.2, "offline_time_s": 4.0, "online_time_s": 0.1, "total_time_s": 4.3},
            "algorithms": {
                "ctd_lambda": {
                    "final_policy_objective": 12.34,
                    "comparison_eval": {"metric_name": "success_rate", "metric_value": 0.81, "budget_alpha": 1.05},
                    "convergence": {"episodes_to_within_1pct": 1200},
                }
            },
        },
    )
    assert ctd_rows[0]["metric_name"] == "success_rate"
    assert ctd_rows[0]["metric_value"] == 0.81
    assert ctd_rows[0]["episodes_to_within_1pct"] == 1200
    assert ctd_rows[0]["setup_time_s"] == 0.2
    assert ctd_rows[0]["total_time_s"] == 4.3
    assert ctd_rows[0]["budget_alpha"] == 1.05
    assert ctd_rows[0]["dataset_mode"] == "root_siouxfalls_canonical_tables"
    assert ctd_rows[0]["time_contract"] == "reference_prep_plus_offline_train_plus_online_eval"

    segac_rows = map_project_result(
        track="learning",
        project="SEGAC_R",
        config_path=Path("SEGAC_R/configs/runs/sioux_single_compare.yaml"),
        result={
            "policy_mode": "off-policy",
            "run_name": "segac_compare",
            "scenario": "sioux_single_compare",
            "origin": 1,
            "destination": 24,
            "seed": 0,
            "dataset_mode": "root_siouxfalls_canonical_edges",
            "evaluation_contract": "loaded_policy_mean_score_eval",
            "time_contract": "offline_warm_start_plus_train_online_eval",
            "mean_score": 0.73,
            "best_metric": 0.65,
            "episodes_ran": 40,
            "requested_device": "auto",
            "resolved_device": "cpu",
            "budget_alpha": 1.05,
            "timing": {"offline_time_s": 8.0, "online_time_s": 1.5, "total_time_s": 9.5},
        },
    )
    assert segac_rows[0]["metric_name"] == "mean_score"
    assert segac_rows[0]["best_metric"] == 0.65
    assert segac_rows[0]["budget_alpha"] == 1.05
    assert segac_rows[0]["dataset_mode"] == "root_siouxfalls_canonical_edges"

    gp4_rows = map_project_result(
        track="gp4",
        project="GP4_R",
        config_path=Path("GP4_R/configs/runs/sioux_smoke.yaml"),
        result={
            "algorithm": "GP4",
            "run_name": "gp4_smoke",
            "scenario": "sioux_smoke",
            "origin": 1,
            "destination": 24,
            "zeta": 1.0,
            "on_time_arrival_probability": 0.66,
            "offline_time_s": 0.25,
            "online_time_s": 0.0,
            "total_time_s": 0.25,
            "dataset_mode": "root_siouxfalls_canonical_edges",
            "distribution_mode": "gaussian_mean_var_link_model",
            "variance_source": "canonical_edge_var",
            "evaluation_contract": "upstream_aligned_proactive_sampling_with_plm_surrogate_backbone",
            "time_contract": "offline_equals_total_phase1_single",
            "graph_name": "sioux",
            "decision_value": 0.67,
            "selected_edge_id": 12,
            "time_budget": 35.0,
            "sample_count": 16,
        },
    )
    assert gp4_rows[0]["metric_name"] == "on_time_arrival_probability"
    assert gp4_rows[0]["metric_value"] == 0.66
    assert gp4_rows[0]["graph_name"] == "sioux"
    assert gp4_rows[0]["selected_edge_id"] == 12
    assert gp4_rows[0]["time_budget"] == 35.0
    assert gp4_rows[0]["variance_source"] == "canonical_edge_var"

    ge_ddrl_rows = map_project_result(
        track="ge_ddrl",
        project="GE_DDRL_R",
        config_path=Path("GE_DDRL_R/configs/runs/sioux_smoke.yaml"),
        result={
            "algorithm": "GE-DDRL",
            "run_name": "ge_ddrl_smoke",
            "scenario": "sioux_smoke",
            "origin": 1,
            "destination": 24,
            "seed": 0,
            "rsp_type": "LET",
            "rsp_parameter": 1.0,
            "dataset_mode": "root_siouxfalls_canonical_edges",
            "evaluation_contract": "upstream_training_core_with_gaussian_monte_carlo_reliability",
            "time_contract": "train_plus_eval_cpu_only",
            "metric_name": "success_rate",
            "metric_value": 0.75,
            "sample_count": 32,
            "origin_selection_mode": "explicit",
            "candidate_origin_count": 24,
            "policy_backend": "training_core",
            "decision_step_count": 6,
            "embedding_backend": "upstream_path2vec",
            "train_episodes": 2,
            "planned_mean_time": 27.5,
            "time_budget": 27.5,
            "network_node_count": 24,
            "network_edge_count": 76,
            "offline_time_s": 1.8,
            "online_time_s": 0.0,
            "total_time_s": 1.8,
            "status": "completed",
        },
    )
    assert ge_ddrl_rows[0]["metric_name"] == "success_rate"
    assert ge_ddrl_rows[0]["policy_backend"] == "training_core"
    assert ge_ddrl_rows[0]["rsp_parameter"] == 1.0
    assert ge_ddrl_rows[0]["time_budget"] == 27.5
    assert ge_ddrl_rows[0]["decision_step_count"] == 6


def test_run_track_config_writes_json_and_csv(monkeypatch) -> None:
    tmp_path = _make_local_tmp_dir()
    od_list_path = tmp_path / "od_list.yaml"
    od_list_path.write_text(
        yaml.safe_dump(
            {
                "name": "test_od_list",
                "pairs": [
                    [1, 81],
                    [43, 81],
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    track_config_path = tmp_path / "track.yaml"
    track_config_path.write_text(
        yaml.safe_dump(
            {
                "track": "routing",
                "benchmark_name": "chengdu_weekday_peak_v1",
                "environment_name": "wangdao",
                "benchmark": "test benchmark",
                "generated_entries": {
                    "od_list_path": str(od_list_path),
                    "templates": [
                        {
                            "project": "DDP_R",
                            "config_path": "DDP_R/configs/runs/chengdu_compare_zeta_1.yaml",
                            "zetas": [1.0, 5.0],
                            "output_path_pattern": "DDP_R/artifacts/tuning/comparison/test/ddp_od_{origin}_{destination}_zeta_{zeta_label}.json",
                        },
                        {
                            "project": "GP3_R",
                            "config_path": "GP3_R/configs/runs/chengdu_compare_zeta_1.yaml",
                            "zetas": [1.0, 5.0],
                            "output_path_pattern": "GP3_R/artifacts/tuning/comparison/test/gp3_od_{origin}_{destination}_zeta_{zeta_label}.json",
                        },
                    ],
                },
                "output": {
                    "output_root": str(tmp_path / "outputs"),
                    "json_name": "routing.json",
                    "csv_name": "routing.csv",
                    "summary_json_name": "routing_summary.json",
                    "summary_csv_name": "routing_summary.csv",
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    def fake_execute(*, project: str, config_path: Path, overrides):
        origin = int(overrides["origin"])
        destination = int(overrides["destination"])
        zeta = float(overrides["zeta"])
        run_name = str(overrides["run_name"])
        if project == "DDP_R":
            return {
                "algorithm": "DDP",
                "run_name": run_name,
                "scenario": "chengdu_weekday_peak",
                "origin": origin,
                "destination": destination,
                "zeta": zeta,
                "seed": 0,
                "dataset_mode": "ddp_source_xlsx",
                "evaluation_contract": "policy_fit_plus_monte_carlo_evaluation",
                "time_contract": "setup_plus_offline_plus_online",
                "simulation_episodes": 200,
                "competitive_ratio": 1.0 + zeta / 10.0,
                "ddp_converged": True,
                "timing": {
                    "setup_time_s": 0.1,
                    "policy_fit_time_s": 0.5 + zeta,
                    "simulation_time_s": 0.7,
                    "offline_time_s": 0.5 + zeta,
                    "online_time_s": 0.7,
                    "total_time_s": 1.3 + zeta,
                },
            }
        return {
            "algorithm": "GP3",
            "run_name": run_name,
            "scenario": "chengdu_weekday_peak_stub",
            "origin": origin,
            "destination": destination,
            "zeta": zeta,
            "competitive_ratio": 0.9 + zeta / 10.0,
            "status": "converged",
            "dataset_mode": "chengdu_stub_from_ddp_xlsx",
            "covariance_mode": "diagonal_from_sigma",
            "evaluation_contract": "single_stage_solve_only",
            "time_contract": "offline_equals_total",
            "timing": {"offline_time_s": 2.0 + zeta, "online_time_s": None, "total_time_s": 2.0 + zeta},
        }

    monkeypatch.setattr("comparison.runner._execute_project_entry", fake_execute)
    payload = run_track_config(track_config_path)

    assert Path(payload["json_path"]).is_file()
    assert Path(payload["csv_path"]).is_file()
    assert Path(payload["summary_json_path"]).is_file()
    assert Path(payload["summary_csv_path"]).is_file()
    assert len(payload["rows"]) == 8
    assert {row["benchmark_name"] for row in payload["rows"]} == {"chengdu_weekday_peak_v1"}
    assert {row["od_list_name"] for row in payload["rows"]} == {"test_od_list"}
    assert {row["origin"] for row in payload["rows"]} == {1, 43}
    aggregates = payload["aggregates"]
    assert len(aggregates["project_summaries"]) == 2
    assert len(aggregates["project_zeta_summaries"]) == 4
    shutil.rmtree(tmp_path)


def test_run_learning_track_config_writes_multi_seed_summary(monkeypatch) -> None:
    tmp_path = _make_local_tmp_dir()
    seed_list_path = tmp_path / "seed_list.yaml"
    seed_list_path.write_text(
        yaml.safe_dump(
            {
                "name": "learning_seed_list",
                "seeds": [0, 1, 2],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    track_config_path = tmp_path / "track.yaml"
    track_config_path.write_text(
        yaml.safe_dump(
            {
                "track": "learning",
                "benchmark_name": "siouxfalls_shared_v1",
                "environment_name": "wangdao",
                "benchmark": "learning benchmark",
                "generated_entries": {
                    "seed_list_path": str(seed_list_path),
                    "templates": [
                        {
                            "project": "CTD_R",
                            "config_path": "CTD_R/configs/runs/sioux_compare_1_24.json",
                            "output_path_pattern": "CTD_R/artifacts/tuning/comparison/test/ctd_seed_{seed}.json",
                        },
                        {
                            "project": "SEGAC_R",
                            "config_path": "SEGAC_R/configs/runs/sioux_single_compare_cpu.yaml",
                            "output_path_pattern": "SEGAC_R/artifacts/tuning/comparison/test/segac_seed_{seed}.json",
                        },
                    ],
                },
                "output": {
                    "output_root": str(tmp_path / "outputs"),
                    "json_name": "learning.json",
                    "csv_name": "learning.csv",
                    "summary_json_name": "learning_summary.json",
                    "summary_csv_name": "learning_summary.csv",
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    def fake_execute(*, project: str, config_path: Path, overrides):
        seed = int(overrides["seed"])
        run_name = str(overrides["run_name"])
        if project == "CTD_R":
            return {
                "run_name": run_name,
                "scenario": "sioux_falls_compare_1_24",
                "origin": 1,
                "destination": 24,
                "zeta": 1.0,
                "seed": seed,
                "dataset_mode": "root_siouxfalls_canonical_tables",
                "evaluation_contract": "training_core_plus_post_train_success_eval",
                "time_contract": "reference_prep_plus_offline_train_plus_online_eval",
                "config": {"episodes": 2500},
                "timing": {
                    "reference_prep_time_s": 0.05,
                    "offline_time_s": 4.0 + seed,
                    "online_time_s": 0.1,
                    "total_time_s": 4.15 + seed,
                },
                "algorithms": {
                    "ctd_lambda": {
                        "final_policy_objective": 12.34,
                        "comparison_eval": {"metric_name": "success_rate", "metric_value": 0.7 + seed / 100.0, "budget_alpha": 1.05},
                        "convergence": {"episodes_to_within_1pct": 1200},
                    }
                },
            }
        return {
            "policy_mode": "off-policy",
            "run_name": run_name,
            "scenario": "sioux_single_compare",
            "origin": 1,
            "destination": 24,
            "seed": seed,
            "dataset_mode": "root_siouxfalls_canonical_edges",
            "evaluation_contract": "loaded_policy_mean_score_eval",
            "time_contract": "offline_warm_start_plus_train_online_eval",
            "mean_score": 0.6 + seed / 100.0,
            "best_metric": 0.5 + seed / 100.0,
            "episodes_ran": 40,
            "requested_device": "cpu",
            "resolved_device": "cpu",
            "budget_alpha": 1.05,
            "timing": {"offline_time_s": 10.0 + seed, "online_time_s": 1.5, "total_time_s": 11.5 + seed},
        }

    monkeypatch.setattr("comparison.runner._execute_project_entry", fake_execute)
    payload = run_track_config(track_config_path)

    assert Path(payload["json_path"]).is_file()
    assert Path(payload["csv_path"]).is_file()
    assert Path(payload["summary_json_path"]).is_file()
    assert Path(payload["summary_csv_path"]).is_file()
    assert len(payload["rows"]) == 6
    assert {row["benchmark_name"] for row in payload["rows"]} == {"siouxfalls_shared_v1"}
    assert {row["seed_list_name"] for row in payload["rows"]} == {"learning_seed_list"}
    aggregates = payload["aggregates"]
    assert len(aggregates["project_summaries"]) == 2
    assert {row["seed_count"] for row in aggregates["project_summaries"]} == {3}
    shutil.rmtree(tmp_path)


def test_run_fma_track_config_writes_summary(monkeypatch) -> None:
    tmp_path = _make_local_tmp_dir()
    od_list_path = tmp_path / "od_list.yaml"
    od_list_path.write_text(
        yaml.safe_dump(
            {
                "name": "fma_test_od_list",
                "pairs": [
                    [1, 24],
                    [2, 13],
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    track_config_path = tmp_path / "track.yaml"
    track_config_path.write_text(
        yaml.safe_dump(
            {
                "track": "fma",
                "benchmark_name": "siouxfalls_shared_v1",
                "environment_name": "wangdao",
                "benchmark": "fma benchmark",
                "generated_entries": {
                    "od_list_path": str(od_list_path),
                    "templates": [
                        {
                            "project": "FMA_R",
                            "config_path": "FMA_R/configs/runs/sioux_compare_public.yaml",
                            "run_name_pattern": "fma_test_{origin}_{destination}",
                            "output_path_pattern": "FMA_R/artifacts/tuning/comparison/test/fma_od_{origin}_{destination}.json",
                        }
                    ],
                },
                "output": {
                    "output_root": str(tmp_path / "outputs"),
                    "json_name": "fma.json",
                    "csv_name": "fma.csv",
                    "summary_json_name": "fma_summary.json",
                    "summary_csv_name": "fma_summary.csv",
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    def fake_execute(*, project: str, config_path: Path, overrides):
        return {
            "algorithm": "FMA_COMPARE",
            "run_name": str(overrides["run_name"]),
            "scenario": "sioux_compare_public",
            "map_name": "SiouxFalls",
            "origin": int(overrides["origin"]),
            "destination": int(overrides["destination"]),
            "seed": 808,
            "kappa": 0.3,
            "tf": 1.05,
            "K": 20,
            "dataset_mode": "root_siouxfalls_canonical_edges",
            "variance_mode": "variance_npy",
            "evaluation_contract": "baseline_reference_plus_reproduction_recompute",
            "time_contract": "offline_is_reproduction_total_includes_reference",
            "metric_name": "prob_true",
            "metric_value": 0.7 + int(overrides["origin"]) / 100.0,
            "status": "completed",
            "timing": {
                "setup_time_s": 0.0,
                "reference_time_s": 0.2,
                "reproduction_time_s": 0.3,
                "offline_time_s": 0.3,
                "online_time_s": None,
                "total_time_s": 0.5,
            },
            "baseline": {"prob_true": 0.68, "g_delay_bound": 0.21, "on_time_lower": 0.79},
            "reproduction": {"metrics": {"prob_true": 0.7, "g_delay_bound": 0.2, "on_time_lower": 0.8}},
            "diff": {"prob_true_diff": 0.02},
        }

    monkeypatch.setattr("comparison.runner._execute_project_entry", fake_execute)
    payload = run_track_config(track_config_path)

    assert Path(payload["json_path"]).is_file()
    assert Path(payload["csv_path"]).is_file()
    assert Path(payload["summary_json_path"]).is_file()
    assert Path(payload["summary_csv_path"]).is_file()
    assert len(payload["rows"]) == 2
    assert {row["benchmark_name"] for row in payload["rows"]} == {"siouxfalls_shared_v1"}
    assert {row["od_list_name"] for row in payload["rows"]} == {"fma_test_od_list"}
    assert payload["aggregates"]["project_summaries"][0]["metric_name"] == "prob_true"
    shutil.rmtree(tmp_path)


def test_run_gp4_track_config_writes_summary(monkeypatch) -> None:
    tmp_path = _make_local_tmp_dir()
    od_list_path = tmp_path / "od_list.yaml"
    od_list_path.write_text(
        yaml.safe_dump(
            {
                "name": "gp4_test_od_list",
                "pairs": [
                    [1, 24],
                    [2, 23],
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    track_config_path = tmp_path / "track.yaml"
    track_config_path.write_text(
        yaml.safe_dump(
            {
                "track": "gp4",
                "benchmark_name": "siouxfalls_shared_v1",
                "environment_name": "wangdao",
                "benchmark": "gp4 benchmark",
                "generated_entries": {
                    "od_list_path": str(od_list_path),
                    "templates": [
                        {
                            "project": "GP4_R",
                            "config_path": "GP4_R/configs/runs/sioux_smoke.yaml",
                            "zetas": [1.0],
                            "output_path_pattern": "GP4_R/artifacts/tuning/comparison/test/gp4_od_{origin}_{destination}_zeta_{zeta_label}.json",
                        }
                    ],
                },
                "output": {
                    "output_root": str(tmp_path / "outputs"),
                    "json_name": "gp4.json",
                    "csv_name": "gp4.csv",
                    "summary_json_name": "gp4_summary.json",
                    "summary_csv_name": "gp4_summary.csv",
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    def fake_execute(*, project: str, config_path: Path, overrides):
        return {
            "algorithm": "GP4",
            "run_name": str(overrides["run_name"]),
            "scenario": "sioux_smoke",
            "origin": int(overrides["origin"]),
            "destination": int(overrides["destination"]),
            "zeta": float(overrides["zeta"]),
            "on_time_arrival_probability": 0.6 + int(overrides["origin"]) / 100.0,
            "offline_time_s": 0.2,
            "online_time_s": 0.0,
            "total_time_s": 0.2,
            "dataset_mode": "root_siouxfalls_canonical_edges",
            "distribution_mode": "gaussian_mean_var_link_model",
            "variance_source": "canonical_edge_var",
            "evaluation_contract": "upstream_aligned_proactive_sampling_with_plm_surrogate_backbone",
            "time_contract": "offline_equals_total_phase1_single",
            "graph_name": "sioux",
            "decision_value": 0.7,
            "selected_edge_id": 9,
            "time_budget": 33.0,
            "sample_count": 16,
        }

    monkeypatch.setattr("comparison.runner._execute_project_entry", fake_execute)
    payload = run_track_config(track_config_path)

    assert Path(payload["json_path"]).is_file()
    assert Path(payload["csv_path"]).is_file()
    assert Path(payload["summary_json_path"]).is_file()
    assert Path(payload["summary_csv_path"]).is_file()
    assert len(payload["rows"]) == 2
    assert {row["benchmark_name"] for row in payload["rows"]} == {"siouxfalls_shared_v1"}
    assert payload["aggregates"]["project_summaries"][0]["metric_name"] == "on_time_arrival_probability"
    assert len(payload["aggregates"]["project_zeta_summaries"]) == 1
    assert payload["rows"][0]["selected_edge_id"] == 9
    assert payload["rows"][0]["time_budget"] == 33.0
    shutil.rmtree(tmp_path)


def test_run_ge_ddrl_track_config_writes_summary(monkeypatch) -> None:
    tmp_path = _make_local_tmp_dir()
    od_list_path = tmp_path / "od_list.yaml"
    od_list_path.write_text(
        yaml.safe_dump(
            {
                "name": "ge_ddrl_test_od_list",
                "pairs": [
                    [1, 24],
                    [2, 23],
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    track_config_path = tmp_path / "track.yaml"
    track_config_path.write_text(
        yaml.safe_dump(
            {
                "track": "ge_ddrl",
                "benchmark_name": "siouxfalls_shared_v1",
                "environment_name": "wangdao",
                "benchmark": "ge_ddrl benchmark",
                "generated_entries": {
                    "od_list_path": str(od_list_path),
                    "templates": [
                        {
                            "project": "GE_DDRL_R",
                            "config_path": "GE_DDRL_R/configs/runs/sioux_smoke.yaml",
                            "output_path_pattern": "GE_DDRL_R/artifacts/tuning/comparison/test/ge_ddrl_od_{origin}_{destination}.json",
                        }
                    ],
                },
                "output": {
                    "output_root": str(tmp_path / "outputs"),
                    "json_name": "ge_ddrl.json",
                    "csv_name": "ge_ddrl.csv",
                    "summary_json_name": "ge_ddrl_summary.json",
                    "summary_csv_name": "ge_ddrl_summary.csv",
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    def fake_execute(*, project: str, config_path: Path, overrides):
        return {
            "algorithm": "GE-DDRL",
            "run_name": str(overrides["run_name"]),
            "scenario": "sioux_smoke",
            "origin": int(overrides["origin"]),
            "destination": int(overrides["destination"]),
            "seed": 0,
            "rsp_type": "LET",
            "rsp_parameter": 1.0,
            "dataset_mode": "root_siouxfalls_canonical_edges",
            "evaluation_contract": "upstream_training_core_with_gaussian_monte_carlo_reliability",
            "time_contract": "train_plus_eval_cpu_only",
            "metric_name": "success_rate",
            "metric_value": 0.7 + int(overrides["origin"]) / 100.0,
            "sample_count": 32,
            "origin_selection_mode": "explicit",
            "candidate_origin_count": 24,
            "policy_backend": "training_core",
            "decision_step_count": 5,
            "embedding_backend": "upstream_path2vec",
            "train_episodes": 2,
            "planned_mean_time": 28.0,
            "time_budget": 28.0,
            "network_node_count": 24,
            "network_edge_count": 76,
            "offline_time_s": 1.5,
            "online_time_s": 0.0,
            "total_time_s": 1.5,
            "status": "completed",
        }

    monkeypatch.setattr("comparison.runner._execute_project_entry", fake_execute)
    payload = run_track_config(track_config_path)

    assert Path(payload["json_path"]).is_file()
    assert Path(payload["csv_path"]).is_file()
    assert Path(payload["summary_json_path"]).is_file()
    assert Path(payload["summary_csv_path"]).is_file()
    assert len(payload["rows"]) == 2
    assert {row["benchmark_name"] for row in payload["rows"]} == {"siouxfalls_shared_v1"}
    assert payload["aggregates"]["project_summaries"][0]["metric_name"] == "success_rate"
    assert payload["rows"][0]["policy_backend"] == "training_core"
    assert payload["rows"][0]["time_budget"] == 28.0
    shutil.rmtree(tmp_path)


def test_write_index_and_review_mentions_non_comparability() -> None:
    tmp_path = _make_local_tmp_dir()
    artifact_paths = write_index_and_review(
        track_payloads=[
            {
                "track": "routing",
                "benchmark_name": "chengdu_weekday_peak_v1",
                "benchmark": "routing benchmark",
                "json_path": str(tmp_path / "routing.json"),
                "csv_path": str(tmp_path / "routing.csv"),
                "summary_json_path": str(tmp_path / "routing_summary.json"),
                "summary_csv_path": str(tmp_path / "routing_summary.csv"),
                "rows": [],
                "environment": {
                    "python_version": "3.11.0",
                    "python_executable": "python",
                    "platform": "test",
                    "package_versions": {},
                },
            },
            {
                "track": "learning",
                "benchmark_name": "siouxfalls_shared_v1",
                "benchmark": "learning benchmark",
                "json_path": str(tmp_path / "learning.json"),
                "csv_path": str(tmp_path / "learning.csv"),
                "rows": [],
                "environment": {
                    "python_version": "3.11.0",
                    "python_executable": "python",
                    "platform": "test",
                    "package_versions": {},
                },
            },
            {
                "track": "fma",
                "benchmark_name": "siouxfalls_shared_v1",
                "benchmark": "fma benchmark",
                "json_path": str(tmp_path / "fma.json"),
                "csv_path": str(tmp_path / "fma.csv"),
                "summary_json_path": str(tmp_path / "fma_summary.json"),
                "summary_csv_path": str(tmp_path / "fma_summary.csv"),
                "rows": [],
                "aggregates": {"project_summaries": []},
                "environment": {
                    "python_version": "3.11.0",
                    "python_executable": "python",
                    "platform": "test",
                    "package_versions": {},
                },
            },
            {
                "track": "gp4",
                "benchmark_name": "siouxfalls_shared_v1",
                "benchmark": "gp4 benchmark",
                "json_path": str(tmp_path / "gp4.json"),
                "csv_path": str(tmp_path / "gp4.csv"),
                "summary_json_path": str(tmp_path / "gp4_summary.json"),
                "summary_csv_path": str(tmp_path / "gp4_summary.csv"),
                "rows": [
                    {
                        "project": "GP4_R",
                        "variant": "GP4",
                        "run_name": "gp4_row",
                        "scenario": "sioux_smoke",
                        "origin": 1,
                        "destination": 24,
                        "zeta": 1.0,
                        "resolved_device": "cpu",
                        "status": "completed",
                        "metric_name": "on_time_arrival_probability",
                        "metric_value": 0.66,
                        "offline_time_s": 0.2,
                        "online_time_s": 0.0,
                        "total_time_s": 0.2,
                        "graph_name": "sioux",
                        "evaluation_contract": "upstream_aligned_proactive_sampling_with_plm_surrogate_backbone",
                        "selected_edge_id": 9,
                        "time_budget": 33.0,
                        "decision_value": 0.7,
                    }
                ],
                "aggregates": {
                    "project_summaries": [
                        {
                            "project": "GP4_R",
                            "row_count": 1,
                            "od_pair_count": 1,
                            "metric_name": "on_time_arrival_probability",
                            "mean_metric_value": 0.66,
                            "std_metric_value": 0.0,
                            "mean_offline_time_s": 0.2,
                            "mean_total_time_s": 0.2,
                        }
                    ],
                    "project_zeta_summaries": [
                        {
                            "project": "GP4_R",
                            "zeta": 1.0,
                            "row_count": 1,
                            "od_pair_count": 1,
                            "metric_name": "on_time_arrival_probability",
                            "mean_metric_value": 0.66,
                            "std_metric_value": 0.0,
                            "mean_offline_time_s": 0.2,
                            "mean_total_time_s": 0.2,
                        }
                    ],
                },
                "environment": {
                    "python_version": "3.11.0",
                    "python_executable": "python",
                    "platform": "test",
                    "package_versions": {},
                },
            },
            {
                "track": "ge_ddrl",
                "benchmark_name": "siouxfalls_shared_v1",
                "benchmark": "ge_ddrl benchmark",
                "json_path": str(tmp_path / "ge_ddrl.json"),
                "csv_path": str(tmp_path / "ge_ddrl.csv"),
                "summary_json_path": str(tmp_path / "ge_ddrl_summary.json"),
                "summary_csv_path": str(tmp_path / "ge_ddrl_summary.csv"),
                "rows": [
                    {
                        "project": "GE_DDRL_R",
                        "variant": "training_core",
                        "run_name": "ge_ddrl_row",
                        "scenario": "sioux_smoke",
                        "origin": 1,
                        "destination": 24,
                        "seed": 0,
                        "resolved_device": "cpu",
                        "status": "completed",
                        "metric_name": "success_rate",
                        "metric_value": 0.75,
                        "offline_time_s": 1.4,
                        "online_time_s": 0.0,
                        "total_time_s": 1.4,
                        "rsp_type": "LET",
                        "rsp_parameter": 1.0,
                        "evaluation_contract": "upstream_training_core_with_gaussian_monte_carlo_reliability",
                        "policy_backend": "training_core",
                        "time_budget": 27.5,
                        "sample_count": 32,
                        "decision_step_count": 6,
                    }
                ],
                "aggregates": {
                    "project_summaries": [
                        {
                            "project": "GE_DDRL_R",
                            "row_count": 1,
                            "od_pair_count": 1,
                            "metric_name": "success_rate",
                            "mean_metric_value": 0.75,
                            "std_metric_value": 0.0,
                            "mean_offline_time_s": 1.4,
                            "mean_total_time_s": 1.4,
                        }
                    ],
                },
                "environment": {
                    "python_version": "3.11.0",
                    "python_executable": "python",
                    "platform": "test",
                    "package_versions": {},
                },
            },
        ],
        output_root=tmp_path,
    )
    review_text = Path(artifact_paths["review_path"]).read_text(encoding="utf-8")
    total_review_text = Path(artifact_paths["total_review_path"]).read_text(encoding="utf-8")
    total_table_payload = yaml.safe_load(Path(artifact_paths["total_table_json_path"]).read_text(encoding="utf-8"))
    assert "No unified total score is reported" in review_text
    assert "FMA_R" in review_text
    assert "prob_true" in review_text
    assert "budget_alpha" in review_text
    assert "dataset_mode" in review_text
    assert "simulation_episodes" in review_text
    assert "seed" in review_text
    assert "GP4_R" in review_text
    assert "selected_edge_id" in review_text
    assert "time_budget" in review_text
    assert "GE_DDRL_R" in review_text
    assert "rsp_parameter" in review_text
    assert "decision_step_count" in review_text
    assert "annotated index, not a unified ranking" in total_review_text
    assert "Track Summary" in total_review_text
    assert "Project Summary" in total_review_text
    assert total_table_payload["rows"][0]["algorithm"] is not None
    assert total_table_payload["rows"][0]["benchmark_name"] is not None
    assert "track_summaries" in total_table_payload["summary"]
    assert "project_summaries" in total_table_payload["summary"]
    index_payload = yaml.safe_load(Path(artifact_paths["index_path"]).read_text(encoding="utf-8"))
    assert index_payload["tracks"][0]["benchmark_name"] == "chengdu_weekday_peak_v1"
    assert index_payload["tracks"][0]["summary_json_path"] == str(tmp_path / "routing_summary.json")
    assert index_payload["total_table"]["json_path"] == str(tmp_path / "comparison_total_table.json")
    shutil.rmtree(tmp_path)
