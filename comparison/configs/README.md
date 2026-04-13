# Comparison Configs

- Always keep repository-level comparison definitions under `comparison/configs/`.
- Always keep shared benchmark metadata under `comparison/configs/benchmarks/`.
- Always make each comparison entry point at project-side `benchmark_report.json` files.
- Never make `comparison` responsible for project execution overrides.
- Never keep historical generated-entry configs after the repository has moved to project-side benchmark reports.

## Track Config Shape

Each read-only track config should declare:

- `track`
- `benchmark_name`
- `benchmark_family`
- `track_group`
- `paper_role`
- `maturity_level`
- `environment_name`
- `benchmark`
- `entries`
- `output`

Each `entries` item should declare:

- `project`
- `report_glob` or `report_paths`

Optional entry controls:

- `row_metadata`
- `include_aggregate_reports`

`include_aggregate_reports` defaults to `false`. This keeps matrix-level project summaries from duplicating leaf benchmark rows in the total table. Set it to `true` only when the formal track is intentionally defined on project-level aggregate benchmark reports, such as the current shared batch comparison surface.

## Current Read-Only Track

- [`siouxfalls_shared_v1.yaml`](siouxfalls_shared_v1.yaml): default shared SiouxFalls benchmark aggregation over project-side reports from the seven current main sample projects `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R`
- [`chengdu_weekday_peak_multi_od_v1.yaml`](chengdu_weekday_peak_multi_od_v1.yaml): maintained Chengdu weekday-peak 100-OD official aggregation contract over project-side reports from the same seven projects
- This track is read-only and layered. Its project rows still keep `scientific_group_name`, `comparison_view_role`, and `capability_portrait_group` so downstream consumers do not mistake the surface for a flat seven-project leaderboard.

## Supporting Metadata

- [`benchmarks/README.md`](benchmarks/README.md)
- [`benchmarks/chengdu_weekday_peak_multi_od_v1.yaml`](benchmarks/chengdu_weekday_peak_multi_od_v1.yaml)
- [`benchmarks/siouxfalls_shared_v1.yaml`](benchmarks/siouxfalls_shared_v1.yaml)
