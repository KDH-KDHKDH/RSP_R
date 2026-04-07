# Learning Track Multi-Seed Review Standard

Use this checklist before treating the expanded learning benchmark as comparison-ready.

## Benchmark Definition

- Always verify that the seed list is fixed and checked into repository config.
- Always verify that the benchmark still targets Sioux `1 -> 24` unless an explicit upgrade is documented.
- Always verify that the project-specific budget contract remains explicit:
  - `CTD_R`: `zeta = 1.0`
  - `SEGAC_R`: `budget_alpha = 1.05`
- Never accept a multi-seed benchmark if seed selection is only described in prose and not encoded in config or artifact metadata.

## Config Integrity

- Always verify that every learning entry maps to a concrete `CTD_R` or `SEGAC_R` run config.
- Always verify that both projects use the same seed list.
- Always verify that the public `SEGAC_R` timing baseline remains CPU-only unless a documented benchmark revision changes it.
- Never allow hidden per-project drift in seed coverage or device contract.

## Row-Level Output

- Always verify that every `(project, seed)` run produces a row.
- Always verify that failed rows remain visible instead of being silently dropped.
- Always verify that learning rows still preserve project-specific contracts:
  - `CTD_R` keeps `success_rate`, `setup_time_s`, `offline_time_s`, `online_time_s`
  - `SEGAC_R` keeps `mean_score`, `budget_alpha`, `requested_device`, `resolved_device`
- Always verify that `seed` is explicit in every learning comparison row.

## Aggregation

- Always verify that aggregated learning summaries report row counts and seed counts.
- Always verify that aggregated learning summaries report mean metrics.
- Always verify that aggregated learning summaries report metric dispersion, at least standard deviation.
- Always verify that aggregated timing summaries report mean timing dispersion for the public CPU-only benchmark.
- Never report only the best seed or only a hand-picked subset in the final benchmark summary.

## Review Text

- Always verify that the review explains the public device contract as CPU-only for `SEGAC_R`.
- Always verify that the review states why `CTD_R success_rate` and `SEGAC_R mean_score` are not identical semantics.
- Always verify that the review distinguishes single-row outcomes from seed-aggregated conclusions.
- Never present a single learning ranking without metric-contract caveats.

## Reproducibility

- Always verify that the expanded learning benchmark can be rerun from `conda activate wangdao`.
- Always verify that output files remain machine-readable and stable.
- Always update docs and `CHANGE_LOGS.md` together if the benchmark definition changes.
