# 统一指标体系草案

## 1. 目标与适用范围

Always 将本文指标体系写成“统一比较协议”，而不是“逐项目各写一套口径”。
Always 先给一张总表，再按任务族拆分分表。
Always 将结果章节组织成 benchmark-first 结构，而不是按工程执行包平铺叙述。
Always 参考 `SEVAC` 一类论文的写法：先给 canonical benchmark 主对照，再给效率、补充审计和局部扩展场景。
Always 将 `GE_DDRL_R` 作为 `Universal` 核心代表。
Always 允许 `GE_DDRL_R` 以补报行进入 `SOTA`、`Mean-Std` 等其他分表，但不要把它改写成这些分表的主族项目。
Always 允许一个项目在总表中出现一次、在分表中出现一次主位置，并在其他任务族中只做补报或引用，不做重复主排名。
Never 将 `DDP_R` 按普通 `RSP` 与 `CTD_R / GP3_R / SEGAC_R / GP4_R / FMA_R / GE_DDRL_R` 做同口径单一排名。
Never 用一列总分把 `SOTA`、`Mean-Std`、`Bound`、`Universal`、`CTP` 强行压成同一目标。

当前实施顺序：

1. Always 先落地本文指标协议与结果展示模板。
2. Always 先改已经纳入 `comparison` 的五个样板项目：`CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R`。
3. Always 再把同一协议扩展到 `DDP_R` 与 `GP3_R`。
4. Always 最后再把 `Chengdu` 扩展结果表补齐。

---

## 2. 结果展示总原则

### 2.1 总表优先

Always 在论文第一个横向对比表中只展示“跨项目都能理解”的公共字段。
Always 让总表承担“导航”和“索引”作用，而不是最终结论表。
Always 在总表中保留项目的主任务族标签 `task_family`。
Never 在总表中给出一个混合总排名。

### 2.2 再拆任务族分表

Always 在总表之后按任务族拆出分表。
Always 将分表作为结论性分析的主载体。
Always 只在分表里讨论同一类目标的优劣。

建议的任务族分表顺序：

1. `SOTA`
2. `Mean-Std`
3. `Universal`
4. `Bound/Approximation`
5. `CTP`

### 2.3 项目只保留一个主族

Always 为每个项目指定一个主任务族：

- `SEGAC_R` -> `SOTA`
- `GP4_R` -> `SOTA`
- `CTD_R` -> `Mean-Std`
- `GP3_R` -> `Mean-Std`
- `GE_DDRL_R` -> `Universal`
- `FMA_R` -> `Bound/Approximation`
- `DDP_R` -> `CTP`

Always 允许项目补报其他族的可转化指标。
Never 因为项目“能补报”就把它转成另一个主族。

---

## 3. 论文总表协议

## 3.1 总表字段

Always 让总表固定为下列字段：

| 字段 | 含义 | 说明 |
| --- | --- | --- |
| `project` | 项目名 | 固定为 `*_R` |
| `task_family` | 主任务族 | `SOTA / Mean-Std / Universal / Bound/Approximation / CTP` |
| `primary_metric_name` | 主指标名 | 项目真正优化的目标 |
| `primary_metric_value` | 主指标值 | 当前正式实验或正式占位值 |
| `empirical_mean` | 经验均值 | 来自统一 rollout |
| `empirical_std` | 经验标准差 | 来自统一 rollout |
| `empirical_sota_at_T` | 经验准时到达率 | 对所有项目尽量补报 |
| `offline_time_s` | 离线成本 | 训练、拟合、预处理、求解前准备 |
| `online_time_s` | 在线成本 | 在线评估总耗时 |
| `decision_time_s` | 单次决策成本 | 单步决策或单次求解耗时 |
| `prior_knowledge` | 先验要求 | `none / samples / moments / covariance / traversability_prior / full_distribution` |
| `output_type` | 输出类型 | `a_priori_path / dynamic_policy / decision_list / policy_network / distribution_model` |
| `supports_unseen_destination` | 是否支持未见目的地 | 布尔列 |
| `supports_dynamic_policy` | 是否支持动态决策 | 布尔列 |
| `project_specific_metric_name` | 项目特有指标名 | 总表只保留一对 |
| `project_specific_metric_value` | 项目特有指标值 | 总表只保留一对 |

### 3.2 总表写作规则

