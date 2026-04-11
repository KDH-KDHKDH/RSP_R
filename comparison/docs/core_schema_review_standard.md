# Comparison Core Schema Review Standard

Use this standard when reviewing repository-level comparison rows and generated summaries.

## Core Fields

Always require every comparison row to expose these core fields:

- `schema_version`
- `track`
- `benchmark_name`
- `environment_name`
- `track_group`
- `paper_role`
- `maturity_level`
- `algorithm`
- `project`
- `variant`
- `run_name`
- `scenario`
- `origin`
- `destination`
- `seed`
- `metric_name`
- `metric_value`
- `status`
- `evaluation_contract`
- `time_contract`
- `offline_time_s`
- `online_time_s`
- `total_time_s`
- `config_path`

## Status Rules

- Always normalize row `status` into one of `completed`, `converged`, `failed`, `partial`, `skipped_cached`.
- Always let resume-mode cache reuse follow normalized terminal statuses instead of raw project-specific aliases such as `success` or `done`.
- Always derive manifest entry status from normalized comparison rows instead of raw project payload shortcuts.
- Never leave manifest status as `unknown` when the row mapping already proves a stronger state.

## Extension Rules

- Always keep the core fields stable across all `*_R` projects.
- Always allow project-specific and track-specific extension fields after the core fields are satisfied.
- Never remove project-specific fields only to force fake schema uniformity.

## Capability Field Rules

- Always treat `supports_unseen_destination` as the current public reproduction fact.
- Always expose `paper_supports_unseen_destination`, `reproduction_supports_unseen_destination`, and `capability_mismatch_note` when a paper claim and the maintained public reproduction differ.
- Always keep `evaluation_contract` and `time_contract` alongside capability portrait rows so capability summaries remain tied to an explicit evaluation boundary.

## Review Checks

- Always verify that every generated CSV and JSON row includes the full core field set.
- Always verify that `metric_name`, `evaluation_contract`, and `time_contract` remain explicit before reading `metric_value` or timing numbers.
- Always verify that `track_group`, `paper_role`, and `maturity_level` match the current benchmark intent.
- Always verify that capability portrait fields do not silently mix paper claims with current reproduced capability.
