# Markdown Inventory

Use this page to classify the current Markdown documents in `RSPPaperReplication/`, define their retention boundaries, and record the next integration priorities.

## Classification Rules

- `authoritative`
  - Publicly maintained entrypoint documents.
  - Keep maintaining them.
- `supporting`
  - Supporting explanation documents.
  - Keep them, but subordinate them to authoritative entrypoints.
- `legacy`
  - Historical-stage, old-template, or stage-audit materials.
  - Do not delete them casually. Move them into `docs/legacy/` or keep them in backup directories.
- `external`
  - Original READMEs from upstream repositories or third-party datasets.
  - Index them only. Do not rewrite them into current project primary docs.
- `generated`
  - Run outputs, artifact indexes, or tooling cache READMEs.
  - Do not treat them as part of the main doc system. Do not maintain them manually.

## Current Hotspots

The densest Markdown areas that still need the most boundary cleanup are:

- `DDP_R/docs/`
- `CTD_R/docs/`
- `GP3_R/docs/`
- `SEGAC_R/docs/`
- `FMA_R/docs/`
- `comparison/docs/`

The first consolidation round for `*_R` project primary docs is complete. The next focus is supporting docs and legacy-material boundaries.

## Repository-Level Docs

### Authoritative

- [`README.md`](/F:/project/RSPPaperReplication/README.md)
- [`CHANGE_LOGS.md`](/F:/project/RSPPaperReplication/CHANGE_LOGS.md)
- [`docs/IMPLEMENTATION_BASELINE.md`](/F:/project/RSPPaperReplication/docs/IMPLEMENTATION_BASELINE.md)
- [`docs/R_PROJECTS_INDEX.md`](/F:/project/RSPPaperReplication/docs/R_PROJECTS_INDEX.md)
- [`docs/R_DATASET_INDEX.md`](/F:/project/RSPPaperReplication/docs/R_DATASET_INDEX.md)

### Supporting

- [`AGENTS.md`](/F:/project/RSPPaperReplication/AGENTS.md)

### Generated / Tooling

- [`.pytest_cache/README.md`](/F:/project/RSPPaperReplication/.pytest_cache/README.md)
- [`.trae/skills/paper-reader/SKILL.md`](/F:/project/RSPPaperReplication/.trae/skills/paper-reader/SKILL.md)
- [`.trae/skills/pdf2md-paper-parser/SKILL.md`](/F:/project/RSPPaperReplication/.trae/skills/pdf2md-paper-parser/SKILL.md)

### Recommendations

- Keep only the repository-wide top navigation, indexes, baseline, and change logs at the repository level.
- Place future repository-level explanatory docs under `docs/` instead of flattening more files at the root.

## Comparison Workspace

### Authoritative

- [`comparison/README.md`](/F:/project/RSPPaperReplication/comparison/README.md)
- [`comparison/docs/README.md`](/F:/project/RSPPaperReplication/comparison/docs/README.md)
- [`comparison/configs/README.md`](/F:/project/RSPPaperReplication/comparison/configs/README.md)
- [`comparison/outputs/README.md`](/F:/project/RSPPaperReplication/comparison/outputs/README.md)

### Supporting

- [`comparison/docs/routing_track_expansion_plan.md`](/F:/project/RSPPaperReplication/comparison/docs/routing_track_expansion_plan.md)
- [`comparison/docs/routing_track_expansion_review_standard.md`](/F:/project/RSPPaperReplication/comparison/docs/routing_track_expansion_review_standard.md)
- [`comparison/docs/learning_track_multi_seed_plan.md`](/F:/project/RSPPaperReplication/comparison/docs/learning_track_multi_seed_plan.md)
- [`comparison/docs/learning_track_multi_seed_review_standard.md`](/F:/project/RSPPaperReplication/comparison/docs/learning_track_multi_seed_review_standard.md)
- [`comparison/docs/fma_track_plan.md`](/F:/project/RSPPaperReplication/comparison/docs/fma_track_plan.md)
- [`comparison/docs/fma_track_review_standard.md`](/F:/project/RSPPaperReplication/comparison/docs/fma_track_review_standard.md)

### Generated

- None

### Recommendations

- Keep `comparison/README.md` as the only public entrypoint.
- Use `comparison/docs/README.md` as the supporting-doc index instead of flattening plan links into `comparison/README.md`.
- Keep `comparison/docs/*.md` as supporting docs and stop re-explaining their details in the root README.
- Treat Markdown files under `comparison/outputs/` as generated results, not hand-maintained docs.

## `DDP_R`

### Current Authoritative Spine

