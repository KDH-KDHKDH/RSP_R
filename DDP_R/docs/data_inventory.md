# DDP_R Data Inventory

## Canonical Source

- Primary data root: [`../DDP/experiment`](/F:/project/RSPPaperReplication/DDP/experiment)
- Current project does not keep a duplicated local dataset directory.

## Active Scenario Inputs

- `Chengdu-weekday-offpeak.xlsx`
- `Chengdu-weekday-peak.xlsx`
- `Chengdu-weekend-offpeak.xlsx`
- `Chengdu-weekend-peak.xlsx`
- `Chengdu_OD_pair.xlsx`
- `CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_net.tntp`
- `comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`

These files are referenced by `configs/scenarios/*.yaml`.

## Format

- Network files: `.xlsx` edge tables with mean cost, `Sigma`, and traversal probability columns
- OD file: `.xlsx` origin-destination table used by batch and matrix runs
- Shared benchmark adapter also accepts `.tntp` network files and repository-level `.yaml` OD lists

## Notes

- Current Chengdu runs align to the paper's mild case `P = 0.7`.
- Shared `SiouxFalls` runs align to the repository benchmark name `siouxfalls_shared_v1` and expose `dataset_mode = siouxfalls_shared_tntp_adapter`.
- `outputs/` contains historical result snapshots only and is not a dataset root.
- If future cleanup moves `DDP/experiment/`, update every `configs/scenarios/*.yaml` consumer in both `DDP_R` and `GP3_R`.
