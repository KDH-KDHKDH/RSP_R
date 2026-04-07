# Data Schemas

Use this directory to define the canonical repository-level data contracts.

Current schemas:

- `edges_schema.md`
- `odlists_schema.md`
- `demand_schema.md`

Rules:

- Always add columns to the schema before using them in adapters.
- Always update `data/registry/datasets.yaml` and `data/registry/adapter_mapping.yaml` together with schema changes.
- Never change field semantics silently.
