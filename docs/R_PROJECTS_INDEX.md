# `*_R` Projects Index

Use this page as the unified index for every replication directory whose name ends with `R`.

Read first:
1. [IMPLEMENTATION_BASELINE.md](IMPLEMENTATION_BASELINE.md)
2. [R_DATASET_INDEX.md](R_DATASET_INDEX.md)

## Project Matrix

| Project | Positioning | Current Rating | Formal Entry | Config Format | Scientific Placement | Legacy Boundary |
| --- | --- | --- | --- | --- | --- | --- |
| `DDP_R` | Main Python replication directory for DDP | `Partially Implemented` | `scripts/run_batch.py` | Layered YAML | `observation_only`; Mean-Std CTP row, not strict Mean-Std RSP | `configs/legacy/` holds smoke, matrix, and supplementary Chengdu paths |
| `CTD_R` | Lightweight shared-dataset CTD sample project | `Partially Implemented` | `scripts/run_batch.py` | Layered YAML | `strict_mean_std_rsp` | `configs/legacy/` holds smoke, matrix, and supplementary Chengdu paths |
| `FMA_R` | Shared-dataset FMA/RFMA comparison workspace | `Partially Implemented` | `scripts/run_batch.py` | Layered YAML | `observation_only`; lower-bound row, not strict SOTA | `configs/legacy/` holds smoke, matrix, and supplementary Chengdu paths |
| `GP3_R` | Main GP3 Python replication and dual-source audit directory | `Partially Implemented` | `scripts/run_batch.py` | Layered YAML | `strict_mean_std_rsp`; planning-style `a_priori_path` row | `configs/legacy/` holds simple/public smoke plus supplementary Chengdu paths |
| `SEGAC_R` | Templated replication directory for SE-GAC | `Partially Implemented` | `scripts/run_batch.py` | Layered YAML | `shared_on_time_view`; paper claims unseen-destination support but current public reproduction keeps that capability gap explicit | `configs/legacy/` holds smoke, matrix, and supplementary Chengdu paths |
| `GP4_R` | Gaussian GP4 shared-benchmark sample workspace | `Partially Implemented` | `scripts/run_batch.py` | Layered YAML | `shared_on_time_view` | `configs/legacy/` holds smoke, matrix, and supplementary Chengdu paths; `GP4/` stays read-only |
| `GE_DDRL_R` | Shared-benchmark GE-DDRL training-core sample workspace | `Partially Implemented` | `scripts/run_batch.py` | Layered YAML | `shared_on_time_view` with explicit `Universal` primary-task emphasis in the portrait layer | `configs/legacy/` holds smoke, matrix, supplementary Chengdu paths, and the old shared preset |

## Current Progress Snapshot

- All seven `*_R` projects now keep only `SiouxFalls` and `Anaheim` batch configs in top-level `configs/`.
- Smoke, matrix, Chengdu, and historical compatibility configs have been moved into per-project `configs/legacy/`.
- All maintained projects can emit project-side benchmark reports for repository-level aggregation.
- The formal `SiouxFalls` contract is now `shared_train_10 -> shared_eval_10` across all seven top-level batch scenarios.
- The formal `Anaheim` contract is now `shared_train_50 -> shared_eval_50` across all seven top-level batch scenarios.
- `DDP_R` and `GP3_R` materialize those split contracts as merged `20`-OD / `100`-OD public batch surfaces.
- `CTD_R` aggregates the same split contracts through repeated single-OD child runs, `SEGAC_R` now aggregates them through repeated upstream-style single-OD runs grouped by split, `FMA_R` plus `GP4_R` now materialize merged train+eval batch surfaces directly, and `GE_DDRL_R` now uses a GE-specific grouped single-destination split contract on Anaheim.
- `GE_DDRL_R` public batch rows now also keep train-side and eval-side after-load evaluation summaries separately before the unified aggregate metric is emitted.
- `Chengdu weekday_peak single_slot` and `multi_od` remain supplementary legacy surfaces rather than top-level maintained formal configs.
- The maintained shared comparison surface remains explicitly layered as `strict_mean_std_rsp`, `shared_on_time_view`, `observation_only`, plus one all-project capability portrait.
- `SEGAC_R` matrix support is implemented rather than left as a placeholder path.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now consume the repository-root shared dataset in their maintained runtime paths.
- The latest generated shared batch snapshot reports one row per main sample project in `comparison/outputs/comparison_total_table.json`.

## Current Audit Snapshot

- `CTD_R`: paper / original repo / reproduction all support keeping it on the strict Mean-Std RSP leaderboard.
- `GP3_R`: paper and original code use a relative gap from upper/lower bounds; the public reproduction row now exposes `relative_gap / max_relative_gap` instead of the previous ambiguous `final_gap / max_final_gap`.
- `SEGAC_R`: paper and upstream code remain aligned as a SOTA actor-critic style policy-learning row, while the maintained batch surface is now explicitly documented as per-OD single-run aggregation rather than a shared multi-OD learner.
- `GP4_R`: paper and upstream code remain aligned as a Gaussian-process SOTA dynamic-policy row.
- `GE_DDRL_R`: paper and upstream code remain aligned as a universal distribution-model row; strict comparison stays on SOTA while capability portrait separately marks unseen-destination support.
- `FMA_R`: paper and upstream code stay aligned on lower-bound semantics; keep it visible only in the observation group.
- `DDP_R`: paper and upstream code stay aligned on Mean-Std CTP plus decision-list dynamic policy; keep it visible only in the observation group.

## Current Working Goal

- Keep `SiouxFalls` as the default shared benchmark across the repository.
- Use `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` as the style and contract reference for maintained shared-benchmark work.
- Simplify each remaining project by removing unnecessary formal-path compatibility layers rather than adding new wrappers.
- Keep `chengdu` and `anaheim` as explicit scenario families instead of default paths; the current Chengdu public surface is single-slot only and does not replace the default SiouxFalls benchmark.

## Current Baseline

- Always treat `scripts/` plus `configs/runs/` as the only formal entrypoint.
- Always treat `artifacts/official/` as the only formal result directory.
- Always treat each project `README.md` plus `PLAN.md` as the small maintained doc surface for that project.
- Always state data sources, artifact boundaries, and legacy boundaries explicitly in each project README.
- Never treat `outputs/`, legacy `logs/`, or legacy `checkpoints/` as formal interfaces.

## Read-Only Audit Assets

Only index the following directories in this round. Do not restructure them:
- Upstream paper repositories: `FMA/`, `SEGAC/`, `DDP/`, `CTD/`, `GP3/`, `GP4/`, `GE_DDRL/`
- Stage backups: `DDP_R_backup_phase1_20260402_153336/`, `FMA_R_backup_phase0_20260403_132214/`, `SEGAC_R_backup_phase_template_20260403_145043/`
