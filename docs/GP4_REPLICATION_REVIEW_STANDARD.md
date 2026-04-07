# GP4 Replication Review Standard

Use this checklist before accepting `GP4_R` as comparison-ready.

## A. Scope and Claim Discipline

- Always state which GP4 components are upstream-aligned vs approximated.
- Always separate `Implemented`, `Partially Implemented`, `Not Implemented`.
- Never claim paper-level parity without separate equation-level evidence.
- Never claim upstream alignment without runnable behavior checks on `simple` and one public network.

## B. Algorithm Contract

- Always verify that policy selection uses proactive sampling over candidate links.
- Always verify Eq. (6)-style expectation logic is represented in code and docs.
- Always verify posterior update logic is explicit and test-covered.
- Never hide fallback heuristics without audit notes.

## C. Config and Entrypoints

- Always verify layered config precedence: `scenario < preset < run`.
- Always verify formal entrypoints exist:
  - `scripts/run_single.py`
  - `scripts/run_batch.py`
  - `scripts/run_matrix.py`
- Never accept hardcoded machine-private paths in source.

## D. Data and Distribution Boundary

- Always verify result files expose:
  - `dataset_mode`
  - `distribution_mode`
  - `evaluation_contract`
  - `time_contract`
- Always verify Chengdu-style runs (if any) mark approximation conditions explicitly.
- Never compare approximate and paper-original settings without annotation.

## E. Result Schema and Timing

- Always verify formal results include:
  - `schema_version`
  - `algorithm`
  - `mode`
  - `scenario`
  - `origin`
  - `destination`
  - `on_time_arrival_probability` (or equivalent declared metric name)
  - `offline_time_s`
  - `online_time_s` (or explicit null contract)
  - `total_time_s`
- Always verify timing contract is documented and test-covered.

## F. Test Requirements

Minimum required test coverage:

- config parsing and precedence
- data loading and graph validity
- single-run policy output shape
- batch/matrix output aggregation
- result schema fields and contracts

Required commands:

```powershell
conda run -n wangdao python -m pytest -q GP4_R/tests
conda run -n wangdao python -m pytest -q test_replication_layout.py
```

## G. Comparison Readiness Gate

`GP4_R` can be included into repository-level comparison only if:

- entrypoint and schema contracts are stable
- benchmark data boundary is explicit
- no hidden approximation in scenario naming
- comparison mapping tests pass
- docs and tests are updated in the same change

## H. Fail Conditions

Reject the replication batch if any of the following holds:

- missing contract fields in formal results
- undocumented approximation boundary
- broken links in project docs
- scripts run but tests do not protect outputs
- claimed parity without reproducible evidence

## I. Upstream Reference Audit

- Always pin one audited upstream commit from `GP4/`.
- Always document `upstream file -> GP4_R module` mapping in project docs.
- Always document each intentional divergence from upstream behavior.
- Never mix code from multiple upstream commits without explicit audit notes.
- Never claim "source-aligned" if commit pin or mapping document is missing.
