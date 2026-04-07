# GP4_R Review Standard

Use this checklist before claiming `GP4_R` is comparison-ready.

## A. Scope and Claims

- Always separate `Implemented`, `Partially Implemented`, `Not Implemented`.
- Always record the upstream commit used for alignment.
- Never claim full-paper parity before benchmark evidence is complete.

## B. Upstream Mapping

- Always keep `upstream_mapping.md` current with module-level mapping.
- Always document intentional divergence from `GP4/` behavior.
- Never merge unknown behavior changes without an audit note.

## C. Entrypoints and Config

- Always keep `scenario < preset < run` precedence.
- Always keep `run_single.py`, `run_batch.py`, `run_matrix.py` runnable.
- Never hardcode machine-private paths.

## D. Results and Timing

- Always emit formal result fields per `result_schema.md`.
- Always separate offline and online timing contracts explicitly.
- Never publish results with missing contract fields.

## E. Tests

- Always keep scaffold and loader tests green.
- Always keep repository layout tests green.
- Never merge doc or layout changes without synchronized tests.
