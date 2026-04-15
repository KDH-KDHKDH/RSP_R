# Anaheim Dataset Family

This directory is the canonical repository-level target for the `Anaheim` benchmark family.

Current status:

- `edges.csv`, `odlists.yaml`, and `demand.csv` now form one flat canonical runtime surface.
- `Anaheim` is currently an expansion-tier benchmark family.
- Runtime projects should now prefer the root canonical files in this directory for maintained smoke paths.

Canonical runtime files:

- `edges.csv`
- `demand.csv`
- `odlists.yaml`
- `meta.yaml`

Current canonical semantics:

- Topology, length, capacity, free-flow time, and public demand come from the public TNTP Anaheim assets.
- `cost_mean` is aligned to the public Anaheim cost surface shared by `DDP`, `FMA`, and `GE_DDRL`.
- `cost_std`, `cost_var`, and `traversal_probability` are derived from the maintained DDP public edge sheet `Anaheim-kappa=0.1-P=0.5.xlsx`.
- `odlists.yaml` now keeps one deterministic smoke OD, one `shared_train_50`, one `shared_eval_50`, and one `all_positive` full-demand list.
- The maintained Anaheim formal contract is now `50 + 50` with near-all-to-one grouping rather than the older `18 + 19` all-to-one split.
- `shared_train_50` is primarily centered on destination `30` and then spills into destination `38`.
- `shared_eval_50` is primarily centered on destination `18` and then spills into destination `29`.
- All seven top-level maintained batch scenarios now record `shared_train_50 -> shared_eval_50`.
- Different runners materialize that split contract differently:
  - `DDP_R / GP3_R`: merged `100`-OD batch surface
  - `CTD_R`: repeated single-OD child runs over the same split surface
  - `SEGAC_R / GE_DDRL_R`: split train/eval directly
  - `FMA_R / GP4_R`: public batch summaries still materialize the eval-side `50` ODs only

Current migration sources:

- `CTD_R/data/TransportationNetworks/Anaheim/`
- `DDP/experiment/Anaheim-*.xlsx`
- `SEGAC_R/maps/Anaheim_network.csv`
- `FMA_R/Networks/Anaheim/Anaheim_network.csv`
- `GE_DDRL/Maps/Anaheim/Anaheim_network.xlsx`
