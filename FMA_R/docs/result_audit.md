# FMA_R Result Audit

## Current Rating

- `Partial Reproduction`

## Reason

- Always the current workspace has already migrated RFMA moments, metrics, and the policy-iteration main path into `src/fma_r/`.
- Always the current baseline reference still comes directly from the upstream `FMA/` directory.
- Always the current public `SiouxFalls` reproduction path now reads the tracked root canonical edge table instead of the project-local `Networks/SiouxFalls_network.csv`.
- Always the current workspace already provides formal `single / batch / matrix` entrypoints and includes `FMA_R` in the dedicated repository-level `FMA` comparison track.
- Never interpret the current stage as the final full paper-level reproduction.

## Next Gate

- Run continued reduction of runtime dependence on the upstream `FMA/` baseline directory.
- Run continued expansion of public benchmark OD coverage and review text.
- Run review of the stability boundaries for `prob_true`, `on_time_lower`, and `g_delay_bound` on larger benchmarks.
