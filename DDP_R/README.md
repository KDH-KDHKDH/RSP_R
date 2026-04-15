# DDP_R

`DDP_R` is the Python replication and audit workspace for the paper *Dual Dynamic Programming for the Mean Standard Deviation Canadian Traveller Problem*.

## Current Boundary

- Implement only the main `DDP` algorithm.
- Treat [`../DDP`](../DDP) as the original MATLAB audit asset and Chengdu source-lineage asset.
- Treat the current repository-level routing comparison as the full public path of `DDP policy fit + Monte Carlo evaluation`.
- Do not describe the current stage as a full paper reproduction.

## Current Status

- Current rating: `Partial Reproduction`
- Formal entrypoints: top-level `batch` only; `single / matrix / Chengdu` live under `configs/legacy/`
- Comparison status: admitted on the default repository-level shared `siouxfalls_shared_v1` surface through one project-side shared batch benchmark report
- Current Chengdu comparison contract:
  - `dataset_mode = root_chengdu_canonical_edges`
  - `evaluation_contract = mean_std_ctp_policy_fit_plus_monte_carlo_evaluation`
  - `time_contract = setup_plus_offline_policy_fit_plus_online_monte_carlo`
- Current shared SiouxFalls contract:
  - `scenario = siouxfalls_shared_v1`
  - `dataset_mode = root_siouxfalls_canonical_edges`
  - `task_family = CTP`
  - public primary metric keeps `empirical_mean_std_objective`
  - public benchmark row keeps `competitive_ratio` as the only project-specific public metric
  - `ddp_mean_policy_iterations` stays only in `native_metrics` for audit

## Environment

```bash
uv sync --python 3.12 --group dev
uv run python -V
```

## Formal Entrypoints

```bash
uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/siouxfalls_shared_batch.yaml
uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/anaheim_shared_50x50_batch.yaml
```

The formal shared comparison entry is `sioux_shared_benchmark_batch`, which now runs the maintained merged `shared_train_10 + shared_eval_10` OD surface on the DDP batch path for a total of `20` ODs, writes one project-side benchmark report, and keeps the DDP `Mean-Std CTP` contract.
The maintained Anaheim batch path now likewise merges `shared_train_50 + shared_eval_50` for a total of `100` ODs.
Its formal primary metric is `empirical_mean_std_objective`, computed per OD from successful rollout `mean + zeta * std` and then averaged equally across the shared OD set.
`competitive_ratio` remains public as the single DDP-specific companion metric.
Failure trajectories are now decoupled from the formal cost metric: `failure_rate` plus penalized-failure audit statistics stay in audit fields, while the public `empirical_mean/std/objective` fields only aggregate successful trajectories.
The pooled all-rollout diagnostic is retained only in `native_metrics`; it is an audit field, not a formal primary metric.

Legacy runs:

```bash
uv run python DDP_R/scripts/run_single.py DDP_R/configs/legacy/runs/chengdu_smoke.yaml
uv run python DDP_R/scripts/run_single.py DDP_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python DDP_R/scripts/run_batch.py DDP_R/configs/legacy/runs/chengdu_batch.yaml
uv run python DDP_R/scripts/run_matrix.py DDP_R/configs/legacy/runs/chengdu_matrix.yaml
uv run python DDP_R/scripts/run_single.py DDP_R/configs/legacy/runs/siouxfalls_shared_smoke.yaml
uv run python DDP_R/scripts/run_matrix.py DDP_R/configs/legacy/runs/siouxfalls_shared_matrix.yaml
uv run python DDP_R/scripts/run_single.py DDP_R/configs/legacy/runs/chengdu_compare_zeta_1.yaml
uv run python DDP_R/scripts/run_single.py DDP_R/configs/legacy/runs/chengdu_compare_zeta_5.yaml
uv run python DDP_R/scripts/run_single.py DDP_R/configs/legacy/runs/chengdu_compare_zeta_10.yaml
```

## Data And Outputs

- Chengdu configs are now retained under `configs/legacy/` rather than the top-level maintained formal surface.
- Retained Chengdu source lineage still comes from [`../DDP/experiment`](../DDP/experiment).
- Shared formal `SiouxFalls` runs read [`../data/datasets/siouxfalls/edges.csv`](../data/datasets/siouxfalls/edges.csv) and [`../data/datasets/siouxfalls/odlists.yaml`](../data/datasets/siouxfalls/odlists.yaml).
- Formal benchmark outputs go to `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- Each maintained shared benchmark run writes `result.json`, `benchmark_report.json`, and `logs/`.
- Comparison and tuning outputs go to `artifacts/tuning/`.
- Runtime logs go to `artifacts/logs/`.
- `outputs/` remains a legacy snapshot directory.
- `chengdu` is now a root canonical four-scenario family for maintained DDP public paths.

## Read Next

- [`scripts/run_single.py`](scripts/run_single.py)
- [`src/ddp_r/app/config.py`](src/ddp_r/app/config.py)
- [`src/ddp_r/app/runner.py`](src/ddp_r/app/runner.py)
- [`src/ddp_r/algo/ddp.py`](src/ddp_r/algo/ddp.py)
- [`configs/README.md`](configs/README.md)
- [`scripts/README.md`](scripts/README.md)

## Tests

```bash
uv run python -m pytest -q DDP_R/tests/test_phase1_skeleton.py
uv run python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
uv run python -m pytest -q test_replication_layout.py
```
