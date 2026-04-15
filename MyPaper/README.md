# MyPaper

`MyPaper/` 是当前本科毕业设计论文的工作目录。

## 当前论文题目

机器人可靠导航算法实现与测试

## 论文定位

本文定位为“七种机器人可靠导航算法的实现与测试”。

论文主线应稳定围绕以下四点展开：

- 以可靠导航 / 可靠最短路径为统一问题对象。
- 以 7 篇代表性论文对应的 7 个算法实现为核心内容。
- 以统一仓库环境作为实现基础、测试基础和证据基础。
- 以 `SiouxFalls` 与 `Anaheim` 组成正文双主 benchmark，以 `Chengdu` 作为部分算法的补充 benchmark 面。

本文不是：

- 只讲仓库工程设计、不讲算法实现与测试的系统说明书。
- 只讲某一个算法的局部复现报告。
- 没有代码、配置、测试和结果证据支撑的纯理论综述。

## 当前主线划分

仓库工程主线：

- 维护 7 个 `*_R` 项目的统一运行入口、共享数据层、项目侧 `benchmark_report.json` 和只读 `comparison` 聚合层。
- 维持 `SiouxFalls` 作为当前最稳定的共享 benchmark 基线，`Anaheim` 作为规模扩展验证面。
- 将 `Chengdu` 保留为仍在推进中的工程补充面，只在具备可信公共路径和正式产物的算法上继续补证。

论文写作主线：

- 采用 benchmark-first 的写法，参考 [`docs/SEVAC_Sample_Efficient_Variational_Actor_Critic_for_Reliable_Navigation_Learning_in_Uncertain_Topological_Networks.pdf`](docs/SEVAC_Sample_Efficient_Variational_Actor_Critic_for_Reliable_Navigation_Learning_in_Uncertain_Topological_Networks.pdf) 这类论文的组织方式。
- 正文先围绕 canonical benchmark 给出主结果，再补效率、能力边界和 supplementary audit，而不是按工程执行脚本顺序逐项写运行过程。
- 正文主结论固定由 `SiouxFalls` 与 `Anaheim` 支撑；`Chengdu` 只进入第 7 章，作为部分算法的补充 benchmark 与边界讨论。

## 当前工程基础

- 仓库当前正式主线是 7 个维护中的 `*_R` 项目：
  - `DDP_R`
  - `CTD_R`
  - `GP3_R`
  - `SEGAC_R`
  - `FMA_R`
  - `GP4_R`
  - `GE_DDRL_R`
- 正式入口固定为各项目的：
  - `scripts/run_single.py`
  - `scripts/run_batch.py`
  - `scripts/run_matrix.py`
- 配置采用 `configs/` 分层组织，并由 `configs/runs/` 承接正式运行入口。
- 正式产物写入 `artifacts/official/`。
- 调参与比较支撑产物写入 `artifacts/tuning/`。
- `outputs/` 仅视为历史快照或聚合目录，不作为论文正式主结果来源。
- `comparison/` 只做只读聚合，不直接替子项目执行 runner。

## 当前数据集策略

- `SiouxFalls`：正文必写的基础测试面，也是当前最稳定的共享基线。
- `Anaheim`：正文必写的规模扩展测试面，用于验证算法在更大网络上的实现与测试效果。
- `Chengdu`：部分算法的补充 benchmark 面，用于展示城市级复杂场景下的补充实验与当前公开路径边界。

当前论文中不允许把 `Chengdu` 写成与 `SiouxFalls`、`Anaheim` 同权的正文主 benchmark，但也不允许在写到 `Chengdu` 时虚构未完成结果。

## 写作硬约束