Always 将总表写成“公共字段最小集合”。
Always 用布尔列表示泛化与动态能力，避免长文本说明占满表格。
Always 将 `prior_knowledge` 压缩成短标签。
Always 将 `project_specific_metric_name/value` 作为唯一公开的项目特有指标对。
Never 在总表中堆叠多个项目特有字段。

### 3.3 `GE_DDRL_R` 在总表中的处理

Always 将 `GE_DDRL_R` 的 `task_family` 写为 `Universal`。
Always 在总表中允许 `GE_DDRL_R` 暂时用当前公开任务锚点的主指标值作为 `primary_metric_value`。
Always 在正文中明确说明 `GE_DDRL_R` 的主分析位置是最后单列的 `Universal` 分表，而不是总表中的单一数字。
Never 用总表中的单一数值替代 `GE_DDRL_R` 的多任务能力说明。

---

## 4. 任务族分表协议

## 4.1 `SOTA` 分表

适用主项目：`SEGAC_R`、`GP4_R`

补报但不作为主排名：`GE_DDRL_R`

Always 固定这些字段：

- `project`
- `deadline_budget_T`
- `empirical_sota_at_T`
- `sota_curve_reference`
- `offline_time_s`
- `online_time_s`
- `decision_time_s`
- `output_type`
- `project_specific_metric_name`
- `project_specific_metric_value`

Always 将 success 定义固定为 `travel_time <= T`。
Always 对同一组 `T` 独立报值。
Never 只报一个 `T` 而没有说明预算集合。

## 4.2 `Mean-Std` 分表

适用主项目：`CTD_R`、`GP3_R`

补报但不作为主排名：`GE_DDRL_R`

Always 固定这些字段：

- `project`
- `zeta`
- `empirical_mean`
- `empirical_std`
- `empirical_mean_std_objective`
- `offline_time_s`
- `decision_time_s`
- `output_type`
- `project_specific_metric_name`
- `project_specific_metric_value`

Always 让 `empirical_mean` 与 `empirical_std` 来自同一批 rollout。
Always 报 `mu + zeta * sigma`。
Never 用不同 rollout 计算 `mean` 与 `std`。

## 4.3 `Universal` 分表

适用主项目：`GE_DDRL_R`

Always 固定这些字段：

- `project`
- `empirical_sota_at_T`
- `empirical_t_alpha`
- `empirical_mean_std_objective`
- `supports_unseen_destination`
- `supports_dynamic_policy`
- `distribution_quality_metric_name`
- `distribution_quality_metric_value`
- `offline_time_s`
- `online_time_s`
- `decision_time_s`

Always 在 `Universal` 分表里同时展示三类可转化任务指标。
Always 把 `GE_DDRL_R` 的多任务能力写成“统一分布建模后支持多目标”。
Never 将 `GE_DDRL_R` 退化成只看 `SOTA@T` 的普通项目。

## 4.4 `Bound/Approximation` 分表

适用主项目：`FMA_R`

Always 固定这些字段：

- `project`
- `bound_metric_name`
- `bound_metric_value`
- `empirical_real_metric_name`
- `empirical_real_metric_value`
- `bound_gap`
- `offline_time_s`
- `decision_time_s`
- `prior_knowledge`
- `project_specific_metric_name`
- `project_specific_metric_value`

Always 同时报 `bound` 与 `empirical` 真值。
Always 明确 gap。
Never 只报下界不报真实表现。

## 4.5 `CTP` 分表

适用主项目：`DDP_R`

Always 固定这些字段：

- `project`
- `uncertainty_contract`
- `empirical_mean`
- `empirical_std`
- `empirical_mean_std_objective`
- `competitive_ratio`
- `offline_time_s`
- `decision_time_s`
- `output_type`
- `project_specific_metric_name`
- `project_specific_metric_value`

Always 明确 `DDP_R` 的问题包含 edge traversability uncertainty。
Always 将 `competitive_ratio` 作为 `CTP` 族的重要扩展指标。
Never 把 `DDP_R` 直接塞进普通 `Mean-Std` 主排名。

---

## 5. 统一实验协议

## 5.1 数据与任务设定

Always 统一：

- 网络
- OD 集合
- train / val / test 划分
- rollout 次数
- `T` 集合
- `zeta` 集合
- `alpha` 集合

