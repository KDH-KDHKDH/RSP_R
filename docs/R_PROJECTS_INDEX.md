# `*_R` Projects Index

Use this page as the unified index for every replication directory whose name ends with `R`.

Read first:
1. [IMPLEMENTATION_BASELINE.md](IMPLEMENTATION_BASELINE.md)
2. [R_DATASET_INDEX.md](R_DATASET_INDEX.md)

## Project Matrix

| Project | Positioning | Current Rating | Formal Entry | Config Format | Scientific Placement | Legacy Boundary |
| --- | --- | --- | --- | --- | --- | --- |
| `DDP_R` | Main Python replication directory for DDP | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `observation_only`; Mean-Std CTP row, not strict Mean-Std RSP | maintained `chengdu` public paths now read root canonical scenario tables while shared `SiouxFalls` follows the maintained CTP benchmark-report path |
| `CTD_R` | Lightweight shared-dataset CTD sample project | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered JSON | `strict_mean_std_rsp` | Project-local legacy/demo paths have been removed from the maintained surface |
| `FMA_R` | Shared-dataset FMA/RFMA comparison workspace | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `observation_only`; lower-bound row, not strict SOTA | Project-local simple/legacy paths have been removed from the maintained surface |
| `GP3_R` | Main GP3 Python replication and dual-source audit directory | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `strict_mean_std_rsp`; planning-style `a_priori_path` row | Shared `SiouxFalls` now follows the maintained benchmark-report path while `chengdu` remains an approximate public path over root canonical scenario tables |
| `SEGAC_R` | Templated replication directory for SE-GAC | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `shared_on_time_view`; paper claims unseen-destination support but current public reproduction keeps that capability gap explicit | Root `algo/` and `utils/` still support the migrated code path; flat root entrypoints and flat root configs have been removed |
| `GP4_R` | Gaussian GP4 shared-benchmark sample workspace | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `shared_on_time_view` | `GP4/` is a read-only upstream audit asset |
| `GE_DDRL_R` | Shared-benchmark GE-DDRL training-core sample workspace | `Partially Implemented` | `scripts/run_single.py`, `run_batch.py`, `run_matrix.py` | Layered YAML | `shared_on_time_view` with explicit `Universal` primary-task emphasis in the portrait layer | `GE_DDRL/` is a read-only upstream audit asset |

## Current Progress Snapshot

