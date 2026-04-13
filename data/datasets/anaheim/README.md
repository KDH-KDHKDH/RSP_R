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
- `odlists.yaml` now keeps one deterministic smoke OD, one `shared_all_to_one_train_18`, one `shared_all_to_one_eval_19`, and one `all_positive` full-demand list.
- The maintained Anaheim formal destination is `30`.
- For generalization-capable methods, use `shared_all_to_one_train_18` for training and `shared_all_to_one_eval_19` for evaluation.
- For methods without destination generalization, use `shared_all_to_one_eval_19` for both training and evaluation.

Current migration sources:

- `CTD_R/data/TransportationNetworks/Anaheim/`
- `DDP/experiment/Anaheim-*.xlsx`
- `SEGAC_R/maps/Anaheim_network.csv`
- `FMA_R/Networks/Anaheim/Anaheim_network.csv`
- `GE_DDRL/Maps/Anaheim/Anaheim_network.xlsx`
