# GE_DDRL_R Scripts

Public entrypoints:

- `run_single.py`
- `run_batch.py`
- `run_matrix.py`

Use in `wangdao` environment:

```bash
conda activate wangdao
python GE_DDRL_R/scripts/run_single.py GE_DDRL_R/configs/runs/sioux_smoke.yaml
```

Default `sioux_smoke.yaml` runs the verified `training_core` path on `SiouxFalls`.

Use legacy backends only when explicitly testing migration behavior.
