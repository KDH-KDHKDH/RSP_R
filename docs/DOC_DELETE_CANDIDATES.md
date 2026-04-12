# Doc Delete Candidates

## Status

This file now records both pending candidates and already executed delete batches.

Approved and executed on `2026-04-06`:

- Group A
- Group B

Approved and executed on `2026-04-08`:

- Group E
- Group F
- Group G
- Group H

Re-applied on `2026-04-12`:

- Group H

## Executed Groups

### Group E - Superseded repository planning and review docs

Reason:
- duplicated guidance already covered by the surviving repository spine
- not needed as separate public entrypoints after README cleanup

Deleted files:
- `docs/GP4_REPLICATION_PLAN.md`
- `docs/GP4_REPLICATION_REVIEW_STANDARD.md`
- `docs/GE_DDRL_REPLICATION_PLAN.md`
- `docs/GE_DDRL_REPLICATION_REVIEW_STANDARD.md`
- `docs/REPOSITORY_FINAL_STATE_REVIEW_STANDARD.md`
- `docs/legacy/MARKDOWN_INVENTORY_20260405.md`

Replacement entrypoint:
- root `README.md`
- `docs/REPOSITORY_FINAL_STATE_PLAN.md`
- `docs/legacy/README.md`

### Group F - Superseded comparison planning and review docs

Reason:
- track contracts now live in `comparison/configs/`, tests, and the surviving comparison README set
- separate phase plans no longer improve current maintenance

Deleted files:
- `comparison/docs/fma_track_plan.md`
- `comparison/docs/fma_track_review_standard.md`
- `comparison/docs/learning_track_multi_seed_plan.md`
- `comparison/docs/learning_track_multi_seed_review_standard.md`
- `comparison/docs/routing_track_expansion_plan.md`
- `comparison/docs/routing_track_expansion_review_standard.md`

Replacement entrypoint:
- `comparison/README.md`
- `comparison/docs/README.md`
- `comparison/docs/core_schema_review_standard.md`
- `comparison/docs/track_layering_plan.md`

### Group G - Project-level duplicate docs merged into project README

Reason:
- project `README.md` is now the teaching-first entrypoint
- the deleted files repeated status, schema, comparison, and audit notes that are better kept inline in one place

Deleted files:
- `CTD_R/docs/README.md`
- `CTD_R/docs/project_status.md`
- `CTD_R/docs/review_standard.md`
- `CTD_R/docs/result_audit.md`
- `CTD_R/docs/result_schema.md`
- `CTD_R/docs/data_inventory.md`
- `CTD_R/docs/comparison_plan.md`
- `CTD_R/docs/comparison_review_standard.md`
- `CTD_R/docs/runtime_plan.md`
- `CTD_R/docs/runtime_review_standard.md`
- `DDP_R/docs/README.md`
- `DDP_R/docs/project_status.md`
- `DDP_R/docs/review_standard.md`
- `DDP_R/docs/result_audit.md`
- `DDP_R/docs/result_schema.md`
- `DDP_R/docs/data_inventory.md`
- `DDP_R/docs/comparison_plan.md`
- `DDP_R/docs/comparison_review_standard.md`
- `FMA_R/docs/README.md`
- `FMA_R/docs/project_status.md`
- `FMA_R/docs/review_standard.md`
- `FMA_R/docs/result_audit.md`
- `FMA_R/docs/result_schema.md`
- `FMA_R/docs/data_inventory.md`
- `FMA_R/docs/comparison_plan.md`
- `FMA_R/docs/comparison_review_standard.md`
- `GP3_R/docs/README.md`
- `GP3_R/docs/project_status.md`
- `GP3_R/docs/review_standard.md`
- `GP3_R/docs/result_audit.md`
- `GP3_R/docs/result_schema.md`
- `GP3_R/docs/data_inventory.md`
- `GP3_R/docs/comparison_plan.md`
- `GP3_R/docs/comparison_review_standard.md`
- `GP3_R/docs/source_alignment_audit.md`
- `SEGAC_R/docs/README.md`
- `SEGAC_R/docs/project_status.md`
- `SEGAC_R/docs/review_standard.md`
- `SEGAC_R/docs/result_audit.md`
- `SEGAC_R/docs/result_schema.md`
- `SEGAC_R/docs/data_inventory.md`
- `SEGAC_R/docs/comparison_plan.md`
- `SEGAC_R/docs/comparison_review_standard.md`
- `GP4_R/docs/README.md`
- `GP4_R/docs/project_status.md`
- `GP4_R/docs/review_standard.md`
- `GP4_R/docs/result_audit.md`
- `GP4_R/docs/result_schema.md`
- `GP4_R/docs/upstream_mapping.md`
- `GE_DDRL_R/docs/README.md`
- `GE_DDRL_R/docs/project_status.md`
- `GE_DDRL_R/docs/review_standard.md`
- `GE_DDRL_R/docs/result_audit.md`
- `GE_DDRL_R/docs/result_schema.md`
- `GE_DDRL_R/docs/upstream_mapping.md`

Retained exception:
- `CTD_R/docs/legacy/README.md`
- `CTD_R/docs/legacy/phase3_metric_audit.md`

Replacement entrypoint:
- each project `README.md`

### Group H - Generated output review Markdown

Reason:
- generated Markdown duplicated machine-readable outputs or directory boundary READMEs

Deleted files:
- `comparison/outputs/comparison_review.md`
- `comparison/outputs/comparison_total_review.md`

Replacement entrypoint:
- `comparison/outputs/README.md`
- generated `.json` and `.csv` outputs

Re-application note on `2026-04-12`:
- comparison generator no longer keeps `comparison_review.md` and `comparison_total_review.md` on the maintained formal path
- the tracked copies were removed again after later regeneration drift

## Retained Spine

Keep these files unless they are replaced in the same batch:

- `README.md`
- `docs/IMPLEMENTATION_BASELINE.md`
- `docs/R_PROJECTS_INDEX.md`
- `docs/R_DATASET_INDEX.md`
- `docs/REPOSITORY_FINAL_STATE_PLAN.md`
- `docs/DOC_CLEANUP_PLAN.md`
- `docs/DOC_REVIEW_STANDARD.md`
- `docs/DOC_DELETE_CANDIDATES.md`
- `docs/legacy/README.md`
- `comparison/README.md`
- `comparison/docs/README.md`
- `comparison/docs/core_schema_review_standard.md`
- `comparison/docs/track_layering_plan.md`
- `comparison/configs/README.md`
- `comparison/outputs/README.md`
- each project `README.md`
- boundary README files that still explain live directories
