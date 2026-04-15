# MyPaper Plan

## 当前状态

- 当前论文题目已调整为“机器人可靠导航算法实现与测试”。
- 论文重点已从“统一复现系统设计”转为“七种算法的实现与测试”，但统一仓库仍然是实现与测试基础。
- `MyPaper/` 当前仍处于论文骨架与实施计划阶段，尚未进入完整正文写作阶段。
- `SiouxFalls` 与 `Anaheim` 现确定为正文必写主测试面。
- `Chengdu` 现调整为部分算法的补充 benchmark 面，不再承担正文主结论。
- 论文结果叙事当前改为 benchmark-first 风格，参考 `SEVAC` 一类论文“主 benchmark -> 效率/补充分析 -> 部分扩展场景”的组织方式。
- 学校模板与管理办法已纳入文档约束，但终稿排版细节仍需在后期回到原始 `docx` 与 `pdf` 再核对一次。

## 当前目标

- 先冻结一套适合本科毕业设计的总体结构。
- 先把“七篇论文逐篇介绍、七种算法逐个实现、双主 benchmark 稳定展开、`Chengdu` 补充 benchmark 审慎补证”的论文主线固定下来。
- 先把学校格式要求、写作硬约束、占位符规则和文档协作规则写清楚。
- 先完成第 1 章到第 5 章的稳定正文规划。
- 再基于已完成结果补第 6 章与第 7 章。
- 最后再进行摘要、结论、参考文献、附录和学校格式收口。

## 当前数据集策略

- 主测试面 1：`SiouxFalls`
- 主测试面 2：`Anaheim`
- 补充 benchmark 面：`Chengdu`

对应写作规则：

- `SiouxFalls` 必须写成基础测试面。
- `Anaheim` 必须写成规模扩展测试面。
- `Chengdu` 只能写成部分算法的补充 benchmark 章，不再作为全文刚性主线。

## 当前论文总体结构

1. 绪论
   1. 研究背景与问题提出
   2. 研究目的与意义
   3. 本文研究内容与技术路线
   4. 本文主要工作
   5. 论文组织结构
2. 可靠导航问题与七篇论文介绍
   1. 可靠导航与可靠最短路径问题
   2. 评价语义与常用指标
   3. `DDP` 论文介绍
   4. `CTD` 论文介绍
   5. `GP3` 论文介绍
   6. `SEGAC` 论文介绍
   7. `FMA` 论文介绍
   8. `GP4` 论文介绍
   9. `GE_DDRL` 论文介绍
   10. 七类方法的共性与差异
3. 统一实验环境与实现基础
   1. 仓库组织结构
   2. 统一脚本入口与配置分层
   3. 共享数据层与适配层
   4. 正式产物与 benchmark report 合同
   5. comparison 只读聚合机制
   6. 本章小结
4. 七种可靠导航算法实现
   1. `DDP_R` 实现
   2. `CTD_R` 实现
   3. `GP3_R` 实现
   4. `SEGAC_R` 实现
   5. `FMA_R` 实现
   6. `GP4_R` 实现
   7. `GE_DDRL_R` 实现
   8. 七种实现的统一接口与差异保留
5. 测试方案与评价指标
   1. 测试目标与研究问题
   2. benchmark 组织原则与主对照面
   3. `SiouxFalls` 测试设计
   4. `Anaheim` 测试设计
   5. `Chengdu` 补充 benchmark 设计
   6. 总表、分任务族分表与效率字段
   7. 近似边界、supplementary audit 与风险降级策略
6. `SiouxFalls` 与 `Anaheim` 主 benchmark 结果与分析
   1. 系统正确性与执行边界验证
   2. `SiouxFalls` 主 benchmark 结果
   3. `SiouxFalls` 结果分析
   4. `Anaheim` 主 benchmark 结果
   5. `Anaheim` 结果分析
   6. 双主 benchmark 对照分析
   7. 效率、能力边界与 supplementary audit
7. `Chengdu` 部分算法补充 benchmark 与讨论
   1. `single_slot` 历史 checkpoint
   2. `tuned5` 调参与异常定位
   3. 部分算法 `multi_od_100` 补充结果【待完成时补入】
   4. 城市场景下的公开路径边界与问题讨论
8. 总结与展望
   1. 本文工作总结
   2. 当前不足
   3. 后续工作展望

