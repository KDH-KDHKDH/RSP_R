# SEGAC_R Result Audit

## Current Status

- Project rating: `Partial Reproduction`
- Comparison-ready repair status: `In Progress`

## What Is Already Solid

- `single` and `batch` already have formal template entrypoints.
- Layered YAML config, structured logs, and structured single-run results are already in place.
- Device resolution and timing split are already exposed in formal single results.
- Public `SiouxFalls` entrypoints can now run from tracked root canonical edges without requiring project-local `maps/sioux_network.csv`.

## Current Comparison Gap

- The public compare run currently resolves to `cuda` when available, so its training time is not a fair default baseline against `CTD_R`.
- The result already exposes `budget_alpha`, but the budget derivation metadata still needs to be explicit enough for cross-project audit.

## Current Repair Direction

- Always keep the SE-GAC training algorithm unchanged.
- Always add a CPU-only compare baseline.
- Always write `budget_source`, `t_let`, and `budget` into the formal result contract.
- Always treat the CPU-only compare run as the default fair timing path for repository-level comparison.
- Always expose the active `SiouxFalls` data contract through `dataset_mode`, `evaluation_contract`, and `time_contract`.

## Rating Impact

- This repair does not change the paper-level rating.
- This repair improves repository-level comparison readiness.
- This repair is successful only when the fair timing baseline and the best-effort hardware run are clearly separated in config and documentation.
