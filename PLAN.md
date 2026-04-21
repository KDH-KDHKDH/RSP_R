# RSPPaperReplication Plan

## Document Role

- `PLAN.md` is the repository-level phase and milestone document.
- It records:
  - current repository status
  - completed milestones
  - current phase goal
  - next phase and long-range roadmap
- It does not act as the step-by-step execution checklist for the current round.
- The active execution queue, current task ordering, and immediate delivery checks now live in [`guide.md`](guide.md).

## Current Status

- The repository-level doc spine is already reduced to a small formal surface.
- `comparison/` is now a read-only aggregator over project-side benchmark reports.
- A repository-root `frontend/` result explorer is now added as a separate read-only presentation layer over official benchmark outputs, with map-driven config and currently enabled `SiouxFalls` plus one GE-aligned `Anaheim` subset delivery.
- `comparison/catalog.py` plus `comparison/notebooks/comparison_dashboard.ipynb` now provide a maintained read-only debug surface for checking latest project artifacts, timestamps, missing outputs, and existing track snapshots without changing the runner contract.
- `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` are now the current shared-benchmark sample projects for shared dataset usage and formal result contracts.
- The default `siouxfalls_shared_v1` comparison surface is now the maintained Sioux `10 + 10` shared surface, scoped to one explicit shared batch benchmark report per main sample project and aligned to the same formal OD contract where applicable.
- Those seven sample projects now also define the repository's current public timing-field contract: fixed keys with `null` for non-applicable phases instead of fake `0.0` placeholders.
- Those seven sample projects now emit the maintained paper-facing public fields directly from project-side reports: `task_family`, `primary_metric_name`, `primary_metric_value`, shared empirical statistics, unified timing fields, and one public project-specific metric pair.
- `comparison` now carries `task_family` and `primary_metric_name` directly into JSON, CSV, and review outputs instead of flattening every row into one fake `on_time_rate` surface.
- `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now define the seven-project maintained shared sample surface on `SiouxFalls`.
- The checked-in generated comparison snapshot was rebuilt from regenerated project-side reports and is now the maintained audited baseline for the seven-project shared sample surface.
- The default shared comparison snapshot now also carries an explicit scientific layering contract: `strict_mean_std_rsp`, `shared_on_time_view`, `observation_only`, and one all-project capability portrait group.
- `CTD_R` now keeps its `Mean-Std` shared batch primary metric on the formal `empirical_mean + zeta * empirical_std` surface, exposes `empirical_sota_at_T` only as a supplementary field, and splits primary versus supplementary evaluation contracts in the public row.
- `CTD_R` and `GP4_R` matrix paths now also write matrix-level `benchmark_report.json`, and `CTD_R` plus `SEGAC_R` now expose maintained shared-benchmark matrix configs instead of only template smoke wrappers.
- `CTD_R` now also keeps a YAML-first maintained config surface plus a torch-backed training core that can request `cuda` for training.
- `DDP_R` now keeps `task_family = CTP` on the shared public surface, exposes `empirical_mean_std_objective` as its primary metric, and keeps `competitive_ratio` as its single public project-specific companion metric.
- `GP3_R` now keeps `task_family = Mean-Std` on the shared public surface, exposes `empirical_mean_std_objective` as its primary metric, and keeps `max_relative_gap` as its single public project-specific companion metric.
- The current tuned five-OD `siouxfalls_shared_v1` anchor rows are now `CTD_R = 12.49669616129709`, `GP3_R = 12.485936971393865`, `DDP_R = 11.945378855963902`, `SEGAC_R = 0.5453333377838135`, `GP4_R = 0.69375`, `GE_DDRL_R = 0.74375`, and `FMA_R = 0.9633849617157647` on their respective public primary metrics.
- `GP4_R` is now stable on the shared formal path with `zeta: 1.05` and `backbone_sample_count: 2`, but the latest public result still mainly reflects budget relaxation rather than a visibly different route choice from shortest path.
- `GE_DDRL_R` is now admitted on the shared formal path through the maintained `training_core` backend, keeps `task_family = Universal`, and exposes `empirical_sota_at_T` plus supplementary distribution and generalization fields on the shared public row.
- `data/datasets/chengdu/` is now a canonical-ready four-scenario family with one shared topology file, maintained scenario edge tables, and preferred scenario-flat runtime directories that mirror the `SiouxFalls` surface as `edges.csv + demand.csv + odlists.yaml + meta.yaml`.
- `data/datasets/anaheim/` is now a canonical-ready expansion family with one flat runtime surface `edges.csv + demand.csv + odlists.yaml + meta.yaml`, built from TNTP topology and demand plus public DDP/FMA/GE_DDRL cost alignment and DDP stochastic edge fields.
- `data/datasets/anaheim/odlists.yaml` now keeps the maintained `50 + 50` contract; all seven top-level maintained batch scenarios still point at that source pool, while runners materialize it in different ways (`DDP_R / GP3_R / FMA_R / GP4_R` merged `100` ODs, `CTD_R` repeated child runs, `SEGAC_R` repeated upstream-style single-OD child runs grouped by split, `GE_DDRL_R` GE-specific grouped single-destination split training).
- `GE_DDRL_R` maintained batch rows now also keep separate train-side and eval-side after-load evaluation summaries before the unified aggregate metric is emitted.
- Root-canonical `Anaheim` smoke paths are now retained only under each project's `configs/legacy/` surface for loader and runtime validation.
- Those seven projects now also have maintained Anaheim `50 + 50` batch run configs, and cross-project execution is now documented only through per-project maintained configs instead of repository-root one-click launchers.
- `SEGAC_R` maintained batch runs on `SiouxFalls / Anaheim / Chengdu` now all request `cuda` for training and keep `cpu` for after-load online evaluation.
- `DDP_R`, `GP3_R`, `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now all retain a supplementary public `Chengdu weekday_peak single_slot` path under `configs/legacy/`.
- The current project-side Chengdu public reports are now emitted under one shared benchmark name `chengdu_weekday_peak_single_slot_v1`, and `comparison/configs/chengdu_weekday_peak_single_slot_v1.yaml` can aggregate them as a read-only track.
- Those seven projects now also retain a supplementary `Chengdu weekday_peak multi_od` config surface under benchmark name `chengdu_weekday_peak_multi_od_v1`, with `shared_eval_100 -> shared_eval_100` as the current cross-project supplemental OD contract.
- That supplementary `Chengdu weekday_peak multi_od` surface now lives under per-project `configs/legacy/` instead of top-level maintained configs.
- The repository-level environment contract is now rooted at `uv-py312` on Python `3.12`, with dependency management centralized in the root `pyproject.toml`.
- Root shared data in `data/datasets/siouxfalls/` remains the default benchmark family for formal cross-project work.

