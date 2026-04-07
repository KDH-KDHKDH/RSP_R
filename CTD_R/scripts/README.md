# CTD_R Scripts

- Always keep CLI scripts thin.
- Always pass only run-config files from `configs/runs/`.
- Never place learning logic in CLI scripts.

## Public Entrypoints

- [`run_single.py`](/F:/project/RSPPaperReplication/CTD_R/scripts/run_single.py): run one merged `scenario + preset + run`.
- [`run_batch.py`](/F:/project/RSPPaperReplication/CTD_R/scripts/run_batch.py): run one sweep axis over a single scenario and preset.
- [`run_matrix.py`](/F:/project/RSPPaperReplication/CTD_R/scripts/run_matrix.py): run a list of batch configs and export one summary.

## Legacy Entrypoints

- [`legacy/`](/F:/project/RSPPaperReplication/CTD_R/scripts/legacy) keeps the old phase-named CLIs for audit only.
- Always treat [`src/ctd_r/legacy`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/legacy) as archived implementation code, not as the current template API.