## 当前章节落文重点

- 第 1 章重点回答“为什么做这个题目、做到了什么”。
- 第 2 章重点回答“七篇论文各讲了什么、彼此差异在哪里”。
- 第 3 章重点回答“统一实验环境是如何支撑实现与测试的”。
- 第 4 章重点回答“七个算法在当前仓库里是怎样实现的”。
- 第 5 章重点回答“如何按 benchmark 方式组织对照、用什么指标测、主 benchmark 与补充 benchmark 如何划分”。
- 第 6 章重点回答“在 `SiouxFalls` 与 `Anaheim` 上，七个算法 benchmark 结果、效率与边界如何”。
- 第 7 章重点回答“在 `Chengdu` 上，哪些算法已经形成可引用的补充 benchmark 证据，哪些边界仍需保留”。
- 第 8 章重点总结实现与测试工作，不应再引入新实验主体。

## 当前写作策略

- 第 1 章到第 5 章优先写稳定正文，不依赖未完成 `Chengdu` 结果。
- 第 2 章与第 4 章必须保持“逐篇介绍 / 逐项实现”的对应关系。
- 第 5 章到第 7 章按 benchmark-first 方式组织，不按工程执行顺序写成日志。
- 第 6 章以 `SiouxFalls` 和 `Anaheim` 为主，必须优先收口。
- 第 7 章只写部分算法已经具备正式证据的 `Chengdu` 补充 benchmark，允许保留占位和待补说明，但不得编造结果。
- 所有未完成内容统一使用占位符规则，不得用模糊描述代替。

## 当前证据映射

- 论文题目、定位、写作硬约束：
  - `MyPaper/README.md`
- 总体结构与章节职责：
  - `MyPaper/PLAN.md`
  - `MyPaper/docs/thesis_detailed_plan.md`
- 实验设计与测试包：
  - `MyPaper/docs/experiment_plan.md`
- 指标协议与结果组织：
  - `MyPaper/docs/metric.md`
- benchmark 叙事参考：
  - `MyPaper/docs/SEVAC_Sample_Efficient_Variational_Actor_Critic_for_Reliable_Navigation_Learning_in_Uncertain_Topological_Networks.pdf`
- 仓库实现基础：
  - `README.md`
  - `PLAN.md`
  - `docs/IMPLEMENTATION_BASELINE.md`
  - `docs/R_PROJECTS_INDEX.md`
  - `docs/R_DATASET_INDEX.md`
- 数据层：
  - `data/README.md`
  - `data/registry/datasets.yaml`
  - `data/registry/adapter_mapping.yaml`
- 项目级实现：
  - 各项目 `README.md`
  - 各项目 `scripts/`
  - 各项目 `src/`
  - 各项目 `tests/`
- 结果与比较：
  - `artifacts/official/benchmarks/*/benchmark_report.json`
  - `comparison/outputs/*.json`

## 详细推进顺序

1. 先冻结 `MyPaper/README.md`、`PLAN.md`、`docs/experiment_plan.md`、`docs/metric.md` 的当前一致性。
2. 再按 [`docs/thesis_detailed_plan.md`](docs/thesis_detailed_plan.md) 建立章节级写作清单。
3. 先完成第 1 章与第 2 章草稿。
4. 再完成第 3 章与第 4 章，把仓库实现与算法实现写清楚。
5. 再完成第 5 章测试方案与指标协议。
6. 再补第 6 章的 `SiouxFalls` 与 `Anaheim` 主 benchmark 结果。
7. 最后根据完成度补第 7 章 `Chengdu` 部分算法补充 benchmark。
8. 全文完成后再收口摘要、结论、参考文献、附录和学校模板格式。

## 风险与边界

- 不得因为题目强调“实现与测试”就弱化七篇论文逐篇介绍。
- 不得因为已有统一仓库就把论文写成纯系统论文。
- 不得把 `Chengdu` 未完成结果写成正文主结论或七算法完整 benchmark。
- 不得把不同任务族压成单一混合总分。
- 不得忽略学校模板中的摘要、授权书、AI 工具声明页等页面要求。
- 若后续论文定位或数据集优先级再次变化，必须同步更新：
  - `MyPaper/README.md`
  - `MyPaper/PLAN.md`
  - `MyPaper/docs/experiment_plan.md`
  - `MyPaper/docs/thesis_detailed_plan.md`
