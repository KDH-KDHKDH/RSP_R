# DDP_R Review Standard

Use this document as the single public review baseline for `DDP_R`.

## Structure

- Always confirm `configs/scenarios`, `configs/presets`, and `configs/runs` all exist.
- Always confirm `artifacts/official`, `artifacts/tuning`, and `artifacts/logs` all exist.
- Always confirm `src/ddp_r/algo`, `src/ddp_r/eval`, and `src/ddp_r/app` all exist.
- Never reintroduce ad hoc public entrypoints outside `scripts/`.

## Public Entrypoints

- Always confirm the public scripts are `run_single.py`, `run_batch.py`, and `run_matrix.py`.
- Always confirm `run_single` is the public single-run path.
- Always confirm `run_batch` is the public multi-OD path.
- Always confirm `run_matrix` is the public scenario-by-zeta matrix path.

## Documentation And Readability

- Always confirm a new reader can find environment setup, public entrypoints, artifact roots, and comparison boundaries from [`README.md`](/F:/project/RSPPaperReplication/DDP_R/README.md).
- Always confirm [`docs/README.md`](/F:/project/RSPPaperReplication/DDP_R/docs/README.md) points to the current authoritative docs instead of deprecated planning duplicates.
- Never let legacy snapshots in `outputs/` become the default reading path.

## Result And Comparison Stability

- Always keep `competitive_ratio` as the current public comparison metric.
- Always keep `dataset_mode`, `evaluation_contract`, `time_contract`, and `simulation_episodes` stable in formal single results unless a documented benchmark revision changes them.
- Always keep `timing.setup_time_s`, `timing.policy_fit_time_s`, `timing.simulation_time_s`, `offline_time_s`, `online_time_s`, and `total_time_s` stable in formal results.
- Never change DDP algorithm semantics as part of document cleanup.

## Audit Boundary

- Always keep [`../DDP`](/F:/project/RSPPaperReplication/DDP) classified as the source-repo audit asset.
- Always keep public Chengdu `.xlsx` files under [`../DDP/experiment`](/F:/project/RSPPaperReplication/DDP/experiment) as the current canonical public data source.
- Never describe the current workspace as having completed the full paper baseline comparison suite.

## Required Checks

1. Always run the smoke commands documented in [`README.md`](/F:/project/RSPPaperReplication/DDP_R/README.md).
2. Always run `pytest -q DDP_R/tests/test_phase1_skeleton.py`.
3. Always run `pytest -q comparison/tests/test_runner.py`.
4. Always run `pytest -q test_replication_layout.py`.
5. Always update `README.md`, `docs/`, and `CHANGE_LOGS.md` together when the documentation boundary changes.