Always 先以 `Sioux Falls` 作为当前正式共享基线。
Always 以 `Anaheim` 作为当前正文第二主测试面。
Always 将 `Chengdu` 视为部分算法的补充 benchmark 数据族。
Never 在 `Chengdu` 未补齐前虚构完整七算法扩展结果表和结论。

## 5.2 时间字段口径

Always 将时间拆成：

- `offline_time_s`
- `online_time_s`
- `decision_time_s`

Always 将训练、拟合、预处理并入 `offline_time_s`。
Always 将在线 rollout 或在线评估并入 `online_time_s`。
Always 让 `decision_time_s` 表示单步决策或单次解算成本。
Never 只报一个混合总时间。

## 5.3 训练型项目附加协议

适用：`CTD_R`、`SEGAC_R`、`GE_DDRL_R`

Always 补报：

- `episodes_ran`
- `train_time_s`
- `episodes_to_target`
- `seed_count`
- `mean ± std over seeds`

Never 只报最好一次结果。

## 5.4 规划型项目附加协议

适用：`GP3_R`、`GP4_R`、`FMA_R`、`DDP_R`

Always 补报：

- 单 `OD` 求解时间
- 单步在线重规划时间
- 是否需要预处理
- 预处理是否并入 `offline_time_s`

## 5.5 近似法附加协议

适用：`FMA_R`

Always 同时报：

- 代理目标
- 真实经验表现
- 二者 gap

## 5.6 写作占位规则

Always 允许未补齐项目写成“字段已定义，数值待补”。
Always 允许先给表头、不给数值。
Never 因为表格先行设计就提前虚构结果。

---

## 6. 七个项目的指标卡

## 6.1 `CTD_R`

### 主族定位

- 主任务族：`Mean-Std`
- 输出类型：`policy_network`
- 先验要求：`samples`

### 总表必报

- `primary_metric_name = empirical_mean_std_objective`
- `primary_metric_value = empirical_mu_plus_zeta_sigma`
- `empirical_mean`
- `empirical_std`
- `empirical_sota_at_T`
- `offline_time_s`
- `online_time_s`
- `decision_time_s`
- `supports_dynamic_policy = true`
- `supports_unseen_destination = false/待证实`
- `project_specific_metric_name = episodes_ran`

### `Mean-Std` 分表必报

- `zeta`
- `empirical_mean`
- `empirical_std`
- `empirical_mean_std_objective`
- `episodes_to_target`
- `train_time_s`

### 当前样板项目修改方向

Always 将 `CTD_R` 的 project-side benchmark report 从“只公开 `on_time_rate`”扩展为“公开 `Mean-Std` 主指标 + `SOTA` 补充指标”。
Always 在 report 中补出 `empirical_mean`、`empirical_std`、`empirical_mean_std_objective`。
Always 保留 `on_time_rate` 作为补报字段，而不是继续充当 CTD 的论文主指标。
Always 将 `episodes_ran`、`episodes_to_target`、`train_time_s` 进入公共可读字段。
Never 让论文把 `CTD_R` 误写成纯 `SOTA` 算法。

## 6.2 `SEGAC_R`

### 主族定位

- 主任务族：`SOTA`
- 输出类型：`policy_network`
- 先验要求：`samples`

### 总表必报

- `primary_metric_name = empirical_sota_at_T`
- `primary_metric_value = empirical_sota_at_T`
- `empirical_mean`
- `empirical_std`
- `offline_time_s`
- `online_time_s`
- `decision_time_s`
- `supports_dynamic_policy = true`
- `supports_unseen_destination = 待证实`
- `project_specific_metric_name = sample_efficiency`

### `SOTA` 分表必报

- `deadline_budget_T`
- `empirical_sota_at_T`
- `sota_curve_reference`
- `train_time_s`
- `episodes_ran`
- `best_metric`

### 当前样板项目修改方向

Always 保持 `SEGAC_R` 的主任务族为 `SOTA`。
Always 在 report 中继续保留 `on_time_rate`，并将其明确定义为 `empirical_sota_at_T`。
Always 补出 success curve 引用、样本效率字段和学习成本字段。
Always 将 `best_metric`、`episodes_ran`、训练方差控制效果转成论文可引用字段。
Never 只保留一个 batch 平均成功率而不报告学习成本。

## 6.3 `FMA_R`

### 主族定位

