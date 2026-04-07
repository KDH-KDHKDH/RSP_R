# GP3_R Comparison Review Standard

Use this checklist before treating `GP3_R` as comparison-ready for the routing track.

## Result Contract

- Always verify that `single` results expose `dataset_mode`.
- Always verify that `single` results expose `covariance_mode`.
- Always verify that `single` results expose `evaluation_contract`.
- Always verify that `single` results expose `time_contract`.
- Never accept a comparison output that hides the Chengdu approximation behind the scenario name alone.

## Timing Contract

- Always verify that current public `GP3_R` routing runs use `evaluation_contract = single_stage_solve_only`.
- Always verify that `time_contract = offline_equals_total`.
- Always verify that `offline_time_s == total_time_s`.
- Always verify that `online_time_s` stays empty for the current public path.

## Chengdu Approximation Audit

- Always verify that the comparison scenario is still the explicit stub scenario.
- Always verify that Chengdu comparison rows expose `dataset_mode = chengdu_stub_from_ddp_xlsx`.
- Always verify that Chengdu comparison rows expose `covariance_mode = diagonal_from_sigma`.
- Never compare `GP3_R` time or performance to a full-covariance claim without recording this approximation boundary.

## Comparison Integration

- Always verify that repository-level comparison rows preserve the new contract fields.
- Always verify that comparison review text explains why `GP3_R` has no separate online stage.
- Always update docs and tests in the same change if the contract changes.
