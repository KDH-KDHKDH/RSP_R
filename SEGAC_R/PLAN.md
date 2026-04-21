# SEGAC_R Plan

## Current Status

- Formal `single` is aligned back to upstream `SEGAC/` semantics.
- Formal state / model contract is now:
  - one-hot state
  - plain MLP actor
  - plain probability critic
- Formal `batch` no longer uses one shared multi-OD learner.
- Formal `batch` is now an outer aggregation over repeated upstream-style single-OD runs.
- Formal `single` now reads train-time eval cadence from the maintained YAML contract instead of falling back to hard-coded defaults.
- Formal `batch` now supports OD-level `max_workers` parallelism plus `shard_count / shard_index` split execution, while keeping the child-run algorithm unchanged.
- Formal `batch` child runs now disable `after_train` evaluation by default because the maintained public metric only depends on `after_load`.
- Maintained top-level presets remain split into `SiouxFalls` and `Anaheim`.

## Goal

- Keep `SEGAC_R` scientifically aligned with the original repo before chasing more benchmark tuning.
- Keep the maintained runtime small:
  - `single` for one OD
  - `batch` for per-OD aggregation
  - `matrix` for config-level summary
- Keep benchmark outputs auditable through child-run materialization under `rows/`.

## Next Steps

- Re-run the maintained `SiouxFalls` and `Anaheim` batch configs on the new formal path.
- Re-audit the refreshed results against upstream expectations and paper notes.
- Delete or downgrade any remaining doc statements that still describe `SEGAC_R` as a shared multi-OD learner.
