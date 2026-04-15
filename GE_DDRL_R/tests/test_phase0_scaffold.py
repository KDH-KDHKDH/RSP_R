from __future__ import annotations

import csv
import json
from pathlib import Path
import shutil
import sys
import uuid

import pytest
import torch
import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from ge_ddrl_r.app.config import load_matrix_config, load_run_config
from ge_ddrl_r.app.runner import run_batch, run_matrix, run_single
from ge_ddrl_r.algo.agent import DQNAgent, ReplayBuffer
from ge_ddrl_r.algo.embedding import Path2Vec
from ge_ddrl_r.algo.env import RoutingEnv
from ge_ddrl_r.eval.io import load_network_data
from ge_ddrl_r.paper_inventory import PAPER_INVENTORY


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_ge_ddrl" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def _write_yaml(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")


def test_phase0_docs_exist() -> None:
    expected_docs = [
        "README.md",
        "PLAN.md",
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
        "src/ge_ddrl_r/algo/training_core.py",
        "src/ge_ddrl_r/eval/__init__.py",
        "src/ge_ddrl_r/eval/io.py",
        "src/ge_ddrl_r/app/__init__.py",
        "src/ge_ddrl_r/app/config.py",
        "src/ge_ddrl_r/app/runlog.py",
        "src/ge_ddrl_r/app/runner.py",
        "configs/legacy/scenarios/sioux_shared_smoke.yaml",
        "configs/scenarios/sioux_shared_benchmark_batch.yaml",
        "configs/presets/ge_ddrl_sioux_default.yaml",
        "configs/legacy/presets/ge_ddrl_shared_default.yaml",
        "configs/legacy/runs/sioux_shared_smoke.yaml",
        "configs/runs/sioux_shared_benchmark_batch.yaml",
        "configs/legacy/runs/sioux_shared_benchmark_matrix.yaml",
        "tests/test_phase0_scaffold.py",
    ]
    for relative_path in expected_paths:
        assert (PROJECT_ROOT / relative_path).is_file(), relative_path


def test_loaders_parse_shared_defaults() -> None:
    single = load_run_config(PROJECT_ROOT / "configs/legacy/runs/sioux_shared_smoke.yaml")
    assert single["mode"] == "single"
    assert single["run_name"] == "sioux_shared_smoke"
    assert single["policy_backend"] == "training_core"
    assert single["embedding_backend"] == "upstream_path2vec"
    assert single["benchmark"]["name"] == "siouxfalls_shared_v1"
    assert single["benchmark"]["metric_name"] == "empirical_sota_at_T"
    assert single["dataset_mode"] == "root_siouxfalls_canonical_edges"
    assert single["od_pairs"] == [[2, 13]]
    assert single["origin"] == 2
    assert single["destination"] == 13
    assert single["device"] == "cuda"
    assert single["online_eval_device"] == "cpu"
    assert Path(single["preset_path"]).name == "ge_ddrl_sioux_default.yaml"

    batch = load_run_config(PROJECT_ROOT / "configs/runs/sioux_shared_benchmark_batch.yaml")
    assert batch["mode"] == "batch"
    assert sorted(batch["train_od_pairs"]) == [[origin, 22] for origin in range(1, 11)]
    assert sorted(batch["eval_od_pairs"]) == [[origin, 22] for origin in range(11, 21)]
    assert sorted(batch["od_pairs"]) == [[origin, 22] for origin in range(11, 21)]
    assert batch["supplementary_unseen_eval_od_pairs"] == []
    assert batch["origin"] is None
    assert batch["destination"] is None
    assert batch["device"] == "cuda"
    assert batch["online_eval_device"] == "cpu"
    assert Path(batch["preset_path"]).name == "ge_ddrl_sioux_default.yaml"

    matrix = load_matrix_config(PROJECT_ROOT / "configs/legacy/runs/sioux_shared_benchmark_matrix.yaml")
    assert matrix["mode"] == "matrix"
    assert matrix["benchmark"]["name"] == "siouxfalls_shared_v1"
    assert len(matrix["run_paths"]) == 1


