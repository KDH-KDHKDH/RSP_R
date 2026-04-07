# CTD_R Project Status

## Role

- Always treat `CTD_R` as a reusable `*_R` template with a real CTD example attached.
- Always keep the template light-weight and auditable.
- Never hide algorithm behavior behind framework machinery.

## Layout Contract

```text
CTD_R/
  artifacts/
    official/
    tuning/
    logs/
  configs/
    scenarios/
    presets/
    runs/
    legacy/
  docs/
    legacy/
  scripts/
    legacy/
    run_single.py
    run_batch.py
    run_matrix.py
  src/ctd_r/
    algo/
    eval/
    app/
    legacy/
  tests/
```

## Source Responsibilities

- `algo/`: CMC, CTD, CTD(lambda), and shared update logic.
- `eval/`: graph objects, toy distributions, TNTP loading, path enumeration, and LET/reference helpers.
- `app/`: config merge, runtime logging, checkpoint/resume, single runner, batch sweep, and matrix wrapper.
- `legacy/`: archived pre-template modules kept only for auditability.

## Config And Runtime Contract

- Always split config as `scenario < preset < run`.
- Always put scenario-local graph or network data in `configs/scenarios/`.
- Always put algorithm hyperparameters in `configs/presets/`.
- Always put runtime mode, outputs, and references in `configs/runs/`.
- Always expose only `run_single.py`, `run_batch.py`, and `run_matrix.py` as public entrypoints.
- Always keep `early_stop` and `resume` in the run layer only.
- Never enable `early_stop` by default in the formal CTD comparison run.

## Output Contract

- Always write accepted outputs to `artifacts/official/`.
- Always write sweeps and tuning outputs to `artifacts/tuning/`.
- Always write logs and checkpoints to `artifacts/logs/`.
- Never treat `outputs/` as the current public result directory.

## Source Baseline Audit

The original MATLAB repo [`../CTD`](/F:/project/RSPPaperReplication/CTD) only covers a very small toy example.

Directly reusable baseline references:

- `most_simple_network_CTD.m`
- `func_epsilon_greedy_action.m`
- `func_next_state.m`
- `func_reward_four_distribution.m`

Not directly provided by the original repo:

- general directed-graph environment
- Sioux Falls training pipeline
- batch sweep wrappers
- repository-level template config layering

Therefore `CTD_R` is not a line-by-line port of the MATLAB repo. It is a template-aligned Python reproduction that preserves the smallest paper-aligned semantics while fitting the shared `*_R` workspace baseline.

## Reproduction Scope

`CTD_R` keeps three public layers:

1. Always start with toy.
   Goal: inspect the single-step `Q_mean / Q_variance` update behavior.
2. Always move to small graph.
   Goal: inspect how `CMC / CTD / CTD(lambda)` share one graph-backed runner.
3. Always finish with Sioux Falls.
   Goal: inspect how real TNTP data enters the template runner.

Sweep support remains template capability rather than the main public path. The current public sweep axes are:

- `zeta`
- `lambda_variance`

Legacy Phase 3 long scans remain historical material under [`docs/legacy/`](/F:/project/RSPPaperReplication/CTD_R/docs/legacy) and `configs/legacy/`.

## Current Status

- Template status: `Accepted`
- Paper-level status: `Partial Reproduction`
- Comparison status: included in the repository-level `learning track`
- Comparison metric contract: post-train `success_rate` under `LET mean cost * budget_alpha`
- Sioux runtime data status: public entrypoints now consume root canonical `siouxfalls` CSV assets

## Reading Path

- Start with [`README.md`](/F:/project/RSPPaperReplication/CTD_R/README.md)
- Then [`docs/result_schema.md`](/F:/project/RSPPaperReplication/CTD_R/docs/result_schema.md)
- Then [`docs/result_audit.md`](/F:/project/RSPPaperReplication/CTD_R/docs/result_audit.md)
- Then [`docs/comparison_plan.md`](/F:/project/RSPPaperReplication/CTD_R/docs/comparison_plan.md) when you need comparison-specific context
