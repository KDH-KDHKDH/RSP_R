# GP3_R Comparison Plan

## Goal

Make `GP3_R` comparison-ready for the repository-level `routing track` without overstating the current Chengdu approximation.

## Current Problem

Before this repair, the main comparison boundary was only implicit:

- the scenario name contained `stub`, but the result row did not expose what the stub meant
- the output reported `online_time_s = null`, but did not state why
- the Chengdu diagonal approximation was only visible in the scenario config, not in the result contract

## Repair Scope

- Always keep the current algorithm implementation unchanged.
- Always keep the current routing metric as `competitive_ratio`.
- Always keep the current public single-run path as solve-only.
- Always lift the data and timing contract into explicit result fields.
- Never claim that the current routing-track benchmark is the original private Chengdu full-covariance benchmark.

## Deliverables

- Add explicit result fields:
  - `dataset_mode`
  - `covariance_mode`
  - `evaluation_contract`
  - `time_contract`
- Map those fields into repository-level comparison rows.
- Update project and comparison docs so the routing-track limitation is explicit.
- Add regression tests for the new contract fields.

## Non-Goals

- No new post-solve simulation stage in this change.
- No covariance-model upgrade in this change.
- No benchmark expansion in this change.
