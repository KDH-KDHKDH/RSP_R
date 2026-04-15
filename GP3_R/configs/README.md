# GP3_R Configs

- Always keep dataset and OD definitions under `configs/scenarios/`.
- Always keep algorithm defaults under `configs/presets/`.
- Always keep run mode, output path, and scenario references under `configs/runs/`.
- Always merge config layers as `scenario < preset < run`.

## Public Scenarios

- `scenarios/simple_parallel_smoke.yaml`
- `scenarios/sioux_public_smoke.yaml`
- `scenarios/siouxfalls_shared_v1.yaml`
- `scenarios/chengdu_weekend_offpeak.yaml`
- `scenarios/chengdu_weekend_peak.yaml`
- `scenarios/chengdu_weekday_offpeak.yaml`
- `scenarios/chengdu_weekday_peak.yaml`

## Public Runs

- `runs/simple_smoke.yaml`
- `runs/sioux_smoke.yaml`
- `runs/sioux_batch_smoke.yaml`
- `runs/siouxfalls_shared_smoke.yaml`
- `runs/siouxfalls_shared_batch.yaml`
- `runs/siouxfalls_shared_matrix.yaml`
- `runs/chengdu_weekday_peak.yaml`
- `runs/template_matrix_smoke.yaml`

Shared formal `SiouxFalls` contract:

- `scenario = siouxfalls_shared_v1`
- `dataset_mode = root_siouxfalls_canonical_edges`
- `graph source = ../../../data/datasets/siouxfalls/edges.csv`
- `od source = ../../../data/datasets/siouxfalls/odlists.yaml`
- `od_mode = single | multi`
- `train_ods_ref = shared_train_10`
- `eval_ods_ref = shared_eval_10`
- maintained `multi` runs now resolve `train_ods_ref + eval_ods_ref` directly, so the Sioux batch surface runs `20` ODs and the Anaheim batch surface runs `100` ODs
- shared benchmark outputs now write to `artifacts/official/benchmarks/siouxfalls_shared_v1/<run_name>/`
- shared benchmark reports keep `metric_name = empirical_mean_std_objective`
- shared benchmark reports keep `mean_std_objective_source` visible on the public row
- shared benchmark reports keep `max_relative_gap` on the public row and retain pooled diagnostics only in `native_metrics`

Maintained presets now keep `solver_backend = cuosqp` by default.
If the OSQP CUDA backend is unavailable, runtime falls back to builtin OSQP and records both requested and resolved backend/device fields.

## Comparison Runs

- `runs/chengdu_compare_zeta_1.yaml`
- `runs/chengdu_compare_zeta_5.yaml`
- `runs/chengdu_compare_zeta_10.yaml`

Current Chengdu comparison runs intentionally stay approximate:

- graph structure comes from `GP3/chengdu_mapA.mat`
- edge moments now come from the scenario-flat runtime surface `data/datasets/chengdu/<scenario>/edges.csv`
- `covariance_strategy = diagonal_from_edge_cost_var`
- results therefore expose `dataset_mode = root_chengdu_canonical_edges` and `covariance_mode = diagonal_from_edge_cost_var`

## Runtime Config

- Always keep runtime settings under `runtime.checkpoint` and `runtime.resume`.
- Always keep checkpoint disabled unless a `single` run needs resume support.
- Always write checkpoint snapshots to `artifacts/checkpoints/`.
- Never enable runtime checkpoint or runtime resume for `batch` or `matrix`.
