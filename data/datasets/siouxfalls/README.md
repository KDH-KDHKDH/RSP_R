# SiouxFalls Dataset Family

This directory is the canonical repository-level dataset for the `SiouxFalls` benchmark family.

Current status:

- `edges.csv`, `odlists.yaml`, and `demand.csv` are populated from the public TNTP `SiouxFalls` network and trip files.
- Root canonical semantics currently use a deterministic baseline: `cost_mean = free_flow_time`, `cost_var = 0`, `cost_std = 0`, and `traversal_probability = 1`.
- Runtime projects may still read project-local source assets until each adapter switches to the root `data/` layer.

Current canonical summary:

- node count: `24`
- directed edge count: `76`
- non-zero OD rows: `528`
- total OD flow: `360600.0`
- canonical OD lists: `shared_smoke`, `learning_single_od`, `fma_public`

Current migration sources:

- `CTD_R/data/TransportationNetworks/SiouxFalls/`
- `GP3/`
- `SEGAC_R/maps/SiouxFalls_network.csv`
- `FMA_R/Networks/SiouxFalls/`
- `GP4_R/data/sioux_network.csv`
- `GE_DDRL/Maps/SiouxFalls/`
