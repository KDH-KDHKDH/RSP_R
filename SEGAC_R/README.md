# SEGAC_R

`SEGAC_R` is the templated replication directory for `SE-GAC`.

Current status:

- established `docs/`, `configs/`, `artifacts/`, `scripts/`, and `src/segac_r/`
- provided formal entrypoints `scripts/run_single.py`, `scripts/run_batch.py`, and `scripts/run_matrix.py`
- unified layered YAML configs
- `run_matrix.py` now dispatches structured `single / batch` run configs and writes a matrix summary
- root-level legacy `run.py`, `test.py`, `config*.yaml`, `logs/`, and `checkpoints/` remain migration-audit assets only and are no longer formal entrypoints

For the consolidated index, read [`../docs/R_PROJECTS_INDEX.md`](/F:/project/RSPPaperReplication/docs/R_PROJECTS_INDEX.md). For the dataset guide, read [`docs/data_inventory.md`](/F:/project/RSPPaperReplication/SEGAC_R/docs/data_inventory.md).

## Environment

```bash
conda activate wangdao
python -V
pip install -r SEGAC_R/requirements.txt
```

## Formal Entrypoints

```bash
python SEGAC_R/scripts/run_single.py SEGAC_R/configs/runs/sioux_single_smoke.yaml
python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/sioux_batch_smoke.yaml
python SEGAC_R/scripts/run_matrix.py SEGAC_R/configs/runs/template_matrix_smoke.yaml
```

Comparison-ready entrypoints:

- `SEGAC_R/configs/runs/sioux_single_compare_cpu.yaml` as the fair-timing baseline
- `SEGAC_R/configs/runs/sioux_single_compare.yaml` as the best-effort hardware run

## Outputs

- formal results go to `artifacts/official/`
- formal logs go to `artifacts/official/logs/`
- formal checkpoints go to `artifacts/official/checkpoints/`
- `outputs/` remains a legacy compatibility path and is no longer the formal result root

## Data and Legacy

- Formal configs keep `dataset.csv_name` for stable naming, but current public `SiouxFalls` runs resolve `dataset.csv_path` to repository-root canonical `data/datasets/siouxfalls/edges.csv`.
- Shared benchmark adaptation: `SEGAC_R` now adapts repository benchmark `siouxfalls_shared_v1` from the tracked root canonical Sioux edges contract through the existing `MapInfo` CSV loader.
- [`origin_maps/`](/F:/project/RSPPaperReplication/SEGAC_R/origin_maps) remains a legacy reference dataset
- top-level `algo/` and `utils/` still serve the legacy training chain and wrapper layers and are not migrated hard in this round
- top-level `run.py`, `test.py`, and flat `config*.yaml` files are legacy audit entrypoints

## Tests

```bash
pytest -q SEGAC_R/tests/test_template_scaffold.py
pytest -q SEGAC_R/tests/test_template_entrypoints.py
pytest -q SEGAC_R/tests
pytest -q test_replication_layout.py
```

## Docs

- `docs/project_status.md`
- `docs/review_standard.md`
- `docs/result_schema.md`
- `docs/result_audit.md`
- `docs/comparison_plan.md`
- `docs/comparison_review_standard.md`
- `docs/data_inventory.md`

## Structured Logging

- formal entrypoints `scripts/run_single.py` and `scripts/run_batch.py` write logs through `src/segac_r/app/runlog.py`
- log format follows `DDP_R`: `[YYYY-MM-DD HH:MM:SS] event key=value ...`
- training events such as `warm_start`, `train`, `epoch_eval`, `checkpoint`, and `final` enter the formal log
- legacy `run.py` and `test.py` keep their original print behavior but are not part of the templated formal entrypoints
