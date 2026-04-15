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

from ctd_r.app.config import load_matrix_run_config
from ctd_r.app.experiment import run_matrix


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_template_matrix" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def test_run_matrix_executes_batch_refs() -> None:
    tmp_dir = _make_local_tmp_dir()
    batch_path = tmp_dir / "batch.json"
    batch_path.write_text(
        json.dumps(
            {
                "mode": "batch",
                "run_name": "matrix_batch_case",
                "scenario": str((PROJECT_ROOT / "configs" / "legacy" / "scenarios" / "sioux_falls_smoke.yaml").resolve()),
                "preset": str((PROJECT_ROOT / "configs" / "legacy" / "presets" / "sioux_default.yaml").resolve()),
                "episodes": 40,
                "average_runs": 1,
                "interval": 20,
                "output_path": str((tmp_dir / "batch_output.json").resolve()),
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
    matrix_path = tmp_dir / "matrix.json"
    matrix_path.write_text(
        json.dumps(
            {
                "mode": "matrix",
                "matrix_name": "matrix_smoke",
                "output_path": str((tmp_dir / "matrix_output.json").resolve()),
                "run_refs": [str(batch_path.resolve())],
                "output": {
                    "log_dir": str((tmp_dir / "logs").resolve()),
                    "ckpt_dir": str((tmp_dir / "checkpoints").resolve())
                }
            }
        ),
        encoding="utf-8",
    )
    summary = run_matrix(matrix_path)
    assert summary["mode"] == "matrix"
    assert summary["matrix_name"] == "matrix_smoke"
    assert len(summary["rows"]) == 1
    shutil.rmtree(tmp_dir)


def test_load_matrix_run_config_reads_formal_shared_benchmark_matrix() -> None:
    config = load_matrix_run_config(PROJECT_ROOT / "configs" / "legacy" / "runs" / "sioux_shared_benchmark_matrix.yaml")
    assert config.matrix_name == "sioux_shared_benchmark_matrix"
    assert len(config.run_refs) == 1
    assert config.output_path.as_posix().endswith(
        "CTD_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_matrix/result.json"
    )


def test_run_matrix_writes_benchmark_report_for_benchmark_rows() -> None:
    tmp_dir = _make_local_tmp_dir()
    batch_path = tmp_dir / "shared_batch.json"
    batch_path.write_text(
        json.dumps(
            {
                "mode": "batch",
                "run_name": "matrix_shared_batch_case",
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
    matrix_path = tmp_dir / "shared_matrix.json"
    matrix_path.write_text(
        json.dumps(
            {
                "mode": "matrix",
                "matrix_name": "matrix_shared_benchmark",
                "output_path": str((tmp_dir / "matrix_output.json").resolve()),
                "run_refs": [str(batch_path.resolve())],
                "output": {
                    "log_dir": str((tmp_dir / "logs").resolve()),
                    "ckpt_dir": str((tmp_dir / "checkpoints").resolve())
                }
            }
        ),
        encoding="utf-8",
    )
    summary = run_matrix(matrix_path)
    assert summary["mode"] == "matrix"
    assert summary["benchmark_name"] == "siouxfalls_shared_v1"
    assert len(summary["benchmark_rows"]) == 1
    assert Path(summary["benchmark_report_path"]).is_file()
    benchmark_report = json.loads(Path(summary["benchmark_report_path"]).read_text(encoding="utf-8"))
    assert benchmark_report["report_kind"] == "matrix"
    assert benchmark_report["is_aggregate"] is True
    assert benchmark_report["benchmark_rows"][0]["task_family"] == "Mean-Std"
    assert benchmark_report["benchmark_rows"][0]["primary_evaluation_contract"] == (
        "shared_eval_equal_weight_mean_of_single_od_empirical_mean_plus_zeta_std"
    )
    shutil.rmtree(tmp_dir)
