# Comparison Shared Surface Plan

Use the repository-level comparison surface as one read-only shared benchmark entry rather than a collection of project-execution tracks.

## Current Surface

- The default repository entry is `siouxfalls_shared_v1`.
- The current main sample projects on that surface are `CTD_R`, `SEGAC_R`, and `FMA_R`.
- All three projects share the same public comparison metric `on_time_rate`.
- Project-native evaluation meaning and timing meaning remain explicit through `evaluation_contract`, `time_contract`, and `native_metrics`.

## Rules

- Always keep `comparison` read-only over project-side `benchmark_report.json` files.
- Always treat `CTD_R`, `SEGAC_R`, and `FMA_R` as one shared benchmark teaching surface.
- Always compare rows only after checking `metric_name`, `dataset_mode`, `evaluation_contract`, and `time_contract`.
- Never restore generated-entry or project-execution comparison configs after cleanup.

## Interpretation

- Read `metric_value` as one shared public comparison field.
- Read `native_metrics` for project-specific detail such as CTD algorithm breakdowns, SEGAC training-side signals, and FMA baseline-versus-reproduction audit values.
- Read `total_time_s` carefully for `FMA_R`, because it still includes the baseline reference pass in addition to reproduction time.
