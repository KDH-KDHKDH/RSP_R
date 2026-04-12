# SEGAC_R

`SEGAC_R` is the maintained `SE-GAC` sample project. The formal path now keeps only layered YAML entrypoints plus the repository-root shared dataset contract.

## Core Idea

`SEGAC_R` trains and evaluates a stochastic policy on a shared routing benchmark. The maintained code keeps the paper's training logic and score semantics, but formal runtime, output, and comparison surfaces are reduced to one shared dataset source and one benchmark report schema.

## Dataset

- Formal runs require [`data/datasets/siouxfalls/edges.csv`](/F:/project/RSPPaperReplication/data/datasets/siouxfalls/edges.csv).
- Shared OD lists come from [`data/datasets/siouxfalls/odlists.yaml`](/F:/project/RSPPaperReplication/data/datasets/siouxfalls/odlists.yaml).
- Project-local `maps/` fallback has been removed from the maintained runtime path.
- The maintained shared path reads canonical non-zero variance from the root edge table through the `Var` adapter column and does not keep a deterministic-zero formal fallback.
- The maintained default single sample is `1 -> 24`, with `max_steps = 24` and `alpha = 1.05`.

## Data Flow

1. [`scripts/run_single.py`](/F:/project/RSPPaperReplication/SEGAC_R/scripts/run_single.py), [`scripts/run_batch.py`](/F:/project/RSPPaperReplication/SEGAC_R/scripts/run_batch.py), and [`scripts/run_matrix.py`](/F:/project/RSPPaperReplication/SEGAC_R/scripts/run_matrix.py) load layered YAML from `configs/runs/`.
2. [`src/segac_r/app/config.py`](/F:/project/RSPPaperReplication/SEGAC_R/src/segac_r/app/config.py) resolves scenarios, presets, shared ODs, and artifact paths.
3. [`src/segac_r/app/runner.py`](/F:/project/RSPPaperReplication/SEGAC_R/src/segac_r/app/runner.py) executes the single-run training/eval path and standardizes metrics and timing.
4. [`src/segac_r/app/experiment.py`](/F:/project/RSPPaperReplication/SEGAC_R/src/segac_r/app/experiment.py) aggregates batch and matrix runs.
5. [`src/segac_r/algo/`](/F:/project/RSPPaperReplication/SEGAC_R/src/segac_r/algo/__init__.py) now holds the maintained trainer, policy-gradient learner, and value-function implementation. Root [`algo/`](/F:/project/RSPPaperReplication/SEGAC_R/algo/segac_trainer.py) is kept only as a thin compatibility wrapper.

## Formal Entrypoints

```bash
conda run -n wangdao python SEGAC_R/scripts/run_single.py SEGAC_R/configs/runs/sioux_single_smoke.yaml
conda run -n wangdao python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml
conda run -n wangdao python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/sioux_batch_smoke.yaml
conda run -n wangdao python SEGAC_R/scripts/run_matrix.py SEGAC_R/configs/runs/sioux_shared_benchmark_matrix.yaml
```

The formal shared comparison entry is `sioux_shared_benchmark_batch`, which trains and evaluates on the shared `shared_eval` OD set and writes one batch benchmark report for repository-level comparison.
This batch path is the maintained multi-OD learning benchmark for the current repository comparison surface.
The maintained shared-benchmark preset now uses one warm-start epoch, stronger off-policy updates, and enabled early stop after the tuning pass that improved the project-side shared batch metric.

## Outputs

- Formal benchmark outputs go to `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- Each formal run writes `result.json`, `benchmark_report.json`, checkpoints, and `logs/`.
- Tuning outputs go to `artifacts/tuning/`.
- Public benchmark rows keep `setup_time_s`, `offline_time_s`, `online_time_s`, `train_time_s`, `decision_time_s`, and `total_time_s`.
- The paper claims destination generalization, but the current shared public reproduction does not validate unseen-destination evaluation on the maintained `SiouxFalls` surface; public rows therefore keep that paper-versus-reproduction gap explicit instead of claiming parity.
- Native SEGAC metrics remain in `native_metrics`.

## Validation

```bash
conda run -n wangdao python -m pytest -q SEGAC_R/tests/test_template_entrypoints.py
conda run -n wangdao python -m pytest -q test_replication_layout.py
```
