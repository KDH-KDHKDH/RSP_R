# GP4_R Result Schema

Formal result files from `GP4_R` should include:

- `schema_version`
- `algorithm`
- `mode`
- `run_name`
- `scenario`
- `origin`
- `destination`
- `on_time_arrival_probability`
- `offline_time_s`
- `online_time_s`
- `total_time_s`
- `dataset_mode`
- `distribution_mode`
- `variance_source`
- `evaluation_contract`
- `time_contract`
- `config_path`

For `single` results, decision-audit related fields should include:

- `selected_edge_id`
- `time_budget`
- `decision_value`
- `sample_count`
- `graph_name`
- `graph_variance_source`

For `sioux` runs, `variance_source` currently supports `canonical_edge_var`, `segac_csv_var`, and `tntp_surrogate`.

This schema is a phase0 contract and can be extended with explicit version bumps.