## Current Goal

- Keep shrinking the repository into a small, auditable, teaching-friendly system.
- Keep `SiouxFalls` as the default shared benchmark family across maintained `*_R` projects.
- Keep the regenerated seven-project `SiouxFalls` outputs and the rebuilt `comparison/outputs/` snapshot as the current audited source of truth for repository-level shared comparison.
- Reorganize paper-facing metrics into one explicit cross-project protocol that keeps task families, timing semantics, and project-specific metrics comparable without flattening them into one fake objective.
- Keep all seven admitted projects on the same cleaned shared-sample comparison pattern while `Chengdu` stays as a supplementary evidence surface rather than the thesis-side third main benchmark.
- Convert the current engineering state into one thesis-ready benchmark package with `SiouxFalls + Anaheim` as the two main benchmark surfaces and `Chengdu` as a supplementary surface for selected algorithms.
- Keep `tuned5` as the Chengdu supplementary tuning surface and `shared_eval_100` as the current formal multi-OD Chengdu config surface, without changing the repository default benchmark away from `SiouxFalls`.
- Keep `Anaheim` as the medium-scale thesis main benchmark beside `SiouxFalls`, not as an appendix-only layer.
- Keep environment setup, validation, and execution instructions consolidated on the root `uv` workflow instead of the retired machine-local `wangdao` conda path.
- Keep the new notebook debug surface read-only and derived from project-side reports plus existing `comparison/outputs/` files rather than introducing a second execution path.
- Keep the root `frontend/` explorer read-only and config-driven; `SiouxFalls` now exposes the full public `20` OD surface and `Anaheim` currently exposes the largest GE-aligned destination cluster rather than the full `50 + 50` union.
- Continue removing redundant project-local compatibility layers, docs, tests, outputs, and obsolete comparison configs from formal paths.
- Keep project-side result contracts clear so `comparison/` stays a read-only aggregator.

