# RSPPaperReplication Plan

## Current Status

- The repository-level doc spine is already reduced to a small formal surface.
- `comparison/` is now a read-only aggregator over project-side benchmark reports.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` are the current shared-benchmark sample projects for shared dataset usage and formal result contracts.
- The default `siouxfalls_shared_v1` comparison surface is now scoped to one explicit shared batch benchmark report per main sample project, aligned to the same `shared_eval` OD set where applicable.
- Those five sample projects now also define the repository's current public timing-field contract: fixed keys with `null` for non-applicable phases instead of fake `0.0` placeholders.
- The current generated repository snapshot already reflects one shared batch benchmark row each for `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R`.
- `GP4_R` is now stable on the shared formal path with `zeta: 1.05` and `backbone_sample_count: 2`, but the latest public result still mainly reflects budget relaxation rather than a visibly different route choice from shortest path.
- `GE_DDRL_R` is now admitted on the shared formal path through the maintained `training_core` backend, and the latest public shared batch result is `on_time_rate = 0.7734375`.
- `DDP_R` and `GP3_R` are still transitional on non-default `chengdu` workflows while canonical shared migration is pending.
- Root shared data in `data/datasets/siouxfalls/` remains the default benchmark family for formal cross-project work.

## Current Goal

- Keep shrinking the repository into a small, auditable, teaching-friendly system.
- Keep `SiouxFalls` as the default shared benchmark family across maintained `*_R` projects.
- Continue removing redundant project-local compatibility layers, docs, tests, outputs, and obsolete comparison configs from formal paths.
- Keep project-side result contracts clear so `comparison/` stays a read-only aggregator.

## Current Plan

1. Continue using `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` as the reference pattern for cleaned project structure, shared dataset usage, and formal benchmark outputs.
2. Apply the same simplification pattern to the remaining maintained projects, prioritizing root shared dataset usage and small formal configs.
3. Keep reducing redundant repository and project docs so the formal teaching surface stays centered on `README.md`, `PLAN.md`, maintained entrypoint docs, and one default shared comparison surface only.
4. Keep only necessary integration tests and structure checks for maintained formal paths.
5. Update comparison admission, total tables, and shared-benchmark summaries only after a project produces stable project-side benchmark reports.
6. Keep project-level README and PLAN files synchronized with the current shared batch comparison semantics and latest maintained benchmark state.

## Maintenance Rule

- Always treat this file as the canonical repository-level status, goal, and plan document.
- Always update this file when the active repository plan, current phase, or near-term implementation approach changes.
- Always keep this file synchronized with `AGENTS.md`, `README.md`, and `CHANGE_LOGS.md` when repository-level workflow rules or planning boundaries change.
