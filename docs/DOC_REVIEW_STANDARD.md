# Doc Review Standard

## Purpose

Always use this document before deleting or keeping Markdown files.
Always prefer fewer files, clearer entrypoints, and less duplicated explanation.

## Categories

### `authoritative`

Definition:
- the file a maintainer should read first to understand or run something current

Rules:
- Keep it.
- Link it from a nearby README or index.
- Do not keep a second file that repeats the same role.

### `supporting`

Definition:
- a small boundary README that explains a live directory such as `configs/`, `scripts/`, `artifacts/`, or `outputs/`

Rules:
- Keep it only if it still explains a live boundary.
- Delete it when the parent README can explain the same thing just as well.

### `legacy`

Definition:
- the only remaining audit record for a decision that still matters

Rules:
- Keep as little of it as possible.
- Place it behind an explicit legacy boundary.
- Delete phase notes that no longer carry unique evidence.

### `generated`

Definition:
- Markdown produced by outputs or tooling rather than maintained by hand

Rules:
- Prefer deleting it from the tracked tree when machine-readable outputs already exist.
- Keep only the minimum README needed to explain the directory.

### `external`

Definition:
- upstream or third-party docs outside the maintained repository spine

Rules:
- Treat as read-only.
- Do not promote into the main reading path.

## Keep/Delete Questions

Before keeping a Markdown file, answer:

1. Is this file part of the current public reading path?
2. Does it explain a live runtime, data, artifact, or comparison boundary?
3. Does it contain unique audit evidence that is still needed?
4. Can its useful content fit into a surviving README instead?

Delete the file when the answer pattern is:

- no
- no
- no
- yes

## Validation Standard

A cleanup batch is acceptable only if:

- the surviving public spine remains intact
- kept README links resolve
- `test_replication_layout.py` matches the new minimum boundary
- retained legacy docs are still explicitly indexed
- `CHANGE_LOGS.md` records the batch
