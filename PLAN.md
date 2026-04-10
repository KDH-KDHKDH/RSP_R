# RSPPaperReplication Plan

## Current Status

- The repository-level doc spine is already reduced to a small formal surface.
- `comparison/` is now a read-only aggregator over project-side benchmark reports.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` are the current shared-benchmark sample projects for shared dataset usage and formal result contracts.
- The default `siouxfalls_shared_v1` comparison surface is now scoped to one explicit shared batch benchmark report per main sample project, aligned to the same `shared_eval` OD set where applicable.
- Those five sample projects now also define the repository's current public timing-field contract: fixed keys with `null` for non-applicable phases instead of fake `0.0` placeholders.
- Those five sample projects now emit the maintained paper-facing public fields directly from project-side reports: `task_family`, `primary_metric_name`, `primary_metric_value`, shared empirical statistics, unified timing fields, and one public project-specific metric pair.
- `comparison` now carries `task_family` and `primary_metric_name` directly into JSON, CSV, and review outputs instead of flattening every row into one fake `on_time_rate` surface.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` have now been rerun end to end on the maintained `single / batch / matrix` paths under the current primary-metric contract.
- The checked-in generated comparison snapshot was rebuilt on `2026-04-10` from those regenerated project-side reports and is now the maintained audited baseline for the five-project shared sample surface.
- `CTD_R` now keeps its `Mean-Std` shared batch primary metric on the formal `empirical_mean + zeta * empirical_std` surface, exposes `empirical_sota_at_T` only as a supplementary field, and splits primary versus supplementary evaluation contracts in the public row.
- `CTD_R` and `GP4_R` matrix paths now also write matrix-level `benchmark_report.json`, and `CTD_R` plus `SEGAC_R` now expose maintained shared-benchmark matrix configs instead of only template smoke wrappers.
- `DDP_R` already exposes a maintained shared `SiouxFalls` batch entry at the project level, but the repository-level shared sample surface and its benchmark metadata still admit only the five current sample projects.
- `GP3_R` still remains outside the default shared sample surface and currently stays on its public routing and approximate Chengdu contracts.
- `GP4_R` is now stable on the shared formal path with `zeta: 1.05` and `backbone_sample_count: 2`, but the latest public result still mainly reflects budget relaxation rather than a visibly different route choice from shortest path.
- `GE_DDRL_R` is now admitted on the shared formal path through the maintained `training_core` backend, keeps `task_family = Universal`, and exposes `empirical_sota_at_T` plus supplementary distribution and generalization fields on the shared public row.
- `data/datasets/chengdu/` already exists as the repository-level canonical target, but it is still marked `scaffold_only`; only `DDP_R` and `GP3_R` are currently marked `supported_by_adapter`, `CTD_R` is blocked by the missing full-demand contract, and the remaining projects are still planned-only on `chengdu`.
- Root shared data in `data/datasets/siouxfalls/` remains the default benchmark family for formal cross-project work.

## Current Goal

- Keep shrinking the repository into a small, auditable, teaching-friendly system.
- Keep `SiouxFalls` as the default shared benchmark family across maintained `*_R` projects.
- Keep the regenerated five-project `SiouxFalls` outputs and the rebuilt `comparison/outputs/` snapshot from `2026-04-10` as the current audited source of truth for repository-level shared comparison.
- Reorganize paper-facing metrics into one explicit cross-project protocol that keeps task families, timing semantics, and project-specific metrics comparable without flattening them into one fake objective.
- Promote `DDP_R` and `GP3_R` into the same cleaned shared-sample comparison pattern now used by the five current sample projects.
- Prepare a second-stage paper-facing `chengdu` benchmark path for all seven algorithms without changing the repository default benchmark away from `SiouxFalls`.
- Continue removing redundant project-local compatibility layers, docs, tests, outputs, and obsolete comparison configs from formal paths.
- Keep project-side result contracts clear so `comparison/` stays a read-only aggregator.

## Current Plan

