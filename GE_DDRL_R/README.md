# GE_DDRL_R

`GE_DDRL_R` is the maintained replication workspace for the paper *GE-DDRL: Graph Embedding and Deep Distributional Reinforcement Learning for Reliable Shortest Path: A Universal and Scale Free Solution*.

## Current Boundary

- Treat [`../GE_DDRL`](../GE_DDRL) as the upstream reference snapshot.
- Treat this workspace, not the upstream layout, as the maintained runtime surface.
- Treat `training_core` as the only maintained formal backend.
- Do not claim full paper-level parity.

## Current Status

- Current rating: `Partially Implemented`
- Public entrypoints: `single / batch / matrix`
- Maintained dataset path: repository-root [`../data/datasets/siouxfalls/edges.csv`](../data/datasets/siouxfalls/edges.csv)
- Maintained benchmark role: `sioux_shared_benchmark_batch`
- Public comparison admission: included in the default repository `siouxfalls_shared_v1` surface
- Latest maintained tuned five-OD shared batch anchor result: `empirical_sota_at_T = 0.74375`
- Upstream reference pin: `GE_DDRL` commit `c3812692bf1535a12307fe53a1972c9dbdbeb711`

## Environment

```bash
uv sync --python 3.12 --group dev
uv run python -V
```

The maintained formal path requires `torch` and `gensim`.

## Public Entrypoints

```bash
uv run python GE_DDRL_R/scripts/run_single.py GE_DDRL_R/configs/runs/sioux_shared_smoke.yaml
uv run python GE_DDRL_R/scripts/run_single.py GE_DDRL_R/configs/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python GE_DDRL_R/scripts/run_matrix.py GE_DDRL_R/configs/runs/sioux_shared_benchmark_matrix.yaml
```

## Data And Outputs

- Upstream snapshot lives in `GE_DDRL/` and remains audit-only.
- Maintained runs read the repository-root canonical `SiouxFalls` edge table directly.
- The maintained Chengdu public single-slot path reads the repository-root canonical `Chengdu` weekday-peak edge table directly.
- The maintained public surface is tagged `task_family = Universal`.
- The current shared-benchmark anchor metric is `empirical_sota_at_T` under the shared `rsp_parameter` budget.
- The project also exposes supplementary public fields `empirical_mean`, `empirical_std`, `empirical_t_alpha`, and one public project-specific field `distribution_train_loss` for later paper tables.
- The shared comparison surface now treats `GE_DDRL_R` as part of the shared on-time view without changing its primary `Universal` task-family semantics.
- Each formal run writes `result.json`, `benchmark_report.json`, and `logs/`.
- Formal outputs go to `artifacts/official/`.
- Tuning outputs go to `artifacts/tuning/`.
- Runtime logs go to `artifacts/logs/`.

## Read Next

- [`PLAN.md`](PLAN.md)
- [`src/ge_ddrl_r/app/config.py`](src/ge_ddrl_r/app/config.py)
- [`src/ge_ddrl_r/app/runner.py`](src/ge_ddrl_r/app/runner.py)
- [`src/ge_ddrl_r/algo/training_core.py`](src/ge_ddrl_r/algo/training_core.py)
- [`configs/README.md`](configs/README.md)
- [`scripts/README.md`](scripts/README.md)

## Tests

```bash
uv run python -m pytest -q GE_DDRL_R/tests/test_phase0_scaffold.py
uv run python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
uv run python -m pytest -q test_replication_layout.py
```
