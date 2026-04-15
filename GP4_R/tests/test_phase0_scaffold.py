from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
import uuid

import numpy as np
import pytest
import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


import gp4_r.algo.gp4 as gp4_algo
from gp4_r.app.runner import run_batch, run_matrix, run_single
from gp4_r.app.config import load_run_config
from gp4_r.eval.io import load_graph
from gp4_r.eval.network import Edge, RoutingGraph, make_simple_graph


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_gp4" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def _write_yaml(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")


def test_single_run_writes_formal_result_and_benchmark_report() -> None:
    tmp_dir = _make_local_tmp_dir()
    try:
        run_path = tmp_dir / "single.yaml"
        _write_yaml(
            run_path,
            {
                "run_name": "single_test",
                "mode": "single",
                "scenario": (PROJECT_ROOT / "configs/legacy/scenarios/sioux_shared_smoke.yaml").as_posix(),
                "preset": (PROJECT_ROOT / "configs/presets/gp4_shared_default.yaml").as_posix(),
                "seed": 3,
                "sampling_count": 4,
                "evaluation_samples": 4,
                "max_rollout_steps": 24,
                "output": {
                    "result_path": (tmp_dir / "single" / "result.json").as_posix(),
                    "log_dir": (tmp_dir / "single" / "logs").as_posix(),
                },
            },
        )

        result = run_single(run_path)
        result_path = Path(result["result_path"])
        benchmark_report_path = Path(result["benchmark_report_path"])
        log_path = Path(result["log_path"])

        assert result["mode"] == "single"
        assert result["zeta"] == pytest.approx(1.05)
        assert result["backbone_sample_count"] == 3
        assert result["metric_name"] == "empirical_sota_at_T"
        assert 0.0 <= float(result["metric_value"]) <= 1.0
        assert result["primary_metric_name"] == "empirical_sota_at_T"
        assert result["empirical_sota_at_T"] == pytest.approx(result["metric_value"])
        assert result["empirical_mean"] is not None
        assert result["empirical_std"] is not None
        assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
        assert result["distribution_mode"] == "gaussian_mean_covariance_link_model"
        assert result["variance_source"] == "canonical_edge_var"
        assert result["evaluation_contract"] == "gaussian_gp4_online_rollout_with_gaussian_backbone"
        assert result["time_contract"] == "setup_plus_online_rollout"
        assert result["timing"]["train_time_s"] is None
        assert result["timing"]["setup_time_s"] >= 0.0
        assert result["timing"]["decision_time_s"] >= 0.0
        assert result["timing"]["total_time_s"] >= result["timing"]["decision_time_s"]
        assert result_path.is_file()
        assert benchmark_report_path.is_file()
        assert log_path.is_file()
        assert log_path.suffix == ".log"

        benchmark_report = json.loads(benchmark_report_path.read_text(encoding="utf-8"))
        assert benchmark_report["project"] == "GP4_R"
        assert benchmark_report["report_kind"] == "single"
        assert benchmark_report["is_aggregate"] is False
        assert benchmark_report["metric_name"] == "empirical_sota_at_T"
        assert benchmark_report["benchmark_rows"][0]["metric_name"] == "empirical_sota_at_T"
        assert benchmark_report["benchmark_rows"][0]["task_family"] == "SOTA"
        assert benchmark_report["benchmark_rows"][0]["dataset_mode"] == "root_siouxfalls_canonical_edges"
        assert benchmark_report["benchmark_rows"][0]["time_contract"] == "setup_plus_online_rollout"
        assert benchmark_report["benchmark_rows"][0]["paper_supports_unseen_destination"] is False
        assert benchmark_report["benchmark_rows"][0]["reproduction_supports_unseen_destination"] is False
        log_text = log_path.read_text(encoding="utf-8")
        assert "run_start" in log_text
        assert "eval_progress" in log_text
        assert "result_written" in log_text
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_batch_run_aggregates_single_od_reports() -> None:
    tmp_dir = _make_local_tmp_dir()
    try:
        run_path = tmp_dir / "batch.yaml"
        _write_yaml(
            run_path,
            {
                "run_name": "batch_test",
                "mode": "batch",
                "scenario": (PROJECT_ROOT / "configs/scenarios/sioux_shared_benchmark_batch.yaml").as_posix(),
                "preset": (PROJECT_ROOT / "configs/presets/gp4_shared_default.yaml").as_posix(),
                "seed": 5,
                "sampling_count": 4,
                "evaluation_samples": 4,
                "output": {
                    "result_path": (tmp_dir / "batch" / "result.json").as_posix(),
                    "log_dir": (tmp_dir / "batch" / "logs").as_posix(),
                },
            },
        )

        result = run_batch(run_path)
        result_path = Path(result["result_path"])
        benchmark_report_path = Path(result["benchmark_report_path"])
        log_path = Path(result["log_path"])

        assert result["mode"] == "batch"
        assert result["zeta"] == pytest.approx(1.05)
        assert result["backbone_sample_count"] == 3
        assert result["metric_name"] == "empirical_sota_at_T"
        assert result["record_count"] == 20
        assert result["od_pair_count"] == 20
        assert result["summary"]["metric_name"] == "empirical_sota_at_T"
        assert 0.0 <= float(result["metric_value"]) <= 1.0
        assert result["primary_metric_name"] == "empirical_sota_at_T"
        assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
        assert result["variance_source"] == "canonical_edge_var"
        assert result["evaluation_contract"] == "shared_eval_aggregate_of_single_gp4_rollouts"
        assert result["time_contract"] == "batch_wall_time_with_child_time_sums"
        assert result_path.is_file()
        assert benchmark_report_path.is_file()
        assert log_path.is_file()
        assert log_path.suffix == ".log"

        child_paths = [Path(record["result_path"]) for record in result["records"]]
        assert all(path.is_file() for path in child_paths)
        assert all("children" in path.as_posix() for path in child_paths)

        benchmark_report = json.loads(benchmark_report_path.read_text(encoding="utf-8"))
        assert benchmark_report["report_kind"] == "batch"
        assert benchmark_report["is_aggregate"] is True
        assert benchmark_report["benchmark_name"] == "siouxfalls_shared_v1"
        assert benchmark_report["benchmark_rows"][0]["metric_name"] == "empirical_sota_at_T"
        assert benchmark_report["benchmark_rows"][0]["task_family"] == "SOTA"
        assert benchmark_report["benchmark_rows"][0]["record_count"] == 20
        assert benchmark_report["benchmark_rows"][0]["od_pair_count"] == 20
        assert benchmark_report["benchmark_rows"][0]["paper_supports_unseen_destination"] is False
        assert benchmark_report["benchmark_rows"][0]["reproduction_supports_unseen_destination"] is False
        log_text = log_path.read_text(encoding="utf-8")
        assert "pair_start" in log_text
        assert "pair_done" in log_text
        assert "batch_eta_s" in log_text
        assert "result_written" in log_text
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_matrix_run_wraps_formal_batch_only() -> None:
    tmp_dir = _make_local_tmp_dir()
    try:
        batch_run_path = tmp_dir / "batch.yaml"
        matrix_path = tmp_dir / "matrix.yaml"
        _write_yaml(
            batch_run_path,
            {
                "run_name": "batch_for_matrix",
                "mode": "batch",
                "scenario": (PROJECT_ROOT / "configs/scenarios/sioux_shared_benchmark_batch.yaml").as_posix(),
                "preset": (PROJECT_ROOT / "configs/presets/gp4_shared_default.yaml").as_posix(),
                "seed": 7,
                "sampling_count": 2,
                "evaluation_samples": 2,
                "output": {
                    "result_path": (tmp_dir / "batch" / "result.json").as_posix(),
                    "log_dir": (tmp_dir / "batch" / "logs").as_posix(),
                },
            },
        )
        _write_yaml(
            matrix_path,
            {
                "matrix_name": "matrix_test",
                "runs": [batch_run_path.as_posix()],
                "output": {
                    "result_path": (tmp_dir / "matrix" / "result.json").as_posix(),
                    "log_dir": (tmp_dir / "matrix" / "logs").as_posix(),
                },
            },
        )

        result = run_matrix(matrix_path)
        result_path = Path(result["result_path"])
        assert result["mode"] == "matrix"
        assert result["row_count"] == 1
        assert result["rows"][0]["mode"] == "batch"
        assert result["rows"][0]["benchmark_report_path"].endswith("benchmark_report.json")
        assert result_path.is_file()
        assert Path(result["benchmark_report_path"]).is_file()
        assert Path(result["log_path"]).is_file()
        benchmark_report = json.loads(Path(result["benchmark_report_path"]).read_text(encoding="utf-8"))
        assert benchmark_report["report_kind"] == "matrix"
        assert benchmark_report["is_aggregate"] is True
        log_text = Path(result["log_path"]).read_text(encoding="utf-8")
        assert "row_start" in log_text
        assert "row_done" in log_text
        assert "result_written" in log_text
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_invalid_variance_source_fails_loud() -> None:
    tmp_dir = _make_local_tmp_dir()
    try:
        scenario_path = tmp_dir / "bad_scenario.yaml"
        run_path = tmp_dir / "bad_run.yaml"
        _write_yaml(
            scenario_path,
            {
                "scenario_name": "bad_variance",
                "map_name": "sioux",
                "dataset_mode": "root_siouxfalls_canonical_edges",
                "variance_source": "segac_csv_var",
                "network_path": "data/datasets/siouxfalls/edges.csv",
                "od_mode": "single",
                "origin": 1,
                "destination": 22,
            },
        )
        _write_yaml(
            run_path,
            {
                "run_name": "bad_variance",
                "mode": "single",
                "scenario": scenario_path.as_posix(),
                "preset": (PROJECT_ROOT / "configs/presets/gp4_shared_default.yaml").as_posix(),
            },
        )

        payload = load_run_config(run_path)
        with pytest.raises(ValueError, match="only support variance_source=canonical_edge_var"):
            load_graph(payload)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_load_run_config_reads_anaheim_single_smoke_contract() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/legacy/runs/anaheim_shared_smoke.yaml")
    assert config["run_name"] == "anaheim_shared_smoke"
    assert config["mode"] == "single"
    assert config["scenario_name"] == "anaheim_shared_smoke"
    assert config["sampling_count"] == 8
    assert config["backbone_sample_count"] == 3
    assert config["evaluation_samples"] == 32
    assert config["max_rollout_steps"] == 96
    assert config["dataset_mode"] == "root_anaheim_canonical_edges"
    assert config["network_path"] == "data/datasets/anaheim/edges.csv"
    assert config["od_path"].endswith("data/datasets/anaheim/odlists.yaml")
    assert config["od_pairs"] == [[4, 2]]
    assert config["origin"] == 4
    assert config["destination"] == 2