def test_root_canonical_network_loader_reads_canonical_variance() -> None:
    network = load_network_data(
        network_path="data/datasets/siouxfalls/edges.csv",
        dataset_mode="root_siouxfalls_canonical_edges",
        rsp_parameter=1.05,
    )
    with (PROJECT_ROOT.parent / "data/datasets/siouxfalls/edges.csv").open(
        encoding="utf-8", newline=""
    ) as handle:
        first_row = next(csv.DictReader(handle))
    assert network.network_path.endswith("data/datasets/siouxfalls/edges.csv")
    assert network.node_count == 24
    assert network.edge_count == 76
    assert network.edges[0].edge_id == int(first_row["edge_id"])
    assert network.edges[0].mean_cost == float(first_row["cost_mean"])
    assert network.edges[0].std_cost == float(first_row["cost_std"])


def test_loaders_parse_anaheim_smoke_defaults() -> None:
    single = load_run_config(PROJECT_ROOT / "configs/legacy/runs/anaheim_shared_smoke.yaml")
    assert single["mode"] == "single"
    assert single["run_name"] == "anaheim_shared_smoke"
    assert single["benchmark"]["name"] == "anaheim_shared_v1"
    assert single["dataset_mode"] == "root_anaheim_canonical_edges"
    assert single["od_pairs"] == [[4, 2]]
    assert single["origin"] == 4
    assert single["destination"] == 2
    assert Path(single["preset_path"]).name == "ge_ddrl_anaheim_default.yaml"


def test_loaders_parse_anaheim_shared_50x50_batch_defaults() -> None:
    batch = load_run_config(PROJECT_ROOT / "configs/runs/anaheim_shared_50x50_batch.yaml")
    assert batch["mode"] == "batch"
    assert batch["run_name"] == "anaheim_shared_50x50_batch"
    assert batch["benchmark"]["name"] == "anaheim_shared_50x50_v1"
    assert batch["dataset_mode"] == "root_anaheim_canonical_edges"
    assert batch["train_ods_ref"] == "shared_train_50"
    assert batch["eval_ods_ref"] == "shared_eval_50"
    assert len(batch["od_groups"]) == 4
    assert len(batch["train_od_pairs"]) == 50
    assert len(batch["eval_od_pairs"]) == 50
    assert [group["destination"] for group in batch["od_groups"]] == [30, 38, 18, 29]
    assert Path(batch["preset_path"]).name == "ge_ddrl_anaheim_default.yaml"


def test_root_anaheim_network_loader_reads_canonical_variance() -> None:
    network = load_network_data(
        network_path="data/datasets/anaheim/edges.csv",
        dataset_mode="root_anaheim_canonical_edges",
        rsp_parameter=1.05,
    )
    with (PROJECT_ROOT.parent / "data/datasets/anaheim/edges.csv").open(
        encoding="utf-8", newline=""
    ) as handle:
        first_row = next(csv.DictReader(handle))
    assert network.network_path.endswith("data/datasets/anaheim/edges.csv")
    assert network.node_count == 416
    assert network.edge_count == 914
    assert network.edges[0].edge_id == int(first_row["edge_id"])
    assert network.edges[0].mean_cost == float(first_row["cost_mean"])
    assert network.edges[0].std_cost == float(first_row["cost_std"])


