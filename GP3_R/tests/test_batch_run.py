import json
from dataclasses import replace
from pathlib import Path
import sys

import pytest
import osqp


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from gp3_r.app.config import CheckpointConfig, OutputConfig, ResumeConfig, RuntimeConfig, load_batch_run_config
from gp3_r.app.runner import run_batch


TEST_OUTPUT_ROOT = PROJECT_ROOT / "artifacts" / "tuning"


def _prepare_output_path(file_name: str) -> Path:
    TEST_OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    output_path = TEST_OUTPUT_ROOT / file_name
    if output_path.exists():
        output_path.unlink()
    return output_path


def _test_output_config(name_token: str) -> OutputConfig:
    return OutputConfig(
        log_dir=PROJECT_ROOT / "artifacts" / "logs",
        event_log_dir=PROJECT_ROOT / "artifacts" / "logs",
        ckpt_dir=PROJECT_ROOT / "artifacts" / "checkpoints" / name_token,
        log_name_pattern="{name_token}_{mode}_{ts}.log",
        event_name_pattern="{name_token}_{mode}_{ts}.jsonl",
        ckpt_name_pattern="{name_token}_{mode}_{ts}_iter_{iteration}_{tag}.ckpt.json",
    )


def test_run_batch_sioux_smoke_writes_summary() -> None:
    base_config = load_batch_run_config(PROJECT_ROOT / "configs/legacy/runs/sioux_batch_smoke.yaml")
    run_config = replace(
        base_config,
        output_path=_prepare_output_path("test_sioux_batch.json"),
        output=_test_output_config("sioux_batch"),
    )
    result = run_batch(run_config)

    assert result["summary"]["record_count"] == 2
    assert len(result["records"]) == 2
    assert all(record["status"] == "converged" for record in result["records"])
    assert result["source_map_id"] == 0
    assert result["source_dataset_name"] == "SiouxFalls"
    assert result["solver_backend"] == run_config.solver_backend
    assert result["requested_device"] == "cuda"
    assert result["resolved_device"] == ("cuda" if osqp.algebra_available("cuda") else "cpu")
    assert result["records"][0]["requested_device"] == "cuda"
    assert result["records"][0]["resolved_device"] == ("cuda" if osqp.algebra_available("cuda") else "cpu")
    assert result["runtime"]["event_log_path"].endswith(".jsonl")
    assert run_config.output_path.is_file()


def test_run_batch_shared_siouxfalls_adapter_writes_summary() -> None:
    base_config = load_batch_run_config(PROJECT_ROOT / "configs/runs/siouxfalls_shared_batch.yaml")
    run_config = replace(
        base_config,
        output_path=_prepare_output_path("test_siouxfalls_shared_batch.json"),
        output=_test_output_config("siouxfalls_shared_batch"),
    )
    result = run_batch(run_config)

    assert result["summary"]["record_count"] == 20
    assert len(result["records"]) == 20
    assert result["scenario"] == "siouxfalls_shared_v1"
    assert result["records"][0]["origin"] == 14
    assert all(record["destination"] == 22 for record in result["records"])
    assert result["metric_name"] == "empirical_mean_std_objective"
    assert result["mean_std_objective_source"] == "equal_weight_mean_of_child_empirical_path_rollout_mean_plus_zeta_std"
    assert result["summary"]["mean_empirical_mean_std_objective"] == pytest.approx(result["metric_value"])
    assert result["timing"]["decision_time_s"] == pytest.approx(result["timing"]["online_time_s"])
    assert result["solver_backend"] == run_config.solver_backend
    assert result["requested_device"] == "cuda"
    assert result["resolved_device"] == ("cuda" if osqp.algebra_available("cuda") else "cpu")
    assert Path(result["benchmark_report_path"]).is_file()
    report_payload = json.loads(Path(result["benchmark_report_path"]).read_text(encoding="utf-8"))
    assert report_payload["metric_name"] == "empirical_mean_std_objective"
    assert report_payload["benchmark_rows"][0]["task_family"] == "Mean-Std"
    assert report_payload["benchmark_rows"][0]["project_specific_metric_name"] == "max_relative_gap"
    assert report_payload["benchmark_rows"][0]["paper_supports_unseen_destination"] is False
    assert report_payload["benchmark_rows"][0]["reproduction_supports_unseen_destination"] is False
    assert report_payload["benchmark_rows"][0]["requested_device"] == "cuda"
    assert report_payload["benchmark_rows"][0]["resolved_device"] == ("cuda" if osqp.algebra_available("cuda") else "cpu")
    assert run_config.output_path.is_file()


def test_run_batch_rejects_checkpoint_runtime() -> None:
    base_config = load_batch_run_config(PROJECT_ROOT / "configs/legacy/runs/sioux_batch_smoke.yaml")
    run_config = replace(
        base_config,
        output_path=_prepare_output_path("test_sioux_batch_invalid_runtime.json"),
        output=_test_output_config("sioux_batch_invalid"),
        runtime=RuntimeConfig(
            checkpoint=CheckpointConfig(enabled=True, every_iterations=1, save_latest=True, save_best=False),
            resume=ResumeConfig(enabled=False, checkpoint_dir=None),
        ),
    )

    with pytest.raises(ValueError, match="batch mode does not support runtime checkpointing"):
        run_batch(run_config)
