# RSPPaperReplication Agent Guidelines

## Purpose

This repository hosts paper-replication workspaces and a unified comparison pipeline.
Always optimize for reproducibility, auditability, and cross-project consistency.
Never optimize for one-off local shortcuts that bypass documented entrypoints.

## Repository Spine

Always treat these as the repository-level doc spine:

- [`README.md`](README.md)
- [`guide.md`](guide.md)
- [`PLAN.md`](PLAN.md)
- [`docs/IMPLEMENTATION_BASELINE.md`](docs/IMPLEMENTATION_BASELINE.md)
- [`docs/R_PROJECTS_INDEX.md`](docs/R_PROJECTS_INDEX.md)
- [`docs/R_DATASET_INDEX.md`](docs/R_DATASET_INDEX.md)
- [`comparison/README.md`](comparison/README.md)

Always treat `outputs/` as legacy snapshots unless a project README states otherwise.
Never treat backup folders (`*_backup_*`) as active entrypoints.

## Environment Setup

Always validate through the repository-root `uv` environment:

```bash
uv sync --python 3.12 --group dev
uv run python -V
```

Always prefer `uv run ...` in automation to avoid shell activation drift.
Always treat the root `pyproject.toml` plus `.python-version` as the canonical environment contract.
Always treat `uv-py312` as the maintained public environment label in benchmark metadata.
Never assume the current shell is already on the correct interpreter.

## Execution Entry Rules

Always run projects from `scripts/` with layered configs in `configs/runs/`.
Always keep formal outputs in `artifacts/official/` and tuning outputs in `artifacts/tuning/`.
Never introduce new formal output paths outside those directories.
Never add or restore repository-root one-click batch launchers; root `scripts/` is for repository utilities, not formal experiment orchestration.
Always admit new shared-benchmark projects through maintained comparison track configs and the repository-wide total table in the same update.
Always keep shared-benchmark cross-project metadata explicit through stable track metadata such as `benchmark_name` and `benchmark_family`.

## Active Device Policy

For the current maintained training and official batch paths:

- `CTD_R`, `SEGAC_R`, and `GE_DDRL_R` should explicitly request `cuda` on maintained `SiouxFalls / Anaheim / Chengdu` training presets when those presets are intended for formal runs or tuning.
- Their loaded-model online evaluation should stay on `cpu` unless a task explicitly changes that contract.
- If `cuda` is unavailable, the code and results must honestly record fallback metadata such as `requested_device = cuda` and `resolved_device = cpu`.
- Never label `DDP_R`, `GP3_R`, `FMA_R`, or `GP4_R` as GPU-supported unless the implementation genuinely gains a real GPU execution path.

## Testing Baseline

Always run repository structure checks after doc or layout changes:

```bash
uv run python -m pytest -q test_replication_layout.py
```

For CTD formal-path/doc updates, also run:

```bash
uv run python -m pytest -q CTD_R/tests/test_single_run.py CTD_R/tests/test_batch_run.py
```

If full-suite execution is needed:

```bash
uv run python -m pytest -q
```

## Documentation Reduction Policy

Always apply merge-first reduction for overlapping legacy docs:

1. Keep one canonical summary.
2. Merge unique conclusions from sibling docs.
3. Delete redundant siblings only after explicit user approval.

Always update these files together for doc-cleanup batches:

- [`docs/DOC_CLEANUP_PLAN.md`](docs/DOC_CLEANUP_PLAN.md)
- [`docs/DOC_REVIEW_STANDARD.md`](docs/DOC_REVIEW_STANDARD.md)
- [`docs/DOC_DELETE_CANDIDATES.md`](docs/DOC_DELETE_CANDIDATES.md)
- [`CHANGE_LOGS.md`](CHANGE_LOGS.md)

Never delete Markdown files that are not listed in `docs/DOC_DELETE_CANDIDATES.md`.
Never delete a listed candidate before explicit user approval.

## Change Logging

Always record behavior/layout/doc-boundary changes in `CHANGE_LOGS.md`.
Always write change logs in Chinese.
Never leave doc cleanup actions undocumented.

## Guide vs Plan

Always treat [`guide.md`](guide.md) as the canonical current-execution document.
Use `guide.md` for:

- the active task queue
- current execution order
- immediate delivery checks
- run-stage operating rules

Always treat [`PLAN.md`](PLAN.md) as the repository phase and milestone document.
Use `PLAN.md` for:

- current repository phase
- completed milestones
- near-term milestone targets
- long-range roadmap

Never let `PLAN.md` drift into a per-run scratchpad.
Never let `guide.md` drift into a long historical archive.

## Repository Plan