## Current Phase

- Repository default benchmark phase: `SiouxFalls shared v1` remains the audited default reference surface.
- Active execution phase:
  - thesis main benchmarks: `SiouxFalls shared v1` plus `Anaheim shared_50x50 v1`
  - supplementary benchmark family: `Chengdu weekday_peak`
- Current phase objective:
  1. freeze the thesis-side experiment package and figure or table plan
  2. keep the seven-project `SiouxFalls shared v1` baseline stable as the first formal result surface
  3. keep `Anaheim shared_50x50` stable as the medium-scale formal verification surface
  4. keep `Chengdu tuned5` and `multi_od` as supplementary evidence surfaces for the subset of algorithms with credible public paths
  5. extend supplementary Chengdu evidence only after the two main benchmark surfaces are stable

## Current Plan

1. Keep `SiouxFalls` as the repository default benchmark and treat the current seven-project tuned five-OD shared sample surface as the stable audited style reference while the paper-facing expansion work is prepared.
2. Keep the regenerated seven-project project-side reports and rebuilt `comparison/outputs/` files as the maintained source of truth unless a later rerun explicitly replaces them.
3. Reorganize the metric protocol from `MyPaper/docs/metric.md` into one maintained cross-project comparison contract with four fixed layers for every project: primary task metric, shared empirical statistics, efficiency fields, and applicability or generalization fields.
4. Group paper-facing comparisons by task family instead of forcing one scalar ranking across incompatible objectives: `SOTA`, `Mean-Std`, `alpha-reliable / universal`, `bound / approximation`, and `CTP`; never rank `DDP_R` as if it were the same objective as plain RSP unless a shared CTP dataset contract is explicitly constructed.
5. Keep the generated `SiouxFalls` paper-facing outputs layered into strict leaderboards, observation rows, and one capability portrait; never emit a mixed seven-project total ranking on that shared surface.
6. Keep the shared public row schema stable and extend project-side benchmark reports only through explicit fields such as primary metric family, empirical mean or std, empirical `SOTA@T`, empirical `t_alpha`, offline time, online decision time, prior-knowledge requirement, output type, and project-specific diagnostics such as bound gap, proactive gain, competitive ratio, or generalization quality.
7. Keep `DDP_R` stable as the admitted `CTP` sample on the shared `SiouxFalls` surface, keep `GP3_R` stable as the admitted planning-style `Mean-Std` sample, and extend the paper-facing schema only through explicit project-side benchmark report fields.
8. Treat the current `chengdu_weekday_peak_single_slot_v1` surface as the first maintained public Chengdu checkpoint rather than a thesis main benchmark.
9. Keep `data/datasets/chengdu/` canonical-ready with one explicit note that `demand.csv` is currently a sparse public single-slot contract, not a full paper-equivalent demand matrix.
10. Keep the current Chengdu public deviations explicit: `GP3_R` remains approximate because of `chengdu_mapA.mat`, `CTD_R` uses sparse demand plus `let_path_surrogate`, and `FMA_R` uses a public LET surrogate baseline.
11. After the two thesis main benchmark surfaces are stable, continue Chengdu only as a stronger supplementary track with broader OD, budget, and report contracts.
12. Validate each Chengdu expansion step with the existing structure and comparison tests plus project-local benchmark smoke or batch tests; only promote a later Chengdu paper surface after its project-side reports, docs, and comparison admission all agree.

## Near-Term Milestones

1. The thesis-side main benchmark package is frozen as `SiouxFalls + Anaheim`.
2. Chengdu supplementary benchmark evidence is organized only for the subset of algorithms with credible public paths and explicit boundary notes.
3. `CTD_R`, `SEGAC_R`, and `GE_DDRL_R` request `cuda` on maintained `SiouxFalls / Anaheim / Chengdu` active presets, record training-device and CPU after-load evaluation metadata, and fall back honestly when `cuda` is unavailable.
4. `GE_DDRL_R` exposes supplementary unseen-OD evaluation metrics on the maintained `SiouxFalls shared v1` surface, while `SEGAC_R` keeps only the paper-versus-reproduction capability gap explicit on the maintained public row.
5. Repository-level Chengdu tuned5 comparison output is rebuilt only when enough project-side supplementary evidence exists.
6. Tuned5 parameters are promoted to larger `50 / 100 OD` surfaces only after their supplementary-evidence role is explicit.

