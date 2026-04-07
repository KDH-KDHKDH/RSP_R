# GP4_R Configs

`GP4_R` uses layered configs:

- `scenarios/`: dataset and OD scope
- `presets/`: algorithm hyperparameters
- `runs/`: run mode, paths, and references

Merge precedence is:

`scenario < preset < run`

Never store machine-private absolute paths in configs.
