# SEGAC_R

`SEGAC_R` is the maintained `SE-GAC` sample project. The formal path now keeps only layered YAML entrypoints plus the repository-root shared dataset contract.

## Core Idea

`SEGAC_R` trains and evaluates a stochastic policy on a shared routing benchmark. The maintained code keeps the paper's training logic and score semantics, but formal runtime, output, and comparison surfaces are reduced to one shared dataset source and one benchmark report schema.

## Dataset

- Formal runs require [`data/datasets/siouxfalls/edges.csv`](../data/datasets/siouxfalls/edges.csv).
- Shared OD lists come from [`data/datasets/siouxfalls/odlists.yaml`](../data/datasets/siouxfalls/odlists.yaml).
- Project-local `maps/` fallback has been removed from the maintained runtime path.
- The maintained shared path reads canonical non-zero variance from the root edge table through the `Var` adapter column and does not keep a deterministic-zero formal fallback.
- The maintained default single sample is `1 -> 24`, with `max_steps = 24` and `alpha = 1.05`.

## Data Flow

1. [`scripts/run_single.py`](scripts/run_single.py), [`scripts/run_batch.py`](scripts/run_batch.py), and [`scripts/run_matrix.py`](scripts/run_matrix.py) load layered YAML from `configs/runs/`.
2. [`src/segac_r/app/config.py`](src/segac_r/app/config.py) resolves scenarios, presets, shared ODs, and artifact paths.
3. [`src/segac_r/app/runner.py`](src/segac_r/app/runner.py) executes the single-run training/eval path and standardizes metrics and timing.
4. [`src/segac_r/app/experiment.py`](src/segac_r/app/experiment.py) aggregates batch and matrix runs.
5. [`src/segac_r/algo/`](src/segac_r/algo/__init__.py) now holds the maintained trainer, policy-gradient learner, and value-function implementation. Root [`algo/`](algo/segac_trainer.py) is kept only as a thin compatibility wrapper.

## Formal Entrypoints

```bash
uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/anaheim_shared_50x50_batch.yaml
```

Legacy entrypoints:

```bash
uv run python SEGAC_R/scripts/run_single.py SEGAC_R/configs/legacy/runs/sioux_single_smoke.yaml
uv run python SEGAC_R/scripts/run_single.py SEGAC_R/configs/legacy/runs/anaheim_single_smoke.yaml
uv run python SEGAC_R/scripts/run_single.py SEGAC_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/legacy/runs/sioux_batch_smoke.yaml
uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml
uv run python SEGAC_R/scripts/run_matrix.py SEGAC_R/configs/legacy/runs/sioux_shared_benchmark_matrix.yaml
uv run python SEGAC_R/scripts/run_matrix.py SEGAC_R/configs/legacy/runs/template_matrix_smoke.yaml
```

The formal shared comparison entry is `sioux_shared_benchmark_batch`, which trains on `shared_train_10`, evaluates the loaded policy on both `shared_train_10` and `shared_eval_10`, and keeps the eval-side metric as the public primary row for repository-level comparison.
The maintained Chengdu public path is `chengdu_weekday_peak_single_slot_official`, which now reads the scenario-flat `data/datasets/chengdu/weekday_peak/edges.csv` plus sibling `odlists.yaml`.
This batch path is the maintained multi-OD learning benchmark for the current repository comparison surface.
The maintained shared-benchmark preset now uses one warm-start epoch, stronger off-policy updates, and enabled early stop after the tuning pass that improved the project-side shared batch metric.

## Outputs

- Formal benchmark outputs go to `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- Each formal run writes `result.json`, `benchmark_report.json`, checkpoints, and `logs/`.
- Tuning outputs go to `artifacts/tuning/`.
- Public benchmark rows keep `setup_time_s`, `offline_time_s`, `online_time_s`, `train_time_s`, `decision_time_s`, and `total_time_s`.
- Maintained batch results now also write split loaded-model evaluation outputs for `train` and `eval` ODs separately, including record lists, mean/std metrics, and per-split eval timings.
- The paper claims destination generalization, but the current shared public reproduction does not validate unseen-destination evaluation on the maintained `SiouxFalls` surface; public rows therefore keep that paper-versus-reproduction gap explicit instead of claiming parity.
- Native SEGAC metrics remain in `native_metrics`.

## Validation

```bash
uv run python -m pytest -q SEGAC_R/tests/test_template_entrypoints.py
uv run python -m pytest -q test_replication_layout.py
```
