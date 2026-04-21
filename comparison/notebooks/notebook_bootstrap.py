from __future__ import annotations

import os
import sys
from pathlib import Path


NOTEBOOK_DIR = Path(__file__).resolve().parent
REPO_ROOT = NOTEBOOK_DIR.parents[1]


def ensure_repo_import_path() -> Path:
    env_root = os.environ.get("RSP_REPO_ROOT")
    if env_root:
        candidate = Path(env_root).expanduser().resolve()
        if _is_repo_root(candidate):
            _prepend_sys_path(candidate)
            return candidate

    if _is_repo_root(REPO_ROOT):
        _prepend_sys_path(REPO_ROOT)
        return REPO_ROOT

    raise RuntimeError(
        "Could not locate repository root for comparison notebook. "
        "Checked RSP_REPO_ROOT and the path derived from notebook_bootstrap.py."
    )


def _is_repo_root(path: Path) -> bool:
    return (path / "pyproject.toml").is_file() and (path / "comparison").is_dir()


def _prepend_sys_path(path: Path) -> None:
    resolved = str(path.resolve())
    if resolved not in sys.path:
        sys.path.insert(0, resolved)
