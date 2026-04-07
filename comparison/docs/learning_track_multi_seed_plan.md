# Learning Track Multi-Seed Expansion Plan

## Goal

Expand the current `learning track` from a single-seed benchmark to a fixed multi-seed benchmark, while preserving the current `CTD_R` and `SEGAC_R` comparison contracts and the CPU-only fairness baseline.

## Current Problem

The current learning benchmark is too narrow:

- it only uses one seed: `0`
- it cannot support stable statements about training variance
- it makes timing and final-metric conclusions overly sensitive to one run

The track-level comparison contracts are now explicit, but the benchmark still lacks seed-level robustness.

## Scope

- Always keep the current track limited to `CTD_R` and `SEGAC_R`.
- Always keep the current Sioux single-OD benchmark for the first multi-seed expansion.
- Always keep the current fairness baseline as `cpu` for the public `SEGAC_R` comparison run.
- Always use a fixed seed list checked into config.
- Always preserve current project-level comparison contracts:
  - `CTD_R`: `success_rate` under the current comparison audit
  - `SEGAC_R`: `mean_score` under the current CPU-only compare path
- Never mix CPU-only public timing with best-effort `auto/cuda` inspection rows in the same official benchmark table.
- Never collapse project-specific metrics into a fake unified learning score without preserving metric names and contracts.

## Deliverables

### 1. Benchmark Definition

- Fix the benchmark as:
  - scenario: Sioux
  - OD: `1 -> 24`
  - `CTD_R zeta = 1.0`
  - `SEGAC_R budget_alpha = 1.05`
  - seed list: fixed and versioned in repository config

### 2. Config Expansion

- Extend [`comparison/configs/learning_track.yaml`](/F:/project/RSPPaperReplication/comparison/configs/learning_track.yaml) to drive multiple seed-specific runs
- Add or derive corresponding compare configs under:
  - [`CTD_R/configs/runs/`](/F:/project/RSPPaperReplication/CTD_R/configs/runs)
  - [`SEGAC_R/configs/runs/`](/F:/project/RSPPaperReplication/SEGAC_R/configs/runs)

### 3. Output Aggregation

- Keep row-level outputs for every `(project, seed)` run
- Add aggregated learning summaries with at least:
  - per-project mean metric
  - per-project metric standard deviation
  - per-project mean timing
  - row counts and seed counts

### 4. Review Layer

- Update comparison review output so learning conclusions explicitly separate:
  - metric variability
  - timing variability
  - device contract
- Explicitly explain why `CTD_R success_rate` and `SEGAC_R mean_score` remain related but not identical semantics

## Seed Selection Rules

The first multi-seed list should satisfy:

- Always be short enough to rerun in `wangdao` without turning the public benchmark into a day-long job
- Always be large enough to expose obvious variance
- Always be fixed in config instead of ad hoc in shell commands
- Always be shared by both projects

Recommended first target:

- `5` fixed seeds
- `seed ∈ {0, 1, 2, 3, 4}`

## Non-Goals

- No multi-OD learning benchmark in this phase
- No GPU timing in the public benchmark in this phase
- No cross-scenario expansion in this phase
- No attempt to make `CTD_R` and `SEGAC_R` use identical internal training semantics

## Exit Criteria

This expansion is ready when:

- the learning benchmark is no longer single-seed
- every seed run is reproducible from checked-in config
- row-level and aggregated outputs are both generated
- review text clearly separates metric variability, timing variability, and CPU-only fairness assumptions
