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
  - Maintained runtime paths should read `data/` directly whenever the project has already completed root-data switchover.
  - New benchmark-family work should register under `data/` first, then update project adapters.
- Current implementation snapshot:
  - `data/datasets/siouxfalls/` is now populated with canonical `edges.csv`, `odlists.yaml`, `demand.csv`, and `meta.yaml` generated from the public TNTP source files.
  - The current canonical `siouxfalls` edge table now keeps the maintained non-zero variance baseline directly in `edges.csv`; formal consumers should not depend on temporary sibling edge variants.
  - `data/datasets/chengdu/` is now a canonical-ready four-scenario family with `edges_topology.csv`, retained `edges_<scenario>.csv` compatibility tables, and preferred scenario-flat runtime directories such as `data/datasets/chengdu/weekday_peak/`.
  - `data/registry/datasets.yaml` now marks `siouxfalls`, `chengdu`, and `anaheim` as `canonical_ready`.
  - `data/datasets/anaheim/` now keeps a flat canonical runtime surface generated from TNTP topology plus public DDP/FMA/GE_DDRL cost alignment and DDP stochastic edge fields.
  - `data/datasets/anaheim/odlists.yaml` now keeps `shared_smoke`, `shared_train_50`, `shared_eval_50`, and `all_positive`; all seven top-level maintained batch scenarios still reference that source pool, while runners materialize it as merged batch (`DDP_R / GP3_R / FMA_R / GP4_R`), repeated child-run aggregation (`CTD_R`), true split train/eval (`SEGAC_R`), or GE-specific grouped single-destination split training (`GE_DDRL_R`).
  - All seven maintained `*_R` projects now retain at least one root-canonical `Anaheim` smoke path under `configs/legacy/` for loader and runtime validation.
  - `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now use the repository-root shared `SiouxFalls` dataset in their maintained runtime paths.
  - `DDP_R`, `GP3_R`, `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now all use the repository-root canonical `chengdu` family on their retained weekday-peak single-slot supplementary paths.
  - `data/datasets/chengdu/weekday_peak/demand.csv` is now the maintained sparse public demand contract for the current public single-slot path, with the root copy retained as a family-level compatibility alias.
  - `data/datasets/chengdu/weekday_peak/odlists.yaml` now also carries the maintained supplemental multi-OD contract `shared_eval_100`, which is used by the seven-project `chengdu_weekday_peak_multi_od_v1` legacy config surface.

## Shared Public Benchmark Layer

- Canonical shared benchmark metadata:
  - `comparison/configs/benchmarks/siouxfalls_shared_v1.yaml`
- Canonical shared OD definition:
  - `data/datasets/siouxfalls/odlists.yaml`
- Current shared-benchmark consumers:
  - `DDP_R`
  - `CTD_R`
  - `GP3_R`
  - `SEGAC_R`
  - `FMA_R`
  - `GP4_R`
  - `GE_DDRL_R`
- Current maintained default OD usage:
  - `shared_train_10` plus `shared_eval_10` are the maintained formal Sioux OD sets for the repository-level shared batch comparison surface.
  - `shared_smoke` is retained only for smoke-style project checks.
- Shared benchmark lineage:
  - Canonical root files now live under `data/datasets/siouxfalls/`.
  - Root canonical files were generated from `CTD_R/data/TransportationNetworks/SiouxFalls/`.
  - The maintained runtime surface is intentionally flat at the dataset-family level: `edges.csv`, `demand.csv`, `odlists.yaml`, and `meta.yaml` stay together under `data/datasets/siouxfalls/`.
  - Projects may adapt the shared benchmark into project-local formats, but the benchmark name and OD definitions stay repository-level.
  - Root `data/` is now the canonical source for the `SiouxFalls` family, and the current main sample runtime paths of `DDP_R`, `CTD_R`, `GP3_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` already consume it directly or through a thin maintained root-data adapter.
  - `CTD_R` maintained shared runs now read canonical `cost_std/cost_var` from the root edge table directly; `nu + seed` sigma generation is no longer part of the maintained shared path.

## DDP_R

- Maintained runtime data root: `data/datasets/chengdu/`
- Legacy audit assets retained in place:
  - `DDP/experiment/`
- Used by: `DDP_R/configs/scenarios/*.yaml`
- Repository-level canonical target:
  - `data/datasets/chengdu/`
  - `data/datasets/siouxfalls/`
  - `data/datasets/anaheim/`
- Shared benchmark adaptation:
  - `siouxfalls_shared_v1` now reads repository-level canonical `data/datasets/siouxfalls/edges.csv` plus repository-level shared ODs in `data/datasets/siouxfalls/odlists.yaml`, using the maintained merged `shared_train_10 + shared_eval_10` `20`-OD surface on the DDP batch path
  - Maintained shared public rows now keep `task_family = CTP` with `empirical_mean_std_objective` as the primary metric and `competitive_ratio` as the DDP-specific companion metric
- Main assets:
  - `Chengdu-weekday-offpeak.xlsx`
  - `Chengdu-weekday-peak.xlsx`
  - `Chengdu-weekend-offpeak.xlsx`
  - `Chengdu-weekend-peak.xlsx`
  - `Chengdu_OD_pair.xlsx`
  - maintained public Chengdu scenarios now prefer `data/datasets/chengdu/<scenario>/edges.csv`

## CTD_R

