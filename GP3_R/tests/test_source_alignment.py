from pathlib import Path
import sys

import numpy as np
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from gp3_r.algo import gp3 as gp3_module
from gp3_r.algo.gp3 import run_gp3
from gp3_r.app.config import OutputConfig, load_batch_run_config, load_single_run_config
from gp3_r.app.runner import run_single
from gp3_r.eval.io import _load_chengdu_incidence_matrix, load_source_snapshot
from gp3_r.eval.network import build_network


def test_source_dataset_loader_supports_sioux_map_id() -> None:
    snapshot = load_source_snapshot("gp3_source_dataset", {"map_id": 0, "dataset_name": "SiouxFalls"})

    assert snapshot.name == "sioux_public"
    assert snapshot.incidence_matrix.shape == (24, 76)
    assert snapshot.exact_fallback_allowed is True


def test_chengdu_incidence_matrix_matches_source_shape() -> None:
    incidence_matrix = _load_chengdu_incidence_matrix({"incidence_mat_path": PROJECT_ROOT.parent / "GP3" / "chengdu_mapA.mat"})

    assert incidence_matrix.shape == (1902, 5943)


def test_chengdu_single_slot_official_config_loads_shared_smoke_contract() -> None:
    run_config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml")

    assert run_config.run_name == "chengdu_weekday_peak_single_slot_official"
    assert run_config.scenario_name == "chengdu_weekday_peak"
    assert run_config.dataset_kind == "root_chengdu_canonical_edges"
    assert Path(run_config.dataset_options["edges_path"]).name == "edges.csv"
    assert Path(run_config.dataset_options["edges_path"]).parent.name == "weekday_peak"
    assert run_config.od_mode == "single"
    assert run_config.eval_ods_ref == "shared_smoke"
    assert run_config.origin == 1
    assert run_config.destination == 81
    assert run_config.benchmark is not None
    assert run_config.benchmark.name == "chengdu_weekday_peak_single_slot_v1"


def test_root_chengdu_dataset_builds_diagonal_covariance_from_edge_var() -> None:
    snapshot = load_source_snapshot(
        "root_chengdu_canonical_edges",
        {
            "edges_path": PROJECT_ROOT.parent / "data" / "datasets" / "chengdu" / "weekday_peak" / "edges.csv",
            "dataset_name": "Weekday_Peak",
            "incidence_mat_path": PROJECT_ROOT.parent / "GP3" / "chengdu_mapA.mat",
            "covariance_strategy": "diagonal_from_edge_cost_var",
        },
    )

    assert snapshot.incidence_matrix.shape == (1902, 5943)
    assert snapshot.mu.shape == (5943,)
    assert snapshot.cov.shape == (5943, 5943)
    assert snapshot.exact_fallback_allowed is False
    assert snapshot.cov[0, 1] == 0.0
    assert snapshot.cov[0, 0] > 0.0


def test_root_anaheim_dataset_builds_diagonal_covariance_from_edge_var() -> None:
    run_config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/anaheim_shared_smoke.yaml")
    snapshot = load_source_snapshot(
        run_config.dataset_kind,
        run_config.dataset_options,
    )

    assert run_config.dataset_kind == "root_anaheim_canonical_edges"
    assert run_config.origin == 4
    assert run_config.destination == 2
    assert snapshot.name == "Anaheim"
    assert snapshot.incidence_matrix.shape == (416, 914)
    assert snapshot.mu.shape == (914,)
    assert snapshot.cov.shape == (914, 914)
    assert snapshot.exact_fallback_allowed is False
    assert snapshot.cov[0, 1] == 0.0
    assert snapshot.cov[0, 0] > 0.0


def test_anaheim_shared_50x50_batch_config_loads_eval50_contract() -> None:
    run_config = load_batch_run_config(PROJECT_ROOT / "configs/runs/anaheim_shared_50x50_batch.yaml")

    assert run_config.run_name == "anaheim_shared_50x50_batch"
    assert run_config.scenario_name == "anaheim_shared_50x50_v1"
    assert run_config.dataset_kind == "root_anaheim_canonical_edges"
    assert run_config.train_ods_ref == "shared_train_50"
    assert run_config.eval_ods_ref == "shared_eval_50"
    assert len(run_config.od_pairs) == 50
    assert run_config.benchmark is not None
    assert run_config.benchmark.name == "anaheim_shared_50x50_v1"


def test_resolve_osqp_algebra_accepts_builtin() -> None:
    assert gp3_module._resolve_osqp_algebra("osqp") == "builtin"


def test_resolve_osqp_algebra_requires_cuda_backend(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gp3_module.osqp, "algebra_available", lambda algebra: False if algebra == "cuda" else True)
    assert gp3_module._resolve_osqp_algebra("cuosqp") == "builtin"


