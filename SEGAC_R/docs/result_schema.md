# SEGAC_R Result Schema

## Single

Current formal single results include:

- `schema_version`
- `algorithm`
- `mode`
- `policy_mode`
- `run_name`
- `scenario`
- `seed`
- `requested_device`
- `resolved_device`
- `config_path`
- `scenario_path`
- `preset_path`
- `network`
- `dataset_mode`
- `evaluation_contract`
- `time_contract`
- `origin`
- `destination`
- `budget`
- `budget_alpha`
- `budget_source`
- `t_let`
- `mean_score`
- `std_score`
- `train_mean_score`
- `episodes_ran`
- `stopped_early`
- `best_metric`
- `best_step`
- `checkpoint_path`
- `last_checkpoint_path`
- `best_checkpoint_path`
- `log_path`
- `timing`
- `records`

## Batch

Current formal batch results include:

- `schema_version`
- `algorithm`
- `mode`
- `policy_mode`
- `run_name`
- `scenario`
- `seed`
- `config_path`
- `scenario_path`
- `preset_path`
- `network`
- `dataset_mode`
- `evaluation_contract`
- `time_contract`
- `train_od_count`
- `eval_od_count`
- `budget_alpha`
- `mean_score`
- `std_score`
- `episodes_ran`
- `stopped_early`
- `best_metric`
- `best_step`
- `checkpoint_path`
- `last_checkpoint_path`
- `best_checkpoint_path`
- `log_path`
- `result_path`
- `records`

## Matrix

Current formal matrix results include:

- `schema_version`
- `algorithm`
- `mode`
- `matrix_name`
- `config_path`
- `log_path`
- `row_count`
- `rows`

Each matrix row currently includes:

- `run_name`
- `execution_mode`
- `scenario`
- `policy_mode`
- `result_path`
- `log_path`
- `metric_name`
- `metric_value`
- `record_count`
- `budget_alpha`
- `requested_device`
- `resolved_device`

## Timing

Current `single` results also include:

- `timing.warm_start_time_s`
- `timing.train_time_s`
- `timing.after_train_eval_time_s`
- `timing.after_load_eval_time_s`
- `timing.offline_time_s`
- `timing.online_time_s`
- `timing.total_time_s`

## Budget Contract

- `budget_alpha` is the user-facing multiplicative budget control.
- `t_let` is the shortest-path baseline used to derive the active budget.
- `budget_source` is fixed as `alpha_times_t_let` in the current comparison-ready phase.
- `budget` is the resolved wall-clock budget passed into the trainer.

## Stability Rules

- Always keep `mean_score`, `best_metric`, and `episodes_ran` stable across future comparison-ready updates.
- Always keep `dataset_mode`, `evaluation_contract`, and `time_contract` stable in formal comparison-facing results.
- Always keep `requested_device` and `resolved_device` stable in formal single results.
- Always keep `budget_alpha`, `budget_source`, `t_let`, and `budget` stable in formal single results.
- Never rename equivalent fields without updating this document and the relevant tests.
