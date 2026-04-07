import os
import shutil
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import yaml

import run
import test as single_test


def _prepare_case_dir(case_name: str) -> Path:
    """Create a repo-local workspace for one smoke case.

    `tmp_path` is avoided here because the current Windows environment has
    permission issues during pytest's temp-dir cleanup. A normal project-local
    directory keeps the test behavior explicit and easy to inspect.
    """

    case_dir = ROOT_DIR / "tests" / "_artifacts" / case_name
    if case_dir.exists():
        shutil.rmtree(case_dir)
    case_dir.mkdir(parents=True, exist_ok=True)
    return case_dir


def _cleanup_case_dir(case_dir: Path) -> None:
    if case_dir.exists():
        shutil.rmtree(case_dir)


def _write_config(case_dir: Path, payload: dict) -> str:
    cfg_path = case_dir / "config.yaml"
    cfg_path.write_text(
        yaml.safe_dump(payload, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    return str(cfg_path)


def test_run_entrypoint_smoke():
    case_dir = _prepare_case_dir("run_entrypoint")
    try:
        cfg_path = _write_config(
            case_dir,
            {
                "seed": 0,
                "mode": "on-policy",
                "device": "cpu",
                "loss_type": "bce",
                "dataset": {"csv_name": "sioux_network", "max_steps": 20},
                "ods": {"train": [[1, 24]], "eval": [[24, 1]]},
                "budget": {"alpha": 1.05},
                "trainer": {"buffer_size": 8, "lr": 0.001, "with_critic": True},
                "warm_start": {
                    "enable": True,
                    "epochs": 1,
                    "num_train": 1,
                    "batch_size": 4,
                    "epsilon": 0.05,
                },
                "train": {
                    "epochs": 1,
                    "collect_batch_size": 4,
                    "update_batch_size": 4,
                    "offpolicy_updates_per_od": 1,
                    "onpolicy_updates_per_epoch": 1,
                },
                "eval": {"eval_test_per_epoch": 1, "num_eval": 1, "epi_size": 3},
                "early_stop": {"enable": False, "patience": 1, "min_delta": 0.0, "warmup_steps": 0},
                "output": {
                    "log_dir": str(case_dir / "logs"),
                    "ckpt_dir": str(case_dir / "checkpoints"),
                    "log_name_pattern": "run_{csv}_{mode}_{ts}.log",
                    "ckpt_name_pattern": "{csv}_{mode}.pt",
                },
            },
        )
        run.main(cfg_path)
        assert any((case_dir / "logs").iterdir())
        checkpoint_names = {path.name for path in (case_dir / "checkpoints").iterdir()}
        assert "sioux_network_on-policy.pt" in checkpoint_names
        assert "sioux_network_on-policy_best.pt" in checkpoint_names
    finally:
        _cleanup_case_dir(case_dir)


def test_single_entrypoint_smoke():
    case_dir = _prepare_case_dir("single_entrypoint")
    try:
        cfg_path = _write_config(
            case_dir,
            {
                "seed": 0,
                "mode": "off-policy",
                "device": "cpu",
                "loss_type": "bce",
                "dataset": {"csv_name": "sioux_network", "origin": 1, "destination": 24, "max_steps": 20},
                "ods": {"train": [[1, 24]], "eval": [[24, 1]]},
                "budget": {"alpha": 1.05},
                "trainer": {"buffer_size": 8, "lr": 0.001, "with_critic": True},
                "warm_start": {"num_train": 1, "batch_size": 4, "epsilon": 0.05},
                "train": {
                    "epochs": 1,
                    "collect_batch_size": 4,
                    "update_batch_size": 4,
                    "with_eval": True,
                    "int_eval": 1,
                },
                "eval_after_train": {"num_eval": 1, "epi_size": 3},
                "early_stop": {"enable": False, "patience": 1, "min_delta": 0.0, "warmup_steps": 0},
                "output": {
                    "log_dir": str(case_dir / "logs"),
                    "ckpt_dir": str(case_dir / "checkpoints"),
                    "log_name_pattern": "test_{csv}_{mode}_{ts}.log",
                    "ckpt_name_pattern": "{csv}_{mode}.pt",
                    "tee_stderr": True,
                },
            },
        )
        single_test.main(cfg_path)
        assert any((case_dir / "logs").iterdir())
        checkpoint_names = {path.name for path in (case_dir / "checkpoints").iterdir()}
        assert "sioux_network_off-policy.pt" in checkpoint_names
        assert "sioux_network_off-policy_best.pt" in checkpoint_names
    finally:
        _cleanup_case_dir(case_dir)
