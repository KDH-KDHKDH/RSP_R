# 毕业设计实验细化规划

本文档用于把当前仓库状态落实为“可执行、可写入论文、可验收”的测试计划。

当前规划日期：`2026-04-14`

## 1. 规划前提

- 论文题目已调整为“机器人可靠导航算法实现与测试”。
- 论文需要逐篇介绍 7 篇论文，并逐个说明 7 个算法在当前仓库中的实现与测试。
- 当前仓库已有 7 个维护中的 `*_R` 项目：
  - `DDP_R`
  - `CTD_R`
  - `GP3_R`
  - `SEGAC_R`
  - `FMA_R`
  - `GP4_R`
  - `GE_DDRL_R`
- 当前论文主测试面固定为：
  - `SiouxFalls`
  - `Anaheim`
- `Chengdu` 当前调整为部分算法补充 benchmark 面：
  - `single_slot`：历史 checkpoint
  - `shared_eval_tuned5`：当前 few-OD 调参与异常定位面
  - `shared_eval_100`：部分算法正式补充面

## 1.1 benchmark 组织参考

本文的结果章节不按“工程执行包列表”来写，而按 benchmark-first 的论文组织方式来写。

当前 benchmark 组织参考：

- 参考 [`SEVAC_Sample_Efficient_Variational_Actor_Critic_for_Reliable_Navigation_Learning_in_Uncertain_Topological_Networks.pdf`](SEVAC_Sample_Efficient_Variational_Actor_Critic_for_Reliable_Navigation_Learning_in_Uncertain_Topological_Networks.pdf) 的主 benchmark 写法，把 canonical network benchmark 放在正文核心位置。
- 主结果先围绕 `SiouxFalls` 与 `Anaheim` 两个 canonical benchmark 面展开，再补效率、能力边界和 supplementary audit。
- `Chengdu` 不再要求七算法齐头并进地组成正文 headline benchmark，而是只接纳已经具备可信公共路径和正式证据的算法，作为补充 benchmark 进入第 7 章。
- 纸面上优先展示“总表 + 分任务族分表 + 效率/边界说明”，而不是把 `EP0 ~ EP6` 当成正文标题直接展开。

## 2. 毕业设计测试目标

本文测试部分不追求“七个算法混合总排名”，而是回答以下 5 个研究问题。

### 2.1 RQ1：7 个算法是否都已在统一环境中实现并可运行

关注点：

- 是否都具备统一正式入口
- 是否都能产出正式结果与 benchmark report
- 是否都能通过结构与比较层测试

### 2.2 RQ2：在 `SiouxFalls` 上，7 个算法的测试结果呈现出什么差异

关注点：

- 不同任务族算法的主指标差异
- 不同输出形式与先验要求的差异
- 基础 benchmark 上的能力分层

### 2.3 RQ3：在 `Anaheim` 上，算法能否从小规模网络扩展到中等规模网络

关注点：

- 统一实现是否仍然成立
- 测试开销是否显著变化
- 算法边界是否更明显

### 2.4 RQ4：统一实现之后，哪些算法差异必须保留

关注点：

- 模型驱动与学习驱动差异
- 动态策略与静态路径差异
- 近似/通用/风险语义差异
- 设备契约差异

### 2.5 RQ5：`Chengdu` 扩展测试目前能提供哪些补充证据

关注点：

- 哪些算法已经具备城市级扩展结果
- 哪些结果仍处于 checkpoint 或 tuned 阶段
- 当前近似边界与未完成项是什么

## 3. 数据集与测试面策略

### 3.1 正文主测试面

- `SiouxFalls`
  - 角色：基础测试面
  - 用途：验证 7 个算法在统一环境中都能完成实现与测试
- `Anaheim`
  - 角色：规模扩展测试面
  - 用途：验证算法在更大网络上的实现稳定性与测试表现

### 3.2 部分算法补充 benchmark 面

- `Chengdu`
  - 角色：补充 benchmark 面
  - 用途：用于展示部分算法在城市级数据上的补充实验与当前公开路径边界

写作规则：

- 第 6 章必须覆盖 `SiouxFalls` 与 `Anaheim`。
- 第 7 章才展开 `Chengdu`。
- 若 `Chengdu` 未完全收口，允许只保留已完成算法子节与占位，不影响正文主线。

## 4. 论文 benchmark 组织与执行包

当前建议把执行任务组织为 7 个包，但论文落文时不直接照搬这 7 个包，而采用 benchmark-first 映射。

纸面映射规则：

- 主 benchmark：`EP1 + EP2`
- supplementary audit 与执行合法性说明：`EP0 + EP3`
- `Chengdu` 补充 benchmark：`EP4 + EP5 + EP6`

