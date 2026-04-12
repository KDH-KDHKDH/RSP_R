# Doc Cleanup Plan

## Goal

Always keep the repository readable from a very small public spine.
Always merge useful conclusions into a surviving entrypoint before deleting duplicates.
Always bias toward direct deletion when a Markdown file no longer supports the current run path, current comparison path, or current audit boundary.

## Public Spine

Keep these files stable unless they are replaced in the same batch:

- root `README.md`
- `docs/IMPLEMENTATION_BASELINE.md`
- `docs/R_PROJECTS_INDEX.md`
- `docs/R_DATASET_INDEX.md`
- `data/README.md`
- `comparison/README.md`

Every other Markdown file must justify its existence.

## Reduction Rule

For each Markdown file, choose one action:

- keep as a public entrypoint
- keep as a small boundary README
- keep as the only remaining audit record
- merge into a surviving entrypoint, then delete
- delete directly

Do not keep a separate file just because it once described a phase, review pass, or temporary repair step.

## Current Execution Strategy

This repository now uses hard reduction:

1. Collapse duplicated project docs into each project `README.md`.
2. Collapse duplicated comparison planning docs into active config and test contracts.
3. Keep only one small legacy index at the repository level.
4. Update structure tests to match the new boundary in the same batch.

## Validation

After each cleanup batch, verify:

- surviving README links still resolve
- `test_replication_layout.py` reflects the new minimum boundary
- no kept README still points to a deleted Markdown file
- `CHANGE_LOGS.md` records the cleanup action in Chinese
