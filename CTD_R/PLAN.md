# CTD_R Plan

## Current Status

- Maintained formal path now keeps YAML-first layered configs on shared root datasets `SiouxFalls`, `Chengdu`, and `Anaheim`.
- Single, batch, and matrix entrypoints are in place.
- Project-side benchmark reports are written under `artifacts/official/benchmarks/`.
- The maintained shared comparison role is now `sioux_shared_benchmark_batch`, which aggregates repeated single-OD CTD runs over the merged `shared_train_10 + shared_eval_10` `20`-OD surface into one public batch row.
- Maintained shared `SiouxFalls` runs now read canonical `cost_std/cost_var` directly from `data/datasets/siouxfalls/edges.csv`; `nu + seed` sigma generation is no longer part of the shared formal path.
- The maintained training core now uses torch-backed edge-value tensors and can request `cuda` for training while keeping online evaluation on `cpu`.
- The maintained Anaheim path now also uses destination-aware heuristic Q initialization, node-conditioned dead-end penalties, decaying exploration, and Q-value lower bounds to reduce large-graph policy collapse on destination clusters such as `18 / 30 / 38`.

## Goal

- Keep `CTD_R` as the smallest teaching-oriented sample for a graph-learning project in this repository.
- Keep shared root dataset usage, shared OD contracts, and standardized benchmark outputs stable.
- Preserve the paper's `CMC / CTD / CTD(lambda)` algorithm distinction without reintroducing legacy compatibility layers.
- Keep the maintained formal config surface aligned with the repository-wide YAML pattern used by the other `*_R` projects.

## Next Steps

- Keep trimming obsolete artifacts when formal configs change.
- Keep comparison integration read-only and benchmark-report driven.
- Keep documentation aligned with the maintained shared-dataset workflow only.
