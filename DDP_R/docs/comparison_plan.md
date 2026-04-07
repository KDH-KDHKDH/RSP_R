# DDP_R Comparison Plan

## Goal

Bring `DDP_R` to a repository-level `routing track` comparison-ready state, with explicit timing semantics and explicit Monte Carlo evaluation budgeting.

## Current Problems

Before this repair round:

- `DDP_R` already had `policy_fit_time_s` and `simulation_time_s`
- comparison rows did not retain those fields
- `setup_time_s` was not recorded separately
- `simulation_episodes` was only implied by `max_times`
- the README and comparison review did not explicitly explain that `DDP_R total_time_s` is full public-pipeline time

## Repair Scope

- Always keep the current `DDP` main algorithm unchanged.
- Always keep the current metric as `competitive_ratio`.
- Always record the three timing segments `setup + offline + online` explicitly.
- Always record the Monte Carlo evaluation budget explicitly.
- Never expand this repair round into benchmark expansion or baseline implementation.

## Deliverables

- Add `setup_time_s`
- Add comparison-contract fields:
  - `dataset_mode`
  - `evaluation_contract`
  - `time_contract`
  - `simulation_episodes`
- Keep those fields in the comparison mapper
- Explain the `DDP_R` timing contract in the comparison review
- Add regression coverage
