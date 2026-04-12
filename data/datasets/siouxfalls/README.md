# SiouxFalls Dataset Family

This directory is the canonical repository-level dataset for the `SiouxFalls` benchmark family.

Current status:

- `edges.csv`, `odlists.yaml`, and `demand.csv` are populated from the public TNTP `SiouxFalls` network and trip files.
- Root canonical semantics now use the maintained stochastic baseline: `cost_mean = free_flow_time`, `cost_var > 0`, `cost_std > 0`, and `traversal_probability = 1`.
- The formal runtime surface is intentionally flat: formal consumers should read this directory directly and should not rely on temporary sibling edge variants.
- Runtime projects may still read project-local source assets until each adapter switches to the root `data/` layer.

Current canonical summary:

- node count: `24`
- directed edge count: `76`
- non-zero OD rows: `528`
- total OD flow: `360600.0`
- canonical OD lists: `shared_smoke`, `shared_eval`, `learning_single_od`, `fma_public`

Current teaching-default sample:

- `shared_smoke` is retained for smoke validation only.
- `shared_eval` is the current tuned shared-default train/eval list for the maintained seven-project comparison surface and now keeps five ODs: `1->24`, `2->13`, `6->20`, `8->16`, and `10->22`.
- `siouxfalls_shared_v1` now uses this tuned five-OD surface as the maintained comparison baseline.
- `CTD_R` now reads the first OD in `single` mode and aggregates the full shared-eval list in its maintained batch benchmark path.
- `SEGAC_R` reads the first OD in `single` mode and the full list in `multi` mode.
- `FMA_R` reads the first OD in `single` mode and summarizes the full shared-eval list in its maintained batch benchmark path.
- `GP4_R` reads the first OD in `single` mode and aggregates the full shared-eval list in its maintained batch benchmark path.
- The current shared-default evaluation budget is `LET mean cost * 1.05`.

Current migration sources:

- `CTD_R/data/TransportationNetworks/SiouxFalls/`
- `GP3/`
- `SEGAC_R/maps/SiouxFalls_network.csv`
- `FMA_R/Networks/SiouxFalls/`
- `GE_DDRL/Maps/SiouxFalls/`
