# CTD_R Configs

## Comparison Runs

- [`scenarios/sioux_falls_compare_1_24.json`](/F:/project/RSPPaperReplication/CTD_R/configs/scenarios/sioux_falls_compare_1_24.json)
- [`presets/sioux_compare_medium.json`](/F:/project/RSPPaperReplication/CTD_R/configs/presets/sioux_compare_medium.json)
- [`runs/sioux_compare_1_24.json`](/F:/project/RSPPaperReplication/CTD_R/configs/runs/sioux_compare_1_24.json)

- `sioux_compare_medium.json` now also enables `comparison_eval`.
- `comparison_eval` is reserved for post-train comparison-only evaluation and does not change the CTD training loop.
- `comparison_eval.time_budget` is derived from `LET mean cost * budget_alpha`.

- Always split config into `scenarios`, `presets`, and `runs`.
- Always merge config precedence as `scenario < preset < run`.
- Always keep `runs/` as the only directory passed to CLI scripts.
- Never keep new public configs in the flat legacy layout.

## Scenario Layer

- [`scenarios/toy_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/scenarios/toy_smoke.json)
- [`scenarios/small_graph_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/scenarios/small_graph_smoke.json)
- [`scenarios/sioux_falls_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/scenarios/sioux_falls_smoke.json)
- Public `Sioux Falls` scenarios now resolve `network_path` and `trips_path` to repository-root canonical CSV assets under `data/datasets/siouxfalls/`.

## Preset Layer

- [`presets/toy_default.json`](/F:/project/RSPPaperReplication/CTD_R/configs/presets/toy_default.json)
- [`presets/graph_default.json`](/F:/project/RSPPaperReplication/CTD_R/configs/presets/graph_default.json)
- [`presets/sioux_default.json`](/F:/project/RSPPaperReplication/CTD_R/configs/presets/sioux_default.json)

## Run Layer

- [`runs/toy_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/runs/toy_smoke.json)
- [`runs/small_graph_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/runs/small_graph_smoke.json)
- [`runs/sioux_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/runs/sioux_smoke.json)
- [`runs/sioux_zeta_scan_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/runs/sioux_zeta_scan_smoke.json)
- [`runs/sioux_lambda_variance_scan_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/runs/sioux_lambda_variance_scan_smoke.json)
- [`runs/template_matrix_smoke.json`](/F:/project/RSPPaperReplication/CTD_R/configs/runs/template_matrix_smoke.json)

## Legacy

- [`legacy/`](/F:/project/RSPPaperReplication/CTD_R/configs/legacy) keeps the old phase-based flat JSON files for audit only.
