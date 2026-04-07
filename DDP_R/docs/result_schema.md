# DDP_R Result Schema

In addition to the original metrics, current formal `DDP_R` results now include fixed comparison-ready timing and contract fields.

## Single Top-Level Fields

- `schema_version`
- `algorithm`
- `mode`
- `run_name`
- `scenario`
- `network`
- `od_path`
- `dataset_mode`
- `evaluation_contract`
- `time_contract`
- `simulation_episodes`
- `origin`
- `destination`
- `zeta`
- `seed`
- `max_times`
- `ddp`
- `policy_iterations`
- `evaluation_iterations`
- `ddp_converged`
- `timing`
- `let_cost`
- `mean_cost`
- `std_cost`
- `competitive_ratio`
- `reached_count`
- `costs`
- `log_path`
- `planned_checkpoint_path`

## Single Timing Fields

`single.timing` currently includes:

- `setup_time_s`
- `policy_fit_time_s`
- `simulation_time_s`
- `offline_time_s`
- `online_time_s`
- `total_time_s`

Current definitions:

- `setup_time_s`: network loading, OD loading, graph construction, and single-OD parsing
- `policy_fit_time_s`: `DDP` policy fit
- `simulation_time_s`: Monte Carlo evaluation
- `offline_time_s = policy_fit_time_s`
- `online_time_s = simulation_time_s`
- `total_time_s = setup_time_s + offline_time_s + online_time_s`

## Batch Top-Level Fields

- `schema_version`
- `algorithm`
- `mode`
- `run_name`
- `scenario`
- `network`
- `od_path`
- `dataset_mode`
- `evaluation_contract`
- `time_contract`
- `simulation_episodes`
- `zeta`
- `seed`
- `seed_stride`
- `max_times`
- `od_limit`
- `ddp`
- `timing`
- `summary`
- `records`
- `log_path`
- `planned_checkpoint_path`

## Batch Summary Fields

- `schema_version`
- `algorithm`
- `record_count`
- `mean_competitive_ratio`
- `std_competitive_ratio`
- `mean_let_cost`
- `mean_mean_cost`
- `mean_std_cost`
- `mean_policy_iterations`
- `mean_evaluation_iterations`
- `converged_count`
- `fully_reached_pairs`
- `total_setup_time_s`
- `mean_setup_time_s`
- `total_policy_fit_time_s`
- `mean_policy_fit_time_s`
- `total_simulation_time_s`
- `mean_simulation_time_s`
- `total_time_s`

## Batch Record / CSV Fields

- `schema_version`
- `algorithm`
- `run_name`
- `dataset_mode`
- `evaluation_contract`
- `time_contract`
- `simulation_episodes`
- `zeta`
- `pair_index`
- `origin`
- `destination`
- `effective_seed`
- `policy_iterations`
- `evaluation_iterations`
- `ddp_converged`
- `timing`
- `let_cost`
- `mean_cost`
- `std_cost`
- `competitive_ratio`
- `reached_count`

## Current Comparison Contract

Current repository-level routing comparison interprets `DDP_R` as:

- `dataset_mode = ddp_source_xlsx`
- `evaluation_contract = policy_fit_plus_monte_carlo_evaluation`
- `time_contract = setup_plus_offline_plus_online`
- `simulation_episodes = max_times`

Never interpret current `DDP_R total_time_s` as solve-only time.
