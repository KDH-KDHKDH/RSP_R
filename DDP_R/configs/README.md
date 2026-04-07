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
- `evaluation_contract = policy_fit_plus_monte_carlo_evaluation`
- `time_contract = setup_plus_offline_plus_online`

## Public Runs

- `runs/chengdu_smoke.yaml`
- `runs/chengdu_batch.yaml`
- `runs/chengdu_matrix.yaml`
- `runs/siouxfalls_shared_smoke.yaml`
- `runs/siouxfalls_shared_batch.yaml`
- `runs/siouxfalls_shared_matrix.yaml`

Shared public adapter contract:

- `scenario = siouxfalls_shared_v1`
- `dataset_mode = siouxfalls_shared_tntp_adapter`
- `network_path = ../../../CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_net.tntp`
- `od_path = ../../../comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`

Legacy flat YAML files remain compatible, but all new formal documentation should use the layered-config structure.
