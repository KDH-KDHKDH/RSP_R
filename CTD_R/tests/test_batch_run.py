from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from ctd_r.app.config import load_batch_run_config
from ctd_r.app.experiment import run_batch


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_template_batch" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def test_load_batch_run_config_reads_layered_sweep() -> None:
    config = load_batch_run_config(PROJECT_ROOT / "configs" / "legacy" / "runs" / "sioux_zeta_scan_smoke.json")
    assert config.mode == "batch"
    assert config.batch_kind == "sweep"
    assert config.sweep_axis == "zeta"
    assert config.sweep_values == (0.1, 1.0)
    assert config.od_mode == "single"
    assert config.train_ods_ref == "shared_smoke"
    assert config.eval_ods_ref == "shared_smoke"
    assert len(config.train_ods) == 1
    assert len(config.eval_ods) == 1
    assert config.train_ods == config.eval_ods
    assert config.origin == config.train_ods[0][0]
    assert config.destination == config.train_ods[0][1]
    assert config.comparison_eval.enabled is True
    assert config.comparison_eval.budget_alpha == 1.05


def test_load_batch_run_config_reads_shared_od_benchmark() -> None:
    config = load_batch_run_config(PROJECT_ROOT / "configs" / "runs" / "sioux_shared_benchmark_batch.yaml")
    assert config.mode == "batch"
    assert config.batch_kind == "shared_od_benchmark"
    assert config.sweep_axis is None
    assert config.sweep_values == ()
    assert config.od_mode == "multi"
    assert config.train_ods_ref == "shared_train_10"
    assert config.eval_ods_ref == "shared_eval_10"
    assert len(config.train_ods) == 10
    assert len(config.eval_ods) == 10
    assert config.train_ods == tuple((origin, 22) for origin in range(1, 11))
    assert config.eval_ods == tuple((origin, 22) for origin in range(11, 21))
    assert config.nu is None
    assert config.device == "cuda"
    assert config.online_eval_device == "cpu"
    assert config.comparison_eval.enabled is True
    assert config.benchmark.name == "siouxfalls_shared_v1"


def test_run_batch_executes_short_zeta_scan() -> None:
    tmp_dir = _make_local_tmp_dir()
    config_path = tmp_dir / "batch.json"
    config_path.write_text(
        json.dumps(
            {
                "mode": "batch",
                "run_name": "sioux_batch_test",
                "scenario": str((PROJECT_ROOT / "configs" / "legacy" / "scenarios" / "sioux_falls_smoke.yaml").resolve()),
                "preset": str((PROJECT_ROOT / "configs" / "legacy" / "presets" / "sioux_default.yaml").resolve()),
                "episodes": 40,
                "average_runs": 1,
                "interval": 20,
                "output_path": str((tmp_dir / "batch.json").resolve()),
                "sweep": {"axis": "zeta", "values": [0.1]},
                "output": {
                    "log_dir": str((tmp_dir / "logs").resolve()),
                    "ckpt_dir": str((tmp_dir / "checkpoints").resolve())
                },
                "comparison_eval": {
                    "enabled": False
                }
            }
        ),
        encoding="utf-8",
    )
    summary = run_batch(config_path)
    assert summary["mode"] == "batch"
    assert summary["batch_kind"] == "sweep"
    assert summary["sweep_axis"] == "zeta"
    assert set(summary["results"]) == {"0.1"}
    shutil.rmtree(tmp_dir)


