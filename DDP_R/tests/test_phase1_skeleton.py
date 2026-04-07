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
from ddp_r.algo.ddp import evaluate_policy, fit_policy
from ddp_r.algo.policy import DecisionListPolicy, select_action
from ddp_r.app.config import RunConfig, load_run_config, validate_config_dict
from ddp_r.app.experiment import load_matrix_config, run_experiment_matrix
from ddp_r.app.runner import run_batch, run_single
from ddp_r.eval.io import OdPair, RawNetworkRow, RawNetworkTable, RawOdTable, load_network_table, load_od_table
from ddp_r.eval.metrics import compute_competitive_ratio, compute_mean_std
from ddp_r.eval.network import build_network, compute_let
from ddp_r.eval.simulator import run_monte_carlo, run_rollout


def test_package_version_is_defined() -> None:
    assert __version__ == "0.1.0"


def test_public_docs_exist() -> None:
    expected_files = [
        "README.md",
        "docs/README.md",
        "docs/project_status.md",
        "docs/review_standard.md",
        "docs/result_schema.md",
        "docs/result_audit.md",
        "docs/data_inventory.md",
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
                "network_path: data/network.xlsx",
                "od_path: data/od.xlsx",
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
    config_path.write_text(
        "\n".join(
            [
                "scenario: scenarios/demo.yaml",
                "preset: presets/tuned.yaml",
                "run_name: smoke",
                "output_path: outputs/result.json",
                "zeta: 1.0",
                "max_times: 3",
                "seed: 7",
                "od_pair_index: 0",
                "output_csv_path: outputs/result.csv",
                "seed_stride: 2",
            ]
        ),
        encoding="utf-8",
    )
    config = load_run_config(config_path)
    assert config.run_name == "smoke"
    assert config.network_path == (tmp_path / "data/network.xlsx").resolve()
    assert config.output_path == (tmp_path / "outputs/result.json").resolve()
    assert config.output_csv_path == (tmp_path / "outputs/result.csv").resolve()
    assert config.seed_stride == 2
    assert config.output is not None
    assert config.output.log_dir == (tmp_path / "outputs/logs").resolve()
    assert config.output.ckpt_dir == (tmp_path / "outputs/checkpoints").resolve()
    assert config.ddp is not None
    assert config.config_path == config_path.resolve()
    assert config.scenario_name == "demo"
    assert config.ddp.delta_z == pytest.approx(0.005)
    assert config.ddp.delta_pi == pytest.approx(0.0)
    assert config.ddp.max_policy_iterations == 20
    shutil.rmtree(tmp_path)


def test_validate_config_dict_rejects_half_explicit_od_pair() -> None:
    with pytest.raises(ValueError):
        validate_config_dict(
            {
                "run_name": "bad",
                "network_path": "network.xlsx",
                "od_path": "od.xlsx",
                "output_path": "out.json",
                "zeta": 1,
                "max_times": 1,
                "seed": 1,
                "origin_node": 1,
            }
        )


def test_load_network_table_reads_real_chengdu_file() -> None:
    table = load_network_table(PROJECT_ROOT.parent / "DDP" / "experiment" / "Chengdu-weekend-offpeak.xlsx")
    assert len(table.rows) == 5943
    assert table.rows[0].start_node == 1
    assert table.rows[0].end_node == 17
    assert table.rows[0].mean_cost == pytest.approx(85.42418324)


def test_load_network_table_reads_shared_siouxfalls_tntp_adapter() -> None:
    table = load_network_table(PROJECT_ROOT.parent / "CTD_R" / "data" / "TransportationNetworks" / "SiouxFalls" / "SiouxFalls_net.tntp")
    assert len(table.rows) == 76
    assert table.rows[0].start_node == 1
    assert table.rows[0].end_node == 2
    assert table.rows[0].mean_cost == pytest.approx(6.0)
    assert table.rows[0].std_cost == pytest.approx(0.6)
    assert table.rows[0].traversal_probability == pytest.approx(1.0)


def test_load_od_table_reads_real_chengdu_file() -> None:
    table = load_od_table(PROJECT_ROOT.parent / "DDP" / "experiment" / "Chengdu_OD_pair.xlsx")
    assert len(table.pairs) == 30
    assert table.pairs[0] == OdPair(origin_node=1, destination_node=81)


def test_load_od_table_reads_shared_yaml_od_list() -> None:
    table = load_od_table(PROJECT_ROOT.parent / "comparison" / "configs" / "od_lists" / "siouxfalls_shared_smoke_v1.yaml")
    assert len(table.pairs) == 2
    assert table.pairs[0] == OdPair(origin_node=1, destination_node=24)
    assert table.pairs[1] == OdPair(origin_node=2, destination_node=23)


def test_load_run_config_reads_shared_siouxfalls_adapter() -> None:
    config = load_run_config(PROJECT_ROOT / "configs/runs/siouxfalls_shared_smoke.yaml")
    assert config.scenario_name == "siouxfalls_shared_v1"
    assert config.network_path.name == "SiouxFalls_net.tntp"
    assert config.od_path.name == "siouxfalls_shared_smoke_v1.yaml"
    assert config.dataset_mode == "siouxfalls_shared_tntp_adapter"


def test_build_network_and_compute_let_on_toy_graph() -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 2.0, 0.0, 1.0),
            RawNetworkRow(1, 3, 3.0, 10.0, 0.0, 1.0),
        ],
        source_path=Path("toy.xlsx"),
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


