# GP4_R Upstream Mapping

## Upstream Pin

- Repository: `https://github.com/chengao982/GP4.git`
- Local snapshot: `RSPPaperReplication/GP4`
- Commit: `cf7126dbf439f2eda05ac3808f546936d49676d7`

## File Mapping

| Upstream File | Planned GP4_R Module | Notes |
| --- | --- | --- |
| `GP4/main.py` | `scripts/run_single.py`, `src/gp4_r/app/runner.py` | upstream is script-style experiment entry; GP4_R will use layered configs |
| `GP4/GP4.py` | `src/gp4_r/algo/gp4.py` | core GP4 / Log-GP4 / Bi-GP4 logic |
| `GP4/benchmark.py` | `src/gp4_r/algo/benchmarks.py` | baseline wrappers (phase3+) |
| `GP4/evaluation.py` | `src/gp4_r/eval/metrics.py` | on-time-arrival probability and policy metrics |
| `GP4/func.py` | `src/gp4_r/eval/io.py`, `src/gp4_r/eval/network.py` | split helper functions by responsibility |

## Intended Divergence

- Keep configs in `scenario < preset < run` three-layer contract.
- Keep logs and outputs in `artifacts/` hierarchy.
- Keep formal result schema stable for repository-level comparison.
- Keep upstream `GP4/` as read-only and avoid runtime side effects on it.
- Phase1 currently approximates upstream Eq. (6) by:
  - proactive Gaussian sampling on candidate first edge
  - expected remaining-time estimation
  - expected-backbone value from shortest-path Gaussian approximation
  This is an intentional temporary simplification before full posterior-update parity.
- Sioux variance boundary:
  - topology + mean (default): `data/datasets/siouxfalls/edges.csv`
  - variance input (default): `variance_source = canonical_edge_var` from tracked `cost_var`
  - optional surrogate: `GP4_R/data/sioux_network.csv` `Var` column (`variance_source = segac_csv_var`)
  - fallback: `variance_source = tntp_surrogate` with `var = 0.1 * mean`
  - this keeps the default benchmark runnable from tracked repository assets while preserving the surrogate variance path for audit-only comparisons.
- PLM contract boundary:
  - `run_plm_surrogate_backbone` is an interface-compatible surrogate for phase1/phase1.5
  - naming keeps this explicit to avoid over-claiming upstream parity.

## Audit Rules

- Always update this file when introducing new mapped modules.
- Always document behavior-level differences with reason.
- Never claim source-aligned implementation without commit pin + mapping evidence.
