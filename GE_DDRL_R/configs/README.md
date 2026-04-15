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
- Formal `Anaheim` uses `shared_train_50 -> shared_eval_50`.
- Loaded-model online evaluation remains on CPU.
