# GE_DDRL_R Plan

## Current Status

- Top-level `configs/` now keeps only the formal `SiouxFalls` and `Anaheim` batch entrypoints.
- Smoke, matrix, Chengdu, and the old shared preset now live under `configs/legacy/`.
- `training_core` is the only maintained backend.
- The maintained batch contract is `shared_train_10 -> shared_eval_10` for `SiouxFalls` and `shared_train_50 -> shared_eval_50` for `Anaheim`.

## Goal

- Keep `GE_DDRL_R` as a small, auditable universal-routing sample on canonical root data.
- Keep the public surface benchmark-report driven and explicit about `cuda` training plus CPU online evaluation.

## Next Steps

- Keep docs and scaffold tests aligned with the `formal top-level / legacy fallback` layout.
- Stabilize the benchmark contract before any further hyperparameter tuning.
