# DDP_R Configs

- Always place scenario definitions under `configs/scenarios/`.
- Always place default algorithm parameters under `configs/presets/`.
- Always place runnable entry configs under `configs/runs/`.
- Always merge config layers in the order `scenario < preset < run`.

## Comparison Runs

- `runs/chengdu_compare_zeta_1.yaml`
- `runs/chengdu_compare_zeta_5.yaml`
- `runs/chengdu_compare_zeta_10.yaml`

Current fixed comparison contract:

- `simulation_episodes = max_times = 200`
- `evaluation_contract = mean_std_ctp_policy_fit_plus_monte_carlo_evaluation`
- `time_contract = setup_plus_offline_policy_fit_plus_online_monte_carlo`

## Public Runs

- `runs/chengdu_smoke.yaml`
- `runs/chengdu_batch.yaml`
- `runs/chengdu_matrix.yaml`
- `runs/siouxfalls_shared_smoke.yaml`
- `runs/siouxfalls_shared_batch.yaml`
- `runs/siouxfalls_shared_matrix.yaml`

Shared formal contract:

- `scenario = siouxfalls_shared_v1`
- `dataset_mode = root_siouxfalls_canonical_edges`
- `network_path = ../../../data/datasets/siouxfalls/edges.csv`
- `od_path = ../../../data/datasets/siouxfalls/odlists.yaml`
- `od_mode = single | multi`
- `train_ods_ref = shared_eval`
- `eval_ods_ref = shared_eval`
- Shared benchmark outputs write to `artifacts/official/benchmarks/siouxfalls_shared_v1/<run_name>/`
- Shared benchmark reports keep `metric_name = empirical_mean_std_objective`
- Shared benchmark reports keep `task_family = CTP`
- Shared benchmark reports keep `project_specific_metric_name = competitive_ratio`
- `ddp_mean_policy_iterations` stays only inside `native_metrics` for audit

Maintained `chengdu` scenarios now read the scenario-flat runtime surface `../../../data/datasets/chengdu/<scenario>/edges.csv` plus sibling `odlists.yaml` directly.
