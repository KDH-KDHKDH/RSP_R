# DDP_R Result Audit

## Current Rating

- `Partial Reproduction`

## Reason

- Always the `DDP` main algorithm already runs on the Chengdu `P = 0.7` mild case.
- Always the formal `single / batch / matrix` entrypoints are already available.
- Always the current routing-track results now expose `setup_time_s`, `policy_fit_time_s`, `simulation_time_s`, `evaluation_contract`, and `simulation_episodes` explicitly.
- Never interpret the current results as completed baseline coverage or full paper-level performance conclusions.

## Current Comparison Boundary

The meaning of the current `DDP_R` routing row is fixed as:

- `dataset_mode = ddp_source_xlsx`
- `evaluation_contract = policy_fit_plus_monte_carlo_evaluation`
- `time_contract = setup_plus_offline_plus_online`
- `simulation_episodes = max_times`

Interpretation:

- `setup_time_s` represents network and OD loading plus graph construction
- `offline_time_s` represents `DDP` policy fit
- `online_time_s` represents Monte Carlo evaluation
- `total_time_s` is the sum of those three parts

Therefore current `DDP_R` timing is full public-pipeline time. Do not turn it into a same-contract "total time" comparison against the solve-only time used by `GP3_R`.

## Next Gate

- Run more routing benchmarks instead of only one OD pair `1 -> 81`
- State clearly which comparison-report conclusions belong to solve-time comparison and which belong to full-pipeline comparison
- Add more baseline coverage before drawing paper-level relative-performance conclusions
