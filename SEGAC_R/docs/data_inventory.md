# SEGAC_R Data Inventory

## Canonical Sources

- Primary runtime dataset root: [`../data/datasets/siouxfalls`](/F:/project/RSPPaperReplication/data/datasets/siouxfalls)
- Project-local adapter root: [`../maps`](/F:/project/RSPPaperReplication/SEGAC_R/maps)
- Legacy reference dataset root: [`../origin_maps`](/F:/project/RSPPaperReplication/SEGAC_R/origin_maps)

## Active Scenario Inputs

Current formal `SiouxFalls` scenarios keep `dataset.csv_name=sioux_network` for stable naming, but resolve the active runtime file through `dataset.csv_path`, for example:

- `sioux_network` -> `data/datasets/siouxfalls/edges.csv`
- `Anaheim_network` -> `maps/Anaheim_network.csv`

These names are consumed by [`utils/runtime.py`](/F:/project/RSPPaperReplication/SEGAC_R/utils/runtime.py) and the template entrypoints under `scripts/`.

## Format

- Canonical root edge CSV consumed through the existing `MapInfo` loader compatibility layer
- OD pairs are declared inside YAML configs rather than in separate dataset files

## Notes

- Root `data/datasets/siouxfalls/` is the canonical public runtime source for current `SiouxFalls` configs.
- `maps/` remains an adapter and audit asset for project-local CSV exports and non-migrated scenarios.
- `origin_maps/` remains a legacy reference directory and should not be treated as the default source for new configs.
- `logs/` and `checkpoints/` are runtime artifacts, not data directories.
