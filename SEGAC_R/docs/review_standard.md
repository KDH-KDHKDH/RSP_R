# SEGAC_R Review Standard

Use this document as the single public review baseline for `SEGAC_R`.

## Structure

- Always confirm `configs/scenarios`, `configs/presets`, and `configs/runs` all exist.
- Always confirm `artifacts/official`, `artifacts/tuning`, and `artifacts/logs` all exist.
- Always confirm `src/segac_r/algo`, `src/segac_r/eval`, and `src/segac_r/app` all exist.
- Never reintroduce root-level legacy scripts as public template entrypoints.

## Public Entrypoints

- Always confirm the public scripts are `run_single.py`, `run_batch.py`, and `run_matrix.py`.
- Always confirm `run_single` only accepts `mode=single` configs.
- Always confirm `run_batch` only accepts `mode=batch` configs.
- Always confirm `run_matrix` accepts `mode=matrix` configs and writes structured matrix summaries.

## Documentation And Readability

- Always confirm a new reader can find environment setup, public entrypoints, artifact roots, and the reading order from [`README.md`](/F:/project/RSPPaperReplication/SEGAC_R/README.md).
- Always confirm [`docs/README.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/README.md) points to the current authoritative docs instead of deprecated template-planning files.
- Never let legacy docs or legacy outputs become the default reading path.

## Result And Comparison Stability

- Always keep `mean_score`, `best_metric`, `episodes_ran`, and timing fields stable across template updates.
- Always keep `requested_device`, `resolved_device`, `budget_alpha`, `budget_source`, `t_let`, and `budget` stable in formal single-run results.
- Always keep the CPU-only compare run as the default fair timing baseline for repository-level comparison.
- Never change SE-GAC training semantics as part of document cleanup.

## Legacy Boundary

- Always keep root-level `run.py`, `test.py`, `config*.yaml`, `algo/`, and `utils/` classified as legacy audit assets.
- Always keep `outputs/` classified as a legacy compatibility location.
- Never document those paths as the recommended public workflow.

## Required Checks

1. Always run the smoke commands documented in [`README.md`](/F:/project/RSPPaperReplication/SEGAC_R/README.md).
2. Always run `pytest -q SEGAC_R/tests/test_template_scaffold.py`.
3. Always run `pytest -q SEGAC_R/tests/test_template_entrypoints.py`.
4. Always run `pytest -q test_replication_layout.py`.
5. Always update `README.md`, `docs/`, and `CHANGE_LOGS.md` together when the documentation boundary changes.
