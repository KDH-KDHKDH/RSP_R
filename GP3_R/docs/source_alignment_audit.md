# GP3_R Source Alignment Audit

## Current Alignment

- MATLAB chain: partial
- Python chain: partial
- Chengdu runtime: runnable with diagonal-covariance approximation

## MATLAB Chain

- Verify `main_sioux_network.m` is the public Sioux batch-style entry.
- Verify `main_chengdu_time.m` is the published Chengdu runtime entry.
- Verify `func_GP3.m` and `func_GP3_accelerate.m` define the main GP3 variable flow.

## Python Chain

- Verify `GP3.py` implements the same GP3 main loop in Python.
- Verify `func.py::Map.generate_real_map()` maps `map_id = 0..7` to the source dataset names.
- Verify Python source data expects `Networks/<dataset>_network.csv` plus `<dataset>_cov.npy`.

## GP3_R Mapping

- `simple_parallel_smoke`: aligned to the MATLAB simple smoke path, not to a standalone source Python script.
- `sioux_public_smoke`: aligned to both MATLAB `main_sioux_network.m` and Python `Map.generate_real_map(map_id=0)`.
- `chengdu_*_stub`: aligned to the source dataset naming and entrypoints, and currently run with `DDP/experiment/*.xlsx` plus diagonal covariance generated from the `Sigma` column.

## Remaining Gaps

- Run source-result audits on shared public Sioux examples.
- Upgrade Chengdu from diagonal covariance to full covariance once original statistics are available.
- Keep `SP` / `SG` / `LR` outside the current GP3 mainline until a separate alignment pass is scheduled.