def test_run_rollout_and_monte_carlo_on_deterministic_policy() -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 2.0, 0.0, 1.0),
        ],
        source_path=Path("toy.xlsx"),
    )
    network = build_network(raw_table)
    policy = DecisionListPolicy(ordered_actions={0: [1], 1: [2]})
    rng = np.random.default_rng(7)
    rollout = run_rollout(network, origin=0, destination=2, policy=policy, rng=rng)
    assert rollout.reached_destination is True
    assert rollout.total_cost == pytest.approx(3.0)
    summary = run_monte_carlo(network, origin=0, destination=2, policy=policy, zeta=1.0, max_times=3, seed=7)
    assert summary.let_cost == pytest.approx(3.0)
    assert summary.mean_cost == pytest.approx(3.0)
    assert summary.std_cost == pytest.approx(0.0)
    assert summary.competitive_ratio == pytest.approx(1.0)


def test_runner_writes_output_with_explicit_policy() -> None:
    tmp_path = _make_local_tmp_dir()
    raw_network = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 2.0, 0.0, 1.0),
        ],
        source_path=tmp_path / "network.xlsx",
    )
    od_table = RawOdTable(pairs=[OdPair(1, 3)], source_path=tmp_path / "od.xlsx")
    policy = DecisionListPolicy(ordered_actions={0: [1], 1: [2]})
    network_path = tmp_path / "network.xlsx"
    od_path = tmp_path / "od.xlsx"

    network_path.write_text("placeholder", encoding="utf-8")
    od_path.write_text("placeholder", encoding="utf-8")

    from ddp_r.app import runner as runner_module

    original_load_network_table = runner_module.load_network_table
    original_load_od_table = runner_module.load_od_table
    try:
        runner_module.load_network_table = lambda path: raw_network
        runner_module.load_od_table = lambda path: od_table
        config = RunConfig(
            run_name="phase1",
            network_path=network_path,
            od_path=od_path,
            output_path=tmp_path / "result.json",
            zeta=1.0,
            max_times=2,
            seed=7,
            od_pair_index=0,
        )
        result = run_single(config=config, policy=policy)
        assert result["competitive_ratio"] == pytest.approx(1.0)
        assert result["schema_version"] == "ddp_r.v1"
        assert result["algorithm"] == "DDP"
        assert result["mode"] == "single"
        payload = json.loads((tmp_path / "result.json").read_text(encoding="utf-8"))
        assert payload["schema_version"] == "ddp_r.v1"
        assert payload["algorithm"] == "DDP"
        assert payload["scenario"] == "phase1"
        assert payload["dataset_mode"] == "ddp_source_xlsx"
        assert payload["evaluation_contract"] == "policy_fit_plus_monte_carlo_evaluation"
        assert payload["time_contract"] == "setup_plus_offline_plus_online"
        assert payload["simulation_episodes"] == 2
        assert payload["origin"] == 1
        assert payload["destination"] == 3
        assert "ddp" in payload
        assert payload["timing"]["setup_time_s"] >= 0.0
        assert payload["timing"]["offline_time_s"] >= 0.0
        assert payload["timing"]["online_time_s"] >= 0.0
        assert payload["timing"]["total_time_s"] >= payload["timing"]["setup_time_s"]
        assert Path(payload["log_path"]).is_file()
        assert "planned_checkpoint_path" in payload
        single_log_text = Path(payload["log_path"]).read_text(encoding="utf-8")
        assert "run_start" in single_log_text
        assert "algorithm=DDP" in single_log_text
        assert "output_path=" in single_log_text
        assert "run_done" in single_log_text

        batch_result = run_batch(config=replace(config, od_limit=1), policy=policy)
        assert len(batch_result["records"]) == 1
        assert batch_result["schema_version"] == "ddp_r.v1"
        assert batch_result["algorithm"] == "DDP"
        assert batch_result["mode"] == "batch"
        assert batch_result["summary"]["record_count"] == 1
        assert batch_result["summary"]["schema_version"] == "ddp_r.v1"
        assert batch_result["summary"]["algorithm"] == "DDP"
        assert batch_result["dataset_mode"] == "ddp_source_xlsx"
        assert batch_result["evaluation_contract"] == "policy_fit_plus_monte_carlo_evaluation"
        assert batch_result["simulation_episodes"] == 2
        assert batch_result["records"][0]["schema_version"] == "ddp_r.v1"
        assert batch_result["records"][0]["algorithm"] == "DDP"
        assert batch_result["records"][0]["dataset_mode"] == "ddp_source_xlsx"
        assert batch_result["records"][0]["timing"]["setup_time_s"] == pytest.approx(0.0)
        assert batch_result["timing"]["setup_time_s"] >= 0.0
        assert batch_result["timing"]["total_time_s"] >= 0.0
        assert batch_result["records"][0]["timing"]["total_time_s"] >= 0.0
        assert (tmp_path / "result.csv").is_file()
        assert Path(batch_result["log_path"]).is_file()
        batch_log_text = Path(batch_result["log_path"]).read_text(encoding="utf-8")
        assert "pair_done" in batch_log_text
        assert "algorithm=DDP" in batch_log_text
    finally:
        runner_module.load_network_table = original_load_network_table
        runner_module.load_od_table = original_load_od_table
        shutil.rmtree(tmp_path)


