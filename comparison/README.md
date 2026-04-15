# Comparison Workspace

`comparison/` stores the repository-level read-only aggregation layer.

## Current Contract

- `comparison` never executes project runners.
- Each child project runs itself from `scripts/` plus `configs/runs/`.
- Each child project writes its own logs and formal benchmark outputs under its own `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- `comparison` only scans project-side `benchmark_report.json` files, validates core fields, and writes repository-level tables.
- `comparison/catalog.py` and `comparison/notebooks/comparison_dashboard.ipynb` may inspect project-side reports and generated comparison outputs, but they stay read-only and never trigger project execution.

## Shared Row Fields

Repository-level comparison rows keep these stable fields:

- `track`, `benchmark_name`, `benchmark_family`, `environment_name`
- `track_group`, `paper_role`, `maturity_level`
- `algorithm`, `project`, `variant`, `task_family`, `run_name`, `scenario`
- `origin`, `destination`, `seed`
- `metric_name`, `comparison_metric_name`, `native_metric_name`, `metric_direction`, `metric_semantics`, `metric_value`, `status`
- `primary_metric_name`, `primary_metric_value`
- `empirical_mean`, `empirical_std`, `empirical_t_alpha`, `empirical_sota_at_T`, `empirical_mean_std_objective`
- `prior_knowledge`, `output_type`, `supports_unseen_destination`, `paper_supports_unseen_destination`, `reproduction_supports_unseen_destination`, `capability_mismatch_note`, `supports_dynamic_policy`
- `project_specific_metric_name`, `project_specific_metric_value`
- `setup_time_s`, `offline_time_s`, `online_time_s`
- `train_time_s`, `decision_time_s`, `total_time_s`
- `evaluation_contract`, `primary_evaluation_contract`, `supplementary_success_eval_contract`, `time_contract`
- `config_path`, `report_path`

`comparison` now keeps one unified label `comparison_metric_name = project_primary_metric` and preserves each row's actual metric under `native_metric_name`. `task_family` and `primary_metric_name` are the first fields to read when comparing rows. `metric_direction` and `metric_semantics` make the numeric meaning explicit without flattening project-native evaluation contracts. Every shared benchmark row keeps the same public timing keys; phases that do not apply stay `null` in JSON and empty in CSV. Only one public `project_specific_metric_name/value` pair is exposed on each row; remaining diagnostics stay inside each child project's `native_metrics`. `supports_unseen_destination` is the current public reproduction fact; when that differs from the paper claim, the row must also expose `paper_supports_unseen_destination`, `reproduction_supports_unseen_destination`, and `capability_mismatch_note`.

## Default Benchmark

- Shared benchmark config: [`configs/siouxfalls_shared_v1.yaml`](configs/siouxfalls_shared_v1.yaml)
- Shared benchmark metadata: [`configs/benchmarks/siouxfalls_shared_v1.yaml`](configs/benchmarks/siouxfalls_shared_v1.yaml)
- `siouxfalls_shared_v1` is the maintained Sioux `10 + 10` shared comparison surface for the current repository baseline.
- Current main sample projects for this path: `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, `GE_DDRL_R`
- The formal comparison surface reads seven explicit shared batch benchmark reports, one from each main sample project over the maintained formal Sioux OD contract where applicable.
- The current generated snapshot is stored in [`outputs/comparison_total_table.json`](outputs/comparison_total_table.json) and the per-track JSON or CSV files under [`outputs/`](outputs/README.md).
- Each scientific layer is also exported directly as its own machine-readable total table so downstream paper/table tooling does not need to re-split `comparison_total_table.json`.
- The checked-in generated snapshot is now the maintained audited baseline for the seven-project shared sample surface.

Default read-only entrypoint:

```bash
uv run python comparison/scripts/run_all_tracks.py
```

Notebook debug entrypoint:

```bash
uv run python -m jupyter lab comparison/notebooks/comparison_dashboard.ipynb
```

## Notebook Debug Surface

