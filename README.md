# RSPPaperReplication

Workspace for paper replication, repository review, and unified experiment management. This repository keeps both upstream paper codebases and the corresponding `*_R` replication directories.
The current priority is not to keep stacking isolated implementations. The priority is to organize `DDP_R`, `CTD_R`, `FMA_R`, `GP3_R`, `SEGAC_R`, `GP4_R`, and `GE_DDRL_R` into one unified, auditable, cross-project replication system.
`GP4/` and `GE_DDRL/` currently serve as upstream reference code directories (read-only audit assets). Their paired `GP4_R/` and `GE_DDRL_R/` workspaces follow the repository baseline and continue toward runnable replications.

Comparison entry:
- [comparison/README.md](/F:/project/RSPPaperReplication/comparison/README.md)

## Reading Order

1. Read [docs/IMPLEMENTATION_BASELINE.md](/F:/project/RSPPaperReplication/docs/IMPLEMENTATION_BASELINE.md) first. It is the shared implementation baseline for every `*_R` directory.
2. Read [docs/R_PROJECTS_INDEX.md](/F:/project/RSPPaperReplication/docs/R_PROJECTS_INDEX.md) next to understand each `*_R` project's role, rating, formal entrypoints, and legacy boundaries.
3. Read [docs/R_DATASET_INDEX.md](/F:/project/RSPPaperReplication/docs/R_DATASET_INDEX.md) last to confirm dataset locations, cross-project dependencies, and paths that must not be moved casually.
4. Read [data/README.md](/F:/project/RSPPaperReplication/data/README.md) for the repository-level canonical dataset registry and shared dataset-family plan.

For repository doc cleanup, read [docs/DOC_CLEANUP_PLAN.md](/F:/project/RSPPaperReplication/docs/DOC_CLEANUP_PLAN.md). For the review standard, read [docs/DOC_REVIEW_STANDARD.md](/F:/project/RSPPaperReplication/docs/DOC_REVIEW_STANDARD.md). For the pending deletion list, read [docs/DOC_DELETE_CANDIDATES.md](/F:/project/RSPPaperReplication/docs/DOC_DELETE_CANDIDATES.md).
For GP4 replication planning, read [docs/GP4_REPLICATION_PLAN.md](/F:/project/RSPPaperReplication/docs/GP4_REPLICATION_PLAN.md). For the GP4 review standard, read [docs/GP4_REPLICATION_REVIEW_STANDARD.md](/F:/project/RSPPaperReplication/docs/GP4_REPLICATION_REVIEW_STANDARD.md).
For GE-DDRL replication planning, read [docs/GE_DDRL_REPLICATION_PLAN.md](/F:/project/RSPPaperReplication/docs/GE_DDRL_REPLICATION_PLAN.md). For the GE-DDRL review standard, read [docs/GE_DDRL_REPLICATION_REVIEW_STANDARD.md](/F:/project/RSPPaperReplication/docs/GE_DDRL_REPLICATION_REVIEW_STANDARD.md).
For the repository final-state planning, read [docs/REPOSITORY_FINAL_STATE_PLAN.md](/F:/project/RSPPaperReplication/docs/REPOSITORY_FINAL_STATE_PLAN.md). For the repository final-state review standard, read [docs/REPOSITORY_FINAL_STATE_REVIEW_STANDARD.md](/F:/project/RSPPaperReplication/docs/REPOSITORY_FINAL_STATE_REVIEW_STANDARD.md).
For historical inventory and stage documents, read [docs/legacy/README.md](/F:/project/RSPPaperReplication/docs/legacy/README.md).

## Current Overview

