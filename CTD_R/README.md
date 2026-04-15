# CTD_R

`CTD_R` is the maintained CTD sample project. The formal path now keeps shared root-dataset workflows on `SiouxFalls`, `Chengdu`, and `Anaheim`, with YAML-first layered configs and a torch-backed training core.

## Core Idea

`CTD_R` learns routing policies with the paper's `CMC / CTD / CTD(lambda)` family on one shared benchmark contract. The project keeps the original algorithm distinction, but formal execution, dataset loading, and benchmark reporting are simplified to one repository-level data source and one result contract.

## Dataset

- Formal runs read [`data/datasets/siouxfalls/edges.csv`](../data/datasets/siouxfalls/edges.csv), [`data/datasets/siouxfalls/demand.csv`](../data/datasets/siouxfalls/demand.csv), and [`data/datasets/siouxfalls/odlists.yaml`](../data/datasets/siouxfalls/odlists.yaml).
- The maintained public Chengdu single-slot path reads [`data/datasets/chengdu/weekday_peak/edges.csv`](../data/datasets/chengdu/weekday_peak/edges.csv), [`data/datasets/chengdu/weekday_peak/demand.csv`](../data/datasets/chengdu/weekday_peak/demand.csv), and [`data/datasets/chengdu/weekday_peak/odlists.yaml`](../data/datasets/chengdu/weekday_peak/odlists.yaml).
- On the maintained shared path, edge uncertainty is read directly from canonical `cost_std` or `cost_var` in [`data/datasets/siouxfalls/edges.csv`](../data/datasets/siouxfalls/edges.csv).
- `nu + seed` sigma generation is now retained only for legacy TNTP-style inputs and is no longer part of the maintained shared `SiouxFalls` path.
- `od_mode: single` reads the first OD from the referenced shared list.
- `od_mode: multi` reads the full referenced shared list.
- The maintained default single sample is `1 -> 24`.

## Data Flow

1. [`scripts/run_single.py`](scripts/run_single.py), [`scripts/run_batch.py`](scripts/run_batch.py), and [`scripts/run_matrix.py`](scripts/run_matrix.py) load layered YAML from `configs/runs/`, while legacy JSON remains readable as a transitional compatibility path.
2. [`src/ctd_r/app/config.py`](src/ctd_r/app/config.py) resolves the shared OD contract and runtime paths.
3. [`src/ctd_r/app/runner.py`](src/ctd_r/app/runner.py) loads the shared root dataset, reads canonical edge variance, resolves training versus evaluation devices, runs the CTD algorithms, and standardizes timing and metrics.
4. [`src/ctd_r/app/experiment.py`](src/ctd_r/app/experiment.py) aggregates batch and matrix runs.

## Formal Entrypoints

```bash
uv run python CTD_R/scripts/run_batch.py CTD_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python CTD_R/scripts/run_batch.py CTD_R/configs/runs/anaheim_shared_50x50_batch.yaml
```

Legacy entrypoints:

```bash
uv run python CTD_R/scripts/run_single.py CTD_R/configs/legacy/runs/sioux_smoke.yaml
uv run python CTD_R/scripts/run_single.py CTD_R/configs/legacy/runs/anaheim_smoke.yaml
uv run python CTD_R/scripts/run_single.py CTD_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python CTD_R/scripts/run_batch.py CTD_R/configs/legacy/runs/sioux_zeta_scan_smoke.json
uv run python CTD_R/scripts/run_matrix.py CTD_R/configs/legacy/runs/sioux_shared_benchmark_matrix.yaml
```

The formal shared comparison entry is `sioux_shared_benchmark_batch`, which now aggregates the maintained merged `shared_train_10 + shared_eval_10` surface into one project-side batch benchmark report over `20` ODs.
The maintained Anaheim batch path now likewise aggregates the merged `shared_train_50 + shared_eval_50` surface over `100` ODs.
This batch path is not a joint multi-OD learner; it reruns the maintained CTD single-run core over each shared OD pair and then writes one aggregate public benchmark row.
For the maintained Anaheim large-graph path, the training core now seeds edge values with destination-aware shortest-path cost-to-go heuristics, keeps node-conditioned dead-end penalties, and applies a decaying exploration schedule plus Q-value lower bounds, so large destination clusters no longer collapse into wide zero-success path drift from all-zero optimistic initialization.
The formal public primary metric on this path is `empirical_mean_std_objective = empirical_mean + zeta * empirical_std` computed per OD from post-train policy rollouts and then averaged equally across the shared OD set.
`empirical_sota_at_T` remains available as a supplementary cross-project success-rate field, but it is not the `Mean-Std` primary metric on the maintained shared surface.

## Outputs

- Formal benchmark outputs go to `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- Each formal run writes `result.json`, `benchmark_report.json`, and `logs/`.
- Tuning outputs go to `artifacts/tuning/`.
- Public benchmark rows keep `setup_time_s`, `offline_time_s`, `online_time_s`, `train_time_s`, `decision_time_s`, and `total_time_s`.
- Maintained training presets now request `cuda` and keep online evaluation on `cpu`; if `cuda` is unavailable, result metadata must still record the honest CPU fallback.
- Public benchmark rows now split CTD evaluation semantics into `primary_evaluation_contract` and `supplementary_success_eval_contract`, while `evaluation_contract` keeps the primary metric contract for comparison compatibility.
- Shared batch aggregate rows now also expose `aggregate_recomputed_mean_std_objective` as an audit-only field; it must not replace the formal equal-weight mean over child OD objectives.
- Native CTD convergence metrics stay in `native_metrics`.

## Validation

```bash
uv run python -m pytest -q CTD_R/tests/test_single_run.py CTD_R/tests/test_batch_run.py CTD_R/tests/test_matrix_run.py CTD_R/tests/test_runtime.py
uv run python -m pytest -q test_replication_layout.py
```
