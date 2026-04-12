# Chengdu Dataset Family

This directory is the canonical repository-level dataset for the `Chengdu` benchmark family.

Current status:

- `edges_topology.csv` keeps the shared public Chengdu topology with stable `edge_id`, `from`, `to`, and `length`.
- `edges_weekday_offpeak.csv`, `edges_weekday_peak.csv`, `edges_weekend_offpeak.csv`, and `edges_weekend_peak.csv` keep the four maintained public scenario edge tables.
- `weekday_offpeak/`, `weekday_peak/`, `weekend_offpeak/`, and `weekend_peak/` now also provide scenario-flat runtime directories with `edges.csv`, `demand.csv`, `odlists.yaml`, and `meta.yaml` so Chengdu can be consumed more like SiouxFalls.
- `demand.csv` keeps the current maintained sparse public demand contract for the shared Chengdu single-slot path.
- Canonical scenario edge tables now precompute `cost_mean`, `cost_var`, and `cost_std` directly in the data layer. Runtime projects should read those fields and should not regenerate variance from `sigma`.
- `capacity = 0.0` is a single explicit placeholder meaning that public Chengdu capacity is not yet maintained at the repository root.
- `free_flow_time` currently mirrors each scenario's public `cost_mean` because no separate maintained Chengdu free-flow source exists yet.

Current canonical summary:

- node count: `1902`
- directed edge count: `5943`
- canonical OD pairs: `30`
- maintained OD lists: `shared_smoke`, `shared_eval`
- maintained public scenarios: `weekday_offpeak`, `weekday_peak`, `weekend_offpeak`, `weekend_peak`
- maintained sparse public demand rows: `30`

Current usage notes:

- The preferred teaching-facing runtime surface is now `data/datasets/chengdu/<scenario>/edges.csv` plus sibling `demand.csv`, `odlists.yaml`, and `meta.yaml`.
- The root `edges_<scenario>.csv` files are retained as compatibility aliases for existing adapters and source audits.
- `DDP_R` now reads the canonical Chengdu scenario edge tables directly from this directory.
- `GP3_R` now reads the canonical Chengdu scenario edge tables directly from this directory and keeps `GP3/chengdu_mapA.mat` only as a structure-alignment reference for the approximate public path.
- `CTD_R` now uses `demand.csv` as the maintained sparse public demand contract for the single-slot Chengdu path and keeps `let_path_surrogate` explicit as its current public reference mode.
- `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now also consume this root dataset family on their maintained Chengdu weekday-peak single-slot public paths.

Current migration sources:

- `DDP/experiment/Chengdu-weekday-offpeak.xlsx`
- `DDP/experiment/Chengdu-weekday-peak.xlsx`
- `DDP/experiment/Chengdu-weekend-offpeak.xlsx`
- `DDP/experiment/Chengdu-weekend-peak.xlsx`
- `DDP/experiment/Chengdu_OD_pair.xlsx`
- `GP3/chengdu_mapA.mat`
