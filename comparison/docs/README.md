# Comparison Docs

Use this directory only for the small set of repository-level comparison rules that still matter after cleanup.

## Core Schema

- [`core_schema_review_standard.md`](/F:/project/RSPPaperReplication/comparison/docs/core_schema_review_standard.md): required row fields and status normalization rules for all comparison outputs

## Shared Benchmark Surface

- [`track_layering_plan.md`](/F:/project/RSPPaperReplication/comparison/docs/track_layering_plan.md): how the current default shared benchmark surface is interpreted after cleanup
- [`siouxfalls_shared_scientific_audit.md`](/F:/project/RSPPaperReplication/comparison/docs/siouxfalls_shared_scientific_audit.md): compact paper/original/reproduction evidence matrix and the maintained strict-vs-observation grouping for the seven-project shared SiouxFalls surface

## Boundary

- Always keep runnable benchmark definitions under [`../configs/README.md`](/F:/project/RSPPaperReplication/comparison/configs/README.md).
- Always keep generated comparison products under [`../outputs/README.md`](/F:/project/RSPPaperReplication/comparison/outputs/README.md).
- Never add one-off phase plans here when the active contract already lives in configs and tests.
