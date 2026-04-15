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
- The maintained canonical runtime surface is the flat dataset-family directory itself: formal consumers should normally only need `data/datasets/<family>/edges.csv`, or a scenario-flat directory such as `data/datasets/chengdu/weekday_peak/edges.csv`, plus `demand.csv` when maintained, `odlists.yaml`, and `meta.yaml`.
- `data/datasets/siouxfalls/edges.csv` is the only maintained random-edge table for the formal shared benchmark surface; maintained consumers should read `cost_mean`, `cost_var`, `cost_std`, and `traversal_probability` from that file instead of looking for sibling edge variants.
- `chengdu` is now a canonical-ready four-scenario family with one shared topology file, four maintained public scenario edge tables under `data/datasets/chengdu/`, and matching scenario-flat runtime directories such as `data/datasets/chengdu/weekday_peak/`.
- `chengdu` now precomputes `cost_mean`, `cost_var`, and `cost_std` in the data layer, and maintained runtime projects should read those fields directly instead of regenerating variance from source `sigma` values.
- `chengdu` now also keeps a maintained sparse public `demand.csv` for the current single-slot public path.
- `anaheim` is now a canonical-ready expansion family with one flat runtime surface `edges.csv + demand.csv + odlists.yaml + meta.yaml`.
- `anaheim` now keeps one maintained `50 + 50` OD contract at the root data layer; all seven top-level batch scenarios record `shared_train_50 -> shared_eval_50`, while different runners materialize that split contract as merged batch, repeated child-run aggregation, true split train/eval, or eval-side-only summarization.
- `CTD_R`, `SEGAC_R`, `FMA_R`, `GP4_R`, and `GE_DDRL_R` now prefer canonical `siouxfalls` root data for their public verified runtime paths.
- `CTD_R` maintained shared runs now read canonical `cost_std/cost_var` directly from `edges.csv`; `nu + seed` sigma generation is kept only for legacy TNTP-style inputs.
- All seven maintained `*_R` projects now have a public `Chengdu weekday_peak single_slot` path on the canonical root family.
- `GP3_R` still keeps the approximate public alignment note because it validates against `GP3/chengdu_mapA.mat`.
- `CTD_R` keeps a sparse-demand plus surrogate-reference note on the current public Chengdu path, and `FMA_R` keeps a public surrogate-baseline note.

Design rule:

- Always treat `data/` as one canonical semantic source per dataset family.
- Never require every project to consume exactly the same raw file format if the algorithm needs a thin derived view.
- Always document any derived runtime view in `data/registry/adapter_mapping.yaml`.
- Always keep the dataset-family runtime surface flat unless a second file is truly canonical rather than temporary.
- When a dataset family has multiple maintained scenarios, prefer adding scenario-flat directories that still mirror the same `edges.csv + demand.csv + odlists.yaml + meta.yaml` runtime shape.
- Always prefer canonical scenario edge tables over project-local source xlsx files when a maintained scenario family such as `chengdu` is already generated at the root.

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