def test_load_run_config_reads_anaheim_50x50_batch_contract() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/runs/anaheim_shared_50x50_batch.yaml")
    assert config["run_name"] == "anaheim_shared_50x50_batch"
    assert config["mode"] == "batch"
    assert config["scenario_name"] == "anaheim_shared_50x50_v1"
    assert config["sampling_count"] == 8
    assert config["backbone_sample_count"] == 3
    assert config["evaluation_samples"] == 32
    assert config["max_rollout_steps"] == 96
    assert config["dataset_mode"] == "root_anaheim_canonical_edges"
    assert config["train_ods_ref"] == "shared_train_50"
    assert config["eval_ods_ref"] == "shared_eval_50"
    assert len(config["od_pairs"]) == 100


def test_load_graph_supports_anaheim_root_edges() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/legacy/runs/anaheim_shared_smoke.yaml")
    graph = load_graph(config)
    assert graph.graph_name == "anaheim"
    assert graph.origin == 4
    assert graph.destination == 2
    assert len(graph.edges) == 914
    assert graph.covariance_matrix.shape == (914, 914)
    assert graph.covariance_is_diagonal is True
    assert graph.variance_vector.shape == (914,)


def test_invalid_backbone_sample_count_fails_loud() -> None:
    tmp_dir = _make_local_tmp_dir()
    try:
        run_path = tmp_dir / "invalid_backbone_samples.yaml"
        _write_yaml(
            run_path,
            {
                "run_name": "invalid_backbone_samples",
                "mode": "single",
                "scenario": (PROJECT_ROOT / "configs/legacy/scenarios/sioux_shared_smoke.yaml").as_posix(),
                "preset": (PROJECT_ROOT / "configs/presets/gp4_shared_default.yaml").as_posix(),
                "backbone_sample_count": 0,
            },
        )
        with pytest.raises(ValueError, match="backbone_sample_count must be >= 1"):
            load_run_config(run_path)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_chengdu_single_contract_loads_root_graph() -> None:
    payload = load_run_config(PROJECT_ROOT / "configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml")
    graph = load_graph(payload)

    assert payload["dataset_mode"] == "root_chengdu_canonical_edges"
    assert payload["origin"] == 1
    assert payload["destination"] == 81
    assert payload["od_path"].endswith("data/datasets/chengdu/weekday_peak/odlists.yaml")
    assert graph.graph_name == "chengdu"
    assert graph.origin == 1
    assert graph.destination == 81