- Maintained runtime data root: `data/datasets/siouxfalls/`
- Legacy audit assets retained in place:
  - `CTD_R/data/TransportationNetworks/`
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/anaheim/`
- Shared benchmark adaptation: reads canonical root edge and demand tables directly for `siouxfalls_shared_v1`, with maintained shared sigma values taken from canonical `cost_std/cost_var`, and now aggregates the merged `shared_train_10 + shared_eval_10` `20`-OD surface on the maintained batch path
- Main assets:
  - `SiouxFalls/SiouxFalls_net.tntp`
  - `SiouxFalls/SiouxFalls_trips.tntp`

## FMA_R

- Maintained runtime data root: `data/datasets/siouxfalls/`
- Legacy audit assets retained in place:
  - `FMA_R/Networks/`
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/anaheim/`
- Shared benchmark adaptation: uses the canonical root edge table for RFMA reproduction on `siouxfalls_shared_v1` and now materializes the merged `shared_train_10 + shared_eval_10` `20`-OD surface on the maintained batch path

## GP3_R

- Canonical data roots:
  - `data/datasets/siouxfalls/`
  - `data/datasets/chengdu/`
  - `GP3/` public source assets
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/anaheim/`
  - `data/datasets/chengdu/`
- Shared benchmark adaptation:
  - `siouxfalls_shared_v1` now reads repository-level canonical `data/datasets/siouxfalls/edges.csv` plus repository-level shared ODs in `data/datasets/siouxfalls/odlists.yaml`, using the maintained merged `shared_train_10 + shared_eval_10` `20`-OD surface on the GP3 batch path
  - maintained shared public rows keep `task_family = Mean-Std`, `empirical_mean_std_objective` as the primary metric, and `max_relative_gap` as the planning-gap companion field
  - maintained public Chengdu scenarios now prefer `data/datasets/chengdu/<scenario>/edges.csv` and use `GP3/chengdu_mapA.mat` only for structure-alignment validation on the approximate public path

## SEGAC_R

- Canonical data roots:
  - `data/datasets/siouxfalls/`
  - `SEGAC_R/origin_maps/` as a legacy reference
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/anaheim/`
- Shared benchmark adaptation: uses the canonical root edge table aligned to repository OD and seed definitions for `siouxfalls_shared_v1`

## GP4_R

- Canonical data roots:
  - `GP4/` upstream reference code snapshot
  - `data/datasets/siouxfalls/edges.csv`
  - `data/datasets/siouxfalls/odlists.yaml`
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/chengdu/`
  - `data/datasets/anaheim/`
- Shared benchmark adaptation: reads the canonical root edge table directly for `siouxfalls_shared_v1` and keeps `canonical_edge_var` as the only maintained formal variance path

## GE_DDRL_R

- Canonical data roots:
  - `data/datasets/siouxfalls/edges.csv` as the default verified runtime input
  - `GE_DDRL/` upstream reference code snapshot
- Repository-level canonical target:
  - `data/datasets/siouxfalls/`
  - `data/datasets/chengdu/`
  - `data/datasets/anaheim/`
- Used by:
  - `GE_DDRL_R/configs/scenarios/*.yaml`
  - `GE_DDRL_R/src/ge_ddrl_r/eval/io.py`
- Shared benchmark adaptation:
  - `siouxfalls_shared_v1` is adapted directly through the canonical root edge table `data/datasets/siouxfalls/edges.csv`, with maintained `cost_std/cost_var` consumed from that table on the `training_core` formal path and the maintained `shared_train_10 / shared_eval_10` contract
  - `anaheim_shared_50x50_v1` now keeps one GE-specific grouped single-destination split contract derived from the current `100`-OD source pool through `ge_ddrl_anaheim_dest{30,38,18,29}_{train,eval}_*` refs
  - maintained batch outputs now keep separate train-side and eval-side after-load evaluation summaries before unified aggregation
- Notes:
  - `GE_DDRL/` is read-only audit/reference code, not a formal runtime entrypoint.
  - `GE_DDRL_R` formal runs and outputs should stay inside its own `scripts/` and `artifacts/`.

## Current Chengdu Readiness Audit

- `DDP_R`: ready and already switched; current root Chengdu data fully satisfies its maintained public path.
- `GP3_R`: ready and already switched; current root Chengdu data fully satisfies its maintained public path, while `chengdu_mapA.mat` remains a structure-alignment reference only.
- `SEGAC_R`: data-ready; current missing work is runner and scenario admission, not missing edge columns.
- `FMA_R`: data-ready; current missing work is runner and scenario admission, not missing edge columns.
- `GP4_R`: data-ready; current missing work is removal of Sioux-only runtime guards, not missing edge columns.
- `GE_DDRL_R`: data-ready; current missing work is removal of Sioux-only dataset-mode guards, not missing edge columns.
- `CTD_R`: now public-path ready through `weekday_peak/edges.csv + demand.csv + odlists.yaml`, with the current boundary kept explicit as sparse demand plus a surrogate reference rather than full paper-equivalent Chengdu demand parity.
- `SEGAC_R`: ready on the current public weekday-peak single-slot path.
- `FMA_R`: ready on the current public weekday-peak single-slot path, with a public surrogate baseline note.
- `GP4_R`: ready on the current public weekday-peak single-slot path.
- `GE_DDRL_R`: ready on the current public weekday-peak single-slot path.