## Current SiouxFalls Contract Shift

- The maintained `SiouxFalls shared v1` surface is now centered on the simplified `10 + 10` all-to-one contract.
- `DDP_R`, `GP3_R`, and `FMA_R` now consume that surface as a merged `shared_train_10 + shared_eval_10` `20`-OD maintained batch contract.
- `CTD_R` now aggregates that same merged `shared_train_10 + shared_eval_10` `20`-OD surface through repeated single-OD child runs.
- All seven top-level maintained `SiouxFalls` batch scenarios now record `shared_train_10 -> shared_eval_10`.
- `DDP_R`, `GP3_R`, `FMA_R`, and `GP4_R` materialize that split contract as a merged `20`-OD surface, `CTD_R` aggregates it through repeated child runs, `SEGAC_R` aggregates it through repeated upstream-style single-OD runs grouped by split, and `GE_DDRL_R` keeps a learned split train/eval path.

## Current Chengdu Adapter Audit

- `siouxfalls` and `chengdu` now share one canonical edge-column contract at the root data layer: `edge_id`, `from`, `to`, `length`, `free_flow_time`, `cost_mean`, `cost_var`, `cost_std`, `capacity`, and `traversal_probability`.
- The current root-data difference is layout rather than column semantics: `siouxfalls` keeps one maintained `edges.csv`, while `chengdu` keeps one shared topology file plus four maintained public scenario edge tables.
- `DDP_R` is now already satisfied by canonical `chengdu`: it only needs `from`, `to`, `length`, `cost_mean`, `cost_std`, `traversal_probability`, plus scenario-flat `odlists.yaml`.
- `GP3_R` is now already satisfied by canonical `chengdu`: it only needs `from`, `to`, `cost_mean`, `cost_var`, plus scenario-flat `odlists.yaml`, and it still keeps `GP3/chengdu_mapA.mat` only as a structure-alignment reference for the approximate public path.
- `SEGAC_R` is data-ready for `chengdu`: it needs `from`, `to`, `cost_mean`, `cost_var`, plus scenario-flat `odlists.yaml`; current blocking work is runner and scenario acceptance rather than missing data.
- `FMA_R` is data-ready for `chengdu`: it needs `from`, `to`, `cost_mean`, and can optionally read `cost_var`; current blocking work is runner and scenario acceptance rather than missing data.
- `GP4_R` is data-ready for `chengdu`: it needs `from`, `to`, `cost_mean`, `cost_var`, plus scenario-flat `odlists.yaml`; current blocking work is code that still hard-limits the formal path to `map_name = sioux` and `variance_source = canonical_edge_var` on the Sioux-only surface.
- `GE_DDRL_R` is data-ready for `chengdu`: it needs `edge_id`, `from`, `to`, `cost_mean`, `cost_std`, `cost_var`, plus scenario-flat `odlists.yaml`; current blocking work is code that still hard-limits the formal path to `dataset_mode = root_siouxfalls_canonical_edges`.
- `CTD_R` is not data-ready for `chengdu`: even though the canonical Chengdu edge schema is now aligned, the project still requires a maintained Chengdu `demand.csv` or equivalent full-demand contract, which remains a separate later phase.

## Current Chengdu Execution Order

1. Keep `DDP_R` and `GP3_R` stable on the new canonical `chengdu` family and treat them as the reference adapter pair.
2. Admit `SEGAC_R` next because its runtime only needs the simplest `from/to/cost_mean/cost_var + odlists` contract and already accepts canonical-column renaming cleanly.
3. Admit `FMA_R` after `SEGAC_R` because its runtime needs only `from/to/cost_mean` and optional `cost_var`, so the required root-data adapter should stay thin.
4. Admit `GP4_R` after `FMA_R` because its remaining blockers are now code-level `sioux` restrictions rather than missing Chengdu edge semantics.
5. Admit `GE_DDRL_R` after `GP4_R` because its remaining blocker is now code-level Sioux-only dataset-mode support rather than missing Chengdu edge semantics.
6. Keep `CTD_R` out of the Chengdu migration queue until the repository defines and validates a maintained Chengdu full-demand contract.

## Active Paper Comparison Expansion

