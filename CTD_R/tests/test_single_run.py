from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from ctd_r.app.config import load_single_run_config
from ctd_r.app.runner import run_single
from ctd_r.eval.io import load_tntp_network, load_tntp_trips


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_template_single" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def test_load_single_run_config_reads_layered_toy_run() -> None:
    config = load_single_run_config(PROJECT_ROOT / "configs" / "runs" / "toy_smoke.json")
    assert config.kind == "toy"
    assert config.scenario_name == "toy_smoke"
    assert config.zeta == 1.0


def test_load_single_run_config_reads_compare_eval_contract() -> None:
    config = load_single_run_config(PROJECT_ROOT / "configs" / "runs" / "sioux_compare_1_24.json")
    assert config.kind == "sioux_tntp"
    assert config.network_path is not None
    assert config.network_path.name == "edges.csv"
    assert config.trips_path is not None
    assert config.trips_path.name == "demand.csv"
    assert config.comparison_eval.enabled is True
    assert config.comparison_eval.budget_alpha == 1.05
    assert config.comparison_eval.evaluation_episodes == 2048


def test_canonical_sioux_csv_loaders_match_public_contract() -> None:
    network = load_tntp_network(PROJECT_ROOT.parent / "data" / "datasets" / "siouxfalls" / "edges.csv")
    trips = load_tntp_trips(PROJECT_ROOT.parent / "data" / "datasets" / "siouxfalls" / "demand.csv")

    assert network.node_count == 24
    assert network.link_count == 76
    assert network.zone_count == 24
    assert network.edges[0].init_node == 1
    assert network.edges[0].term_node == 2
    assert network.edges[0].free_flow_time == 6.0
    assert trips.zone_count == 24
    assert trips.total_od_flow == 360600.0
    assert trips.demand[1][24] == 100.0


def test_run_single_executes_toy_and_small_graph() -> None:
    toy_summary = run_single(PROJECT_ROOT / "configs" / "runs" / "toy_smoke.json")
    assert toy_summary["mode"] == "single"
    assert toy_summary["scenario"] == "toy_smoke"
    assert toy_summary["toy_network"]["true_best_action_1based"] == 1

    graph_summary = run_single(PROJECT_ROOT / "configs" / "runs" / "small_graph_smoke.json")
    assert graph_summary["mode"] == "single"
    assert graph_summary["scenario"] == "small_graph_smoke"
    assert graph_summary["true_best_path"]["edge_ids"] == [1, 5]


def test_run_single_executes_short_sioux_override() -> None:
    tmp_dir = _make_local_tmp_dir()
    config_path = tmp_dir / "sioux_single.json"
    config_path.write_text(
        json.dumps(
            {
                "mode": "single",
                "run_name": "sioux_single_test",
                "scenario": str((PROJECT_ROOT / "configs" / "scenarios" / "sioux_falls_smoke.json").resolve()),
                "preset": str((PROJECT_ROOT / "configs" / "presets" / "sioux_default.json").resolve()),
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
    assert summary["origin"] == 1
    assert summary["destination"] == 15
    assert summary["seed"] == 0
    assert summary["dataset_mode"] == "root_siouxfalls_canonical_tables"
    assert summary["evaluation_contract"] == "training_core_plus_post_train_success_eval"
    assert summary["time_contract"] == "reference_prep_plus_offline_train_plus_online_eval"
    assert summary["data_audit"]["source_repo"] == "repository_root_data"
    assert summary["timing"]["offline_time_s"] >= 0.0
    assert summary["timing"]["total_time_s"] >= summary["timing"]["offline_time_s"]
    algorithm_summary = summary["algorithms"]["ctd_lambda"]
    assert algorithm_summary["comparison_eval"]["metric_name"] == "success_rate"
    assert algorithm_summary["comparison_eval"]["budget_alpha"] == 1.05
    assert 0.0 <= algorithm_summary["comparison_eval"]["metric_value"] <= 1.0
    assert Path(summary["log_path"]).is_file()
    shutil.rmtree(tmp_dir)
