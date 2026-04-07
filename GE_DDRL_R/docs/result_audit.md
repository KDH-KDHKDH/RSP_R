# GE_DDRL_R Result Audit

Current rating: `Upstream Alignment In Progress`.

Current batch includes a template-aligned upstream training-core path:

- canonical Sioux root CSV parsing
- repo-root-relative canonical and upstream network path resolution
- template-aligned routing environment with LET-only action filtering
- template-aligned `Path2Vec` smoke path
- template-aligned `DQNAgent` smoke path
- training-core rollout and `success_rate` evaluation wired through `run_single.py`
- deterministic fixed-kappa variance surrogate (`kappa = 0.4`) layered on the canonical root edge table and independent of `rsp_parameter`
- Gaussian Monte Carlo reliability evaluation (`success_rate`) with positive-cost resampling
- explicit or automatic origin selection with reproducible seeded sampling when `origin` is null
- simplified default preset for fast smoke validation
- legacy backends remain available for migration and debugging
- legacy upstream Sioux xlsx loading remains available as an audit-only compatibility path

It does not claim full upstream parity on every network and does not claim paper-level parity.

Known gaps:

- Only `SiouxFalls` is currently marked verified.
- `GE.py` and `FQF.py` are aligned only through the simplified training-core path, not line-by-line full parity.
- Imitation-learning warm start is not implemented.
- Public benchmark/comparison mapping is now claimed only for the repository `ge_ddrl track`.

Current guarantees:

- folder and entrypoint contracts are in place
- upstream mapping baseline is explicit
- canonical root CSV loading no longer depends on the caller's current working directory
- upstream xlsx loading still works as a compatibility path and no longer depends on the caller's current working directory
- fail-loud config checks cover mode, batch OD format, training-core quantile count, and core hyperparameter ranges
- fail-loud checks cover unsupported dataset mode and missing network file
- fail-loud checks cover invalid OD semantics (`origin == destination`, unreachable origin)
- fail-loud checks cover unknown legacy backend values
- batch summary now emits quantile statistics and total sample count for auditability
- matrix summary enforces one evaluation and time contract across all rows
- backend-specific evaluation and time contracts are emitted for the default training core and legacy paths
- repository-level comparison mapping covers the public `training_core` comparison path
- tests protect scaffold, default single/batch/matrix smoke paths, and legacy regression behavior
