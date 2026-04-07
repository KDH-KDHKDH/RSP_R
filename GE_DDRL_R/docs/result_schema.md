# GE_DDRL_R Result Schema

Formal result files from `GE_DDRL_R` should include:

- `schema_version`
- `algorithm`
- `mode`
- `run_name`
- `scenario`
- `origin`
- `destination`
- `seed`
- `rsp_type`
- `rsp_parameter`
- `episodes`
- `dataset_mode`
- `evaluation_contract`
- `time_contract`
- `metric_name`
- `metric_value`
- `sample_count`
- `origin_selection_mode`
- `candidate_origin_count`
- `policy_backend`
- `decision_step_count`
- `embedding_backend`
- `train_episodes`
- `fqf_scorer_backend`
- `fqf_scorer_checkpoint_mode`
- `fqf_scorer_checkpoint_path`
- `policy_trace_scores`
- `policy_trace_quantiles`
- `training_meta`
- `planned_mean_time`
- `time_budget`
- `selected_path_nodes`
- `selected_edge_ids`
- `network_node_count`
- `network_edge_count`
- `network_path`
- `offline_time_s`
- `online_time_s`
- `total_time_s`
- `status`
- `config_path`

Current backend contracts:

- default backend (`training_core`):
  - `evaluation_contract = upstream_training_core_with_gaussian_monte_carlo_reliability`
  - `time_contract = train_plus_eval_cpu_only`
- surrogate backends (`shortest_path_surrogate`, `env_loop_shell`):
  - `evaluation_contract = phase1_mean_shortest_path_with_gaussian_monte_carlo_reliability`
  - `time_contract = offline_equals_total_phase1_cpu_only`
- `upstream_fqf_shell`:
  - `evaluation_contract = phase3_upstream_fqf_shell_with_gaussian_monte_carlo_reliability`
  - `time_contract = offline_equals_total_phase3_shell_cpu_only`
- `upstream_fqf_train_shell`:
  - `evaluation_contract = phase4_upstream_fqf_train_shell_with_gaussian_monte_carlo_reliability`
  - `time_contract = offline_equals_total_phase4_train_shell_cpu_only`
- `metric_name = success_rate`
- `dataset_mode` currently supports `root_siouxfalls_canonical_edges` for the default verified runtime path and `ge_ddrl_upstream_xlsx` for audit-only compatibility
- `policy_backend` currently supports `training_core`, `shortest_path_surrogate`, `env_loop_shell`, `upstream_fqf_shell`, and `upstream_fqf_train_shell`
- `training_core` uses `embedding_backend = upstream_path2vec`
- legacy migration shells remain opt-in and are not the default claim surface
- `embedding_backend` currently supports `upstream_path2vec` for the default path and `deterministic_surrogate` / `upstream_path2vec` for legacy shells
- `num_quantiles` controls quantile approximation granularity for the default training core
- `fqf_num_quantiles` controls quantile approximation granularity for `upstream_fqf_shell`
- `fqf_scorer_backend` currently supports `numpy_shell` and `torch_shell`
- `fqf_scorer_checkpoint_mode` supports `off/load/save/load_or_save` for `torch_shell` reproducibility
- `training_meta` is populated for `training_core` and `upstream_fqf_train_shell`
- `fqf_scorer_*` fields remain in single-run outputs for schema stability even when the default backend does not use them

Phase2 batch contract extension:

- `summary.metric_stats` includes `count/mean/std/min/max/p10/p50/p90`
- `summary.total_sample_count` records total Monte Carlo samples across records
- `summary.contract.budget_contract = time_budget_equals_rsp_parameter_times_planned_mean_time`

Phase2 matrix contract extension:

- `summary.row_metric_stats` includes the same quantile stats over row-level metrics
- matrix rows must share one `evaluation_contract` and one `time_contract`

This schema can be extended with explicit version bumps.
