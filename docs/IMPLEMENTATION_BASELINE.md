# Implementation Baseline

## Purpose

Always treat this document as the root baseline for any new `*_R` algorithm folder in this repository.
Always optimize for clarity, reproducibility, and cross-machine consistency.
Never optimize for one-off local workflows or heavy framework design.

## Scope

Always apply these rules when you:

- create a new algorithm replication folder
- refactor an existing `*_R` folder
- prepare outputs for later horizontal comparison across algorithms

Never treat this document as a paper-specific implementation guide.

## Required Structure

Always prefer the following light-weight structure:

```text
ALG_R/
  configs/
    scenarios/
    presets/
    runs/
  artifacts/
    official/
    tuning/
    logs/
  docs/
  scripts/
  src/alg_r/
    algo/
    eval/
    app/
  tests/
```

Always keep responsibilities single-purpose:

- `algo/`: algorithm-specific logic only
- `eval/`: data loading, abstraction, simulator, metrics
- `app/`: config parsing, runners, experiment orchestration, logging

Never mix algorithm logic, file I/O, metric definitions, and runner glue in one module.

## Config Rules

Always split configs into three layers:

- `scenarios/`: data paths, scenario names, OD selection, scenario-local inputs
- `presets/`: algorithm hyperparameters
- `runs/`: execution mode, seed, zeta, output paths, scenario and preset references

Always merge config precedence as:

```text
scenario < preset < run
```

Never put all scenario settings, hyperparameters, and output settings into one large file unless there is a documented reason.
Never hardcode seeds, zeta values, file paths, or machine-private locations in source code.

## Environment Rules

Always document one verified environment path for this repository.
Run the following before project commands:

```bash
conda run -n wangdao python -V
```

Always treat the active terminal result as the source of truth for the interpreter version.
Current verified environment name is `wangdao`, and the user terminal currently reports `Python 3.11.14`.

Always keep Python version requirements as a range in project metadata.
Never rely on a machine-private shell state without documenting the execution command.
Always document dependency installation and test commands in the local project `README.md`.

## Runtime Rules

Always keep entrypoints simple and predictable:

- `scripts/run_single.py`
- `scripts/run_batch.py`
- `scripts/run_matrix.py`

Always make runners fail loudly on invalid config, missing data, or invalid graph state.
Never hide configuration errors behind silent fallback behavior.
Always separate offline fitting or training, online evaluation or simulation, and result export.

## Artifact Rules

Always separate outputs by purpose:

- `artifacts/official/`: accepted formal results
- `artifacts/tuning/`: parameter search and trial outputs
- `artifacts/logs/`: shared run logs when needed

Always treat old `outputs/` folders as legacy snapshots only, if they still exist.
Never mix tuning outputs with formal comparison outputs.

## Logging Rules

Always emit runtime information to both terminal and log file.
Always make log naming deterministic from config fields when possible.
Always log at least:

- algorithm
- mode
- scenario
- seed
- zeta
- config path or config name
- output path
- start time
- end status

Never keep only final result files without process logs.

## Result Schema Rules

Always include the following top-level fields in formal result files:

- `schema_version`
- `algorithm`
- `mode`

Always keep comparison-critical fields stable across algorithms when applicable:

- `scenario`
- `origin`
- `destination`
- `task_family`
- `primary_metric_name`
- `primary_metric_value`
- `zeta`
- `let_cost`
- `mean_cost`
- `std_cost`
- `competitive_ratio`
- `reached_count`

Never rename equivalent fields across algorithms without updating the schema document.
Always make the public metric contract readable: keep `task_family`, `primary_metric_name`, metric direction, and timing semantics explicit instead of relying on one overloaded metric label.

## Testing Rules

Always add tests for new features and regression tests for bug fixes.
Always keep a repository-level structure test for important docs and directory contracts.
Always cover at least:

- config parsing
- data loading
- core metrics
- runner output structure

Never leave a project in a state where scripts run but no tests protect the layout or outputs.

## Documentation Rules

Always keep `README.md` focused on how to understand and run the current project.
Always keep deeper design, audit, and schema notes in `docs/`.
Always update Markdown docs together with behavior or layout changes.
Never let code structure, config format, and documentation drift apart for long.

## Review Standard

A project is acceptable only if all of the following are true:

- the directory structure is readable without opening many files
- config layers are separated and understandable
- official outputs and tuning outputs are separated
- logs are traceable
- tests cover the critical execution path
- result fields are stable enough for later horizontal comparison
- the design stays light-weight and avoids unnecessary framework machinery

## Never Do

Never keep long-term compatibility layers without a removal plan.
Never introduce plugin systems, registries, or shared framework abstractions before multiple algorithms truly need them.
Never use meaningless names such as `data`, `temp`, or `val` for important concepts.
Never use machine-private absolute paths as default configuration.
Never swallow errors.

## Minimum Startup Checklist

Run this checklist before implementing a new algorithm folder:

1. Run `conda run -n wangdao python -V` and record the actual interpreter version if needed.
2. Confirm later validation commands also use `conda run -n wangdao ...`.
3. Create the required directory structure.
4. Create layered configs under `configs/`.
5. Create simple entry scripts under `scripts/`.
6. Define the formal result schema before large experiments.
7. Add structure and smoke tests.
8. Update project `README.md` and `CHANGE_LOGS.md`.
