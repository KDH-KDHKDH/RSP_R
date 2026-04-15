from __future__ import annotations

import json
import shutil
import sys
import uuid
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from ddp_r import __version__
from ddp_r.algo import ddp as ddp_module
from ddp_r.algo.ddp import evaluate_policy, fit_policy
from ddp_r.algo.policy import DecisionListPolicy, select_action
from ddp_r.app.config import RunConfig, load_run_config, validate_config_dict
from ddp_r.app.experiment import load_matrix_config, run_experiment_matrix
from ddp_r.app.runner import run_batch, run_single
from ddp_r.eval.io import OdPair, RawNetworkRow, RawNetworkTable, RawOdTable, load_network_table
from ddp_r.eval.metrics import compute_competitive_ratio, compute_mean_std
from ddp_r.eval.network import build_network, compute_let
from ddp_r.eval.simulator import run_monte_carlo, run_rollout


def test_package_version_is_defined() -> None:
    assert __version__ == "0.1.0"


def test_public_docs_exist() -> None:
    expected_files = [
        "README.md",
        "PLAN.md",
        "configs/README.md",
        "scripts/README.md",
        "outputs/README.md",
        "artifacts/README.md",
        "artifacts/official/README.md",
        "artifacts/tuning/README.md",
    ]
    for relative_path in expected_files:
        assert (PROJECT_ROOT / relative_path).is_file(), relative_path


def _make_local_tmp_dir() -> Path:
    tmp_dir = PROJECT_ROOT / "tests" / ".tmp_phase1" / uuid.uuid4().hex
    tmp_dir.mkdir(parents=True, exist_ok=False)
    return tmp_dir


def test_load_run_config_merges_scenario_and_preset_layers() -> None:
    tmp_path = _make_local_tmp_dir()
    scenario_path = tmp_path / "scenarios" / "demo.yaml"
    preset_path = tmp_path / "presets" / "tuned.yaml"
    config_path = tmp_path / "run.yaml"
    scenario_path.parent.mkdir(parents=True, exist_ok=True)
    preset_path.parent.mkdir(parents=True, exist_ok=True)
    scenario_path.write_text(
        "\n".join(
            [
                "name: demo",
                "network_path: data/network.csv",
                "od_path: data/odlists.yaml",
                "dataset_mode: root_siouxfalls_canonical_edges",
                "train_ods_ref: shared_train",
                "eval_ods_ref: shared_eval",
            ]
        ),
        encoding="utf-8",
    )
    preset_path.write_text(
        "\n".join(
            [
                "output:",
                "  log_dir: logs",
                "  ckpt_dir: checkpoints",
                '  log_name_pattern: "{csv}_{mode}_{ts}.log"',
                '  ckpt_name_pattern: "{csv}_{mode}.pt"',
                "ddp:",
                "  delta_z: 0.005",
                "  delta_pi: 0.0",
                "  max_policy_iterations: 20",
                "  max_value_iterations: 200",
                "  no_action_penalty_q: 50.0",
                "  no_action_penalty_j: 80.0",
            ]
        ),
        encoding="utf-8",
    )
    (tmp_path / "data").mkdir(parents=True, exist_ok=True)
    (tmp_path / "data" / "odlists.yaml").write_text(
        (
            "od_lists:\n"
            "  shared_train:\n"
            "    - [1, 3]\n"
            "    - [2, 4]\n"
            "  shared_eval:\n"
            "    - [5, 6]\n"
            "    - [7, 8]\n"
        ),
        encoding="utf-8",
    )
    config_path.write_text(
        "\n".join(
            [
                "scenario: scenarios/demo.yaml",
                "preset: presets/tuned.yaml",
                "run_name: smoke",
                "output_path: outputs/result.json",
                "output_csv_path: outputs/result.csv",
                "zeta: 1.0",
                "max_times: 3",
                "seed: 7",
                "seed_stride: 2",
                "od_mode: multi",
                "benchmark:",
                "  name: siouxfalls_shared_v1",
                "  family: siouxfalls_shared",
                "  metric_name: empirical_mean_std_objective",
            ]
        ),
        encoding="utf-8",
    )
    config = load_run_config(config_path)
    assert config.run_name == "smoke"
    assert config.network_path == (tmp_path / "data/network.csv").resolve()
    assert config.output_path == (tmp_path / "outputs/result.json").resolve()
    assert config.output_csv_path == (tmp_path / "outputs/result.csv").resolve()
    assert config.seed_stride == 2
    assert config.output is not None
    assert config.output.log_dir == (tmp_path / "outputs/logs").resolve()
    assert config.output.ckpt_dir == (tmp_path / "outputs/checkpoints").resolve()
    assert config.ddp is not None
    assert config.config_path == config_path.resolve()
    assert config.scenario_name == "demo"
    assert config.dataset_mode == "root_siouxfalls_canonical_edges"
    assert config.od_mode == "multi"
    assert config.od_pairs == ((1, 3), (2, 4), (5, 6), (7, 8))
    assert config.benchmark is not None
    assert config.benchmark.name == "siouxfalls_shared_v1"
    shutil.rmtree(tmp_path)


