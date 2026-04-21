# 毕业设计实验细化规划

本文档用于把论文第 4 章的 benchmark 章节落到明确的执行包、表图清单和降级策略上。

## 1. 规划前提

- 当前论文正文只写 `SiouxFalls` 与 `Anaheim` 两个主 benchmark 面。
- 第 4 章采用 benchmark-first 结构：先协议，再结果，再 supplementary audit。
- `EP0 ~ EP3` 是当前论文正文需要的执行包。
- 城市级扩展测试与其他探索性结果当前不进入论文正文；若后续需要，可单独整理为附录或仓库侧补充材料。

## 1.1 benchmark 组织参考

- 组织方式参考 `SEVAC` 一类论文：
  - 先给比较原则和指标体系
  - 再给主 benchmark 结果
  - 再给时间、能力边界和补充审计
- 纸面上优先展示“总览表 + 分任务族分表 + 跨数据集对照 + supplementary audit”，而不是把执行包名称直接写成正文标题。

## 2. 毕业设计测试目标

### 2.1 RQ1：7 个算法是否都已在统一环境中实现并可运行

关注点：

- 是否存在稳定的正式入口
- 是否形成 `benchmark_report.json`
- comparison 是否能够只读聚合

### 2.2 RQ2：在 `SiouxFalls` 上，7 个算法的测试结果呈现出什么差异

关注点：

- 任务族差异
- 输出形式差异
- 时间结构差异
- supplementary audit 的必要性

### 2.3 RQ3：在 `Anaheim` 上，算法能否从小规模网络扩展到中等规模网络

关注点：

- 结果合同是否仍然稳定
- 时间与设备代价是否明显变化
- 哪些边界在规模扩展后更突出

### 2.4 RQ4：统一实现之后，哪些算法差异必须保留

关注点：

- `SOTA / Mean-Std / Universal / Bound/Approximation / CTP` 的语义边界
- gap、bound gap、竞争比、未见目的地评测等补充信息
- 训练型与求解型方法的不同成本结构

## 3. 数据集与测试面策略

### 3.1 正文主测试面

- `SiouxFalls`
- `Anaheim`

### 3.2 当前正式解释口径

- `DDP_R`、`CTD_R`、`GP3_R`、`FMA_R`、`GP4_R`
  - `SiouxFalls` 按 merged `20` ODs 解释
  - `Anaheim` 按 merged `100` ODs 解释
- `SEGAC_R`、`GE_DDRL_R`
  - 保留 split `train -> eval` 解释

### 3.3 正文边界

- 第 4 章只承接上述两个主测试面。
- 正文不再引入城市级扩展测试章节。
- 正文之外的探索性结果不得反向影响主 benchmark 口径。

## 4. 论文 benchmark 组织与执行包

### 4.1 EP0：系统正确性与执行边界验证

目标：

- 验证仓库级结构、正式脚本入口、comparison 聚合和项目侧 benchmark contract 已成立

主要证据：

- `test_replication_layout.py`
- comparison 读表产物
- 各项目 `artifacts/official/benchmarks/*/benchmark_report.json`

对应正文：

- 第 4 章 4.4.1

### 4.2 EP1：`SiouxFalls` 七算法主 benchmark

目标：

- 形成基础测试面的主结果总览表
- 为分任务族分析提供稳定输入

核心产物：

- 项目侧 `benchmark_report.json`
- comparison 总览表
- `SiouxFalls` 分任务族图表

对应正文：

- 第 4 章 4.4.2
- 第 4 章 4.5.1

### 4.3 EP2：`Anaheim` 七算法规模扩展 benchmark

目标：

- 形成规模扩展测试面的主结果总览表
- 观察时间结构、完成层级和能力边界变化

核心产物：

- `Anaheim` 项目侧 `benchmark_report.json`
- comparison 总览表
- `Anaheim` 分任务族图表

对应正文：

- 第 4 章 4.4.3
- 第 4 章 4.5.2

### 4.4 EP3：跨数据集对照与 supplementary audit

目标：

- 对 `SiouxFalls` 与 `Anaheim` 做跨数据集总结
- 汇总 unseen-OD、gap、bound gap、竞争比、设备契约等补充审计信息

核心产物：

- 跨数据集摘要表
- 时间/代价变化图
- supplementary audit 审计说明

对应正文：

- 第 4 章 4.6

## 5. 第 4 章表图清单

