# DDP_R Plan

## Current Status

- Maintained top-level formal configs now keep `SiouxFalls` and `Anaheim` batch entrypoints only; `single / matrix / Chengdu` live under `configs/legacy/`.
- The maintained shared `SiouxFalls` path now reads repository-root canonical `data/datasets/siouxfalls/edges.csv` plus shared OD definitions from `data/datasets/siouxfalls/odlists.yaml`.
- Formal shared benchmark outputs are written under `artifacts/official/benchmarks/siouxfalls_shared_v1/`.
- `DDP_R` now exposes one project-side shared batch benchmark report for the default repository comparison surface with `task_family = CTP`, `primary_metric_name = empirical_mean_std_objective`, and `competitive_ratio` as the single public DDP-specific companion metric.
- `chengdu` now reads root-canonical scenario edge tables under `data/datasets/chengdu/`, while `DDP/experiment/` remains a retained source-lineage asset.

## Goal

- Keep `DDP_R` as the cleaned `Mean-Std CTP` sample that preserves DDP policy-fit plus Monte Carlo evaluation semantics.
- Keep the shared `SiouxFalls` path aligned with the repository-root data layer and the project-side benchmark-report contract.
- Keep `chengdu` explicit as a root-canonical public path with simple scenario edge tables and root OD definitions.

## Next Steps

- Keep only the docs, configs, outputs, and tests needed for the maintained shared benchmark path plus the retained canonical-root `chengdu` public path.
- Keep comparison integration read-only and benchmark-report driven.
- Keep documentation explicit about the `chengdu` root-data boundary and the shared `SiouxFalls` `CTP` contract.
- Keep pooled all-rollout diagnostics only in `native_metrics` and never promote them to the formal public primary metric.