- Phase A: lock the metric taxonomy and result schema first so `SiouxFalls` and `Chengdu` later emit the same paper-facing fields.
- Phase B: keep the current seven-project shared `SiouxFalls` sample surface stable while `chengdu` migration is prepared.
- Phase C: canonicalize `chengdu` data at the repository root and migrate every project to that family through explicit thin adapters.
- Phase D: run the seven-project Chengdu benchmark only after Phase C is complete; until then, treat Chengdu results as transitional or project-local, not as the final paper table.

## Near-Term Next Step

1. Freeze the thesis-side experiment package as `SiouxFalls + Anaheim` main benchmark plus `Chengdu` supplementary benchmark and keep it synchronized with `MyPaper/docs/experiment_plan.md`.
2. Keep the current tuned five-OD `SiouxFalls` shared batch paths synchronized and regenerate the checked-in comparison baseline only from one same-round evidence set.
3. Keep `Anaheim shared_50x50` stable as the medium-scale thesis main benchmark before Chengdu supplementary runs continue.
4. Extend the compact audit note from the current shared `SiouxFalls` surface into one repository-level seven-project paper/original/reproduction audit package that records any repo-paper mismatch and any approximation boundary explicitly before Chengdu admission work continues.
5. Keep generating per-layer total tables from the layered comparison output so `strict_mean_std_rsp`, `shared_on_time_view`, `observation_only`, and the capability portrait can each be consumed directly without manual regrouping.

## Paper Metric Implementation Plan

- Keep the paper-facing schema intentionally small and comparison-oriented; never turn project-side benchmark reports into a large diagnostic dump.
- Always expose these shared public fields for maintained paper-facing rows: `task_family`, `primary_metric_name`, `primary_metric_value`, `empirical_mean`, `empirical_std`, `offline_time_s`, `online_time_s`, `decision_time_s`, `prior_knowledge`, `output_type`, `supports_unseen_destination`, `paper_supports_unseen_destination`, `reproduction_supports_unseen_destination`, `capability_mismatch_note`, and `supports_dynamic_policy`.
- Always keep the primary task metric contract separate from any supplementary evaluation contract when one project row exposes more than one public evaluation surface; `evaluation_contract` should keep the primary task contract and supplementary public fields should expose their own explicit contract labels.
- Always keep exactly one project-specific public metric pair on each row: `project_specific_metric_name` plus `project_specific_metric_value`; never expose multiple project-specific metric pairs in the paper-facing row contract.
- Always keep family-specific required fields minimal:
  - `SOTA`: `budget_type`, `budget_value`, `on_time_rate`
  - `Mean-Std`: `mean_std_objective`
  - `alpha-reliable / universal`: `alpha`, `t_alpha`
  - `bound / approximation`: `bound_value`, `bound_gap`
  - `CTP`: `competitive_ratio`, `uncertainty_contract`
- Always design `chengdu` metadata into the schema now, but keep it minimal and fixed to the maintained four-scenario split: `chengdu_scenario_name`, `chengdu_data_source`, `chengdu_covariance_mode`, and `chengdu_contract_note`.
- Always restrict `chengdu_scenario_name` to `weekday_peak`, `weekday_offpeak`, `weekend_peak`, or `weekend_offpeak`; never introduce finer paper-facing Chengdu scenario labels in this phase.
- Always generate separate comparison outputs per task family instead of one mixed table: at minimum `mean_std`, `sota`, `alpha_reliable_universal`, `bound_approximation`, and `ctp`.
- Always start implementation from project-side report emitters in the maintained shared `SiouxFalls` sample path, then extend `comparison/runner.py`, `comparison/scripts/run_all_tracks.py`, and the total-table writers after the project-side schema is stable.
- Always treat `DDP_R` as the maintained `CTP` sample and `GP3_R` as the maintained planning-style `Mean-Std` sample already admitted on the shared `SiouxFalls` surface.

## Maintenance Rule

- Always treat this file as the canonical repository-level status, goal, and plan document.
- Always update this file when the repository phase, milestone state, or long-range plan changes.
- Do not use this file as the detailed per-run checklist; that belongs in [`guide.md`](guide.md).
- Always keep this file synchronized with `AGENTS.md`, `README.md`, `guide.md`, and `CHANGE_LOGS.md` when repository-level workflow rules or planning boundaries change.