- [`DDP_R/README.md`](/F:/project/RSPPaperReplication/DDP_R/README.md)
- [`DDP_R/docs/README.md`](/F:/project/RSPPaperReplication/DDP_R/docs/README.md)
- [`DDP_R/docs/project_status.md`](/F:/project/RSPPaperReplication/DDP_R/docs/project_status.md)
- [`DDP_R/docs/review_standard.md`](/F:/project/RSPPaperReplication/DDP_R/docs/review_standard.md)
- [`DDP_R/docs/data_inventory.md`](/F:/project/RSPPaperReplication/DDP_R/docs/data_inventory.md)
- [`DDP_R/docs/result_schema.md`](/F:/project/RSPPaperReplication/DDP_R/docs/result_schema.md)
- [`DDP_R/docs/result_audit.md`](/F:/project/RSPPaperReplication/DDP_R/docs/result_audit.md)
- [`DDP_R/configs/README.md`](/F:/project/RSPPaperReplication/DDP_R/configs/README.md)
- [`DDP_R/scripts/README.md`](/F:/project/RSPPaperReplication/DDP_R/scripts/README.md)

### Supporting

- [`DDP_R/docs/comparison_plan.md`](/F:/project/RSPPaperReplication/DDP_R/docs/comparison_plan.md)
- [`DDP_R/docs/comparison_review_standard.md`](/F:/project/RSPPaperReplication/DDP_R/docs/comparison_review_standard.md)

### Merge Candidates

- None in the public path after the current DDP_R consolidation

### Generated / Legacy

- [`DDP_R/outputs/README.md`](/F:/project/RSPPaperReplication/DDP_R/outputs/README.md)
- [`DDP_R/artifacts/README.md`](/F:/project/RSPPaperReplication/DDP_R/artifacts/README.md)
- [`DDP_R/artifacts/official/README.md`](/F:/project/RSPPaperReplication/DDP_R/artifacts/official/README.md)
- [`DDP_R/artifacts/tuning/README.md`](/F:/project/RSPPaperReplication/DDP_R/artifacts/tuning/README.md)

### Recommendations

- Keep the first consolidation round as the baseline: `spec / repo_audit / reproduction_plan` are already merged into `project_status.md`, and `review_criteria / review_checklist` are already merged into `review_standard.md`.
- Keep comparison docs as supporting docs instead of mixing them with flattened template docs.

## `CTD_R`

### Current Authoritative Spine

- [`CTD_R/README.md`](/F:/project/RSPPaperReplication/CTD_R/README.md)
- [`CTD_R/docs/README.md`](/F:/project/RSPPaperReplication/CTD_R/docs/README.md)
- [`CTD_R/docs/project_status.md`](/F:/project/RSPPaperReplication/CTD_R/docs/project_status.md)
- [`CTD_R/docs/review_standard.md`](/F:/project/RSPPaperReplication/CTD_R/docs/review_standard.md)
- [`CTD_R/docs/data_inventory.md`](/F:/project/RSPPaperReplication/CTD_R/docs/data_inventory.md)
- [`CTD_R/docs/result_schema.md`](/F:/project/RSPPaperReplication/CTD_R/docs/result_schema.md)
- [`CTD_R/docs/result_audit.md`](/F:/project/RSPPaperReplication/CTD_R/docs/result_audit.md)
- [`CTD_R/configs/README.md`](/F:/project/RSPPaperReplication/CTD_R/configs/README.md)
- [`CTD_R/scripts/README.md`](/F:/project/RSPPaperReplication/CTD_R/scripts/README.md)

### Supporting

- [`CTD_R/docs/comparison_plan.md`](/F:/project/RSPPaperReplication/CTD_R/docs/comparison_plan.md)
- [`CTD_R/docs/comparison_review_standard.md`](/F:/project/RSPPaperReplication/CTD_R/docs/comparison_review_standard.md)
- [`CTD_R/docs/runtime_plan.md`](/F:/project/RSPPaperReplication/CTD_R/docs/runtime_plan.md)
- [`CTD_R/docs/runtime_review_standard.md`](/F:/project/RSPPaperReplication/CTD_R/docs/runtime_review_standard.md)

### Merge Candidates

- None in the public path after the current CTD_R consolidation

### Legacy

- [`CTD_R/docs/legacy/README.md`](/F:/project/RSPPaperReplication/CTD_R/docs/legacy/README.md)
- [`CTD_R/docs/legacy/phase3_metric_audit.md`](/F:/project/RSPPaperReplication/CTD_R/docs/legacy/phase3_metric_audit.md)

### External / Generated