def test_fit_policy_prefers_lower_mean_std_action_on_toy_graph() -> None:
    raw_table = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 5.0, 0.1, 1.0),
            RawNetworkRow(1, 3, 1.0, 4.0, 10.0, 1.0),
            RawNetworkRow(2, 4, 1.0, 0.1, 0.0, 1.0),
            RawNetworkRow(3, 4, 1.0, 0.1, 0.0, 1.0),
        ],
        source_path=Path("toy.xlsx"),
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
        source_path=Path("toy.xlsx"),
    )
    network = build_network(raw_table)
    policy = DecisionListPolicy(ordered_actions={0: [1], 1: [2], 2: []})
    evaluation = evaluate_policy(network=network, policy=policy, destination=2, zeta=1.0, delta_z=1e-8, max_value_iterations=50)
    assert evaluation.state_values_v[0] == pytest.approx(3.0)
    assert evaluation.state_values_v[1] == pytest.approx(2.0)


def test_runner_can_fit_policy_automatically() -> None:
    tmp_path = _make_local_tmp_dir()
    raw_network = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 2.0, 0.0, 1.0),
        ],
        source_path=tmp_path / "network.xlsx",
    )
    od_table = RawOdTable(pairs=[OdPair(1, 3)], source_path=tmp_path / "od.xlsx")
    network_path = tmp_path / "network.xlsx"
    od_path = tmp_path / "od.xlsx"
    network_path.write_text("placeholder", encoding="utf-8")
    od_path.write_text("placeholder", encoding="utf-8")

    from ddp_r.app import runner as runner_module

    original_load_network_table = runner_module.load_network_table
    original_load_od_table = runner_module.load_od_table
    try:
        runner_module.load_network_table = lambda path: raw_network
        runner_module.load_od_table = lambda path: od_table
        config = RunConfig(
            run_name="phase2",
            network_path=network_path,
            od_path=od_path,
            output_path=tmp_path / "auto.json",
            zeta=1.0,
            max_times=2,
            seed=7,
            od_pair_index=0,
        )
        result = run_single(config=config)
        assert result["competitive_ratio"] == pytest.approx(1.0)
        assert result["algorithm"] == "DDP"
        assert result["ddp_converged"] is True
        log_text = Path(result["log_path"]).read_text(encoding="utf-8")
        assert "ddp_fit_start" in log_text
        assert "ddp_policy_iteration" in log_text
        assert "ddp_fit_done" in log_text
    finally:
        runner_module.load_network_table = original_load_network_table
        runner_module.load_od_table = original_load_od_table
        shutil.rmtree(tmp_path)


