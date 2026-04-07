# GP3_R Result Schema

## Core Single-Run Fields

Formal `single` results keep these top-level fields:

- `schema_version`
- `algorithm`
- `mode`
- `run_name`
- `scenario`
- `origin`
- `destination`
- `zeta`
- `gap_tolerance`
- `max_iterations`
- `solver_backend`
- `dataset_options`
- `source_repo`
- `source_entrypoints`
- `source_alignment_mode`
- `source_map_id`
- `source_dataset_name`
- `dataset_mode`
- `covariance_mode`
- `evaluation_contract`
- `time_contract`
- `path_edge_indices`
- `path_node_sequence`
- `let_path_edge_indices`
- `let_path_node_sequence`
- `variance_path_edge_indices`
- `mean_cost`
- `std_cost`
- `objective_value`
- `let_cost`
- `competitive_ratio`
- `iteration_count`
- `final_gap`
- `status`
- `qp_fallback_count`
- `exact_fallback_enabled`
- `exact_fallback_used`
- `fallback_policy`
- `t_min`
- `t_max`
- `lower_bound_history`
- `upper_bound_history`
- `gap_history`
- `link_count`
- `timing`
- `log_path`
- `config_paths`
- `runtime`

## Batch And Matrix Extensions

`batch` results additionally expose:

- `summary`
- `records`
- `dataset_mode`
- `covariance_mode`
- `evaluation_contract`
- `time_contract`

`batch.records[*]` additionally expose:

- `dataset_mode`
- `covariance_mode`
- `evaluation_contract`
- `time_contract`

`matrix` results additionally expose:

- `matrix_name`
- `output_root`
- `rows`

`matrix.rows[*]` additionally expose:

- `dataset_mode`
- `covariance_mode`
- `evaluation_contract`
- `time_contract`

## Contract Fields

Current comparison-facing contract fields mean:

- `dataset_mode = public_source_aligned`: public source-aligned dataset from `GP3/`
- `dataset_mode = chengdu_stub_from_ddp_xlsx`: approximate Chengdu benchmark assembled from `GP3/chengdu_mapA.mat` plus `DDP/experiment/*.xlsx`
- `covariance_mode = full_covariance_from_source`: public source covariance is used directly
- `covariance_mode = diagonal_from_sigma`: diagonal covariance is reconstructed from edge-table `Sigma`
- `evaluation_contract = single_stage_solve_only`: the public run is a single solve stage, with no separate online simulation stage
- `time_contract = offline_equals_total`: `offline_time_s` and `total_time_s` are equal, and `online_time_s` stays empty

## Timing Fields

Current timing fields are fixed as:

- `timing.solve_time_s`
- `timing.offline_time_s`
- `timing.online_time_s`
- `timing.total_time_s`