- [`CTD_R/data/TransportationNetworks/README.md`](/F:/project/RSPPaperReplication/CTD_R/data/TransportationNetworks/README.md)
- `CTD_R/data/TransportationNetworks/*/README.md`
- [`CTD_R/outputs/README.md`](/F:/project/RSPPaperReplication/CTD_R/outputs/README.md)
- [`CTD_R/artifacts/README.md`](/F:/project/RSPPaperReplication/CTD_R/artifacts/README.md)
- [`CTD_R/artifacts/official/README.md`](/F:/project/RSPPaperReplication/CTD_R/artifacts/official/README.md)
- [`CTD_R/artifacts/tuning/README.md`](/F:/project/RSPPaperReplication/CTD_R/artifacts/tuning/README.md)

### Recommendations

- Keep the first consolidation round as the baseline: `spec / repo_audit / reproduction_plan` are already merged into `project_status.md`, and `review_criteria / review_checklist` are already merged into `review_standard.md`.
- Keep `runtime_*` and `comparison_*` docs as supporting docs.
- Continue concentrating phase audit docs under `docs/legacy/` and expose them through `legacy/README.md`.

## `GP3_R`

### Current Authoritative Spine

- [`GP3_R/README.md`](/F:/project/RSPPaperReplication/GP3_R/README.md)
- [`GP3_R/docs/README.md`](/F:/project/RSPPaperReplication/GP3_R/docs/README.md)
- [`GP3_R/docs/project_status.md`](/F:/project/RSPPaperReplication/GP3_R/docs/project_status.md)
- [`GP3_R/docs/review_standard.md`](/F:/project/RSPPaperReplication/GP3_R/docs/review_standard.md)
- [`GP3_R/docs/data_inventory.md`](/F:/project/RSPPaperReplication/GP3_R/docs/data_inventory.md)
- [`GP3_R/docs/result_schema.md`](/F:/project/RSPPaperReplication/GP3_R/docs/result_schema.md)
- [`GP3_R/docs/result_audit.md`](/F:/project/RSPPaperReplication/GP3_R/docs/result_audit.md)
- [`GP3_R/configs/README.md`](/F:/project/RSPPaperReplication/GP3_R/configs/README.md)
- [`GP3_R/scripts/README.md`](/F:/project/RSPPaperReplication/GP3_R/scripts/README.md)

### Supporting

- [`GP3_R/docs/comparison_plan.md`](/F:/project/RSPPaperReplication/GP3_R/docs/comparison_plan.md)
- [`GP3_R/docs/comparison_review_standard.md`](/F:/project/RSPPaperReplication/GP3_R/docs/comparison_review_standard.md)
- [`GP3_R/docs/source_alignment_audit.md`](/F:/project/RSPPaperReplication/GP3_R/docs/source_alignment_audit.md)

### Merge Candidates

- None in the public path after the current GP3_R consolidation

### Generated

- [`GP3_R/outputs/README.md`](/F:/project/RSPPaperReplication/GP3_R/outputs/README.md)
- [`GP3_R/artifacts/README.md`](/F:/project/RSPPaperReplication/GP3_R/artifacts/README.md)
- [`GP3_R/artifacts/checkpoints/README.md`](/F:/project/RSPPaperReplication/GP3_R/artifacts/checkpoints/README.md)
- [`GP3_R/artifacts/official/README.md`](/F:/project/RSPPaperReplication/GP3_R/artifacts/official/README.md)
- [`GP3_R/artifacts/tuning/README.md`](/F:/project/RSPPaperReplication/GP3_R/artifacts/tuning/README.md)

### Recommendations

- Keep the first consolidation round as the baseline: `spec / repo_audit / reproduction_plan` are already merged into `project_status.md`, and `review_criteria / review_checklist` are already merged into `review_standard.md`.
- Keep `source_alignment_audit.md` as a specialized supporting doc.

## `SEGAC_R`

### Current Authoritative Spine

- [`SEGAC_R/README.md`](/F:/project/RSPPaperReplication/SEGAC_R/README.md)
- [`SEGAC_R/docs/README.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/README.md)
- [`SEGAC_R/docs/project_status.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/project_status.md)
- [`SEGAC_R/docs/review_standard.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/review_standard.md)
- [`SEGAC_R/docs/data_inventory.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/data_inventory.md)
- [`SEGAC_R/docs/result_schema.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/result_schema.md)
- [`SEGAC_R/docs/result_audit.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/result_audit.md)
- [`SEGAC_R/configs/README.md`](/F:/project/RSPPaperReplication/SEGAC_R/configs/README.md)
- [`SEGAC_R/scripts/README.md`](/F:/project/RSPPaperReplication/SEGAC_R/scripts/README.md)

### Supporting

- [`SEGAC_R/docs/comparison_plan.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/comparison_plan.md)
- [`SEGAC_R/docs/comparison_review_standard.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/comparison_review_standard.md)

### Merge Candidates

- None in the public path after the current SEGAC_R consolidation

