# Comparison Workspace

`comparison/` stores the repository-level read-only aggregation layer.

## Current Contract

- `comparison` never executes project runners.
- Each child project runs itself from `scripts/` plus `configs/runs/`.
- Each child project writes its own logs and formal benchmark outputs under its own `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- `comparison` only scans project-side `benchmark_report.json` files, validates core fields, and writes repository-level tables.

## Shared Row Fields

Repository-level comparison rows keep these stable fields:

- `track`, `benchmark_name`, `benchmark_family`, `environment_name`
- `track_group`, `paper_role`, `maturity_level`
- `algorithm`, `project`, `variant`, `run_name`, `scenario`
- `origin`, `destination`, `seed`
- `metric_name`, `comparison_metric_name`, `native_metric_name`, `metric_direction`, `metric_semantics`, `metric_value`, `status`
- `setup_time_s`, `offline_time_s`, `online_time_s`
- `train_time_s`, `decision_time_s`, `total_time_s`
- `evaluation_contract`, `time_contract`
- `config_path`, `report_path`

`comparison` now keeps one unified label `comparison_metric_name = project_primary_metric` and preserves each row's actual metric under `native_metric_name`. `metric_direction` and `metric_semantics` make the numeric meaning explicit without flattening project-native evaluation contracts. Every shared benchmark row keeps the same public timing keys; phases that do not apply stay `null` in JSON and empty in CSV. Project-specific details stay inside each child project's `native_metrics`.

## Default Benchmark

- Shared benchmark config: [`configs/siouxfalls_shared_v1.yaml`](/F:/project/RSPPaperReplication/comparison/configs/siouxfalls_shared_v1.yaml)
- Shared benchmark metadata: [`configs/benchmarks/siouxfalls_shared_v1.yaml`](/F:/project/RSPPaperReplication/comparison/configs/benchmarks/siouxfalls_shared_v1.yaml)
- Current main sample projects for this path: `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, `GE_DDRL_R`
- The formal comparison surface reads five explicit shared batch benchmark reports, one from each main sample project over the same `shared_eval` OD set where applicable.
- The current generated snapshot is stored in [`outputs/comparison_total_table.json`](/F:/project/RSPPaperReplication/comparison/outputs/comparison_total_table.json) and [`outputs/comparison_review.md`](/F:/project/RSPPaperReplication/comparison/outputs/comparison_review.md).

Default read-only entrypoint:

```bash
conda run -n wangdao python comparison/scripts/run_all_tracks.py
```

## Report Selection Rules

- Leaf project reports are still the default comparison input.
- The default shared track uses explicit `report_paths` instead of broad globs so only the formal shared batch benchmark reports are admitted.
- Aggregate project reports such as matrix-level benchmark summaries are skipped by default.
- Set `include_aggregate_reports: true` only when a track is intentionally built on project-level aggregate benchmark reports, such as the current shared batch comparison surface.
- Missing project reports are hard failures.
- This surface now keeps one public metric family across all five sample rows: `on_time_rate`.
- Read `comparison_metric_name` as the shared label only; read `native_metric_name`, `metric_direction`, and `metric_semantics` before comparing values.

Current shared batch snapshot:

- `CTD_R`: shared-eval aggregate benchmark over repeated per-OD CTD runs; latest `on_time_rate = 0.7431640625`
- `SEGAC_R`: multi-OD training and evaluation benchmark; latest `on_time_rate = 0.273333340883255`
- `FMA_R`: non-learning batch summary benchmark; latest `on_time_rate = 0.835`
- `GP4_R`: Gaussian GP4 online-rollout batch benchmark; latest `on_time_rate = 0.71875`
- `GE_DDRL_R`: training-core shared-eval aggregate benchmark; latest `on_time_rate = 0.7734375`

Interpret those rows with their contracts:

- `CTD_R` batch is an aggregate over repeated single-OD runs on the shared eval set.
- `SEGAC_R` batch is a true multi-OD training and evaluation run.
- `FMA_R` batch is a non-learning multi-OD summary and keeps `offline_time_s` and `total_time_s` on the reference-plus-reproduction path.
- `GP4_R` batch is an aggregate over repeated single-OD Gaussian GP4 rollouts and keeps `offline_time_s` aligned to setup because the maintained path has no training phase.
- `GE_DDRL_R` batch is an aggregate over repeated single-OD `training_core` runs and keeps `offline_time_s` dominated by training time on the maintained path.
- `GP4_R` no longer stays at `1.0` after the canonical root variance update; the current formal shared snapshot is `0.71875`, and the maintained child traces still remain close to shortest-path behavior rather than showing a clearly different public routing policy.

## Outputs

Generated outputs are written under [`outputs/`](./outputs/README.md):

- track-level JSON and CSV
- track-level manifest JSON
- optional track summary JSON and CSV
- `comparison_index.json`
- `comparison_review.md`
- `comparison_total_table.json`
- `comparison_total_table.csv`
- `comparison_total_review.md`

## Validation

```bash
conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
conda run -n wangdao python comparison/scripts/run_all_tracks.py
```
