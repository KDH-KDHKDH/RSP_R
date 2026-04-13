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

from ctd_r.app.config import load_early_stop_config
from ctd_r.app.runlog import EarlyStopController
from ctd_r.app.runner import run_single


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_template_runtime" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def test_early_stop_controller_stops_after_patience() -> None:
    controller = EarlyStopController(
        config=load_early_stop_config(
            {
                "enabled": True,
                "metric": "policy_gap",
                "patience_intervals": 2,
                "min_delta": 0.1,
                "warmup_episodes": 0,
            }
        )
    )
    assert controller.update(episode=10, metric_value=5.0) == (True, False)
    assert controller.update(episode=20, metric_value=4.95) == (False, False)
    assert controller.update(episode=30, metric_value=4.92) == (False, True)


def test_resume_roundtrip_works_for_short_sioux_run() -> None:
    tmp_dir = _make_local_tmp_dir()
    checkpoint_dir = (tmp_dir / "checkpoints").resolve()
    output_dir = (tmp_dir / "outputs").resolve()
    log_dir = (tmp_dir / "logs").resolve()

    base_config = {
        "mode": "single",
        "run_name": "template_resume_case",
        "scenario": str((PROJECT_ROOT / "configs" / "scenarios" / "sioux_falls_smoke.yaml").resolve()),
        "preset": str((PROJECT_ROOT / "configs" / "presets" / "sioux_default.yaml").resolve()),
        "episodes": 100,
        "average_runs": 1,
        "interval": 25,
        "output": {
            "log_dir": str(log_dir),
            "ckpt_dir": str(checkpoint_dir),
            "ckpt_name_pattern": "{csv}_{mode}_{ts}_{algorithm}_run{run}_{tag}.ckpt.json"
        },
        "checkpoint": {
            "enabled": True,
            "every_episodes": 50,
            "save_latest": True,
            "save_best": False
        },
        "resume": {
            "enabled": False,
            "checkpoint_dir": str(checkpoint_dir)
        },
        "comparison_eval": {
            "enabled": False
        }
    }

    base_path = tmp_dir / "base.json"
    base_payload = dict(base_config)
    base_payload["output_path"] = str((output_dir / "base.json").resolve())
    base_path.write_text(json.dumps(base_payload), encoding="utf-8")
    base_summary = run_single(base_path)
    assert base_summary["checkpoint_paths"]

    resume_path = tmp_dir / "resume.json"
    resume_payload = dict(base_config)
    resume_payload["episodes"] = 150
    resume_payload["output_path"] = str((output_dir / "resume.json").resolve())
    resume_payload["resume"] = {
        "enabled": True,
        "checkpoint_dir": str(checkpoint_dir)
    }
    resume_payload["checkpoint"] = {
        "enabled": False,
        "every_episodes": 50,
        "save_latest": True,
        "save_best": False
    }
    resume_path.write_text(json.dumps(resume_payload), encoding="utf-8")
    resumed_summary = run_single(resume_path)
    assert resumed_summary["resume_enabled"] is True
    assert resumed_summary["resume_loaded_count"] == 3
    shutil.rmtree(tmp_dir)
