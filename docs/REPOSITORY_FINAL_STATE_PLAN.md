# Repository Final State Plan

## Goal

Always treat the repository final state as a unified replication system for
`DDP_R`, `GP3_R`, `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R`.
Always optimize for repository-level comparability, dataset reuse, auditable
contracts, and repeatable maintenance. Never require paper-level full
reproduction before admitting a project into the repository baseline.

## Current Progress Snapshot

The repository has already completed these milestones on the current baseline:

- All seven `*_R` projects expose formal `single / batch / matrix` entrypoints.
- `SEGAC_R` matrix support is implemented and no longer a placeholder step.
- `GP4_R` and `GE_DDRL_R` are admitted into formal repository comparison.
- `comparison/` now writes both per-track outputs and repository-wide total-table outputs.
- Root `data/` now exists as the canonical dataset registry, schema, and adapter-contract layer for `siouxfalls`, `chengdu`, and `anaheim`.

The repository has not completed these final-state steps yet:

- The canonical dataset families are still scaffolded rather than fully generated.
- Most project loaders still prefer project-local or upstream source assets instead of `data/datasets/*`.
- Shared benchmark unification is therefore contract-level complete but runtime-level incomplete.

## Final State Definition

The repository reaches the target state only if all of the following are true:

- Always keep all seven `*_R` projects under the repository baseline rather than
  project-specific ad hoc wrappers.
- Always keep the main algorithm of each project runnable through:
  - `scripts/run_single.py`
  - `scripts/run_batch.py`
  - `scripts/run_matrix.py`
- Always keep formal results under `artifacts/official/`.
- Always keep tuning and comparison-support outputs under `artifacts/tuning/`.
- Always keep runtime logs under `artifacts/logs/`.
- Always expose stable result contracts that the repository-level
  `comparison/` workspace can consume.
- Always include all seven projects in formal repository-level comparison.
- Always generate both track-level outputs and one repository-wide total table.
- Never use the repository-wide total table as a fake single-score ranking when
  contracts or metrics differ.

## Track Meaning

Always treat tracks as internal comparison groupings rather than the final user
view.

- Always use tracks to group runs with similar benchmark contracts, data
  boundaries, and metric semantics.
- Always use track outputs to keep mapping logic readable and testable.
- Always publish one repository-wide total table in addition to track outputs.
- Never assume that a shared total table means every metric is directly
  comparable.

Current and target grouping logic:

- `routing`: routing-style methods such as `DDP_R` and `GP3_R`
- `learning`: learning-style methods such as `CTD_R` and `SEGAC_R`
- `fma`: probability-style `FMA_R`
- `gp4`: proactive SOTA-style `GP4_R`
- `ge_ddrl`: GE-DDRL training and evaluation contract after admission

Always let the repository-wide total table sit above these internal groups.

## Unified Dataset Target

Always include dataset unification in the repository final state.

Repository-level dataset target:

- Always define one canonical public benchmark map that every project can run.
- Always keep one first-class shared benchmark on `SiouxFalls`.
- Always register repository-level dataset families under `data/registry/datasets.yaml`.
- Always register project adapter contracts under `data/registry/adapter_mapping.yaml`.
- Always keep OD definitions, seed lists, and benchmark metadata versioned under
  repository-level configs.
- Always keep project loaders explicit about how the shared benchmark is adapted
  into each algorithm's expected input format.
- Always keep dataset lineage documented in `docs/R_DATASET_INDEX.md`.
- Never move or rename dataset assets without updating scenario configs, docs,
  and tests in the same change.

Target dataset layers:

1. Shared public benchmark layer
   - Always maintain one cross-project benchmark centered on `SiouxFalls`.
   - Always keep fixed OD lists, seed lists, and benchmark names under
     `comparison/configs/`.
2. Project adapter layer
   - Always let each `*_R` project adapt the shared benchmark through its own
     `configs/scenarios/` and loader modules.
   - Always expose adaptation choices with fields such as `dataset_mode`,
     `distribution_mode`, `covariance_mode`, or equivalent contract labels.
3. Project-specific legacy layer
   - Always keep Chengdu or other project-specific sources when needed for
     audit or secondary benchmarks.
   - Never let project-specific legacy data replace the shared benchmark as the
     repository-wide admission baseline.

## Project Completion Targets

### DDP_R

- Always keep the main `DDP` algorithm runnable on the shared benchmark and any
  retained routing benchmark.
- Always keep `single / batch / matrix` runnable and test-covered.
- Always expose routing result fields, timing contract fields, and dataset
  contract fields for comparison.

### GP3_R

- Always keep the main `GP3` algorithm runnable on the shared benchmark and any
  retained routing benchmark.
- Always keep `single / batch / matrix` runnable and test-covered.
- Always expose routing result fields, covariance or approximation fields, and
  timing contract fields for comparison.

### CTD_R

- Always keep the main `CTD` learning path runnable on the shared benchmark.
- Always keep `single / batch / matrix` runnable and test-covered.
- Always expose training metric fields, budget contract fields, and timing
  fields for comparison.

