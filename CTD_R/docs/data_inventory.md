# CTD_R Data Inventory

## Canonical Source

- Primary data root: [`../data/TransportationNetworks`](/F:/project/RSPPaperReplication/CTD_R/data/TransportationNetworks)

## Active Scenario Inputs

- [`SiouxFalls/SiouxFalls_net.tntp`](/F:/project/RSPPaperReplication/CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_net.tntp)
- [`SiouxFalls/SiouxFalls_trips.tntp`](/F:/project/RSPPaperReplication/CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_trips.tntp)

These files are referenced by [`configs/scenarios/sioux_falls_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/scenarios/sioux_falls_smoke.json).

## Format

- Network file: TNTP network text format
- Trips file: TNTP OD demand text format
- Additional network folders remain as audit or extension assets for later experiments

## Notes

- `CTD_R` keeps third-party transportation-network metadata together with the data files.
- `configs/legacy/` and `docs/legacy/` are audit assets only; they do not define new data roots.
- `outputs/` is a legacy result directory, not a dataset directory.
