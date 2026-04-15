# GP3_R

`GP3_R` is the Python reproduction workspace for the paper *GP3: Gaussian Process Path Planning for Reliable Shortest Path in Transportation Networks*.

## Current Boundary

- Implement only the `GP3` main algorithm.
- Treat [`../GP3`](../GP3) as the source-repo audit asset.
- Keep the maintained public paths auditable and reproducible.
- Treat current Chengdu runs as an approximate public benchmark over root canonical Chengdu scenario tables rather than the original private full-covariance setting.

## Current Status

- Current rating: `Partial Reproduction`
- Formal entrypoints: top-level `batch` only; `single / matrix / Chengdu` live under `configs/legacy/`
- Comparison status: admitted on the default repository-level shared `siouxfalls_shared_v1` surface through one project-side shared batch benchmark report
- Current Chengdu comparison contract:
  - `dataset_mode = root_chengdu_canonical_edges`
  - `covariance_mode = diagonal_from_edge_cost_var`
  - `evaluation_contract = single_stage_solve_plus_gaussian_path_rollout_eval`
  - `time_contract = offline_solve_plus_online_gaussian_rollout_eval`
- Current shared SiouxFalls contract:
  - `scenario = siouxfalls_shared_v1`
  - `dataset_mode = root_siouxfalls_canonical_edges`
  - `task_family = Mean-Std`
  - public primary metric keeps `empirical_mean_std_objective`
  - public benchmark rows keep `mean_std_objective_source`
  - public benchmark rows keep `max_relative_gap` as the single public project-specific metric

## Environment

```bash
uv sync --python 3.12 --group dev
uv run python -V
```

Maintained presets now default to `solver_backend = cuosqp` so `GP3_R` can use the OSQP CUDA backend for QP solve acceleration.
This is not a training path.
If the CUDA backend is unavailable, `GP3_R` falls back to builtin OSQP and records the requested/resolved backend and device fields in both `result.json` and `benchmark_report.json`.

## Formal Entrypoints

```bash
uv run python GP3_R/scripts/run_batch.py GP3_R/configs/runs/siouxfalls_shared_batch.yaml
uv run python GP3_R/scripts/run_batch.py GP3_R/configs/runs/anaheim_shared_50x50_batch.yaml
```

Legacy entrypoints:

```bash
uv run python GP3_R/scripts/run_single.py GP3_R/configs/legacy/runs/simple_smoke.yaml
uv run python GP3_R/scripts/run_single.py GP3_R/configs/legacy/runs/sioux_smoke.yaml
uv run python GP3_R/scripts/run_batch.py GP3_R/configs/legacy/runs/sioux_batch_smoke.yaml
uv run python GP3_R/scripts/run_matrix.py GP3_R/configs/legacy/runs/template_matrix_smoke.yaml
uv run python GP3_R/scripts/run_single.py GP3_R/configs/legacy/runs/siouxfalls_shared_smoke.yaml
uv run python GP3_R/scripts/run_matrix.py GP3_R/configs/legacy/runs/siouxfalls_shared_matrix.yaml
uv run python GP3_R/scripts/run_single.py GP3_R/configs/legacy/runs/chengdu_weekday_peak.yaml
uv run python GP3_R/scripts/run_single.py GP3_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python GP3_R/scripts/run_single.py GP3_R/configs/legacy/runs/chengdu_compare_zeta_1.yaml
uv run python GP3_R/scripts/run_single.py GP3_R/configs/legacy/runs/chengdu_compare_zeta_5.yaml
uv run python GP3_R/scripts/run_single.py GP3_R/configs/legacy/runs/chengdu_compare_zeta_10.yaml
```

The maintained shared sample path is the `siouxfalls_shared_*` family. It now reads repository-root canonical `SiouxFalls` edges and shared OD definitions, writes project-side benchmark reports under `artifacts/official/benchmarks/siouxfalls_shared_v1/`, and keeps `empirical_mean_std_objective` as the public primary metric.
The maintained `SiouxFalls` batch path now directly merges `shared_train_10 + shared_eval_10` into a `20`-OD public contract, and the maintained Anaheim batch path now directly merges `shared_train_50 + shared_eval_50` into a `100`-OD public contract.
`GP3_R` stays a planning-style `a_priori_path` method, so its shared public row must be read differently from `CTD_R`: both are `Mean-Std`, but `GP3_R` is a planner while `CTD_R` is sample-based policy learning.
The shared batch row keeps `max_relative_gap` as the single public companion metric; pooled all-rollout diagnostics should stay in `native_metrics` as audit fields rather than public primary fields.
Maintained `SiouxFalls / Anaheim` formal runs and the retained legacy `Chengdu` runs now also expose `solver_backend`, `solver_backend_resolved`, `requested_device`, and `resolved_device` so comparison can distinguish a CUDA solve from a builtin OSQP fallback.

## Data And Outputs

- Public source-aligned assets come from [`../GP3`](../GP3).
- Legacy Chengdu supplementary runs now read canonical root scenario tables from [`../data/datasets/chengdu/`](../data/datasets/chengdu/).
- `GP3/chengdu_mapA.mat` remains a retained structure-alignment reference for the approximate public Chengdu path.
- `chengdu_weekday_peak_single_slot_official` remains the retained supplementary single-slot benchmark path under `artifacts/official/benchmarks/chengdu_weekday_peak_single_slot_v1/`.
- Shared formal Sioux path reads [`../data/datasets/siouxfalls/edges.csv`](../data/datasets/siouxfalls/edges.csv) and [`../data/datasets/siouxfalls/odlists.yaml`](../data/datasets/siouxfalls/odlists.yaml).
- Formal shared benchmark outputs go to `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- Comparison and tuning outputs go to `artifacts/tuning/`.
- Runtime logs go to `artifacts/logs/`.
- `outputs/` is a legacy compatibility directory only.

## Read Next

- [`scripts/run_single.py`](scripts/run_single.py)
- [`src/gp3_r/app/config.py`](src/gp3_r/app/config.py)
- [`src/gp3_r/app/runner.py`](src/gp3_r/app/runner.py)
- [`src/gp3_r/algo/gp3.py`](src/gp3_r/algo/gp3.py)
- [`configs/README.md`](configs/README.md)
- [`scripts/README.md`](scripts/README.md)

## Tests

```bash
uv run python -m pytest -q GP3_R/tests
uv run python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
uv run python -m pytest -q test_replication_layout.py
```
