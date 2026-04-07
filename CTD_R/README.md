# CTD_R

`CTD_R` is currently a hybrid template:

- Always use it as a lightweight template reference for `*_R` directories.
- Always keep the `CTD` `toy / small graph / Sioux Falls` assets as runnable examples.
- Always treat `CTD_R` as a repository-level consumer of the canonical root `siouxfalls` dataset for benchmark `siouxfalls_shared_v1`.
- Never treat `outputs/` as the current formal result directory. Write new results under `artifacts/`.

For the consolidated index, read [`../docs/R_PROJECTS_INDEX.md`](/F:/project/RSPPaperReplication/docs/R_PROJECTS_INDEX.md). For the dataset guide, read [`docs/data_inventory.md`](/F:/project/RSPPaperReplication/CTD_R/docs/data_inventory.md).

## Structure

```text
CTD_R/
  artifacts/
    official/
    tuning/
    logs/
  configs/
    scenarios/
    presets/
    runs/
    legacy/
  docs/
    legacy/
  outputs/
  scripts/
    legacy/
    run_single.py
    run_batch.py
    run_matrix.py
  src/ctd_r/
    algo/
    eval/
    app/
    legacy/
  tests/
```

## Environment

Run:

```bash
conda activate wangdao
python -V
```

Current verified Python range stays `>= 3.9`.

## Quick Start

1. Run toy smoke:

```bash
python CTD_R\scripts\run_single.py CTD_R\configs\runs\toy_smoke.json
```

2. Run small-graph smoke:

```bash
python CTD_R\scripts\run_single.py CTD_R\configs\runs\small_graph_smoke.json
```

3. Run Sioux Falls smoke:

```bash
python CTD_R\scripts\run_single.py CTD_R\configs\runs\sioux_smoke.json
```

4. Run a sweep:

```bash
python CTD_R\scripts\run_batch.py CTD_R\configs\runs\sioux_zeta_scan_smoke.json
```

5. Run the matrix wrapper:

```bash
python CTD_R\scripts\run_matrix.py CTD_R\configs\runs\template_matrix_smoke.json
```

## Reading Order

- Start with [`scripts/run_single.py`](/F:/project/RSPPaperReplication/CTD_R/scripts/run_single.py).
- Then read [`src/ctd_r/app/config.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/app/config.py).
- Then read [`src/ctd_r/app/runner.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/app/runner.py).
- Then read [`src/ctd_r/algo/td_learning.py`](/F:/project/RSPPaperReplication/CTD_R/src/ctd_r/algo/td_learning.py).

## Docs

- Template docs: [`docs/README.md`](/F:/project/RSPPaperReplication/CTD_R/docs/README.md)
- Project status: [`docs/project_status.md`](/F:/project/RSPPaperReplication/CTD_R/docs/project_status.md)
- Review standard: [`docs/review_standard.md`](/F:/project/RSPPaperReplication/CTD_R/docs/review_standard.md)
- Comparison plan: [`docs/comparison_plan.md`](/F:/project/RSPPaperReplication/CTD_R/docs/comparison_plan.md)
- Comparison review standard: [`docs/comparison_review_standard.md`](/F:/project/RSPPaperReplication/CTD_R/docs/comparison_review_standard.md)
- Dataset guide: [`docs/data_inventory.md`](/F:/project/RSPPaperReplication/CTD_R/docs/data_inventory.md)
- Config guide: [`configs/README.md`](/F:/project/RSPPaperReplication/CTD_R/configs/README.md)
- Script guide: [`scripts/README.md`](/F:/project/RSPPaperReplication/CTD_R/scripts/README.md)
- Legacy phase audits: [`docs/legacy`](/F:/project/RSPPaperReplication/CTD_R/docs/legacy)
