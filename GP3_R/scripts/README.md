# GP3_R Scripts

Current scripts are the formal public entrypoints:

- `run_single.py`
- `run_batch.py`
- `run_matrix.py`

- `run_single.py`: single run
- `run_batch.py`: batch execution across multiple OD pairs
- `run_matrix.py`: aggregated execution across multiple scenarios and multiple `zeta` values

Maintained shared sample entrypoints:

- `uv run python GP3_R/scripts/run_single.py GP3_R/configs/legacy/runs/siouxfalls_shared_smoke.yaml`
- `uv run python GP3_R/scripts/run_batch.py GP3_R/configs/runs/siouxfalls_shared_batch.yaml`
- `uv run python GP3_R/scripts/run_matrix.py GP3_R/configs/legacy/runs/siouxfalls_shared_matrix.yaml`

`run_single.py` also serves as the current Chengdu public approximate entrypoint:

- `configs/legacy/runs/chengdu_weekday_peak.yaml` currently runs an approximate diagonal-covariance Chengdu smoke case based on the scenario-flat runtime surface `data/datasets/chengdu/weekday_peak/edges.csv` plus the retained `GP3/chengdu_mapA.mat` structure reference

## Runtime Notes

- `run_single.py` now supports checkpoint and resume through `runtime.*` in the run config.
- `run_batch.py` and `run_matrix.py` always emit runtime logs and never support checkpoint or resume.
- All scripts write both text logs and JSONL event logs.
