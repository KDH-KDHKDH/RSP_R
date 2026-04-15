# GP3_R Plan

## Current Status

- Top-level `configs/` now keeps only the formal `SiouxFalls` and `Anaheim` batch entrypoints.
- `simple`, public `Sioux`, `chengdu`, smoke, and matrix configs now live under `configs/legacy/`.
- `GP3_R` is admitted on the shared repository comparison surface through batch benchmark reports only.
- The maintained batch contracts are `shared_train_10 + shared_eval_10` for `SiouxFalls` and `shared_train_50 + shared_eval_50` for `Anaheim`.

## Goal

- Keep `GP3_R` positioned as a planning-style `Mean-Std` method with `a_priori_path` output.
- Keep the maintained formal surface small and auditable while retaining legacy Chengdu and smoke entrypoints for supplementary analysis.

## Next Steps

- Keep docs and scaffold tests aligned with the `formal top-level / legacy fallback` layout.
- Preserve the batch-report contract first; only revisit solver tuning after the benchmark surface is stable.
