# CTD_R Comparison Review Standard

## Scope

This standard only reviews the comparison-ready repair layer for `CTD_R`.

## Acceptance Rules

- Always keep `final_policy_objective` present in graph-backed results.
- Always expose top-level `seed` in graph-backed `single` results.
- Always expose `comparison_eval` when the config enables it.
- Always derive `comparison_eval.time_budget` from `let_path.mean_cost * budget_alpha`.
- Always keep `comparison_eval.metric_name` fixed as `success_rate`.
- Always keep `comparison_eval.metric_value` tied to the learned final path evaluation result.
- Always record `reference_path_success_rate` and `let_path_success_rate` for audit.
- Never hide whether the learned final path is invalid. Invalid paths must surface as `metric_value = null`.

## Config Review

- Always keep comparison-only settings under `comparison_eval`.
- Always require `comparison_eval.evaluation_episodes > 0` when enabled.
- Always require `comparison_eval.budget_alpha > 0`.
- Always restrict `comparison_eval.budget_source` to `let_path_mean_cost` in this phase.

## Schema Review

- Always document `comparison_eval` in `docs/result_schema.md`.
- Always document whether the repository-level mapper consumes `final_policy_objective` or `success_rate`.
- Never remove or rename existing convergence fields in the same change.

## Validation

- Always run `pytest -q CTD_R/tests/test_single_run.py`.
- Always run `pytest -q comparison/tests/test_runner.py`.
- Always run `pytest -q test_replication_layout.py`.
- Always confirm the compare preset enables `comparison_eval`.
