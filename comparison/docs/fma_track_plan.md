# FMA Track Plan

## Goal

Add `FMA_R` to the repository-level comparison workspace as a dedicated probability-style benchmark instead of forcing it into the existing `routing track`.

## Scope

- Always keep the first public `FMA` benchmark on `SiouxFalls`.
- Always use a fixed OD list checked into repository config.
- Always keep `kappa=0.3`, `tf=1.05`, and `K=20` explicit in config and outputs.
- Always keep the public metric as `prob_true`.
- Never reinterpret `tf` or `kappa` as `zeta`.

## Deliverables

- `comparison/configs/fma_track.yaml`
- `comparison/configs/od_lists/fma_sioux_public_v1.yaml`
- row-level `fma_track.json/csv`
- aggregated `fma_track_summary.json/csv`
- generated review text that explains the metric and timing contract
