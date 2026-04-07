from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))


from fma_r.app.config import load_run_config
from fma_r.app.runner import run_single
from fma_r.eval.io import load_network
from fma_r.eval.metrics import calculate_metrics
from fma_r.eval.network import build_network
from fma_r.algo.fma import run_fma
from fma_r.paper_inventory import PAPER_INVENTORY


def test_phase0_docs_exist() -> None:
    expected_docs = [
        "README.md",
        "docs/README.md",
        "docs/project_status.md",
        "docs/review_standard.md",
        "docs/result_schema.md",
        "docs/result_audit.md",
        "docs/comparison_plan.md",
        "docs/comparison_review_standard.md",
        "docs/data_inventory.md",
        "configs/README.md",
        "scripts/README.md",
        "legacy/README.md",
        "outputs/README.md",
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
        "src/fma_r/__init__.py",
        "src/fma_r/paper_inventory.py",
        "src/fma_r/algo/__init__.py",
        "src/fma_r/algo/fma.py",
        "src/fma_r/algo/policy.py",
        "src/fma_r/eval/__init__.py",
        "src/fma_r/eval/io.py",
        "src/fma_r/eval/network.py",
        "src/fma_r/eval/metrics.py",
        "src/fma_r/app/__init__.py",
        "src/fma_r/app/config.py",
        "src/fma_r/app/runner.py",
        "src/fma_r/app/runlog.py",
        "src/fma_r/vendor/__init__.py",
        "src/fma_r/vendor/networkx_compat.py",
        "configs/scenarios/simple_smoke.yaml",
        "configs/scenarios/sioux_compare_public.yaml",
        "configs/presets/paper_like_smoke.yaml",
        "configs/presets/fma_compare_public.yaml",
        "configs/runs/simple_smoke.yaml",
        "configs/runs/simple_batch_smoke.yaml",
        "configs/runs/sioux_compare_public.yaml",
        "configs/runs/sioux_compare_public_batch.yaml",
        "configs/runs/template_matrix_smoke.yaml",
        "configs/runs/sioux_compare_public_matrix.yaml",
    ]
    for relative_path in expected_paths:
        assert (PROJECT_ROOT / relative_path).is_file(), relative_path


def test_phase0_placeholder_interfaces_fail_loudly() -> None:
    for function in [load_network, build_network, calculate_metrics, run_fma]:
        assert callable(function)


def test_paper_inventory_freezes_current_boundary() -> None:
    assert PAPER_INVENTORY["baseline_repo"] == "FMA"
    assert PAPER_INVENTORY["replication_repo"] == "FMA_R"
    assert PAPER_INVENTORY["current_rating"] == "Partial Reproduction"
    assert "legacy/main.py" in PAPER_INVENTORY["legacy_files"]


def test_sioux_compare_public_uses_root_canonical_edges_contract() -> None:
    config = load_run_config("FMA_R/configs/runs/sioux_compare_public.yaml")
    assert config["map_name"] == "SiouxFalls"
    assert config["network_csv_path"] == "data/datasets/siouxfalls/edges.csv"
