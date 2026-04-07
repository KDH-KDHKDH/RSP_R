# GP3_R Configs

- Always keep dataset and OD definitions under `configs/scenarios/`.
- Always keep algorithm defaults under `configs/presets/`.
- Always keep run mode, output path, and scenario references under `configs/runs/`.
- Always merge config layers as `scenario < preset < run`.

## Public Scenarios

- `scenarios/simple_parallel_smoke.yaml`
- `scenarios/sioux_public_smoke.yaml`
- `scenarios/siouxfalls_shared_v1.yaml`
- `scenarios/chengdu_weekend_offpeak_stub.yaml`
- `scenarios/chengdu_weekend_peak_stub.yaml`
- `scenarios/chengdu_weekday_offpeak_stub.yaml`
- `scenarios/chengdu_weekday_peak_stub.yaml`

## Public Runs

- `runs/simple_smoke.yaml`
- `runs/sioux_smoke.yaml`
- `runs/sioux_batch_smoke.yaml`
- `runs/siouxfalls_shared_smoke.yaml`
- `runs/siouxfalls_shared_batch.yaml`
- `runs/siouxfalls_shared_matrix.yaml`
- `runs/chengdu_weekday_peak_stub.yaml`
- `runs/template_matrix_smoke.yaml`

Shared public adapter contract:

- `scenario = siouxfalls_shared_v1`
- `dataset_mode = gp3_public_mat_with_shared_od_adapter`
- `graph source = GP3 public Sioux .mat assets`
- `od source = ../../../comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`

## Comparison Runs

- `runs/chengdu_compare_zeta_1.yaml`
- `runs/chengdu_compare_zeta_5.yaml`
- `runs/chengdu_compare_zeta_10.yaml`

Current Chengdu comparison runs intentionally stay approximate:

- graph structure comes from `GP3/chengdu_mapA.mat`
- edge moments come from `DDP/experiment/*.xlsx`
- `covariance_strategy = diagonal_from_sigma`
- results must therefore expose `dataset_mode = chengdu_stub_from_ddp_xlsx` and `covariance_mode = diagonal_from_sigma`

## Runtime Config

- Always keep runtime settings under `runtime.checkpoint` and `runtime.resume`.
- Always keep checkpoint disabled unless a `single` run needs resume support.
- Always write checkpoint snapshots to `artifacts/checkpoints/`.
- Never enable runtime checkpoint or runtime resume for `batch` or `matrix`.
