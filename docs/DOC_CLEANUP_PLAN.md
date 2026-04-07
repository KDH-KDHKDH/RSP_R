# Doc Cleanup Plan

## Goal

Always keep the repository documentation readable from a small set of public entrypoints.
Always separate current guidance, supporting notes, historical audit material, and generated result documents.
Always prioritize subtraction: merge first, then delete duplicates.
Never delete Markdown files without a recorded review reason and explicit user approval.

## Current Intent

This cleanup pass focuses on reducing document sprawl without changing code or experiment behavior.
The first execution phase creates the review contract and the deletion candidate list.
The second execution phase deletes only the files that the user explicitly approves.
The next execution phases should aggressively reduce historical-document count while preserving minimal audit traceability.

## Scope

- In scope:
  - repository-level Markdown cleanup rules
  - `docs/`, `comparison/`, `*_R/docs/`, `outputs/`, `artifacts/`, `*_backup_*`
  - index updates, legacy indexing, and structure-test alignment
- Out of scope:
  - source-code refactors
  - experiment reruns
  - rewriting upstream baseline repository docs

## Cleanup Order

1. Always stabilize the public entrypoints first:
   - root `README.md`
   - `docs/IMPLEMENTATION_BASELINE.md`
   - `docs/R_PROJECTS_INDEX.md`
   - `docs/R_DATASET_INDEX.md`
   - `comparison/README.md`
2. Always classify Markdown files into:
   - `authoritative`
   - `supporting`
   - `legacy`
   - `generated`
   - `external`
3. Always turn any ambiguous document into one of three actions:
   - keep
   - archive / deindex
   - delete candidate
4. Always try merge-before-delete for legacy audit clusters:
   - keep one canonical summary
   - move unique conclusions into the canonical summary
   - delete redundant sibling files after approval
5. Always prepare a user-facing delete list before any destructive action.
6. Always update indexes, tests, and `CHANGE_LOGS.md` in the same cleanup batch.

## Planned Execution

- Phase 1:
  - add cleanup rules
  - add delete candidate inventory
  - add test contracts for the new cleanup workflow
- Phase 2:
  - present delete candidates to the user
  - wait for approval
- Phase 3:
  - delete approved Markdown files
  - repair links and indexes
  - rerun validation
- Phase 4:
  - run focused merge passes on legacy clusters
  - convert merged files into delete candidates
  - execute approved deletions

## Reduction Targets

Always keep repository-level documentation as a small stable spine.
Always keep each legacy cluster to one index plus one canonical summary by default.
Never keep multiple legacy files that repeat the same findings without new evidence.

## Validation

Always verify the following after each cleanup batch:

- main README links still resolve
- repository-level structure tests still match the intended doc boundary
- no authoritative document points to deleted Markdown
- legacy indexes still expose retained historical material
- `CHANGE_LOGS.md` records the cleanup action in Chinese

## Delete Gate

Never delete a Markdown file until all of the following are true:

- it is not a public entrypoint
- it is not required by `test_replication_layout.py`
- it is not the only remaining audit record for a decision
- it is listed in `docs/DOC_DELETE_CANDIDATES.md`
- the user has approved that candidate group
