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

Current maintained default meaning:

- `comparison_total_table.json` currently holds exactly five repository-level shared batch rows, one for each main sample project `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R`.
- Those rows are generated from project-side batch benchmark reports over the shared `shared_eval` OD set.
- Those rows now keep `task_family`, `primary_metric_name`, `primary_metric_value`, and unified timing fields directly in the generated public surface.
- Only the latest generated `siouxfalls_shared_v1` artifact set should be retained in this directory for the maintained shared sample surface.
- The checked-in files here were regenerated on `2026-04-10` from fresh five-project reruns and now serve as the maintained audited baseline for the current shared sample surface.

Rules:

- Always treat every file in this directory as generated.
- Always regenerate these files from `comparison/configs/*.yaml`.
- Always treat `*_manifest.json` as a normalized inventory of consumed project reports.
- Never hand-edit generated JSON, CSV, or Markdown in this directory.
