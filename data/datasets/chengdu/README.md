# Chengdu Dataset Family

This directory is the canonical repository-level dataset for the `Chengdu` benchmark family.

Current status:

- `edges_topology.csv` keeps the shared public Chengdu topology with stable `edge_id`, `from`, `to`, and `length`.
- `edges_weekday_offpeak.csv`, `edges_weekday_peak.csv`, `edges_weekend_offpeak.csv`, and `edges_weekend_peak.csv` keep the four maintained public scenario edge tables.
- Canonical scenario edge tables now precompute `cost_mean`, `cost_var`, and `cost_std` directly in the data layer. Runtime projects should read those fields and should not regenerate variance from `sigma`.
- `capacity = 0.0` is a single explicit placeholder meaning that public Chengdu capacity is not yet maintained at the repository root.
- `free_flow_time` currently mirrors each scenario's public `cost_mean` because no separate maintained Chengdu free-flow source exists yet.

Current canonical summary:

- node count: `1902`
- directed edge count: `5943`
- canonical OD pairs: `30`
- maintained OD lists: `shared_smoke`, `shared_eval`
- maintained public scenarios: `weekday_offpeak`, `weekday_peak`, `weekend_offpeak`, `weekend_peak`

Current usage notes:

- `DDP_R` now reads the canonical Chengdu scenario edge tables directly from this directory.
- `GP3_R` now reads the canonical Chengdu scenario edge tables directly from this directory and keeps `GP3/chengdu_mapA.mat` only as a structure-alignment reference for the approximate public path.
- `CTD_R` remains blocked on a maintained Chengdu full-demand contract and should not treat this directory as a complete runtime surface yet.

Current migration sources:

- `DDP/experiment/Chengdu-weekday-offpeak.xlsx`
- `DDP/experiment/Chengdu-weekday-peak.xlsx`
- `DDP/experiment/Chengdu-weekend-offpeak.xlsx`
- `DDP/experiment/Chengdu-weekend-peak.xlsx`
- `DDP/experiment/Chengdu_OD_pair.xlsx`
- `GP3/chengdu_mapA.mat`