def test_validate_config_dict_rejects_invalid_shared_od_mode() -> None:
    with pytest.raises(ValueError):
        validate_config_dict(
            {
                "run_name": "bad",
                "network_path": "network.csv",
                "od_path": "odlists.yaml",
                "output_path": "out.json",
                "zeta": 1,
                "max_times": 1,
                "seed": 1,
                "od_mode": "multi",
            }
        )


def test_load_network_table_reads_root_chengdu_edges_csv() -> None:
    table = load_network_table(
        PROJECT_ROOT.parent / "data" / "datasets" / "chengdu" / "weekend_offpeak" / "edges.csv"
    )
    assert len(table.rows) == 5943
    assert table.rows[0].start_node == 1
    assert table.rows[0].end_node == 17
    assert table.rows[0].mean_cost == pytest.approx(85.42418324)
    assert table.rows[0].std_cost > 0.0


def test_load_network_table_reads_root_siouxfalls_edges_csv() -> None:
    table = load_network_table(PROJECT_ROOT.parent / "data" / "datasets" / "siouxfalls" / "edges.csv")
    assert len(table.rows) == 76
    assert table.rows[0].start_node == 1
    assert table.rows[0].end_node == 2
    assert table.rows[0].mean_cost == pytest.approx(6.0)
    assert table.rows[0].std_cost > 0.0
    assert table.rows[0].traversal_probability == pytest.approx(1.0)


def test_load_network_table_reads_root_anaheim_edges_csv() -> None:
    table = load_network_table(PROJECT_ROOT.parent / "data" / "datasets" / "anaheim" / "edges.csv")
    assert len(table.rows) == 914
    assert table.rows[0].start_node == 1
    assert table.rows[0].end_node == 117
    assert table.rows[0].mean_cost == pytest.approx(1.152919868912)
    assert table.rows[0].std_cost > 0.0
    assert 0.0 < table.rows[0].traversal_probability <= 1.0


def test_load_run_config_reads_shared_siouxfalls_root_contract() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/legacy/runs/siouxfalls_shared_smoke.yaml")
    assert config.scenario_name == "siouxfalls_shared_v1"
    assert config.network_path.name == "edges.csv"
    assert config.od_path.name == "odlists.yaml"
    assert config.dataset_mode == "root_siouxfalls_canonical_edges"
    assert config.od_mode == "single"
    assert config.train_ods_ref == "shared_train_10"
    assert config.eval_ods_ref == "shared_eval_10"
    assert config.od_pairs == ((18, 22),)
    assert config.benchmark is not None
    assert config.benchmark.metric_name == "empirical_mean_std_objective"


