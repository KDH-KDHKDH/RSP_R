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
from ctd_r.algo.td_learning import export_policy_path_from_q
from ctd_r.eval.graph import build_graph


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
        "scenario": str((PROJECT_ROOT / "configs" / "legacy" / "scenarios" / "sioux_falls_smoke.yaml").resolve()),
        "preset": str((PROJECT_ROOT / "configs" / "legacy" / "presets" / "sioux_default.yaml").resolve()),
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


def test_export_policy_path_from_q_uses_shortest_path_not_local_greedy() -> None:
    graph = build_graph(
        (
            {"edge_id": 1, "start": 1, "end": 2, "mean": 1.0, "std": 0.1, "distribution": "deterministic"},
            {"edge_id": 2, "start": 1, "end": 3, "mean": 2.0, "std": 0.1, "distribution": "deterministic"},
            {"edge_id": 3, "start": 2, "end": 4, "mean": 100.0, "std": 0.1, "distribution": "deterministic"},
            {"edge_id": 4, "start": 3, "end": 4, "mean": 2.0, "std": 0.1, "distribution": "deterministic"},
        ),
        origin=1,
        destination=4,
    )
    q_table = {
        1: 1.0,
        2: 2.0,
        3: 100.0,
        4: 2.0,
    }

    exported_path, extraction_mode = export_policy_path_from_q(
        graph=graph,
        q_table=q_table,
        zeta=1.0,
        max_steps=8,
    )

    assert extraction_mode == "shortest_path_on_mean_q"
    assert exported_path is not None
    assert exported_path.edge_ids == (2, 4)
    assert exported_path.node_path == (1, 3, 4)
