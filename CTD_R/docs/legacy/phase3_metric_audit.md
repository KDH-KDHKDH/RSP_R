# Phase 3 Metric Audit

## Scope

- Target:
  audit the current Phase 3 convergence and regret-like metrics.
- Primary code:
  [`graph_algorithms.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/legacy/graph_algorithms.py)
- Primary outputs:
  [`sioux_longrun_zeta_scan.json`](/F:/project/RSPPaperReplication/CTD_R/outputs/sioux_longrun_zeta_scan.json)
  [`sioux_longrun_lambda_variance_scan.json`](/F:/project/RSPPaperReplication/CTD_R/outputs/sioux_longrun_lambda_variance_scan.json)

## Findings

### Finding 1

- Severity:
  high
- Summary:
  `episodes_to_within_1pct` is a first-hit metric, not a stable-convergence metric.
- Evidence:
  [`sioux_runner.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/legacy/sioux_runner.py#L20)
  [`sioux_runner.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/legacy/sioux_runner.py#L29)
- Current rule:
  the code records the first interval where aggregated `performance_history.mean` falls below `reference_objective * 1.01`.
- Impact:
  if the curve later moves away from the threshold, the recorded episode is still kept.
  This means the metric can overstate how quickly an algorithm really stabilizes near the reference.
- Concrete example:
  in [`sioux_longrun_lambda_variance_scan.json`](/F:/project/RSPPaperReplication/CTD_R/outputs/sioux_longrun_lambda_variance_scan.json),
  `CTD(lambda)` reaches the `1%` threshold at episode `2000` for `lambda_variance = 0.2` and `0.95`,
  but the final objective later drifts back to `26.572550608363358`, above the exact reference `23.40688658407246`.

### Finding 2

- Severity:
  high
- Summary:
  `episodes_to_within_1pct` is computed from cross-run aggregated objective curves, not from per-run convergence statistics.
- Evidence:
  [`graph_algorithms.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/legacy/graph_algorithms.py#L394)
  [`graph_algorithms.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/legacy/graph_algorithms.py#L406)
  [`sioux_runner.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/legacy/sioux_runner.py#L20)
- Current rule:
  the code first aggregates each interval into `performance_history.mean`, then derives `episodes_to_reference_objective` and `episodes_to_within_1pct` from that averaged curve.
- Impact:
  this can hide run-to-run instability.
  An average curve may touch the threshold even if only one run did so transiently.

### Finding 3

- Severity:
  medium
- Summary:
  the current `running_policy_gap_history` is still not paper-style running regret.
- Evidence:
  [`graph_algorithms.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/legacy/graph_algorithms.py#L364)
  [`graph_algorithms.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/legacy/graph_algorithms.py#L372)
  [`graph_algorithms.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/legacy/graph_algorithms.py#L376)
- Current rule:
  each interval uses the objective of the current greedy policy path minus the exact reference objective, then averages that quantity over episodes.
- Impact:
  this is a valid audit metric for learned-policy quality,
  but it does not reflect per-episode realized travel-time regret.
  It should therefore remain labeled as `policy_gap`, not regret.

### Finding 4

- Severity:
  medium
- Summary:
  the official MATLAB toy example tracks path-objective snapshots, not running regret.
- Evidence:
  [`most_simple_network_CTD.m`](/F:/project/RSPPaperReplication/CTD/most_simple_network_CTD.m#L102)
  [`most_simple_network_CTD.m`](/F:/project/RSPPaperReplication/CTD/most_simple_network_CTD.m#L109)
- Interpretation:
  the original public code only records the objective of the current greedy path at interval checkpoints.
  It does not provide a reference implementation of running regret accounting.
- Impact:
  the current repository cannot use the official MATLAB code to validate regret semantics.
  Any regret reproduction must therefore be derived from the paper text, not from the released code.

## Status

- Current status:
  fixed at the summary level.
- Fix summary:
  the code now keeps the original first-hit threshold fields and adds sustained-threshold plus per-run threshold statistics in the same `convergence` block.

## Audit Conclusion

- reproduced:
  the repository now has an explicit and correctly labeled policy-gap metric, plus separate first-hit and sustained-threshold convergence summaries.
- inferred:
  some earlier Phase 3 “speed” differences were at least partly artifacts of first-hit threshold accounting rather than stable convergence.
- not yet verified:
  a paper-faithful running regret metric for Sioux Falls.

## Recommended Next Step

- Always keep `running_policy_gap_history` as the default published metric until a paper-faithful regret definition is implemented.
- Always use `episodes_to_within_1pct_sustained` when an audit needs a stability-aware convergence claim.
- Always report per-run threshold hits in addition to the aggregated-mean threshold hit before using convergence-speed claims in audits.

## Merged Legacy Context (2026-04-06)

This section consolidates the key conclusions previously documented in:

- `phase3_convergence_audit.md`
- `phase3_ctd_lambda_formula_audit.md`
- `phase3_lambda_variance_sweep_audit.md`

Those files are now treated as merge-then-delete siblings, and this file is the canonical Phase 3 legacy audit summary.

### Convergence Repair Summary

- Repaired behavior:
  - dead ends are no longer treated as zero-remaining-cost terminals
  - final Phase 3 paths are reported from greedy rollout on learned `Q`
  - misleading `running_regret_history` naming was replaced by `running_policy_gap_history`
- Post-repair long-run observations:
  - at `zeta = 0.1`, all three methods (`CMC`, `CTD`, `CTD(lambda)`) converge to final objective `26.572550608363358`
  - at `zeta = 0.5`, all three methods converge to final objective `28.460019088763953`
  - at `zeta = 1.0`, `CMC` reaches `27.276227266084007`, while `CTD` and `CTD(lambda)` remain at `31.464595983166816`
- Remaining gap:
  after removing implementation artifacts, the main mismatch is no longer LET collapse; it is that `CTD(lambda)` still does not consistently show the claimed convergence advantage over `CTD`.

### Formula-Alignment Summary

- Resolved issue:
  separate trace-decay parameters are now exposed as `lambda_mean` and `lambda_variance` rather than one shared parameter.
- Confirmed alignment:
  variance TD recursion and trace-update order are broadly consistent with paper equations for normal SARSA transitions.
- Remaining caveat:
  the implementation includes a non-paper failure-target path when simple-path constraints produce dead ends, so it is not a pure formula transcription in that branch.

### Lambda-Variance Sweep Summary

- Fixed-`zeta` scan (`zeta = 0.1`, `lambda_mean = 0.8`) is runnable and auditable end-to-end.
- Across scanned `lambda_variance` values, final objectives remain identical (`26.572550608363358`) for `CMC`, `CTD`, and `CTD(lambda)`.
- `lambda_variance` affects convergence speed (`episodes_to_within_1pct`) but does not change the final policy objective in this setup.

## Canonical Status

- Canonical legacy Phase 3 audit file: `phase3_metric_audit.md`
- Merge-complete sibling files pending explicit deletion approval:
  - `phase3_convergence_audit.md`
  - `phase3_ctd_lambda_formula_audit.md`
  - `phase3_lambda_variance_sweep_audit.md`
