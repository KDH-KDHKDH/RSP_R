# DDP_R

`DDP_R` is the Python replication and audit workspace for the paper *Dual Dynamic Programming for the Mean Standard Deviation Canadian Traveller Problem*.

Current boundary:

- Always implement only the main `DDP` algorithm.
- Always treat [`../DDP`](/F:/project/RSPPaperReplication/DDP) as the original MATLAB audit asset and Chengdu data source.
- Always interpret the current repository-level routing comparison as the full public path of `DDP policy fit + Monte Carlo evaluation`.
- Never describe the current stage as a completed baseline comparison or a full paper-level reproduction.

## Current Status

- Current rating: `Partial Reproduction`
- Formal entrypoints: `single / batch / matrix`
- Comparison status: included in the repository-level `routing track`
- Current Chengdu comparison contract:
  - `dataset_mode = ddp_source_xlsx`
  - `evaluation_contract = policy_fit_plus_monte_carlo_evaluation`
  - `time_contract = setup_plus_offline_plus_online`
  - `simulation_episodes = max_times`
- Current shared public adapter:
  - `scenario = siouxfalls_shared_v1`
  - `dataset_mode = siouxfalls_shared_tntp_adapter`
  - `network source = CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_net.tntp`
  - `od source = comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`

See [docs/result_audit.md](/F:/project/RSPPaperReplication/DDP_R/docs/result_audit.md), [docs/comparison_plan.md](/F:/project/RSPPaperReplication/DDP_R/docs/comparison_plan.md), and [docs/comparison_review_standard.md](/F:/project/RSPPaperReplication/DDP_R/docs/comparison_review_standard.md).

## Directory Layout

```text
DDP_R/
  artifacts/
    official/
    tuning/
    logs/
  configs/
    scenarios/
    presets/
    runs/
  docs/
  outputs/
  scripts/
  src/ddp_r/
    algo/
    app/
    eval/
  tests/
```

## Environment

```bash
conda activate wangdao
python -V
pip install -r DDP_R/requirements.txt
```

## Formal Entrypoints

```bash
python DDP_R/scripts/run_single.py DDP_R/configs/runs/chengdu_smoke.yaml
python DDP_R/scripts/run_batch.py DDP_R/configs/runs/chengdu_batch.yaml
python DDP_R/scripts/run_matrix.py DDP_R/configs/runs/chengdu_matrix.yaml
python DDP_R/scripts/run_single.py DDP_R/configs/runs/siouxfalls_shared_smoke.yaml
python DDP_R/scripts/run_batch.py DDP_R/configs/runs/siouxfalls_shared_batch.yaml
python DDP_R/scripts/run_matrix.py DDP_R/configs/runs/siouxfalls_shared_matrix.yaml
```

Repository-level comparison entrypoints:

```bash
python DDP_R/scripts/run_single.py DDP_R/configs/runs/chengdu_compare_zeta_1.yaml
python DDP_R/scripts/run_single.py DDP_R/configs/runs/chengdu_compare_zeta_5.yaml
python DDP_R/scripts/run_single.py DDP_R/configs/runs/chengdu_compare_zeta_10.yaml
```

## Data and Artifact Boundaries

- Chengdu data comes from [`../DDP/experiment`](/F:/project/RSPPaperReplication/DDP/experiment)
- Shared public Sioux adapter reads canonical topology from [`../CTD_R/data/TransportationNetworks/SiouxFalls`](/F:/project/RSPPaperReplication/CTD_R/data/TransportationNetworks/SiouxFalls) and repository-level OD definitions from [`../comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`](/F:/project/RSPPaperReplication/comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml)
- Formal results are written to `artifacts/official/`
- Comparison and tuning outputs are written to `artifacts/tuning/`
- Runtime logs are written to `artifacts/logs/`
- `outputs/` remains a legacy snapshot directory

## Current Comparison Interpretation

Current `DDP_R` routing results use a three-part timing interpretation:

- `setup_time_s`: network and OD loading, graph construction, and OD selection
- `offline_time_s`: `DDP` policy fit
- `online_time_s`: Monte Carlo evaluation with fixed `simulation_episodes = max_times`

This means current `DDP_R total_time_s` is full public-pipeline time. Do not compare it directly to the solve-only time from `GP3_R` as if they shared the same contract.

## Tests

Run at least:

```bash
pytest -q DDP_R/tests/test_phase1_skeleton.py
pytest -q comparison/tests/test_runner.py
pytest -q test_replication_layout.py
```

## Document Navigation

- `docs/project_status.md`
- `docs/review_standard.md`
- `docs/result_schema.md`
- `docs/result_audit.md`
- `docs/comparison_plan.md`
- `docs/comparison_review_standard.md`
- `docs/data_inventory.md`
