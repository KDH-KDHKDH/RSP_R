# Chengdu 单时段最终收口报告

> 2026-04-12 更新：这份报告保留为历史 single-slot 收口记录。当前 Chengdu 主调参面已经切换到 few-OD `shared_eval_tuned5`，单 OD 只保留为 sanity。

## 0. Current status

This document is retained as the historical single-OD sanity report.
It should not be used as the primary Chengdu tuning or scientific comparison surface anymore.
The maintained rule is now:

- `single_slot` only checks dataflow and basic algorithm effect
- Chengdu tuning should move to a small shared multi-OD surface such as `weekday_peak + shared_eval_tuned5`

## 1. 最终结论

本轮已经完成三层交付：

1. `official` 公共面：7 个项目全部跑通，并生成 `chengdu_weekday_peak_single_slot_v1`
2. `tuned` 公共面：7 个项目全部完成受控调参、选定 winner，并生成 `chengdu_weekday_peak_single_slot_tuned_v1`
3. `final winner` 公共面：按最终 winner 选择规则聚合 7 个项目，并生成 `chengdu_weekday_peak_single_slot_final_v1`

因此，当前仓库已经具备一个完整的 `Chengdu weekday_peak single_slot` official / tuned / final 三层对照面。

## 2. 统一口径

- 时段：`weekday_peak`
- 场景目录：`data/datasets/chengdu/weekday_peak/`
- 单 OD：`shared_smoke` 的首个 OD，即 `1 -> 81`
- official benchmark：`chengdu_weekday_peak_single_slot_v1`
- tuned benchmark：`chengdu_weekday_peak_single_slot_tuned_v1`
- final benchmark：`chengdu_weekday_peak_single_slot_final_v1`

## 3. 调参原则

本轮调参遵循以下约束：

- 不改公共时段
- 不改公共单 OD
- 不通过提高评测样本数去刷分
- 只调每个项目自己的内部训练、求解或搜索参数

因此：

- `DDP_R` / `GP3_R` / `CTD_R` 继续固定 `zeta = 1.0`
- `SEGAC_R` / `FMA_R` / `GP4_R` / `GE_DDRL_R` 继续固定公共预算语义
- 调参仅围绕每个项目自己的训练轮数、搜索预算、收敛阈值、模型容量或 surrogate 内部预算

## 4. official vs tuned 对照

| 项目 | 指标 | official | tuned | 结论 |
| --- | --- | ---: | ---: | --- |
| `DDP_R` | `empirical_mean_std_objective` | 557.4949254781661 | 557.4949254781661 | 无提升，保持 official |
| `GP3_R` | `empirical_mean_std_objective` | 490.44548910704765 | 490.44548910704765 | 无提升，保持 official |
| `CTD_R` | `empirical_mean_std_objective` | 734.6885479678049 | 734.6885479678049 | 无提升，保持 official |
| `SEGAC_R` | `mean_score` | 0.3333333432674408 | 0.6666666865348816 | 明显提升，采用 tuned |
| `FMA_R` | `sota_lower_bound` | 0.23250636835923832 | 0.23250636835923832 | 指标持平，但 tuned 更快 |
| `GP4_R` | `empirical_sota_at_T` | 0.625 | 0.625 | 指标持平，但 tuned 略快 |
| `GE_DDRL_R` | `empirical_sota_at_T` | 0.25 | 0.25 | 指标持平，但 tuned 明显更快 |

## 5. winner 选择理由

### DDP_R

- 尝试了更严格的 `delta_pi / delta_z / max_policy_iterations / max_value_iterations`
- 主指标完全不变
- 耗时显著上升
- 最终保留 official 方案

### GP3_R

- 尝试了更宽松和更严格的 `gap_tolerance / max_iterations`
- 路径与主指标完全不变
- 耗时显著上升
- 最终保留 official 方案

### CTD_R

- 尝试了更长训练轮数与不同 `epsilon / alpha / beta / lambda` 组合
- 主指标完全不变
- 训练耗时上升
- 最终保留 official 方案

### SEGAC_R

- 候选 B 将 `mean_score` 从 `0.3333333432674408` 提升到 `0.6666666865348816`
- 这是本轮唯一明确改善主指标的项目
- 最终采用 tuned 方案

### FMA_R

- 增大 `K` 没有改善 `sota_lower_bound`
- 反而显著增加耗时
- 最终保留当前较小搜索预算的 tuned 方案

### GP4_R

- 增大 `backbone_sample_count` 或 `sampling_count` 没有提升 `empirical_sota_at_T`
- 更大的搜索预算还会进一步抬高耗时
- 最终采用当前更稳的 tuned 方案

### GE_DDRL_R

- 更大的训练配置没有带来主指标提升，且一组候选直接超时
- 候选 A 在相同主指标下显著缩短总耗时
- 最终采用 tuned 方案

## 6. comparison 结果

已成功生成：

### official

- `comparison/outputs/chengdu_weekday_peak_single_slot_v1.json`
- `comparison/outputs/chengdu_weekday_peak_single_slot_v1.csv`
- `comparison/outputs/chengdu_weekday_peak_single_slot_v1_manifest.json`
- `comparison/outputs/chengdu_weekday_peak_single_slot_v1_summary.json`
- `comparison/outputs/chengdu_weekday_peak_single_slot_v1_summary.csv`

### tuned

- `comparison/outputs/chengdu_weekday_peak_single_slot_tuned_v1.json`
- `comparison/outputs/chengdu_weekday_peak_single_slot_tuned_v1.csv`
- `comparison/outputs/chengdu_weekday_peak_single_slot_tuned_v1_manifest.json`
- `comparison/outputs/chengdu_weekday_peak_single_slot_tuned_v1_summary.json`
- `comparison/outputs/chengdu_weekday_peak_single_slot_tuned_v1_summary.csv`

### final winner

- `comparison/outputs/chengdu_weekday_peak_single_slot_final_v1.json`
- `comparison/outputs/chengdu_weekday_peak_single_slot_final_v1.csv`
- `comparison/outputs/chengdu_weekday_peak_single_slot_final_v1_manifest.json`
- `comparison/outputs/chengdu_weekday_peak_single_slot_final_v1_summary.json`
- `comparison/outputs/chengdu_weekday_peak_single_slot_final_v1_summary.csv`

这个输出已经可以像 `SiouxFalls` 一样，直接读项目摘要、指标、时间合同和近似边界；其中 `final winner` 轨道可直接作为当前 public single-slot 的最终 comparison 交付。

## 7. 必须保留的科学边界

- `GP3_R` 的 `Chengdu` 仍是 approximate public path，不等于论文原始 private full-covariance Chengdu 实验。
- `CTD_R` 当前 `Chengdu` 路径是 sparse demand + surrogate reference，不等于完整 paper-equivalent Chengdu demand contract。
- `FMA_R` 当前 `Chengdu` 路径使用 public LET surrogate baseline，不等于 upstream 原始 Chengdu baseline。
- 当前 comparison 轨道是单时段、单 OD、public surface；它是受控可审计的对齐面，不是最终 paper 全表。

## 8. 后续建议

如果继续推进，下一步不该再重复做 single-slot 调参，而应转入：

1. 设计更强的 paper-facing Chengdu surface，而不是继续停留在单 OD
2. 单独处理 `GP3_R`、`CTD_R`、`FMA_R` 的 public 近似边界写法
3. 在保持默认 benchmark 仍为 `SiouxFalls` 的前提下，维护 `Chengdu` official / tuned / final comparison 三个只读轨道