- All seven `*_R` projects now expose formal `scripts/run_single.py`, `run_batch.py`, and `run_matrix.py`.
- All maintained projects can emit project-side benchmark reports for repository-level aggregation.
- `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now act as the cleaned shared-benchmark sample projects for this repository phase.
- `CTD_R` maintained formal configs are now YAML-first and its maintained training core now uses a torch-backed edge-value update path that can request `cuda`.
- `CTD_R` and `SEGAC_R` now share the same cleaned default `SiouxFalls` teaching contract: canonical root data, shared root OD lists, `od_mode + train_ods_ref + eval_ods_ref`, and evaluation budget `alpha = 1.05`.
- `FMA_R` now follows the same shared root `SiouxFalls` OD contract for its formal public paths, shares the same public comparison metric, and preserves its own fourth-moment / budgeted probability evaluation semantics in native fields.
- `GP4_R` now follows the same shared root `SiouxFalls` OD contract for its formal public paths and keeps `canonical_edge_var` as the only maintained formal variance path.
- `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now expose one shared batch benchmark report each over the tuned five-OD `shared_eval` set, which defines the current repository-level default comparison surface.
- All seven `*_R` projects now also expose a maintained public `Chengdu weekday_peak single_slot` formal path.
- Those seven public Chengdu single-slot paths now write project-side reports under `artifacts/official/benchmarks/chengdu_weekday_peak_single_slot_v1/`.
- All seven `*_R` projects now also expose a maintained `Chengdu weekday_peak multi_od` formal config surface under `chengdu_weekday_peak_multi_od_v1`, using `shared_eval_100 -> shared_eval_100` as the current cross-project official OD contract.
- All seven `*_R` projects now also expose a root-canonical `Anaheim` smoke path for loader and runtime validation.
- All seven `*_R` projects now also expose a maintained Anaheim all-to-one batch config surface on destination `30`; `SEGAC_R` and `GE_DDRL_R` use split `shared_all_to_one_train_18 -> shared_all_to_one_eval_19`, while the other maintained projects use `shared_all_to_one_eval_19 -> shared_all_to_one_eval_19`.
- The maintained shared comparison surface is now explicitly layered rather than read as one mixed total ranking: `strict_mean_std_rsp`, `shared_on_time_view`, `observation_only`, and one all-project capability portrait.
- `DDP_R` now uses that batch surface as the admitted `CTP` sample row: public primary metric `empirical_mean_std_objective`, single public project-specific metric `competitive_ratio`, and `ddp_mean_policy_iterations` retained only inside `native_metrics`.
- `GP3_R` now uses that batch surface as the admitted planning-style `Mean-Std` row: public primary metric `empirical_mean_std_objective`, visible `mean_std_objective_source`, and one public `max_relative_gap` companion metric.
- `CTD_R` uses that batch surface as a shared-eval aggregate over repeated single-OD runs, `SEGAC_R` uses it as true multi-OD train/eval, and `FMA_R` uses it as non-learning multi-OD batch summarization.
- `GP4_R` uses that batch surface as a shared-eval aggregate over repeated single-OD Gaussian GP4 rollouts.
- `GE_DDRL_R` uses that batch surface as a shared-eval aggregate over repeated single-OD `training_core` runs.
- `GP4_R` is now framework-aligned on that surface with `zeta: 1.05` and `backbone_sample_count: 2`, but its current public child traces still largely match shortest-path behavior.
- `GE_DDRL_R` now follows the same shared root `SiouxFalls` OD contract for its formal public paths and keeps `training_core` as the only maintained formal backend.
- Under that shared contract, `single` reads the first OD and `multi` reads the full list.
- `SEGAC_R` matrix support is implemented rather than left as a placeholder path.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now consume the repository-root shared dataset in their maintained runtime paths.
- The latest generated shared batch snapshot reports one row per main sample project in `comparison/outputs/comparison_total_table.json`.

## Current Audit Snapshot

- `CTD_R`: paper / original repo / reproduction all support keeping it on the strict Mean-Std RSP leaderboard.
- `GP3_R`: paper and original code use a relative gap from upper/lower bounds; the public reproduction row now exposes `relative_gap / max_relative_gap` instead of the previous ambiguous `final_gap / max_final_gap`.
- `SEGAC_R`: paper and upstream code remain aligned as a SOTA actor-critic style policy-learning row.
- `GP4_R`: paper and upstream code remain aligned as a Gaussian-process SOTA dynamic-policy row.
- `GE_DDRL_R`: paper and upstream code remain aligned as a universal distribution-model row; strict comparison stays on SOTA while capability portrait separately marks unseen-destination support.
- `FMA_R`: paper and upstream code stay aligned on lower-bound semantics; keep it visible only in the observation group.
- `DDP_R`: paper and upstream code stay aligned on Mean-Std CTP plus decision-list dynamic policy; keep it visible only in the observation group.

## Current Working Goal

- Keep `SiouxFalls` as the default shared benchmark across the repository.
- Use `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` as the style and contract reference for maintained shared-benchmark work.
- Simplify each remaining project by removing unnecessary formal-path compatibility layers rather than adding new wrappers.
- Keep `chengdu` and `anaheim` as explicit scenario families instead of default paths; the current Chengdu public surface is single-slot only and does not replace the default SiouxFalls benchmark.

## Current Baseline

- Always treat `scripts/` plus `configs/runs/` as the only formal entrypoint.
- Always treat `artifacts/official/` as the only formal result directory.
- Always treat each project `README.md` plus `PLAN.md` as the small maintained doc surface for that project.
- Always state data sources, artifact boundaries, and legacy boundaries explicitly in each project README.
- Never treat `outputs/`, legacy `logs/`, or legacy `checkpoints/` as formal interfaces.

## Read-Only Audit Assets

Only index the following directories in this round. Do not restructure them:
- Upstream paper repositories: `FMA/`, `SEGAC/`, `DDP/`, `CTD/`, `GP3/`, `GP4/`, `GE_DDRL/`
- Stage backups: `DDP_R_backup_phase1_20260402_153336/`, `FMA_R_backup_phase0_20260403_132214/`, `SEGAC_R_backup_phase_template_20260403_145043/`
