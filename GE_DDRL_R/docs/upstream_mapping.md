# GE_DDRL_R Upstream Mapping

## Upstream Pin

- Repository: `https://github.com/YoZo-X/GE-DDRL`
- Local snapshot: `RSPPaperReplication/GE_DDRL`
- Commit: `c3812692bf1535a12307fe53a1972c9dbdbeb711`

## File Mapping

| Upstream File | Planned GE_DDRL_R Module | Notes |
| --- | --- | --- |
| `GE_DDRL/main.py` | `scripts/run_single.py`, `src/ge_ddrl_r/app/runner.py` | upstream script-style entry; GE_DDRL_R uses layered configs |
| `GE_DDRL/Env.py` | `src/ge_ddrl_r/eval/io.py`, `src/ge_ddrl_r/algo/env.py` | default path maps network loading, LET pruning, reset/step semantics, and positive-cost Gaussian resampling into shorter template modules |
| `GE_DDRL/GE.py` | `src/ge_ddrl_r/algo/embedding.py`, `src/ge_ddrl_r/algo/upstream_ge.py` | default path uses a short `Path2Vec` wrapper for the verified Sioux smoke chain; legacy helper modules remain for migration work |
| `GE_DDRL/FQF.py` | `src/ge_ddrl_r/algo/fqf_models.py`, `src/ge_ddrl_r/algo/agent.py`, `src/ge_ddrl_r/algo/upstream_fqf.py` | default path maps the training core into shorter model/agent modules; legacy shell modules remain opt-in |
| `GE_DDRL/main.py` training body | `src/ge_ddrl_r/algo/training_core.py` | default path reconstructs environment -> embedding -> agent training -> final rollout -> reliability evaluation |
| `GE_DDRL/func_new.py` | `src/ge_ddrl_r/eval/io.py` | default path now reads repository-level canonical Sioux CSV for topology and mean costs while keeping the upstream xlsx parser as an audit-only compatibility path; current surrogate keeps a fixed-kappa deterministic sigma field independent of `rsp_parameter` |

## Intended Divergence

- Keep configs in `scenario < preset < run` three-layer contract.
- Keep the default preset intentionally small and readable.
- Keep logs and outputs in `artifacts/` hierarchy.
- Keep formal result schema stable for repository-level comparison.
- Keep upstream `GE_DDRL/` as read-only and avoid runtime side effects on it.
- Default path prioritizes upstream training-core alignment on `SiouxFalls` while using the repository-level canonical root CSV as the verified runtime input, not full multi-network parity.
- Keep legacy surrogate and shell backends as explicit migration/debugging paths rather than the default claim surface.
- Other upstream network entry names remain allowed but are currently unverified.
- Relative canonical and upstream asset paths should resolve against the repository root instead of the caller's current working directory.

## Audit Rules

- Always update this file when introducing new mapped modules.
- Always document behavior-level differences with reason.
- Never claim source-aligned implementation without commit pin + mapping evidence.
