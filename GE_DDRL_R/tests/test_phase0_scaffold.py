from pathlib import Path
import os
import shutil
import sys
import uuid

import pytest
import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from ge_ddrl_r.app.config import load_matrix_config, load_run_config
from ge_ddrl_r.app.runner import run_batch, run_matrix, run_single
from ge_ddrl_r.eval.io import Edge, load_network_data, sample_total_travel_time
from ge_ddrl_r.paper_inventory import PAPER_INVENTORY


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_ge_ddrl" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def _write_light_single_run(tmp_dir: Path, name: str, **overrides: object) -> Path:
    run_path = tmp_dir / f"{name}.yaml"
    payload = {
        "run_name": name,
        "mode": "single",
        "scenario": "sioux_smoke.yaml",
        "preset": "ge_ddrl_smoke.yaml",
        "train_episodes": 1,
        "batch_size": 32,
        "buffer_size": 32,
        "embedding_dim": 4,
        "layer_size": 16,
        "num_quantiles": 4,
        "embedding_num_walks": 2,
        "embedding_walk_length": 4,
        "episodes": 4,
    }
    payload.update(overrides)
    run_path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
    return run_path


def test_phase0_docs_exist() -> None:
    expected_docs = [
        "README.md",
        "docs/README.md",
        "docs/project_status.md",
        "docs/review_standard.md",
        "docs/result_schema.md",
        "docs/result_audit.md",
        "docs/upstream_mapping.md",
        "configs/README.md",
        "scripts/README.md",
        "artifacts/README.md",
        "artifacts/official/README.md",
        "artifacts/tuning/README.md",
    ]
    for relative_path in expected_docs:
        assert (PROJECT_ROOT / relative_path).is_file(), relative_path


def test_phase0_scaffold_exists() -> None:
    expected_paths = [
        "pyproject.toml",
        "requirements.txt",
        "scripts/run_single.py",
        "scripts/run_batch.py",
        "scripts/run_matrix.py",
        "src/ge_ddrl_r/__init__.py",
        "src/ge_ddrl_r/paper_inventory.py",
        "src/ge_ddrl_r/algo/__init__.py",
        "src/ge_ddrl_r/algo/agent.py",
        "src/ge_ddrl_r/algo/embedding.py",
        "src/ge_ddrl_r/algo/env.py",
        "src/ge_ddrl_r/algo/fqf_models.py",
        "src/ge_ddrl_r/algo/ge_ddrl.py",
        "src/ge_ddrl_r/algo/training_core.py",
        "src/ge_ddrl_r/eval/__init__.py",
        "src/ge_ddrl_r/eval/io.py",
        "src/ge_ddrl_r/app/__init__.py",
        "src/ge_ddrl_r/app/config.py",
        "src/ge_ddrl_r/app/runlog.py",
        "src/ge_ddrl_r/app/runner.py",
        "configs/scenarios/sioux_smoke.yaml",
        "configs/presets/ge_ddrl_smoke.yaml",
        "configs/runs/sioux_smoke.yaml",
        "configs/runs/sioux_batch_smoke.yaml",
        "configs/runs/template_matrix_smoke.yaml",
    ]
    for relative_path in expected_paths:
        assert (PROJECT_ROOT / relative_path).is_file(), relative_path


def test_loaders_parse_training_core_defaults() -> None:
    single = load_run_config(PROJECT_ROOT / "configs/runs/sioux_smoke.yaml")
    assert single["mode"] == "single"
    assert single["run_name"] == "ge_ddrl_sioux_smoke"
    assert single["algorithm"] == "GE-DDRL"
    assert single["rsp_type"] == "LET"
    assert single["policy_backend"] == "training_core"
    assert single["embedding_backend"] == "upstream_path2vec"
    assert single["embedding_dim"] == 4
    assert single["train_episodes"] == 2
    assert single["batch_size"] == 2
    assert single["layer_size"] == 32
    assert single["buffer_size"] == 64
    assert single["num_quantiles"] == 4
    assert single["embedding_num_walks"] == 6
    assert single["embedding_walk_length"] == 8
    assert single["episodes"] == 6
    assert single["fqf_scorer_backend"] == "numpy_shell"
    assert single["fqf_scorer_checkpoint_mode"] == "off"

    batch = load_run_config(PROJECT_ROOT / "configs/runs/sioux_batch_smoke.yaml")
    assert batch["mode"] == "batch"
    assert len(batch["od_pairs"]) == 2

    matrix = load_matrix_config(PROJECT_ROOT / "configs/runs/template_matrix_smoke.yaml")
    assert matrix["mode"] == "matrix"
    assert len(matrix["run_paths"]) == 2


