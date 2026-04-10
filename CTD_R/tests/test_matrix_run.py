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
                "scenario": str((PROJECT_ROOT / "configs" / "scenarios" / "sioux_falls_smoke.json").resolve()),
                "preset": str((PROJECT_ROOT / "configs" / "presets" / "sioux_default.json").resolve()),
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
