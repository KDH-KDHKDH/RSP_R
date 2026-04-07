# CTD_R Comparison Plan

## Goal

Make `CTD_R` comparison-ready for the repository-level `learning track` without rewriting the CTD learning core.

## Scope

- Always keep the training algorithm and update equations unchanged.
- Always keep `final_policy_objective` and the existing convergence fields stable.
- Always add a post-train comparison evaluation layer on top of the existing result schema.
- Never claim that this step completes the full CTD paper reproduction.

## Current Gaps

- `CTD_R` currently exposes `final_policy_objective`, but the repository-level comparison needs a success-style metric that is easier to compare with `SEGAC_R.mean_score`.
- `CTD_R` currently records timing, but the compare result does not explain the post-train evaluation contract clearly enough.
- `CTD_R` currently passes `seed` through config, but graph-backed single results should also expose it at the top level for cross-project audit.

## This Repair Step

1. Always add a `comparison_eval` config block for graph-backed runs.
2. Always evaluate the learned final path after training with Monte Carlo simulation.
3. Always derive the evaluation budget from `LET mean cost * budget_alpha`.
4. Always write the evaluation contract into the result schema and audit docs.
5. Always keep the new comparison-ready metric alongside `final_policy_objective` instead of replacing it.

## Comparison Metric Contract

- Metric name: `success_rate`
- Evaluation object: `final_path_from_mean_q`
- Budget source: `let_path_mean_cost`
- Budget formula: `time_budget = let_path.mean_cost * budget_alpha`
- Evaluation method: Monte Carlo path replay with the path-fixed learned policy result
- Required metadata:
  - `budget_alpha`
  - `time_budget`
  - `evaluation_episodes`
  - `evaluation_seed`
  - `reference_path_success_rate`
  - `let_path_success_rate`

## Non-Goals

- Never convert CTD into a policy-gradient implementation.
- Never force CTD metrics onto the exact same training semantics as `SEGAC_R`.
- Never remove `zeta` from the public CTD contract.
- Never expand this step into multi-seed comparison aggregation yet.

## Exit Condition

`CTD_R` is comparison-ready for the first repair step when:

- graph-backed `single` results expose top-level `seed`
- compare configs can enable `comparison_eval`
- algorithm results expose `comparison_eval.metric_name = success_rate`
- repository-level comparison can consume the new metric without custom one-off parsing
