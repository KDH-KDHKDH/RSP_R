# FMA_R Result Schema

## Core Single-Run Fields

Formal `single` results keep these top-level fields:

- `schema_version`
- `algorithm`
- `mode`
- `run_name`
- `scenario`
- `map_name`
- `origin`
- `destination`
- `kappa`
- `tf`
- `K`
- `seed`
- `dataset_mode`
- `variance_mode`
- `evaluation_contract`
- `time_contract`
- `metric_name`
- `metric_value`
- `status`
- `timing`
- `baseline`
- `reproduction`
- `diff`
- `config_path`
- `scenario_path`
- `preset_path`
- `result_path`
- `log_path`

## Single Timing Fields

Current `single.timing` is fixed as:

- `setup_time_s`
- `reference_time_s`
- `reproduction_time_s`
- `offline_time_s`
- `online_time_s`
- `total_time_s`

Current meaning:

- `reference_time_s`: original `FMA/` baseline reference pass
- `reproduction_time_s`: migrated RFMA reproduction solve time
- `offline_time_s = reproduction_time_s`
- `online_time_s = null`
- `total_time_s = reference_time_s + reproduction_time_s`

## Batch Fields

Formal `batch` results additionally expose:

- `record_count`
- `seed_stride`
- `summary`
- `records`
- `csv_path`

Each `batch.records[*]` row keeps:

- `pair_index`
- `origin`
- `destination`
- `seed`
- `metric_name`
- `metric_value`
- `baseline_metric_value`
- `reference_time_s`
- `reproduction_time_s`
- `offline_time_s`
- `total_time_s`
- `prob_true_diff`
- `g_delay_bound_diff`
- `on_time_lower_diff`

## Matrix Fields

Formal `matrix` results additionally expose:

- `matrix_name`
- `rows`

Each `matrix.rows[*]` keeps:

- `run_name`
- `scenario`
- `map_name`
- `kappa`
- `tf`
- `K`
- `record_count`
- `metric_name`
- `mean_metric_value`
- `std_metric_value`
- `mean_offline_time_s`
- `mean_total_time_s`
- `batch_result_path`

## Current Comparison Contract

Current repository-level `FMA` track interprets `FMA_R` as:

- `dataset_mode = root_siouxfalls_canonical_edges` for the public `SiouxFalls` compare scenario
- `variance_mode = variance_npy` when the checked-in variance file exists
- `evaluation_contract = baseline_reference_plus_reproduction_recompute`
- `time_contract = offline_is_reproduction_total_includes_reference`
- public metric: `prob_true`

Never map the current `FMA_R` public result to `competitive_ratio`.
