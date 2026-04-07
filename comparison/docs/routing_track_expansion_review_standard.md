# Routing Track Expansion Review Standard

Use this checklist before treating the expanded routing benchmark as comparison-ready.

## Benchmark Definition

- Always verify that the OD list is fixed, versioned, and checked into the repository.
- Always verify that the benchmark still targets Chengdu weekday peak unless an explicit upgrade is documented.
- Always verify that the `zeta` set remains explicit in config and review output.
- Never accept an expanded routing benchmark if OD selection is only described in prose and not encoded in config or artifact metadata.

## Config Integrity

- Always verify that every routing entry maps to a concrete `DDP_R` or `GP3_R` run config.
- Always verify that both projects use the same OD list and `zeta` list.
- Always verify that the comparison config and project configs agree on scenario naming.
- Never allow hidden per-project benchmark drift.

## Row-Level Output

- Always verify that every `(project, od, zeta)` run produces a row.
- Always verify that failed rows remain visible instead of being silently dropped.
- Always verify that routing rows still preserve project-specific contracts:
  - `DDP_R` keeps `setup_time_s`, `policy_fit_time_s`, `simulation_time_s`, `simulation_episodes`
  - `GP3_R` keeps `dataset_mode`, `covariance_mode`, `evaluation_contract`, `time_contract`

## Aggregation

- Always verify that aggregated routing summaries report row counts.
- Always verify that aggregated routing summaries report mean metrics.
- Always verify that aggregated routing summaries report metric dispersion, at least standard deviation.
- Always verify that aggregated timing summaries are separated by available contract fields.
- Never report only the best OD or only a hand-picked subset in the final benchmark summary.

## Review Text

- Always verify that the review explicitly separates:
  - solve-only comparison
  - full-pipeline comparison
- Always verify that the review states why `DDP_R` and `GP3_R` total times are not the same contract.
- Always verify that the review still documents the `GP3_R` Chengdu approximation boundary.
- Never present a single total routing ranking without contract caveats.

## Reproducibility

- Always verify that the expanded routing benchmark can be rerun from `conda activate wangdao`.
- Always verify that output files remain machine-readable and stable.
- Always update docs and `CHANGE_LOGS.md` together if the benchmark definition changes.
