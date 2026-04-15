from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path

import pytest
import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from ctd_r.app.config import load_batch_run_config, load_single_run_config
from ctd_r.app.runner import run_single
from ctd_r.eval.io import load_tntp_network, load_tntp_trips


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_template_single" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def test_load_single_run_config_reads_shared_sioux_default_contract() -> None:
    config = load_single_run_config(PROJECT_ROOT / "configs" / "legacy" / "runs" / "sioux_smoke.yaml")
    assert config.kind == "sioux_tntp"
    assert config.od_mode == "single"
    assert config.train_ods_ref == "shared_smoke"
    assert config.eval_ods_ref == "shared_smoke"
    assert len(config.train_ods) == 1
    assert len(config.eval_ods) == 1
    assert config.train_ods == config.eval_ods
    assert config.origin == config.train_ods[0][0]
    assert config.destination == config.train_ods[0][1]
    assert config.origin == 2
    assert config.destination == 13
    assert config.max_steps == 24
    assert config.nu is None
    assert config.seed == 0
    assert config.device == "cuda"
    assert config.online_eval_device == "cpu"
    assert config.comparison_eval.enabled is True
    assert config.comparison_eval.budget_alpha == 1.05
    assert config.benchmark.name == "siouxfalls_shared_v1"
    assert config.benchmark.metric_name == "empirical_mean_std_objective"


def test_canonical_sioux_csv_loaders_match_public_contract() -> None:
    network = load_tntp_network(PROJECT_ROOT.parent / "data" / "datasets" / "siouxfalls" / "edges.csv")
    trips = load_tntp_trips(PROJECT_ROOT.parent / "data" / "datasets" / "siouxfalls" / "demand.csv")

    assert network.node_count == 24
    assert network.link_count == 76
    assert network.zone_count == 24
    assert network.edges[0].init_node == 1
    assert network.edges[0].term_node == 2
    assert network.edges[0].free_flow_time == 6.0
    assert network.edges[0].std_cost is not None
    assert network.edges[0].std_cost > 0.0
    assert trips.zone_count == 24
    assert trips.total_od_flow == 360600.0
    assert trips.demand[1][24] == 100.0


def test_load_single_run_config_reads_chengdu_public_contract() -> None:
    config = load_single_run_config(PROJECT_ROOT / "configs" / "legacy" / "runs" / "chengdu_weekday_peak_single_slot_official.yaml")
    assert config.kind == "sioux_tntp"
    assert config.od_mode == "single"
    assert config.train_ods_ref == "shared_smoke"
    assert config.eval_ods_ref == "shared_smoke"
    assert config.train_ods == ((1, 81),)
    assert config.eval_ods == ((1, 81),)
    assert config.origin == 1
    assert config.destination == 81
    assert config.reference_mode == "let_path_surrogate"
    assert config.device == "cuda"
    assert config.online_eval_device == "cpu"
    assert config.network_path.as_posix().endswith("data/datasets/chengdu/weekday_peak/edges.csv")
    assert config.trips_path.as_posix().endswith("data/datasets/chengdu/weekday_peak/demand.csv")


def test_canonical_chengdu_csv_loaders_match_public_contract() -> None:
    network = load_tntp_network(PROJECT_ROOT.parent / "data" / "datasets" / "chengdu" / "weekday_peak" / "edges.csv")
    trips = load_tntp_trips(PROJECT_ROOT.parent / "data" / "datasets" / "chengdu" / "weekday_peak" / "demand.csv")

    assert network.node_count == 1902
    assert network.link_count == 5943
    assert network.zone_count == 1902
    assert network.edges[0].std_cost is not None
    assert trips.zone_count == 1674
    assert trips.total_od_flow == 30.0
    assert trips.demand[1][81] == 1.0


def test_load_single_run_config_reads_anaheim_public_contract() -> None:
    config = load_single_run_config(PROJECT_ROOT / "configs" / "legacy" / "runs" / "anaheim_smoke.yaml")
    assert config.kind == "sioux_tntp"
    assert config.od_mode == "single"
    assert config.train_ods_ref == "shared_smoke"
    assert config.eval_ods_ref == "shared_smoke"
    assert config.train_ods == ((4, 2),)
    assert config.eval_ods == ((4, 2),)
    assert config.origin == 4
    assert config.destination == 2
    assert config.reference_mode == "let_path_surrogate"
    assert config.network_path.as_posix().endswith("data/datasets/anaheim/edges.csv")
    assert config.trips_path.as_posix().endswith("data/datasets/anaheim/demand.csv")
    assert config.benchmark.name == "anaheim_shared_v1"
    assert config.device == "cpu"
    assert config.online_eval_device == "cpu"


