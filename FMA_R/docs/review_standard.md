# FMA_R Review Standard

Use this document as the single public review baseline for `FMA_R`.

## Structure

- Always confirm `configs/scenarios`, `configs/presets`, and `configs/runs` all exist.
- Always confirm `artifacts/official`, `artifacts/tuning`, and `artifacts/logs` all exist.
- Always confirm `src/fma_r/algo`, `src/fma_r/eval`, and `src/fma_r/app` all exist.
- Never document legacy compare-wrapper files as the public execution path.

## Public Entrypoints

- Always confirm `run_single.py`, `run_batch.py`, and `run_matrix.py` are the current formal public entrypoints.
- Always confirm every public entrypoint is backed by checked-in run configs and tests.
- Never imply that archived legacy scripts are interchangeable with the formal template path.

## Documentation And Readability

- Always confirm a new reader can find environment setup, current scope, artifact roots, and legacy boundaries from [`README.md`](/F:/project/RSPPaperReplication/FMA_R/README.md).
- Always confirm [`docs/README.md`](/F:/project/RSPPaperReplication/FMA_R/docs/README.md) points to the current authoritative docs instead of deprecated planning duplicates.
- Never let `outputs/` or `legacy/` become the default reading path for the public workflow.

## Result Stability

- Always keep the formal `single / batch / matrix` output contracts stable across documentation cleanup.
- Always keep RFMA-related migrated modules auditable under `src/fma_r/`.
- Never change algorithm semantics as part of document cleanup.

## Audit Boundary

- Always keep [`../FMA`](/F:/project/RSPPaperReplication/FMA) classified as the source-repo audit asset.
- Always keep [`legacy/`](/F:/project/RSPPaperReplication/FMA_R/legacy) classified as archived migration context.
- Always keep `FMA_R` comparison-ready statements scoped to the dedicated `FMA` track.
- Never describe `FMA_R` as fully source-independent while the baseline reference still comes from `../FMA`.

## Required Checks

1. Always run the smoke commands documented in [`README.md`](/F:/project/RSPPaperReplication/FMA_R/README.md).
2. Always run `pytest -q FMA_R/tests/test_phase0_scaffold.py`.
3. Always run `pytest -q FMA_R/tests/test_phase1_single_run.py`.
4. Always run `pytest -q FMA_R/tests/test_batch_run.py`.
5. Always run `pytest -q FMA_R/tests/test_matrix_run.py`.
6. Always run `pytest -q FMA_R/tests/test_phase2_migrated_modules.py`.
7. Always run `pytest -q test_replication_layout.py`.
8. Always update `README.md`, `docs/`, and `CHANGE_LOGS.md` together when the documentation boundary changes.
