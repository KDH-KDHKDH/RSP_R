# GE_DDRL_R Scripts

Available scripts:

- `run_single.py`
- `run_batch.py`
- `run_matrix.py`

Maintained formal commands now point only at the top-level batch configs:

```bash
uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/anaheim_shared_50x50_batch.yaml
```

Smoke, matrix, and Chengdu commands must use `GE_DDRL_R/configs/legacy/runs/`.