def test_agent_state_action_cache_and_replay_tensor_storage() -> None:
    network = load_network_data(
        network_path="data/datasets/siouxfalls/edges.csv",
        dataset_mode="root_siouxfalls_canonical_edges",
        rsp_parameter=1.05,
    )
    env = RoutingEnv(
        network=network,
        termination=13,
        rsp_type="LET",
        rsp_parameter=1.05,
        seed=0,
    )
    env.prune_invalid_actions()
    embedding = Path2Vec(
        env=env,
        dimensions=2,
        walk_length=4,
        num_walks=2,
        workers=1,
        epsilon=0.01,
        seed=0,
    )
    agent = DQNAgent(
        input_size=6,
        layer_size=8,
        n_step=1,
        batch_size=2,
        buffer_size=8,
        learning_rate=1e-3,
        tau=0.01,
        gamma=1.0,
        device=torch.device("cpu"),
        embedding_model=embedding,
        seed=0,
        num_quantiles=4,
    )

    action_1, *_ = agent.get_optimal_action(env, 2)
    assert len(agent._state_action_cache) == 1
    action_2, *_ = agent.get_optimal_action(env, 2)
    assert action_2 == action_1
    assert len(agent._state_action_cache) == 1
    encoded = agent.action_encoder(env, action_1, state=2)
    assert isinstance(encoded, torch.Tensor)
    assert encoded.ndim == 1

    replay = ReplayBuffer(
        buffer_size=4,
        batch_size=2,
        seed=0,
        gamma=1.0,
        n_step=1,
        device=torch.device("cpu"),
    )
    replay.add(1, encoded, 1.0, 2, 0)
    replay.add(2, encoded, 2.0, 3, 1)
    sampled = replay.sample()
    assert isinstance(replay.memory[0].action_vec, torch.Tensor)
    assert sampled[1].shape == (2, encoded.numel())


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
                "preset": (PROJECT_ROOT / "configs/presets/ge_ddrl_sioux_default.yaml").as_posix(),
                "train_episodes": 1,
                "batch_size": 16,
                "buffer_size": 32,
                "embedding_dim": 4,
                "layer_size": 16,
                "num_quantiles": 4,
                "embedding_num_walks": 2,
                "embedding_walk_length": 4,
                "episodes": 4,
                "output": {
                    "result_path": (tmp_dir / "single" / "result.json").as_posix(),
                    "log_dir": (tmp_dir / "single" / "logs").as_posix(),
                },
            },
        )

        result = run_single(run_path)
        result_path = Path(result["result_path"])
        benchmark_report_path = Path(result["benchmark_report_path"])

        assert result["mode"] == "single"
        assert result["metric_name"] == "empirical_sota_at_T"
        assert result["primary_metric_name"] == "empirical_sota_at_T"
        assert result["empirical_sota_at_T"] == pytest.approx(result["metric_value"])
        assert result["empirical_mean"] is not None
        assert result["empirical_std"] is not None
        assert result["empirical_t_alpha"] is not None
        assert 0.0 <= float(result["metric_value"]) <= 1.0
        assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
        assert result["policy_backend"] == "training_core"
        assert result["evaluation_contract"] == "on_time_arrival_probability_under_rsp_budget"
        assert result["time_contract"] == "setup_plus_training_plus_decision"
        assert result["timing"]["setup_time_s"] >= 0.0
        assert result["timing"]["train_time_s"] >= 0.0
        assert result["timing"]["decision_time_s"] >= 0.0
        assert result["timing"]["offline_time_s"] >= result["timing"]["train_time_s"]
        assert result["timing"]["total_time_s"] >= result["timing"]["offline_time_s"]
        assert result_path.is_file()
        assert benchmark_report_path.is_file()
        assert Path(result["log_path"]).is_file()
        log_text = Path(result["log_path"]).read_text(encoding="utf-8")
        assert "train_setup" in log_text
        assert "train_episode" in log_text
        assert "eval_origin" in log_text
        assert "result_written" in log_text

        benchmark_report = json.loads(benchmark_report_path.read_text(encoding="utf-8"))
        assert benchmark_report["project"] == "GE_DDRL_R"
        assert benchmark_report["report_kind"] == "single"
        assert benchmark_report["is_aggregate"] is False
        assert benchmark_report["metric_name"] == "empirical_sota_at_T"
        assert benchmark_report["benchmark_rows"][0]["metric_name"] == "empirical_sota_at_T"
        assert benchmark_report["benchmark_rows"][0]["task_family"] == "Universal"
        assert benchmark_report["benchmark_rows"][0]["dataset_mode"] == "root_siouxfalls_canonical_edges"
        assert benchmark_report["benchmark_rows"][0]["time_contract"] == "setup_plus_training_plus_decision"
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
                "preset": (PROJECT_ROOT / "configs/presets/ge_ddrl_sioux_default.yaml").as_posix(),
                "train_episodes": 1,
                "batch_size": 16,
                "buffer_size": 32,
                "embedding_dim": 4,
                "layer_size": 16,
                "num_quantiles": 4,
                "embedding_num_walks": 2,
                "embedding_walk_length": 4,
                "episodes": 4,
                "output": {
                    "result_path": (tmp_dir / "batch" / "result.json").as_posix(),
                    "log_dir": (tmp_dir / "batch" / "logs").as_posix(),
                },
            },
        )

        result = run_batch(run_path)
        result_path = Path(result["result_path"])
        benchmark_report_path = Path(result["benchmark_report_path"])

        assert result["mode"] == "batch"
        assert result["metric_name"] == "empirical_sota_at_T"
        assert result["train_od_count"] == 10
        assert result["eval_od_count"] == 10
        assert result["record_count"] == 20
        assert result["od_pair_count"] == 20
        assert result["train_ods_ref"] == "shared_train_10"
        assert result["eval_ods_ref"] == "shared_eval_10"
        assert len(result["train_eval_records"]) == 10
        assert len(result["eval_records"]) == 10
        assert result["supplementary_unseen_eval_ods_ref"] is None
        assert result["supplementary_unseen_od_count"] == 0
        assert result["supplementary_unseen_metric_name"] is None
        assert result["summary"]["metric_name"] == "empirical_sota_at_T"
        assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
        assert result["evaluation_contract"] == "shared_destination_single_model_eval_on_train_and_disjoint_eval_ods"
        assert result["time_contract"] == "shared_training_plus_eval_wall_time"
        assert result["train_eval_summary"]["record_count"] == 10
        assert result["eval_summary"]["record_count"] == 10
        assert result_path.is_file()
        assert benchmark_report_path.is_file()
        assert Path(result["log_path"]).is_file()
        log_text = Path(result["log_path"]).read_text(encoding="utf-8")
        assert "train_setup" in log_text
        assert "train_episode" in log_text
        assert "train_eval_origin" in log_text
        assert "eval_origin" in log_text
        assert "result_written" in log_text
        assert all(record["destination"] == 22 for record in result["records"])
        assert {record["record_split"] for record in result["records"]} == {"train", "eval"}
        assert all("success_rate" in record for record in result["records"])

        benchmark_report = json.loads(benchmark_report_path.read_text(encoding="utf-8"))
        assert benchmark_report["report_kind"] == "batch"
        assert benchmark_report["is_aggregate"] is True
        assert benchmark_report["benchmark_name"] == "siouxfalls_shared_v1"
        assert benchmark_report["benchmark_rows"][0]["metric_name"] == "empirical_sota_at_T"
        assert benchmark_report["benchmark_rows"][0]["task_family"] == "Universal"
        assert benchmark_report["benchmark_rows"][0]["record_count"] == 20
        assert benchmark_report["benchmark_rows"][0]["od_pair_count"] == 20
        assert benchmark_report["benchmark_rows"][0]["supplementary_unseen_metric_name"] is None
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_matrix_run_wraps_formal_batch_report() -> None:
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
                "preset": (PROJECT_ROOT / "configs/presets/ge_ddrl_sioux_default.yaml").as_posix(),
                "train_episodes": 1,
                "batch_size": 16,
                "buffer_size": 32,
                "embedding_dim": 4,
                "layer_size": 16,
                "num_quantiles": 4,
                "embedding_num_walks": 2,
                "embedding_walk_length": 4,
                "episodes": 4,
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
                "benchmark": {
                    "name": "siouxfalls_shared_v1",
                    "family": "siouxfalls_shared",
                    "metric_name": "empirical_sota_at_T",
                },
                "runs": [batch_run_path.as_posix()],
                "output": {
                    "result_path": (tmp_dir / "matrix" / "result.json").as_posix(),
                    "log_dir": (tmp_dir / "matrix" / "logs").as_posix(),
                },
            },
        )

        result = run_matrix(matrix_path)
        result_path = Path(result["result_path"])
        benchmark_report_path = Path(result["benchmark_report_path"])

        assert result["mode"] == "matrix"
        assert result["row_count"] == 1
        assert result["rows"][0]["mode"] == "batch"
        assert result_path.is_file()
        assert benchmark_report_path.is_file()

        benchmark_report = json.loads(benchmark_report_path.read_text(encoding="utf-8"))
        assert benchmark_report["report_kind"] == "matrix"
        assert benchmark_report["is_aggregate"] is True
        assert benchmark_report["benchmark_rows"][0]["metric_name"] == "empirical_sota_at_T"
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_invalid_dataset_mode_fails_loud() -> None:
    tmp_dir = _make_local_tmp_dir()
    try:
        run_path = tmp_dir / "invalid_dataset_mode.yaml"
        _write_yaml(
            run_path,
            {
                "run_name": "invalid_dataset_mode",
                "mode": "single",
                "scenario": (PROJECT_ROOT / "configs/legacy/scenarios/sioux_shared_smoke.yaml").as_posix(),
                "preset": (PROJECT_ROOT / "configs/presets/ge_ddrl_sioux_default.yaml").as_posix(),
                "dataset_mode": "unsupported_mode",
            },
        )
        with pytest.raises(ValueError, match="unsupported dataset_mode"):
            run_single(run_path)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_chengdu_single_contract_loads_root_canonical_edges() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml")
    network = load_network_data(
        network_path=config["network_path"],
        dataset_mode=config["dataset_mode"],
        rsp_parameter=config["rsp_parameter"],
    )

    assert config["dataset_mode"] == "root_chengdu_canonical_edges"
    assert config["origin"] == 1
    assert config["destination"] == 81
    assert config["od_path"].endswith("data/datasets/chengdu/weekday_peak/odlists.yaml")
    assert config["device"] == "cuda"
    assert config["online_eval_device"] == "cpu"
    assert network.edge_count == 5943
    assert network.node_count == 1902


