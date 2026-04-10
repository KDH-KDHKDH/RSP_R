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
- `siouxfalls` is now a populated canonical dataset family with real `edges.csv`, `odlists.yaml`, `demand.csv`, and metadata generated from the public TNTP source files.
- The maintained canonical runtime surface is the flat dataset-family directory itself: formal consumers should normally only need `data/datasets/<family>/edges.csv`, `demand.csv`, `odlists.yaml`, and `meta.yaml`.
- `data/datasets/siouxfalls/edges.csv` is the only maintained random-edge table for the formal shared benchmark surface; maintained consumers should read `cost_mean`, `cost_var`, `cost_std`, and `traversal_probability` from that file instead of looking for sibling edge variants.
- `chengdu` and `anaheim` remain scaffolded families in the current baseline.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now prefer canonical `siouxfalls` root data for their public verified runtime paths.
- `CTD_R` maintained shared runs now read canonical `cost_std/cost_var` directly from `edges.csv`; `nu + seed` sigma generation is kept only for legacy TNTP-style inputs.
- `DDP_R` and `GP3_R` still remain transitional on project-local or upstream-backed adapters while `chengdu` migration is pending.
- The next migration order is now to finish repository-level comparison consistency on canonical `siouxfalls`, then generate and migrate `chengdu`, and keep `anaheim` as the third maintained family after the first two are stable.

Design rule:

- Always treat `data/` as one canonical semantic source per dataset family.
- Never require every project to consume exactly the same raw file format if the algorithm needs a thin derived view.
- Always document any derived runtime view in `data/registry/adapter_mapping.yaml`.
- Always keep the dataset-family runtime surface flat unless a second file is truly canonical rather than temporary.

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
