# GP4 Replication Plan

## Goal

Align `GP4_R` with the upstream `GP4` repository behavior first under
the repository baseline, then incrementally improve rigor if needed.
The target is a runnable `GP4_R` workspace with auditable contracts for
upstream-aligned assumptions, data boundaries, timing, and comparison outputs.

## Upstream Reference Baseline

Reference source repository has been cloned to `GP4/`:

- remote: `https://github.com/chengao982/GP4.git`
- pinned snapshot in current workspace:
  - `GP4` commit `cf7126dbf439f2eda05ac3808f546936d49676d7`

Key upstream code entrypoints to map during replication:

- `GP4/main.py`: example experiment entry.
- `GP4/GP4.py`: GP4 / Log-GP4 / Bi-GP4 core.
- `GP4/benchmark.py`: PLM / ILP / OS-MIP / DOT / Pruning baselines.
- `GP4/evaluation.py`: on-time-arrival probability evaluation.
- `GP4/func.py`: shared helper functions.

## Upstream-First Scope Summary

Based on upstream repository implementation:

- Problem: stochastic on-time-arrival (SOTA) routing.
- Main method: GP4 (Gaussian Process Proactive Path Planning).
- Core decision rule: evaluate next-link value with proactive sampling
  and backbone SOTA solver value aggregation (as coded in `GP4.py`).
- Variants: `Log-GP4` and `Bi-GP4`.
- Backbone in upstream implementation: PLM (`benchmark.py`).
- Compared baselines include: PLM, ILP, OS-MIP, DOT, Pruning.
- Networks include simple toy network, Sioux Falls, Anaheim,
  Chicago Sketch, Barcelona, and Chengdu real traffic use case.

## In Scope

- create `GP4_R/` as a replication workspace aligned with
  `docs/IMPLEMENTATION_BASELINE.md`
- implement a minimal runnable GP4 core path-policy loop aligned with upstream
- implement proactive sampling value evaluation compatible with upstream behavior
- support at least one public benchmark path first (Sioux Falls)
- define result schema and comparison contract for repository integration
- include tests for config parsing, data loading, policy output, and result fields

## Out of Scope (Phase 1)

- direct reproduction of all paper figures and every baseline algorithm
- full-scale Chengdu data reconstruction if private preprocessing is required
- strict paper-level equation parity claims before upstream-aligned contract is stable

## Replication Phases

### Phase 0 - Scaffold

Create `GP4_R/` structure:

- `configs/scenarios`, `configs/presets`, `configs/runs`
- `scripts/run_single.py`, `scripts/run_batch.py`, `scripts/run_matrix.py`
- `src/gp4_r/algo`, `src/gp4_r/eval`, `src/gp4_r/app`
- `artifacts/official`, `artifacts/tuning`, `artifacts/logs`
- `docs/`, `tests/`

Deliverables:

- `GP4_R/README.md`
- `GP4_R/docs/project_status.md`
- `GP4_R/docs/review_standard.md`
- `GP4_R/docs/result_schema.md`
- `GP4_R/docs/result_audit.md`
- skeleton tests and structure checks

### Phase 0.5 - Upstream Mapping Audit

Create explicit mapping and divergence docs before heavy implementation:

- map upstream functions from `GP4/*.py` into `GP4_R/src/gp4_r/...`
- document API/logic differences and any intentional simplifications
- pin the audited upstream commit in `GP4_R/docs/project_status.md`

Deliverables:

- `GP4_R/docs/upstream_mapping.md`
- divergence notes in `GP4_R/docs/result_audit.md`
- tests checking no hidden runtime dependency on `GP4/`

### Phase 1 - Minimal GP4 Single Run

Implement:

- upstream-aligned proactive sampling for candidate next links
- PLM-style backbone value interface compatible with `benchmark.py`
- single-run policy output for one OD and one budget
- first public network loader path (`simple` and `sioux_smoke`)
- single-run policy output for one OD and one budget

Default benchmark:

- simple toy case (upstream `main.py` style)
- Sioux Falls public case from `CTD_R/data/TransportationNetworks/SiouxFalls/`

Deliverables:

- runnable `scripts/run_single.py`
- result JSON with mandatory schema and timing fields
- logs in `artifacts/logs/`

### Phase 2 - Batch/Matrix and Contract Stabilization

Implement:

- `run_batch.py` over OD list / budget list
- `run_matrix.py` over scenarios/presets/runs
- stable result fields for comparison integration

Deliverables:

- `GP4_R/docs/comparison_plan.md`
- `GP4_R/docs/comparison_review_standard.md`
- mapping contract for repository `comparison/` integration

### Phase 3 - Variant and Baseline Expansion

Implement:

- optional `Log-GP4` and `Bi-GP4` modes behind explicit config fields
- selective baseline wrappers where practical (e.g., PLM-style comparison entry)

Deliverables:

- explicit algorithm mode fields
- audit notes on what is reproduced vs approximated vs not reproduced

## Data and Boundary Rules

- Always use public reproducible datasets first (Sioux Falls + public networks).
- Always mark Chengdu pipeline assumptions explicitly if using approximations.
- Never hide approximation mode in scenario names only.
- Always expose data-mode and distribution-mode fields in result rows.

## Validation Commands

Primary environment:

```powershell
conda run -n wangdao python -V
```

Repository checks after integration:

```powershell
conda run -n wangdao python -m pytest -q test_replication_layout.py
```

Project checks (when `GP4_R` exists):

```powershell
conda run -n wangdao python -m pytest -q GP4_R/tests
```

## Risks and Mitigations

- Backbone mismatch risk (paper uses PLM): keep backbone contract explicit and
  document approximations in `result_audit.md`.
- Data realism risk for Chengdu: keep Chengdu out of Phase 1 claims and add
  explicit `dataset_mode`.
- Runtime blowup risk on large networks: keep sampling parameters configurable
  and separate smoke defaults from paper-like presets.
