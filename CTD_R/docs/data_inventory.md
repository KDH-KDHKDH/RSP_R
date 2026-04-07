# CTD_R Data Inventory

## Canonical Source

- Primary runtime data root: [`../data/datasets/siouxfalls`](/F:/project/RSPPaperReplication/data/datasets/siouxfalls)
- Legacy audit data root: [`../data/TransportationNetworks`](/F:/project/RSPPaperReplication/CTD_R/data/TransportationNetworks)

## Active Scenario Inputs

- [`../../data/datasets/siouxfalls/edges.csv`](/F:/project/RSPPaperReplication/data/datasets/siouxfalls/edges.csv)
- [`../../data/datasets/siouxfalls/demand.csv`](/F:/project/RSPPaperReplication/data/datasets/siouxfalls/demand.csv)

These files are referenced by [`configs/scenarios/sioux_falls_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/scenarios/sioux_falls_smoke.json).

## Format

- Runtime network file: canonical edge CSV
- Runtime demand file: canonical OD demand CSV
- Legacy audit files remain available in TNTP format for traceability and extension work

## Notes

- `CTD_R` now consumes the tracked root `siouxfalls` dataset for public runtime entrypoints.
- `CTD_R/data/TransportationNetworks/` remains an audit asset, not the default runtime source.
- `configs/legacy/` and `docs/legacy/` are audit assets only; they do not define new data roots.
- `outputs/` is a legacy result directory, not a dataset directory.