def test_load_run_config_reads_maintained_siouxfalls_batch_contract() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/runs/siouxfalls_shared_batch.yaml")
    assert config.scenario_name == "siouxfalls_shared_v1"
    assert config.dataset_mode == "root_siouxfalls_canonical_edges"
    assert config.od_mode == "multi"
    assert config.train_ods_ref == "shared_train_10"
    assert config.eval_ods_ref == "shared_eval_10"
    assert config.od_pairs is not None
    assert len(config.od_pairs) == 20
    assert config.od_pairs[0] == (4, 22)
    assert config.od_pairs[-1] == (16, 22)
    assert config.benchmark is not None
    assert config.benchmark.name == "siouxfalls_shared_v1"


def test_load_run_config_reads_root_chengdu_contract() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/legacy/runs/chengdu_smoke.yaml")
    assert config.scenario_name == "chengdu_weekend_offpeak"
    assert config.network_path.name == "edges.csv"
    assert config.network_path.parent.name == "weekend_offpeak"
    assert config.od_path.name == "odlists.yaml"
    assert config.od_path.parent.name == "weekend_offpeak"
    assert config.dataset_mode == "root_chengdu_canonical_edges"


def test_load_run_config_reads_root_anaheim_contract() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/legacy/runs/anaheim_shared_smoke.yaml")
    assert config.scenario_name == "anaheim_shared_v1"
    assert config.network_path.name == "edges.csv"
    assert config.network_path.parent.name == "anaheim"
    assert config.od_path.name == "odlists.yaml"
    assert config.dataset_mode == "root_anaheim_canonical_edges"
    assert config.od_mode == "single"
    assert config.train_ods_ref == "shared_smoke"
    assert config.eval_ods_ref == "shared_smoke"
    assert config.od_pairs == ((4, 2),)
    assert config.benchmark is not None
    assert config.benchmark.name == "anaheim_shared_v1"


def test_load_run_config_reads_root_anaheim_shared_50x50_batch_contract() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/runs/anaheim_shared_50x50_batch.yaml")
    assert config.scenario_name == "anaheim_shared_50x50_v1"
    assert config.dataset_mode == "root_anaheim_canonical_edges"
    assert config.od_mode == "multi"
    assert config.train_ods_ref == "shared_train_50"
    assert config.eval_ods_ref == "shared_eval_50"
    assert config.od_pairs is not None
    assert len(config.od_pairs) == 100
    assert config.od_pairs[0] == (1, 30)
    assert config.od_pairs[-1] == (13, 29)
    assert config.benchmark is not None
    assert config.benchmark.name == "anaheim_shared_50x50_v1"


def test_load_run_config_reads_chengdu_single_slot_official_contract() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml")
    assert config.scenario_name == "chengdu_weekday_peak_single_slot_official"
    assert config.network_path.name == "edges.csv"
    assert config.od_mode == "single"
    assert config.eval_ods_ref == "shared_smoke"
    assert config.benchmark.name == "chengdu_weekday_peak_single_slot_v1"
    assert config.od_pairs is not None
    assert config.od_pairs[0] == (1, 81)


def test_build_network_and_compute_let_on_toy_graph() -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 2.0, 0.0, 1.0),
            RawNetworkRow(1, 3, 3.0, 10.0, 0.0, 1.0),
        ],
        source_path=Path("toy.csv"),
    )
    network = build_network(raw_table)
    assert network.node_count == 3
    assert compute_let(network, 0, 2) == pytest.approx(3.0)


def test_metrics_compute_expected_values() -> None:
    mean_cost, std_cost = compute_mean_std([1.0, 2.0, 3.0])
    assert mean_cost == pytest.approx(2.0)
    assert std_cost == pytest.approx(np.sqrt(2.0 / 3.0))
    assert compute_competitive_ratio(2.0, 2.0, 0.5, 2.0) == pytest.approx(1.5)


def test_select_action_rotates_decision_list_by_visit_count() -> None:
    policy = DecisionListPolicy(ordered_actions={0: [1, 2]})
    traversal_row = np.array([0.0, 1.0, 1.0])
    assert select_action(policy, current_state=0, observed_traversal_row=traversal_row, visit_count=0) == 1
    assert select_action(policy, current_state=0, observed_traversal_row=traversal_row, visit_count=1) == 2