因此，`EP0 ~ EP6` 是执行包，不是正文章节标题。

### 4.1 EP0：系统正确性与执行边界验证

目标：

- 证明统一仓库不是纸面组织，而是可运行环境

内容：

- 仓库结构检查
- comparison 只读聚合检查
- 正式入口与正式产物目录检查
- 共享数据层与数据适配检查

最小证据：

- `uv run python -m pytest -q test_replication_layout.py`
- `uv run python -m pytest -q comparison/tests/test_catalog.py comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py`

论文用途：

- 第 3 章与第 5 章的工程基础与测试合法性说明
- 第 6 章结果前的执行边界验证

### 4.2 EP1：`SiouxFalls` 七算法主 benchmark

目标：

- 给出 7 个算法在基础 benchmark 上的第一组主结果

参与项目：

- `DDP_R`
- `CTD_R`
- `GP3_R`
- `SEGAC_R`
- `FMA_R`
- `GP4_R`
- `GE_DDRL_R`

正式入口：

- 各项目 `sioux_shared_*batch*` maintained config
- 不再维护仓库级一键入口；按各项目 maintained config 分别执行

主要产物：

- 各项目 `artifacts/official/benchmarks/siouxfalls_shared_v1/*`
- `comparison/outputs/siouxfalls_shared_v1.*`

论文用途：

- 第 6 章主结果的第一部分

### 4.3 EP2：`Anaheim` 七算法规模扩展 benchmark

目标：

- 检查算法能否从 `SiouxFalls` 扩展到更大网络

参与项目：

- 7 个 maintained `*_R`

正式入口：

- 各项目 `anaheim_shared_50x50_batch.*`
- 不再维护仓库级一键入口；按各项目 maintained config 分别执行

主要产物：

- 各项目 `artifacts/official/benchmarks/anaheim_shared_50x50_v1/*`
- `Anaheim` smoke 与 batch 的日志、结果与 benchmark reports

论文用途：

- 第 6 章主结果的第二部分

### 4.4 EP3：能力边界与补充审计

目标：

- 解释主结果之外的重要差异，不把 7 个算法误写成同质方法

当前应纳入：

- `SEGAC_R` unseen-OD supplementary audit
- `GE_DDRL_R` unseen-OD supplementary audit
- `DDP_R` failure-rate 与 penalized audit fields
- `GP3_R` relative-gap 与 solver backend 字段
- `CTD_R / SEGAC_R / GE_DDRL_R` 的训练设备与 after-load eval 设备说明
- `FMA_R` 的 bound 与 empirical gap

论文用途：

- 第 6 章能力边界与补充分析部分

### 4.5 EP4：`Chengdu single_slot` 历史 checkpoint

目标：

- 保留城市级实验最早阶段的可审计证据

当前定位：

- 只作历史 checkpoint
- 不承担主结论
- 不承担最终 winner 选择

论文用途：

- 第 7 章的历史过渡说明

### 4.6 EP5：`Chengdu tuned5` 部分算法补充 benchmark 与异常定位

目标：

- 用小规模 few-OD 面检查各算法在城市级场景下的可运行性和参数敏感区间

当前定位：

- `shared_eval_tuned5`
- 属于 `Chengdu` 补充 benchmark 章的主证据面，但只要求已具备可信公共路径的算法进入

论文用途：

- 第 7 章补充 benchmark 的主体部分

### 4.7 EP6：`Chengdu multi_od_100` 部分算法正式补充 benchmark

目标：

- 在条件允许时，给出城市级更完整的扩展测试结果

当前定位：

- `shared_eval_100 -> shared_eval_100`
- benchmark 名称：`chengdu_weekday_peak_multi_od_v1`

论文用途：

- 第 7 章扩展结果的上限形态
- 若未完成，则保留占位与待补说明

## 5. 章节对应的表图清单

建议直接固定下面这批表图，不再临时拼装。

### 5.1 第 5 章表图

- 表 5-1：7 个算法测试矩阵总览
  - 列：算法、论文来源、当前实现项目、任务族、输出类型、主数据集、可选扩展数据集
- 表 5-2：`SiouxFalls / Anaheim / Chengdu` 数据集角色对照表
- 表 5-3：主指标与分任务族分表字段对照表
- 图 5-1：统一测试流程图
  - 数据层 -> 项目 runner -> result / benchmark_report -> comparison
- 图 5-2：测试包关系图
  - `EP0 ~ EP6` 到正文 benchmark 结构的映射

### 5.2 第 6 章主结果表

- 表 6-1：7 个算法主结果总表
- 表 6-2：`SiouxFalls` 测试结果表
- 表 6-3：`Anaheim` 测试结果表
- 表 6-4：`SOTA` 分表
- 表 6-5：`Mean-Std` 分表
- 表 6-6：`Universal` 专表
- 表 6-7：`Bound/Approximation` 与 `CTP` 补充表

