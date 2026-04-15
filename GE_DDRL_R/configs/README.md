# GE_DDRL_R Configs

Layer precedence is still:

`scenario < preset < run`

Current layout:

- `configs/scenarios/`: formal `SiouxFalls / Anaheim` batch scenarios only
- `configs/presets/`: formal `SiouxFalls / Anaheim` training presets only
- `configs/runs/`: formal `SiouxFalls / Anaheim` batch runs only
- `configs/legacy/`: smoke, matrix, Chengdu, and historical compatibility configs

Maintained assumptions:

- `training_core` is the only maintained backend.
- Formal top-level configs use repository-root canonical datasets.
- Formal `SiouxFalls` uses `shared_train_10 -> shared_eval_10`.
- Formal `Anaheim` keeps `shared_train_50 / shared_eval_50` only as the source pool and materializes four GE-specific single-destination split groups through `od_groups`.
- Loaded-model online evaluation remains on CPU.
- Maintained batch reports now keep separate train-side and eval-side after-load evaluation summaries before the final unified aggregate row is emitted.
