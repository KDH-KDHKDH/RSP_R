# DDP_R Scripts

Formal entrypoints:

- `uv run python DDP_R/scripts/run_single.py DDP_R/configs/runs/chengdu_smoke.yaml`
- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/chengdu_batch.yaml`
- `uv run python DDP_R/scripts/run_matrix.py DDP_R/configs/runs/chengdu_matrix.yaml`
- `uv run python DDP_R/scripts/run_single.py DDP_R/configs/runs/siouxfalls_shared_smoke.yaml`
- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/siouxfalls_shared_batch.yaml`
- `uv run python DDP_R/scripts/run_matrix.py DDP_R/configs/runs/siouxfalls_shared_matrix.yaml`

`outputs/` remains a legacy snapshot directory. Write formal results only to `artifacts/official/`.
