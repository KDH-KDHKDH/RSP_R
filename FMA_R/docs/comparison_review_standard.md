# FMA_R Comparison Review Standard

Use this checklist before treating `FMA_R` as comparison-ready.

## Entrypoints

- Always verify `run_single.py`, `run_batch.py`, and `run_matrix.py` all exist and are tested.
- Always verify comparison uses the formal `FMA_R/configs/runs/` configs.
- Never let `legacy/` become the default execution path.

## Result Contract

- Always verify `prob_true` is explicit as the public comparison metric.
- Always verify `reference_time_s`, `reproduction_time_s`, `offline_time_s`, and `total_time_s` are all explicit.
- Always verify `dataset_mode`, `variance_mode`, `evaluation_contract`, and `time_contract` are stable.
- Never hide the baseline-reference pass inside an unlabeled total time field.

## Benchmark

- Always verify the public benchmark is fixed and checked into repository config.
- Always verify the first public benchmark remains `SiouxFalls` unless a documented upgrade changes it.
- Always verify every `(origin, destination)` pair in the public OD list produces a visible comparison row.
- Never accept a benchmark defined only in prose.

## Review Text

- Always verify the review states that `FMA_R` is a dedicated probability-style track.
- Always verify the review explains why `FMA_R` is not merged into the `competitive_ratio` routing table.
- Always verify the review distinguishes reproduction-only timing from full-audit timing.
- Never present `FMA_R` as a unified score with routing and learning tracks.