- [`catalog.py`](catalog.py) scans top-level `*_R/artifacts/official/benchmarks/*/*/benchmark_report.json` files and existing `comparison/outputs/*.json` track files.
- [`notebooks/comparison_dashboard.ipynb`](notebooks/comparison_dashboard.ipynb) provides one notebook page for:
  - latest project x benchmark rows
  - latest row per project
  - benchmark status matrix with timestamps
  - cross-project benchmark comparison for a selected benchmark
  - generated comparison track snapshots
  - per-project benchmark history
- Project reports still do not carry one unified `generated_at` field, so the notebook uses filesystem modification times as the maintained "latest artifact time" proxy for project-side outputs.

Additional explicit Chengdu single-slot track:

- Track config: [`configs/chengdu_weekday_peak_single_slot_v1.yaml`](configs/chengdu_weekday_peak_single_slot_v1.yaml)
- Benchmark metadata: [`configs/benchmarks/chengdu_weekday_peak_single_slot_v1.yaml`](configs/benchmarks/chengdu_weekday_peak_single_slot_v1.yaml)
- This track aggregates one maintained `weekday_peak` single-slot project report from all seven projects and keeps CTD/FMA/GP3 approximation boundaries explicit.
- Tuned track: [`configs/chengdu_weekday_peak_single_slot_tuned_v1.yaml`](configs/chengdu_weekday_peak_single_slot_tuned_v1.yaml)
- Tuned benchmark metadata: [`configs/benchmarks/chengdu_weekday_peak_single_slot_tuned_v1.yaml`](configs/benchmarks/chengdu_weekday_peak_single_slot_tuned_v1.yaml)
- Final winner track: [`configs/chengdu_weekday_peak_single_slot_final_v1.yaml`](configs/chengdu_weekday_peak_single_slot_final_v1.yaml)
- Final winner benchmark metadata: [`configs/benchmarks/chengdu_weekday_peak_single_slot_final_v1.yaml`](configs/benchmarks/chengdu_weekday_peak_single_slot_final_v1.yaml)
- The final winner track keeps `DDP_R` / `GP3_R` / `CTD_R` on official rows and lifts `SEGAC_R` / `FMA_R` / `GP4_R` / `GE_DDRL_R` from their tuned winner rows so the repository has one paper-facing public single-slot summary table in the same machine-readable shape as the other tracks.

Additional Chengdu supplementary multi-OD track:

- Track config: [`configs/chengdu_weekday_peak_multi_od_v1.yaml`](configs/chengdu_weekday_peak_multi_od_v1.yaml)
- Benchmark metadata: [`configs/benchmarks/chengdu_weekday_peak_multi_od_v1.yaml`](configs/benchmarks/chengdu_weekday_peak_multi_od_v1.yaml)
- This track defines the retained Chengdu weekday-peak 100-OD supplementary surface over `shared_eval_100 -> shared_eval_100`.
- Treat this as a supplementary comparison surface backed by per-project legacy configs; checked-in comparison outputs should only be generated after all relevant project-side reports exist.

## Report Selection Rules

- Leaf project reports are still the default comparison input.
- The default shared track uses explicit `report_paths` instead of broad globs so only the formal shared batch benchmark reports are admitted.
- Aggregate project reports such as matrix-level benchmark summaries are skipped by default.
- Set `include_aggregate_reports: true` only when a track is intentionally built on project-level aggregate benchmark reports, such as the current shared batch comparison surface.
- Missing project reports are hard failures.
- This surface now keeps one shared comparison label `project_primary_metric`, but different projects can expose different `primary_metric_name` values on the same benchmark family.
- Read `task_family`, `primary_metric_name`, `native_metric_name`, `metric_direction`, and `metric_semantics` before comparing values.

## Scientific Layering

- `comparison_total_table.json` now exposes a layered structure instead of a mixed seven-project total ranking.
- Strict leaderboard `strict_mean_std_rsp`: `CTD_R`, `GP3_R`
- Shared on-time view `shared_on_time_view`: `SEGAC_R`, `GP4_R`, `GE_DDRL_R`
- Observation group `observation_only`: `FMA_R`, `DDP_R`
- Capability portrait `siouxfalls_shared_v1_all_projects`: all seven projects, compared only on capability fields such as `task_family`, `prior_knowledge`, `output_type`, `supports_dynamic_policy`, `supports_unseen_destination`, `paper_supports_unseen_destination`, `reproduction_supports_unseen_destination`, `capability_mismatch_note`, `primary_metric_name`, `evaluation_contract`, and `time_contract`
- Use [`docs/siouxfalls_shared_scientific_audit.md`](docs/siouxfalls_shared_scientific_audit.md) for the compact evidence matrix behind that grouping.

