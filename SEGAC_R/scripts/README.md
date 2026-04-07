# SEGAC_R Scripts

Formal entrypoints:

- `python SEGAC_R/scripts/run_single.py SEGAC_R/configs/runs/sioux_single_smoke.yaml`
- `python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/sioux_batch_smoke.yaml`
- `python SEGAC_R/scripts/run_matrix.py SEGAC_R/configs/runs/template_matrix_smoke.yaml`

`run_matrix.py` now acts as the formal matrix wrapper over checked-in run configs and writes
structured summary outputs instead of silently degrading.
