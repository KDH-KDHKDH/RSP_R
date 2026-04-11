# GP3_R

`GP3_R` is the Python reproduction workspace for the paper *GP3: Gaussian Process Path Planning for Reliable Shortest Path in Transportation Networks*.

## Current Boundary

- Implement only the `GP3` main algorithm.
- Treat [`../GP3`](/F:/project/RSPPaperReplication/GP3) as the source-repo audit asset.
- Keep the maintained public paths auditable and reproducible.
- Treat current Chengdu runs as an approximate public benchmark over root canonical Chengdu scenario tables rather than the original private full-covariance setting.

## Current Status

- Current rating: `Partial Reproduction`
- Formal entrypoints: `single / batch / matrix`
- Comparison status: admitted on the default repository-level shared `siouxfalls_shared_v1` surface through one project-side shared batch benchmark report
- Current Chengdu comparison contract:
  - `dataset_mode = root_chengdu_canonical_edges`
  - `covariance_mode = diagonal_from_edge_cost_var`
  - `evaluation_contract = single_stage_solve_plus_gaussian_path_rollout_eval`
  - `time_contract = offline_solve_plus_online_gaussian_rollout_eval`
- Current shared SiouxFalls contract:
  - `scenario = siouxfalls_shared_v1`
  - `dataset_mode = root_siouxfalls_canonical_edges`
  - `task_family = Mean-Std`
  - public primary metric keeps `empirical_mean_std_objective`
  - public benchmark rows keep `mean_std_objective_source`
  - public benchmark rows keep the maintained planning-gap field as the single public project-specific metric

## Environment

```bash
conda run -n wangdao python -V
conda run -n wangdao pip install -r GP3_R/requirements.txt
```

## Formal Entrypoints

```bash
conda run -n wangdao python GP3_R/scripts/run_single.py GP3_R/configs/runs/simple_smoke.yaml
conda run -n wangdao python GP3_R/scripts/run_single.py GP3_R/configs/runs/sioux_smoke.yaml
conda run -n wangdao python GP3_R/scripts/run_batch.py GP3_R/configs/runs/sioux_batch_smoke.yaml
conda run -n wangdao python GP3_R/scripts/run_matrix.py GP3_R/configs/runs/template_matrix_smoke.yaml
conda run -n wangdao python GP3_R/scripts/run_single.py GP3_R/configs/runs/siouxfalls_shared_smoke.yaml
conda run -n wangdao python GP3_R/scripts/run_batch.py GP3_R/configs/runs/siouxfalls_shared_batch.yaml
conda run -n wangdao python GP3_R/scripts/run_matrix.py GP3_R/configs/runs/siouxfalls_shared_matrix.yaml
conda run -n wangdao python GP3_R/scripts/run_single.py GP3_R/configs/runs/chengdu_weekday_peak.yaml
```

Retained Chengdu comparison runs:

```bash
conda run -n wangdao python GP3_R/scripts/run_single.py GP3_R/configs/runs/chengdu_compare_zeta_1.yaml
conda run -n wangdao python GP3_R/scripts/run_single.py GP3_R/configs/runs/chengdu_compare_zeta_5.yaml
conda run -n wangdao python GP3_R/scripts/run_single.py GP3_R/configs/runs/chengdu_compare_zeta_10.yaml
```

The maintained shared sample path is the `siouxfalls_shared_*` family. It now reads repository-root canonical `SiouxFalls` edges and shared OD definitions, writes project-side benchmark reports under `artifacts/official/benchmarks/siouxfalls_shared_v1/`, and keeps `empirical_mean_std_objective` as the public primary metric.
`GP3_R` stays a planning-style `a_priori_path` method, so its shared public row must be read differently from `CTD_R`: both are `Mean-Std`, but `GP3_R` is a planner while `CTD_R` is sample-based policy learning.
The shared batch row keeps `max_relative_gap` as the single public companion metric; pooled all-rollout diagnostics should stay in `native_metrics` as audit fields rather than public primary fields.

## Data And Outputs

- Public source-aligned assets come from [`../GP3`](/F:/project/RSPPaperReplication/GP3).
- Chengdu formal public runs now read canonical root scenario tables from [`../data/datasets/chengdu/`](/F:/project/RSPPaperReplication/data/datasets/chengdu/).
- `GP3/chengdu_mapA.mat` remains a retained structure-alignment reference for the approximate public Chengdu path.
- Shared formal Sioux path reads [`../data/datasets/siouxfalls/edges.csv`](/F:/project/RSPPaperReplication/data/datasets/siouxfalls/edges.csv) and [`../data/datasets/siouxfalls/odlists.yaml`](/F:/project/RSPPaperReplication/data/datasets/siouxfalls/odlists.yaml).
- Formal shared benchmark outputs go to `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- Comparison and tuning outputs go to `artifacts/tuning/`.
- Runtime logs go to `artifacts/logs/`.
- `outputs/` is a legacy compatibility directory only.

## Read Next

- [`scripts/run_single.py`](/F:/project/RSPPaperReplication/GP3_R/scripts/run_single.py)
- [`src/gp3_r/app/config.py`](/F:/project/RSPPaperReplication/GP3_R/src/gp3_r/app/config.py)
- [`src/gp3_r/app/runner.py`](/F:/project/RSPPaperReplication/GP3_R/src/gp3_r/app/runner.py)
- [`src/gp3_r/algo/gp3.py`](/F:/project/RSPPaperReplication/GP3_R/src/gp3_r/algo/gp3.py)
- [`configs/README.md`](/F:/project/RSPPaperReplication/GP3_R/configs/README.md)
- [`scripts/README.md`](/F:/project/RSPPaperReplication/GP3_R/scripts/README.md)

## Tests

```bash
conda run -n wangdao python -m pytest -q GP3_R/tests
conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
conda run -n wangdao python -m pytest -q test_replication_layout.py
```
