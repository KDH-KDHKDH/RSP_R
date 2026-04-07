# SEGAC_R Comparison Plan

## Goal

Make `SEGAC_R` comparison-ready for the repository-level `learning track` without rewriting the SE-GAC training algorithm.

## Scope

- Always keep the current template entrypoints unchanged.
- Always keep `mean_score`, `best_metric`, `episodes_ran`, and timing fields stable.
- Always add a CPU-only comparison baseline alongside the current `auto` device path.
- Always make the budget contract auditable in the formal result schema.
- Never claim that this step completes the full SE-GAC paper reproduction.

## Current Gaps

- The current compare run resolves to `cuda` when available, so its training time is not directly comparable with `CTD_R` on CPU.
- The current result already exposes `budget_alpha`, but it does not expose the associated `t_let` and budget derivation contract clearly enough.
- The current comparison config only has one public compare run, which makes it hard to separate fairness-oriented timing from best-effort hardware runs.

## This Repair Step

1. Always add a CPU-only compare preset and run config.
2. Always keep the current `auto` compare run available for best-effort hardware inspection.
3. Always write `t_let`, `budget_source`, and `time_budget` into the formal result.
4. Always treat the CPU compare run as the default fair timing baseline for repository-level comparison.
5. Never mix the CPU-only timing baseline with the best-effort `auto/cuda` run in the same headline conclusion.

## Comparison Contract

- Fair timing baseline:
  - device: `cpu`
  - benchmark: Sioux, OD `1 -> 24`, `seed = 0`
- Best-effort hardware run:
  - device: `auto`
  - same scenario and training config
- Required metadata:
  - `requested_device`
  - `resolved_device`
  - `budget_alpha`
  - `budget_source`
  - `t_let`
  - `budget`

## Non-Goals

- Never introduce a fake `zeta` field into `SEGAC_R`.
- Never change the SE-GAC optimizer, warm start strategy, or loss definitions in this step.
- Never expand this step into a full multi-seed comparison matrix yet.

## Exit Condition

`SEGAC_R` is comparison-ready for this repair step when:

- both `auto` and `cpu` compare configs exist
- formal single-run results expose `requested_device`, `resolved_device`, `budget_alpha`, `budget_source`, `t_let`, and `budget`
- repository-level comparison can point its default `learning track` to the CPU-only compare config
