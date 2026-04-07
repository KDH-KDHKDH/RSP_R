# GE_DDRL_R Project Status

## Position

`GE_DDRL_R` is the repository-baseline replication workspace for GE-DDRL.

- Upstream audit asset: `GE_DDRL/`
- Upstream remote: `https://github.com/YoZo-X/GE-DDRL`
- Upstream pinned commit: `c3812692bf1535a12307fe53a1972c9dbdbeb711`

## Current Rating

`Upstream Alignment In Progress`

## Implemented

- phase0 folder scaffold
- layered config loader (`scenario < preset < run`)
- public entry scripts (`run_single.py`, `run_batch.py`, `run_matrix.py`)
- upstream mapping baseline doc
- canonical Sioux root CSV loader (`eval/io.py`) with repo-root-relative path resolution
- legacy upstream Sioux xlsx loader (`eval/io.py`) kept as an audit-only compatibility path
- template-aligned environment core (`algo/env.py`) for upstream-style routing state, LET filtering, and positive-cost sampling semantics
- template-aligned `Path2Vec` wrapper (`algo/embedding.py`) for upstream walk generation on the verified Sioux smoke path
- template-aligned FPN/QVN model split (`algo/fqf_models.py`)
- template-aligned `DQNAgent` training path (`algo/agent.py`) with upstream-style replay, quantile loss, and final policy rollout
- default training-core runner (`algo/training_core.py`) wired into `run_single.py`
- deterministic fixed-kappa variance surrogate (`kappa = 0.4`) layered on the canonical root edge table and independent of `rsp_parameter`
- Gaussian Monte Carlo reliability evaluation (`success_rate`) with positive-cost resampling
- simplified default preset for the verified `SiouxFalls` smoke path
- phase2 summary contract: quantile stats for batch/matrix and matrix contract-consistency checks
- legacy migration backends remain callable: `shortest_path_surrogate`, `env_loop_shell`, `upstream_fqf_shell`, `upstream_fqf_train_shell`
- backend-specific evaluation and time contracts for default training core and legacy outputs
- repository-level comparison mapping and `ge_ddrl track` admission

## Not Implemented

- full upstream multi-network validation beyond `SiouxFalls`
- full `GE.py` parity beyond the verified `Path2Vec` smoke path
- full `FQF.py` parity beyond the simplified training-core path
- imitation learning warm-start parity
- full paper-level equation and ablation parity

## Boundary

- Always treat `GE_DDRL/` as read-only reference code.
- Always implement runnable logic in `GE_DDRL_R/src/ge_ddrl_r/`.
- Always treat `SiouxFalls` as the only verified network path in this stage.
- Always treat `data/datasets/siouxfalls/edges.csv` as the default verified runtime input for this stage.
- Always mark other upstream network entry names as unverified until separate evidence is added.
- Never run formal experiments from `GE_DDRL/` directly.
