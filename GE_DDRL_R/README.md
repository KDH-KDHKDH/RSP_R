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

The formal batch contract is `shared_train_10 -> shared_eval_10` for `SiouxFalls` and `shared_train_50 -> shared_eval_50` for `Anaheim`.
`training_core` is the only maintained backend, while loaded-model online evaluation stays on CPU.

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
