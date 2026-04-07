# Repository Final State Review Standard

Use this checklist before accepting any repository-level batch as progress
toward the final state.

## A. Scope and Claim Discipline

- Always review the repository against the repository baseline rather than paper
  parity claims.
- Always describe each project as `Implemented`, `Partially Implemented`, or
  `Not Yet Comparison-Ready`.
- Always keep project claim language aligned with runnable entrypoints and test
  coverage.
- Never claim repository final-state completion while any of the seven projects
  remains outside formal comparison.

## B. Shared Dataset Readiness

- Always verify that one canonical shared benchmark exists for all seven
  projects.
- Always verify that benchmark-family metadata is registered under
  `data/registry/datasets.yaml`.
- Always verify that project adapter contracts are registered under
  `data/registry/adapter_mapping.yaml`.
- Always verify that the shared benchmark is documented in
  `docs/R_DATASET_INDEX.md`.
- Always verify that OD lists, seed lists, and benchmark names are versioned in
  repository-level configs.
- Always verify that each project documents how it adapts the shared benchmark
  into project-local inputs.
- Always distinguish between `contract-level ready` and `runtime-level migrated`
  when reviewing shared benchmark claims.
- Never accept a project into formal comparison if it cannot run the shared
  benchmark.
- Never describe `data/datasets/*` as the active runtime source if the scenario
  still resolves a project-local or upstream path.

## C. Project Entrypoint Readiness

For every `*_R` project:

- Always verify:
  - `scripts/run_single.py`
  - `scripts/run_batch.py`
  - `scripts/run_matrix.py`
- Always verify layered config precedence `scenario < preset < run`.
- Always verify formal result, tuning, and log directories exist.
- Never accept root-level legacy scripts or `outputs/` as formal entrypoints.

## D. Main Algorithm Readiness

- Always verify that each project runs its main algorithm rather than a hidden
  placeholder path.
- Always verify that approximation or surrogate modes are explicit in config and
  result fields.
- Always verify that fail-loud behavior is preserved for missing data, invalid
  config, and invalid graph state.
- Never swallow dataset, runtime, or config errors.

## E. Result Contract Readiness

- Always verify that formal results expose stable top-level fields required by
  repository comparison.
- Always verify metric fields, status fields, and timing fields are present or
  explicitly null by contract.
- Always verify result files expose contract labels such as `dataset_mode`,
  `evaluation_contract`, `time_contract`, or project-equivalent labels.
- Never publish formal comparison rows with undocumented missing fields.

## F. Comparison Admission Readiness

- Always verify that every project can be executed from `comparison/runner.py`.
- Always verify that track-level outputs remain stable and test-covered.
- Always verify that a repository-wide total table can include the project
  without losing contract annotations.
- Always verify that total-table rows preserve the original metric name rather
  than forcing a fake metric conversion.
- Never force one fake total ranking across incomparable metrics.

## G. Track and Total-Table Rules

- Always treat tracks as internal organization for comparison execution.
- Always treat the repository-wide total table as the top-level repository
  summary artifact.
- Always annotate each total-table row with project, track, metric, dataset, and
  timing contracts.
- Always include review text that explains why some rows are not directly
  comparable.
- Never sort or present the repository-wide total table as if it were one
  unified competition score unless a real shared metric has been defined.

## H. Test Requirements

Minimum repository acceptance requires:

- project-level tests for each changed project
- `comparison/tests/test_runner.py`
- `test_replication_layout.py`
- regression tests for any new mapper, summary, or dataset-registry logic

Run:

```powershell
conda run -n wangdao python -m pytest -q test_replication_layout.py
conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py
```

Run project suites as needed:

```powershell
conda run -n wangdao python -m pytest -q DDP_R/tests
conda run -n wangdao python -m pytest -q GP3_R/tests
conda run -n wangdao python -m pytest -q CTD_R/tests
conda run -n wangdao python -m pytest -q SEGAC_R/tests
conda run -n wangdao python -m pytest -q FMA_R/tests
conda run -n wangdao python -m pytest -q GP4_R/tests
conda run -n wangdao python -m pytest -q GE_DDRL_R/tests
```

## I. Documentation Maintenance

- Always update `README.md` when repository-level planning or comparison entry
  rules change.
- Always update `docs/R_PROJECTS_INDEX.md` when admission status changes.
- Always update `docs/R_DATASET_INDEX.md` when shared benchmark or dataset
  boundaries change.
- Always update `CHANGE_LOGS.md` in Chinese for every behavior, layout, or
  documentation boundary change.
- Never leave long-lived planning or review docs unlinked from repository entry
  docs.

Current documentation expectation for the ongoing migration:

- Always update repository docs to show which milestones are already implemented
  and which remain transitional.
- Always document the current data-source boundary explicitly when root `data/`
  exists but runtime migration is not complete.
- Never collapse scaffolded registry work and completed runtime migration into
  the same claim.

## J. Reject Conditions

Reject the batch if any of the following holds:

- any of the seven projects lacks runnable `single / batch / matrix`
- any project lacks tests protecting formal entrypoints
- the shared benchmark is missing or undocumented
- a comparison row hides contract differences
- the repository-wide total table drops metric or contract labels
- repository docs and tests drift from the implemented behavior
