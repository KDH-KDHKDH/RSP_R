# FMA_R Plan

## Current Status

- Maintained formal path uses shared-dataset `SiouxFalls` configs only.
- Single, batch, and matrix entrypoints are in place.
- Project-side benchmark reports are written under `artifacts/official/benchmarks/`.
- The maintained shared comparison role is now `sioux_shared_benchmark_batch`, which summarizes the shared-eval reference-plus-reproduction flow into one public batch row.

## Goal

- Keep `FMA_R` as the reference-style non-learning sample that still plugs into the shared benchmark surface.
- Keep the paper's reference-versus-reproduction structure explicit while standardizing outputs and shared-data loading.
- Keep comparison integration read-only and benchmark-report driven.

## Next Steps

- Continue trimming obsolete local configs and artifacts when they fall out of the maintained path.
- Keep only the integration tests needed for single, batch, and matrix formal entrypoints.
- Keep documentation aligned with the shared root dataset and the simplified formal contract.