def test_batch_runner_builds_summary_and_reuses_destination_policy_cache() -> None:
    tmp_path = _make_local_tmp_dir()
    raw_network = RawNetworkTable(
        rows=[
            RawNetworkRow(1, 2, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(2, 3, 1.0, 1.0, 0.0, 1.0),
            RawNetworkRow(4, 2, 1.0, 1.0, 0.0, 1.0),
        ],
        source_path=tmp_path / "network.xlsx",
    )
    od_table = RawOdTable(
        pairs=[
            OdPair(1, 3),
            OdPair(4, 3),
        ],
        source_path=tmp_path / "od.xlsx",
    )
    network_path = tmp_path / "network.xlsx"
    od_path = tmp_path / "od.xlsx"
    network_path.write_text("placeholder", encoding="utf-8")
    od_path.write_text("placeholder", encoding="utf-8")

    from ddp_r.app import runner as runner_module

    original_load_network_table = runner_module.load_network_table
    original_load_od_table = runner_module.load_od_table
    original_fit_policy = runner_module.fit_policy
    fit_calls: list[tuple[int, float]] = []
    try:
        runner_module.load_network_table = lambda path: raw_network
        runner_module.load_od_table = lambda path: od_table

        def tracked_fit_policy(*args, **kwargs):
            fit_calls.append((kwargs["destination"], kwargs["zeta"]))
            return original_fit_policy(*args, **kwargs)

        runner_module.fit_policy = tracked_fit_policy

        config = RunConfig(
            run_name="batch",
            network_path=network_path,
            od_path=od_path,
            output_path=tmp_path / "batch.json",
            output_csv_path=tmp_path / "batch.csv",
            zeta=1.0,
            max_times=2,
            seed=11,
            od_limit=2,
            seed_stride=3,
        )
        result = run_batch(config=config)
        assert len(result["records"]) == 2
        assert result["summary"]["algorithm"] == "DDP"
        assert result["records"][0]["effective_seed"] == 11
        assert result["records"][1]["effective_seed"] == 14
        assert result["summary"]["record_count"] == 2
        assert result["summary"]["mean_competitive_ratio"] >= 1.0
        assert result["summary"]["total_setup_time_s"] >= 0.0
        assert result["summary"]["mean_setup_time_s"] >= 0.0
        assert result["summary"]["total_time_s"] >= 0.0
        assert fit_calls == [(2, 1.0)]
        csv_text = (tmp_path / "batch.csv").read_text(encoding="utf-8")
        assert "effective_seed" in csv_text
        assert "competitive_ratio" in csv_text
    finally:
        runner_module.load_network_table = original_load_network_table
        runner_module.load_od_table = original_load_od_table
        runner_module.fit_policy = original_fit_policy
        shutil.rmtree(tmp_path)


def test_load_matrix_config_resolves_scenario_refs_and_preset() -> None:
    tmp_path = _make_local_tmp_dir()
    scenario_path = tmp_path / "scenarios" / "scenario_a.yaml"
    preset_path = tmp_path / "presets" / "matrix.yaml"
    config_path = tmp_path / "matrix.yaml"
    scenario_path.parent.mkdir(parents=True, exist_ok=True)
    preset_path.parent.mkdir(parents=True, exist_ok=True)
    scenario_path.write_text(
        "\n".join(
            [
                "name: scenario_a",
                "network_path: data/a.xlsx",
                "od_path: data/od.xlsx",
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
                "  delta_pi: 0.5",
                "  max_policy_iterations: 30",
            ]
        ),
        encoding="utf-8",
    )
    config_path.write_text(
        "\n".join(
            [
                "preset: presets/matrix.yaml",
                "matrix_name: demo",
                "output_root: outputs/demo",
                "zetas:",
                "  - 1.0",
                "  - 5.0",
                "max_times: 2",
                "seed: 9",
                "od_limit: 3",
                "seed_stride: 2",
                "scenarios:",
                "  - scenarios/scenario_a.yaml",
            ]
        ),
        encoding="utf-8",
    )
    matrix_config = load_matrix_config(config_path)
    assert matrix_config.matrix_name == "demo"
    assert matrix_config.output_root == (tmp_path / "outputs/demo").resolve()
    assert matrix_config.scenarios[0].network_path == (tmp_path / "data/a.xlsx").resolve()
    assert matrix_config.seed_stride == 2
    assert matrix_config.output.log_dir == (tmp_path / "outputs/demo/logs").resolve()
    assert matrix_config.ddp.delta_z == pytest.approx(0.005)
    assert matrix_config.ddp.max_policy_iterations == 30
    assert matrix_config.config_path == config_path.resolve()
    shutil.rmtree(tmp_path)


def test_run_experiment_matrix_writes_summary_files() -> None:
    tmp_path = _make_local_tmp_dir()
    from ddp_r.app import experiment as experiment_module

    original_run_batch = experiment_module.run_batch
    calls: list[str] = []
    try:
        scenario_a_path = tmp_path / "scenarios" / "a.yaml"
        scenario_b_path = tmp_path / "scenarios" / "b.yaml"
        preset_path = tmp_path / "presets" / "matrix.yaml"
        scenario_a_path.parent.mkdir(parents=True, exist_ok=True)
        preset_path.parent.mkdir(parents=True, exist_ok=True)
        scenario_a_path.write_text(
            "\n".join(
                [
                    "name: a",
                    "network_path: data/a.xlsx",
                    "od_path: data/od.xlsx",
                ]
            ),
            encoding="utf-8",
        )
        scenario_b_path.write_text(
            "\n".join(
                [
                    "name: b",
                    "network_path: data/b.xlsx",
                    "od_path: data/od.xlsx",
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
                    "mean_competitive_ratio": 1.25,
                    "std_competitive_ratio": 0.05,
                    "mean_let_cost": 10.0,
                    "mean_mean_cost": 11.0,
                    "mean_std_cost": 1.0,
                    "mean_policy_iterations": 4.0,
                    "mean_evaluation_iterations": 2.0,
                    "converged_count": 2,
                    "fully_reached_pairs": 2,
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
                    "  - 5.0",
                    "max_times: 2",
                    "seed: 9",
                    "od_limit: 3",
                    "seed_stride: 1",
                    "scenarios:",
                    "  - scenarios/a.yaml",
                    "  - scenarios/b.yaml",
                ]
            ),
            encoding="utf-8",
        )
        summary = run_experiment_matrix(config_path)
        assert len(summary["rows"]) == 4
        assert summary["schema_version"] == "ddp_r.v1"
        assert summary["algorithm"] == "DDP"
        assert summary["mode"] == "matrix"
        assert summary["rows"][0]["schema_version"] == "ddp_r.v1"
        assert summary["rows"][0]["algorithm"] == "DDP"
        assert len(calls) == 4
        output_root = (tmp_path / "outputs/demo_matrix").resolve()
        assert (output_root / "demo_matrix_summary.json").is_file()
        assert (output_root / "demo_matrix_summary.csv").is_file()
        assert (output_root / "demo_matrix_summary.md").is_file()
        assert Path(summary["log_path"]).is_file()
        markdown_text = (output_root / "demo_matrix_summary.md").read_text(encoding="utf-8")
        assert "| scenario | zeta | mean CR | std CR | converged | reached |" in markdown_text
        matrix_log_text = Path(summary["log_path"]).read_text(encoding="utf-8")
        assert "matrix_case_start" in matrix_log_text
        assert "matrix_case_done" in matrix_log_text
    finally:
        experiment_module.run_batch = original_run_batch
        shutil.rmtree(tmp_path)


def test_run_single_shared_siouxfalls_adapter_writes_contract() -> None:
    tmp_path = _make_local_tmp_dir()
    try:
        base_config = load_run_config(PROJECT_ROOT / "configs/runs/siouxfalls_shared_smoke.yaml")
        config = RunConfig(
            run_name=base_config.run_name,
            network_path=base_config.network_path,
            od_path=base_config.od_path,
            output_path=tmp_path / "siouxfalls_shared_smoke.json",
            zeta=base_config.zeta,
            max_times=2,
            seed=base_config.seed,
            od_pair_index=base_config.od_pair_index,
            origin_node=base_config.origin_node,
            destination_node=base_config.destination_node,
            od_limit=base_config.od_limit,
            seed_stride=base_config.seed_stride,
            output_csv_path=base_config.output_csv_path,
            output=base_config.output,
            ddp=base_config.ddp,
            config_path=base_config.config_path,
            scenario_name=base_config.scenario_name,
            dataset_mode=base_config.dataset_mode,
        )
        result = run_single(config)
        assert result["scenario"] == "siouxfalls_shared_v1"
        assert result["dataset_mode"] == "siouxfalls_shared_tntp_adapter"
        assert result["origin"] == 1
        assert result["destination"] == 24
        assert Path(result["network"]).name == "SiouxFalls_net.tntp"
        assert Path(result["od_path"]).name == "siouxfalls_shared_smoke_v1.yaml"
    finally:
        shutil.rmtree(tmp_path)