- 必须逐篇介绍 7 篇论文，并为每篇论文设置独立小节或独立子节。
- 必须逐个介绍 7 个算法在当前仓库中的实现，而不是只写统一系统。
- 必须区分“论文原始方法”“上游代码或原仓库”“当前 `*_R` 实现”三层概念。
- 必须区分“算法思想”“工程实现”“测试结果”三类叙事，不得混写。
- 必须将 `SiouxFalls` 与 `Anaheim` 作为正文主测试面。
- `Chengdu` 只能写成部分算法的补充 benchmark，不得在尚未收口时充当全文主结论来源。
- 必须明确写出哪些算法属于模型驱动，哪些属于学习驱动，哪些属于近似或通用方法。
- 不得把 7 个算法写成同一种训练机制、同一种输出形式或同一种评价语义。
- 不得把 `comparison` 写成统一调度执行器；它只能写成只读聚合层。
- 不得把当前仓库状态描述成“完整等价复现所有原论文实验”。
- 不得编造尚未完成的实验数值、图、表、统计显著性或跨数据集结论。
- 不得引用仓库中不存在的代码路径、配置入口、测试用例或结果文件。
- 任何涉及算法优劣、能力差异、泛化能力、近似边界的结论，都必须有仓库内证据支撑。
- 学习型算法必须诚实记录训练设备、评测设备和 fallback 行为，不得写成默认 GPU 成功。
- 近似路径、surrogate、public adapter、sparse demand 等边界必须在正文中明确保留。
- 初稿阶段允许占位，但占位必须使用统一格式，不得用模糊语句代替。

## 占位符约定

论文草稿阶段统一使用以下占位符格式：

- 引用占位：`[引用占位：作者-年份-主题-预期来源]`
- 图占位：`[图占位：图X-X 标题；来源=脚本/结果文件/后续绘制；状态=待补]`
- 表占位：`[表占位：表X-X 标题；来源=benchmark_report/comparison JSON；状态=待补]`
- 公式占位：`[公式占位：式(X-X) 名称；来源=论文/代码推导；状态=待补]`
- 算法框图占位：`[算法占位：算法X-X 名称；来源=论文或当前实现；状态=待整理]`
- 结果占位：`[结果待补：数据集=...；项目=...；指标=...；原因=...]`
- 文本段落占位：`[段落待补：本节还需补充的内容说明]`

约束如下：

- 任何尚未补齐的引用都必须显式使用引用占位，不能直接空着。
- 任何计划放图、表、公式的位置都必须放置对应占位，方便后续编号与排版。
- 引用占位最终必须替换为正式参考文献，不得在终稿保留。
- 图表占位最终必须替换为真实图表或删除，不得在终稿保留模板式说明。

## 证据来源优先级

写作时优先引用以下证据层级：

1. 仓库级文档：`README.md`、`PLAN.md`、`AGENTS.md`
2. 实现基线与索引：`docs/IMPLEMENTATION_BASELINE.md`、`docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md`
3. 数据层：`data/README.md`、`data/registry/datasets.yaml`、`data/registry/adapter_mapping.yaml`
4. 比较层：`comparison/README.md`、`comparison/configs/*.yaml`、`comparison/runner.py`
5. 项目级文档：各项目 `README.md`
6. 项目级脚本、配置、测试与正式产物
7. 原论文与上游只读代码仓库

## 当前允许稳定展开的论文内容

当前允许稳定展开的内容：

- 研究背景、问题定义与论文定位
- 七篇论文逐篇介绍
- 统一实验环境与实现基础
- 七种算法的当前实现方式与边界
- `SiouxFalls` 与 `Anaheim` 的主 benchmark 设计
- 指标协议、总表结构、分任务族分表结构、效率字段与 supplementary audit
- `Chengdu` 的补充 benchmark 位置、实验设计位置与待补说明

当前只允许占位、暂不允许写死的内容：

- `Chengdu tuned5` 与 `Chengdu multi_od_100` 的未完成结果
- 尚未由当前仓库结果证实的跨数据集统一结论
- 未经学校模板与管理办法最终核对的终稿排版表述

## 工作文档

- 总约束与写作边界：[`README.md`](README.md)
- 论文总体结构与阶段计划：[`PLAN.md`](PLAN.md)
- 章节级详细规划：[`docs/thesis_detailed_plan.md`](docs/thesis_detailed_plan.md)
- 实验实施规划：[`docs/experiment_plan.md`](docs/experiment_plan.md)
- 指标与结果协议：[`docs/metric.md`](docs/metric.md)
- benchmark 叙事参考：[`docs/SEVAC_Sample_Efficient_Variational_Actor_Critic_for_Reliable_Navigation_Learning_in_Uncertain_Topological_Networks.pdf`](docs/SEVAC_Sample_Efficient_Variational_Actor_Critic_for_Reliable_Navigation_Learning_in_Uncertain_Topological_Networks.pdf)

