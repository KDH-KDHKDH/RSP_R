# FMA_R Project Status

## Scope

- Always treat `FMA_R` as the template-aligned reproduction workspace for the FMA main algorithm.
- Always keep [`../FMA`](/F:/project/RSPPaperReplication/FMA) as the original source-repo audit asset and baseline-code reference.
- Always preserve the current public path as a single-run template entrypoint with structured outputs.
- Always preserve the current public path as a `single / batch / matrix` template-aligned workspace with structured outputs.
- Never describe the current stage as a full paper-level reproduction.

## Public Entrypoints

- `scripts/run_single.py`
- `scripts/run_batch.py`
- `scripts/run_matrix.py`

Current non-public boundary:

- baseline comparison code remains partly sourced from the original `FMA/` repo

## Config Contract

- Always use `scenario < preset < run`.
- Always keep network-local data choices at the scenario layer.
- Always keep algorithm and budget-style hyperparameters at the preset layer.
- Always keep execution mode, output paths, and run naming at the run layer.
- Never reintroduce JSON as the public config format for this template path.

## Source Responsibilities

- `algo/`: RFMA and policy-iteration logic migrated from the legacy prototype.
- `eval/`: network loading, graph helpers, and metric computation.
- `app/`: config merge, runner orchestration, and structured logging.
- `legacy/`: archived compare wrapper prototype kept for auditability.

## Output Contract

- Always write accepted public outputs to `artifacts/official/`.
- Always write tuning outputs to `artifacts/tuning/`.
- Always write runtime logs to `artifacts/logs/` in the current public path.
- Never treat `outputs/` as the current public result root.

## Source Repository Audit

Current source-boundary facts:

- the original public repo [`../FMA`](/F:/project/RSPPaperReplication/FMA) contains the main FMA chain plus baseline-oriented modules
- public source files include `fma.py`, `prakash.py`, `cao.py`, `evaluation.py`, and `main.py`
- network assets remain under [`Networks/`](/F:/project/RSPPaperReplication/FMA_R/Networks)
- public `SiouxFalls` RFMA reproduction now accepts root canonical `network_csv_path` while the baseline reference chain remains upstream-bound

Current migrated boundary:

- RFMA-related logic has been moved into `src/fma_r/algo|eval|app`
- a minimal `networkx` compatibility shim now exists under `src/fma_r/vendor/` for environments that do not provide the package
- the earlier compare wrapper prototype has been archived under [`legacy/`](/F:/project/RSPPaperReplication/FMA_R/legacy)
- the current template still relies on the original `FMA/` repo for part of the baseline reference chain

## Reproduction Boundary

Current implemented public scope:

1. YAML-based `scenario < preset < run` config
2. formal `run_single.py`、`run_batch.py`、`run_matrix.py` entrypoints
3. structured JSON result, batch CSV, and structured run log
4. migrated RFMA core modules under `src/fma_r/`
5. repository-level `FMA` comparison track with explicit probability and timing contracts

Current non-goals:

1. a fully isolated benchmark suite detached from the original `FMA/` baseline code
2. forcing `FMA_R` into the same `competitive_ratio` table used by `DDP_R` and `GP3_R`
3. a claim that the current project is a full paper-level reproduction

## Current Status

- Template status: `Accepted`
- Paper-level status: `Partial Reproduction`
- Comparison status: included as a dedicated repository-level `FMA` track
- Main reason:
  - `single / batch / matrix` are formalized
  - public result schema is now stable enough for project-level comparison
  - baseline audit still depends on the original `FMA/` repo, so the project remains partial rather than fully independent

## Reading Path

- Start with [`README.md`](/F:/project/RSPPaperReplication/FMA_R/README.md)
- Then [`docs/result_schema.md`](/F:/project/RSPPaperReplication/FMA_R/docs/result_schema.md)
- Then [`docs/result_audit.md`](/F:/project/RSPPaperReplication/FMA_R/docs/result_audit.md)
- Then [`docs/data_inventory.md`](/F:/project/RSPPaperReplication/FMA_R/docs/data_inventory.md)
- Then [`legacy/README.md`](/F:/project/RSPPaperReplication/FMA_R/legacy/README.md) when you need the archived compare-wrapper context
