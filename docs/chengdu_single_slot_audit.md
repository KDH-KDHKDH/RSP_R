# Chengdu 单时段审计日志

## 审计范围

本轮围绕 `guide.md` 的目标，对 7 个 `*_R` 项目执行了以下工作：

- 统一选定 `Chengdu weekday_peak` 作为当前单时段公共面。
- 统一单 OD 为 `shared_smoke` 的首个 OD：`1 -> 81`。
- 为 `DDP_R`、`GP3_R`、`CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 补齐或规范 `single_slot official` 正式配置。
- 跑通全部 7 个项目的正式 `run_single.py` 入口。
- 为 `comparison` 补充一个只读 `chengdu_weekday_peak_single_slot_v1` 聚合 track。

## 统一数据合同

当前统一使用：

- `data/datasets/chengdu/weekday_peak/edges.csv`
- `data/datasets/chengdu/weekday_peak/odlists.yaml`
- `data/datasets/chengdu/weekday_peak/demand.csv`

其中：

- `weekday_peak/edges.csv` 是当前统一场景切片。
- `odlists.yaml` 提供 `shared_smoke` 与 `shared_eval`。
- `demand.csv` 是当前维护中的稀疏 public demand 合同，服务于单时段 public path，不声称等价于论文原始全量 Chengdu demand contract。

## 项目级适配结论

### DDP_R

- 已补 `chengdu_weekday_peak_single_slot_official.yaml`
- 已成功运行
- 继续保持 `CTP + Monte Carlo evaluation` 语义

### GP3_R

- 已补 `chengdu_weekday_peak_single_slot_official.yaml`
- 已成功运行
- 继续保持 approximate public Chengdu 合同

### CTD_R

- 已补 `data/datasets/chengdu/weekday_peak/demand.csv`
- 已补 `chengdu_weekday_peak_single_slot_official.json`
- 运行时改为显式 `let_path_surrogate`
- 已成功运行
- 当前 public 边界：`sparse demand + surrogate reference`

### SEGAC_R

- 已补 `od_path` 可配置支持
- 已补 `chengdu_weekday_peak_single_slot_official.yaml`
- 已成功运行

### FMA_R

- 已补 `od_path` 可配置支持
- 已实现 `public_let_surrogate` baseline
- 已补 `chengdu_weekday_peak_single_slot_official.yaml`
- 已成功运行
- 当前 public 边界：`surrogate baseline`

### GP4_R

- 已补 `od_path` 可配置支持
- 已将 `map_name` 从 Sioux-only 放宽到 `chengdu`
- 已补 `chengdu_weekday_peak_single_slot_official.yaml`
- 已成功运行

### GE_DDRL_R

- 已补 `od_path` 可配置支持
- 已将 `dataset_mode` 从 `root_siouxfalls_canonical_edges` 放宽到 `root_chengdu_canonical_edges`
- 已补 `chengdu_weekday_peak_single_slot_official.yaml`
- 已成功运行

## comparison 审计结果

- 已新增 `comparison/configs/chengdu_weekday_peak_single_slot_v1.yaml`
- 已新增 `comparison/configs/benchmarks/chengdu_weekday_peak_single_slot_v1.yaml`
- 已成功生成：
  - `comparison/outputs/chengdu_weekday_peak_single_slot_v1.json`
  - `comparison/outputs/chengdu_weekday_peak_single_slot_v1.csv`
  - `comparison/outputs/chengdu_weekday_peak_single_slot_v1_manifest.json`
  - `comparison/outputs/chengdu_weekday_peak_single_slot_v1_summary.json`
  - `comparison/outputs/chengdu_weekday_peak_single_slot_v1_summary.csv`

说明：

- 仓库默认 `comparison/scripts/run_all_tracks.py` 仍保持 `SiouxFalls` 默认面。
- `Chengdu` 聚合轨道目前通过显式 track 配置单独运行，不替换仓库默认 benchmark。

## 本轮验证命令

已执行并通过的关键验证：

```bash
uv run python SEGAC_R/scripts/run_single.py SEGAC_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python FMA_R/scripts/run_single.py FMA_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python GP4_R/scripts/run_single.py GP4_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python GE_DDRL_R/scripts/run_single.py GE_DDRL_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python CTD_R/scripts/run_single.py CTD_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.json
uv run python DDP_R/scripts/run_single.py DDP_R/configs/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python GP3_R/scripts/run_single.py GP3_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml
uv run python -m pytest -q test_replication_layout.py
uv run python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py
```

## 审计结论

当前仓库已经从“只有 2 个项目能跑 Chengdu 单时段”推进到：

- 7 个项目全部保留 `Chengdu weekday_peak single_slot official` 补充入口；除 `DDP_R` 外，其余项目当前统一放在 `configs/legacy/`
- 7 个项目全部成功写出项目侧正式结果
- comparison 已具备对应的只读聚合 track

但仍需保留的科学边界：

- `GP3_R` 仍是 approximate public Chengdu path
- `CTD_R` 当前是 sparse demand + surrogate reference public path
- `FMA_R` 当前是 surrogate baseline public path