def test_runner_smoke_paths() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        single_run = _write_light_single_run(tmp_path, "training_core_smoke")
        batch_run = tmp_path / "training_core_batch.yaml"
        batch_run.write_text(
            yaml.safe_dump(
                {
                    "run_name": "training_core_batch",
                    "mode": "batch",
                    "scenario": "sioux_smoke.yaml",
                    "preset": "ge_ddrl_smoke.yaml",
                    "train_episodes": 1,
                    "batch_size": 32,
                    "buffer_size": 32,
                    "embedding_dim": 4,
                    "layer_size": 16,
                    "num_quantiles": 4,
                    "embedding_num_walks": 2,
                    "embedding_walk_length": 4,
                    "episodes": 4,
                    "od_pairs": [[1, 15], [2, 15]],
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        matrix_run = tmp_path / "training_core_matrix.yaml"
        matrix_run.write_text(
            yaml.safe_dump(
                {
                    "matrix_name": "training_core_matrix",
                    "runs": [single_run.as_posix(), batch_run.as_posix()],
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )

        single = run_single(single_run)
        assert single["mode"] == "single"
        assert single["algorithm"] == "GE-DDRL"
        assert single["dataset_mode"] == "root_siouxfalls_canonical_edges"
        assert single["metric_name"] == "success_rate"
        assert single["evaluation_contract"] == "upstream_training_core_with_gaussian_monte_carlo_reliability"
        assert single["time_contract"] == "train_plus_eval_cpu_only"
        assert 0.0 <= single["metric_value"] <= 1.0
        assert single["sample_count"] == 4
        assert single["origin_selection_mode"] == "explicit"
        assert single["candidate_origin_count"] > 0
        assert single["policy_backend"] == "training_core"
        assert single["decision_step_count"] >= 1
        assert single["embedding_backend"] == "upstream_path2vec"
        assert single["train_episodes"] == 1
        assert single["fqf_scorer_backend"] == "numpy_shell"
        assert single["fqf_scorer_checkpoint_mode"] == "off"
        assert len(single["policy_trace_scores"]) == single["decision_step_count"]
        assert single["policy_trace_quantiles"] == []
        assert single["training_meta"]["train_episodes"] == 1
        assert single["training_meta"]["batch_size"] == 32
        assert single["training_meta"]["num_quantiles"] == 4
        assert single["training_meta"]["training_history_length"] >= 0
        assert single["planned_mean_time"] > 0.0
        assert single["time_budget"] > 0.0
        assert len(single["selected_path_nodes"]) >= 2
        assert len(single["selected_edge_ids"]) >= 1
        assert single["network_node_count"] > 0
        assert single["network_edge_count"] > 0
        assert single["status"] == "completed"

        batch = run_batch(batch_run)
        assert batch["mode"] == "batch"
        assert batch["record_count"] == 2
        assert batch["summary"]["metric_name"] == "success_rate"
        assert 0.0 <= batch["summary"]["mean_metric_value"] <= 1.0
        assert batch["summary"]["metric_stats"]["count"] == 2.0
        assert batch["summary"]["total_sample_count"] == 8
        assert (
            batch["summary"]["contract"]["evaluation_contract"]
            == "upstream_training_core_with_gaussian_monte_carlo_reliability"
        )
        assert batch["summary"]["contract"]["time_contract"] == "train_plus_eval_cpu_only"

        matrix = run_matrix(matrix_run)
        assert matrix["mode"] == "matrix"
        assert matrix["row_count"] == 2
        assert matrix["summary"]["metric_name"] == "success_rate"
        assert matrix["summary"]["row_metric_stats"]["count"] == 2.0
        assert matrix["summary"]["evaluation_contract"] == "upstream_training_core_with_gaussian_monte_carlo_reliability"
        assert matrix["summary"]["time_contract"] == "train_plus_eval_cpu_only"
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_invalid_rsp_parameter_fails_loud() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = tmp_path / "invalid_rsp.yaml"
        run_path.write_text(
            yaml.safe_dump(
                {
                    "run_name": "invalid_rsp",
                    "mode": "single",
                    "scenario": "sioux_smoke.yaml",
                    "preset": "ge_ddrl_smoke.yaml",
                    "rsp_parameter": 0,
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="rsp_parameter must be > 0"):
            load_run_config(run_path)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_invalid_dataset_mode_fails_loud() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = _write_light_single_run(tmp_path, "invalid_dataset_mode", dataset_mode="unsupported_mode")
        with pytest.raises(ValueError, match="unsupported dataset_mode"):
            run_single(run_path)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_missing_network_file_fails_loud() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = _write_light_single_run(
            tmp_path,
            "missing_network",
            network_path="data/datasets/siouxfalls/not_exists.csv",
        )
        with pytest.raises(FileNotFoundError, match="network file not found"):
            run_single(run_path)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_auto_origin_sampling_is_reproducible() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = _write_light_single_run(tmp_path, "auto_origin", origin=None, seed=7)
        first = run_single(run_path)
        second = run_single(run_path)
        assert first["origin_selection_mode"] == "auto_sampled"
        assert first["origin"] == second["origin"]
        assert first["selected_edge_ids"] == second["selected_edge_ids"]
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_run_single_is_cwd_independent() -> None:
    original_cwd = Path.cwd()
    temp_cwd = PROJECT_ROOT.parent
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = _write_light_single_run(tmp_path, "cwd_independent")
        os.chdir(temp_cwd)
        result = run_single(run_path)
    finally:
        os.chdir(original_cwd)
        shutil.rmtree(tmp_path, ignore_errors=True)
    assert result["policy_backend"] == "training_core"
    assert result["network_path"].endswith("data/datasets/siouxfalls/edges.csv")


def test_root_canonical_network_loader_is_cwd_independent() -> None:
    network = load_network_data(
        network_path="data/datasets/siouxfalls/edges.csv",
        dataset_mode="root_siouxfalls_canonical_edges",
        rsp_parameter=1.0,
    )
    assert network.network_path.endswith("data/datasets/siouxfalls/edges.csv")
    assert network.node_count == 24
    assert network.edge_count == 76
    assert network.edges[0].edge_id == 1
    assert network.edges[0].origin == 1
    assert network.edges[0].destination == 2
    assert network.edges[0].mean_cost == 6.0
    assert network.edges[0].std_cost > 0.0


def test_network_std_surrogate_is_independent_of_rsp_parameter() -> None:
    low_rsp = load_network_data(
        network_path="data/datasets/siouxfalls/edges.csv",
        dataset_mode="root_siouxfalls_canonical_edges",
        rsp_parameter=1.0,
    )
    high_rsp = load_network_data(
        network_path="data/datasets/siouxfalls/edges.csv",
        dataset_mode="root_siouxfalls_canonical_edges",
        rsp_parameter=3.0,
    )
    assert low_rsp.edge_count == high_rsp.edge_count
    assert low_rsp.edges[0].std_cost == high_rsp.edges[0].std_cost


def test_legacy_upstream_xlsx_loader_remains_supported() -> None:
    network = load_network_data(
        network_path="GE_DDRL/Maps/SiouxFalls/SiouxFalls_network.xlsx",
        dataset_mode="ge_ddrl_upstream_xlsx",
        rsp_parameter=1.0,
    )
    assert network.edge_count > 0
    assert network.node_count > 0


def test_negative_gaussian_draws_are_resampled_until_positive() -> None:
    samples = sample_total_travel_time(
        path_edges=[Edge(edge_id=1, origin=1, destination=2, mean_cost=0.1, std_cost=10.0)],
        seed=1,
        sample_count=8,
    )
    assert len(samples) == 8
    assert all(sample > 0.0 for sample in samples)


def test_legacy_surrogate_backend_is_still_supported() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = _write_light_single_run(
            tmp_path,
            "legacy_surrogate",
            policy_backend="shortest_path_surrogate",
            embedding_backend="deterministic_surrogate",
        )
        result = run_single(run_path)
        assert result["policy_backend"] == "shortest_path_surrogate"
        assert result["evaluation_contract"] == "phase1_mean_shortest_path_with_gaussian_monte_carlo_reliability"
        assert result["time_contract"] == "offline_equals_total_phase1_cpu_only"
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_invalid_train_episodes_fails_loud() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = tmp_path / "invalid_train_episodes.yaml"
        run_path.write_text(
            yaml.safe_dump(
                {
                    "run_name": "invalid_train_episodes",
                    "mode": "single",
                    "scenario": "sioux_smoke.yaml",
                    "preset": "ge_ddrl_smoke.yaml",
                    "train_episodes": 0,
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="train_episodes must be > 0"):
            run_single(run_path)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_invalid_num_quantiles_fails_loud() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        run_path = tmp_path / "invalid_num_quantiles.yaml"
        run_path.write_text(
            yaml.safe_dump(
                {
                    "run_name": "invalid_num_quantiles",
                    "mode": "single",
                    "scenario": "sioux_smoke.yaml",
                    "preset": "ge_ddrl_smoke.yaml",
                    "num_quantiles": 1,
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        with pytest.raises(ValueError, match="num_quantiles must be > 1"):
            run_single(run_path)
    finally:
        shutil.rmtree(tmp_path, ignore_errors=True)


def test_paper_inventory_freezes_current_boundary() -> None:
    assert PAPER_INVENTORY["baseline_repo"] == "GE_DDRL"
    assert PAPER_INVENTORY["replication_repo"] == "GE_DDRL_R"
    assert PAPER_INVENTORY["upstream_commit"] == "c3812692bf1535a12307fe53a1972c9dbdbeb711"
    assert PAPER_INVENTORY["current_rating"] == "Upstream Alignment In Progress"
    assert "src/ge_ddrl_r/algo/training_core.py" in PAPER_INVENTORY["replication_modules"]
