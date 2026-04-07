# Comparison Workspace

`comparison/` stores the repository-level comparison pipeline for the current `*_R` reproductions.

Supporting design and review docs are indexed in [`docs/README.md`](/F:/project/RSPPaperReplication/comparison/docs/README.md).

Current scope:

- Always run comparisons inside `conda activate wangdao`.
- Always keep contract-distinct runs in separate tracks.
- Always record environment metadata, requested device, resolved device, and split wall-clock timing.
- Never force a fake unified score across incomparable projects.

Canonical shared benchmark metadata:

- `configs/benchmarks/siouxfalls_shared_v1.yaml`
- `configs/od_lists/siouxfalls_shared_smoke_v1.yaml`
- `configs/seed_lists/learning_track_v1.yaml`
- `siouxfalls_shared_v1` is the repository-level shared benchmark name for the first public SiouxFalls baseline.

Current public tracks:

- `configs/routing_track.yaml`: `DDP_R` vs `GP3_R` on Chengdu weekday peak, OD list `chengdu_weekday_peak_v1` with 5 fixed OD pairs, `zeta in {1, 5, 10}`.
- `configs/od_lists/chengdu_weekday_peak_v1.yaml` is the checked-in routing benchmark definition for the first multi-OD expansion.
- `DDP_R` routing rows now explicitly expose `setup_time_s`, `policy_fit_time_s`, `simulation_time_s`, `evaluation_contract`, and `simulation_episodes`.
- `GP3_R` routing rows now explicitly expose `dataset_mode`, `covariance_mode`, `evaluation_contract`, and `time_contract`.
- Current `GP3_R` Chengdu comparison rows remain an approximate public benchmark: `dataset_mode = chengdu_stub_from_ddp_xlsx`, `covariance_mode = diagonal_from_sigma`.
- Routing outputs now also generate `routing_track_summary.json` and `routing_track_summary.csv` with per-project and per-project-zeta aggregates across the fixed OD list.
- `configs/learning_track.yaml`: `CTD_R` vs `SEGAC_R` on shared `siouxfalls_shared_v1`, OD `1 -> 24`, fixed seed list `learning_track_v1 = {0, 1, 2, 3, 4}`.
- `configs/seed_lists/learning_track_v1.yaml` is the checked-in learning benchmark definition for the first multi-seed expansion.
- `CTD_R` compare runs now add a post-train `success_rate` audit under `LET mean cost * budget_alpha`.
- `SEGAC_R` learning-track runs now default to a CPU-only fair timing baseline, while the original `auto` compare run remains available for best-effort hardware inspection.
- Learning outputs now also generate `learning_track_summary.json` and `learning_track_summary.csv` with per-project aggregates across the fixed seed list.
- `configs/fma_track.yaml`: `FMA_R` on shared `siouxfalls_shared_v1`, fixed OD list `fma_sioux_public_v1` with 3 OD pairs, `kappa=0.3`, `tf=1.05`, `K=20`.
- `configs/od_lists/fma_sioux_public_v1.yaml` is the checked-in benchmark definition for the first public `FMA` track.
- `FMA_R` rows explicitly expose `prob_true`, `variance_mode`, `reference_time_s`, `reproduction_time_s`, `evaluation_contract`, and `time_contract`.
- FMA outputs also generate `fma_track_summary.json` and `fma_track_summary.csv` with project-level aggregates across the fixed OD list.
- `configs/gp4_track.yaml`: `GP4_R` on shared `siouxfalls_shared_v1`, OD list `siouxfalls_shared_smoke_v1` with fixed OD pairs and `zeta=1.0`.
- `GP4_R` rows expose `on_time_arrival_probability`, `dataset_mode`, `distribution_mode`, `evaluation_contract`, and `graph_name`.
- `configs/ge_ddrl_track.yaml`: `GE_DDRL_R` on shared `siouxfalls_shared_v1`, OD list `siouxfalls_shared_smoke_v1` with fixed OD pairs and the repository-default `rsp_parameter=1.0`.
- `GE_DDRL_R` rows expose `success_rate`, `rsp_type`, `rsp_parameter`, `policy_backend`, `sample_count`, `decision_step_count`, `evaluation_contract`, and `time_contract`.
- `GE_DDRL_R` now reads the repository-level canonical Sioux edge table for the public shared benchmark while keeping its deterministic fixed-kappa sigma surrogate contract.
- `DDP_R` and `GP3_R` also expose repository-level `siouxfalls_shared_v1` adapters for project-local smoke, batch, and matrix runs, even though the current public routing track remains on Chengdu.

Current implementation snapshot:

- All seven `*_R` projects are now comparison-admitted through `comparison/runner.py`.
- `SEGAC_R`, `GP4_R`, and `GE_DDRL_R` no longer sit outside formal comparison coverage.
- Repository-wide total-table artifacts are generated alongside track-specific artifacts.
- Shared benchmark naming is repository-level, and the public `SiouxFalls` consumers `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now run against canonical root data while `DDP_R` and `GP3_R` remain transitional.
- The current public routing track remains on Chengdu; shared `SiouxFalls` routing adapters exist at the project level but are not yet the main public routing comparison contract.

Track meaning:

- Always treat tracks as internal comparison groupings.
- Always use tracks to keep projects with different contracts readable and auditable.
- Always plan one repository-wide total table above track outputs.
- Never treat a repository-wide total table as permission to fake one shared metric across all algorithms.

Run the full comparison workflow:

```bash
conda activate wangdao
python comparison/scripts/run_all_tracks.py
```

The default entrypoint now validates that the generated `comparison_index.json` contains the same ordered track list as the requested default or explicit track configs.
The current default list is the root-data-migrated shared `SiouxFalls` set: `learning`, `fma`, `gp4`, and `ge_ddrl`.
The Chengdu `routing_track.yaml` remains available as an explicit run target, but it is currently outside the default full-run set while repository-level `chengdu` migration is deferred.

Outputs are written under [`comparison/outputs/`](./outputs/README.md):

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