| 编号 | 类型 | 对应正文位置 | 核心说明问题 | 主要数据来源 | 建议生成方式 | 当前状态 |
|---|---|---|---|---|---|---|
| 表 4-1 | 协议表 | `4.2` 后 | 哪些任务族和测试面构成正文主比较面 | 第4章协议文字、`docs/metric.md` | 直接写 Markdown 表格 | 应直接写入正文 |
| 表 4-2 | 协议表 | `4.3` 后 | 总览表和分任务族分表到底读哪些字段 | `docs/metric.md`、`comparison/README.md`、正式结果字段 | 直接写 Markdown 表格 | 应直接写入正文 |
| 表 4-3 | 验证表 | `4.4.1` | 统一环境和 comparison 聚合是否已经成立 | `pytest` 结果、`comparison/outputs/view/00_元数据/` | 直接写 Markdown 表格 | 已回填 |
| 表 4-4 | 主结果表 | `4.4.2` | `SiouxFalls` 上七个项目的总览结果 | `comparison/outputs/view/01_总体视图/`、`02_同类算法比较/siouxfalls_shared_v1/` | 直接写 Markdown 表格 | 已回填 |
| 表 4-5 | 主结果表 | `4.4.3` | `Anaheim` 上七个项目的总览结果与边界说明 | `comparison/outputs/view/01_总体视图/`、`04_结果总览/` | 直接写 Markdown 表格 | 已回填 |
| 表 4-6 | 摘要表 | `4.6.1` | 两个主测试面之间的结构性变化 | `comparison/outputs/view/03_单算法跨数据集/` | 直接写 Markdown 表格 | 已回填 |
| 图 4-1 | 协议图 | `4.1` 末尾 | 第4章在全文中的位置，以及“先协议后结果”的结构 | 全文结构 | `draw.io` | 需补，但不是结果闭环阻塞项 |
| 图 4-2 | 流程图 | `4.3` 末尾 | 主结果如何从正式运行产物流到 comparison 与正文表图 | 项目正式入口、`benchmark_report.json`、`comparison` 只读聚合链路 | `draw.io` | 需补，但不是结果闭环阻塞项 |
| 图 4-3 | 结果图 | `4.5.1` | `SiouxFalls` 的分任务族能力画像 | `02_同类算法比较/siouxfalls_shared_v1/` | `plot_figures.ipynb` | 可直接补 |
| 图 4-4 | 结果图 | `4.5.2` | `Anaheim` 的分任务族差异与时间放大 | `02_同类算法比较/anaheim_shared_50x50_v1/` | `plot_figures.ipynb` | 可直接补 |
| 图 4-5 | 对照图 | `4.6.1` | 双主 benchmark 间的时间/代价变化 | `03_单算法跨数据集/*/项目正式概览.json` | `plot_figures.ipynb` | 可直接补 |
| 图 4-6 | 解释图 | `4.6.2` | 主结果层与 supplementary audit 层如何分工 | 第4章已回填结果 + capability 字段 | `draw.io` | 需补，但不是结果闭环阻塞项 |

## 6. 落文规则

### 6.1 第 4 章必须先协议后结果

允许稳定写入：

- Benchmark目标与比较原则
- 算法分组与数据集设置
- 统一实验设置
- 指标体系
- supplementary audit 的位置与字段定义

禁止写入：

- 尚未由项目侧正式结果支持的确定性数值
- 跨任务族统一冠军式结论
- 正文之外探索性结果的主结论化表达

### 6.2 主结果必须优先围绕 `SiouxFalls` 与 `Anaheim`

- `SiouxFalls` 负责基础测试面。
- `Anaheim` 负责规模扩展测试面。
- 任何结论都应先说明其属于哪一个测试面、哪一个任务族。

### 6.3 supplementary audit 不能替代主结果

- unseen-OD
- relative gap
- bound gap
- failure-rate / competitive ratio
- device fallback

这些信息只能作为补充解释层，不得覆盖主结果表的任务族语义。

## 7. 建议执行时间窗

1. 先整理 EP0 与 EP1 所需证据，保证 `SiouxFalls` 主结果可写。
2. 再整理 EP2，保证 `Anaheim` 能稳定承担第二主测试面。
3. 最后回收 EP3，补齐跨数据集对照与 supplementary audit。

## 8. 风险与降级策略

### 8.1 GPU 不可用

- 训练型方法必须诚实记录 `requested_device` 与 `resolved_device`
- 不得把 fallback 后结果写成默认 GPU 成功

### 8.2 `Anaheim` 结果不稳定

- 允许保留状态列、完成层级和边界说明
- 不得为了表格整齐而省略未完全收口的真实状态

### 8.3 跨任务族不可比

- 不做单一总榜
- 只在同任务族内部给出主指标比较
- 异任务族之间只做能力画像与解释性对照

## 9. 实验规划完成定义

当满足以下条件时，可认为第 4 章实验规划已经完成：

1. `EP0 ~ EP3` 已固定到文档中。
2. 第 4 章表图清单已经固定。
3. 主结果字段与 supplementary audit 字段已经固定。
4. 正文 benchmark 主线已经明确限定为 `SiouxFalls` 与 `Anaheim`。
