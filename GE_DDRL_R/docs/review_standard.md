# GE_DDRL_R Review Standard

Use this checklist before claiming `GE_DDRL_R` is ready for upstream-aligned review.

## A. Scope and Claims

- Always separate `Implemented`, `Partially Implemented`, `Not Implemented`.
- Always record the upstream commit used for alignment.
- Always describe the verified network set explicitly.
- Never claim full-paper parity or benchmark parity by default.

## B. Upstream Mapping

- Always keep `upstream_mapping.md` current with module-level mapping.
- Always document intentional divergence from `GE_DDRL/` behavior.
- Never merge unknown behavior changes without an audit note.

## C. Entrypoints and Config

- Always keep `scenario < preset < run` precedence.
- Always keep `run_single.py`, `run_batch.py`, `run_matrix.py` runnable.
- Always keep `policy_backend=training_core` as the default formal smoke path.
- Always keep the default preset minimal and readable.
- Never hardcode machine-private paths.
- Always fail loud when OD constraints are invalid (`origin == destination`, unreachable origin).
- Always fail loud on unknown `policy_backend` values.
- Always fail loud when `num_quantiles <= 1` for the default training core.
- Always fail loud on unsupported `embedding_backend` values when using migration shell backend.
- Always fail loud on unsupported `fqf_scorer_backend`.
- Always fail loud on unsupported `fqf_scorer_checkpoint_mode`.
- Always fail loud when `train_episodes <= 0`.
- Always mark non-Sioux upstream network entries as unverified until they are independently tested.

## D. Results and Timing

- Always emit formal result fields per `result_schema.md`.
- Always separate offline and online timing contracts explicitly.
- Never publish results with missing contract fields.
- Always keep the default training-core contract explicit: `success_rate` under `time_budget = rsp_parameter * planned_mean_time`.
- Always record `origin_selection_mode` and candidate origin count when origin sampling is used.
- Always record `policy_backend` and `decision_step_count` for single-run traceability.
- Always record `embedding_backend`, `policy_trace_scores`, and `training_meta` for the default training-core path.
- Always record per-step quantile summary (`policy_trace_quantiles`) when running `upstream_fqf_shell`.
- Always record checkpoint mode/path in outputs when using `torch_shell`.
- Always emit batch quantile stats and total sample count for multi-OD runs.
- Always fail loud when matrix rows have inconsistent evaluation/time contracts.

## E. Tests

- Always keep scaffold and loader tests green.
- Always keep the default training-core smoke test green.
- Always keep legacy-backend regression coverage for at least one non-default backend.
- Always keep repository layout tests green.
- Never merge doc or layout changes without synchronized tests.
