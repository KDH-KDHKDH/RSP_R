# GP3_R Plan

## Current Status

- Maintained formal path keeps `single / batch / matrix` entrypoints for public `simple`, public `Sioux`, root-canonical approximate `chengdu`, and shared `SiouxFalls`.
- `GP3_R` is now admitted on the default repository-level shared sample surface through one shared `SiouxFalls` batch benchmark report.
- The maintained shared `SiouxFalls` path now uses a root-data adapter over repository-level canonical `data/datasets/siouxfalls/edges.csv` and `data/datasets/siouxfalls/odlists.yaml`.
- `GP3_R` now emits project-side shared benchmark reports aligned to the repository `project_benchmark.v1` surface.
- `chengdu` remains an approximate public benchmark path, but its maintained public runtime data now comes from the canonical repository-level `data/datasets/chengdu/` family.

## Goal

- Keep `GP3_R` explicitly positioned as a `Mean-Std` planning method with `a_priori_path` output rather than a dynamic policy learner.
- Align the maintained shared `SiouxFalls` path to the repository-root shared dataset layer and repository-root shared OD contract.
- Keep the project doc surface small: `README.md`, `PLAN.md`, and boundary READMEs only.

## Next Steps

- Keep the maintained shared `SiouxFalls` path stable on the repository-root data layer and shared batch benchmark-report contract.
- Keep `empirical_mean_std_objective` as the public primary metric, `mean_std_objective_source` explicit, and `max_relative_gap` as the single public companion metric.
- Keep repository comparison docs explicit that `GP3_R` and `CTD_R` both live on the `Mean-Std` surface but belong to different method families.
- Remove superseded `GP3_R/docs/*` notes after their content is merged into the surviving doc surface.
