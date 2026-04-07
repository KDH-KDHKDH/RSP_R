# SEGAC_R Project Status

## Scope

- Always treat `SEGAC_R` as the template-aligned Python reproduction workspace for `SE-GAC`.
- Always keep [`../SEGAC`](/F:/project/RSPPaperReplication/SEGAC) as the source-repo audit asset.
- Always preserve the current public path as `single / batch / matrix` template entrypoints plus structured results.
- Never describe the current stage as a full paper-level reproduction.

## Public Entrypoints

- `scripts/run_single.py`
- `scripts/run_batch.py`
- `scripts/run_matrix.py`

## Config Contract

- Always use `scenario < preset < run`.
- Always keep network selection, OD settings, and dataset names at the scenario layer.
- Always keep policy mode, training hyperparameters, budget controls, and device defaults at the preset layer.
- Always keep execution mode, output paths, and resume/checkpoint behavior at the run layer.
- Never promote legacy root-level `config*.yaml` files back into the public path.

## Source Responsibilities

- `algo/`: trainer, policy logic, and SE-GAC learning flow.
- `eval/`: map loading, environment wrappers, and evaluation helpers.
- `app/`: config merge, structured logging, single/batch/matrix execution, and result persistence.
- root-level `algo/`, `utils/`, `run.py`, and `test.py`: legacy audit assets kept for reference only.

## Output Contract

- Always write accepted public results to `artifacts/official/`.
- Always write comparison and tuning outputs to `artifacts/tuning/`.
- Always write runtime logs to `artifacts/logs/` or `artifacts/official/logs/` according to the run config.
- Always write checkpoints to the configured `artifacts/.../checkpoints/` path.
- Never treat `outputs/` as the current public result root.

## Source Repository Audit

Current source-boundary facts:

- the original public repo [`../SEGAC`](/F:/project/RSPPaperReplication/SEGAC) remains the audit baseline
- the original layout is root-heavy and mixes configs, logs, checkpoints, and executable scripts
- the current `SEGAC_R` workspace keeps the training core but moves public execution into the shared `*_R` template structure

Current legacy boundary:

- root-level `run.py`, `test.py`, `config*.yaml`, `logs/`, and `checkpoints/` are legacy compatibility assets
- root-level `algo/` and `utils/` still support the legacy chain and parts of the wrapped template path
- these legacy paths remain auditable, but they are not the public reading or execution path

## Reproduction Boundary

Current implemented public scope:

1. template `single / batch / matrix` entrypoints
2. layered YAML config
3. structured single-run results with timing, device, and budget metadata
4. structured matrix summaries over checked-in `single / batch` runs
5. repository-level `learning track` integration through the comparison workspace

Current non-goals:

1. a full reimplementation of every legacy training script variant
2. a claim that the current public benchmark fully reproduces the original paper experiments
3. a migration that deletes the legacy source chain before the template path is fully stable

## Current Status

- Template status: `Accepted`
- Paper-level status: `Partial Reproduction`
- Comparison status: included in the repository-level `learning track`
- Fair timing baseline: CPU-only compare run
- Best-effort hardware path: `auto` device compare run kept for inspection only
- Sioux runtime data status: public entrypoints now consume root canonical `siouxfalls` edges through the `MapInfo` compatibility loader

## Reading Path

- Start with [`README.md`](/F:/project/RSPPaperReplication/SEGAC_R/README.md)
- Then [`docs/result_schema.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/result_schema.md)
- Then [`docs/result_audit.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/result_audit.md)
- Then [`docs/comparison_plan.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/comparison_plan.md) when you need comparison-specific context