### Generated / Legacy

- [`SEGAC_R/outputs/README.md`](/F:/project/RSPPaperReplication/SEGAC_R/outputs/README.md)
- [`SEGAC_R/artifacts/README.md`](/F:/project/RSPPaperReplication/SEGAC_R/artifacts/README.md)
- [`SEGAC_R/artifacts/official/README.md`](/F:/project/RSPPaperReplication/SEGAC_R/artifacts/official/README.md)
- [`SEGAC_R/artifacts/tuning/README.md`](/F:/project/RSPPaperReplication/SEGAC_R/artifacts/tuning/README.md)

### Recommendations

- Keep the first consolidation round as the baseline: `spec / repo_audit / reproduction_plan` are already merged into `project_status.md`, and `review_criteria / review_checklist` are already merged into `review_standard.md`.
- Keep comparison docs as supporting docs instead of mixing them with flattened template docs.

## `FMA_R`

### Current Authoritative Spine

- [`FMA_R/README.md`](/F:/project/RSPPaperReplication/FMA_R/README.md)
- [`FMA_R/docs/README.md`](/F:/project/RSPPaperReplication/FMA_R/docs/README.md)
- [`FMA_R/docs/project_status.md`](/F:/project/RSPPaperReplication/FMA_R/docs/project_status.md)
- [`FMA_R/docs/review_standard.md`](/F:/project/RSPPaperReplication/FMA_R/docs/review_standard.md)
- [`FMA_R/docs/data_inventory.md`](/F:/project/RSPPaperReplication/FMA_R/docs/data_inventory.md)
- [`FMA_R/docs/result_schema.md`](/F:/project/RSPPaperReplication/FMA_R/docs/result_schema.md)
- [`FMA_R/docs/result_audit.md`](/F:/project/RSPPaperReplication/FMA_R/docs/result_audit.md)
- [`FMA_R/configs/README.md`](/F:/project/RSPPaperReplication/FMA_R/configs/README.md)
- [`FMA_R/scripts/README.md`](/F:/project/RSPPaperReplication/FMA_R/scripts/README.md)
- [`FMA_R/legacy/README.md`](/F:/project/RSPPaperReplication/FMA_R/legacy/README.md)

### Supporting

- [`FMA_R/docs/comparison_plan.md`](/F:/project/RSPPaperReplication/FMA_R/docs/comparison_plan.md)
- [`FMA_R/docs/comparison_review_standard.md`](/F:/project/RSPPaperReplication/FMA_R/docs/comparison_review_standard.md)

### Merge Candidates

- None in the public path after the current FMA_R consolidation

### Legacy / Generated

- [`FMA_R/outputs/README.md`](/F:/project/RSPPaperReplication/FMA_R/outputs/README.md)
- [`FMA_R/artifacts/README.md`](/F:/project/RSPPaperReplication/FMA_R/artifacts/README.md)
- [`FMA_R/artifacts/official/README.md`](/F:/project/RSPPaperReplication/FMA_R/artifacts/official/README.md)
- [`FMA_R/artifacts/tuning/README.md`](/F:/project/RSPPaperReplication/FMA_R/artifacts/tuning/README.md)

### Recommendations

- Keep the first consolidation round as the baseline: `spec / repo_audit / reproduction_plan` are already merged into `project_status.md`, and `review_criteria / review_checklist` are already merged into `review_standard.md`.
- In the next round, stop doing synonym-doc consolidation and focus on cleanup boundaries for `legacy/`, `outputs/`, and supporting docs.

## Original Repositories and Backup Directories

### External / Legacy

- [`CTD/README.md`](/F:/project/RSPPaperReplication/CTD/README.md)
- [`DDP/README.md`](/F:/project/RSPPaperReplication/DDP/README.md)
- [`FMA/README.md`](/F:/project/RSPPaperReplication/FMA/README.md)
- [`GP3/README.md`](/F:/project/RSPPaperReplication/GP3/README.md)
- [`GP3/Readme-python.md`](/F:/project/RSPPaperReplication/GP3/Readme-python.md)
- [`SEGAC/README.md`](/F:/project/RSPPaperReplication/SEGAC/README.md)

### Recommendations

- Keep original repositories and backup directories indexed only. Do not pull them into the current main-doc consolidation.
- Do not clean up document naming inside those directories during this round.

## Follow-Up Integration Priority

1. `docs/legacy/` and generated-Markdown boundary cleanup

## Next Actions

Based on this inventory, the next integration round should proceed in this order:

1. Move more legacy stage-audit documents into each project's `docs/legacy/`.
2. Continue excluding Markdown files under `outputs/`, `artifacts/`, and `comparison/outputs/` from the main documentation system explicitly.