def test_canonical_anaheim_csv_loaders_match_public_contract() -> None:
    network = load_tntp_network(PROJECT_ROOT.parent / "data" / "datasets" / "anaheim" / "edges.csv")
    trips = load_tntp_trips(PROJECT_ROOT.parent / "data" / "datasets" / "anaheim" / "demand.csv")

    assert network.node_count == 416
    assert network.link_count == 914
    assert network.zone_count == 416
    assert network.edges[0].init_node == 1
    assert network.edges[0].term_node == 117
    assert network.edges[0].free_flow_time == 1.152919868912
    assert network.edges[0].std_cost is not None
    assert network.edges[0].std_cost > 0.0
    assert trips.zone_count == 38
    assert trips.total_od_flow == pytest.approx(104694.4)
    assert trips.demand[4][2] == 2106.7


def test_load_batch_run_config_reads_anaheim_50x50_contract() -> None:
    config = load_batch_run_config(PROJECT_ROOT / "configs" / "runs" / "anaheim_shared_50x50_batch.yaml")
    assert config.kind == "sioux_tntp"
    assert config.od_mode == "multi"
    assert config.run_name == "anaheim_shared_50x50_batch"
    assert config.train_ods_ref == "shared_train_50"
    assert config.eval_ods_ref == "shared_eval_50"
    assert config.reference_mode == "let_path_surrogate"
    assert len(config.train_ods) == 50
    assert len(config.eval_ods) == 50
    assert config.network_path.as_posix().endswith("data/datasets/anaheim/edges.csv")
    assert config.trips_path.as_posix().endswith("data/datasets/anaheim/demand.csv")
    assert config.benchmark.name == "anaheim_shared_50x50_v1"
    assert config.device == "cpu"
    assert config.online_eval_device == "cpu"


