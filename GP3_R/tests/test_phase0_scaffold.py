from dataclasses import replace
from pathlib import Path
import sys
import tempfile

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from gp3_r.app.config import OutputConfig, load_batch_run_config, load_matrix_run_config, load_scenario_config, load_single_run_config
from gp3_r.app.runner import run_batch, run_matrix
from gp3_r.paper_inventory import PAPER_INVENTORY


def _workspace_temp_dir() -> Path:
    base_dir = PROJECT_ROOT / "artifacts" / "tuning"
    base_dir.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(dir=str(base_dir)))


def test_phase0_docs_exist() -> None:
    expected_docs = [
        "README.md",
        "PLAN.md",
        "configs/README.md",
        "scripts/README.md",
        "outputs/README.md",
        "artifacts/README.md",
        "artifacts/official/README.md",
        "artifacts/tuning/README.md",
        "artifacts/checkpoints/README.md",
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
        "src/gp3_r/__init__.py",
        "src/gp3_r/paper_inventory.py",
        "src/gp3_r/algo/__init__.py",
        "src/gp3_r/algo/gp3.py",
        "src/gp3_r/eval/__init__.py",
        "src/gp3_r/eval/io.py",
        "src/gp3_r/eval/network.py",
        "src/gp3_r/eval/metrics.py",
        "src/gp3_r/app/__init__.py",
        "src/gp3_r/app/config.py",
        "src/gp3_r/app/runlog.py",
        "src/gp3_r/app/result_schema.py",
        "src/gp3_r/app/runner.py",
        "configs/legacy/scenarios/simple_parallel_smoke.yaml",
        "configs/legacy/scenarios/sioux_public_smoke.yaml",
        "configs/scenarios/siouxfalls_shared_v1.yaml",
        "configs/legacy/scenarios/chengdu_weekend_offpeak.yaml",
        "configs/legacy/scenarios/chengdu_weekend_peak.yaml",
        "configs/legacy/scenarios/chengdu_weekday_offpeak.yaml",
        "configs/legacy/scenarios/chengdu_weekday_peak.yaml",
        "configs/presets/gp3_default.yaml",
        "configs/legacy/runs/simple_smoke.yaml",
        "configs/legacy/runs/sioux_smoke.yaml",
        "configs/legacy/runs/sioux_batch_smoke.yaml",
        "configs/legacy/runs/siouxfalls_shared_smoke.yaml",
        "configs/runs/siouxfalls_shared_batch.yaml",
        "configs/legacy/runs/siouxfalls_shared_matrix.yaml",
        "configs/legacy/runs/chengdu_weekday_peak.yaml",
        "configs/legacy/runs/template_matrix_smoke.yaml",
        "configs/legacy/runs/simple_checkpoint_smoke.yaml",
        "tests/test_runlog.py",
    ]
    for relative_path in expected_paths:
        assert (PROJECT_ROOT / relative_path).is_file(), relative_path


