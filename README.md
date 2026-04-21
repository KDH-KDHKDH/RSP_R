# RSPPaperReplication

This repository is a unified replication workspace for `DDP_R`, `CTD_R`, `FMA_R`, `GP3_R`, `SEGAC_R`, `GP4_R`, and `GE_DDRL_R`. The goal is to keep one small, auditable, cross-project system with stable entrypoints, stable result contracts, and one shared dataset layer.

Upstream repositories such as `DDP/`, `CTD/`, `GP3/`, `SEGAC/`, `FMA/`, `GP4/`, and `GE_DDRL/` remain read-only audit assets. Active work happens in the paired `*_R` workspaces.

## Read First

1. [docs/IMPLEMENTATION_BASELINE.md](docs/IMPLEMENTATION_BASELINE.md)
2. [guide.md](guide.md)
3. [PLAN.md](PLAN.md)
4. [docs/R_PROJECTS_INDEX.md](docs/R_PROJECTS_INDEX.md)
5. [docs/R_DATASET_INDEX.md](docs/R_DATASET_INDEX.md)
6. [data/README.md](data/README.md)
7. [docs/REPOSITORY_FINAL_STATE_PLAN.md](docs/REPOSITORY_FINAL_STATE_PLAN.md)
8. [comparison/README.md](comparison/README.md)
9. [docs/UV_ENVIRONMENT.md](docs/UV_ENVIRONMENT.md)
10. [frontend/README.md](frontend/README.md)

For repository doc cleanup rules, use [docs/DOC_CLEANUP_PLAN.md](docs/DOC_CLEANUP_PLAN.md), [docs/DOC_REVIEW_STANDARD.md](docs/DOC_REVIEW_STANDARD.md), and [docs/DOC_DELETE_CANDIDATES.md](docs/DOC_DELETE_CANDIDATES.md). For retained legacy repository notes, use [docs/legacy/README.md](docs/legacy/README.md).

## Repository Spine

- `docs/`: repository-level implementation, project index, dataset index, and cleanup rules
- `comparison/`: repository-level comparison configs, live result catalog, notebook debug surface, runner, and outputs
- `frontend/`: repository-root static result explorer driven by map configs and official benchmark outputs
- `data/`: repository-level canonical dataset registry and shared benchmark layer
- `*_R/`: maintained replication workspaces
- `*_backup_*`: audit-only rollback snapshots, never formal entrypoints

Unified runtime rules:

- Treat each maintained project's `scripts/` plus `configs/runs/` as the only formal runtime entrypoints.
- Treat `artifacts/official/` as the only formal result directory.
- Treat `artifacts/tuning/` as the only tuning and comparison-support directory.
- Treat `artifacts/logs/` as the runtime log directory.
- Treat `outputs/` as legacy snapshot storage only.
- Treat `guide.md` as the canonical current-execution document.
- Treat `PLAN.md` as the canonical repository-level phase and milestone document.

Repository-level script boundary:

- The repository root no longer maintains one-click batch launchers.
- Root `scripts/` is reserved for repository utilities such as dataset preparation.
- Cross-project execution now uses the per-project direct command index in [`guide.md`](guide.md).

## Current Overview