## 当前论文总体结构

当前建议的论文总体结构如下：

1. 绪论
2. 可靠导航问题与七篇论文介绍
3. 统一实验环境与实现基础
4. 七种可靠导航算法实现
5. 测试方案与评价指标
6. `SiouxFalls` 与 `Anaheim` 主 benchmark 结果与分析
7. `Chengdu` 部分算法补充 benchmark 与讨论
8. 总结与展望

详细章节职责见 [`PLAN.md`](PLAN.md) 与 [`docs/thesis_detailed_plan.md`](docs/thesis_detailed_plan.md)。

## 学校模板与管理文件

`MyPaper/docs/` 中当前有两份学校侧原始文件：

- [`四川大学2026届（2022级）计算机学院本科毕业论文（设计）格式模板.docx`](docs/四川大学2026届（2022级）计算机学院本科毕业论文（设计）格式模板.docx)
- [`四川大学本科毕业论文（设计）管理办法（修订）-川大教【2022】56号.pdf`](docs/四川大学本科毕业论文（设计）管理办法（修订）-川大教【2022】56号.pdf)

这两份文件在本仓库中只作为学校模板与管理要求依据使用：

- 只读，不修改原文件。
- 所有二次提炼都必须在新的说明文档中完成，不能覆盖原始文件。
- 若仓库内二次整理说明与学校原始文件冲突，必须以原始文件为准。

## 已落实的 `docx` 模板约束

以下要求已经从当前 `docx` 模板正文中提炼，可直接作为写作与排版约束：

- 题名页应包含：题目、学院、专业、学生姓名、学号、年级、指导教师、日期。
- 中文摘要应单独成节，摘要以约 400 字为宜。
- 中文关键词应从摘要中抽取，数量一般为 3 至 8 个。
- 英文题名、专业、作者、指导教师、英文摘要、英文关键词应独立给出。
- 正文标题层级至少包含三级：`1`、`1.1`、`1.1.1`。
- 正文版面使用 A4 纸纵向排版。
- 正文字体按模板执行，正文为小四号宋体。
- 页边距按模板执行：上 `2.5cm`、下 `2.5cm`、左 `2.5cm`、右 `2cm`，页眉页脚边距 `1.5cm`。
- 行间距按模板执行：固定值 `20 磅`。
- 模板包含：
  - 学术声明页
  - 学位论文使用授权书
  - AI 工具使用声明页
- 模板提示语和示例文字只能作为草稿参考，定稿前必须删除。

## 已落实的 `pdf` 管理办法约束

当前环境无法直接完整提取 `pdf` 正文，但根据模板正文和现有提炼结果，以下规则必须写入论文实现流程：

- 引文、图片、表格、页眉页脚、标题、目录、参考文献、附录等未在 `docx` 模板中写死的细节，一律以原始 `pdf` 管理办法为最终依据。
- 任何参考文献、图题、表题、脚注、目录、页码样式，在终稿阶段都必须回到原始 `pdf` 逐项核对。
- 最终电子版中的签名页、授权书、AI 工具使用声明页不得遗漏。
- 若模板与草稿冲突，优先保留学校原始文件的格式和管理要求。

## 学校约束落地规则

后续论文实现时，统一执行以下规则：

- 初稿与中稿阶段可以保留内容占位符，但必须保留学校页面结构。
- 终稿阶段必须逐项核对：封面、中文摘要、英文摘要、关键词、目录、正文、参考文献、附录、声明页、授权书、AI 工具声明页。
- 终稿阶段必须清理：
  - 模板说明文字
  - 示例姓名、示例字段
  - 所有引用、图表、公式、算法、结果占位符
- 终稿阶段必须根据原始 `pdf` 再次核对：
  - 参考文献格式
  - 图表编号与题注格式
  - 页眉页脚
  - 目录样式
  - 章节编号和标题格式

## 对后续写作的额外限制

- 不得删除或重写 `MyPaper/docs/` 下的学校原始 `docx` 与 `pdf` 文件。
- 不得把模板提示语直接带入最终稿。
- 不得把 AI 工具使用声明页遗漏出最终交付检查范围。
- 不得只参考仓库内二次整理说明而忽略学校原始模板和管理办法。
