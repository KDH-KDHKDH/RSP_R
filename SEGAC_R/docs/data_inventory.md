# SEGAC_R Data Inventory

## Canonical Sources

- Primary dataset root: [`../maps`](/F:/project/RSPPaperReplication/SEGAC_R/maps)
- Legacy reference dataset root: [`../origin_maps`](/F:/project/RSPPaperReplication/SEGAC_R/origin_maps)

## Active Scenario Inputs

Current formal scenarios resolve `dataset.csv_name` through `maps/<csv_name>.csv`, for example:

- `sioux_network` -> `maps/sioux_network.csv`
- `Anaheim_network` -> `maps/Anaheim_network.csv`

These names are consumed by [`utils/runtime.py`](/F:/project/RSPPaperReplication/SEGAC_R/utils/runtime.py) and the template entrypoints under `scripts/`.

## Format

- CSV map files consumed by the existing legacy environment and trainer stack
- OD pairs are declared inside YAML configs rather than in separate dataset files

## Notes

- `maps/` is the canonical dataset root for current formal configs.
- `origin_maps/` remains a legacy reference directory and should not be treated as the default source for new configs.
- `logs/` and `checkpoints/` are runtime artifacts, not data directories.
