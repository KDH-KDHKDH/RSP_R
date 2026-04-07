# GP3_R Scripts

Current scripts are the formal public entrypoints:

- `run_single.py`
- `run_batch.py`
- `run_matrix.py`

- `run_single.py`: single run
- `run_batch.py`: batch execution across multiple OD pairs
- `run_matrix.py`: aggregated execution across multiple scenarios and multiple `zeta` values

`run_single.py` also serves as the current Chengdu stub audit entrypoint:

- `configs/runs/chengdu_weekday_peak_stub.yaml` currently runs an approximate diagonal-covariance Chengdu smoke case based on `DDP/experiment/Chengdu-weekday-peak.xlsx`

## Runtime Notes

- `run_single.py` now supports checkpoint and resume through `runtime.*` in the run config.
- `run_batch.py` and `run_matrix.py` always emit runtime logs and never support checkpoint or resume.
- All scripts write both text logs and JSONL event logs.
