from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
for path in [SRC_ROOT, PROJECT_ROOT]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))


def test_template_directories_exist() -> None:
    expected_dirs = [
        "docs",
        "configs/scenarios",
        "configs/presets",
        "configs/runs",
        "artifacts/official",
        "artifacts/tuning",
        "artifacts/logs",
        "scripts",
        "src/segac_r/algo",
        "src/segac_r/eval",
        "src/segac_r/app",
    ]
    for relative_path in expected_dirs:
        assert (PROJECT_ROOT / relative_path).is_dir(), relative_path


def test_template_files_exist() -> None:
    expected_files = [
        "pyproject.toml",
        "README.md",
        "configs/README.md",
        "configs/scenarios/sioux_single_smoke.yaml",
        "configs/presets/segac_single_smoke.yaml",
        "configs/runs/sioux_single_smoke.yaml",
        "configs/scenarios/sioux_batch_smoke.yaml",
        "configs/presets/segac_batch_smoke.yaml",
        "configs/runs/sioux_batch_smoke.yaml",
        "configs/runs/template_matrix_smoke.yaml",
        "scripts/README.md",
        "scripts/run_single.py",
        "scripts/run_batch.py",
        "scripts/run_matrix.py",
        "docs/README.md",
        "docs/project_status.md",
        "docs/review_standard.md",
        "docs/result_schema.md",
        "docs/result_audit.md",
        "src/segac_r/paper_inventory.py",
        "src/segac_r/app/config.py",
        "src/segac_r/app/runner.py",
        "src/segac_r/app/experiment.py",
    ]
    for relative_path in expected_files:
        assert (PROJECT_ROOT / relative_path).is_file(), relative_path
