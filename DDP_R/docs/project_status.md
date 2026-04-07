# DDP_R Project Status

## Scope

- Always treat `DDP_R` as the template-aligned Python reproduction workspace for the DDP main algorithm.
- Always keep [`../DDP`](/F:/project/RSPPaperReplication/DDP) as the original MATLAB audit asset and Chengdu data source.
- Always keep the current public path focused on `single / batch / matrix` plus structured results.
- Never describe the current state as a full paper-level reproduction with completed baselines.

## Public Entrypoints

- `scripts/run_single.py`
- `scripts/run_batch.py`
- `scripts/run_matrix.py`

## Config Contract

- Always use `scenario < preset < run`.
- Always keep network paths, OD files, and scenario-local data choices at the scenario layer.
- Always keep DDP hyperparameters at the preset layer.
- Always keep execution mode, output paths, and OD selection at the run layer.
- Never promote legacy flat config patterns back into the public path.

## Source Responsibilities

- `algo/`: DDP fitting, policy evaluation, and policy representation.
- `eval/`: Excel loading, network construction, LET computation, metrics, and Monte Carlo simulation.
- `app/`: config merge, single/batch/matrix orchestration, and structured output writing.

## Output Contract

- Always write accepted public outputs to `artifacts/official/`.
- Always write comparison and tuning outputs to `artifacts/tuning/`.
- Always write runtime logs to `artifacts/logs/`.
- Never treat `outputs/` as the current public result root.

## Source Repository Audit

Current source-boundary facts:

- the original public repo [`../DDP`](/F:/project/RSPPaperReplication/DDP) is a MATLAB project
- the public source includes Chengdu `.xlsx` assets under [`../DDP/experiment`](/F:/project/RSPPaperReplication/DDP/experiment)
- the original public entrypoint and algorithm exposure are incomplete and inconsistent for direct paper-level reproduction

Current public gaps from the source repo:

- not all paper-claimed baselines are directly runnable from the public entrypoint
- `zeta` handling is not consistently exposed as a single injected runtime parameter
- the public source is not a clean, auditable, cross-machine reproduction baseline by itself

Therefore `DDP_R` is a template-aligned Python reproduction, not a literal line-by-line port of the MATLAB entry chain.

## Reproduction Boundary

Current implemented public scope:

1. DDP main algorithm in Python
2. structured `single / batch / matrix` entrypoints
3. Chengdu public-data execution through the shared `*_R` layout
4. repository-level `routing track` integration

Current non-goals:

1. a complete public baseline suite matching every paper comparison method
2. a claim that current routing results alone settle the paper's relative-performance conclusions
3. a claim that current public timing is directly equivalent to solve-only methods without qualification

## Current Status

- Template status: `Accepted`
- Paper-level status: `Partial Reproduction`
- Comparison status: included in the repository-level `routing track`
- Current comparison contract:
  - `dataset_mode = ddp_source_xlsx`
  - `evaluation_contract = policy_fit_plus_monte_carlo_evaluation`
  - `time_contract = setup_plus_offline_plus_online`
  - `simulation_episodes = max_times`

## Reading Path

- Start with [`README.md`](/F:/project/RSPPaperReplication/DDP_R/README.md)
- Then [`docs/result_schema.md`](/F:/project/RSPPaperReplication/DDP_R/docs/result_schema.md)
- Then [`docs/result_audit.md`](/F:/project/RSPPaperReplication/DDP_R/docs/result_audit.md)
- Then [`docs/comparison_plan.md`](/F:/project/RSPPaperReplication/DDP_R/docs/comparison_plan.md) when you need comparison-specific context