- 主任务族：`Bound/Approximation`
- 输出类型：`a_priori_path`
- 先验要求：`moments`

### 总表必报

- `primary_metric_name = sota_lower_bound`
- `primary_metric_value = sota_lower_bound`
- `empirical_mean`
- `empirical_std`
- `empirical_sota_at_T`
- `offline_time_s`
- `decision_time_s`
- `supports_dynamic_policy = false`
- `supports_unseen_destination = false`
- `project_specific_metric_name = bound_gap`

### `Bound/Approximation` 分表必报

- `bound_metric_name = sota_lower_bound`
- `bound_metric_value`
- `empirical_real_metric_name = empirical_sota_at_T`
- `empirical_real_metric_value`
- `bound_gap`
- `prior_knowledge = moments`

### 当前样板项目修改方向

Always 将 `FMA_R` 的论文主指标从当前公共层的 `on_time_rate` 纠正为 `sota_lower_bound`。
Always 在 report 中同时保留 `empirical_sota_at_T` 作为真实经验表现。
Always 显式写出 `bound_gap = empirical_sota_at_T - sota_lower_bound`。
Always 将 `prob_true`、`g_delay_bound`、`on_time_lower` 收束成一组论文可读的 bound 字段。
Never 在论文总表里把 `FMA_R` 写成和 `SEGAC_R / GP4_R` 完全同语义的 `SOTA` 项目。

## 6.4 `GP4_R`

### 主族定位

- 主任务族：`SOTA`
- 输出类型：`dynamic_policy`
- 先验要求：`covariance`

### 总表必报

- `primary_metric_name = empirical_sota_at_T`
- `primary_metric_value = empirical_sota_at_T`
- `empirical_mean`
- `empirical_std`
- `offline_time_s`
- `online_time_s`
- `decision_time_s`
- `supports_dynamic_policy = true`
- `supports_unseen_destination = false/待证实`
- `project_specific_metric_name = proactive_gain`

### `SOTA` 分表必报

- `deadline_budget_T`
- `empirical_sota_at_T`
- `decision_time_s`
- `replan_or_proactive_gain`
- `backbone_sample_count`

### 当前样板项目修改方向

Always 保持 `GP4_R` 的主指标为 `empirical_sota_at_T`。
Always 在 report 中增加能够区分“预算放宽收益”和“策略主动性收益”的字段。
Always 将 `backbone_sample_count` 作为当前阶段最小可公开 project-specific 指标。
Always 为后续加入 `proactive_gain` 或“相对 shortest path 的策略差异”预留字段。
Never 让论文把当前 `GP4_R` 的提升直接写成“GP4 主动决策显著优于 shortest path”，除非项目侧报告已经给出对应证据。

## 6.5 `GE_DDRL_R`

### 主族定位

- 主任务族：`Universal`
- 输出类型：`distribution_model`
- 先验要求：`samples`

### 总表必报

- `primary_metric_name = universal_anchor_metric`
- `primary_metric_value = 当前任务锚点值`
- `empirical_mean`
- `empirical_std`
- `empirical_sota_at_T`
- `offline_time_s`
- `online_time_s`
- `decision_time_s`
- `supports_unseen_destination = 待证实/按实验写`
- `supports_dynamic_policy = true`
- `project_specific_metric_name = distribution_quality`

### `Universal` 分表必报

- `empirical_sota_at_T`
- `empirical_t_alpha`
- `empirical_mean_std_objective`
- `distribution_quality_metric_name`
- `distribution_quality_metric_value`
- `supports_unseen_destination`
- `supports_dynamic_policy`

### 当前样板项目修改方向

Always 将 `GE_DDRL_R` 作为单独的 `Universal` 核心代表。
Always 在 project-side report 中补出三类任务指标，而不是只保留 `on_time_rate`。
Always 把“完整分布学习能力”和“未见目的地泛化能力”拆成可单独引用的字段。
Always 允许总表暂时用当前任务锚点值，但在论文正文中明确 `Universal` 分表才是权威位置。
Never 把 `GE_DDRL_R` 改写成 `SOTA` 或 `Mean-Std` 的主族项目。

## 6.6 `DDP_R`

### 主族定位

- 主任务族：`CTP`
- 输出类型：`decision_list`
- 先验要求：`traversability_prior`

### 总表必报

