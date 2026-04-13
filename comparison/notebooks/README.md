# Comparison Notebooks

`comparison/notebooks/` stores read-only notebook views for debugging and result inspection.

Current maintained entry:

- `comparison_dashboard.ipynb`

This notebook:

- scans top-level project-side `benchmark_report.json` files under `*_R/artifacts/official/benchmarks/`
- uses filesystem modification times as the current "latest artifact time" proxy because project reports do not yet expose a unified `generated_at` field
- reads existing `comparison/outputs/*.json` track artifacts when they are present
- never executes project runners

Recommended launch command from the repository root:

```bash
uv run python -m jupyter lab comparison/notebooks/comparison_dashboard.ipynb
```

The notebook relies on [`comparison/catalog.py`](../catalog.py) for all scanning and table-building logic so the debug surface stays testable outside Jupyter.
