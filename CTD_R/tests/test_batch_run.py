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

from ctd_r.app.config import load_batch_run_config
from ctd_r.app.experiment import run_batch


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_template_batch" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def test_load_batch_run_config_reads_layered_sweep() -> None:
    config = load_batch_run_config(PROJECT_ROOT / "configs" / "runs" / "sioux_zeta_scan_smoke.json")
    assert config.mode == "batch"
    assert config.sweep_axis == "zeta"
    assert config.sweep_values == (0.1, 1.0)


def test_run_batch_executes_short_zeta_scan() -> None:
    tmp_dir = _make_local_tmp_dir()
    config_path = tmp_dir / "batch.json"
    config_path.write_text(
        json.dumps(
            {
                "mode": "batch",
                "run_name": "sioux_batch_test",
                "scenario": str((PROJECT_ROOT / "configs" / "scenarios" / "sioux_falls_smoke.json").resolve()),
                "preset": str((PROJECT_ROOT / "configs" / "presets" / "sioux_default.json").resolve()),
                "episodes": 40,
                "average_runs": 1,
                "interval": 20,
                "output_path": str((tmp_dir / "batch.json").resolve()),
                "sweep": {"axis": "zeta", "values": [0.1]},
                "output": {
                    "log_dir": str((tmp_dir / "logs").resolve()),
                    "ckpt_dir": str((tmp_dir / "checkpoints").resolve())
                }
            }
        ),
        encoding="utf-8",
    )
    summary = run_batch(config_path)
    assert summary["mode"] == "batch"
    assert summary["sweep_axis"] == "zeta"
    assert set(summary["results"]) == {"0.1"}
    shutil.rmtree(tmp_dir)