def test_run_batch_executes_short_shared_od_benchmark() -> None:
    tmp_dir = _make_local_tmp_dir()
    config_path = tmp_dir / "shared_batch.json"
    config_path.write_text(
        json.dumps(
            {
                "mode": "batch",
                "run_name": "sioux_shared_batch_test",
                "scenario": str((PROJECT_ROOT / "configs" / "scenarios" / "sioux_shared_benchmark_batch.yaml").resolve()),
                "preset": str((PROJECT_ROOT / "configs" / "legacy" / "presets" / "sioux_default.yaml").resolve()),
                "episodes": 40,
                "average_runs": 1,
                "interval": 20,
                "algorithms": ["ctd_lambda"],
                "seed": 0,
                "output_path": str((tmp_dir / "shared_batch_result.json").resolve()),
                "output": {
                    "log_dir": str((tmp_dir / "logs").resolve()),
                    "ckpt_dir": str((tmp_dir / "checkpoints").resolve())
                },
                "comparison_eval": {
                    "enabled": True,
                    "evaluation_episodes": 32,
                    "budget_alpha": 1.05,
                    "seed_offset": 321
                }
            }
        ),
        encoding="utf-8",
    )
    summary = run_batch(config_path)
    assert summary["mode"] == "batch"
    assert summary["batch_kind"] == "shared_od_benchmark"
    assert summary["od_pair_count"] == 20
    assert summary["metric_name"] == "empirical_mean_std_objective"
    assert summary["data_audit"]["edge_variance_source"] == "canonical_cost_std"
    assert len(summary["records"]) == 20
    assert summary["requested_device"] == "cuda"
    assert summary["resolved_device"] in {"cpu", "cuda"}
    assert summary["training_device_requested"] == "cuda"
    assert summary["training_device_resolved"] in {"cpu", "cuda"}
    assert summary["online_eval_device_requested"] == "cpu"
    assert summary["online_eval_device_resolved"] == "cpu"
    assert len(summary["benchmark_rows"]) == 1
    assert summary["benchmark_rows"][0]["task_family"] == "Mean-Std"
    assert summary["benchmark_rows"][0]["primary_metric_name"] == "empirical_mean_std_objective"
    assert summary["benchmark_rows"][0]["edge_variance_source"] == "canonical_cost_std"
    assert summary["evaluation_contract"] == "shared_eval_equal_weight_mean_of_single_od_empirical_mean_plus_zeta_std"
    assert summary["primary_evaluation_contract"] == "shared_eval_equal_weight_mean_of_single_od_empirical_mean_plus_zeta_std"
    assert (
        summary["supplementary_success_eval_contract"]
        == "shared_eval_equal_weight_mean_of_single_od_post_train_success_rate_at_let_path_mean_cost_times_budget_alpha"
    )
    benchmark_row = summary["benchmark_rows"][0]
    assert benchmark_row["zeta"] == 1.0
    assert benchmark_row["training_device_requested"] == "cuda"
    assert benchmark_row["online_eval_device_resolved"] == "cpu"
    assert benchmark_row["primary_metric_value"] > 1.0
    assert 0.0 <= benchmark_row["empirical_sota_at_T"] <= 1.0
    child_metric_values = [float(record["metric_value"]) for record in summary["records"] if record["metric_value"] is not None]
    assert abs(benchmark_row["primary_metric_value"] - (sum(child_metric_values) / len(child_metric_values))) < 1e-9
    recomputed_from_published_fields = benchmark_row["empirical_mean"] + benchmark_row["zeta"] * benchmark_row["empirical_std"]
    assert abs(benchmark_row["aggregate_recomputed_mean_std_objective"] - recomputed_from_published_fields) < 1e-9
    assert benchmark_row["empirical_mean_std_objective"] == benchmark_row["primary_metric_value"]
    assert benchmark_row["primary_evaluation_contract"] == summary["primary_evaluation_contract"]
    assert benchmark_row["supplementary_success_eval_contract"] == summary["supplementary_success_eval_contract"]
    assert benchmark_row["paper_supports_unseen_destination"] is False
    assert benchmark_row["reproduction_supports_unseen_destination"] is False
    assert Path(summary["benchmark_report_path"]).is_file()
    shutil.rmtree(tmp_dir)


def test_run_batch_executes_short_anaheim_all_to_one_benchmark() -> None:
    tmp_dir = _make_local_tmp_dir()
    odlist_path = tmp_dir / "anaheim_odlists.yaml"
    scenario_path = tmp_dir / "anaheim_batch.yaml"
    config_path = tmp_dir / "anaheim_batch_run.yaml"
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
    scenario_path.write_text(
        yaml.safe_dump(
            {
                "scenario_name": "anaheim_shared_50x50_test",
                "kind": "sioux_tntp",
                "benchmark": {
                        "name": "anaheim_shared_50x50_v1",
                        "family": "anaheim_shared_50x50",
                    "metric_name": "empirical_mean_std_objective",
                },
                "network_path": str((PROJECT_ROOT.parent / "data" / "datasets" / "anaheim" / "edges.csv").resolve()),
                "trips_path": str((PROJECT_ROOT.parent / "data" / "datasets" / "anaheim" / "demand.csv").resolve()),
                "od_path": str(odlist_path.resolve()),
                "od_mode": "multi",
                "train_ods_ref": "shared_train_50",
                "eval_ods_ref": "shared_eval_50",
                "reference_mode": "let_path_surrogate",
                "max_steps": 128,
                "batch_kind": "shared_od_benchmark",
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    config_path.write_text(
        yaml.safe_dump(
            {
                "mode": "batch",
                "run_name": "anaheim_shared_50x50_test",
                "scenario": str(scenario_path.resolve()),
                "preset": str((PROJECT_ROOT / "configs" / "presets" / "anaheim_default.yaml").resolve()),
                "episodes": 20,
                "average_runs": 1,
                "interval": 10,
                "algorithms": ["ctd_lambda"],
                "seed": 0,
                "output_path": str((tmp_dir / "anaheim_batch_result.json").resolve()),
                "output": {
                    "log_dir": str((tmp_dir / "logs").resolve()),
                    "ckpt_dir": str((tmp_dir / "checkpoints").resolve()),
                },
                "comparison_eval": {
                    "enabled": True,
                    "evaluation_episodes": 8,
                    "budget_alpha": 1.05,
                    "seed_offset": 321,
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    summary = run_batch(config_path)
    assert summary["mode"] == "batch"
    assert summary["run_name"] == "anaheim_shared_50x50_test"
    assert summary["od_pair_count"] == 1
    assert summary["record_count"] == 1
    assert summary["benchmark_name"] == "anaheim_shared_50x50_v1"
    assert summary["records"][0]["origin"] == 4
    assert summary["records"][0]["destination"] == 30
    assert summary["records"][0]["comparison_eval"]["metric_name"] == "success_rate"
    assert 0.0 <= summary["records"][0]["comparison_eval"]["metric_value"] <= 1.0
    shutil.rmtree(tmp_dir)
