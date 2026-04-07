# GP3_R Data Inventory

## Canonical Sources

- Public source-aligned assets under [`../../GP3`](/F:/project/RSPPaperReplication/GP3)
- Chengdu approximate edge tables under [`../../DDP/experiment`](/F:/project/RSPPaperReplication/DDP/experiment)

## Active Scenario Inputs

Public Sioux scenario:

- `GP3/mu.mat`
- `GP3/covSigma.mat`
- `GP3/func_sioux_Amap.m`
- `comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`

Chengdu approximate scenarios:

- `GP3/chengdu_mapA.mat`
- `DDP/experiment/Chengdu-*.xlsx`

## Format

- MATLAB `.mat` files for incidence, mean, and covariance statistics
- `.xlsx` edge tables reused from `DDP/experiment/`
- Dataset selection and approximation strategy are declared under `configs/scenarios/*.yaml`

## Notes

- Sioux uses public source-aligned assets.
- Shared `SiouxFalls` runs keep the public GP3 topology and covariance assets but switch to the repository benchmark name `siouxfalls_shared_v1` and repository-level OD definitions.
- Chengdu is currently an approximate path: graph structure comes from `GP3/chengdu_mapA.mat`, while mean and diagonal covariance are derived from `DDP/experiment/*.xlsx`.
- `outputs/` is a compatibility directory only and is not a canonical data root.
