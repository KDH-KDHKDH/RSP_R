# GP4_R Project Status

## Position

`GP4_R` is the repository-baseline replication workspace for GP4.

- Upstream audit asset: `GP4/`
- Upstream remote: `https://github.com/chengao982/GP4.git`
- Upstream pinned commit: `cf7126dbf439f2eda05ac3808f546936d49676d7`

## Current Rating

`Upstream Alignment In Progress`

## Implemented

- phase0 folder scaffold
- layered config loader (`scenario < preset < run`)
- public entry scripts (`run_single.py`, `run_batch.py`, `run_matrix.py`)
- upstream mapping baseline doc
- phase1 minimal single-run GP4-style decision loop on simple network
- phase1.5 upstream-style PLM backbone interface and Sioux public smoke loader
- fail-loud run config validation for `zeta`, `sampling_count`, and batch `od_pairs`
- explicit Sioux variance source contract (`canonical_edge_var` default, optional `segac_csv_var`, fallback `tntp_surrogate`)
- batch run output path contract with optional `output.result_path_pattern`
- repository-level comparison mapping and public `gp4 track` admission

## Not Implemented

- GP posterior update and sampling logic
- full Eq. (6) parity with posterior parameter update on reduced graph
- benchmark wrappers beyond the current public `GP4_R` path

## Boundary

- Always treat `GP4/` as read-only reference code.
- Always implement runnable logic in `GP4_R/src/gp4_r/`.
- Never run formal experiments from `GP4/` directly.
