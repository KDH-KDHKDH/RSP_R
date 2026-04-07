# `odlists.yaml` Schema

Canonical file: `data/datasets/<dataset>/odlists.yaml`

Canonical shape:

```yaml
schema_version: odlists.v1
dataset: siouxfalls
od_lists:
  shared_smoke:
    - [1, 24]
    - [2, 23]
```

Rules:

- Always keep OD pairs as 1-based integer node ids.
- Always keep repository-level list names stable once they enter comparison.
- Always store multiple named OD lists in one file for the same dataset family.
- Never mix datasets inside one `odlists.yaml`.
