# RSPPaperReplication Agent Guidelines

## Purpose

This repository hosts paper-replication workspaces and a unified comparison pipeline.
Always optimize for reproducibility, auditability, and cross-project consistency.
Never optimize for one-off local shortcuts that bypass documented entrypoints.

## Repository Spine

Always treat these as the repository-level doc spine:

- [`README.md`](/F:/project/RSPPaperReplication/README.md)
- [`PLAN.md`](/F:/project/RSPPaperReplication/PLAN.md)
- [`docs/IMPLEMENTATION_BASELINE.md`](/F:/project/RSPPaperReplication/docs/IMPLEMENTATION_BASELINE.md)
- [`docs/R_PROJECTS_INDEX.md`](/F:/project/RSPPaperReplication/docs/R_PROJECTS_INDEX.md)
- [`docs/R_DATASET_INDEX.md`](/F:/project/RSPPaperReplication/docs/R_DATASET_INDEX.md)
- [`comparison/README.md`](/F:/project/RSPPaperReplication/comparison/README.md)

Always treat `outputs/` as legacy snapshots unless a project README states otherwise.
Never treat backup folders (`*_backup_*`) as active entrypoints.

## Environment Setup

Always use the `wangdao` conda environment for validation:

```powershell
conda run -n wangdao python -V
```

Always prefer `conda run -n wangdao ...` in automation to avoid shell activation drift.
Never assume the current shell is already on the correct interpreter.

## Execution Entry Rules

Always run projects from `scripts/` with layered configs in `configs/runs/`.
Always keep formal outputs in `artifacts/official/` and tuning outputs in `artifacts/tuning/`.
Never introduce new formal output paths outside those directories.
Always admit new shared-benchmark projects through maintained comparison track configs and the repository-wide total table in the same update.
Always keep shared-benchmark cross-project metadata explicit through stable track metadata such as `benchmark_name` and `benchmark_family`.

## Testing Baseline

Always run repository structure checks after doc or layout changes:

```powershell
conda run -n wangdao python -m pytest -q test_replication_layout.py
```

For CTD formal-path/doc updates, also run:

```powershell
conda run -n wangdao python -m pytest -q CTD_R/tests/test_single_run.py CTD_R/tests/test_batch_run.py
```

If full-suite execution is needed:

```powershell
conda run -n wangdao python -m pytest -q
```

## Documentation Reduction Policy

Always apply merge-first reduction for overlapping legacy docs:

1. Keep one canonical summary.
2. Merge unique conclusions from sibling docs.
3. Delete redundant siblings only after explicit user approval.

Always update these files together for doc-cleanup batches:

- [`docs/DOC_CLEANUP_PLAN.md`](/F:/project/RSPPaperReplication/docs/DOC_CLEANUP_PLAN.md)
- [`docs/DOC_REVIEW_STANDARD.md`](/F:/project/RSPPaperReplication/docs/DOC_REVIEW_STANDARD.md)
- [`docs/DOC_DELETE_CANDIDATES.md`](/F:/project/RSPPaperReplication/docs/DOC_DELETE_CANDIDATES.md)
- [`CHANGE_LOGS.md`](/F:/project/RSPPaperReplication/CHANGE_LOGS.md)

Never delete Markdown files that are not listed in `docs/DOC_DELETE_CANDIDATES.md`.
Never delete a listed candidate before explicit user approval.

## Change Logging

Always record behavior/layout/doc-boundary changes in `CHANGE_LOGS.md`.
Always write change logs in Chinese.
Never leave doc cleanup actions undocumented.

## Repository Plan

Always maintain root [`PLAN.md`](/F:/project/RSPPaperReplication/PLAN.md) as the canonical repository-level status, goal, and plan document.
Always update `PLAN.md` when the active repository plan, current phase, or near-term implementation approach changes.
Always synchronize `PLAN.md`, `README.md`, and `CHANGE_LOGS.md` in the same update when repository-level planning rules or workflow boundaries change.

## Security and Safety

Never commit secrets, tokens, or machine-private credentials.
Always fail loudly on invalid config or missing required assets.
Never hide data-path or config errors behind silent fallbacks.

## User Working Style

Always optimize for simplicity first.
Always prefer direct edits over compatibility wrappers when formal paths are being cleaned.
Always keep docs short, readable, and teaching-oriented.
Always delete documents that no longer serve the current formal workflow when the user has approved deletion.
Never preserve redundant docs, configs, or loaders only for historical comfort.
Never spread the same runtime meaning across multiple config files if one clear config is enough.

Always preserve each subproject's core algorithm idea.
Never flatten different projects into one fake-common training mechanism just to make the surface look uniform.
Always unify interfaces, dataset contracts, and result contracts before considering deeper algorithm refactors.

## Shared SiouxFalls Contract

Always treat `data/datasets/siouxfalls/` as the current default shared benchmark family.
Always prefer root shared OD lists in `data/datasets/siouxfalls/odlists.yaml`.
Always use the simplest shared OD rule unless the user changes it:

- `od_mode: single` reads the first OD from the referenced list.
- `od_mode: multi` reads the full referenced list.
- Shared evaluation should use the same `eval_ods_ref` across comparable projects whenever the project can support it.

Never write formal default OD pairs inline inside each project when a shared OD reference can express the same thing.
Never make `chengdu` or `anaheim` the default path in this phase.

## Current Phase

Always understand the current repository goal as:

1. Keep shrinking the repository into a small, auditable, teaching-friendly system.
2. Keep `SiouxFalls` as the shared default benchmark for all seven `*_R` projects.
3. Remove unnecessary project-local compatibility layers from formal paths.
4. Preserve each project's core algorithm logic while making entrypoints and configs easier to read.

Current completed state:

- Repository-level docs have already been heavily reduced to a small spine.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` are the current main sample projects.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` already use the direct shared `SiouxFalls` OD contract through `od_mode + train_ods_ref + eval_ods_ref`.
- Those five projects have already been run successfully on their maintained formal paths, and the default comparison surface now reads one shared batch benchmark report from each project.
- Comparison contracts for those five projects are already stable enough for repository-level horizontal comparison.

Current next goal:

1. Use `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` as the final sample pattern.
2. Apply the same simplification pattern to the remaining projects, focusing on `DDP_R` and `GP3_R`.
3. Keep `DDP_R` and `GP3_R` transitional for non-default `chengdu`, but keep shared `SiouxFalls` clean as the default path.
4. Continue reducing project-specific comparison glue by making project outputs clearer instead of adding comparison-side patches.
5. Keep the shared-benchmark total table and the default shared batch comparison surface maintained as new projects join the repository-level comparison surface.

## Handoff Rules

Always read `AGENTS.md`, `README.md`, `PLAN.md`, and `docs/R_PROJECTS_INDEX.md` before continuing active cleanup work.
Always check whether `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` already solve the same problem in a simpler way before editing another project.
Always treat those five projects as the current style reference for:

- shared root dataset usage
- small formal configs
- teaching-style README structure
- direct formal result contracts

Never re-introduce large legacy doc trees or compatibility shims into the formal path after this point.
Always update the repository-wide shared-benchmark comparison view when a new project becomes comparison-admitted on `SiouxFalls`.
