from __future__ import annotations

from importlib.util import find_spec
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent
OPTIONAL_TEST_SUITES = {
    "GP3_R/tests": ("qpsolvers",),
    "SEGAC_R/tests": ("torch",),
}
BACKUP_PREFIXES = (
    "DDP_R_backup_",
    "FMA_R_backup_",
    "SEGAC_R_backup_",
)
IGNORED_PATH_PARTS = {
    ".pytest_cache",
    ".pytest_tmp",
    ".tmp_pytest",
    "__pycache__",
}


def _missing_modules(module_names: tuple[str, ...]) -> bool:
    return any(find_spec(module_name) is None for module_name in module_names)


def pytest_ignore_collect(collection_path, config) -> bool:  # type: ignore[override]
    path = Path(str(collection_path))
    try:
        relative_path = path.relative_to(REPO_ROOT)
    except ValueError:
        return False

    if any(part in IGNORED_PATH_PARTS for part in relative_path.parts):
        return True
    if any(part.startswith("tmp") for part in relative_path.parts):
        return True

    if relative_path.parts and any(relative_path.parts[0].startswith(prefix) for prefix in BACKUP_PREFIXES):
        return True

    for suite_root, required_modules in OPTIONAL_TEST_SUITES.items():
        suite_path = Path(suite_root)
        if relative_path == suite_path or suite_path in relative_path.parents:
            return _missing_modules(required_modules)

    return False
