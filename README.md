# RSPPaperReplication

This repository is a unified replication workspace for `DDP_R`, `CTD_R`, `FMA_R`, `GP3_R`, `SEGAC_R`, `GP4_R`, and `GE_DDRL_R`. The goal is to keep one small, auditable, cross-project system with stable entrypoints, stable result contracts, and one shared dataset layer.

Upstream repositories such as `DDP/`, `CTD/`, `GP3/`, `SEGAC/`, `FMA/`, `GP4/`, and `GE_DDRL/` remain read-only audit assets. Active work happens in the paired `*_R` workspaces.

## Read First

1. [docs/IMPLEMENTATION_BASELINE.md](/F:/project/RSPPaperReplication/docs/IMPLEMENTATION_BASELINE.md)
2. [PLAN.md](/F:/project/RSPPaperReplication/PLAN.md)
3. [docs/R_PROJECTS_INDEX.md](/F:/project/RSPPaperReplication/docs/R_PROJECTS_INDEX.md)
4. [docs/R_DATASET_INDEX.md](/F:/project/RSPPaperReplication/docs/R_DATASET_INDEX.md)
5. [data/README.md](/F:/project/RSPPaperReplication/data/README.md)
6. [docs/REPOSITORY_FINAL_STATE_PLAN.md](/F:/project/RSPPaperReplication/docs/REPOSITORY_FINAL_STATE_PLAN.md)
7. [comparison/README.md](/F:/project/RSPPaperReplication/comparison/README.md)

For repository doc cleanup rules, use [docs/DOC_CLEANUP_PLAN.md](/F:/project/RSPPaperReplication/docs/DOC_CLEANUP_PLAN.md), [docs/DOC_REVIEW_STANDARD.md](/F:/project/RSPPaperReplication/docs/DOC_REVIEW_STANDARD.md), and [docs/DOC_DELETE_CANDIDATES.md](/F:/project/RSPPaperReplication/docs/DOC_DELETE_CANDIDATES.md). For retained legacy repository notes, use [docs/legacy/README.md](/F:/project/RSPPaperReplication/docs/legacy/README.md).

## Repository Spine

- `docs/`: repository-level implementation, project index, dataset index, and cleanup rules
- `comparison/`: repository-level comparison configs, runner, and outputs
- `data/`: repository-level canonical dataset registry and shared benchmark layer
- `*_R/`: maintained replication workspaces
- `*_backup_*`: audit-only rollback snapshots, never formal entrypoints

Unified runtime rules:

- Treat `scripts/` plus `configs/runs/` as the only formal entrypoints.
- Treat `artifacts/official/` as the only formal result directory.
- Treat `artifacts/tuning/` as the only tuning and comparison-support directory.
- Treat `artifacts/logs/` as the runtime log directory.
- Treat `outputs/` as legacy snapshot storage only.
- Treat `PLAN.md` as the canonical repository-level status, goal, and plan document.

## Current Overview

| Project Pair | Positioning | Current State | Formal Entry | Comparison Status |
| --- | --- | --- | --- | --- |
| `DDP/` + `DDP_R/` | DDP MATLAB baseline plus Python replication | `Partially Implemented`; canonical-root Chengdu and shared-Sioux formal paths are runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `GP3/` + `GP3_R/` | GP3 upstream audit plus Python replication | `Partially Implemented`; public Sioux, shared-Sioux, and approximate canonical-root Chengdu paths are runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `CTD/` + `CTD_R/` | CTD MATLAB baseline plus cleaned sample replication | `Partially Implemented`; maintained formal paths are the shared-Sioux single, shared batch benchmark, and matrix wrappers | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `SEGAC/` + `SEGAC_R/` | SE-GAC upstream repository plus cleaned sample replication | `Partially Implemented`; formal `single / batch / matrix` shared-Sioux paths are runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `FMA/` + `FMA_R/` | FMA upstream repository plus templated replication | `Partially Implemented`; shared-Sioux smoke, shared batch benchmark, and matrix wrappers are runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `GP4/` + `GP4_R/` | GP4 upstream repository plus cleaned Gaussian GP4 replication | `Partially Implemented`; shared-Sioux single, shared batch benchmark, and minimal matrix wrappers are runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `GE_DDRL/` + `GE_DDRL_R/` | GE-DDRL upstream repository plus cleaned training-core replication | `Partially Implemented`; shared-Sioux single, shared batch benchmark, and matrix wrappers are runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |

## Shared Dataset Direction