def test_select_action_skips_forbidden_revisit_states() -> None:
    policy = DecisionListPolicy(ordered_actions={1: [0, 2]})
    traversal_row = np.array([1.0, 0.0, 1.0])
    assert select_action(
        policy,
        current_state=1,
        observed_traversal_row=traversal_row,
        visit_count=0,
        forbidden_states={0},
    ) == 2


def test_run_rollout_and_monte_carlo_on_deterministic_policy() -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 2.0, 0.0, 1.0),
        ],
        source_path=Path("toy.csv"),
    )
    network = build_network(raw_table)
    policy = DecisionListPolicy(ordered_actions={0: [1], 1: [2]})
    rng = np.random.default_rng(7)
    rollout = run_rollout(network, origin=0, destination=2, policy=policy, rng=rng)
    assert rollout.reached_destination is True
    assert rollout.travel_cost == pytest.approx(3.0)
    assert rollout.audit_penalized_cost == pytest.approx(3.0)
    summary = run_monte_carlo(network, origin=0, destination=2, policy=policy, zeta=1.0, budget_alpha=1.05, max_times=3, seed=7)
    assert summary.let_cost == pytest.approx(3.0)
    assert summary.mean_cost == pytest.approx(3.0)
    assert summary.std_cost == pytest.approx(0.0)
    assert summary.competitive_ratio == pytest.approx(1.0)
    assert summary.successful_cost_count == 3
    assert summary.failed_cost_count == 0
    assert summary.failure_rate == pytest.approx(0.0)
    assert summary.audit_penalized_mean_cost == pytest.approx(3.0)
    assert summary.audit_penalized_mean_std_objective == pytest.approx(3.0)


def test_run_rollout_avoids_revisiting_nodes_when_alternative_exists() -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 1, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 2.0, 0.0, 1.0),
        ],
        source_path=Path("toy.csv"),
    )
    network = build_network(raw_table)
    policy = DecisionListPolicy(ordered_actions={0: [1], 1: [0, 2]})
    rng = np.random.default_rng(11)

    rollout = run_rollout(network, origin=0, destination=2, policy=policy, rng=rng)

    assert rollout.reached_destination is True
    assert rollout.path == [0, 1, 2]
    assert rollout.travel_cost == pytest.approx(3.0)
    assert rollout.audit_penalized_cost == pytest.approx(3.0)


def test_run_monte_carlo_keeps_failure_penalty_out_of_formal_metrics() -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 1.0, 0.0, 1.0),
        ],
        source_path=Path("toy.csv"),
    )
    network = build_network(raw_table)
    policy = DecisionListPolicy(ordered_actions={0: [1], 1: []})

    summary = run_monte_carlo(
        network,
        origin=0,
        destination=2,
        policy=policy,
        zeta=1.0,
        budget_alpha=1.05,
        max_times=2,
        seed=5,
    )

    assert summary.reached_count == 0
    assert summary.successful_cost_count == 0
    assert summary.failed_cost_count == 2
    assert summary.failure_rate == pytest.approx(1.0)
    assert summary.mean_cost is None
    assert summary.std_cost is None
    assert summary.competitive_ratio is None
    assert summary.costs == []
    assert summary.audit_penalized_mean_cost == pytest.approx(10001.0)
    assert summary.audit_penalized_std_cost == pytest.approx(0.0)
    assert summary.audit_penalized_mean_std_objective == pytest.approx(10001.0)
    assert summary.failure_reason_counts["no_action_available"] == 2