def _make_diagonal_simple_graph() -> RoutingGraph:
    edges = [
        Edge(edge_id=0, src=1, dst=2, mean=10.0, var=2.0),
        Edge(edge_id=1, src=2, dst=3, mean=10.1, var=2.0),
        Edge(edge_id=2, src=2, dst=3, mean=10.2, var=1.0),
        Edge(edge_id=3, src=1, dst=3, mean=20.0, var=1.0),
    ]
    return RoutingGraph(
        origin=1,
        destination=3,
        edges=edges,
        graph_name="simple_diag",
        covariance_matrix=np.diag([edge.var for edge in edges]).astype(float),
        variance_source="simple_diag",
        covariance_is_diagonal=True,
    )


def test_observation_conditioner_marks_diagonal_state_budget_only() -> None:
    graph = _make_diagonal_simple_graph()
    state = gp4_algo._build_initial_state(graph, time_budget=25.0)
    conditioner = gp4_algo._prepare_observation_conditioner(
        state=state,
        selected_edge_id=0,
        next_node=2,
    )

    state_a = conditioner.build_state(state=state, observed_cost=9.0)
    state_b = conditioner.build_state(state=state, observed_cost=12.0)

    assert conditioner.mean_invariant is True
    assert state_a.covariance_matrix is None
    assert state_b.covariance_matrix is None
    assert np.allclose(state_a.mean_vector, state_b.mean_vector)
    assert np.allclose(state_a.variance_vector, state_b.variance_vector)
    assert state_a.remaining_budget == pytest.approx(16.0)
    assert state_b.remaining_budget == pytest.approx(13.0)


