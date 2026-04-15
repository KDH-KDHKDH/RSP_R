# FMA_R Plan

## Current Status

- Top-level `configs/` now keeps only the formal `SiouxFalls` and `Anaheim` batch entrypoints.
- Smoke, matrix, and Chengdu configs now live under `configs/legacy/`.
- The maintained benchmark contract is `shared_train_10 -> shared_eval_10` for `SiouxFalls` and `shared_train_50 -> shared_eval_50` for `Anaheim`.
- `FMA_R` remains a non-learning reference/reproduction comparison path; published batch rows now materialize the merged `train + eval` shared OD surface.

## Goal

- Keep `FMA_R` as the reference-style non-learning sample on the shared benchmark surface.
- Keep the paper's reference-versus-reproduction structure explicit while standardizing outputs and shared-data loading.

## Next Steps

- Keep docs and scaffold tests aligned with the `formal top-level / legacy fallback` layout.
- Preserve the small audit surface and avoid adding new formal wrappers.