### SEGAC_R

- Always complete the main `SE-GAC` path under the repository template.
- Always complete `run_matrix.py` instead of leaving it as a fail-loud stub.
- Always keep `single / batch / matrix` runnable and test-covered.
- Always expose training metric fields, device fields, and timing fields for
  comparison.

### FMA_R

- Always keep the main `RFMA` path runnable on the shared benchmark.
- Always keep `single / batch / matrix` runnable and test-covered.
- Always expose probability-style metrics and explicit time-contract fields for
  comparison and total-table indexing.

### GP4_R

- Always keep the main `GP4` path runnable on the shared benchmark.
- Always keep `single / batch / matrix` runnable and test-covered.
- Always expose `dataset_mode`, `distribution_mode`, `evaluation_contract`,
  `time_contract`, and decision-audit fields for comparison.

### GE_DDRL_R

- Always keep one repository-baseline main training and evaluation path runnable
  on the shared benchmark.
- Always keep `single / batch / matrix` runnable and test-covered.
- Always expose explicit training, evaluation, and dataset contract fields for
  comparison.
- Never leave `GE_DDRL_R` outside formal repository comparison in the target
  state.

## Comparison Completion Targets

Always treat repository-level comparison as a required deliverable rather than
an optional convenience.

Required comparison outputs:

- Always generate one JSON and one CSV per track.
- Always generate one summary JSON and one summary CSV per track when the track
  has aggregate logic.
- Always generate one repository-wide index file.
- Always generate one repository-wide review Markdown file.
- Always generate one repository-wide total table in JSON and CSV.
- Always generate one repository-wide total review Markdown that explains
  contract differences across projects.
- Never publish a repository-wide total table without contract annotation
  columns.

Required total-table metadata:

- `project`
- `algorithm`
- `track`
- `scenario`
- `benchmark_name`
- `origin`
- `destination`
- `seed`
- `zeta`
- `budget_alpha`
- `metric_name`
- `metric_value`
- `setup_time_s`
- `offline_time_s`
- `online_time_s`
- `total_time_s`
- `dataset_mode`
- `evaluation_contract`
- `time_contract`
- `status`

## Repository Phases

### Phase 1 - Contract Freeze

Run the repository-wide contract freeze first:

- Add one repository-level final-state result schema checklist.
- Stabilize comparison mapper expectations across all projects.
- Define total-table output names and required columns.
- Define shared benchmark naming and shared OD or seed assets.
- Current status: largely completed on the repository baseline.

### Phase 2 - Shared Dataset Unification

Run shared dataset unification next:

- Add one first-class shared benchmark centered on `SiouxFalls`.
- Add repository-level OD and seed definitions for shared comparison.
- Add adapter scenarios in each `*_R` project for the shared benchmark.
- Add tests that verify each project can resolve the shared benchmark paths.
- Current status: partially completed. Shared benchmark naming and adapter contracts are in place, but root `data/` runtime migration is still pending.

### Phase 3 - Project Admission Completion

Run project admission completion after dataset unification:

- Finish `SEGAC_R` matrix support.
- Admit `GP4_R` into stable formal comparison.
- Admit `GE_DDRL_R` into stable formal comparison.
- Backfill any missing result fields, timing fields, or contract labels.
- Current status: admission is completed for `SEGAC_R`, `GP4_R`, and `GE_DDRL_R` on the repository comparison baseline.

### Phase 4 - Total Table and Review Maintenance

Run repository-wide reporting after all projects are admitted:

- Add repository-wide total JSON and CSV artifacts.
- Add repository-wide total review Markdown.
- Add tests that protect total-table field completeness.
- Update root README and supporting docs together with behavior changes.
- Current status: repository-wide total-table artifacts exist; stronger completeness tests should expand as root-data migration proceeds.

## Persistent Maintenance Rules

- Always update code, docs, tests, and `CHANGE_LOGS.md` in the same change.
- Always update `docs/R_PROJECTS_INDEX.md` when project status changes.
- Always update `docs/R_DATASET_INDEX.md` when shared or project dataset
  boundaries change.
- Always update comparison docs when track admission or total-table rules
  change.
- Always run repository structure checks after doc or layout updates.
- Never let comparison mappers drift from project result schema for long.
- Never admit a project into formal comparison without stable tests.

## Validation Commands

Run repository validation in the verified environment:

```powershell
conda run -n wangdao python -V
conda run -n wangdao python -m pytest -q test_replication_layout.py
conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py
```

Run project-level validation before changing admission status:

```powershell
conda run -n wangdao python -m pytest -q DDP_R/tests
conda run -n wangdao python -m pytest -q GP3_R/tests
conda run -n wangdao python -m pytest -q CTD_R/tests
conda run -n wangdao python -m pytest -q SEGAC_R/tests
conda run -n wangdao python -m pytest -q FMA_R/tests
conda run -n wangdao python -m pytest -q GP4_R/tests
conda run -n wangdao python -m pytest -q GE_DDRL_R/tests
```