### 5.3 第 6 章图

- 图 6-1：7 个算法能力分层示意图
- 图 6-2：`SiouxFalls -> Anaheim` 规模扩展示意图
- 图 6-3：训练型算法时间分解与设备契约图

### 5.4 第 7 章补充 benchmark 表图

- 表 7-1：`Chengdu single_slot` 历史 checkpoint 表
- 表 7-2：`Chengdu tuned5` 部分算法补充 benchmark 表
- 表 7-3：`Chengdu multi_od_100` 部分算法补充 benchmark 表【待完成后补】
- 图 7-1：`Chengdu` 补充 benchmark 进度与边界示意图

## 6. 章节落文规则

### 6.1 第 5 章只写测试协议，不写虚构结果

第 5 章允许稳定写入：

- 测试目标
- 数据集角色
- 任务族划分
- 正式入口
- 输出产物
- 指标协议
- 表图计划
- 风险控制

第 5 章禁止写入：

- 尚未完成的 `Chengdu` 正式数值
- 尚未生成的扩展图表
- 无证据支持的结论性措辞

### 6.2 第 6 章优先围绕 `SiouxFalls` 与 `Anaheim`

固定顺序建议为：

1. 系统正确性与执行边界验证
2. `SiouxFalls` 主结果
3. `SiouxFalls` 结果分析
4. `Anaheim` 主结果
5. `Anaheim` 结果分析
6. supplementary audit 与能力边界讨论

### 6.3 第 7 章允许按完成度展开

固定顺序建议为：

1. `single_slot` 历史 checkpoint
2. `tuned5` 调参与异常定位
3. `multi_od_100` 正式扩展结果【若未完成则保留占位】
4. `Chengdu` 近似边界与补充讨论

## 7. 建议执行时间窗

以下不是学校正式 deadline，只是基于 `2026-04-14` 当前进度给出的建议顺序。

- `2026-04-14` 至 `2026-04-16`
  - 冻结 `MyPaper` 文档体系
  - 固定章节结构、占位符规则、学校约束与测试包
- `2026-04-16` 至 `2026-04-19`
  - 核对 7 个算法当前实现入口与证据映射
  - 完成第 1 章到第 3 章材料准备
- `2026-04-19` 至 `2026-04-23`
  - 完成第 4 章算法实现说明
  - 固定第 5 章表图清单与测试协议
- `2026-04-23` 至 `2026-04-27`
  - 重建并审查 `SiouxFalls` 主结果
  - 起草第 6 章 `SiouxFalls` 部分
- `2026-04-27` 至 `2026-05-01`
  - 重建并审查 `Anaheim` 主结果
  - 完成第 6 章主体
- `2026-05-01` 之后
  - 视完成度补第 7 章 `Chengdu`
  - 回填摘要、结论、附录、参考文献、图表编号
  - 做最终排版与学校模板对齐

## 8. 风险与降级策略

### 8.1 GPU 不可用

- `CTD_R`、`SEGAC_R`、`GE_DDRL_R` 必须诚实记录 fallback。
- 论文中不得写成“已经稳定完成 GPU 加速结论”。

### 8.2 `Anaheim` 结果不稳定

降级策略：

- 保留 smoke 与 batch 两层证据。
- 正文仍保留 `Anaheim` 作为主测试面，但要明确哪些项目完成到 smoke、哪些完成到 batch。

### 8.3 `Chengdu` 扩展测试不完整

降级策略：

- 正文主结果仍由 `SiouxFalls` 与 `Anaheim` 支撑。
- `Chengdu` 章节只写已完成部分。
- 未完成部分统一使用结果占位与待补说明，不得伪造。

### 8.4 跨任务族不可比

- 不强行做混合总排名。
- 始终维持“总表索引 + 分任务族分表”的结构。

### 8.5 `Chengdu` 近似边界影响解释

必须保留以下边界：

- `GP3_R` approximate public path
- `CTD_R` sparse demand + surrogate
- `FMA_R` public LET surrogate

## 9. 实验规划完成定义

当以下条件成立时，可视为测试规划阶段完成，并进入正文写作与结果回填阶段：

1. `EP0 ~ EP6` 已固定到文档中。
2. 主 benchmark 与补充 benchmark 已经明确。
3. 第 5 章、第 6 章、第 7 章表图清单已经固定。
4. 每个测试包都有：
   - 目标
   - 参与项目
   - 正式入口
   - 主要产物
   - 论文用途
5. 学校格式约束、占位符规则和风险降级策略已经写清楚。
