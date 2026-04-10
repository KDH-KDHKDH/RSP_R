# GE_DDRL_R Plan

## Current Status

- Maintained formal path uses shared-dataset `SiouxFalls` configs only.
- Single, batch, and matrix entrypoints are in place.
- Project-side benchmark reports are written under `artifacts/official/benchmarks/`.
- The maintained shared comparison role is `sioux_shared_benchmark_batch`, which summarizes repeated `training_core` runs over the shared `shared_eval` OD set into one public batch row.
- `training_core` is now the only maintained formal backend.
- The maintained public primary metric is now `empirical_sota_at_T`, while `empirical_mean`, `empirical_std`, `empirical_t_alpha`, and one public distribution-quality field are exposed together on the shared batch row.
- The current maintained shared batch row keeps `task_family = Universal` and is intended to be reused as a supplementary source in other paper tables before the dedicated `Universal` section is discussed separately.

## Goal

- Keep `GE_DDRL_R` as a small, auditable shared-benchmark sample project on canonical `SiouxFalls`.
- Keep the runtime strict about repository-root data, project-side benchmark reports, and fail-loud config boundaries.
- Keep comparison integration read-only and benchmark-report driven.

## Next Steps

- Keep only the integration tests needed for single, batch, and matrix formal entrypoints, plus fail-loud checks for unsupported backend requests.
- Keep documentation aligned with the simplified `training_core`-only formal path.
- Keep tuning simple: stabilize the formal contract first, then adjust config-only hyperparameters if the public batch metric remains weak.
