# SEGAC_R Plan

## Current Status

- Maintained formal path uses layered YAML plus the repository-root shared dataset.
- Single, batch, and matrix entrypoints are in place.
- Project-side benchmark reports are written under `artifacts/official/benchmarks/`.
- The maintained shared comparison role is now `sioux_shared_benchmark_batch`, which serves as the project's multi-OD train/eval benchmark over `shared_eval`.

## Goal

- Keep `SEGAC_R` as the maintained reinforcement-learning sample for the shared `SiouxFalls` benchmark.
- Keep the project runtime strict about shared root data and strict about standardized benchmark outputs.
- Keep comparison integration read-only and project-report driven.

## Next Steps

- Continue removing obsolete local compatibility assets when they no longer serve the maintained path.
- Keep only the small set of integration tests that cover formal entrypoints and result contracts.
- Keep documentation focused on the shared dataset and the maintained execution flow.
