# `demand.csv` Schema

Canonical file: `data/datasets/<dataset>/demand.csv`

Required columns:

- `origin`
- `destination`
- `demand`

Rules:

- Always keep node ids 1-based.
- Always store one row per OD pair with non-zero demand.
- Always treat `demand.csv` as optional and dataset-specific.
- Never require `demand.csv` for algorithms that only consume OD lists.