def test_cuda_backend_probe_falls_back_when_setup_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeCudaSolver:
        def setup(self, **kwargs) -> None:
            raise ValueError("No GPU detected.")

    monkeypatch.setattr(gp3_module.osqp, "algebra_available", lambda algebra: True if algebra == "cuda" else False)
    monkeypatch.setattr(gp3_module.osqp, "OSQP", lambda algebra: FakeCudaSolver())

    assert gp3_module._cuda_backend_usable() is False
    assert gp3_module._resolve_osqp_algebra("cuosqp") == "builtin"


def test_chengdu_approximate_run_succeeds() -> None:
    output_path = PROJECT_ROOT / "artifacts" / "tuning" / "test_chengdu_weekday_peak.json"
    if output_path.exists():
        output_path.unlink()
    run_config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/chengdu_weekday_peak.yaml")
    run_config = run_config.__class__(
        mode=run_config.mode,
        run_name=run_config.run_name,
        scenario_name=run_config.scenario_name,
        dataset_kind=run_config.dataset_kind,
        dataset_options=run_config.dataset_options,
        origin=run_config.origin,
        destination=run_config.destination,
        zeta=run_config.zeta,
        budget_alpha=run_config.budget_alpha,
        evaluation_samples=run_config.evaluation_samples,
        gap_tolerance=run_config.gap_tolerance,
        max_iterations=run_config.max_iterations,
        solver_backend=run_config.solver_backend,
        output_path=output_path,
        output=OutputConfig(
            log_dir=PROJECT_ROOT / "artifacts" / "logs",
            event_log_dir=PROJECT_ROOT / "artifacts" / "logs",
            ckpt_dir=PROJECT_ROOT / "artifacts" / "checkpoints" / "source_alignment",
            log_name_pattern="{name_token}_{mode}_{ts}.log",
            event_name_pattern="{name_token}_{mode}_{ts}.jsonl",
            ckpt_name_pattern="{name_token}_{mode}_{ts}_iter_{iteration}_{tag}.ckpt.json",
        ),
        runtime=run_config.runtime,
        od_mode=run_config.od_mode,
        train_ods_ref=run_config.train_ods_ref,
        eval_ods_ref=run_config.eval_ods_ref,
        benchmark=run_config.benchmark,
        source=run_config.source,
        config_paths=run_config.config_paths,
    )

    result = run_single(run_config)

    assert result["status"] in {"converged", "max_iterations_reached"}
    assert result["source_alignment_mode"] == "dual_source_approx"
    assert result["source_map_id"] == 7
    assert result["dataset_options"]["covariance_strategy"] == "diagonal_from_edge_cost_var"
    assert result["exact_fallback_enabled"] is False
    assert result["runtime"]["event_log_path"].endswith(".jsonl")
    assert output_path.is_file()


def test_chengdu_run_path_entrypoint_succeeds() -> None:
    output_path = PROJECT_ROOT / "artifacts" / "tuning" / "test_chengdu_weekday_peak_path_entry.json"
    if output_path.exists():
        output_path.unlink()
    run_config_path = PROJECT_ROOT / "configs" / "legacy" / "runs" / "chengdu_weekday_peak.yaml"
    result = run_single(run_config_path)

    assert result["status"] in {"converged", "max_iterations_reached"}
    assert result["scenario"] == "chengdu_weekday_peak"
    assert result["dataset_mode"] == "root_chengdu_canonical_edges"
    assert result["config_paths"]["run"] == str(run_config_path.resolve())
    assert Path(result["config_paths"]["run"]).is_file()
    assert Path(result["config_paths"]["scenario"]).is_file()
    assert Path(result["config_paths"]["preset"]).is_file()


def test_exact_fallback_can_be_disabled_for_source_style_networks(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gp3_module, "_solve_box_qp", lambda *args, **kwargs: None)
    incidence_matrix = np.asarray([[1.0], [-1.0]], dtype=float)
    mu = np.asarray([1.0], dtype=float)
    cov = np.asarray([[1.0]], dtype=float)
    network = build_network(
        name="fallback_disabled_smoke",
        incidence_matrix=incidence_matrix,
        mu=mu,
        cov=cov,
        origin_node=1,
        destination_node=2,
        exact_fallback_allowed=False,
    )

    result = run_gp3(network=network, zeta=1.0, gap_tolerance=0.01, max_iterations=3, solver_backend="osqp")

    assert result["exact_fallback_enabled"] is False
    assert result["exact_fallback_used"] is True
    assert result["fallback_policy"] == "previous_path_only"
