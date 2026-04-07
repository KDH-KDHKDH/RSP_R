# GE-DDRL Replication Plan

## Goal

Align `GE_DDRL_R` with upstream `GE_DDRL` repository behavior first under
repository baseline, then incrementally improve algorithm rigor.

## Upstream Reference Baseline

Reference source repository has been cloned to `GE_DDRL/`:

- remote: `https://github.com/YoZo-X/GE-DDRL`
- pinned snapshot in current workspace:
  - `GE_DDRL` commit `c3812692bf1535a12307fe53a1972c9dbdbeb711`

Key upstream code entrypoints to map during replication:

- `GE_DDRL/main.py`: experiment entry.
- `GE_DDRL/Env.py`: environment and map logic.
- `GE_DDRL/GE.py`: graph embedding module.
- `GE_DDRL/FQF.py`: distributional RL training and agent.
- `GE_DDRL/func_new.py`: helper and map extraction utilities.

## In Scope

- create `GE_DDRL_R/` as repository-baseline workspace
- implement phase0 scaffold with runnable `single / batch / matrix`
- implement explicit upstream mapping and audit boundary docs
- define result schema and testing baseline
- phase1 target: minimal upstream-aligned runnable training/eval path on Sioux

## Out of Scope (Phase 1)

- full paper figure/table reproduction in first batch
- all map-scale benchmarks in first batch
- strict paper-level parity claims before behavior audits

## Replication Phases

### Phase 0 - Scaffold

- folder structure and layered configs
- basic runner contracts and result schema
- structure + smoke tests

### Phase 0.5 - Upstream Mapping Audit

- map upstream files to `GE_DDRL_R/src/ge_ddrl_r/...`
- document intentional divergences and assumptions
- pin upstream commit in docs and paper inventory

### Phase 1 - Minimal Upstream-Aligned Run

- add real data loader for upstream xlsx map
- add minimal environment transition and evaluation contract
- add seed-controlled single-run path for one OD

### Phase 2 - Batch/Matrix and Contract Stabilization

- stable batch/matrix output and summary contracts
- comparison-ready fields and mapping hooks

### Phase 3 - Training Path Expansion

- incremental alignment of embedding (`GE.py`) and FQF agent (`FQF.py`)
- explicit audit notes for each aligned component
