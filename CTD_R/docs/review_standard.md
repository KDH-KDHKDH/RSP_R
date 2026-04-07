# CTD_R Review Standard

Use this document as the single review baseline for `CTD_R`.

## Structure

- Always confirm `configs/scenarios`, `configs/presets`, and `configs/runs` all exist.
- Always confirm `artifacts/official`, `artifacts/tuning`, and `artifacts/logs` all exist.
- Always confirm `src/ctd_r/algo`, `src/ctd_r/eval`, and `src/ctd_r/app` all exist.
- Never reintroduce phase-named scripts as public entrypoints.

## Public Entrypoints

- Always confirm the only public scripts are `run_single.py`, `run_batch.py`, and `run_matrix.py`.
- Always confirm `run_single` only accepts `mode=single` run configs.
- Always confirm `run_batch` only accepts `mode=batch` run configs.
- Always confirm `run_matrix` only accepts `mode=matrix` run configs.

## Documentation And Readability

- Always confirm a new reader can find environment setup, the three public entrypoints, and the reading order from [`README.md`](/F:/project/RSPPaperReplication/CTD_R/README.md).
- Always confirm [`docs/README.md`](/F:/project/RSPPaperReplication/CTD_R/docs/README.md) points to the current authoritative docs instead of deprecated phase files.
- Never let legacy docs or legacy outputs pollute the public reading path.

## Result And Behavior Stability

- Always keep `final_policy_objective`, `running_policy_gap_history`, and `episodes_to_within_1pct` stable across template updates.
- Always preserve `comparison_eval.metric_name = success_rate` for repository-level comparison unless a documented benchmark revision changes it.
- Never change CTD learning equations or training semantics as part of documentation cleanup.

## Runtime-Specific Additions

- Always keep runtime review details aligned with [`runtime_plan.md`](/F:/project/RSPPaperReplication/CTD_R/docs/runtime_plan.md) and [`runtime_review_standard.md`](/F:/project/RSPPaperReplication/CTD_R/docs/runtime_review_standard.md).
- Always keep comparison-specific review details aligned with [`comparison_plan.md`](/F:/project/RSPPaperReplication/CTD_R/docs/comparison_plan.md) and [`comparison_review_standard.md`](/F:/project/RSPPaperReplication/CTD_R/docs/comparison_review_standard.md).

## Required Checks

1. Always run the smoke commands documented in [`README.md`](/F:/project/RSPPaperReplication/CTD_R/README.md).
2. Always run `pytest -q CTD_R/tests`.
3. Always run `pytest -q test_replication_layout.py`.
4. Always confirm new accepted results land in `artifacts/`, not `outputs/`.
5. Always update `README.md`, `docs/`, and `CHANGE_LOGS.md` together when behavior or documentation boundaries change.
