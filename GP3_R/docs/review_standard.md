# GP3_R Review Standard

Use this document as the single public review baseline for `GP3_R`.

## Scope Boundary

- Always confirm `GP3_R` only implements the `GP3` main algorithm in the current public path.
- Always confirm no document or result claims coverage of `SP`, `SG`, `LR`, or the original Chengdu full-covariance experiment unless a separate audit explicitly adds that scope.

## Algorithm Fidelity

- Always confirm the GP3 main chain covers LET, minimum-variance path helpers, `H / Q / lambda_min`, the QP subproblem, bisection, and final path objective computation.
- Always confirm public `simple` and `Sioux` examples produce stable structured outputs.
- Always confirm large source-style scenarios do not silently fall back to exact simple-path enumeration.
- Never change GP3 algorithm semantics as part of document cleanup.

## Result Auditability

- Always confirm `single`, `batch`, and `matrix` all emit structured JSON outputs.
- Always confirm public result fields match [`result_schema.md`](/F:/project/RSPPaperReplication/GP3_R/docs/result_schema.md).
- Always confirm results explicitly record `source_alignment_mode`, `source_map_id`, `source_dataset_name`, and current comparison-contract fields.
- Never rely on plain-text output alone for acceptance.

## Engineering Quality

- Always confirm `algo/`, `eval/`, and `app/` keep single responsibilities.
- Always confirm missing solver support, missing data, invalid OD settings, and unreachable paths fail loudly.
- Always confirm Chengdu approximate scenarios explicitly record `dataset_mode = chengdu_stub_from_ddp_xlsx` and `covariance_mode = diagonal_from_sigma`.
- Never let new public outputs fall back to `outputs/`.

## Runtime Logging And Resume

- Always confirm `single / batch / matrix` runs emit `.log` and `.jsonl` runtime logs.
- Always confirm checkpoint and resume support remain limited to `single` mode.
- Always confirm failed runs emit explicit `run_failed`-style audit signals instead of swallowing exceptions.
- Never let `batch` or `matrix` silently accept checkpoint/resume semantics intended only for `single`.

## Required Checks

1. Always run `pytest -q GP3_R/tests`.
2. Always run `pytest -q comparison/tests/test_runner.py`.
3. Always run `pytest -q test_replication_layout.py`.
4. Always run the public smoke commands from [`README.md`](/F:/project/RSPPaperReplication/GP3_R/README.md).
5. Always keep source-alignment details synchronized with [`source_alignment_audit.md`](/F:/project/RSPPaperReplication/GP3_R/docs/source_alignment_audit.md).