def test_runner_writes_benchmark_report_for_shared_single() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        base_config = load_run_config(PROJECT_ROOT / "configs/legacy/runs/siouxfalls_shared_smoke.yaml")
        result_root = tmp_path / "benchmarks" / "siouxfalls_shared_v1" / "sioux_shared_smoke"
        config = replace(
            base_config,
            output_path=result_root / "result.json",
            output_csv_path=None,
            max_times=2,
        )
        result = run_single(config)
        assert result["scenario"] == "siouxfalls_shared_v1"
        assert result["dataset_mode"] == "root_siouxfalls_canonical_edges"
        assert result["metric_name"] == "empirical_mean_std_objective"
        assert result["origin"] == 18
        assert result["destination"] == 22
        assert result["empirical_mean_std_objective"] == pytest.approx(result["empirical_mean"] + result["zeta"] * result["empirical_std"])
        assert result["mean_std_objective_source"] == "successful_rollout_mean_plus_zeta_std"
        assert result["uncertainty_contract"] == "edge_traversability_plus_gaussian_travel_time"
        assert result["failure_rate"] == pytest.approx(0.0)
        assert Path(result["benchmark_report_path"]).is_file()
        report_payload = json.loads(Path(result["benchmark_report_path"]).read_text(encoding="utf-8"))
        assert report_payload["benchmark_name"] == "siouxfalls_shared_v1"
        assert report_payload["metric_name"] == "empirical_mean_std_objective"
        benchmark_row = report_payload["benchmark_rows"][0]
        assert benchmark_row["metric_name"] == "empirical_mean_std_objective"
        assert benchmark_row["task_family"] == "CTP"
        assert benchmark_row["project_specific_metric_name"] == "competitive_ratio"
        assert benchmark_row["project_specific_metric_value"] == pytest.approx(result["competitive_ratio"])
        assert benchmark_row["failure_rate"] == pytest.approx(0.0)
        assert benchmark_row["mean_std_objective_source"] == "successful_rollout_mean_plus_zeta_std"
        assert benchmark_row["paper_supports_unseen_destination"] is False
        assert benchmark_row["reproduction_supports_unseen_destination"] is False
        assert "ddp_mean_policy_iterations" not in benchmark_row
        assert report_payload["native_metrics"]["single_run"]["policy_iterations"] is not None
    finally:
        shutil.rmtree(tmp_path)


def test_batch_runner_builds_summary_cache_and_benchmark_report() -> None:
    tmp_path = _make_local_tmp_dir()
    raw_network = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(4, 2, 1.0, 1.0, 0.0, 1.0),
        ],
        source_path=tmp_path / "network.csv",
    )
    base_config = load_run_config(PROJECT_ROOT / "configs/runs/siouxfalls_shared_batch.yaml")
    config = replace(
        base_config,
        network_path=tmp_path / "network.csv",
        output_path=tmp_path / "benchmark" / "result.json",
        output_csv_path=tmp_path / "benchmark" / "result.csv",
        od_pairs=((1, 3), (4, 3)),
        od_limit=2,
        max_times=2,
        seed=11,
        seed_stride=3,
    )

    from ddp_r.app import runner as runner_module

    original_load_network_table = runner_module.load_network_table
    original_fit_policy = runner_module.fit_policy
    fit_calls: list[tuple[int, float]] = []
    try:
        runner_module.load_network_table = lambda path: raw_network

        def tracked_fit_policy(*args, **kwargs):
            fit_calls.append((kwargs["destination"], kwargs["zeta"]))
            return original_fit_policy(*args, **kwargs)

        runner_module.fit_policy = tracked_fit_policy
        result = run_batch(config=config)
        assert len(result["records"]) == 2
        assert result["summary"]["record_count"] == 2
        assert result["metric_name"] == "empirical_mean_std_objective"
        assert result["summary"]["mean_policy_iterations"] is not None
        assert result["summary"]["mean_empirical_mean_std_objective"] == pytest.approx(result["metric_value"])
        assert result["summary"]["mean_failure_rate"] == pytest.approx(0.0)
        assert result["summary"]["pooled_mean_std_objective_source"] == "pooled_successful_rollout_mean_plus_zeta_std"
        assert result["summary"]["audit_penalized_mean_std_objective_source"] == "pooled_penalized_failure_cost_audit_only"
        assert fit_calls == [(2, 1.0)]
        assert Path(result["benchmark_report_path"]).is_file()
        report_payload = json.loads(Path(result["benchmark_report_path"]).read_text(encoding="utf-8"))
        benchmark_row = report_payload["benchmark_rows"][0]
        assert benchmark_row["metric_name"] == "empirical_mean_std_objective"
        assert benchmark_row["task_family"] == "CTP"
        assert benchmark_row["project_specific_metric_name"] == "competitive_ratio"
        assert benchmark_row["project_specific_metric_value"] == pytest.approx(result["summary"]["mean_competitive_ratio"])
        assert benchmark_row["failure_rate"] == pytest.approx(0.0)
        assert benchmark_row["mean_std_objective_source"] == "equal_weight_mean_of_child_successful_rollout_mean_plus_zeta_std"
        assert benchmark_row["paper_supports_unseen_destination"] is False
        assert benchmark_row["reproduction_supports_unseen_destination"] is False
        assert "ddp_mean_policy_iterations" not in benchmark_row
        assert "pooled_empirical_mean_std_objective" not in benchmark_row
        assert report_payload["native_metrics"]["summary"]["mean_policy_iterations"] is not None
        assert report_payload["native_metrics"]["summary"]["pooled_empirical_mean_std_objective"] is not None
        csv_text = (tmp_path / "benchmark" / "result.csv").read_text(encoding="utf-8")
        assert "effective_seed" in csv_text
    finally:
        runner_module.load_network_table = original_load_network_table
        runner_module.fit_policy = original_fit_policy
        shutil.rmtree(tmp_path)


