# GP4_R

`GP4_R` is the maintained Gaussian GP4 sample project. The formal path now keeps only the shared `SiouxFalls` workflow on repository-root canonical edges plus the standardized benchmark report contract.

## Core Idea

`GP4_R` preserves the paper's proactive Gaussian path-planning logic while simplifying formal execution, dataset loading, and repository comparison integration.
The maintained surface does not keep older surrogate variance entrypoints as formal options; shared public runs now use one strict path based on canonical `SiouxFalls` edges and `canonical_edge_var`.

## Dataset

- Formal runs read [`data/datasets/siouxfalls/edges.csv`](../data/datasets/siouxfalls/edges.csv) and [`data/datasets/siouxfalls/odlists.yaml`](../data/datasets/siouxfalls/odlists.yaml).
- The maintained Chengdu public single-slot path reads [`data/datasets/chengdu/weekday_peak/edges.csv`](../data/datasets/chengdu/weekday_peak/edges.csv) and [`data/datasets/chengdu/weekday_peak/odlists.yaml`](../data/datasets/chengdu/weekday_peak/odlists.yaml).
- `od_mode: single` reads the first OD from the referenced shared list.
- `od_mode: multi` reads the full referenced shared list.
- The maintained default single sample is `1 -> 24`.
- [`GP4`](../GP4) remains the read-only upstream audit snapshot pinned at commit `cf7126dbf439f2eda05ac3808f546936d49676d7`.

## Data Flow

1. [`scripts/run_single.py`](scripts/run_single.py), [`scripts/run_batch.py`](scripts/run_batch.py), and [`scripts/run_matrix.py`](scripts/run_matrix.py) load layered YAML from `configs/runs/`.
2. [`src/gp4_r/app/config.py`](src/gp4_r/app/config.py) resolves shared OD references, runtime paths, and benchmark metadata.
3. [`src/gp4_r/eval/io.py`](src/gp4_r/eval/io.py) loads the canonical root edge table and fails loudly if the formal run requests a non-canonical variance source.
4. [`src/gp4_r/app/runner.py`](src/gp4_r/app/runner.py) runs single, batch, and matrix flows, standardizes timing fields, and writes project-side benchmark reports.

## Formal Entrypoints

```bash
uv run python GP4_R/scripts/run_single.py GP4_R/configs/runs/sioux_shared_smoke.yaml
uv run python GP4_R/scripts/run_single.py GP4_R/configs/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python GP4_R/scripts/run_batch.py GP4_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python GP4_R/scripts/run_matrix.py GP4_R/configs/runs/sioux_shared_benchmark_matrix.yaml
```

The formal shared comparison entry is `sioux_shared_benchmark_batch`, which evaluates the shared `shared_eval` OD set and writes one project-side batch benchmark report.
This batch path is not a training loop; it reruns the maintained Gaussian GP4 online-rollout path over each shared OD pair and then summarizes one aggregate public benchmark row.
The current goal is framework compliance and stable result contracts on the shared surface; metric optimization remains a later step.
The current maintained formal defaults live in [`configs/presets/gp4_shared_default.yaml`](configs/presets/gp4_shared_default.yaml): `zeta: 1.05`, `sampling_count: 16`, `backbone_sample_count: 2`, `evaluation_samples: 32`, and `max_rollout_steps: 64`.
`GP4_R` still has no training stage. `evaluation_samples` means repeated online-rollout evaluation episodes, not training epochs.
`backbone_sample_count` is the maintained lightweight proxy for the upstream GP4 backbone sample layer `S`; on the formal path it limits a small alternative-backbone search budget instead of introducing a separate training or offline Monte Carlo phase.

## Outputs

- Formal benchmark outputs go to `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`.
- Each formal run writes `result.json`, `benchmark_report.json`, and `logs/`.
- `logs/*.log` are human-readable text logs instead of `jsonl`, and maintained `single / batch / matrix` runs now emit progress lines with ETA plus a final `result` summary.
- Tuning outputs go to `artifacts/tuning/`.
- On the shared repository comparison surface, `GP4_R` is treated as one of the seven main sample projects together with `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, and `GE_DDRL_R`.
- The shared public primary metric is `empirical_sota_at_T`, with companion public fields `empirical_mean`, `empirical_std`, and `backbone_sample_count`.
- Shared public timing fields remain `setup_time_s`, `offline_time_s`, `online_time_s`, `train_time_s`, `decision_time_s`, and `total_time_s`.
- Native GP4 decision-trace details remain in `native_metrics`, including `selected_edge_id`, `decision_value`, `candidate_scores`, and representative step traces.
- `train_time_s` stays empty on this public surface.
- `offline_time_s` currently mirrors GP4 setup time because the maintained path has no separate training phase.
- With the current `canonical_edge_var` setup, the main observed improvement still comes from relaxing the formal budget multiplier rather than changing the GP4 routing logic.
- `backbone_sample_count` is now carried through formal results and traces so the shared formal path records the maintained backbone-search budget explicitly without changing the comparison schema.
- The maintained child traces still remain close to shortest-path behavior, so the present public gain is mainly budget-driven rather than a clearly different routing policy.

## Validation

```bash
uv run python -m pytest -q GP4_R/tests/test_phase0_scaffold.py
uv run python GP4_R/scripts/run_batch.py GP4_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py test_replication_layout.py
```

`GP4_R/tests/test_phase0_scaffold.py` is intentionally kept small: formal `single / batch / matrix` integration coverage plus one fail-loud boundary for non-canonical variance requests.
