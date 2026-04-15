from dataclasses import replace
import json
from pathlib import Path
import sys

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from gp3_r.app import runner as runner_module
from gp3_r.app.config import CheckpointConfig, OutputConfig, ResumeConfig, RuntimeConfig, load_single_run_config
from gp3_r.app.runner import run_single
from gp3_r.eval.io import load_network
from gp3_r.eval.network import enumerate_simple_paths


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


def test_run_single_simple_matches_exact_optimum() -> None:
    base_config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/simple_smoke.yaml")
    run_config = replace(
        base_config,
        output_path=_prepare_output_path("test_simple_smoke.json"),
        output=_test_output_config("simple_smoke"),
    )
    result = run_single(run_config)
    network = load_network("simple_parallel", {"edge_count": 50}, 1, 2, "simple_parallel_smoke")
    exact_path = min(enumerate_simple_paths(network, zeta=1.0), key=lambda item: item.objective_value)

    assert result["status"] == "converged"
    assert result["objective_value"] == exact_path.objective_value
    assert result["path_edge_indices"] == [edge_id + 1 for edge_id in exact_path.edge_ids]
    assert result["source_alignment_mode"] == "matlab_public_smoke"
    assert result["exact_fallback_enabled"] is True
    assert result["runtime"]["log_path"].endswith(".log")
    assert result["runtime"]["event_log_path"].endswith(".jsonl")
    assert result["timing"]["offline_time_s"] >= 0.0
    assert result["timing"]["online_time_s"] >= 0.0
    assert run_config.output_path.is_file()


def test_run_single_sioux_matches_exact_public_optimum() -> None:
    base_config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/sioux_smoke.yaml")
    run_config = replace(
        base_config,
        output_path=_prepare_output_path("test_sioux_smoke.json"),
        output=_test_output_config("sioux_smoke"),
    )
    result = run_single(run_config)
    network = load_network("gp3_source_dataset", {"map_id": 0, "dataset_name": "SiouxFalls"}, 1, 2, "sioux_public_smoke")
    exact_path = min(enumerate_simple_paths(network, zeta=1.0), key=lambda item: item.objective_value)

    assert result["status"] == "converged"
    assert abs(result["objective_value"] - exact_path.objective_value) <= 1e-8
    assert abs(result["mean_cost"] - exact_path.mean_cost) <= 1e-8
    assert result["source_map_id"] == 0
    assert result["source_dataset_name"] == "SiouxFalls"
    assert result["source_alignment_mode"] == "dual_source_public"
    assert result["dataset_mode"] == "public_source_aligned"
    assert result["covariance_mode"] == "full_covariance_from_source"
    assert result["evaluation_contract"] == "single_stage_solve_plus_gaussian_path_rollout_eval"
    assert result["time_contract"] == "offline_solve_plus_online_gaussian_rollout_eval"
    assert result["runtime"]["checkpoint_enabled"] is False
    assert result["timing"]["total_time_s"] >= 0.0
    assert run_config.output_path.is_file()


def test_run_single_shared_siouxfalls_adapter_converges() -> None:
    base_config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/siouxfalls_shared_smoke.yaml")
    run_config = replace(
        base_config,
        output_path=_prepare_output_path("test_siouxfalls_shared_smoke.json"),
        output=_test_output_config("siouxfalls_shared_smoke"),
    )
    result = run_single(run_config)

    assert result["status"] == "converged"
    assert result["scenario"] == "siouxfalls_shared_v1"
    assert result["origin"] == 1
    assert result["destination"] == 24
    assert result["source_dataset_name"] == "SiouxFalls"
    assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert result["metric_name"] == "empirical_mean_std_objective"
    assert result["empirical_mean_std_objective"] == pytest.approx(result["metric_value"])
    assert result["empirical_mean_std_objective"] == pytest.approx(result["empirical_mean"] + result["zeta"] * result["empirical_std"])
    assert result["mean_std_objective_source"] == "empirical_path_rollout_mean_plus_zeta_std"
    assert result["evaluation_contract"] == "single_stage_solve_plus_gaussian_path_rollout_eval"
    assert result["time_contract"] == "offline_solve_plus_online_gaussian_rollout_eval"
    assert Path(result["benchmark_report_path"]).is_file()
    assert run_config.output_path.is_file()


