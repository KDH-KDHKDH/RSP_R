from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path

import pytest
import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from ctd_r.app.config import load_early_stop_config
from ctd_r.app.runlog import EarlyStopController
from ctd_r.app.runner import run_single
import ctd_r.algo.td_learning as td_learning
from ctd_r.algo.td_learning import export_policy_path_from_q, run_algorithm_suite
from ctd_r.eval.graph import build_graph, greedy_policy_path_from_tensors, shortest_path_by_edge_cost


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


def test_export_policy_path_from_q_prefers_greedy_path_before_shortest_path_fallback() -> None:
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

    assert extraction_mode == "greedy_policy_on_mean_q"
    assert exported_path is not None
    assert exported_path.edge_ids == (1, 3)
    assert exported_path.node_path == (1, 2, 4)


def test_greedy_policy_path_from_tensors_matches_expected_path() -> None:
    graph = build_graph(
        (
            {"edge_id": 1, "start": 1, "end": 2, "mean": 1.0, "std": 0.1, "distribution": "deterministic"},
            {"edge_id": 2, "start": 1, "end": 3, "mean": 2.0, "std": 0.1, "distribution": "deterministic"},
            {"edge_id": 3, "start": 2, "end": 4, "mean": 3.0, "std": 0.1, "distribution": "deterministic"},
            {"edge_id": 4, "start": 3, "end": 4, "mean": 2.0, "std": 0.1, "distribution": "deterministic"},
        ),
        origin=1,
        destination=4,
    )
    q_mean = torch.zeros(5, dtype=torch.float64)
    q_variance = torch.zeros(5, dtype=torch.float64)
    q_mean[1] = 1.0
    q_mean[2] = 5.0
    q_mean[3] = 3.0
    q_mean[4] = 2.0

    path = greedy_policy_path_from_tensors(
        graph=graph,
        q_mean=q_mean,
        q_variance=q_variance,
        zeta=1.0,
        max_steps=8,
    )

    assert path is not None
    assert path.edge_ids == (1, 3)
    assert path.node_path == (1, 2, 4)


def test_heuristic_q_initialization_prefers_destination_aware_path() -> None:
    graph = build_graph(
        (
            {"edge_id": 1, "start": 1, "end": 2, "mean": 1.0, "std": 0.1, "distribution": "deterministic"},
            {"edge_id": 2, "start": 1, "end": 3, "mean": 5.0, "std": 0.1, "distribution": "deterministic"},
            {"edge_id": 3, "start": 2, "end": 4, "mean": 1.0, "std": 0.1, "distribution": "deterministic"},
            {"edge_id": 4, "start": 3, "end": 4, "mean": 10.0, "std": 0.1, "distribution": "deterministic"},
        ),
        origin=1,
        destination=4,
    )
    heuristics = td_learning._build_remaining_path_heuristics(graph)
    q_mean, q_variance = td_learning._initialize_q_tensors(
        graph=graph,
        edge_ids=[edge.edge_id for edge in graph.edges],
        device=torch.device("cpu"),
        heuristics=heuristics,
    )

    extracted_path, path_mode = td_learning.extract_policy_path_from_tensors(
        graph=graph,
        q_mean=q_mean,
        q_variance=q_variance,
        zeta=1.0,
        max_steps=8,
    )

    assert path_mode == "greedy_policy"
    assert extracted_path is not None
    assert extracted_path.edge_ids == (1, 3)
    assert float(q_mean[1].item()) < float(q_mean[2].item())


def test_run_algorithm_suite_only_extracts_policy_path_on_interval_or_final(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    graph = build_graph(
        (
            {"edge_id": 1, "start": 1, "end": 2, "mean": 1.0, "std": 0.1, "distribution": "deterministic"},
            {"edge_id": 2, "start": 2, "end": 3, "mean": 1.0, "std": 0.1, "distribution": "deterministic"},
        ),
        origin=1,
        destination=3,
    )
    reference_path = shortest_path_by_edge_cost(
        graph=graph,
        edge_costs={1: 1.0, 2: 1.0},
        zeta=1.0,
    )
    extract_calls = 0
    original_extract = td_learning.extract_policy_path_from_tensors

    def _counting_extract(*args: object, **kwargs: object):
        nonlocal extract_calls
        extract_calls += 1
        return original_extract(*args, **kwargs)

    monkeypatch.setattr(td_learning, "extract_policy_path_from_tensors", _counting_extract)
    summary = run_algorithm_suite(
        graph=graph,
        algorithms=("ctd",),
        episodes=10,
        average_runs=1,
        interval=4,
        epsilon=0.0,
        zeta=1.0,
        alpha=0.1,
        beta=0.1,
        lambda_mean=0.8,
        lambda_variance=0.85,
        seed=0,
        max_steps=8,
        reference_path=reference_path,
        phase_name="interval_probe",
        run_name="interval_probe",
        device="cpu",
    )

    assert extract_calls == 3
    assert summary["algorithms"]["ctd"]["convergence"]["episodes_to_reference_objective"] in {4, 8, 10}
