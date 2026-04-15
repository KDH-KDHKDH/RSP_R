# Chengdu `shared_eval_tuned5` 主面对齐状态

## 1. 口径

- 主调参面：`data/datasets/chengdu/weekday_peak/odlists.yaml -> shared_eval_tuned5`
- 评测 OD 数：`5`
- 单 OD `shared_smoke`：只保留为数据流和算法基本效果 sanity
- 当前仓库里真正面向后续 Chengdu 补充调参的入口：`*_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.*`（`DDP_R` 仍保留顶层正式历史入口）

## 2. 已补齐的配置入口

- `DDP_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml`
- `GP3_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml`
- `CTD_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.json`
- `SEGAC_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml`
- `FMA_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml`
- `GP4_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml`
- `GE_DDRL_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml`

仓库级 comparison scaffold：

- `comparison/configs/chengdu_weekday_peak_tuned5_v1.yaml`
- `comparison/configs/benchmarks/chengdu_weekday_peak_tuned5_v1.yaml`

注意：

- 这两个 comparison 配置已经就位，但当前回合没有产出完整 7 项目 report 集，因此还不能直接生成最终 `comparison/outputs/chengdu_weekday_peak_tuned5_v1.*`。

## 3. 已完成的项目侧结果

### DDP_R

- report: `DDP_R/artifacts/official/benchmarks/chengdu_weekday_peak_tuned5_v1/chengdu_weekday_peak_tuned5_official/benchmark_report.json`
- primary metric: `empirical_mean_std_objective = 2660.6275521660623`
- total time: `119.97656951472163s`

### GP3_R

- report: `GP3_R/artifacts/official/benchmarks/chengdu_weekday_peak_tuned5_v1/chengdu_weekday_peak_tuned5_official/benchmark_report.json`
- primary metric: `empirical_mean_std_objective = 2138.471418853606`
- total time: `2656.9687181422487s`

## 4. 当前阻塞

本轮没有把其余 5 个项目跑完，不是配置缺失，而是 Chengdu few-OD 主面在这台新环境上的 wall-clock 明显高于 single-slot sanity 面。

已确认的重耗时证据：

- `GE_DDRL_R` 的旧 `shared_eval_tuned5` 单 pair 日志里，`1 -> 81` 曾出现 `total_time_s = 3054.116102886386`、`3962.656810433604`、`4253.425143572502`
- `GP4_R` 的旧 `shared_eval_tuned5` 单 pair 日志里，`1 -> 81` 曾出现 `total_time_s = 3511.5278740441427`、`4397.350270407274`

这说明：

- `GE_DDRL_R` 和 `GP4_R` 不能在当前回合内靠“直接全跑 5 OD”收口
- `CTD_R`、`SEGAC_R`、`FMA_R` 的 few-OD batch 也比 single-slot 慢得多，需要作为长跑任务处理

## 5. 下一步建议

按当前仓库状态，继续推进 Chengdu 正式 comparison 时应遵循：

1. 保持 `single_slot` 只做 sanity，不再用它做 winner 选择
2. 以 `chengdu_weekday_peak_tuned5_official` 作为统一 few-OD 主入口
3. 优先串行长跑 `CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R`
4. 七个项目侧 `benchmark_report.json` 都落盘后，再执行：

```bash
.venv/bin/python comparison/scripts/run_all_tracks.py comparison/configs/chengdu_weekday_peak_tuned5_v1.yaml
```

## 6. 当前结论

- 单 OD Chengdu 已经不再适合作为调参面，只适合 sanity
- few-OD 主面对齐已经在配置和文档层完成
- `DDP_R` 与 `GP3_R` 已在新主面上落地
- 其余五个项目需要长跑窗口，当前回合未形成完整 7 项目 final comparison
