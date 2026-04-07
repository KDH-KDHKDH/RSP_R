# GE_DDRL_R Configs

Run configs follow layered precedence:

`scenario < preset < run`

- `scenarios/`: data and task boundary (map name, OD, dataset path)
- `presets/`: algorithm/training defaults (seed, episodes, rsp parameter)
- `runs/`: execution mode and output paths

Current default runner assumptions:

- `dataset_mode` must be `ge_ddrl_upstream_xlsx`
- `network_path` must be an upstream `.xlsx` map file
- `rsp_type` must be `LET`
- `origin` can be null; runner will sample a reachable origin with seed control
- default preset uses `policy_backend=training_core`
- default preset uses `embedding_backend=upstream_path2vec`; `gensim` and `openpyxl` must be installed
- default preset keeps only the core training parameters needed for the verified `SiouxFalls` smoke path
- `num_quantiles` controls quantile approximation points for the default training core (must be > 1)
- legacy `policy_backend` values remain available: `shortest_path_surrogate`, `env_loop_shell`, `upstream_fqf_shell`, `upstream_fqf_train_shell`
- legacy `embedding_backend` values remain available for shell backends
- `fqf_num_quantiles` controls quantile approximation points for `upstream_fqf_shell` (must be > 1)
- `fqf_scorer_backend` controls quantile scorer implementation for `upstream_fqf_shell` (`numpy_shell` or `torch_shell`)
- `fqf_scorer_checkpoint_mode` controls scorer checkpoint behavior (`off/load/save/load_or_save`), optional `fqf_scorer_checkpoint_path` provides file path
- `train_episodes` controls the default training-core loop length and is also reused by the legacy training shell
