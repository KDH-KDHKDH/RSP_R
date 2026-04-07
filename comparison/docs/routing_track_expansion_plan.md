# Routing Track Expansion Plan

## Goal

Expand the current `routing track` from a single OD pair to a fixed multi-OD benchmark, while keeping the current `DDP_R` and `GP3_R` comparison contracts explicit and auditable.

## Current Problem

The current routing benchmark is too narrow:

- it only covers Chengdu weekday peak
- it only uses one OD pair: `1 -> 81`
- it cannot support stable statements about average behavior across origin-destination choices

The project-level comparison contracts are now explicit, but the benchmark itself is still underpowered.

## Scope

- Always keep the current track limited to `DDP_R` and `GP3_R`.
- Always keep the current Chengdu weekday peak scenario for the first multi-OD expansion.
- Always use a fixed OD list checked into the repository.
- Always keep `zeta in {1, 5, 10}` for the first expanded benchmark.
- Always preserve current project-level comparison contracts:
  - `DDP_R`: `policy_fit_plus_monte_carlo_evaluation`
  - `GP3_R`: `single_stage_solve_only`
- Never silently switch to a different data source or scenario family during this expansion.
- Never report a fake unified total time without separating solve-only and full-pipeline interpretation.

## Deliverables

### 1. Benchmark Definition

- Add a repository-level OD list for routing comparison
- Fix the benchmark as:
  - scenario: Chengdu weekday peak
  - OD list: fixed and versioned in repo
  - zeta list: `{1, 5, 10}`

### 2. Config Expansion

- Extend [`comparison/configs/routing_track.yaml`](/F:/project/RSPPaperReplication/comparison/configs/routing_track.yaml) so it can drive multiple OD-specific entries
- Add corresponding compare run configs under:
  - [`DDP_R/configs/runs/`](/F:/project/RSPPaperReplication/DDP_R/configs/runs)
  - [`GP3_R/configs/runs/`](/F:/project/RSPPaperReplication/GP3_R/configs/runs)

### 3. Output Aggregation

- Keep row-level outputs for every `(project, od, zeta)` run
- Add aggregated routing summaries with at least:
  - per-project mean metric
  - per-project metric standard deviation
  - per-project mean timing
  - row counts and failure counts

### 4. Review Layer

- Update comparison review output so routing conclusions are split into:
  - `solve-only comparison`
  - `full-pipeline comparison`
- Explicitly explain why `DDP_R total_time_s` and `GP3_R total_time_s` are not the same contract

## Benchmark Selection Rules

The first multi-OD list should satisfy:

- Always use OD pairs present in both public project paths
- Always avoid obviously broken or degenerate OD pairs
- Always keep the list small enough to run repeatedly in `wangdao`
- Always prefer a balanced set instead of cherry-picked best or worst cases

Recommended first target:

- `5` to `10` fixed OD pairs
- all from Chengdu weekday peak
- reusing the canonical OD numbering from `DDP/experiment/Chengdu_OD_pair.xlsx`

## Non-Goals

- No baseline algorithms in this phase
- No cross-scenario expansion in this phase
- No multi-seed routing benchmark in this phase
- No attempt to force `DDP_R` and `GP3_R` into one “fair total time” scalar

## Exit Criteria

This expansion is ready when:

- the routing benchmark is no longer single-OD
- every OD run is reproducible from checked-in config
- row-level and aggregated outputs are both generated
- review text clearly separates solve-only and full-pipeline interpretation
