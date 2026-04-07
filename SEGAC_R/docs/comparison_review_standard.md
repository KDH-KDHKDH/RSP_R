# SEGAC_R Comparison Review Standard

## Scope

This standard only reviews the comparison-ready repair layer for `SEGAC_R`.

## Acceptance Rules

- Always keep `mean_score` as the public comparison metric.
- Always expose `requested_device` and `resolved_device` in single-run results.
- Always expose `budget_alpha`, `budget_source`, `t_let`, and `budget` in single-run results.
- Always keep `budget_source` fixed as `alpha_times_t_let` in this phase.
- Always provide a CPU-only compare run for fair timing.
- Always keep the `auto` compare run available for best-effort hardware inspection.
- Never report CPU-only timing using a run that resolved to `cuda`.

## Config Review

- Always keep compare scenarios in `configs/scenarios/`.
- Always keep compare presets in `configs/presets/`.
- Always keep compare run entrypoints in `configs/runs/`.
- Always make the CPU-only compare run explicit in config instead of relying on environment-side masking.

## Schema Review

- Always document `t_let` and `budget_source` in `docs/result_schema.md`.
- Always keep timing fields split into warm start, training, after-train eval, and after-load eval.
- Never remove `mean_score`, `best_metric`, or `episodes_ran` in the same change.

## Validation

- Always run `pytest -q SEGAC_R/tests/test_template_entrypoints.py`.
- Always run `pytest -q comparison/tests/test_runner.py`.
- Always run `pytest -q test_replication_layout.py`.
- Always confirm that `comparison/configs/learning_track.yaml` points to the intended fair baseline.
