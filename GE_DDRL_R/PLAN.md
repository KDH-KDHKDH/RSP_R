# GE_DDRL_R Plan

## Current Status

- Top-level `configs/` now keeps only the formal `SiouxFalls` and `Anaheim` batch entrypoints.
- Smoke, matrix, Chengdu, and the old shared preset now live under `configs/legacy/`.
- `training_core` is the only maintained backend.
- The maintained batch contract is `shared_train_10 -> shared_eval_10` for `SiouxFalls`.
- The maintained `Anaheim` path now uses one GE-specific grouped single-destination split contract derived from the current `100` ODs so the training core no longer assumes one mixed destination list.
- Maintained batch results now keep separate `train` and `eval` after-load evaluation summaries and then publish one unified aggregate metric over both surfaces.

## Goal

- Keep `GE_DDRL_R` as a small, auditable universal-routing sample on canonical root data.
- Keep the public surface benchmark-report driven and explicit about `cuda` training plus CPU online evaluation.

## Next Steps

- Keep docs and scaffold tests aligned with the `formal top-level / legacy fallback` layout.
- Stabilize the benchmark contract before any further hyperparameter tuning.