def test_contract_payload_marks_root_chengdu_approximation() -> None:
    config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/chengdu_compare_zeta_1.yaml")
    payload = runner_module._comparison_contract_payload(
        dataset_kind=config.dataset_kind,
        dataset_options=config.dataset_options,
        source=config.source,
    )

    assert payload["dataset_mode"] == "root_chengdu_canonical_edges"
    assert payload["covariance_mode"] == "diagonal_from_edge_cost_var"
    assert payload["evaluation_contract"] == "single_stage_solve_plus_gaussian_path_rollout_eval"
    assert payload["time_contract"] == "offline_solve_plus_online_gaussian_rollout_eval"


def test_run_single_checkpoint_resume_matches_fresh_run() -> None:
    base_config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/simple_smoke.yaml")
    checkpoint_dir = PROJECT_ROOT / "artifacts" / "checkpoints" / "test_resume"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_output = replace(_test_output_config("simple_resume"), ckpt_dir=checkpoint_dir)
    partial_config = replace(
        base_config,
        output_path=_prepare_output_path("test_simple_resume_partial.json"),
        output=checkpoint_output,
        runtime=RuntimeConfig(
            checkpoint=CheckpointConfig(enabled=True, every_iterations=1, save_latest=True, save_best=False),
            resume=ResumeConfig(enabled=False, checkpoint_dir=None),
        ),
        gap_tolerance=1e-12,
        max_iterations=1,
    )
    partial_result = run_single(partial_config)
    checkpoint_paths = [Path(path) for path in partial_result["runtime"]["checkpoint_paths"]]
    assert checkpoint_paths

    resumed_config = replace(
        base_config,
        output_path=_prepare_output_path("test_simple_resume_final.json"),
        output=checkpoint_output,
        runtime=RuntimeConfig(
            checkpoint=CheckpointConfig(enabled=True, every_iterations=1, save_latest=True, save_best=False),
            resume=ResumeConfig(enabled=True, checkpoint_dir=checkpoint_dir),
        ),
        gap_tolerance=1e-12,
        max_iterations=8,
    )
    fresh_config = replace(
        base_config,
        output_path=_prepare_output_path("test_simple_resume_fresh.json"),
        output=_test_output_config("simple_resume_fresh"),
        gap_tolerance=1e-12,
        max_iterations=8,
    )

    resumed_result = run_single(resumed_config)
    fresh_result = run_single(fresh_config)

    assert resumed_result["objective_value"] == fresh_result["objective_value"]
    assert resumed_result["path_edge_indices"] == fresh_result["path_edge_indices"]
    assert resumed_result["runtime"]["resume_loaded_count"] == 1
    assert resumed_result["runtime"]["checkpoint_enabled"] is True


def test_run_single_logs_run_failed_event(monkeypatch: pytest.MonkeyPatch) -> None:
    base_config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/simple_smoke.yaml")
    run_config = replace(
        base_config,
        run_name="single_failure",
        output_path=_prepare_output_path("test_single_failure.json"),
        output=_test_output_config("single_failure"),
    )

    def explode(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(runner_module, "load_network", explode)
    with pytest.raises(RuntimeError, match="boom"):
        run_single(run_config)

    log_files = sorted((PROJECT_ROOT / "artifacts" / "logs").glob("single_failure_single_*.jsonl"))
    assert log_files
    records = [json.loads(line) for line in log_files[-1].read_text(encoding="utf-8").splitlines()]
    assert any(record["event"] == "run_failed" for record in records)
