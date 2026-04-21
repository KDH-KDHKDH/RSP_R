# SEGAC_R

`SEGAC_R` is the maintained SE-GAC replication workspace. The formal path is now explicitly aligned to the upstream `SEGAC/` repository: single-OD training is the core algorithm contract, and batch mode is only an outer aggregation over repeated single-OD runs.

## Core Idea

- Formal `single` follows upstream SE-GAC semantics:
  - one-hot `current + destination + remaining_time` state
  - plain MLP actor / probability critic
  - upstream-style off-policy importance-ratio update
- Formal `batch` is not a shared multi-OD learner anymore.
- Formal `batch` now materializes one `single` run per OD, then reports:
  - train-split aggregate
  - eval-split aggregate
  - unified overall aggregate

## Dataset

- Formal runs require repository-root datasets under `data/datasets/`.
- Maintained top-level runs use:
  - `data/datasets/siouxfalls/edges.csv`
  - `data/datasets/anaheim/edges.csv`
- Shared OD lists come from root `odlists.yaml`.
- Project-local `maps/` fallback is not part of the maintained formal path.

## Formal Entrypoints

```bash
uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/anaheim_shared_50x50_batch.yaml
```

Top-level maintained presets:

- [`segac_sioux_shared_benchmark_batch_gpu.yaml`](configs/presets/segac_sioux_shared_benchmark_batch_gpu.yaml)
- [`segac_anaheim_shared_50x50_batch_gpu.yaml`](configs/presets/segac_anaheim_shared_50x50_batch_gpu.yaml)

Legacy / smoke entrypoints stay under `configs/legacy/`.

## Runtime Semantics

1. [`scripts/run_single.py`](scripts/run_single.py) runs one upstream-style single-OD training job and evaluates the loaded policy on that same OD.
2. [`scripts/run_batch.py`](scripts/run_batch.py) expands `train_ods_ref` and `eval_ods_ref`, runs one child `single` job per unique OD, and aggregates the child results.
3. Each child run writes its own artifact set under `rows/<origin>_<destination>/`.
4. The batch root `result.json` keeps split metrics separate:
   - `train_eval_records`
   - `eval_records`
   - `all_records`
5. The public batch primary metric remains the eval-split aggregate `mean_score`.
6. `single` now correctly reads evaluation budget from layered YAML:
   - `train.int_eval` overrides the train-time eval interval
   - otherwise it falls back to `eval.eval_test_per_epoch`
   - `eval_after_train.enable` controls whether the extra `after_train` report is executed
7. Formal `batch` now defaults child `single` runs to `eval_after_train.enable = false` to avoid paying one extra post-train eval pass per OD when the public metric only uses `after_load`.

## Batch Acceleration Knobs

Optional non-semantic batch execution controls:

```yaml
batch_runtime:
  max_workers: 1
  shard_count: 1
  shard_index: 0
```

- `max_workers > 1` enables OD-level local parallel child execution.
- `shard_count / shard_index` enables deterministic OD sharding across multiple commands or machines.
- When `device = cuda`, parallel child runs may compete for the same GPU; sharding is the safer default.

## Outputs

- Formal outputs live under `artifacts/official/benchmarks/<benchmark>/<run_name>/`.
- Batch runs now contain:
  - root `result.json`
  - root `benchmark_report.json`
  - root batch log
  - `rows/<origin>_<destination>/result.json`
  - `rows/<origin>_<destination>/logs/`
  - `rows/<origin>_<destination>/checkpoints/`
- The batch root no longer claims one shared aggregate checkpoint.

## Validation

```bash
UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest -q SEGAC_R/tests/test_template_entrypoints.py SEGAC_R/tests/test_offpolicy_stability.py SEGAC_R/tests/test_trainer_early_stop.py
UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest -q test_replication_layout.py
```
