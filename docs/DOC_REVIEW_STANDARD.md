# Doc Review Standard

## Purpose

Always use this document as the review contract before moving, deindexing, or deleting Markdown files.
Always prefer small, auditable cleanup steps over broad document churn.
Always bias toward reduction when multiple docs overlap.

## Categories

### `authoritative`

Definition:
- the current public entrypoint for understanding or running the repository or a maintained `*_R` project

Rules:
- Always keep these files in stable, discoverable paths.
- Always protect them with repository-level links or tests.
- Never delete or rename them in a cleanup-only change without replacing the same function.

### `supporting`

Definition:
- project notes that still matter for current work, but are not the first entrypoint

Rules:
- Always keep them linked from a nearby authoritative README or docs index.
- Always merge or archive them if they become redundant.
- Never leave supporting docs unindexed for long.

### `legacy`

Definition:
- historical audit notes, phase records, or superseded guidance retained for traceability

Rules:
- Always move or keep them under explicit `legacy/` boundaries when possible.
- Always expose them through a small `legacy/README.md` index if they are kept.
- Never treat them as current operational guidance.

### `generated`

Definition:
- result summaries, output reviews, and files produced by runs or tooling

Rules:
- Always keep only the minimum README or index needed to explain the directory boundary.
- Always prefer deleting generated Markdown when it duplicates machine-readable outputs.
- Never let generated Markdown appear in the public doc spine unless there is a documented reason.

### `external`

Definition:
- upstream baseline README files or third-party dataset README files

Rules:
- Always treat them as read-only reference material.
- Never rewrite them as part of repository cleanup.
- Never promote them into the repository-level public doc spine.

## Review Questions

Always answer these questions before changing a Markdown file:

1. Is this file part of the current public reading path?
2. Is this file referenced by a repository README, docs index, or structure test?
3. Does this file contain unique audit reasoning that is not recorded elsewhere?
4. Is this file generated output rather than maintained guidance?
5. If removed, what file becomes the replacement entrypoint?

## Allowed Actions

Always choose one of these actions per file:

- `keep_authoritative`
- `keep_supporting`
- `archive_to_legacy`
- `deindex_only`
- `merge_then_delete`
- `delete_candidate`

Never perform direct deletion before the file has first been classified as `delete_candidate`.

## Merge-First Rule

Always run this check for legacy or supporting doc clusters:

1. Is there one file that can be the canonical summary?
2. Can unique conclusions from sibling files be merged into that summary?
3. Are remaining siblings now redundant?

If all three are true:

- Always classify siblings as `merge_then_delete`.
- Always move key conclusions before deletion.
- Never keep multiple near-duplicate phase audit documents.

## Delete Candidate Rules

A file is eligible for `delete_candidate` only if all of the following are true:

- it is `generated` or redundant `legacy`
- it is not required by repository tests
- it is not linked from the main reading path
- it does not serve as the only explanation for a still-maintained workflow
- its removal does not hide a live result contract

For `merge_then_delete` files, add two more requirements:

- the canonical replacement file is updated in the same batch
- replacement links are already switched before deletion

## Approval Rules

Always show the user the candidate list before deleting.
Always group candidates by reason:

- backup duplicate
- generated output report
- redundant summary
- deindexed historical note
- merged legacy duplicate

Never delete files outside the approved candidate groups.

## Validation Standard

A cleanup batch is acceptable only if all of the following are true:

- authoritative docs remain intact
- links in touched authoritative docs resolve
- the structure test reflects the new boundary
- legacy docs remain discoverable if retained
- `CHANGE_LOGS.md` records the cleanup batch
- merged canonical summaries still contain the required audit conclusions