def test_run_single_executes_short_anaheim_override() -> None:
    tmp_dir = _make_local_tmp_dir()
    config_path = tmp_dir / "anaheim_single.json"
    odlist_path = tmp_dir / "anaheim_odlists.yaml"
    odlist_path.write_text(
        yaml.safe_dump(
            {
                "schema_version": "odlists.v1",
                "dataset": "anaheim_test",
                "od_lists": {
                    "shared_train_50": [[4, 30]],
                    "shared_eval_50": [[4, 30]],
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    config_path.write_text(
        json.dumps(
            {
                "mode": "single",
                "run_name": "anaheim_single_test",
                "scenario": str((PROJECT_ROOT / "configs" / "legacy" / "scenarios" / "anaheim_smoke.yaml").resolve()),
                "preset": str((PROJECT_ROOT / "configs" / "legacy" / "presets" / "sioux_default.yaml").resolve()),
                "episodes": 60,
                "average_runs": 1,
                "interval": 20,
                "algorithms": ["ctd_lambda"],
                "seed": 0,
                "od_path": str(odlist_path.resolve()),
                "od_mode": "single",
                "train_ods_ref": "shared_train_50",
                "eval_ods_ref": "shared_eval_50",
                "reference_mode": "let_path_surrogate",
                "comparison_eval": {
                    "enabled": True,
                    "evaluation_episodes": 16,
                    "budget_alpha": 1.05,
                    "seed_offset": 321
                },
                "output_path": str((tmp_dir / "anaheim_single.json").resolve()),
                "output": {
                    "log_dir": str((tmp_dir / "logs").resolve()),
                    "ckpt_dir": str((tmp_dir / "checkpoints").resolve())
                }
            }
        ),
        encoding="utf-8",
    )
    summary = run_single(config_path)
    assert summary["mode"] == "single"
    assert summary["origin"] == 4
    assert summary["destination"] == 30
    assert summary["dataset_mode"] == "root_anaheim_canonical_tables"
    assert summary["benchmark_name"] == "anaheim_shared_v1"
    assert summary["algorithms"]["ctd_lambda"]["comparison_eval"]["metric_name"] == "success_rate"
    assert 0.0 <= summary["algorithms"]["ctd_lambda"]["comparison_eval"]["metric_value"] <= 1.0
    shutil.rmtree(tmp_dir)


def test_run_single_executes_short_sioux_override() -> None:
    tmp_dir = _make_local_tmp_dir()
    config_path = tmp_dir / "sioux_single.json"
    config_path.write_text(
        json.dumps(
            {
                "mode": "single",
                "run_name": "sioux_single_test",
                "scenario": str((PROJECT_ROOT / "configs" / "legacy" / "scenarios" / "sioux_falls_smoke.yaml").resolve()),
                "preset": str((PROJECT_ROOT / "configs" / "legacy" / "presets" / "sioux_default.yaml").resolve()),
                "episodes": 100,
                "average_runs": 1,
                "interval": 25,
                "algorithms": ["ctd_lambda"],
                "seed": 0,
                "comparison_eval": {
                    "enabled": True,
                    "evaluation_episodes": 32,
                    "budget_alpha": 1.05,
                    "seed_offset": 321
                },
                "output_path": str((tmp_dir / "sioux_single.json").resolve()),
                "output": {
                    "log_dir": str((tmp_dir / "logs").resolve()),
                    "ckpt_dir": str((tmp_dir / "checkpoints").resolve())
                }
            }
        ),
        encoding="utf-8",
    )
    summary = run_single(config_path)
    assert summary["mode"] == "single"
    assert summary["scenario"] == "sioux_falls_smoke"
    assert summary["origin"] == 2
    assert summary["destination"] == 13
    assert summary["od_mode"] == "single"
    assert summary["train_ods_ref"] == "shared_smoke"
    assert summary["eval_ods_ref"] == "shared_smoke"
    assert summary["seed"] == 0
    assert summary["dataset_mode"] == "root_siouxfalls_canonical_tables"
    assert summary["evaluation_contract"] == "single_od_empirical_mean_plus_zeta_std_from_post_train_policy_rollouts"
    assert summary["primary_evaluation_contract"] == "single_od_empirical_mean_plus_zeta_std_from_post_train_policy_rollouts"
    assert (
        summary["supplementary_success_eval_contract"]
        == "single_od_post_train_success_rate_at_let_path_mean_cost_times_budget_alpha"
    )
    assert summary["time_contract"] == "reference_prep_plus_offline_train_plus_online_eval"
    assert summary["requested_device"] == "cuda"
    assert summary["resolved_device"] in {"cpu", "cuda"}
    assert summary["training_device_requested"] == "cuda"
    assert summary["training_device_resolved"] in {"cpu", "cuda"}
    assert summary["online_eval_device_requested"] == "cpu"
    assert summary["online_eval_device_resolved"] == "cpu"
    assert summary["data_audit"]["edge_variance_source"] == "canonical_cost_std"
    assert summary["benchmark_name"] == "siouxfalls_shared_v1"
    assert summary["benchmark_metric_name"] == "empirical_mean_std_objective"
    assert summary["data_audit"]["source_repo"] == "repository_root_data"
    assert summary["timing"]["setup_time_s"] >= 0.0
    assert summary["timing"]["train_time_s"] >= 0.0
    assert summary["timing"]["decision_time_s"] >= 0.0
    assert summary["timing"]["total_time_s"] >= summary["timing"]["train_time_s"]
    algorithm_summary = summary["algorithms"]["ctd_lambda"]
    assert algorithm_summary["comparison_eval"]["metric_name"] == "success_rate"
    assert algorithm_summary["comparison_eval"]["budget_alpha"] == 1.05
    assert 0.0 <= algorithm_summary["comparison_eval"]["metric_value"] <= 1.0
    assert algorithm_summary["final_path_from_mean_q"] is not None
    assert (
        algorithm_summary["comparison_eval"]["policy_path_edge_ids"]
        == algorithm_summary["final_path_from_mean_q"]["edge_ids"]
    )
    assert (
        algorithm_summary["comparison_eval"]["policy_path_node_path"]
        == algorithm_summary["final_path_from_mean_q"]["node_path"]
    )
    assert algorithm_summary["comparison_eval"]["policy_path_source"] == algorithm_summary["final_path_extraction_mode"]
    assert Path(summary["log_path"]).is_file()
    assert Path(summary["benchmark_report_path"]).is_file()
    benchmark_report = json.loads(Path(summary["benchmark_report_path"]).read_text(encoding="utf-8"))
    assert benchmark_report["metric_name"] == "empirical_mean_std_objective"
    assert benchmark_report["benchmark_rows"][0]["task_family"] == "Mean-Std"
    assert benchmark_report["benchmark_rows"][0]["primary_metric_name"] == "empirical_mean_std_objective"
    assert benchmark_report["benchmark_rows"][0]["training_device_requested"] == "cuda"
    assert benchmark_report["benchmark_rows"][0]["online_eval_device_resolved"] == "cpu"
    assert benchmark_report["benchmark_rows"][0]["paper_supports_unseen_destination"] is False
    assert benchmark_report["benchmark_rows"][0]["reproduction_supports_unseen_destination"] is False
    assert benchmark_report["benchmark_rows"][0]["zeta"] == summary["zeta"]
    assert benchmark_report["benchmark_rows"][0]["empirical_sota_at_T"] is not None
    expected_objective = (
        benchmark_report["benchmark_rows"][0]["empirical_mean"]
        + benchmark_report["benchmark_rows"][0]["zeta"] * benchmark_report["benchmark_rows"][0]["empirical_std"]
    )
    assert abs(benchmark_report["benchmark_rows"][0]["primary_metric_value"] - expected_objective) < 1e-9
    assert benchmark_report["benchmark_rows"][0]["empirical_mean_std_objective"] == benchmark_report["benchmark_rows"][0]["primary_metric_value"]
    assert benchmark_report["benchmark_rows"][0]["primary_evaluation_contract"] == summary["primary_evaluation_contract"]
    assert (
        benchmark_report["benchmark_rows"][0]["supplementary_success_eval_contract"]
        == summary["supplementary_success_eval_contract"]
    )
    assert benchmark_report["benchmark_rows"][0]["setup_time_s"] >= 0.0
    shutil.rmtree(tmp_dir)
