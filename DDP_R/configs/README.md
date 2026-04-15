# DDP_R Configs

- Always place scenario definitions under `configs/scenarios/`.
- Always place default algorithm parameters under `configs/presets/`.
- Always place runnable entry configs under `configs/runs/`.
- Always merge config layers in the order `scenario < preset < run`.

## Maintained Formal Runs

- `runs/siouxfalls_shared_batch.yaml`
- `runs/anaheim_shared_50x50_batch.yaml`

## Legacy Runs

- Non-main smoke, matrix, comparison, and Chengdu configs now live under `configs/legacy/`.
- Those legacy files are retained for audit and historical replay only.

Shared formal contract:

- `scenario = siouxfalls_shared_v1`
- `dataset_mode = root_siouxfalls_canonical_edges`
- `network_path = ../../../data/datasets/siouxfalls/edges.csv`
- `od_path = ../../../data/datasets/siouxfalls/odlists.yaml`
- `od_mode = single | multi`
- `train_ods_ref = shared_train_10`
- `eval_ods_ref = shared_eval_10`
- maintained `multi` runs now resolve `train_ods_ref + eval_ods_ref` directly, so the Sioux batch surface runs `20` ODs and the Anaheim batch surface runs `100` ODs
- algorithm-specific `ddp:` parameters should now live in `configs/presets/ddp_*.yaml`
- `configs/runs/*.yaml` should only keep runtime metadata and must not duplicate `ddp:` blocks
- Shared benchmark outputs write to `artifacts/official/benchmarks/siouxfalls_shared_v1/<run_name>/`
- Shared benchmark reports keep `metric_name = empirical_mean_std_objective`
- Shared benchmark reports keep `task_family = CTP`
- Shared benchmark reports keep `project_specific_metric_name = competitive_ratio`
- `ddp_mean_policy_iterations` stays only inside `native_metrics` for audit

Maintained top-level formal configs no longer keep Chengdu entries. Chengdu configs are retained under `configs/legacy/`.