Current shared batch snapshot:

- `CTD_R`: `task_family = Mean-Std`; split-contract aggregate benchmark over repeated per-OD CTD runs
- `DDP_R`: `task_family = CTP`; merged split-contract batch benchmark over DDP policy fit plus Monte Carlo evaluation
- `GP3_R`: `task_family = Mean-Std`; planning-style merged split-contract batch benchmark over GP3 exact solve plus Gaussian path rollout evaluation
- `SEGAC_R`: `task_family = SOTA`; multi-OD training and evaluation benchmark
- `FMA_R`: `task_family = Bound/Approximation`; non-learning batch summary benchmark
- `GP4_R`: `task_family = SOTA`; Gaussian GP4 online-rollout batch benchmark
- `GE_DDRL_R`: `task_family = Universal`; training-core split train/eval benchmark and also a supplementary source for other paper tables

Interpret those rows with their contracts:

- `DDP_R` batch is a `Mean-Std CTP` row. Its public primary metric is `empirical_mean_std_objective` over successful trajectories only, while `competitive_ratio` remains the single DDP-specific companion metric and `failure_rate` plus penalized-failure summaries stay as audit fields. Do not read it as if it were the same task contract as plain `Mean-Std` RSP rows.
- `CTD_R` batch records `shared_train_10 -> shared_eval_10` and aggregates repeated single-OD child runs over that split contract. Its formal primary metric is the equal-weight mean of child `empirical_mean + zeta * empirical_std`, while `empirical_sota_at_T` stays supplementary.
- `GP3_R` batch is a planning-style `Mean-Std` row. Its public primary metric is `empirical_mean_std_objective`, but its output stays `a_priori_path` and its public companion metric is `max_relative_gap` rather than a learning-progress field.
- `SEGAC_R` batch is a true multi-OD training and evaluation run. The paper claims destination generalization, but the current shared reproduction does not validate unseen-destination support on the public row, so comparison keeps that mismatch explicit.
- `FMA_R` batch records the split contract but currently publishes an eval-side summary only; it keeps `sota_lower_bound` as its public primary metric and also exposes `empirical_sota_at_T` plus one public bound-gap field.
- `GP4_R` batch records the split contract but currently publishes an eval-side summary only; it keeps `empirical_sota_at_T` as its public primary metric and also exposes `empirical_mean`, `empirical_std`, and `backbone_sample_count`.
- `GE_DDRL_R` batch keeps `task_family = Universal` while exposing `empirical_sota_at_T`, `empirical_mean`, `empirical_std`, `empirical_t_alpha`, and one public distribution-training-loss field. It participates in the shared on-time view without changing its primary task-family label.
- `GP4_R` no longer stays at `1.0` after the canonical root variance update; the current tuned five-OD shared snapshot is `0.69375`, and the maintained child traces still remain close to shortest-path behavior rather than showing a clearly different public routing policy.

## Outputs

Generated outputs are written under [`outputs/`](./outputs/README.md):

- track-level JSON and CSV
- track-level manifest JSON
- optional track summary JSON and CSV
- `comparison_index.json`
- `comparison_total_table.json`
- `comparison_total_table.csv`
- `comparison_total_table_strict_mean_std_rsp.json`
- `comparison_total_table_strict_mean_std_rsp.csv`
- `comparison_total_table_shared_on_time_view.json`
- `comparison_total_table_shared_on_time_view.csv`
- `comparison_total_table_observation_only.json`
- `comparison_total_table_observation_only.csv`
- `comparison_total_table_capability_portrait.json`
- `comparison_total_table_capability_portrait.csv`

## Validation

```bash
uv run python -m pytest -q comparison/tests/test_catalog.py comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
uv run python comparison/scripts/run_all_tracks.py
```
