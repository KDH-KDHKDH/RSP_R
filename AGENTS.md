# RSPPaperReplication Agent Guidelines

## Purpose

This repository hosts paper-replication workspaces and a unified comparison pipeline.
Always optimize for reproducibility, auditability, and cross-project consistency.
Never optimize for one-off local shortcuts that bypass documented entrypoints.

## Repository Spine

Always treat these as the repository-level doc spine:

- [`README.md`](/F:/project/RSPPaperReplication/README.md)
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

## Testing Baseline

Always run repository structure checks after doc or layout changes:

```powershell
conda run -n wangdao python -m pytest -q test_replication_layout.py
```

For CTD legacy/doc updates, also run:

```powershell
conda run -n wangdao python -m pytest -q CTD_R/tests/test_template_scaffold.py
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

## Security and Safety

Never commit secrets, tokens, or machine-private credentials.
Always fail loudly on invalid config or missing required assets.
Never hide data-path or config errors behind silent fallbacks.
