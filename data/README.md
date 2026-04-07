# Unified Data Layer

`data/` is the repository-level canonical data registry for shared benchmark families.

Current scope:

- Always keep the canonical dataset families under `data/datasets/`.
- Always register dataset metadata under `data/registry/`.
- Always keep schema definitions under `data/schemas/`.
- Always treat `data/` as the long-term shared source for repository-level benchmark migration.
- Never bypass `data/` when adding a new formal benchmark family.

Current dataset families:

- `siouxfalls`
- `chengdu`
- `anaheim`

Current migration boundary:

- `data/` is the canonical target layer.
- Existing `*_R` runtime entrypoints may still read project-local source assets until migration completes.
- New adapter work must point back to `data/registry/datasets.yaml` and `data/registry/adapter_mapping.yaml`.
- Human-readable adapter summary lives in `data/ADAPTER_MAPPING.md`.

Current implementation snapshot:

- The canonical registry, adapter registry, schema docs, and dataset-family directories are implemented.
- `siouxfalls`, `chengdu`, and `anaheim` are all registered, but they are still scaffolded families in the current baseline rather than fully generated canonical datasets.
- Current runtime comparison still uses mixed source paths while the repository converges on one canonical semantic contract first.
- The next migration order is `siouxfalls` first, `chengdu` second, and `anaheim` as the third maintained family after the first two are stable.

Design rule:

- Always treat `data/` as one canonical semantic source per dataset family.
- Never require every project to consume exactly the same raw file format if the algorithm needs a thin derived view.
- Always document any derived runtime view in `data/registry/adapter_mapping.yaml`.

Directory layout:

```text
data/
  datasets/
    siouxfalls/
    chengdu/
    anaheim/
  registry/
    datasets.yaml
    adapter_mapping.yaml
  ADAPTER_MAPPING.md
  schemas/
    edges_schema.md
    odlists_schema.md
    demand_schema.md
```
