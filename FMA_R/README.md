# FMA_R

`FMA_R` is the templated replication workspace for the paper *Navigation with Time Limits in Transportation Networks: A Fourth Moment Approach*.

Current status:

- completed the three-layer YAML stack `scenario < preset < run`
- completed formal entrypoints `scripts/run_single.py`, `scripts/run_batch.py`, and `scripts/run_matrix.py`
- migrated the `RFMA` main path into `src/fma_r/algo|eval|app`
- archived the old compare-wrapper prototype under [`legacy/`](/F:/project/RSPPaperReplication/FMA_R/legacy)
- included the project in repository-level comparison as the dedicated `FMA` probability track

For the consolidated index, read [`../docs/R_PROJECTS_INDEX.md`](/F:/project/RSPPaperReplication/docs/R_PROJECTS_INDEX.md). For the dataset guide, read [`docs/data_inventory.md`](/F:/project/RSPPaperReplication/FMA_R/docs/data_inventory.md).

## Directory

```text
FMA_R/
  Networks/
  legacy/
  outputs/
  artifacts/
  configs/
  docs/
  scripts/
  src/fma_r/
  tests/
```

## Environment

```bash
conda activate wangdao
python -V
pip install -r FMA_R/requirements.txt
```

Current public runs prefer the installed `networkx` package. When the environment does not provide it, `FMA_R` falls back to the repository's minimal compatibility shim so the current benchmark stays runnable.

## Formal Entrypoints

```bash
python FMA_R/scripts/run_single.py FMA_R/configs/runs/simple_smoke.yaml
python FMA_R/scripts/run_batch.py FMA_R/configs/runs/sioux_compare_public_batch.yaml
python FMA_R/scripts/run_matrix.py FMA_R/configs/runs/sioux_compare_public_matrix.yaml
```

Current formal entrypoints:

- read layered YAML configs
- call the current RFMA main path in `src/fma_r/algo/fma.py`
- write structured JSON results to `artifacts/official/`
- write structured CSV outputs for `batch`
- write file logs to `artifacts/logs/`

## Data and Legacy

- Formal reproduction data defaults to [`Networks/`](/F:/project/RSPPaperReplication/FMA_R/Networks), but the public `SiouxFalls` compare scenario now points its migrated RFMA path to root [`../data/datasets/siouxfalls/edges.csv`](/F:/project/RSPPaperReplication/data/datasets/siouxfalls/edges.csv).
- Shared benchmark adaptation: `FMA_R` now adapts repository benchmark `siouxfalls_shared_v1` with root canonical Sioux edges for the migrated RFMA reproduction path while keeping the upstream `FMA/Networks` baseline reference chain for audit.
- Baseline reference code comes from [`../FMA`](/F:/project/RSPPaperReplication/FMA)
- `outputs/` keeps historical text reports only
- [`legacy/`](/F:/project/RSPPaperReplication/FMA_R/legacy) keeps only the pre-template compare-wrapper prototype

## Comparison

`FMA_R` enters repository-level comparison as the dedicated `FMA` track instead of joining the `routing track`:

- the public comparison primary metric is `prob_true`
- `offline_time_s` means RFMA reproduction solve time
- `total_time_s` means the full audit time of `baseline reference + reproduction solve`
- baseline config: [`configs/runs/sioux_compare_public.yaml`](/F:/project/RSPPaperReplication/FMA_R/configs/runs/sioux_compare_public.yaml)
- repository-level entrypoint: [`../comparison/configs/fma_track.yaml`](/F:/project/RSPPaperReplication/comparison/configs/fma_track.yaml)

## Tests

```bash
pytest -q FMA_R/tests/test_phase0_scaffold.py
pytest -q FMA_R/tests/test_phase1_single_run.py
pytest -q FMA_R/tests/test_batch_run.py
pytest -q FMA_R/tests/test_matrix_run.py
pytest -q FMA_R/tests/test_phase2_migrated_modules.py
pytest -q test_replication_layout.py
```

## Docs

- `docs/project_status.md`
- `docs/review_standard.md`
- `docs/result_schema.md`
- `docs/result_audit.md`
- `docs/comparison_plan.md`
- `docs/comparison_review_standard.md`
- `docs/data_inventory.md`

## Structured Logging

- Formal entrypoint `scripts/run_single.py` writes logs through `src/fma_r/app/runlog.py`
- Log format follows `DDP_R`: `[YYYY-MM-DD HH:MM:SS] event key=value ...`
- Formal logs record `run_start`, `baseline_*`, `reproduction_*`, `result_written`, and `run_done`
- `log_path` in the result JSON points to the log file for that run