def test_legacy_backend_fails_loud() -> None:
    tmp_dir = _make_local_tmp_dir()
    try:
        run_path = tmp_dir / "legacy_backend.yaml"
        _write_yaml(
            run_path,
            {
                "run_name": "legacy_backend",
                "mode": "single",
                "scenario": (PROJECT_ROOT / "configs/legacy/scenarios/sioux_shared_smoke.yaml").as_posix(),
                "preset": (PROJECT_ROOT / "configs/presets/ge_ddrl_sioux_default.yaml").as_posix(),
                "policy_backend": "shortest_path_surrogate",
            },
        )
        with pytest.raises(ValueError, match="unsupported policy_backend"):
            load_run_config(run_path)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_paper_inventory_freezes_current_boundary() -> None:
    assert PAPER_INVENTORY["baseline_repo"] == "GE_DDRL"
    assert PAPER_INVENTORY["replication_repo"] == "GE_DDRL_R"
    assert PAPER_INVENTORY["upstream_commit"] == "c3812692bf1535a12307fe53a1972c9dbdbeb711"
    assert PAPER_INVENTORY["current_rating"] == "Partially Implemented"
    assert "src/ge_ddrl_r/algo/training_core.py" in PAPER_INVENTORY["replication_modules"]
    assert "src/ge_ddrl_r/algo/ge_ddrl.py" not in PAPER_INVENTORY["replication_modules"]
