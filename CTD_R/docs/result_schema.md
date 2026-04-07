# CTD_R Result Schema

## Timing Extension

- Graph-backed `single` results now also carry `timing.reference_prep_time_s`, `timing.training_time_s`, `timing.evaluation_time_s`, `timing.offline_time_s`, `timing.online_time_s`, and `timing.total_time_s`.
- `offline_time_s` is reserved for training time.
- `online_time_s` is reserved for the post-train evaluation segment.

## Comparison Extension

- Graph-backed `single` results now also expose top-level `seed`.
- Sioux graph-backed `single` results now also expose top-level `dataset_mode`, `evaluation_contract`, and `time_contract`.
- When `comparison_eval.enabled = true`, graph-backed algorithm results also carry `comparison_eval`.
- `comparison_eval.metric_name` is fixed as `success_rate`.
- `comparison_eval.time_budget` is derived from `let_path.mean_cost * budget_alpha`.
- `comparison_eval.metric_value` is the Monte Carlo success rate of `final_path_from_mean_q` under that budget.

## Single

- Always include:
  `schema_version`
  `algorithm`
  `mode`
  `scenario`
  `run_name`
- Graph-backed runs also include:
  `origin`
  `destination`
  `zeta`
  `seed`
  `dataset_mode`
  `evaluation_contract`
  `time_contract`
  `final_policy_objective`
  `running_policy_gap_history`
  `episodes_to_within_1pct`
  `comparison_eval` when enabled

## Batch

- Always include:
  `schema_version`
  `algorithm`
  `mode`
  `scenario`
  `run_name`
  `sweep_axis`
  `results`
  `cross_audit`

## Matrix

- Always include:
  `schema_version`
  `algorithm`
  `mode`
  `matrix_name`
  `rows`

## Stability Rules

- Always keep `final_policy_objective`, `running_policy_gap_history`, and `episodes_to_within_1pct` stable across future algorithm templates when applicable.
- Always keep `comparison_eval.metric_name = success_rate` stable for comparison-enabled graph runs.
- Never rename equivalent fields without updating this document and the structure tests.
