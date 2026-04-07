# GE_DDRL_R Configs

Run configs follow layered precedence:

`scenario < preset < run`

- `scenarios/`: data and task boundary (map name, OD, dataset path)
- `presets/`: algorithm/training defaults (seed, episodes, rsp parameter)
- `runs/`: execution mode and output paths

Current default runner assumptions:

- default `dataset_mode` is `root_siouxfalls_canonical_edges`
- default `network_path` is `data/datasets/siouxfalls/edges.csv`
- `rsp_type` must be `LET`
- `origin` can be null; runner will sample a reachable origin with seed control
- default preset uses `policy_backend=training_core`
- default preset uses `embedding_backend=upstream_path2vec`; `gensim` must be installed
- default preset keeps only the core training parameters needed for the verified `SiouxFalls` smoke path
- canonical root edges reuse the upstream-style deterministic fixed-kappa sigma surrogate at load time
- `num_quantiles` controls quantile approximation points for the default training core (must be > 1)
- legacy `policy_backend` values remain available: `shortest_path_surrogate`, `env_loop_shell`, `upstream_fqf_shell`, `upstream_fqf_train_shell`
- legacy `embedding_backend` values remain available for shell backends
- `fqf_num_quantiles` controls quantile approximation points for `upstream_fqf_shell` (must be > 1)
- `fqf_scorer_backend` controls quantile scorer implementation for `upstream_fqf_shell` (`numpy_shell` or `torch_shell`)
- `fqf_scorer_checkpoint_mode` controls scorer checkpoint behavior (`off/load/save/load_or_save`), optional `fqf_scorer_checkpoint_path` provides file path
- `train_episodes` controls the default training-core loop length and is also reused by the legacy training shell
- legacy `dataset_mode = ge_ddrl_upstream_xlsx` remains available for audit-only compatibility with the upstream Sioux `.xlsx`
