# Comparison Workspace

`comparison/` stores the repository-level read-only aggregation layer.

当前维护中的人读查看入口：

- `comparison/notebooks/comparison_dashboard.ipynb`

该 notebook 现在是主要查看面。它直接读取项目侧 `benchmark_report.json` 与 `result.json`，并只保留两个正式 benchmark 面：

- `siouxfalls_shared_v1 / sioux_shared_benchmark_batch`
- `anaheim_shared_50x50_v1 / anaheim_shared_50x50_batch`

当前 notebook 会提供这些中文视图：

- 指标清单
- 最新正式结果
- 同类算法比较
- 综合能力画像
- 单算法跨数据集概览
- 单条结果下钻

并将当前视图导出到 `comparison/outputs/view/` 的分层目录中。

## Current Contract

- `comparison` never executes project runners.
- Each child project runs itself from `scripts/` plus `configs/runs/`.
- Each child project writes its own logs and formal benchmark outputs under its own `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- `comparison` 只扫描项目侧结果产物；它不执行子项目 runner。
- 根级 `frontend/` 可以复用这些官方结果做用户查看面，但 `frontend/` 也必须保持只读，不得把 `comparison` 或子项目 runner 重新包成执行器。
- `comparison/catalog.py` 提供只读扫描和表构造逻辑。
- `comparison/notebooks/comparison_dashboard.ipynb` 是当前主要人读查看面。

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

Notebook 启动命令：

```bash
uv run python -m jupyter lab comparison/notebooks/comparison_dashboard.ipynb
```

## Notebook 视图

- [`catalog.py`](catalog.py) 直接扫描 `*_R/artifacts/official/benchmarks/*/*/benchmark_report.json` 与 `result.json`。
- [`notebooks/comparison_dashboard.ipynb`](notebooks/comparison_dashboard.ipynb) 是当前单一维护中的查看 notebook。
- notebook 现在只保留两个正式结果面，不再混入 smoke、matrix、single compare、probe 和历史调参 run。
- 该 notebook 的重点是“看结果”，不是“生成复杂 track 产物”：
  - 先看指标清单，保留不同原生指标的真实差异
  - 再看正式结果总览与同类算法比较
  - 再看综合能力画像与单算法跨数据集概览
  - 最后按需下钻到项目自己的 `result.json`
- 项目产物仍没有统一 `generated_at` 字段，因此当前视图继续用文件修改时间作为“最新结果时间”的代理。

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
- `SEGAC_R`: `task_family = SOTA`; upstream-style single-OD training aggregated at batch level
- `FMA_R`: `task_family = Bound/Approximation`; non-learning batch summary benchmark
- `GP4_R`: `task_family = SOTA`; Gaussian GP4 online-rollout batch benchmark
- `GE_DDRL_R`: `task_family = Universal`; training-core split train/eval benchmark and also a supplementary source for other paper tables

Interpret those rows with their contracts:

- `DDP_R` batch is a `Mean-Std CTP` row. Its public primary metric is `empirical_mean_std_objective` over successful trajectories only, while `competitive_ratio` remains the single DDP-specific companion metric and `failure_rate` plus penalized-failure summaries stay as audit fields. Do not read it as if it were the same task contract as plain `Mean-Std` RSP rows.
- `CTD_R` batch records `shared_train_10 -> shared_eval_10` and aggregates repeated single-OD child runs over that split contract. Its formal primary metric is the equal-weight mean of child `empirical_mean + zeta * empirical_std`, while `empirical_sota_at_T` stays supplementary.
- `GP3_R` batch is a planning-style `Mean-Std` row. Its public primary metric is `empirical_mean_std_objective`, but its output stays `a_priori_path` and its public companion metric is `max_relative_gap` rather than a learning-progress field.
- `SEGAC_R` batch is now an outer aggregate over repeated upstream-style single-OD runs. The paper claims destination generalization, but the current maintained public reproduction does not validate unseen-destination support on the batch row, so comparison keeps that mismatch explicit.
- `FMA_R` batch records the split contract but currently publishes an eval-side summary only; it keeps `sota_lower_bound` as its public primary metric and also exposes `empirical_sota_at_T` plus one public bound-gap field.
- `GP4_R` batch records the split contract but currently publishes an eval-side summary only; it keeps `empirical_sota_at_T` as its public primary metric and also exposes `empirical_mean`, `empirical_std`, and `backbone_sample_count`.
- `GE_DDRL_R` batch keeps `task_family = Universal` while exposing `empirical_sota_at_T`, `empirical_mean`, `empirical_std`, `empirical_t_alpha`, and one public distribution-training-loss field. It participates in the shared on-time view without changing its primary task-family label.
- `GP4_R` no longer stays at `1.0` after the canonical root variance update; the current tuned five-OD shared snapshot is `0.69375`, and the maintained child traces still remain close to shortest-path behavior rather than showing a clearly different public routing policy.

## Outputs

当前 notebook 导出的查看结果统一写到 [`outputs/view/`](./outputs/README.md)：

- `00_元数据/`
- `01_总体视图/`
- `02_同类算法比较/`
- `03_单算法跨数据集/`
- `04_结果总览/`

旧的 track 风格输出已经清理，不再作为当前主要查看面。

## Validation

```bash
uv run python -m pytest -q comparison/tests/test_catalog.py comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
uv run python comparison/scripts/run_all_tracks.py
```
