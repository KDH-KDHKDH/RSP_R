# Comparison Outputs

`comparison/outputs/` stores repository-level comparison products.

Generated files:

- `routing_track.json`
- `routing_track.csv`
- `routing_track_summary.json`
- `routing_track_summary.csv`
- `learning_track.json`
- `learning_track.csv`
- `learning_track_summary.json`
- `learning_track_summary.csv`
- `fma_track.json`
- `fma_track.csv`
- `fma_track_summary.json`
- `fma_track_summary.csv`
- `gp4_track.json`
- `gp4_track.csv`
- `gp4_track_summary.json`
- `gp4_track_summary.csv`
- `ge_ddrl_track.json`
- `ge_ddrl_track.csv`
- `ge_ddrl_track_summary.json`
- `ge_ddrl_track_summary.csv`
- `comparison_index.json`
- `comparison_review.md`
- `comparison_total_table.json`
- `comparison_total_table.csv`
- `comparison_total_review.md`

Rules:

- Always treat every file in this directory as a generated comparison product.
- Always regenerate them from `comparison/configs/*.yaml`.
- Never hand-edit generated JSON or CSV outputs.
