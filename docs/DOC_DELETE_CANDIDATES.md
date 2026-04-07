# Doc Delete Candidates

## Status

This file is a review queue, not an execution log.
No Markdown file listed here should be deleted until the user explicitly approves it.

Approved and executed in the first batch on `2026-04-06`:

- Group A
- Group B

Second scan result on `2026-04-06`:

- `outputs/`, `artifacts/`, and `comparison/outputs/` now retain only directory-level `README.md` files.
- No additional generated-Markdown delete batch is needed in those directories.
- The remaining future candidates are legacy or deindex-only documents and still require explicit review.

Third scan result on `2026-04-06` (targeted):

- scope: `CTD_R/docs/legacy/*.md` and `CTD_R/data/TransportationNetworks/*/README.md`
- conclusion: split into `must_keep_audit`, `archive_not_delete`, and `delete_candidate`
- reduction update: switch to `merge_then_delete` for redundant CTD legacy audit siblings
- merge execution update: canonical merge completed into `CTD_R/docs/legacy/phase3_metric_audit.md`
- delete execution update: Group D `merge_then_delete` siblings approved and removed

## Candidate Groups

### Group A - Backup duplicate docs

Reason:
- duplicated historical planning and audit files under `*_backup_*`
- not part of the current public entrypoints
- currently kept only because the backup directory still exists

Candidates:
- `DDP_R_backup_phase1_20260402_153336/README.md`
- `DDP_R_backup_phase1_20260402_153336/spec.md`
- `DDP_R_backup_phase1_20260402_153336/repo_audit.md`
- `DDP_R_backup_phase1_20260402_153336/reproduction_plan.md`
- `DDP_R_backup_phase1_20260402_153336/result_audit.md`
- `DDP_R_backup_phase1_20260402_153336/review_checklist.md`
- `DDP_R_backup_phase1_20260402_153336/review_criteria.md`
- `DDP_R_backup_phase1_20260402_153336/outputs/chengdu_matrix/chengdu_matrix_summary.md`
- `SEGAC_R_backup_phase_template_20260403_145043/README.md`

Risk:
- removes some historical context from backup folders

Replacement entrypoint:
- root `README.md`
- corresponding live `DDP_R/` and `SEGAC_R/` docs

### Group B - Generated output review docs

Reason:
- generated or output-adjacent review documents
- not part of the main reading path
- machine-readable outputs already exist beside them

Candidates:
- `comparison/outputs/comparison_review.md`
- `DDP_R/outputs/chengdu_matrix/chengdu_matrix_summary.md`
- `DDP_R/artifacts/official/chengdu_matrix/chengdu_matrix_summary.md`

Risk:
- removes human-readable narrative summaries for old outputs

Replacement entrypoint:
- `comparison/outputs/README.md`
- machine-readable `.json` / `.csv` outputs
- project `result_audit.md`

### Group C - Deindex-only legacy docs

Reason:
- historical inventory or planning material that should stay archived but not remain in the active reading spine

Current action:
- keep archived, do not delete in the first removal batch

Files:
- `docs/legacy/MARKDOWN_INVENTORY_20260405.md`
- `CTD_R/docs/legacy/phase3_convergence_audit.md`
- `CTD_R/docs/legacy/phase3_ctd_lambda_formula_audit.md`
- `CTD_R/docs/legacy/phase3_lambda_variance_sweep_audit.md`
- `CTD_R/docs/legacy/phase3_metric_audit.md`

### Group D - CTD legacy/docs and TransportationNetworks READMEs (third batch)

`must_keep_audit`:

- `CTD_R/docs/legacy/README.md`
- `CTD_R/docs/legacy/phase3_metric_audit.md`
- `CTD_R/data/TransportationNetworks/README.md`

Reason:
- currently referenced by structure tests or project docs
- retain unique audit context and third-party dataset attribution boundary

Current action:
- keep, do not delete

`archive_not_delete`:

- `CTD_R/data/TransportationNetworks/*/README.md` (network-level README files)

Reason:
- historical or external reference material
- low value for active reading path but still useful for provenance and offline audit

Current action:
- keep archived/deindexed, do not delete in this batch

`delete_candidate` (needs explicit approval before delete):

- none (merge_then_delete siblings already deleted after approval)

`merge target`:

- `CTD_R/docs/legacy/phase3_metric_audit.md` remains the canonical Phase 3 audit summary after merge.

`merge status`:

- completed; sibling conclusions have been merged into the canonical file.
- deletion completed for the three sibling files after explicit approval.

`optional aggressive delete_candidate` (needs explicit approval before delete):

- `CTD_R/data/TransportationNetworks/*/README.md`

Risk:
- local per-network source notes become unavailable offline if deleted

Replacement entrypoint:
- `CTD_R/data/TransportationNetworks/README.md`

## Approval Template

When asking for deletion approval, always report:

- candidate group
- exact file paths
- reason for deletion
- replacement entrypoint
- expected test or link updates

## Not Delete Candidates

The following files are explicitly out of the first delete batch:

- `README.md`
- `docs/IMPLEMENTATION_BASELINE.md`
- `docs/R_PROJECTS_INDEX.md`
- `docs/R_DATASET_INDEX.md`
- `docs/legacy/README.md`
- `comparison/README.md`
- `comparison/docs/README.md`
- `comparison/configs/README.md`
- `comparison/outputs/README.md`
- all project `README.md`
- all project `docs/README.md`
- all project `review_standard.md`
- all project `project_status.md`
- all project `result_schema.md`
- all project `result_audit.md`
- all project `data_inventory.md`
