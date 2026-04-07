# GP3_R

`GP3_R` is the Python reproduction workspace for the paper *GP3: Gaussian Process Path Planning for Reliable Shortest Path in Transportation Networks*.

Current boundary:

- Always implement the `GP3` main algorithm only.
- Always treat [`../GP3`](/F:/project/RSPPaperReplication/GP3) as the source-repo audit asset.
- Always keep public `simple` and `Sioux` runs auditable and reproducible.
- Always treat current Chengdu runs as an approximate public benchmark rather than the original private full-covariance setting.
- Never describe the current stage as a full reproduction of all paper experiments.

## Current Status

- Current rating: `Partial Reproduction`
- Public entrypoints: `single / batch / matrix`
- Public comparison status: included in the repository-level `routing track`
- Current Chengdu comparison contract:
  - `scenario = chengdu_weekday_peak_stub`
  - `dataset_mode = chengdu_stub_from_ddp_xlsx`
  - `covariance_mode = diagonal_from_sigma`
  - `evaluation_contract = single_stage_solve_only`
  - `time_contract = offline_equals_total`
- Current shared public adapter:
  - `scenario = siouxfalls_shared_v1`
  - `dataset_mode = gp3_public_mat_with_shared_od_adapter`
  - `graph source = GP3 public Sioux .mat assets`
  - `od source = comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`

See [`docs/result_audit.md`](/F:/project/RSPPaperReplication/GP3_R/docs/result_audit.md) for the paper-level rating and [`docs/comparison_plan.md`](/F:/project/RSPPaperReplication/GP3_R/docs/comparison_plan.md) for the comparison repair scope.

## Layout

```text
GP3_R/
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
  src/gp3_r/
    algo/
    app/
    eval/
  tests/
```

## Environment

Run:

```bash
conda activate wangdao
python -V
pip install -r GP3_R/requirements.txt
```

## Public Entrypoints

```bash
python GP3_R/scripts/run_single.py GP3_R/configs/runs/simple_smoke.yaml
python GP3_R/scripts/run_single.py GP3_R/configs/runs/sioux_smoke.yaml
python GP3_R/scripts/run_batch.py GP3_R/configs/runs/sioux_batch_smoke.yaml
python GP3_R/scripts/run_matrix.py GP3_R/configs/runs/template_matrix_smoke.yaml
python GP3_R/scripts/run_single.py GP3_R/configs/runs/siouxfalls_shared_smoke.yaml
python GP3_R/scripts/run_batch.py GP3_R/configs/runs/siouxfalls_shared_batch.yaml
python GP3_R/scripts/run_matrix.py GP3_R/configs/runs/siouxfalls_shared_matrix.yaml
python GP3_R/scripts/run_single.py GP3_R/configs/runs/chengdu_weekday_peak_stub.yaml
```

Repository-level comparison runs:

```bash
python GP3_R/scripts/run_single.py GP3_R/configs/runs/chengdu_compare_zeta_1.yaml
python GP3_R/scripts/run_single.py GP3_R/configs/runs/chengdu_compare_zeta_5.yaml
python GP3_R/scripts/run_single.py GP3_R/configs/runs/chengdu_compare_zeta_10.yaml
```

## Data And Artifact Boundary

- Public source-aligned assets come from [`../GP3`](/F:/project/RSPPaperReplication/GP3)
- Chengdu approximate edge tables come from [`../DDP/experiment`](/F:/project/RSPPaperReplication/DDP/experiment)
- Shared public Sioux adapter reuses [`../GP3`](/F:/project/RSPPaperReplication/GP3) public Sioux assets and repository OD definitions from [`../comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`](/F:/project/RSPPaperReplication/comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml)
- Formal public outputs go to `artifacts/official/`
- Comparison and tuning outputs go to `artifacts/tuning/`
- Runtime logs go to `artifacts/logs/`
- `outputs/` is a legacy compatibility directory only

## Runtime Logging And Resume

- Always write a human-readable `.log` file and a structured `.jsonl` event log for every public run.
- Always write runtime logs under `artifacts/logs/`.
- Always keep checkpoint and resume disabled by default.
- Always allow checkpoint and resume only in `single` mode.
- Never enable checkpoint or resume in `batch` or `matrix`.

## Tests

Run at least:

```bash
pytest -q GP3_R/tests/test_phase0_scaffold.py
pytest -q GP3_R/tests/test_single_run.py
pytest -q GP3_R/tests/test_batch_run.py
pytest -q GP3_R/tests/test_matrix_run.py
pytest -q comparison/tests/test_runner.py
pytest -q test_replication_layout.py
```

## Document Map

- [docs/README.md](/F:/project/RSPPaperReplication/GP3_R/docs/README.md)
- [docs/project_status.md](/F:/project/RSPPaperReplication/GP3_R/docs/project_status.md)
- [docs/review_standard.md](/F:/project/RSPPaperReplication/GP3_R/docs/review_standard.md)
- [docs/comparison_plan.md](/F:/project/RSPPaperReplication/GP3_R/docs/comparison_plan.md)
- [docs/comparison_review_standard.md](/F:/project/RSPPaperReplication/GP3_R/docs/comparison_review_standard.md)
- [docs/result_audit.md](/F:/project/RSPPaperReplication/GP3_R/docs/result_audit.md)
- [docs/result_schema.md](/F:/project/RSPPaperReplication/GP3_R/docs/result_schema.md)
- [docs/data_inventory.md](/F:/project/RSPPaperReplication/GP3_R/docs/data_inventory.md)