def test_observation_conditioner_keeps_correlated_fallback_path() -> None:
    graph = make_simple_graph(origin=1, destination=3)
    state = gp4_algo._build_initial_state(graph, time_budget=25.0)
    conditioner = gp4_algo._prepare_observation_conditioner(
        state=state,
        selected_edge_id=0,
        next_node=2,
    )

    assert conditioner.mean_invariant is False
    assert conditioner.conditioned_covariance_matrix is not None
    shifted_state = conditioner.build_state(state=state, observed_cost=12.0)
    assert not np.allclose(shifted_state.mean_vector, conditioner.mean_remaining)


def test_candidate_value_reuses_diagonal_backbone_cache(monkeypatch: pytest.MonkeyPatch) -> None:
    graph = _make_diagonal_simple_graph()
    state = gp4_algo._build_initial_state(graph, time_budget=25.0)
    edge = graph.out_edges(1)[0]
    original_builder = gp4_algo.build_gaussian_backbone_candidates
    build_calls = 0

    def _counting_builder(*args: object, **kwargs: object):
        nonlocal build_calls
        build_calls += 1
        return original_builder(*args, **kwargs)

    monkeypatch.setattr(gp4_algo, "build_gaussian_backbone_candidates", _counting_builder)
    backbone_cache: dict[tuple[int, int, tuple[int, ...], int], object] = {}

    gp4_algo._candidate_value(
        graph=graph,
        state=state,
        edge=edge,
        sample_count=4,
        backbone_sample_count=2,
        candidate_rng=np.random.default_rng(0),
        backbone_cache=backbone_cache,
    )
    gp4_algo._candidate_value(
        graph=graph,
        state=state,
        edge=edge,
        sample_count=4,
        backbone_sample_count=2,
        candidate_rng=np.random.default_rng(1),
        backbone_cache=backbone_cache,
    )

    assert build_calls == 1
    assert len(backbone_cache) == 1
