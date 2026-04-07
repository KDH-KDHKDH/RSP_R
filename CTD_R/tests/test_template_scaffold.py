from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from ctd_r import __version__


def test_package_version_is_defined() -> None:
    assert __version__ == "0.2.0"


def test_template_docs_exist() -> None:
    expected_paths = [
        PROJECT_ROOT / "README.md",
        PROJECT_ROOT / "docs" / "README.md",
        PROJECT_ROOT / "docs" / "project_status.md",
        PROJECT_ROOT / "docs" / "review_standard.md",
        PROJECT_ROOT / "docs" / "result_audit.md",
        PROJECT_ROOT / "docs" / "result_schema.md",
        PROJECT_ROOT / "docs" / "runtime_plan.md",
        PROJECT_ROOT / "docs" / "runtime_review_standard.md",
        PROJECT_ROOT / "docs" / "legacy" / "phase3_metric_audit.md",
    ]
    for target_path in expected_paths:
        assert target_path.is_file(), f"missing doc: {target_path}"


def test_template_directories_exist() -> None:
    expected_dirs = [
        PROJECT_ROOT / "artifacts" / "official",
        PROJECT_ROOT / "artifacts" / "tuning",
        PROJECT_ROOT / "artifacts" / "logs",
        PROJECT_ROOT / "configs" / "scenarios",
        PROJECT_ROOT / "configs" / "presets",
        PROJECT_ROOT / "configs" / "runs",
        PROJECT_ROOT / "configs" / "legacy",
        PROJECT_ROOT / "scripts" / "legacy",
        PROJECT_ROOT / "src" / "ctd_r" / "algo",
        PROJECT_ROOT / "src" / "ctd_r" / "eval",
        PROJECT_ROOT / "src" / "ctd_r" / "app",
        PROJECT_ROOT / "src" / "ctd_r" / "legacy",
    ]
    for target_path in expected_dirs:
        assert target_path.is_dir(), f"missing directory: {target_path}"


def test_legacy_modules_are_archived_out_of_template_root() -> None:
    archived_module_paths = [
        PROJECT_ROOT / "src" / "ctd_r" / "config_support.py",
        PROJECT_ROOT / "src" / "ctd_r" / "graph_algorithms.py",
        PROJECT_ROOT / "src" / "ctd_r" / "graph_config.py",
        PROJECT_ROOT / "src" / "ctd_r" / "graph_env.py",
        PROJECT_ROOT / "src" / "ctd_r" / "runtime_execution.py",
        PROJECT_ROOT / "src" / "ctd_r" / "runtime_support.py",
        PROJECT_ROOT / "src" / "ctd_r" / "sioux_config.py",
        PROJECT_ROOT / "src" / "ctd_r" / "sioux_lambda_sweep_config.py",
        PROJECT_ROOT / "src" / "ctd_r" / "sioux_lambda_sweep_runner.py",
        PROJECT_ROOT / "src" / "ctd_r" / "sioux_runner.py",
        PROJECT_ROOT / "src" / "ctd_r" / "sioux_sweep_config.py",
        PROJECT_ROOT / "src" / "ctd_r" / "sioux_sweep_runner.py",
        PROJECT_ROOT / "src" / "ctd_r" / "tntp_io.py",
        PROJECT_ROOT / "src" / "ctd_r" / "toy_config.py",
        PROJECT_ROOT / "src" / "ctd_r" / "toy_network.py",
        PROJECT_ROOT / "src" / "ctd_r" / "toy_runner.py",
    ]
    for target_path in archived_module_paths:
        assert not target_path.exists(), f"legacy module leaked into template root: {target_path}"