def test_fit_policy_prefers_lower_mean_std_action_on_toy_graph() -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 5.0, 0.1, 1.0),
            RawNetworkRow(1, 3, 1.0, 4.0, 10.0, 1.0),
            RawNetworkRow(2, 4, 1.0, 0.1, 0.0, 1.0),
            RawNetworkRow(3, 4, 1.0, 0.1, 0.0, 1.0),
        ],
        source_path=Path("toy.csv"),
    )
    network = build_network(raw_table)
    evaluation = fit_policy(network=network, destination=3, zeta=1.0, delta_z=1e-6, delta_pi=1.0, max_policy_iterations=20, max_value_iterations=200)
    assert evaluation.policy.ordered_actions[0][0] == 1
    assert evaluation.converged is True


def test_evaluate_policy_returns_state_values() -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 2.0, 0.0, 1.0),
        ],
        source_path=Path("toy.csv"),
    )
    network = build_network(raw_table)
    policy = DecisionListPolicy(ordered_actions={0: [1], 1: [2], 2: []})
    evaluation = evaluate_policy(network=network, policy=policy, destination=2, zeta=1.0, delta_z=1e-8, max_value_iterations=50)
    assert evaluation.state_values_v[0] == pytest.approx(3.0)
    assert evaluation.state_values_v[1] == pytest.approx(2.0)


def test_fit_policy_accepts_zero_policy_distance_when_delta_pi_is_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.1, 1.0),
            RawNetworkRow(2, 3, 1.0, 1.0, 0.1, 1.0),
        ],
        source_path=Path("toy.csv"),
    )
    network = build_network(raw_table)

    monkeypatch.setattr(ddp_module, "_update_j_and_z_values", lambda *args, **kwargs: 0.01)
    monkeypatch.setattr(ddp_module, "_policy_distance", lambda *args, **kwargs: 0.0)

    evaluation = fit_policy(
        network=network,
        destination=2,
        zeta=1.0,
        delta_z=0.01,
        delta_pi=0.0,
        max_policy_iterations=5,
        max_value_iterations=5,
    )

    assert evaluation.converged is True
    assert evaluation.policy_iterations == 1


def test_fit_policy_requires_both_value_and_policy_thresholds(monkeypatch: pytest.MonkeyPatch) -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.1, 1.0),
            RawNetworkRow(2, 3, 1.0, 1.0, 0.1, 1.0),
        ],
        source_path=Path("toy.csv"),
    )
    network = build_network(raw_table)

    monkeypatch.setattr(ddp_module, "_update_j_and_z_values", lambda *args, **kwargs: 0.02)
    monkeypatch.setattr(ddp_module, "_policy_distance", lambda *args, **kwargs: 0.0)

    evaluation = fit_policy(
        network=network,
        destination=2,
        zeta=1.0,
        delta_z=0.01,
        delta_pi=0.0,
        max_policy_iterations=3,
        max_value_iterations=1,
    )

    assert evaluation.converged is False
    assert evaluation.policy_iterations == 3