| Project Pair | Positioning | Current State | Formal Entry | Comparison Status |
| --- | --- | --- | --- | --- |
| `DDP/` + `DDP_R/` | DDP MATLAB baseline plus Python replication | `Partially Implemented`; canonical-root Chengdu and shared-Sioux formal paths are runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `GP3/` + `GP3_R/` | GP3 upstream audit plus Python replication | `Partially Implemented`; public Sioux, shared-Sioux, and approximate canonical-root Chengdu paths are runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `CTD/` + `CTD_R/` | CTD MATLAB baseline plus cleaned sample replication | `Partially Implemented`; shared-Sioux paths are runnable and a Chengdu weekday-peak single-slot public path is now runnable through sparse demand plus a LET surrogate reference | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `SEGAC/` + `SEGAC_R/` | SE-GAC upstream repository plus cleaned sample replication | `Partially Implemented`; shared-Sioux paths are runnable and a Chengdu weekday-peak single-slot public path is now runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `FMA/` + `FMA_R/` | FMA upstream repository plus templated replication | `Partially Implemented`; shared-Sioux paths are runnable and a Chengdu weekday-peak single-slot public path is now runnable through a public LET surrogate baseline | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `GP4/` + `GP4_R/` | GP4 upstream repository plus cleaned Gaussian GP4 replication | `Partially Implemented`; shared-Sioux paths are runnable and a Chengdu weekday-peak single-slot public path is now runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |
| `GE_DDRL/` + `GE_DDRL_R/` | GE-DDRL upstream repository plus cleaned training-core replication | `Partially Implemented`; shared-Sioux paths are runnable and a Chengdu weekday-peak single-slot public path is now runnable | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | `shared-main-sample` |

## Shared Dataset Direction

