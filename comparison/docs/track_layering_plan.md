# Comparison Shared Surface Plan

Use the repository-level comparison surface as one read-only shared benchmark entry rather than a collection of project-execution tracks.

## Current Surface

- The default repository entry is `siouxfalls_shared_v1`.
- The current main sample projects on that surface are `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R`.
- The surface is layered instead of flat:
  - `strict_mean_std_rsp`: `CTD_R`, `GP3_R`
  - `shared_on_time_view`: `SEGAC_R`, `GP4_R`, `GE_DDRL_R`
  - `observation_only`: `FMA_R`, `DDP_R`
  - `capability_portrait`: all seven projects
- Project-native evaluation meaning and timing meaning remain explicit through `evaluation_contract`, `time_contract`, `native_metric_name`, and capability fields.

## Rules

- Always keep `comparison` read-only over project-side `benchmark_report.json` files.
- Always treat the shared surface as one annotated index with explicit scientific grouping rather than one mixed total ranking.
- Always compare rows only after checking `task_family`, `primary_metric_name`, `native_metric_name`, `dataset_mode`, `evaluation_contract`, and `time_contract`.
- Always treat `supports_unseen_destination` as the current public reproduction fact and keep paper-versus-reproduction mismatches explicit through dedicated fields.
- Never restore generated-entry or project-execution comparison configs after cleanup.

## Interpretation

- Read `comparison_total_table.json` as an annotated index, not a seven-project unified ranking.
- Read `comparison_total_table_<layer>.json` when a downstream consumer needs one direct scientific layer instead of the full annotated index.
- Read `scientific_group_name`, `comparison_view_role`, `strictly_comparable`, and `shared_metric_comparable` before comparing rows.
- Read `native_metrics` for project-specific detail such as CTD algorithm breakdowns, SEGAC training-side signals, FMA baseline-versus-reproduction audit values, and DDP or GP3 companion diagnostics.
- Read `supports_unseen_destination`, `paper_supports_unseen_destination`, and `reproduction_supports_unseen_destination` together when capability claims matter.
- Read `total_time_s` carefully for `FMA_R`, because it still includes the baseline reference pass in addition to reproduction time.
