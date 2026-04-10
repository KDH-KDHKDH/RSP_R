# MyPaper Plan

## 当前状态

- 本目录当前处于论文骨架规划阶段。
- 论文主题已经收敛到“统一可靠导航算法复现与横向比较系统”。
- 当前优先目标是先稳定本科论文结构，不提前填入未完成实验数值。
- `Sioux Falls` 是当前真实工程中的正式共享基线。
- `Chengdu` 已经纳入本文正式研究范围与实验设计范围，但结果、图表与分析仍待补充。

## 当前目标

- 先形成一套稳定、可持续填充的论文目录与章节职责。
- 先把系统设计、实现边界、实验协议和证据来源写清楚。
- 先为 `Sioux Falls` 与 `Chengdu` 双数据集实验都预留正式章节位置。
- 后续再逐步补代码实现说明、实验配置、运行结果、图表和分析。
- 先完成新的统一指标体系草案，并把论文结果组织固定为“总表优先，再拆任务族分表”。
- 先围绕已纳入 `comparison` 的五个样板项目推进指标重构，再扩展到 `DDP_R` 与 `GP3_R`。

## 当前论文结构

1. 绪论
   1. 研究背景与问题提出
   2. 国内外研究现状与本文切入点
   3. 本文研究目标与研究范围
   4. 本文主要工作与工程贡献
   5. 论文组织结构
2. 理论基础与统一问题建模
   1. 可靠导航与可靠最短路径问题概述
   2. 可靠性度量、预算约束与评价语义
   3. 七类算法的统一理解框架
   4. 模型驱动方法与学习驱动方法两条主线
   5. 本文统一复现对象、统一边界与不统一之处
3. 统一复现与横向比较系统需求分析
   1. 系统建设目标与设计原则
   2. 统一入口与分层配置需求
   3. 数据集与适配层需求
   4. 结果产物与只读比较需求
   5. 测试、审计与可复现性需求
4. 统一复现系统总体设计
   1. 系统总体架构
   2. 仓库组织与项目分层设计
   3. 统一运行流程设计
   4. 数据层与数据适配层设计
   5. 结果合同与比较合同设计
   6. 双数据集实验组织设计：`Sioux Falls` 与 `Chengdu`
5. 统一复现系统实现
   1. 统一脚本入口实现
   2. 配置解析与运行编排实现
   3. 共享数据层与项目适配实现
   4. 结果写出与产物目录实现
   5. `comparison` 只读聚合实现
   6. 七个复现项目的纳入方式与当前状态说明
6. 实验方案与测试设计
   1. 实验目标与研究问题
   2. 实验环境与执行约束
   3. `Sioux Falls` 基线实验设计
   4. `Chengdu` 实验设计与待补项说明
   5. 横向比较指标与分析维度设计
   6. 测试方案与验证内容
7. 实验结果与分析
   1. `Sioux Falls` 正式基线结果与分析【待补充】
   2. 模型驱动与学习驱动方法对比分析【待补充】
   3. `Chengdu` 结果与跨数据集分析【待补充】
   4. 系统层面的复现一致性与可维护性分析【待补充】
   5. 当前局限性分析
8. 总结与展望
   1. 本文工作总结
   2. 当前不足
   3. 后续工作展望

## 当前写作策略

- 第 1 至第 5 章优先写“稳定、不依赖具体数值结果”的正文。
- 第 6 章优先写“统一实验协议 + 统一指标体系 + 总表/分表规则”，不写虚构结果。
- 第 7 章按“1 张总表 + 任务族分表 + 项目特有分析”组织，目前只保留结构、图表位置与分析框架。
- 指标重构第一阶段只先收束五个样板项目：`CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R`。
- `GE_DDRL_R` 在论文中保持 `Universal` 主归属，可作为补报行进入 `SOTA` 或 `Mean-Std` 分表，但最后仍要单列 `Universal` 专节。
- 所有未完成内容统一使用以下占位方式：
  - `[待补充：……]`
  - `图X-X ……（待补）`
  - `表X-X ……（待补）`

## 当前证据映射

- 仓库定位与统一目标：
  - `README.md`
  - `PLAN.md`
  - `AGENTS.md`
- 统一实现规则：
  - `docs/IMPLEMENTATION_BASELINE.md`
- 项目矩阵与当前状态：
  - `docs/R_PROJECTS_INDEX.md`
  - `DDP_R/README.md`
  - `GP3_R/README.md`
  - `CTD_R/README.md`
  - `SEGAC_R/README.md`
  - `FMA_R/README.md`
  - `GP4_R/README.md`
  - `GE_DDRL_R/README.md`
- 数据层与双数据集范围：
  - `data/README.md`
  - `docs/R_DATASET_INDEX.md`
  - `data/registry/datasets.yaml`
  - `data/registry/adapter_mapping.yaml`
- comparison 合同与结果聚合：
  - `comparison/README.md`
  - `comparison/configs/siouxfalls_shared_v1.yaml`
  - `comparison/configs/benchmarks/siouxfalls_shared_v1.yaml`
  - `comparison/runner.py`
  - `comparison/outputs/comparison_total_table.json`
- 测试与验证：
  - `test_replication_layout.py`
  - `comparison/tests/test_runner.py`
  - `comparison/tests/test_run_all_tracks.py`
  - 各项目 `tests/`

## 后续填充顺序

1. 先完成 [docs/metric.md](/F:/project/RSPPaperReplication/MyPaper/docs/metric.md) 的新指标体系草案。
2. 再把第 6 章改写为“统一实验协议、总表协议、任务族分表协议、项目指标卡”。
3. 先围绕五个样板项目补齐论文所需字段定义与 project-side report 修改方向。
4. 再补第 1 章到第 5 章正文，使术语与指标体系一致。
5. 随后补入 `Sioux Falls` 已有正式结果与分析。
6. 再扩展到 `DDP_R`、`GP3_R` 以及 `Chengdu` 数据、运行、图表与跨数据集分析。
7. 最后统一回写摘要、结论、参考文献、附录与图表编号。

## 风险与约束

- 不得把 `Chengdu` 写成可选扩展。
- 不得提前编造 `Chengdu` 结果。
- 不得把七个算法硬写成统一求解机制。
- 不得把当前 comparison 只读聚合误写成统一执行框架。
- 若后续仓库状态变化，应同步更新本文件与 `README.md`。
