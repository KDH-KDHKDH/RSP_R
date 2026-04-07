# FMA_R Scripts

- Always keep CLI scripts thin.
- Always let scripts parse config and call library code.
- Never place core algorithm logic directly inside CLI entrypoints.

## Current Entrypoints

- [`run_single.py`](/F:/project/RSPPaperReplication/FMA_R/scripts/run_single.py): config-driven single-run wrapper that now uses migrated RFMA modules under `src/fma_r/` and the original `FMA/` directory only for baseline comparison.
- [`run_batch.py`](/F:/project/RSPPaperReplication/FMA_R/scripts/run_batch.py): formal batch wrapper that emits row-level JSON summary plus CSV records for fixed OD lists.
- [`run_matrix.py`](/F:/project/RSPPaperReplication/FMA_R/scripts/run_matrix.py): formal matrix wrapper that aggregates checked-in batch runs.
