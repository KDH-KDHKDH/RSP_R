# FMA_R Comparison Plan

## Goal

Bring `FMA_R` into the repository-level comparison workspace as a dedicated probability-style track with an explicit public metric and timing contract.

## Scope

- Always keep the first public comparison limited to `FMA_R`.
- Always keep the first benchmark on `SiouxFalls`.
- Always keep the public comparison metric as `prob_true`.
- Always keep `offline_time_s` aligned to RFMA reproduction solve time.
- Never force `FMA_R` into the existing `routing track` `competitive_ratio` table.

## Deliverables

- Formal `single / batch / matrix` entrypoints
- Stable `FMA_R` result schema
- Repository-level `comparison/configs/fma_track.yaml`
- Generated `fma_track.json/csv` and `fma_track_summary.json/csv`
- Review text that explains the dedicated metric and timing contract
