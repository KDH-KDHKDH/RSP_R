# GP4_R Plan

## Current Status

- Maintained formal path uses shared-dataset `SiouxFalls` configs only.
- Single, batch, and matrix entrypoints are in place.
- Project-side benchmark reports are written under `artifacts/official/benchmarks/`.
- The maintained shared comparison role is now `sioux_shared_benchmark_batch`, which summarizes repeated Gaussian GP4 rollouts over the shared `shared_eval` OD set into one public batch row.
- Current priority is framework compliance on the shared benchmark surface, not metric tuning.
- The maintained default preset now carries `zeta: 1.05`, `sampling_count: 16`, `backbone_sample_count: 2`, `evaluation_samples: 32`, and `max_rollout_steps: 64`.
- `GP4_R` still has no training loop; `evaluation_samples` is kept as the repeated evaluation count for the online rollout path.
- `backbone_sample_count` is the current lightweight formal mapping of the upstream backbone sample layer `S`.
- The maintained shared batch snapshot is now published with `empirical_sota_at_T` as the public primary metric, and the current public child traces still remain close to shortest-path behavior.

## Goal

- Keep `GP4_R` as the Gaussian proactive-routing sample on the shared `SiouxFalls` benchmark.
- Keep the runtime strict about canonical root data and `canonical_edge_var` as the only maintained formal variance path.
- Keep comparison integration read-only and benchmark-report driven.

## Next Steps

- Continue trimming obsolete local configs, docs, and compatibility references when they fall out of the maintained path.
- Keep only the integration tests needed for single, batch, and matrix formal entrypoints, plus one fail-loud boundary for non-canonical variance requests.
- Keep documentation aligned with the shared root dataset and the simplified formal contract.
- Keep the current improvement strategy simple: preserve the stable formal path first, then revisit GP4 scoring logic only if future work needs path choices that visibly diverge from shortest path under the same public budget contract.
