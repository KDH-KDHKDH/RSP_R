# UV Environment

## Purpose

This repository now uses one root-level `uv` environment instead of the legacy machine-local `conda` workflow.
The root `pyproject.toml` manages the shared dependency superset for all seven maintained `*_R` projects.

## Python Version

- `.python-version` pins the repository to `Python 3.12`.
- The current host reports `Python 3.12.3`.
- Benchmark rows and comparison tracks now use the stable environment label `uv-py312`.

## Setup

From the repository root:

```bash
uv python install 3.12
uv sync --python 3.12 --group dev
uv run python -V
```

The maintained path is:

1. create or refresh `.venv/` through `uv sync --python 3.12 --group dev`
2. run every project or test through `uv run ...`
3. update the root `pyproject.toml` and `uv.lock` whenever repository-wide dependencies change

This root environment is intentionally a shared runtime manager, not a full multi-package workspace install.
The current project scripts still remain the formal entrypoints and continue to manage their own `src/` import path resolution.

## Formal Commands

Repository-level validation:

```bash
uv run python -m pytest -q test_replication_layout.py
uv run python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
uv run python comparison/scripts/run_all_tracks.py
```

Typical project execution:

```bash
uv run python DDP_R/scripts/run_single.py DDP_R/configs/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python GP3_R/scripts/run_batch.py GP3_R/configs/runs/siouxfalls_shared_batch.yaml
uv run python SEGAC_R/scripts/run_single.py SEGAC_R/configs/runs/chengdu_weekday_peak_single_slot_tuned_official.yaml
```

## Scope Notes

- `requirements.txt` files remain as legacy or project-local references only; the maintained repository path now flows through root `uv`.
- `comparison/` stays read-only and never executes child project runners on its own.
- If a future project adds new runtime dependencies, add them to the root `pyproject.toml` first and then refresh the lockfile.
