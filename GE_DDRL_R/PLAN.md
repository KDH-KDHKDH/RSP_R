# GE_DDRL_R Plan

## Current Status

- Maintained formal path uses shared-dataset `SiouxFalls` configs only.
- Single, batch, and matrix entrypoints are in place.
- Project-side benchmark reports are written under `artifacts/official/benchmarks/`.
- The maintained shared comparison role is `sioux_shared_benchmark_batch`, which summarizes repeated `training_core` runs over the shared `shared_eval` OD set into one public batch row.
- `training_core` is now the only maintained formal backend.
- The maintained public metric is `on_time_rate` under the shared `rsp_parameter` budget.
- The latest maintained shared batch result is `on_time_rate = 0.7734375`.

## Goal

- Keep `GE_DDRL_R` as a small, auditable shared-benchmark sample project on canonical `SiouxFalls`.
- Keep the runtime strict about repository-root data, project-side benchmark reports, and fail-loud config boundaries.
- Keep comparison integration read-only and benchmark-report driven.

## Next Steps

- Keep only the integration tests needed for single, batch, and matrix formal entrypoints, plus fail-loud checks for unsupported backend requests.
- Keep documentation aligned with the simplified `training_core`-only formal path.
- Keep tuning simple: stabilize the formal contract first, then adjust config-only hyperparameters if the public batch metric remains weak.
