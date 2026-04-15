# MyPaper Plan

## 当前状态

- 当前论文题目为“机器人可靠导航算法实现与测试”。
- 论文定位已经固定为“七种可靠导航算法的统一实现与横向评测”，不是新算法论文，也不是纯仓库设计说明书。
- `MyPaper/draft.md` 是当前唯一维护中的总草稿入口。
- 正文结构已经收拢为五章：
  1. 绪论
  2. 可靠导航方法介绍与分类分析
  3. 七种可靠导航方法的统一实现分析
  4. Benchmark 设计与结果分析
  5. 总结与展望
- 当前论文正文只使用 `SiouxFalls` 与 `Anaheim` 两个主 benchmark 面；`Chengdu` 暂不写入论文正文。

## 当前目标

- 冻结五章版论文主线与章节职责。
- 保持 `README.md`、`PLAN.md`、`draft.md`、`docs/thesis_detailed_plan.md`、`docs/experiment_plan.md`、`docs/metric.md` 的一致口径。
- 继续把第 4 章写成 benchmark-first 的核心章节，而不是把协议章和结果章拆散。
- 为后续正式结果回填保留清晰的表图位置、字段口径和审计边界。
- 在不编造结果的前提下，逐步把草稿推进到可直接收口的论文版本。

## 当前数据集策略

- `SiouxFalls`：正文基础测试面。
- `Anaheim`：正文规模扩展测试面。
- 其他扩展数据面：当前不进入论文正文，只保留为仓库侧后续研究或独立补充材料。

## 当前论文总体结构

1. 绪论
   - 研究背景与问题提出
   - 可靠导航问题分类与研究难点
   - 本文研究目标与主要工作
   - 论文结构安排
2. 可靠导航方法介绍与分类分析
   - 可靠导航问题的形式化描述
   - 三类典型可靠性目标
   - 七种方法的分类框架
   - 七篇代表性论文方法介绍
   - 本章小结
3. 七种可靠导航方法的统一实现分析
   - 统一实验环境与实现基础
   - 七个 `*_R` 项目逐项实现分析
   - 统一接口与差异保留
   - 本章小结
4. Benchmark 设计与结果分析
   - Benchmark目标与比较原则
   - 比较对象分组与数据集设置
   - 统一实验设置与指标体系
   - 主结果总览：`SiouxFalls` 与 `Anaheim`
   - 分任务族结果分析
   - 跨数据集对照与 supplementary audit
   - 本章小结
5. 总结与展望
   - 本文工作总结
   - 主要结论
   - 当前不足
   - 后续工作展望

## 当前章节落文重点

- 第 1 章重点回答“为什么要做七算法统一实现与 benchmark”。
- 第 2 章重点回答“七篇论文分别解决什么问题，以及为什么能进入同一分类框架”。
- 第 3 章重点回答“这些方法如何在当前仓库中落地为可运行、可评测、可比较的实现”。
- 第 4 章重点回答“benchmark 协议是什么、两个主测试面说明了什么、哪些差异必须通过 supplementary audit 保留”。
- 第 5 章重点负责收束全文，不再引入新的实验主体。

## 当前写作策略

- 采用 benchmark-first 写法，参考 `SEVAC` 一类论文的实验节奏，但保持本文“横评七算法”的定位。
- 不把不同任务族压成单一总排名，统一使用“总览表 + 分任务族对比 + 跨数据集对照 + supplementary audit”。
- 第 4 章同时承担协议与结果，不再拆成两个独立大章。
- `SiouxFalls` 与 `Anaheim` 的结果必须优先收口。
- 当前论文正文不再承接 `Chengdu` 章节，也不把相关探索性结果写成主结论。
- 所有未完成内容统一使用占位符，不得用模糊描述代替。

## 当前证据映射

- 论文总约束与写作边界：
  - `MyPaper/README.md`
- 五章结构与推进顺序：
  - `MyPaper/PLAN.md`
  - `MyPaper/docs/thesis_detailed_plan.md`
- benchmark 设计与执行包：
  - `MyPaper/docs/experiment_plan.md`
- 指标协议与结果字段：
  - `MyPaper/docs/metric.md`
- 当前总草稿：
  - `MyPaper/draft.md`
- 仓库实现基础：
  - 根 `README.md`
  - 根 `PLAN.md`
  - `guide.md`
  - `docs/IMPLEMENTATION_BASELINE.md`
  - `docs/R_PROJECTS_INDEX.md`
  - `docs/R_DATASET_INDEX.md`

## 详细推进顺序

1. 先保持 `MyPaper` 内部文档口径一致。
2. 继续稳定第 1 章到第 3 章，不让理论、实现与 benchmark 叙事混写。
3. 优先补第 4 章的系统验证、双主测试面总览表、分任务族分析和 supplementary audit。
4. 在第 4 章结果基本闭环后，再压实第 5 章的结论、不足与展望。
5. 最后统一收口摘要、参考文献、附录和学校模板格式。

## 风险与边界

- 不得把本文写成“提出新算法并优于全部基线”的叙事。
- 不得把七个算法压成同一种训练机制、同一种输出形式或同一种评价语义。
- 不得把 `comparison` 写成统一调度执行器；它只能写成只读聚合层。
- 不得编造尚未完成的实验数值、图、表、统计显著性或跨数据集结论。
- 不得把不同任务族强行压成单一混合总分。
- 不得把当前扩展测试写成论文正文主线。
- 若论文主线、章节结构或数据集范围再次调整，必须同步更新：
  - `MyPaper/README.md`
  - `MyPaper/PLAN.md`
  - `MyPaper/draft.md`
  - `MyPaper/docs/thesis_detailed_plan.md`
  - `MyPaper/docs/experiment_plan.md`
  - `MyPaper/docs/metric.md`
