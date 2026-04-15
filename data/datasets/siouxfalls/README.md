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
- canonical OD lists: `shared_smoke`, `shared_train_10`, `shared_eval_10`

Current teaching-default sample:

- `shared_smoke` is retained for smoke validation only.
- `shared_train_10` and `shared_eval_10` now define the only maintained formal Sioux OD contract.
- The formal contract remains as all-to-one on destination `22`.
- All seven top-level maintained batch scenarios now record `shared_train_10 -> shared_eval_10`.
- Different runners materialize that split contract differently:
  - `DDP_R / GP3_R`: merged `20`-OD batch surface
  - `CTD_R`: repeated single-OD child runs over the same split surface
  - `SEGAC_R / GE_DDRL_R`: split train/eval directly
  - `FMA_R / GP4_R`: public batch summaries still materialize the eval-side `10` ODs only
- The current shared-default evaluation budget is `LET mean cost * 1.05`.

Current migration sources:

- `CTD_R/data/TransportationNetworks/SiouxFalls/`
- `GP3/`
- `SEGAC_R/maps/SiouxFalls_network.csv`
- `FMA_R/Networks/SiouxFalls/`
- `GE_DDRL/Maps/SiouxFalls/`
