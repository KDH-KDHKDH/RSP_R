# GP4_R

`GP4_R` is the replication workspace for the paper *GP4: Gaussian Process Proactive Path Planning for the Stochastic On Time Arrival Problem*.

Current boundary:

- Always treat [`../GP4`](/F:/project/RSPPaperReplication/GP4) as the upstream reference code snapshot.
- Always implement `GP4_R` as a repository-baseline structured workspace.
- Always keep upstream mapping and divergence explicitly documented.
- Never claim full paper-level parity before separate equation-level evidence is complete.

## Current Status

- Current rating: `Upstream Alignment In Progress`
- Public entrypoints: `single / batch / matrix` (upstream-aligned phase1 in progress)
- Upstream reference pin: `GP4` commit `cf7126dbf439f2eda05ac3808f546936d49676d7`
- Sioux variance source: `segac_csv_var` by default (read from `GP4_R/data/sioux_network.csv`)

See [docs/project_status.md](/F:/project/RSPPaperReplication/GP4_R/docs/project_status.md) and [docs/upstream_mapping.md](/F:/project/RSPPaperReplication/GP4_R/docs/upstream_mapping.md).

## Layout

```text
GP4_R/
  artifacts/
    official/
    tuning/
    logs/
  configs/
    scenarios/
    presets/
    runs/
  docs/
  scripts/
  src/gp4_r/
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
pip install -r GP4_R/requirements.txt
```

## Public Entrypoints

```bash
python GP4_R/scripts/run_single.py GP4_R/configs/runs/simple_smoke.yaml
python GP4_R/scripts/run_batch.py GP4_R/configs/runs/simple_batch_smoke.yaml
python GP4_R/scripts/run_single.py GP4_R/configs/runs/sioux_smoke.yaml
python GP4_R/scripts/run_batch.py GP4_R/configs/runs/sioux_batch_smoke.yaml
python GP4_R/scripts/run_matrix.py GP4_R/configs/runs/sioux_matrix_smoke.yaml
python GP4_R/scripts/run_matrix.py GP4_R/configs/runs/template_matrix_smoke.yaml
```

## Data And Artifact Boundary

- Upstream code snapshot lives in `GP4/` and is read-only audit asset.
- `CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_net.tntp` provides Sioux topology and mean travel time.
- `GP4_R/data/sioux_network.csv` provides `Var` used by `variance_source=segac_csv_var` for smoke-level variance input.
- Shared benchmark adaptation: `GP4_R` currently adapts repository benchmark `siouxfalls_shared_v1` by combining the canonical Sioux TNTP topology with the project-local variance surrogate CSV.
- This `Var` source is a repository-level surrogate and does not claim full upstream covariance parity.
- Formal outputs go to `artifacts/official/`.
- Tuning outputs go to `artifacts/tuning/`.
- Runtime logs go to `artifacts/logs/`.

## Tests

Run at least:

```bash
pytest -q GP4_R/tests/test_phase0_scaffold.py
pytest -q test_replication_layout.py
```

## Document Map

- [docs/README.md](/F:/project/RSPPaperReplication/GP4_R/docs/README.md)
- [docs/project_status.md](/F:/project/RSPPaperReplication/GP4_R/docs/project_status.md)
- [docs/review_standard.md](/F:/project/RSPPaperReplication/GP4_R/docs/review_standard.md)
- [docs/result_schema.md](/F:/project/RSPPaperReplication/GP4_R/docs/result_schema.md)
- [docs/result_audit.md](/F:/project/RSPPaperReplication/GP4_R/docs/result_audit.md)
- [docs/upstream_mapping.md](/F:/project/RSPPaperReplication/GP4_R/docs/upstream_mapping.md)
