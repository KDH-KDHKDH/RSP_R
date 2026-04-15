import json
from dataclasses import replace
from pathlib import Path
import sys

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from gp3_r.app.config import CheckpointConfig, OutputConfig, ResumeConfig, RuntimeConfig, load_matrix_run_config
from gp3_r.app.runner import run_matrix


TEST_OUTPUT_ROOT = PROJECT_ROOT / "artifacts" / "tuning"


def _prepare_output_root(dir_name: str) -> Path:
    output_root = TEST_OUTPUT_ROOT / dir_name
    output_root.mkdir(parents=True, exist_ok=True)
    return output_root


def _test_output_config(name_token: str) -> OutputConfig:
    return OutputConfig(
        log_dir=PROJECT_ROOT / "artifacts" / "logs",
        event_log_dir=PROJECT_ROOT / "artifacts" / "logs",
        ckpt_dir=PROJECT_ROOT / "artifacts" / "checkpoints" / name_token,
        log_name_pattern="{name_token}_{mode}_{ts}.log",
        event_name_pattern="{name_token}_{mode}_{ts}.jsonl",
        ckpt_name_pattern="{name_token}_{mode}_{ts}_iter_{iteration}_{tag}.ckpt.json",
    )


def test_run_matrix_smoke_writes_summary_and_batch_outputs() -> None:
    base_config = load_matrix_run_config(PROJECT_ROOT / "configs/legacy/runs/template_matrix_smoke.yaml")
    run_config = replace(
        base_config,
        output_root=_prepare_output_root("test_matrix"),
        output=_test_output_config("matrix_smoke"),
    )
    result = run_matrix(run_config)
    summary_path = run_config.output_root / (run_config.matrix_name + "_summary.json")
    sioux_row = next(row for row in result["rows"] if row["scenario"] == "sioux_public_smoke")

    assert len(result["rows"]) == 2
    assert summary_path.is_file()
    assert sioux_row["source_map_id"] == 0
    assert sioux_row["source_dataset_name"] == "SiouxFalls"
    assert result["runtime"]["event_log_path"].endswith(".jsonl")
    assert all(Path(row["batch_json"]).is_file() for row in result["rows"])
    shared_summary = load_matrix_run_config(PROJECT_ROOT / "configs/legacy/runs/siouxfalls_shared_matrix.yaml")
    shared_run_config = replace(
        shared_summary,
        output_root=_prepare_output_root("test_shared_matrix"),
        output=_test_output_config("shared_matrix"),
    )
    shared_result = run_matrix(shared_run_config)
    assert Path(shared_result["benchmark_report_path"]).is_file()
    benchmark_report = json.loads(Path(shared_result["benchmark_report_path"]).read_text(encoding="utf-8"))
    assert benchmark_report["report_kind"] == "matrix"
    assert benchmark_report["benchmark_rows"]


def test_run_matrix_rejects_resume_runtime() -> None:
    base_config = load_matrix_run_config(PROJECT_ROOT / "configs/legacy/runs/template_matrix_smoke.yaml")
    run_config = replace(
        base_config,
        output_root=_prepare_output_root("test_matrix_invalid"),
        output=_test_output_config("matrix_invalid"),
        runtime=RuntimeConfig(
            checkpoint=CheckpointConfig(enabled=False, every_iterations=1, save_latest=True, save_best=False),
            resume=ResumeConfig(enabled=True, checkpoint_dir=PROJECT_ROOT / "artifacts" / "checkpoints" / "matrix_invalid"),
        ),
    )

    with pytest.raises(ValueError, match="matrix mode does not support runtime resume"):
        run_matrix(run_config)
