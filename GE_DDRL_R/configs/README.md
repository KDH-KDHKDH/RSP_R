# GE_DDRL_R Configs

Run configs follow layered precedence:

`scenario < preset < run`

- `scenarios/`: data and task boundary
- `presets/`: training defaults
- `runs/`: execution mode and output paths

Current maintained assumptions:

- `dataset_mode` must be `root_siouxfalls_canonical_edges`
- `network_path` must point to `data/datasets/siouxfalls/edges.csv`
- `rsp_type` must be `LET`
- `training_core` is the only maintained formal backend
- `embedding_backend` is fixed to `upstream_path2vec`
- maintained single and batch configs resolve OD pairs from repository-root `data/datasets/siouxfalls/odlists.yaml`
- canonical root edges must provide `cost_mean`, `cost_std`, and `cost_var`
- `num_quantiles` controls quantile approximation points for the maintained training core and must be greater than `1`
- unsupported legacy backend requests must fail loudly

