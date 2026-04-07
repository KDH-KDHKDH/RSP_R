# FMA_R Data Inventory

## Canonical Source

- Primary reproduction runtime source for public `SiouxFalls`: [`../../data/datasets/siouxfalls/edges.csv`](/F:/project/RSPPaperReplication/data/datasets/siouxfalls/edges.csv)
- Project-local data root: [`../Networks`](/F:/project/RSPPaperReplication/FMA_R/Networks)
- Baseline comparison code root: [`../../FMA`](/F:/project/RSPPaperReplication/FMA)

## Active Scenario Inputs

Current formal single-run config uses:

- `map_name: Simple`
- `origin: 1`
- `destination: 6`

Current `SiouxFalls` public compare scenarios resolve the migrated RFMA reproduction graph through `network_csv_path = data/datasets/siouxfalls/edges.csv`.
Other scenarios continue to resolve against `Networks/<map_name>/`.

## Format

- Network CSV files such as `Simple_network.csv` or `SiouxFalls_network.csv`
- Variance vectors or matrices stored under the same map directory, for example `variance.npy`

## Notes

- Root `data/datasets/siouxfalls/edges.csv` is the canonical public runtime source for the migrated `SiouxFalls` RFMA reproduction path.
- `Networks/` remains the project-local source for non-migrated scenarios and helper assets.
- `legacy/` keeps the old RFMA prototype code; it is not a separate dataset root.
- `outputs/` stores historical text reports only.
