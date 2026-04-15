# GP4_R

`GP4_R` is the maintained Gaussian GP4 sample workspace. The top-level `configs/` surface now keeps only the formal `SiouxFalls` and `Anaheim` batch benchmarks; smoke, matrix, and Chengdu entrypoints live under `configs/legacy/`.

## Formal Entrypoints

```bash
uv run python GP4_R/scripts/run_batch.py GP4_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python GP4_R/scripts/run_batch.py GP4_R/configs/runs/anaheim_shared_50x50_batch.yaml
```

Top-level formal presets:

- [`configs/presets/gp4_shared_default.yaml`](configs/presets/gp4_shared_default.yaml)
- [`configs/presets/gp4_anaheim_default.yaml`](configs/presets/gp4_anaheim_default.yaml)

The formal batch contract now records `shared_train_10 -> shared_eval_10` for `SiouxFalls` and `shared_train_50 -> shared_eval_50` for `Anaheim`.
`GP4_R` still has no training stage, so the published batch aggregation is still driven by repeated online-rollout evaluation on the eval-side OD set.

## Legacy Entrypoints

```bash
uv run python GP4_R/scripts/run_single.py GP4_R/configs/legacy/runs/sioux_shared_smoke.yaml
uv run python GP4_R/scripts/run_single.py GP4_R/configs/legacy/runs/anaheim_shared_smoke.yaml
uv run python GP4_R/scripts/run_single.py GP4_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python GP4_R/scripts/run_batch.py GP4_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml
uv run python GP4_R/scripts/run_batch.py GP4_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml
uv run python GP4_R/scripts/run_matrix.py GP4_R/configs/legacy/runs/sioux_shared_benchmark_matrix.yaml
```

## Data And Outputs

- Formal runs read repository-root canonical edge tables from [`../data/datasets/siouxfalls/`](../data/datasets/siouxfalls/) and [`../data/datasets/anaheim/`](../data/datasets/anaheim/).
- `canonical_edge_var` remains the only maintained formal variance path.
- Formal outputs go to `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- Tuning outputs go to `artifacts/tuning/`.
- [`../GP4`](../GP4) stays read-only as the upstream audit snapshot.

## Validation Commands

```bash
uv run python -m pytest -q GP4_R/tests/test_phase0_scaffold.py
uv run python -m pytest -q test_replication_layout.py
```