- `data/` is the canonical target layer.
- `data/datasets/siouxfalls/` is already populated and is the first-class shared benchmark family.
- The canonical `siouxfalls` runtime surface is the flat family directory `data/datasets/siouxfalls/`, with one maintained stochastic `edges.csv` plus `odlists.yaml`, `demand.csv`, and `meta.yaml`.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now use the simplest shared OD contract through root `odlists.yaml`: `single` reads the first OD and `multi` reads the full list.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` already prefer canonical `siouxfalls` for their public verified paths.
- `shared_eval` is now the maintained five-OD shared training and evaluation OD set for the default repository-level batch comparison surface.
- `siouxfalls_shared_v1` is now the tuned five-OD shared comparison surface that replaces the older default snapshot.
- `data/datasets/chengdu/` is now canonical-ready as a four-scenario family with `edges_topology.csv` plus one maintained scenario edge table per public Chengdu scenario.
- `DDP_R` now uses the repository-root shared `SiouxFalls` data on its maintained public path and also reads canonical-root Chengdu scenario edge tables directly.
- `GP3_R` now uses the repository-root shared `SiouxFalls` data on its maintained public path and now reads canonical-root Chengdu scenario edge tables directly while keeping an approximate public Chengdu contract.

## Environment

Run everything in the verified environment:

```bash
conda run -n wangdao python -V
```

Prefer `conda run -n wangdao ...` in automation and validation.

## Validation

Run repository structure checks after doc or layout changes:

```bash
conda run -n wangdao python -m pytest -q test_replication_layout.py
```

Run comparison tests when comparison contracts change:

```bash
conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
```

Run the default comparison batch:

```bash
conda run -n wangdao python comparison/scripts/run_all_tracks.py
```

Current comparison behavior:

- Each child project runs independently and writes its own benchmark outputs under its own `artifacts/official/benchmarks/`.
- `comparison` is now a read-only aggregator over project-side `benchmark_report.json`.
- The default shared comparison surface now treats `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` as the seven maintained sample projects.
- The default shared comparison surface now reads seven explicit shared batch benchmark reports across those seven projects, aligned to the tuned five-OD `shared_eval` OD set where applicable.
- The latest generated shared batch comparison snapshot is the maintained audited baseline in `comparison/outputs/`.
- Shared comparison timing now keeps one public field set across those seven projects: `setup_time_s`, `offline_time_s`, `online_time_s`, `train_time_s`, `decision_time_s`, and `total_time_s`, with non-applicable phases left empty.
- Shared comparison rows now also keep a unified metric label `comparison_metric_name = project_primary_metric` while preserving `task_family`, `primary_metric_name`, `native_metric_name`, `metric_direction`, and `metric_semantics`.
- Shared comparison outputs now also keep a scientific layering contract instead of one mixed total ranking: `strict_mean_std_rsp`, `shared_on_time_view`, `observation_only`, and `siouxfalls_shared_v1_all_projects` as the cross-project capability portrait.

Current shared batch snapshot:

- `DDP_R`: Mean-Std CTP shared-eval batch benchmark; public primary metric is `empirical_mean_std_objective = 11.945378855963902`, with `competitive_ratio = 1.0419925379374468` kept as the project-specific companion metric
- `CTD_R`: per-OD shared-eval aggregation benchmark over the tuned five-OD surface; public primary metric is `empirical_mean_std_objective = 12.49669616129709`, with `empirical_sota_at_T = 0.7146484375` kept as the supplementary success-rate field
- `GP3_R`: planning-style shared-eval batch benchmark; public primary metric is `empirical_mean_std_objective = 12.485936971393865`, with `max_relative_gap = 0.00858867348521367` kept as the project-specific companion metric
- `SEGAC_R`: multi-OD training and evaluation benchmark; public primary metric is `empirical_sota_at_T = 0.5453333377838135`
- `FMA_R`: non-learning multi-OD batch summary benchmark; public primary metric is `sota_lower_bound = 0.9633849617157647`, with `empirical_sota_at_T = 0.9980209918365581` kept as the empirical companion field
- `GP4_R`: Gaussian GP4 online-rollout batch benchmark; public primary metric is `empirical_sota_at_T = 0.69375`
- `GE_DDRL_R`: training-core shared-eval aggregate benchmark; `task_family = Universal` and the public anchor metric is `empirical_sota_at_T = 0.74375`

Interpret those rows with care:

- `DDP_R` is now part of the seven-project shared sample surface, but its row represents `Mean-Std CTP`; read it only when the contract is compatible and do not flatten it into a plain `Mean-Std RSP` ranking.
- `CTD_R` remains a shared-eval aggregate over repeated single-OD runs.
- `CTD_R` now keeps its `Mean-Std` primary metric separate from the supplementary post-train success-rate field, and its public row also exposes split primary versus supplementary evaluation contracts.
- `GP3_R` now stays on the `Mean-Std` surface as a planning-style `a_priori_path` method; it should not be interpreted as the same method family as sample-based `CTD_R`.
- `SEGAC_R` remains a true multi-OD training and evaluation run.
- `FMA_R` remains a non-learning multi-OD summary benchmark.
- `GP4_R` remains framework-aligned on the current formal shared path; current child traces still remain close to shortest-path behavior rather than showing a clearly different GP4 routing policy.
- `GE_DDRL_R` remains a shared-eval aggregate over repeated single-OD `training_core` runs, keeps `task_family = Universal`, and its public timing is still dominated by offline training time rather than online rollout.
- The maintained paper-facing comparison structure is now layered rather than flat: `CTD_R` plus `GP3_R` define the strict Mean-Std RSP leaderboard, `SEGAC_R` plus `GP4_R` define the shared on-time core, `GE_DDRL_R` stays visible on that same on-time view without losing its `Universal` task-family label, `FMA_R` plus `DDP_R` remain observation-only rows, and all seven rows remain visible in the capability portrait.

## Next Priorities

- Keep shrinking documentation and project entrypoints to the smallest teaching-friendly surface.
- Use `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` as the seven cleaned shared-benchmark sample projects.
- Finish runtime migration onto canonical `data/datasets/siouxfalls/` where project-local fallbacks are still lingering.
- Apply the shared `od_mode + train_ods_ref + eval_ods_ref` contract to more projects when their data shape allows it.
- Expand canonical `chengdu` consumption beyond `DDP_R` and `GP3_R` after the new root family stabilizes.
- Keep the current Chengdu adapter order explicit: `SEGAC_R -> FMA_R -> GP4_R -> GE_DDRL_R`, while `CTD_R` stays blocked on a later maintained demand contract.
- Continue reducing project-specific comparison glue by pushing clear result contracts into each `*_R` workspace.