- `data/` is the canonical target layer.
- `data/datasets/siouxfalls/` is already populated and is the first-class shared benchmark family.
- The canonical `siouxfalls` runtime surface is the flat family directory `data/datasets/siouxfalls/`, with one maintained stochastic `edges.csv` plus `odlists.yaml`, `demand.csv`, and `meta.yaml`.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now use the simplest shared OD contract through root `odlists.yaml`: `single` reads the first OD and `multi` reads the full list.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` already prefer canonical `siouxfalls` for their public verified paths.
- `shared_train_10` plus `shared_eval_10` are now the maintained formal Sioux OD sets for the default repository-level batch comparison surface.
- `siouxfalls_shared_v1` is now the maintained Sioux `10 + 10` shared comparison surface that replaces the older mixed-destination snapshots.
- `data/datasets/chengdu/` is now canonical-ready as a four-scenario family with retained root compatibility tables and preferred scenario-flat runtime directories such as `weekday_peak/`.
- `data/datasets/chengdu/weekday_peak/demand.csv` is the maintained sparse public demand contract for the current single-slot Chengdu path, with the root copy retained as a compatibility alias.
- All seven maintained `*_R` projects now also retain a supplementary `Chengdu weekday_peak multi_od` config surface under `configs/legacy/`, using `shared_eval_100 -> shared_eval_100` as the current cross-project supplemental OD contract.
- `data/datasets/anaheim/` is now a canonical-ready expansion family with one flat runtime surface and one maintained near-all-to-one `50 + 50` OD contract.
- All seven top-level maintained Anaheim batch configs now record `shared_train_50 -> shared_eval_50`.
- `DDP_R`, `GP3_R`, and `FMA_R` now materialize that contract as a merged `100`-OD public batch surface.
- `CTD_R` aggregates that same merged `100`-OD surface through repeated single-OD child runs.
- `SEGAC_R` now materializes `train/eval` splits as repeated single-OD child runs and aggregates them at the batch root.
- `GE_DDRL_R` now materializes a GE-specific grouped single-destination split contract derived from the same `100`-OD source pool.
- `GE_DDRL_R` batch reports now also keep separate train-side and eval-side after-load evaluation summaries before one unified aggregate metric is published.
- `GP4_R` now also materializes the same split contract as a merged `100`-OD public batch surface.
- `SEGAC_R` maintained batch runs on `SiouxFalls / Anaheim / Chengdu` now all request `cuda` for training and keep loaded-model online evaluation on `cpu`.
- `GP3_R` maintained `SiouxFalls / Anaheim / Chengdu` runs now request `cuosqp` by default for OSQP CUDA-backed QP solve acceleration; this is a solver-device path, not model training.
- `CTD_R` maintained single and batch runs now use YAML-first layered configs and a torch-backed training core that can request `cuda` for training while keeping online evaluation on `cpu`.
- All seven maintained `*_R` projects now retain a supplementary public `Chengdu weekday_peak single_slot` path on the canonical root family.

## Environment

Run everything from the repository-root `uv` environment:

```bash
uv sync --python 3.12 --group dev
uv run python -V
```

Prefer `uv run ...` in automation and validation.
The maintained environment label in benchmark metadata is now `uv-py312`.
The root `dev` group now also carries `jupyterlab` plus `ipykernel` for the maintained comparison notebook workflow.
For the current maintained `SiouxFalls / Anaheim / Chengdu` training paths, `CTD_R`, `SEGAC_R`, and `GE_DDRL_R` now request `cuda` explicitly and keep loaded-model online evaluation on `cpu`; if `cuda` is unavailable, their result rows must still record `requested_device = cuda` and `resolved_device = cpu`.
`GP3_R` maintained presets now default to `solver_backend = cuosqp`; when the OSQP CUDA backend is unavailable, the run falls back to builtin OSQP and records `solver_backend_resolved = osqp`, `requested_device = cuda`, and `resolved_device = cpu`.

## Validation

Run repository structure checks after doc or layout changes:

```bash
uv run python -m pytest -q test_replication_layout.py
```

Run comparison tests when comparison contracts change:

```bash
uv run python -m pytest -q comparison/tests/test_catalog.py comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
```

Run the default comparison batch:

```bash
uv run python comparison/scripts/run_all_tracks.py
```

Launch the maintained comparison notebook:

```bash
uv run python -m jupyter lab comparison/notebooks/comparison_dashboard.ipynb
```

Build and serve the maintained frontend explorer:

```bash
uv run python frontend/scripts/build_frontend_bundle.py
uv run python frontend/scripts/serve.py
```

Current comparison behavior:

- Each child project runs independently and writes its own benchmark outputs under its own `artifacts/official/benchmarks/`.
- `comparison` is now a read-only aggregator over project-side `benchmark_report.json`.
- `frontend/` is now a separate read-only presentation layer over official benchmark outputs; it does not execute child runners and currently enables the `SiouxFalls` explorer surface first.
- `comparison/catalog.py` now also scans top-level project benchmark reports and existing `comparison/outputs/*.json` files for notebook-side debugging and artifact lookup.
- `comparison/notebooks/comparison_dashboard.ipynb` now provides a one-page read-only debug surface for latest project results, per-benchmark status matrices, comparison track timestamps, and per-project history.
- The default shared comparison surface now treats `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` as the seven maintained sample projects.
- The default shared comparison surface now reads seven explicit shared batch benchmark reports across those seven projects, aligned to the maintained Sioux `10 + 10` contract where applicable.
- The latest generated shared batch comparison snapshot is the maintained audited baseline in `comparison/outputs/`.
- `comparison/configs/chengdu_weekday_peak_multi_od_v1.yaml` now defines the repository-level supplementary Chengdu 100-OD track over `shared_eval_100`; checked-in outputs should only be generated after all relevant project-side reports exist.
- Shared comparison timing now keeps one public field set across those seven projects: `setup_time_s`, `offline_time_s`, `online_time_s`, `train_time_s`, `decision_time_s`, and `total_time_s`, with non-applicable phases left empty.
- Shared comparison rows now also keep a unified metric label `comparison_metric_name = project_primary_metric` while preserving `task_family`, `primary_metric_name`, `native_metric_name`, `metric_direction`, and `metric_semantics`.
- Shared comparison outputs now also keep a scientific layering contract instead of one mixed total ranking: `strict_mean_std_rsp`, `shared_on_time_view`, `observation_only`, and `siouxfalls_shared_v1_all_projects` as the cross-project capability portrait.

Current shared batch snapshot:

- The checked-in snapshot is in transition because the maintained `SiouxFalls shared v1` contract has moved from the old five-OD mixed-destination surface to the new `10 + 10` all-to-one contract.
- `DDP_R`, `GP3_R`, and `FMA_R` now materialize `shared_train_10 + shared_eval_10` on their maintained shared batch surfaces for a `20`-OD public contract.
- `CTD_R` now aggregates that same merged `20`-OD surface through repeated single-OD child runs on its maintained shared batch path.
- All seven top-level maintained Sioux batch configs now record `shared_train_10 -> shared_eval_10`.
- `DDP_R`, `GP3_R`, and `FMA_R` materialize that contract as a merged `20`-OD public batch surface.
- `CTD_R` aggregates that same merged `20`-OD surface through repeated single-OD child runs.
- `SEGAC_R` now aggregates `SiouxFalls` split train/eval through repeated upstream-style single-OD runs, while `GE_DDRL_R` keeps a learned split-contract path and Anaheim now switches to a grouped single-destination split contract.
- `GP4_R` now also materializes the same split contract as a merged `20`-OD public batch surface.
- Do not treat the last checked-in `SiouxFalls` numeric snapshot as the final paper table after this contract change; rerun and rebuild comparison outputs first.

Interpret those rows with care:

- `DDP_R` is now part of the seven-project shared sample surface, but its row represents `Mean-Std CTP`; read it only when the contract is compatible and do not flatten it into a plain `Mean-Std RSP` ranking.
- `CTD_R` remains a shared-eval aggregate over repeated single-OD runs.
- `CTD_R` now keeps its `Mean-Std` primary metric separate from the supplementary post-train success-rate field, and its public row also exposes split primary versus supplementary evaluation contracts.
- `GP3_R` now stays on the `Mean-Std` surface as a planning-style `a_priori_path` method; it should not be interpreted as the same method family as sample-based `CTD_R`.
- `SEGAC_R` public batch row is now an outer aggregate over repeated upstream-style single-OD runs; it is no longer described as one shared multi-OD learner.
- `FMA_R` remains a non-learning multi-OD summary benchmark.
- `GP4_R` remains framework-aligned on the current formal shared path; current child traces still remain close to shortest-path behavior rather than showing a clearly different GP4 routing policy.
- `GE_DDRL_R` remains a shared-eval aggregate over repeated single-OD `training_core` runs, keeps `task_family = Universal`, and its public timing is still dominated by offline training time rather than online rollout.
- `GE_DDRL_R` keeps supplementary unseen-OD audit fields on the maintained `SiouxFalls` surface; `SEGAC_R` now keeps the paper-versus-reproduction capability gap explicit without claiming maintained unseen-OD validation on the public batch row.
- `CTD_R`, `SEGAC_R`, and `GE_DDRL_R` now have maintained GPU-training paths in this repository; `DDP_R`, `GP3_R`, `FMA_R`, and `GP4_R` should continue to be interpreted as CPU paths unless their algorithms are genuinely rewritten.
- The maintained paper-facing comparison structure is now layered rather than flat: `CTD_R` plus `GP3_R` define the strict Mean-Std RSP leaderboard, `SEGAC_R` plus `GP4_R` define the shared on-time core, `GE_DDRL_R` stays visible on that same on-time view without losing its `Universal` task-family label, `FMA_R` plus `DDP_R` remain observation-only rows, and all seven rows remain visible in the capability portrait.

## Next Priorities

- Convert the current engineering state into one thesis-ready benchmark package with:
  - `SiouxFalls` as the primary shared benchmark
  - `Anaheim` as the secondary main benchmark
  - `Chengdu` as a supplementary benchmark surface for the subset of algorithms with credible public paths
- Keep shrinking documentation and project entrypoints to the smallest teaching-friendly surface.
- Use `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` as the seven cleaned shared-benchmark sample projects.
- Finish runtime migration onto canonical `data/datasets/siouxfalls/` where project-local fallbacks are still lingering.
- Apply the shared `od_mode + train_ods_ref + eval_ods_ref` contract to more projects when their data shape allows it.
- Keep `SiouxFalls` as the default shared benchmark and `Anaheim` as the medium-scale thesis main benchmark.
- Keep `Chengdu` explicit as a supplementary paper-facing evidence surface without hiding approximation boundaries.
- Continue reducing project-specific comparison glue by pushing clear result contracts into each `*_R` workspace.
