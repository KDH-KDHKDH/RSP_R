# DDP_R Comparison Review Standard

Use this checklist to decide whether `DDP_R` is routing-track comparison-ready.

## Result Contract

- Always verify that `single` results explicitly write `dataset_mode`.
- Always verify that `single` results explicitly write `evaluation_contract`.
- Always verify that `single` results explicitly write `time_contract`.
- Always verify that `single` results explicitly write `simulation_episodes`.
- Never accept a comparison contract that is explained only in the README but missing from the JSON result.

## Timing Contract

- Always verify `timing.setup_time_s`.
- Always verify `timing.policy_fit_time_s`.
- Always verify `timing.simulation_time_s`.
- Always verify `timing.total_time_s = setup_time_s + policy_fit_time_s + simulation_time_s`.
- Always verify `offline_time_s = policy_fit_time_s`.
- Always verify `online_time_s = simulation_time_s`.

## Comparison Integration

- Always verify that comparison rows retain `setup_time_s`.
- Always verify that comparison rows retain `simulation_episodes`.
- Always verify that the comparison review explicitly says `DDP_R` means `policy fit + Monte Carlo evaluation`.
- Never write conclusions that treat `DDP_R total_time_s` as solve-only time.