- `primary_metric_name = empirical_mean_std_objective`
- `primary_metric_value = empirical_mu_plus_zeta_sigma`
- `empirical_mean`
- `empirical_std`
- `empirical_sota_at_T = 可选补报`
- `offline_time_s`
- `decision_time_s`
- `supports_dynamic_policy = true`
- `supports_unseen_destination = false`
- `project_specific_metric_name = competitive_ratio`

### `CTP` 分表必报

- `uncertainty_contract`
- `empirical_mean`
- `empirical_std`
- `empirical_mean_std_objective`
- `competitive_ratio`
- `ddp_mean_policy_iterations`

### 后续纳入方向

Always 把 `DDP_R` 明确写成 `CTP` 项目，而不是普通 `RSP` 项目。
Always 在论文总表里保留其 `task_family = CTP` 标记。
Always 将 `competitive_ratio` 和 `ddp_mean_policy_iterations` 作为首选 project-specific 指标。
Always 在纳入论文主表前先稳定 shared `SiouxFalls` project-side report。
Never 在 `Chengdu` canonical data 未完成前把 `DDP_R` 的 Chengdu 结果写成正式统一表。

## 6.7 `GP3_R`

### 主族定位

- 主任务族：`Mean-Std`
- 输出类型：`a_priori_path`
- 先验要求：`covariance`

### 总表必报

- `primary_metric_name = empirical_mean_std_objective`
- `primary_metric_value = empirical_mu_plus_zeta_sigma`
- `empirical_mean`
- `empirical_std`
- `empirical_sota_at_T = 补报`
- `offline_time_s`
- `decision_time_s`
- `supports_dynamic_policy = false`
- `supports_unseen_destination = false`
- `project_specific_metric_name = optimality_gap`

### `Mean-Std` 分表必报

- `zeta`
- `empirical_mean`
- `empirical_std`
- `empirical_mean_std_objective`
- `optimality_gap`
- `solve_time`

### 后续纳入方向

Always 将 `GP3_R` 作为解析/规划型 `Mean-Std` 方法。
Always 在 project-side report 中补出 `empirical_mean`、`empirical_std`、`empirical_mean_std_objective`。
Always 将 `optimality_gap / duality_gap / relative_gap` 收束成一组论文可见字段。
Always 在纳入 shared sample 前先稳定 project-side shared batch benchmark report。
Never 把当前近似 Chengdu 路径写成正式最终比较结论。

---

## 7. 第一阶段需要先改的五个样板项目

Always 按以下优先顺序实施项目侧改造：

1. `FMA_R`
2. `CTD_R`
3. `GE_DDRL_R`
4. `SEGAC_R`
5. `GP4_R`

推荐原因：

- `FMA_R` 当前“公共层是 `on_time_rate`、论文主指标应是 `lower bound`”的错位最明显，应最先纠正。
- `CTD_R` 当前主目标与公共指标错位明显，应尽快补出 `Mean-Std` 主指标。
- `GE_DDRL_R` 需要尽快补出 `Universal` 三任务指标块，否则论文里只能写成普通 `SOTA` 行。
- `SEGAC_R` 已经最接近 `SOTA` 族目标，主要缺学习成本和 success curve 引用。
- `GP4_R` 需要补的是“主动性证据”，而不是先改主指标语义。

---

## 8. `Chengdu` 的当前写法限制

Always 在新指标体系里为 `Chengdu` 预留字段与分表结构。
Always 将 `Chengdu` 结果写成“部分算法补充 benchmark”而不是“正文主测试面”。
Always 只允许写：

- `chengdu_scenario_name`
- `chengdu_data_source`
- `chengdu_covariance_mode`
- `chengdu_contract_note`

Always 将 `chengdu_scenario_name` 限制为：

- `weekday_peak`
- `weekday_offpeak`
- `weekend_peak`
- `weekend_offpeak`

Never 在当前阶段写死 `Chengdu` 的完整七算法扩展结果表、统计图和跨数据集结论。

---

## 9. 最小结论

Always 让论文先给一张总表，再按任务族拆分分表。
Always 用总表做索引，用分表做结论。
Always 让每个项目只保留一个主任务族。
Always 让五个样板项目先把 project-side report 从“只有公共 comparison 指标”升级成“公共字段 + 主任务指标 + 一对项目特有指标”。
Never 在新指标体系落地前提前写死 `Chengdu` 结果。
