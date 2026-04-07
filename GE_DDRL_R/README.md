# GE_DDRL_R

`GE_DDRL_R` is the replication workspace for the paper *GE-DDRL: Graph Embedding and Deep Distributional Reinforcement Learning for Reliable Shortest Path: A Universal and Scale Free Solution*.

Current boundary:

- Always treat [`../GE_DDRL`](/F:/project/RSPPaperReplication/GE_DDRL) as the upstream reference code snapshot.
- Always implement `GE_DDRL_R` as a repository-baseline structured workspace.
- Always align the default runnable path to the upstream training core before adding extra wrappers.
- Always keep upstream mapping and divergence explicitly documented.
- Never claim full paper-level parity; this workspace targets upstream-code alignment under the repository template.

## Current Status

- Current rating: `Upstream Alignment In Progress`
- Public entrypoints: `single / batch / matrix`
- Default verified path: `SiouxFalls` with `policy_backend=training_core`
- Public comparison admission: included in the repository `ge_ddrl track`
- Legacy migration paths remain available but are not the default claim surface
- Upstream reference pin: `GE_DDRL` commit `c3812692bf1535a12307fe53a1972c9dbdbeb711`

See [docs/project_status.md](/F:/project/RSPPaperReplication/GE_DDRL_R/docs/project_status.md) and [docs/upstream_mapping.md](/F:/project/RSPPaperReplication/GE_DDRL_R/docs/upstream_mapping.md).

## Layout

```text
GE_DDRL_R/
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
  src/ge_ddrl_r/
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
pip install -r GE_DDRL_R/requirements.txt
```

For the default `training_core` smoke path, `gensim` must be installed in the environment.

## Public Entrypoints

```bash
python GE_DDRL_R/scripts/run_single.py GE_DDRL_R/configs/runs/sioux_smoke.yaml
python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/sioux_batch_smoke.yaml
python GE_DDRL_R/scripts/run_matrix.py GE_DDRL_R/configs/runs/template_matrix_smoke.yaml
```

## Data And Artifact Boundary

- Upstream code snapshot lives in `GE_DDRL/` and is read-only audit asset.
- Default verified scenario now reads the repository-level canonical Sioux edge table: `data/datasets/siouxfalls/edges.csv`.
- Shared benchmark adaptation: `GE_DDRL_R` now adapts repository benchmark `siouxfalls_shared_v1` through the canonical root edge table above.
- Relative canonical and upstream network paths are resolved against the repository root rather than the current shell working directory.
- Default run contract uses the upstream-aligned training core with Gaussian Monte Carlo reliability evaluation.
- Current Sioux variance surrogate is deterministic and fixed-kappa (`kappa = 0.4`) at load time on top of the canonical root edge table, so it stays independent from `rsp_parameter`.
- Current Gaussian sampling retries until travel time is positive, which is closer to the upstream positive-cost sampling contract than the old hard clamp.
- When `origin` is null, the runner samples a reachable origin with seed-controlled reproducibility.
- Batch and matrix runs emit quantile-based summary stats (`p10/p50/p90`) and enforce contract consistency checks.
- Default preset is intentionally small and readable: only the parameters needed for the training core smoke path are enabled.
- Legacy backends remain available for migration and debugging: `shortest_path_surrogate`, `env_loop_shell`, `upstream_fqf_shell`, `upstream_fqf_train_shell`.
- Legacy upstream Sioux xlsx loading remains available as an audit-only compatibility path.
- Other upstream network entry names are allowed as future integration points, but only `SiouxFalls` is currently marked verified.
- Formal outputs go to `artifacts/official/`.
- Tuning outputs go to `artifacts/tuning/`.
- Runtime logs go to `artifacts/logs/`.

## Tests

Run at least:

```bash
pytest -q GE_DDRL_R/tests/test_phase0_scaffold.py
pytest -q test_replication_layout.py
```

## Document Map

- [docs/README.md](/F:/project/RSPPaperReplication/GE_DDRL_R/docs/README.md)
- [docs/project_status.md](/F:/project/RSPPaperReplication/GE_DDRL_R/docs/project_status.md)
- [docs/review_standard.md](/F:/project/RSPPaperReplication/GE_DDRL_R/docs/review_standard.md)
- [docs/result_schema.md](/F:/project/RSPPaperReplication/GE_DDRL_R/docs/result_schema.md)
- [docs/result_audit.md](/F:/project/RSPPaperReplication/GE_DDRL_R/docs/result_audit.md)
- [docs/upstream_mapping.md](/F:/project/RSPPaperReplication/GE_DDRL_R/docs/upstream_mapping.md)
