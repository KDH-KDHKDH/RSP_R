# `*_R` Dataset Index

Use this page to record each `*_R` project's dataset locations, cross-project dependencies, and paths that must not be moved casually.

## General Rules

- Always update docs and config first, then move data.
- Always state which consumers reference each path.
- Never restructure a dataset directory before scenario config and tests are updated together.

## Canonical Data Layer

- Repository-level canonical dataset registry:
  - `data/registry/datasets.yaml`
- Repository-level adapter mapping registry:
  - `data/registry/adapter_mapping.yaml`
- Repository-level schema docs:
  - `data/schemas/edges_schema.md`
  - `data/schemas/odlists_schema.md`
  - `data/schemas/demand_schema.md`
- Current canonical dataset families:
  - `data/datasets/siouxfalls/`
  - `data/datasets/chengdu/`
  - `data/datasets/anaheim/`
- Current migration policy:
  - `data/` is the canonical target layer.
  - Existing `*_R` runtime paths may continue to read project-local source assets until adapters are migrated.
  - New benchmark-family work should register under `data/` first, then update project adapters.
- Current implementation snapshot:
  - `data/datasets/siouxfalls/` is now populated with canonical `edges.csv`, `odlists.yaml`, `demand.csv`, and `meta.yaml` generated from the public TNTP source files.
  - `data/datasets/chengdu/` and `data/datasets/anaheim/` still exist as canonical file scaffolds.
  - `data/registry/datasets.yaml` now marks `siouxfalls` as `canonical_ready`, while `chengdu` and `anaheim` remain `scaffold_only`.
  - The repository has completed the first canonical dataset family, but actual root-data switchover in project runtimes is still in progress.
  - Current runtime comparison still relies on a mix of project-local and upstream source assets, which must be read as transitional behavior rather than final-state completion.

## Shared Public Benchmark Layer

- Canonical shared benchmark metadata:
  - `comparison/configs/benchmarks/siouxfalls_shared_v1.yaml`
- Canonical shared OD definition:
  - `comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`
- Canonical shared seed definition:
  - `comparison/configs/seed_lists/learning_track_v1.yaml`
- Current shared-benchmark consumers:
  - `CTD_R`
  - `SEGAC_R`
  - `FMA_R`
  - `GP4_R`
  - `GE_DDRL_R`
  - `DDP_R`
  - `GP3_R`
- Shared benchmark lineage:
  - Canonical root files now live under `data/datasets/siouxfalls/`.
  - Root canonical files were generated from `CTD_R/data/TransportationNetworks/SiouxFalls/`.
  - Projects may adapt the shared benchmark into project-local formats, but the benchmark name and OD definitions stay repository-level.
  - Root `data/` is now the canonical source for the `SiouxFalls` family, and the public verified runtime paths of `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` already consume it.

## DDP_R

- Canonical data root: `DDP/experiment/`
- Used by: `DDP_R/configs/scenarios/*.yaml`
- Repository-level canonical target:
  - `data/datasets/chengdu/`
  - `data/datasets/siouxfalls/`
- Shared benchmark adaptation:
  - `siouxfalls_shared_v1` is adapted through `CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_net.tntp` plus `comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`
- Main assets:
  - `Chengdu-weekday-offpeak.xlsx`
  - `Chengdu-weekday-peak.xlsx`
  - `Chengdu-weekend-offpeak.xlsx`
  - `Chengdu-weekend-peak.xlsx`
  - `Chengdu_OD_pair.xlsx`

## CTD_R

- Canonical data root: `CTD_R/data/TransportationNetworks/`
- Used by: `CTD_R/configs/scenarios/*` and `CTD_R/src/ctd_r/eval/io.py`
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/anaheim/`
- Shared benchmark adaptation: reads canonical TNTP topology and trip demand directly for `siouxfalls_shared_v1`
- Main assets:
  - `SiouxFalls/SiouxFalls_net.tntp`
  - `SiouxFalls/SiouxFalls_trips.tntp`

## FMA_R

- Canonical data root: `FMA_R/Networks/`
- Used by: `FMA_R/src/fma_r/eval/io.py`, `FMA_R/configs/scenarios/*.yaml`
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/anaheim/`
- Shared benchmark adaptation: uses project-local RFMA network CSV assets on the same `SiouxFalls` map family for `siouxfalls_shared_v1`

## GP3_R

- Canonical data roots:
  - `GP3/` public source assets
  - `DDP/experiment/` Chengdu `.xlsx`
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/chengdu/`
- Shared benchmark adaptation:
  - `siouxfalls_shared_v1` reuses the public GP3 Sioux `.mat` assets and repository-level OD definitions from `comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`

## SEGAC_R

- Canonical data roots:
  - `SEGAC_R/maps/`
  - `SEGAC_R/origin_maps/` as a legacy reference
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/anaheim/`
- Shared benchmark adaptation: uses project-local Sioux map exports aligned to repository OD and seed definitions for `siouxfalls_shared_v1`

## GP4_R

- Canonical data roots:
  - `GP4/` upstream reference code snapshot
  - `CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_net.tntp` for topology and mean values
  - `GP4_R/data/sioux_network.csv` for variance-surrogate input
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
- Shared benchmark adaptation: reads the canonical Sioux TNTP topology plus a project-local variance surrogate for `siouxfalls_shared_v1`

## GE_DDRL_R

- Canonical data roots:
  - `data/datasets/siouxfalls/edges.csv` as the default verified runtime input
  - `GE_DDRL/` upstream reference code snapshot
  - `GE_DDRL/Maps/SiouxFalls/SiouxFalls_network.xlsx` as an audit-only legacy compatibility input
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/anaheim/`
- Used by:
  - `GE_DDRL_R/configs/scenarios/*.yaml`
  - `GE_DDRL_R/src/ge_ddrl_r/eval/io.py`
- Shared benchmark adaptation:
  - `siouxfalls_shared_v1` is adapted through the canonical root edge table `data/datasets/siouxfalls/edges.csv`
- Notes:
  - `GE_DDRL/` is read-only audit/reference code, not a formal runtime entrypoint.
  - `GE_DDRL_R` formal runs and outputs should stay inside its own `scripts/` and `artifacts/`.
