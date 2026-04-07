# FMA_R Data Inventory

## Canonical Source

- Primary data root: [`../Networks`](/F:/project/RSPPaperReplication/FMA_R/Networks)
- Baseline comparison code root: [`../../FMA`](/F:/project/RSPPaperReplication/FMA)

## Active Scenario Inputs

Current formal single-run config uses:

- `map_name: Simple`
- `origin: 1`
- `destination: 6`

These settings are resolved against `Networks/<map_name>/`.

## Format

- Network CSV files such as `Simple_network.csv` or `SiouxFalls_network.csv`
- Variance vectors or matrices stored under the same map directory, for example `variance.npy`

## Notes

- `Networks/` is the canonical dataset location for both `src/fma_r/` and the preserved legacy compare wrapper in `legacy/`.
- `legacy/` keeps the old RFMA prototype code; it is not a separate dataset root.
- `outputs/` stores historical text reports only.