Always maintain root [`PLAN.md`](PLAN.md) as the canonical repository-level phase and milestone document.
Always update [`guide.md`](guide.md) first when the active execution checklist, ordering, or delivery target changes.
Always update `PLAN.md` when the repository phase, milestone state, or long-range plan changes.
Always synchronize `guide.md`, `PLAN.md`, `README.md`, and `CHANGE_LOGS.md` in the same update when repository-level planning rules or workflow boundaries change.

## Security and Safety

Never commit secrets, tokens, or machine-private credentials.
Always fail loudly on invalid config or missing required assets.
Never hide data-path or config errors behind silent fallbacks.

## User Working Style

Always optimize for simplicity first.
Always prefer direct edits over compatibility wrappers when formal paths are being cleaned.
Always keep docs short, readable, and teaching-oriented.
Always delete documents that no longer serve the current formal workflow when the user has approved deletion.
Never preserve redundant docs, configs, or loaders only for historical comfort.
Never spread the same runtime meaning across multiple config files if one clear config is enough.

Always preserve each subproject's core algorithm idea.
Never flatten different projects into one fake-common training mechanism just to make the surface look uniform.
Always unify interfaces, dataset contracts, and result contracts before considering deeper algorithm refactors.

User-specific collaboration habits:

- Before implementation, first audit and restate the user's current request, then fold it into the active repository plan in `guide.md` when it changes execution scope, ordering, or delivery shape.
- The user wants active work to continue end-to-end rather than stopping at analysis.
- The user prefers final deliverables over frequent partial handoffs, unless a blocking issue appears.
- The user wants repository-level tasks, goals, and next-step execution order written into `guide.md`.
- The user wants personal habits, project rules, and collaboration constraints written into `AGENTS.md`.
- When reading papers, cache the merged result in `docs/PAPER_NOTES.md` and keep unpacked auxiliary notes in `MyPaper/docs/paper_zip_extracted/` so the same PDFs do not need to be reopened repeatedly.
- When those rules change, you must update the related repository docs in the same batch rather than leaving the change local to one file.
- Unless the user explicitly asks for intermediate artifacts, prefer progressing quietly and only presenting the final deliverable.

## Shared SiouxFalls Contract

Always treat `data/datasets/siouxfalls/` as the current default shared benchmark family.
Always prefer root shared OD lists in `data/datasets/siouxfalls/odlists.yaml`.
Always use the simplest shared OD rule unless the user changes it:

- `od_mode: single` reads the first OD from the referenced list.
- `od_mode: multi` reads the full referenced list.
- Shared evaluation should use the same `eval_ods_ref` across comparable projects whenever the project can support it.

Never write formal default OD pairs inline inside each project when a shared OD reference can express the same thing.
Never make `chengdu` or `anaheim` the default path in this phase.

## Current Phase

Always understand the current repository goal as:

1. Keep shrinking the repository into a small, auditable, teaching-friendly system.
2. Keep `SiouxFalls` as the shared default benchmark for all seven `*_R` projects.
3. Remove unnecessary project-local compatibility layers from formal paths.
4. Preserve each project's core algorithm logic while making entrypoints and configs easier to read.

Current completed state:

- Repository-level docs have already been heavily reduced to a small spine.
- All seven maintained `*_R` projects are admitted on the shared `SiouxFalls` comparison surface.
- All seven maintained `*_R` projects also have a public `Chengdu weekday_peak single_slot` path plus official and tuned comparison tracks.
- Repository-level environment setup now uses root `uv` management with the maintained metadata label `uv-py312`.

Current next goal:

1. Keep `SiouxFalls` as the default shared benchmark surface and current audited source of truth.
2. Keep `Anaheim` as the thesis-side second main benchmark and treat `Chengdu` only as a supplementary benchmark surface for algorithms with credible public paths.
3. Keep all benchmark metadata, docs, and validation commands aligned to the root `uv` environment instead of machine-local conda names.
4. Continue reducing project-specific comparison glue by making project outputs clearer instead of adding comparison-side patches.
5. Keep the shared-benchmark total table and the default shared batch comparison surface maintained while supplementary Chengdu evidence is added selectively.

## Handoff Rules

Always read `AGENTS.md`, `guide.md`, `README.md`, `PLAN.md`, and `docs/R_PROJECTS_INDEX.md` before continuing active cleanup work.
Always check whether `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` already solve the same problem in a simpler way before editing another project.
Always treat those five projects as the current style reference for:

- shared root dataset usage
- small formal configs
- teaching-style README structure
- direct formal result contracts

Never re-introduce large legacy doc trees or compatibility shims into the formal path after this point.
Always update the repository-wide shared-benchmark comparison view when a new project becomes comparison-admitted on `SiouxFalls`.
