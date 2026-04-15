# FMA_R

`FMA_R` is the maintained workspace for the paper *Navigation with Time Limits in Transportation Networks: A Fourth Moment Approach*. The top-level `configs/` surface now keeps only the formal `SiouxFalls` and `Anaheim` batch benchmarks; smoke, matrix, and Chengdu entrypoints live under `configs/legacy/`.

## Core Idea

`FMA_R` compares the upstream reference `FMA` behavior with the maintained RFMA reproduction. The maintained surface does not pretend this is a training algorithm. It keeps the paper's reference/reproduction split, but simplifies formal configs, output structure, and shared-dataset loading.

## Dataset

- Formal runs require [`data/datasets/siouxfalls/edges.csv`](../data/datasets/siouxfalls/edges.csv).
- Shared ODs come from [`data/datasets/siouxfalls/odlists.yaml`](../data/datasets/siouxfalls/odlists.yaml).
- Project-local `simple` configs and project-local network fallback have been removed from the maintained path.
- The upstream reference module is still loaded from [`FMA/`](../FMA), while the maintained reproduction graph is built from the shared root dataset.
- The maintained batch sample is aligned to the canonical non-zero-variance SiouxFalls contract, but the RFMA reproduction still keeps its upstream variance sidecar in the current baseline instead of claiming a fully direct canonical variance path.

## Data Flow

1. [`scripts/run_single.py`](scripts/run_single.py), [`scripts/run_batch.py`](scripts/run_batch.py), and [`scripts/run_matrix.py`](scripts/run_matrix.py) load layered YAML from `configs/runs/`.
2. [`src/fma_r/app/config.py`](src/fma_r/app/config.py) resolves shared OD references and artifact paths.
3. [`src/fma_r/app/runner.py`](src/fma_r/app/runner.py) runs the baseline/reference split, standardizes timing fields, and writes the project benchmark report.
4. [`src/fma_r/algo/fma.py`](src/fma_r/algo/fma.py) builds the maintained reproduction graph from the shared dataset.

## Formal Entrypoints

```bash
uv run python FMA_R/scripts/run_batch.py FMA_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python FMA_R/scripts/run_batch.py FMA_R/configs/runs/anaheim_shared_50x50_batch.yaml
```

Legacy entrypoints:

```bash
uv run python FMA_R/scripts/run_single.py FMA_R/configs/legacy/runs/sioux_shared_smoke.yaml
uv run python FMA_R/scripts/run_single.py FMA_R/configs/legacy/runs/anaheim_shared_smoke.yaml
uv run python FMA_R/scripts/run_single.py FMA_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python FMA_R/scripts/run_matrix.py FMA_R/configs/legacy/runs/sioux_shared_benchmark_matrix.yaml
```

The formal shared comparison entry is `sioux_shared_benchmark_batch`, which records the `shared_train_10 -> shared_eval_10` contract and now materializes the merged `20`-OD shared surface in the published batch report.
The formal Anaheim batch path likewise records `shared_train_50 -> shared_eval_50` and now materializes the merged `100`-OD shared surface in the published batch report.
This batch path does not add a training stage; it runs the maintained reference-plus-reproduction audit flow and summarizes the public benchmark row.

## Outputs

- Formal benchmark outputs go to `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- Each formal run writes `result.json`, `benchmark_report.json`, and `logs/`.
- Tuning outputs go to `artifacts/tuning/`.
- On the shared repository comparison surface, `FMA_R` is treated as one of the seven maintained sample projects together with `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `GP4_R`, and `GE_DDRL_R`.
- The shared public primary metric is `sota_lower_bound`, with companion public fields `empirical_sota_at_T` and `sota_bound_gap`.
- The current shared public row is a bound-focused approximation summary over the reproduced final path selected by policy iteration. It should not be read as a dynamic-policy benchmark row even though the paper-level method is policy-iteration based.
- Shared public timing fields remain `setup_time_s`, `offline_time_s`, `online_time_s`, `train_time_s`, `decision_time_s`, and `total_time_s`.
- Native RFMA metrics remain in `native_metrics`, including `prob_true`, `g_delay_bound`, and `on_time_lower`.
- `train_time_s` and `online_time_s` stay empty on this public surface.
- `decision_time_s` is the reproduction solve time.
- `offline_time_s` and `total_time_s` both keep the full reference-plus-reproduction audit path.

## Validation

```bash
uv run python -m pytest -q FMA_R/tests/test_phase1_single_run.py FMA_R/tests/test_batch_run.py FMA_R/tests/test_matrix_run.py
uv run python -m pytest -q test_replication_layout.py
```
