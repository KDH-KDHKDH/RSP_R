# DDP_R Scripts

Maintained formal entrypoints:

- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/siouxfalls_shared_batch.yaml`
- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/anaheim_shared_50x50_batch.yaml`

Legacy entrypoints:

- legacy smoke, matrix, compare, and Chengdu configs now live under `DDP_R/configs/legacy/`
- use them only for audit, compatibility, or historical replay

`outputs/` remains a legacy snapshot directory. Write formal results only to `artifacts/official/`.
