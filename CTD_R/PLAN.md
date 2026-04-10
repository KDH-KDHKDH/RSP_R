# CTD_R Plan

## Current Status

- Maintained formal path is limited to shared-dataset `SiouxFalls`.
- Single, batch, and matrix entrypoints are in place.
- Project-side benchmark reports are written under `artifacts/official/benchmarks/`.
- The maintained shared comparison role is now `sioux_shared_benchmark_batch`, which aggregates repeated single-OD CTD runs over `shared_eval` into one public batch row.
- Maintained shared `SiouxFalls` runs now read canonical `cost_std/cost_var` directly from `data/datasets/siouxfalls/edges.csv`; `nu + seed` sigma generation is no longer part of the shared formal path.

## Goal

- Keep `CTD_R` as the smallest teaching-oriented sample for a graph-learning project in this repository.
- Keep shared root dataset usage, shared OD contracts, and standardized benchmark outputs stable.
- Preserve the paper's `CMC / CTD / CTD(lambda)` algorithm distinction without reintroducing legacy compatibility layers.

## Next Steps

- Keep trimming obsolete artifacts when formal configs change.
- Keep comparison integration read-only and benchmark-report driven.
- Keep documentation aligned with the maintained shared-dataset workflow only.