1. Keep `SiouxFalls` as the repository default benchmark and treat the current five-project shared sample surface as the stable audited style reference while the paper-facing expansion work is prepared.
2. Keep the regenerated `2026-04-10` five-project project-side reports and rebuilt `comparison/outputs/` files as the maintained source of truth unless a later rerun explicitly replaces them.
3. Reorganize the metric protocol from `MyPaper/docs/metric.md` into one maintained cross-project comparison contract with four fixed layers for every project: primary task metric, shared empirical statistics, efficiency fields, and applicability or generalization fields.
4. Group paper-facing comparisons by task family instead of forcing one scalar ranking across incompatible objectives: `SOTA`, `Mean-Std`, `alpha-reliable / universal`, `bound / approximation`, and `CTP`; never rank `DDP_R` as if it were the same objective as plain RSP unless a shared CTP dataset contract is explicitly constructed.
5. Keep the shared public row schema stable and extend project-side benchmark reports only through explicit fields such as primary metric family, empirical mean or std, empirical `SOTA@T`, empirical `t_alpha`, offline time, online decision time, prior-knowledge requirement, output type, and project-specific diagnostics such as bound gap, proactive gain, competitive ratio, or generalization quality.
6. Admit `DDP_R` and `GP3_R` into the cleaned shared sample pattern in two steps: first stabilize their project-side shared `SiouxFalls` batch benchmark reports under the same timing-field and metric-semantics rules, then update repository `comparison` configs, benchmark metadata, total tables, and docs only after those reports are stable.
7. Treat `DDP_R` as the lower-risk admission path because it already has a maintained shared `SiouxFalls` benchmark entry; treat `GP3_R` as the blocking migration item because it still needs a maintained project-side shared batch benchmark report that matches the current project-side-report contract.
8. Upgrade `data/datasets/chengdu/` from `scaffold_only` to a real canonical family before starting any seven-project paper benchmark: generate maintained canonical `edges.csv`, `odlists.yaml`, and supporting metadata from the retained `DDP/experiment/*.xlsx`, `DDP/experiment/Chengdu_OD_pair.xlsx`, and `GP3/chengdu_mapA.mat` sources, and document all approximation boundaries explicitly.
9. Move `chengdu` migration project by project instead of trying to force all seven algorithms through one patch: `DDP_R` and `GP3_R` should switch to the canonical root family first, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` should then receive thin root-data adapters, and `CTD_R` cannot be admitted until the repository defines a maintained Chengdu demand contract that satisfies its runtime needs.
10. After the canonical Chengdu contract and project adapters are ready, create one explicit paper-facing `chengdu_shared_v1` comparison track that reads seven project-side benchmark reports, keeps shared OD, deadline, `zeta`, `alpha`, rollout-count, and train or eval budget definitions fixed, and writes one repository-level total table for the paper.
11. Validate each expansion step with the existing structure and comparison tests plus project-local benchmark smoke or batch tests; only promote a project or a dataset family into the repository-level paper surface after its project-side report, docs, and comparison admission all agree.

## Active Paper Comparison Expansion

- Phase A: lock the metric taxonomy and result schema first so `SiouxFalls` and `Chengdu` later emit the same paper-facing fields.
- Phase B: expand the current shared `SiouxFalls` sample surface from five projects to seven by admitting `DDP_R` and `GP3_R`.
- Phase C: canonicalize `chengdu` data at the repository root and migrate every project to that family through explicit thin adapters.
- Phase D: run the seven-project Chengdu benchmark only after Phase C is complete; until then, treat Chengdu results as transitional or project-local, not as the final paper table.

## Paper Metric Implementation Plan

- Keep the paper-facing schema intentionally small and comparison-oriented; never turn project-side benchmark reports into a large diagnostic dump.
- Always expose these shared public fields for maintained paper-facing rows: `task_family`, `primary_metric_name`, `primary_metric_value`, `empirical_mean`, `empirical_std`, `offline_time_s`, `online_time_s`, `decision_time_s`, `prior_knowledge`, `output_type`, `supports_unseen_destination`, and `supports_dynamic_policy`.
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
- Always treat `DDP_R` as the first admission target because it already emits a maintained shared `SiouxFalls` batch benchmark report; always treat `GP3_R` shared batch report generation as the next blocking item before the seven-project paper surface can exist.

## Maintenance Rule

- Always treat this file as the canonical repository-level status, goal, and plan document.
- Always update this file when the active repository plan, current phase, or near-term implementation approach changes.
- Always keep this file synchronized with `AGENTS.md`, `README.md`, and `CHANGE_LOGS.md` when repository-level workflow rules or planning boundaries change.
