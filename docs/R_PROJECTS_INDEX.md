# `*_R` Projects Index

Use this page as the unified index for every replication directory whose name ends with `R`.

Read first:
1. [IMPLEMENTATION_BASELINE.md](/F:/project/RSPPaperReplication/docs/IMPLEMENTATION_BASELINE.md)
2. [R_DATASET_INDEX.md](/F:/project/RSPPaperReplication/docs/R_DATASET_INDEX.md)

## Project Matrix

| Project | Positioning | Current Rating | Formal Entry | Config Format | Legacy Boundary |
| --- | --- | --- | --- | --- | --- |
| `DDP_R` | Main Python replication directory for DDP | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `outputs/` remains a historical snapshot only |
| `CTD_R` | Lightweight `*_R` template reference plus runnable CTD example | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered JSON | `docs/legacy`, `configs/legacy`, `scripts/legacy`, `src/ctd_r/legacy` |
| `FMA_R` | Templated replication workspace for FMA | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `legacy/` keeps the compare-wrapper prototype and `outputs/` is a historical snapshot |
| `GP3_R` | Main GP3 Python replication and dual-source audit directory | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `outputs/` is a compatibility directory and checkpoints are allowed only in `single` mode |
| `SEGAC_R` | Templated replication directory for SE-GAC | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | Root `algo/`, `utils/`, `run.py`, `test.py`, and `config*.yaml` remain legacy references |
| `GP4_R` | Templated replication workspace for GP4 | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `GP4/` is a read-only upstream audit asset |
| `GE_DDRL_R` | Templated replication workspace for GE-DDRL | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `GE_DDRL/` is a read-only upstream audit asset |

## Current Progress Snapshot

- All seven `*_R` projects now expose formal `scripts/run_single.py`, `run_batch.py`, and `run_matrix.py`.
- All seven projects are admitted into formal repository-level comparison through `comparison/runner.py`.
- `SEGAC_R` matrix support is implemented rather than left as a placeholder path.
- `GP4_R` and `GE_DDRL_R` remain upstream-aligned repository baselines, but they are already comparison-admitted on the repository contract.
- Shared benchmark migration is still mixed-mode: projects document repository-level `siouxfalls_shared_v1`, while most runtime loaders still consume project-local or upstream source assets until root `data/` migration completes.

## Current Baseline

- Always treat `scripts/` plus `configs/runs/` as the only formal entrypoint.
- Always treat `artifacts/official/` as the only formal result directory.
- Always state data sources, artifact boundaries, and legacy boundaries explicitly in each project README.
- Never treat `outputs/`, legacy `logs/`, or legacy `checkpoints/` as formal interfaces.

## Read-Only Audit Assets

Only index the following directories in this round. Do not restructure them:
- Upstream paper repositories: `FMA/`, `SEGAC/`, `DDP/`, `CTD/`, `GP3/`, `GP4/`, `GE_DDRL/`
- Stage backups: `DDP_R_backup_phase1_20260402_153336/`, `FMA_R_backup_phase0_20260403_132214/`, `SEGAC_R_backup_phase_template_20260403_145043/`
