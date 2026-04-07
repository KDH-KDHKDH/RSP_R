# FMA_R Configs

`FMA_R` uses YAML for all formal configs:

- `scenarios/` stores only network and OD scenarios
- `presets/` stores only algorithm hyperparameters
- `runs/` stores only execution modes, output paths, and `scenario/preset` references

Current minimum examples:

- `scenarios/simple_smoke.yaml`
- `scenarios/sioux_compare_public.yaml`
- `presets/paper_like_smoke.yaml`
- `presets/fma_compare_public.yaml`
- `runs/simple_smoke.yaml`
- `runs/simple_batch_smoke.yaml`
- `runs/sioux_compare_public.yaml`
- `runs/sioux_compare_public_batch.yaml`
- `runs/sioux_compare_public_matrix.yaml`
- `scenarios/sioux_compare_public.yaml` now pins `network_csv_path = data/datasets/siouxfalls/edges.csv` for the migrated RFMA reproduction graph.
