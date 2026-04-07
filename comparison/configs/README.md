# Comparison Configs

- Always keep repository-level comparison definitions under `comparison/configs/`.
- Always keep shared benchmark metadata under `comparison/configs/benchmarks/`.
- Always point each entry at a formal project run config under `*_R/configs/runs/`.
- Always keep the public comparison split into independent tracks instead of forcing one fake total ranking.
- Always allow a repository-wide total table only when each row keeps its original metric and contract labels.
- Never mix routing metrics and learning metrics into one fake total ranking.

Current track configs:

- `routing_track.yaml`
- `learning_track.yaml`
- `fma_track.yaml`
- `gp4_track.yaml`
- `ge_ddrl_track.yaml`

Supporting benchmark definitions:

- `benchmarks/README.md`
- `benchmarks/siouxfalls_shared_v1.yaml`
- `od_lists/chengdu_weekday_peak_v1.yaml`
- `od_lists/fma_sioux_public_v1.yaml`
- `od_lists/gp4_sioux_smoke_v1.yaml`
- `od_lists/siouxfalls_shared_smoke_v1.yaml`
- `seed_lists/learning_track_v1.yaml`