def test_loaders_parse_expected_defaults() -> None:
    single_config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/simple_smoke.yaml")
    assert single_config.mode == "single"
    assert single_config.dataset_kind == "simple_parallel"
    assert single_config.output_path.name == "simple_smoke.json"
    assert single_config.source.entrypoints["matlab"] == "main_simple_network.m"
    assert single_config.output.event_name_pattern.endswith(".jsonl")
    assert single_config.runtime.checkpoint.enabled is False

    batch_config = load_batch_run_config(PROJECT_ROOT / "configs/legacy/runs/sioux_batch_smoke.yaml")
    assert batch_config.mode == "batch"
    assert len(batch_config.od_pairs) == 2
    assert batch_config.dataset_kind == "gp3_source_dataset"
    assert batch_config.source.map_id == 0
    assert batch_config.source.dataset_name == "SiouxFalls"

    shared_single = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/siouxfalls_shared_smoke.yaml")
    assert shared_single.scenario_name == "siouxfalls_shared_v1"
    assert shared_single.destination == 24
    assert shared_single.dataset_kind == "root_siouxfalls_canonical_edges"
    assert shared_single.od_mode == "single"
    assert shared_single.train_ods_ref == "shared_train_10"
    assert shared_single.eval_ods_ref == "shared_eval_10"
    assert shared_single.benchmark is not None
    assert shared_single.benchmark.metric_name == "empirical_mean_std_objective"

    shared_batch = load_batch_run_config(PROJECT_ROOT / "configs/runs/siouxfalls_shared_batch.yaml")
    assert len(shared_batch.od_pairs) == 10
    assert sorted(shared_batch.od_pairs) == [(11, 22), (12, 22), (13, 22), (14, 22), (15, 22), (16, 22), (17, 22), (18, 22), (19, 22), (20, 22)]
    assert shared_batch.od_mode == "multi"
    assert shared_batch.benchmark is not None

    shared_matrix = load_matrix_run_config(PROJECT_ROOT / "configs/legacy/runs/siouxfalls_shared_matrix.yaml")
    assert len(shared_matrix.scenario_paths) == 1
    assert shared_matrix.benchmark is not None

    matrix_config = load_matrix_run_config(PROJECT_ROOT / "configs/legacy/runs/template_matrix_smoke.yaml")
    assert matrix_config.mode == "matrix"
    assert len(matrix_config.scenario_paths) == 2
    assert matrix_config.zetas == (1.0,)

    chengdu_scenario = load_scenario_config(PROJECT_ROOT / "configs/legacy/scenarios/chengdu_weekday_peak.yaml")
    assert chengdu_scenario.source.entrypoints["python"] == "func.py::Map.generate_real_map(map_id=7)"
    assert chengdu_scenario.source.map_id == 7
    assert chengdu_scenario.dataset_options["dataset_name"] == "Weekday_Peak"
    assert chengdu_scenario.dataset_kind == "root_chengdu_canonical_edges"


def test_runner_mode_validation_fails_loudly() -> None:
    temp_dir = _workspace_temp_dir()
    single_config = load_single_run_config(PROJECT_ROOT / "configs/legacy/runs/simple_smoke.yaml")
    batch_output = OutputConfig(
        log_dir=PROJECT_ROOT / "artifacts" / "logs",
        event_log_dir=PROJECT_ROOT / "artifacts" / "logs",
        ckpt_dir=PROJECT_ROOT / "artifacts" / "checkpoints" / "phase0",
        log_name_pattern="{name_token}_{mode}_{ts}.log",
        event_name_pattern="{name_token}_{mode}_{ts}.jsonl",
        ckpt_name_pattern="{name_token}_{mode}_{ts}_iter_{iteration}_{tag}.ckpt.json",
    )
    batch_like = replace(
        load_batch_run_config(PROJECT_ROOT / "configs/legacy/runs/sioux_batch_smoke.yaml"),
        output_path=temp_dir / "batch.json",
        output=batch_output,
    )
    with pytest.raises(ValueError):
        run_batch(PROJECT_ROOT / "configs/legacy/runs/simple_smoke.yaml")
    with pytest.raises(ValueError):
        run_matrix(PROJECT_ROOT / "configs/legacy/runs/simple_smoke.yaml")
    assert single_config.solver_backend == "cuosqp"
    assert batch_like.output_path.name == "batch.json"


def test_paper_inventory_freezes_current_boundary() -> None:
    assert PAPER_INVENTORY["baseline_repo"] == "GP3"
    assert PAPER_INVENTORY["replication_repo"] == "GP3_R"
    assert PAPER_INVENTORY["current_rating"] == "Partial Reproduction"
    assert PAPER_INVENTORY["source_alignment"]["chengdu_runtime"] == "approximate_diagonal_covariance_runtime"
    assert "src/gp3_r/app/result_schema.py" in PAPER_INVENTORY["replication_modules"]