def test_load_matrix_config_resolves_shared_scenario_refs() -> None:
    matrix_config = load_matrix_config(PROJECT_ROOT / "configs/legacy/runs/siouxfalls_shared_matrix.yaml")
    assert matrix_config.matrix_name == "sioux_shared_benchmark_matrix"
    assert matrix_config.output_root.name == "sioux_shared_benchmark_matrix"
    assert matrix_config.scenarios[0].dataset_mode == "root_siouxfalls_canonical_edges"
    assert matrix_config.scenarios[0].od_mode == "multi"
    assert matrix_config.scenarios[0].benchmark is not None


def test_run_experiment_matrix_writes_summary_files() -> None:
    tmp_path = _make_local_tmp_dir()
    from ddp_r.app import experiment as experiment_module

    original_run_batch = experiment_module.run_batch
    calls: list[str] = []
    try:
        scenario_a_path = tmp_path / "scenarios" / "a.yaml"
        preset_path = tmp_path / "presets" / "matrix.yaml"
        scenario_a_path.parent.mkdir(parents=True, exist_ok=True)
        preset_path.parent.mkdir(parents=True, exist_ok=True)
        scenario_a_path.write_text(
            "\n".join(
                [
                    "name: a",
                    "network_path: data/a.csv",
                    "od_path: data/odlists.yaml",
                    "dataset_mode: root_siouxfalls_canonical_edges",
                    "od_mode: multi",
                    "train_ods_ref: shared_eval",
                    "eval_ods_ref: shared_eval",
                ]
            ),
            encoding="utf-8",
        )
        preset_path.write_text("ddp:\n  delta_z: 0.01\n", encoding="utf-8")

        def fake_run_batch(run_config):
            calls.append(run_config.run_name)
            return {
                "summary": {
                    "record_count": 2,
                    "mean_empirical_mean": 11.0,
                    "mean_empirical_std": 1.0,
                    "mean_empirical_mean_std_objective": 12.0,
                    "std_empirical_mean_std_objective": 0.1,
                    "mean_empirical_sota_at_T": 0.5,
                    "mean_competitive_ratio": 1.25,
                    "std_competitive_ratio": 0.05,
                    "mean_let_cost": 10.0,
                    "mean_mean_cost": 11.0,
                    "mean_std_cost": 1.0,
                    "mean_policy_iterations": 4.0,
                    "mean_evaluation_iterations": 2.0,
                    "converged_count": 2,
                    "fully_reached_pairs": 2,
                    "pooled_empirical_mean": 12.5,
                    "pooled_empirical_std": 1.5,
                    "pooled_empirical_mean_std_objective": 14.0,
                    "pooled_mean_std_objective_source": "pooled_successful_rollout_mean_plus_zeta_std",
                }
            }

        experiment_module.run_batch = fake_run_batch
        config_path = tmp_path / "matrix.yaml"
        config_path.write_text(
            "\n".join(
                [
                    "preset: presets/matrix.yaml",
                    "matrix_name: demo_matrix",
                    "output_root: outputs/demo_matrix",
                    "zetas:",
                    "  - 1.0",
                    "max_times: 2",
                    "seed: 9",
                    "od_limit: 2",
                    "seed_stride: 1",
                    "scenarios:",
                    "  - scenarios/a.yaml",
                ]
            ),
            encoding="utf-8",
        )
        summary = run_experiment_matrix(config_path)
        assert len(summary["rows"]) == 1
        assert summary["schema_version"] == "ddp_r.v1"
        output_root = (tmp_path / "outputs/demo_matrix").resolve()
        assert (output_root / "demo_matrix_summary.json").is_file()
        assert (output_root / "demo_matrix_summary.csv").is_file()
        assert (output_root / "demo_matrix_summary.md").is_file()
        assert len(calls) == 1
    finally:
        experiment_module.run_batch = original_run_batch
        shutil.rmtree(tmp_path)
