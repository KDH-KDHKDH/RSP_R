# CTD_R Result Audit

## Current Status

- Template readiness: `Accepted`
- CTD full paper reproduction: `Partial Reproduction`
- Comparison-ready repair status: `In Progress`

## What Is Already Solid

- `CTD_R` already has the template scaffold, layered config, formal `single / batch / matrix` entrypoints, artifact directories, and structure tests.
- `toy`, `small graph`, and `Sioux Falls` public examples already run through the template path.
- The current result schema already keeps stable CTD-facing fields such as `final_policy_objective`, `running_policy_gap_history`, and `episodes_to_within_1pct`.
- Public `Sioux Falls` entrypoints now run from the tracked root canonical dataset instead of the project-local TNTP files.

## Current Comparison Gap

- The repository-level `learning track` needs a success-style post-train metric that is easier to compare with `SEGAC_R.mean_score`.
- `CTD_R` historically exposed `final_policy_objective`, which is still required for CTD audit, but it is not sufficient as the only public comparison metric.

## Current Repair Direction

- Always keep the CTD training core unchanged.
- Always keep `final_policy_objective` and convergence fields stable.
- Always add a comparison-only post-train Monte Carlo evaluation layer for graph-backed runs.
- Always expose the comparison result under `algorithm.comparison_eval`.
- Always expose the active Sioux dataset contract explicitly through `dataset_mode`, `evaluation_contract`, and `time_contract`.

## Current Rating Impact

- This repair does not change the paper-level rating.
- This repair improves repository-level comparison readiness.
- This repair is successful only when the repository-level comparison can consume the new CTD metric without one-off parsing logic.
