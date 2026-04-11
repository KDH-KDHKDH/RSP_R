# Edge Table Schema

Canonical file pattern: `data/datasets/<dataset>/edges.csv` or `data/datasets/<dataset>/edges_<scenario>.csv`

Required columns:

- `edge_id`: stable repository-level edge identifier
- `from`: 1-based origin node id
- `to`: 1-based destination node id
- `length`: edge length in the source map contract
- `free_flow_time`: deterministic free-flow travel time when available
- `cost_mean`: canonical mean travel-time or edge cost used for repository comparison
- `cost_var`: canonical variance of travel-time or edge cost
- `cost_std`: canonical standard deviation of travel-time or edge cost
- `capacity`: edge capacity when available
- `traversal_probability`: edge traversal-success probability when required by the source algorithm

Rules:

- Always keep node ids 1-based in the canonical CSV.
- Always keep one row per directed edge.
- Always derive `cost_std = sqrt(cost_var)` unless a source contract requires a different explicit value.
- Always keep unavailable fields explicit in metadata rather than silently dropping columns.
- Always document whether a dataset family uses one shared edge table or multiple scenario edge tables in `meta.yaml`.
