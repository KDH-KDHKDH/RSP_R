# Frontend Result Explorer

`frontend/` is the repository-root static result explorer for maintained official benchmark outputs.

It is intentionally separate from `comparison/`:

- `comparison/` remains the repository's read-only aggregation and notebook workspace.
- `frontend/` turns official per-project results into one simple browser UI with map selection, OD selection, algorithm selection, path display, and performance cards.

## Layout

```text
frontend/
  config/
    maps/
    layouts/
  scripts/
  src/
    rsp_frontend/
  tests/
  web/
    index.html
    app.css
    app.js
    data/
```

## Current Boundary

- The explorer is read-only over checked-in official results under `*_R/artifacts/official/benchmarks/`.
- The explorer does not launch child project runners.
- The current maintained maps are driven by config files under `frontend/config/maps/`.
- Each map config selects one benchmark surface plus one or more OD references that will be exposed to the UI.
- Every exposed OD must resolve one path per maintained algorithm, either from official result fields or from a documented deterministic path adapter.

## Commands

Build the static bundle:

```bash
uv run python frontend/scripts/build_frontend_bundle.py
```

Serve the static UI locally:

```bash
uv run python frontend/scripts/serve.py
```

Default local URL:

- `http://127.0.0.1:8765`

## Map Config Contract

Each file under `frontend/config/maps/` must provide:

- `enabled`
- `sort_order`
- `map_id`
- `label`
- `benchmark_name`
- `run_name`
- `network_path`
- `odlists_path`
- `exposed_ods_ref` or `exposed_ods_refs`
- `projects`
- `layout`

Current supported layout modes:

- `auto_seeded`
- `manual`

`auto_seeded` computes one deterministic 2D layout from the official graph.

`manual` reads explicit node positions from `frontend/config/layouts/*.json`.

## Notes

- `DDP_R` paths are rebuilt as deterministic nominal policy traces from the official benchmark configuration.
- `SEGAC_R` paths are rebuilt as deterministic argmax traces from official child checkpoints with mean-edge-cost transitions.
- The current maintained public surfaces are:
  - `SiouxFalls`: `shared_train_10 + shared_eval_10` = `20` ODs
  - `Anaheim`: the current largest GE-aligned destination cluster `dest30` = `19 + 18 = 37` ODs
- The result cards now focus on shared public comparison fields only:
  - the primary metric
  - unified timing fields such as `offline_time_s`, `decision_time_s`, and `total_time_s`
