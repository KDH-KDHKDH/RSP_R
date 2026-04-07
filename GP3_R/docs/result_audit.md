# GP3_R Result Audit

## Current Rating

- `Partial Reproduction`

## Reason

- Always the public Python `GP3` path is implemented and auditable.
- Always `single / batch / matrix` public entrypoints now produce structured outputs and runtime logs.
- Always public `simple` and source-aligned `SiouxFalls` runs are supported.
- Always current Chengdu comparison runs are explicit approximate benchmarks:
  - `dataset_mode = chengdu_stub_from_ddp_xlsx`
  - `covariance_mode = diagonal_from_sigma`
  - `evaluation_contract = single_stage_solve_only`
  - `time_contract = offline_equals_total`
- Never treat the current Chengdu chain as the original paper's private full-covariance setting.

## Comparison Readiness

Current routing-track readiness is now limited but auditable:

- `competitive_ratio` is reported as the public routing metric.
- `offline_time_s` is the solve time.
- `online_time_s` is intentionally empty.
- `total_time_s` equals `offline_time_s`.
- Comparison rows now carry `dataset_mode`, `covariance_mode`, `evaluation_contract`, and `time_contract` so the approximation and timing boundary is explicit instead of being hidden inside the scenario name.

## Next Gate

- Run a stronger source-alignment audit for public benchmark instances.
- Decide whether to keep routing-track time comparison as solve-only, or add a shared post-solve evaluation stage later.
- Audit whether Chengdu can move from diagonal approximation to a better covariance contract without breaking reproducibility.
