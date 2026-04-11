# Comparison Outputs

`comparison/outputs/` stores generated repository-level aggregation artifacts.

Current default run writes:

- `siouxfalls_shared_v1.json`
- `siouxfalls_shared_v1.csv`
- `siouxfalls_shared_v1_manifest.json`
- `siouxfalls_shared_v1_summary.json`
- `siouxfalls_shared_v1_summary.csv`
- `comparison_index.json`
- `comparison_review.md`
- `comparison_total_table.json`
- `comparison_total_table.csv`
- `comparison_total_review.md`
- `comparison_total_table_strict_mean_std_rsp.json`
- `comparison_total_table_strict_mean_std_rsp.csv`
- `comparison_total_table_shared_on_time_view.json`
- `comparison_total_table_shared_on_time_view.csv`
- `comparison_total_table_observation_only.json`
- `comparison_total_table_observation_only.csv`
- `comparison_total_table_capability_portrait.json`
- `comparison_total_table_capability_portrait.csv`

Current maintained default meaning:

- `comparison_total_table.json` currently holds exactly seven repository-level shared batch rows, one for each main sample project `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R`.
- Those rows are generated from project-side batch benchmark reports over the shared `shared_eval` OD set.
- Those rows now keep `task_family`, `primary_metric_name`, `primary_metric_value`, and unified timing fields directly in the generated public surface.
- Those rows now also keep scientific layering fields so generated outputs can distinguish `strict_mean_std_rsp`, `shared_on_time_view`, `observation_only`, and the shared capability portrait instead of implying one mixed seven-project total ranking.
- Those rows now keep paper-versus-reproduction capability split fields when needed, so `supports_unseen_destination` stays a public reproduction fact instead of silently standing in for a paper claim.
- Those same four scientific layers are now also exported as standalone JSON/CSV artifacts, so downstream consumers can read `strict_mean_std_rsp`, `shared_on_time_view`, `observation_only`, or `capability_portrait` directly without reparsing the nested total-table summary.
- `DDP_R` is now the admitted `CTP` row on this surface, so generated reviews and total tables must keep the explicit contract warning that it cannot be read as plain `Mean-Std` RSP.
- `GP3_R` is now the admitted planning-style `Mean-Std` row on this surface, so generated reviews and total tables must keep its distinction from sample-based `CTD_R`.
- Only the latest generated `siouxfalls_shared_v1` artifact set should be retained in this directory for the maintained shared sample surface.
- The checked-in files here now serve as the maintained audited baseline for the current seven-project shared sample surface.

Rules:

- Always treat every file in this directory as generated.
- Always regenerate these files from `comparison/configs/*.yaml`.
- Always treat `*_manifest.json` as a normalized inventory of consumed project reports.
- Never hand-edit generated JSON, CSV, or Markdown in this directory.