| Project Pair | Positioning | Current State | Formal Entry | Comparison Status |
| --- | --- | --- | --- | --- |
| `DDP/` + `DDP_R/` | DDP MATLAB baseline plus Python replication | `Partially Implemented`; Chengdu `single / batch / matrix` and shared-Sioux adapter scenarios are runnable | `DDP_R/scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Included in the `routing track` |
| `GP3/` + `GP3_R/` | GP3 upstream audit plus Python replication | `Partially Implemented`; the public Sioux pipeline and approximate Chengdu pipeline are runnable | `GP3_R/scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Included in the `routing track` |
| `CTD/` + `CTD_R/` | CTD MATLAB baseline plus templated replication | `Partially Implemented`; repository-baseline `single / batch / matrix` are runnable | `CTD_R/scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Included in the `learning track` |
| `SEGAC/` + `SEGAC_R/` | SE-GAC upstream repository plus templated replication | `Partially Implemented`; `run_matrix.py` is implemented and formal `single / batch / matrix` are runnable | `SEGAC_R/scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Included in the `learning track` |
| `FMA/` + `FMA_R/` | FMA upstream repository plus templated replication | `Partially Implemented`; `single / batch / matrix` are complete and use an independent comparison contract | `FMA_R/scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Included in the dedicated `FMA track` |
| `GP4/` + `GP4_R/` | GP4 upstream repository plus templated replication | `Partially Implemented`; repository-baseline `single / batch / matrix` and formal comparison admission are in place | `GP4_R/scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Included in the `gp4 track` |
| `GE_DDRL/` + `GE_DDRL_R/` | GE-DDRL upstream repository plus templated replication | `Partially Implemented`; repository-baseline `single / batch / matrix` and formal comparison admission are in place | `GE_DDRL_R/scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Included in the `ge_ddrl track` |

## Current Comparison Status

The repository already provides a unified comparison workspace. The entrypoint is [comparison/README.md](/F:/project/RSPPaperReplication/comparison/README.md).

Current shared public benchmark:
- `siouxfalls_shared_v1`: repository-level shared `SiouxFalls` benchmark metadata and OD definitions live under `comparison/configs/benchmarks/` and `comparison/configs/od_lists/`.
Current repository-wide summary artifacts:
- `comparison_total_table.json`
- `comparison_total_table.csv`
- `comparison_total_review.md`

Current public tracks:
- `routing track`: `DDP_R` vs `GP3_R`
- `learning track`: `CTD_R` vs `SEGAC_R`
- `FMA track`: `FMA_R`
- `gp4 track`: `GP4_R`
- `ge_ddrl track`: `GE_DDRL_R`

## Current Progress Snapshot

Repository-level implementation completed in the current baseline:

- All seven `*_R` projects now expose formal `single / batch / matrix` entrypoints.
- `SEGAC_R` no longer leaves `run_matrix.py` as a fail-loud placeholder; matrix runs now write formal summaries.
- `GP4_R` and `GE_DDRL_R` are admitted into formal repository comparison and appear in generated comparison outputs.
- `comparison/` now generates both per-track artifacts and repository-wide total-table artifacts.
- Root `data/` now exists as the canonical dataset registry, schema, and adapter-contract layer for `siouxfalls`, `chengdu`, and `anaheim`.
- Root `data/datasets/siouxfalls/` is now populated from the public TNTP network and trip table and serves as the first real canonical dataset family.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now prefer repository-level canonical `siouxfalls` data for their public verified runtime paths.

Current migration boundary that is still in progress:

- `data/` is implemented as the canonical target layer; `siouxfalls` is now marked `canonical_ready`, while `chengdu` and `anaheim` remain `scaffold_only` in `data/registry/datasets.yaml`.
- `DDP_R` and `GP3_R` still read project-local source assets or upstream audit assets for their main verified routing paths, while the `SiouxFalls` benchmark family has largely switched to `data/datasets/*`.
- The next data migration step is to finish shared comparison consistency on root `siouxfalls`, then generate and migrate canonical `chengdu`.

## Repository Boundaries

- `docs/`: repository-level standards, indexes, dataset inventory, and implementation baseline.
- `comparison/`: repository-level cross-project comparison workspace.
- `data/`: repository-level canonical dataset registry and shared benchmark target layer.
- `FMA/`, `SEGAC/`, `DDP/`, `CTD/`, `GP3/`, `GP4/`, `GE_DDRL/`: upstream paper repositories or source snapshots treated as read-only audit assets.
- `FMA_R/`, `SEGAC_R/`, `DDP_R/`, `CTD_R/`, `GP3_R/`, `GP4_R/`, `GE_DDRL_R/`: actively maintained replication or refactor workspaces.
- `*_backup_*`: stage backup snapshots kept only for audit and rollback, never as formal entrypoints.

Unified conventions:
- Treat `scripts/` plus `configs/runs/` as the only formal entrypoints.
- Treat `artifacts/official/` as the only formal result directory.
- Treat `artifacts/tuning/` as the only tuning and exploration result directory.
- Write runtime logs into `artifacts/logs/`.
- Treat `outputs/` as a legacy snapshot directory.
- Index upstream paper repositories and backup directories only. Do not restructure them during cleanup.

## Environment

Activate the default environment first:

```bash
conda activate wangdao
python -V
```

The current interpreter recorded by comparison outputs is `Python 3.11.14`. Use the live terminal result as the final source of truth.

## Tests

Run repository-level tests:

```bash
pytest -q
```

If you only want to rerun comparison:

```bash
conda activate wangdao
python comparison/scripts/run_all_tracks.py
```

The current default comparison batch is the root-data-migrated `SiouxFalls` set (`learning`, `fma`, `gp4`, `ge_ddrl`).
Run `python comparison/scripts/run_all_tracks.py comparison/configs/routing_track.yaml` explicitly when you want the deferred Chengdu routing track.

## Next Priorities

- Migrate project loaders to prefer the canonical `data/datasets/siouxfalls/` layer rather than project-local or upstream source paths.
- Generate canonical `Chengdu` files next so `DDP_R` and `GP3_R` can share one repository-level routing dataset family instead of separate source paths.
- Keep `Anaheim` registered as the third maintained family, but treat it as an expansion benchmark until the first two families are fully migrated.
- Continue converging time contracts and metric semantics across projects to reduce ambiguity inside the repository-wide total table.
- Add stronger tests for total-table field completeness and root-data path resolution while projects migrate onto `data/datasets/*`.
