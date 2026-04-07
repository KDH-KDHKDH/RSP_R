# GP3_R Project Status

## Scope

- Always keep [`../GP3`](/F:/project/RSPPaperReplication/GP3) as the source-repo audit asset.
- Always treat `GP3_R/` as the independent Python reproduction workspace for the `GP3` main algorithm.
- Always implement the `GP3` main algorithm only.
- Always audit both the MATLAB and Python source chains from the public repo.
- Never describe the current stage as a full reproduction of the private Chengdu full-covariance setting.

## Public Entrypoints

- `scripts/run_single.py`
- `scripts/run_batch.py`
- `scripts/run_matrix.py`

## Config Contract

- Always use `scenario < preset < run`.
- Always fix `dataset.kind`, default OD settings, and optional `od_pairs` at the scenario layer.
- Always fix `source_entrypoints`, `source_alignment_mode`, `source_map_id`, and `source_dataset_name` at the scenario layer.
- Always fix `zeta`, `gap_tolerance`, `max_iterations`, and `solver_backend` at the preset layer.
- Always fix execution mode and output paths at the run layer.

## Source Responsibilities

- `algo/gp3.py`: GP3 main loop, QP subproblem, path recovery, and source-style fallback boundaries.
- `eval/io.py`: public dataset loading for `simple_parallel` and `gp3_source_dataset`.
- `eval/network.py`: graph, shortest-path helpers, simple-path enumeration, and path metrics.
- `eval/metrics.py`: `objective_value`, `let_cost`, `competitive_ratio`, and batch summaries.
- `app/config.py`: config merge, path resolution, and mode validation.
- `app/runner.py`: single, batch, and matrix execution plus result persistence.

## Output Contract

- Always write accepted public outputs to `artifacts/official/`.
- Always write comparison and tuning outputs to `artifacts/tuning/`.
- Always write runtime logs to `artifacts/logs/`.
- Never write new public results to `outputs/`.
- Always mark current Chengdu outputs as diagonal-covariance approximations rather than original paper full-covariance results.

## Source Repository Audit

Paper facts confirmed from the public source boundary:

- paper title: `GP3: Gaussian Process Path Planning for Reliable Shortest Path in Transportation Networks`
- public repo URL: `https://github.com/scott0793-debug/GP3`
- local audited source snapshot: commit `e8e5701774c9cafc12e0ceafaa45647d81aeb798`

Public source repository facts:

- [`../GP3`](/F:/project/RSPPaperReplication/GP3) contains both MATLAB and Python code
- public MATLAB entrypoints include `main_sioux_network.m` and `main_chengdu_time.m`
- public Python chain includes `GP3.py`, `SP.py`, `SG.py`, `LR.py`, and [`Readme-python.md`](/F:/project/RSPPaperReplication/GP3/Readme-python.md)
- `func.py::Map.generate_real_map()` maps `map_id = 0..7` to named source datasets

Confirmed public gaps:

- the repo README explicitly notes that some graph and travel-time statistics are too large to publish directly
- the current public repo cannot fully reproduce the original Chengdu experiments by clone alone
- the public source snapshot includes `chengdu_mapA.mat` graph structure, but not the full Chengdu `mu/cov` statistics needed for the paper setting
- the current workspace uses [`../DDP/experiment/*.xlsx`](/F:/project/RSPPaperReplication/DDP/experiment) to build an auditable Chengdu approximation

## Reproduction Boundary

Current implemented scope:

1. public `single / batch / matrix` entrypoints
2. public loaders for `simple_parallel` and `gp3_source_dataset(map_id=0)`
3. implemented `GP3` main algorithm, minimum-variance path helpers, QP subproblem, and public exact fallback on small graphs
4. Chengdu approximate scenarios derived from `DDP/experiment/*.xlsx` with diagonal covariance generated from the `Sigma` column
5. formal result schema plus source-trace and dataset-option fields

Next-step boundary:

1. audit MATLAB and Python source-result alignment on shared public Sioux examples
2. upgrade Chengdu from diagonal covariance to full covariance only if original statistics become available
3. keep `SP / SG / LR` outside the current GP3 mainline until a dedicated alignment pass is scheduled

## Current Status

- Current rating: `Partial Reproduction`
- Public comparison status: included in the repository-level `routing track`
- Current Chengdu comparison contract:
  - `scenario = chengdu_weekday_peak_stub`
  - `dataset_mode = chengdu_stub_from_ddp_xlsx`
  - `covariance_mode = diagonal_from_sigma`
  - `evaluation_contract = single_stage_solve_only`
  - `time_contract = offline_equals_total`

## Reading Path

- Start with [`README.md`](/F:/project/RSPPaperReplication/GP3_R/README.md)
- Then [`docs/result_schema.md`](/F:/project/RSPPaperReplication/GP3_R/docs/result_schema.md)
- Then [`docs/result_audit.md`](/F:/project/RSPPaperReplication/GP3_R/docs/result_audit.md)
- Then [`docs/source_alignment_audit.md`](/F:/project/RSPPaperReplication/GP3_R/docs/source_alignment_audit.md) for source-chain details
