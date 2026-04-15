# GE_DDRL_R

`GE_DDRL_R` is the maintained training-core sample workspace for *GE-DDRL*. The top-level `configs/` surface now keeps only the formal `SiouxFalls` and `Anaheim` batch benchmarks; smoke, matrix, Chengdu, and the old shared preset live under `configs/legacy/`.

## Formal Entrypoints

```bash
uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/anaheim_shared_50x50_batch.yaml
```

Top-level formal presets:

- [`configs/presets/ge_ddrl_sioux_default.yaml`](configs/presets/ge_ddrl_sioux_default.yaml)
- [`configs/presets/ge_ddrl_anaheim_default.yaml`](configs/presets/ge_ddrl_anaheim_default.yaml)

The formal batch contract is `shared_train_10 -> shared_eval_10` for `SiouxFalls`.
For `Anaheim`, the maintained public path now keeps `shared_train_50 / shared_eval_50` only as the source pool and materializes a GE-specific grouped single-destination split contract over four destination buckets derived from the current `100` ODs.
`training_core` is the only maintained backend, while loaded-model online evaluation stays on CPU.
Maintained batch outputs now evaluate both `train` and `eval` ODs after load, keep those two surfaces in separate summaries, and then publish one unified aggregate metric over the combined records.
The maintained `training_core` path now also reuses cached state-action encodings and de-duplicates repeated next-state target-action lookup inside training so formal batch runs spend less time in Python-side action enumeration.

## Legacy Entrypoints

```bash
uv run python GE_DDRL_R/scripts/run_single.py GE_DDRL_R/configs/legacy/runs/sioux_shared_smoke.yaml
uv run python GE_DDRL_R/scripts/run_single.py GE_DDRL_R/configs/legacy/runs/anaheim_shared_smoke.yaml
uv run python GE_DDRL_R/scripts/run_single.py GE_DDRL_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml
uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml
uv run python GE_DDRL_R/scripts/run_matrix.py GE_DDRL_R/configs/legacy/runs/sioux_shared_benchmark_matrix.yaml
```

## Data And Outputs

- Formal runs read repository-root canonical edge tables from [`../data/datasets/siouxfalls/`](../data/datasets/siouxfalls/) and [`../data/datasets/anaheim/`](../data/datasets/anaheim/).
- Formal outputs go to `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- Tuning outputs go to `artifacts/tuning/`.
- [`../GE_DDRL`](../GE_DDRL) stays read-only as the upstream audit snapshot.

## Validation Commands

```bash
uv run python -m pytest -q GE_DDRL_R/tests/test_phase0_scaffold.py
uv run python -m pytest -q test_replication_layout.py
```
