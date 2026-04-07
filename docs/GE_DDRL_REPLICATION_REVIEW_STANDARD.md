# GE-DDRL Replication Review Standard

## A. Scope and Claim Discipline

- Always separate `Implemented`, `Partially Implemented`, `Not Implemented`.
- Always pin one upstream commit and keep mapping explicit.
- Never claim full-paper parity before benchmark evidence.

## B. Upstream Mapping

- Always update `GE_DDRL_R/docs/upstream_mapping.md` when code changes.
- Always record divergence from upstream behavior.
- Never merge unaudited behavior drift.

## C. Config and Entrypoints

- Always keep layered precedence: `scenario < preset < run`.
- Always keep `run_single.py`, `run_batch.py`, `run_matrix.py` runnable.
- Never hardcode machine-private paths.

## D. Data and Distribution Boundary

- Always expose dataset and objective contracts in results (`dataset_mode`, `rsp_type`, `rsp_parameter`).
- Always mark approximation conditions explicitly.
- Never hide data assumptions in scenario names only.

## E. Result Schema and Timing

- Always include stable top-level schema fields.
- Always keep timing contract explicit (`offline/online/total`).
- Never publish formal outputs with missing contract fields.

## F. Test Requirements

Minimum required test coverage:

- config parsing and precedence
- loader contract and fail-loud behavior
- single/batch/matrix output schema
- repository layout consistency

Required commands:

```powershell
conda run -n wangdao python -m pytest -q GE_DDRL_R/tests/test_phase0_scaffold.py
conda run -n wangdao python -m pytest -q test_replication_layout.py
```
