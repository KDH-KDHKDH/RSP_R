# FMA Track Review Standard

Use this checklist before treating the public `FMA` track as comparison-ready.

## Benchmark Definition

- Always verify that the OD list is fixed and checked into repository config.
- Always verify that the benchmark still targets `SiouxFalls` unless an explicit upgrade is documented.
- Always verify that `kappa`, `tf`, and `K` remain explicit in config and row-level outputs.
- Never accept an `FMA` benchmark defined only in prose.

## Config Integrity

- Always verify that every `FMA` row maps to a formal `FMA_R/configs/runs/` config.
- Always verify that overrides only change checked fields such as OD and output path.
- Always verify that `FMA_R` keeps the dedicated metric contract instead of inheriting routing-only fields such as `competitive_ratio`.
- Never allow hidden drift in budget or metric semantics.

## Row-Level Output

- Always verify that every `(origin, destination)` pair produces a visible row.
- Always verify that `prob_true`, `reference_time_s`, `reproduction_time_s`, and `total_time_s` are explicit.
- Always verify that `evaluation_contract`, `time_contract`, and `variance_mode` remain explicit.
- Never silently drop failed rows.

## Aggregation

- Always verify that aggregated summaries report row counts, OD counts, mean metric values, and timing means.
- Always verify that aggregated summaries include metric dispersion.
- Never report only the best OD pair in the public benchmark summary.

## Review Text

- Always verify that the review states `FMA_R` is a dedicated probability-style track.
- Always verify that the review explains why `FMA_R` is not merged into the `competitive_ratio` routing table.
- Always verify that the review distinguishes solve-only and full-audit timing interpretations.
- Never present one unified score across routing, learning, and `FMA`.
