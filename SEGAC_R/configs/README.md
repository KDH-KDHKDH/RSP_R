# SEGAC_R Configs

`SEGAC_R` uses layered YAML for all formal entrypoints:

- `scenarios/` stores only datasets and OD scenarios
- `presets/` stores only training hyperparameters, device choices, and budget policy
- `runs/` stores only execution modes, output paths, and `scenario/preset` references

## Comparison Runs

- `scenarios/sioux_single_compare.yaml`
- `presets/segac_single_compare_medium.yaml`
- `presets/segac_single_compare_cpu_medium.yaml`
- `runs/sioux_single_compare.yaml`
- `runs/sioux_single_compare_cpu.yaml`

Current comparison contract:

- `sioux_single_compare.yaml` remains the best-effort hardware run
- `sioux_single_compare_cpu.yaml` is the fair-timing baseline
- Current public `SiouxFalls` scenarios keep `dataset.csv_name=sioux_network` for naming stability while resolving the runtime file through `dataset.csv_path=data/datasets/siouxfalls/edges.csv`.
- both must share the same scenario, budget contract, and training hyperparameters, and may differ only in device and output path

## Smoke Examples

- `scenarios/sioux_single_smoke.yaml`
- `presets/segac_single_smoke.yaml`
- `runs/sioux_single_smoke.yaml`
- `scenarios/sioux_batch_smoke.yaml`
- `presets/segac_batch_smoke.yaml`
- `runs/sioux_batch_smoke.yaml`
