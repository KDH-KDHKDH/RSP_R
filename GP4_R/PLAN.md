# GP4_R Plan

## Current Status

- Top-level `configs/` now keeps only the formal `SiouxFalls` and `Anaheim` batch entrypoints.
- Smoke, matrix, and Chengdu configs now live under `configs/legacy/`.
- The maintained benchmark contract is `shared_train_10 -> shared_eval_10` for `SiouxFalls` and `shared_train_50 -> shared_eval_50` for `Anaheim`.
- `GP4_R` still has no training loop; public batch rows now materialize the merged `train + eval` shared OD surface.
- The maintained Anaheim CPU path now caches diagonal-covariance conditioning and backbone candidate search results, so formal single-OD evaluation no longer stalls on repeated Gaussian subproblem reconstruction.

## Goal

- Keep `GP4_R` as the canonical-variance Gaussian routing sample on the shared benchmark surface.
- Keep the formal path small, auditable, and limited to repository-root data plus benchmark-report outputs.

## Next Steps

- Keep docs and scaffold tests aligned with the new `formal top-level / legacy fallback` layout.
- Preserve the stable public contract first; revisit GP4 scoring logic only after the benchmark surface is fully frozen.
