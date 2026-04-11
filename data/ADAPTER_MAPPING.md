# Adapter Mapping

This page summarizes how each project maps the canonical `data/` contract into its runtime view.

| Project | Required edge columns | Extra required files | Runtime view |
| --- | --- | --- | --- |
| `DDP_R` | `from`, `to`, `length`, `cost_mean`, `cost_std`, `traversal_probability` | `odlists.yaml` | edge table with explicit `std` and traversal probability |
| `GP3_R` | `from`, `to`, `cost_mean`, `cost_var` | `odlists.yaml` | derived incidence matrix + `mu` vector + covariance matrix |
| `CTD_R` | `from`, `to`, `capacity`, `length`, `free_flow_time`, `cost_std` | `demand.csv` | TNTP-like network view + TNTP-like demand view with canonical shared sigma |
| `SEGAC_R` | `from`, `to`, `cost_mean`, `cost_var` | `odlists.yaml` | CSV with `From`, `To`, `Cost`, `Var` |
| `FMA_R` | `from`, `to`, `cost_mean` | `odlists.yaml` | CSV with optional variance sidecar |
| `GP4_R` | `from`, `to`, `cost_mean`, `cost_var` | `odlists.yaml` | graph edges with explicit mean and variance |
| `GE_DDRL_R` | `edge_id`, `from`, `to`, `cost_mean`, `cost_std`, `cost_var` | `odlists.yaml` | canonical edge table consumed directly by `training_core` |

Dataset support snapshot:

| Project | SiouxFalls | Chengdu | Anaheim |
| --- | --- | --- | --- |
| `DDP_R` | adapter-ready | adapter-ready | planned |
| `GP3_R` | adapter-ready | adapter-ready | blocked by missing public GP3 assets |
| `CTD_R` | adapter-ready | blocked by missing full demand matrix | source assets exist |
| `SEGAC_R` | adapter-ready | planned | source assets exist |
| `FMA_R` | adapter-ready | planned | source assets exist |
| `GP4_R` | adapter-ready | planned | planned |
| `GE_DDRL_R` | adapter-ready | planned | planned |

Authoritative machine-readable mapping:

- `data/registry/adapter_mapping.yaml`

Current Chengdu note:

- `chengdu` now keeps one shared topology file plus four maintained scenario edge tables at the root.
- `DDP_R` and `GP3_R` now read the root canonical Chengdu scenario tables directly on their maintained public paths.
- `GP3_R` still exposes an approximate public Chengdu contract because it validates the canonical edge table against `GP3/chengdu_mapA.mat` rather than a maintained full-covariance source.
