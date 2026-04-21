# RSPPaperReplication Execution Guide

本文件是仓库级“当前执行指南”主文档。

从现在开始：

- 所有当前回合正在执行的任务、执行顺序、运行入口、交付检查项，都先写入本文件。
- `comparison`、各 `*_R` 项目、数据集、脚本调整，都必须先对齐本文件中的当前执行约束。
- `PLAN.md` 不再承担逐项执行清单职责；它只保留阶段状态、里程碑和长期路线。

## 1. 仓库定位

- 仓库根目录：当前机器上的实际工作区根目录；本会话环境为 `/home/zhoujunlin/zyy/RSPPaperReplication`
- 这是 7 个可靠导航 / Reliable Shortest Path 相关论文复现项目的统一工作区：
  - `CTD_R`
  - `DDP_R`
  - `GP3_R`
  - `GP4_R`
  - `FMA_R`
  - `GE_DDRL_R`
  - `SEGAC_R`
- 仓库目标不是一次性跑一组实验，而是持续收敛成：
  - 小而清晰
  - 可审计
  - 跨机器一致
  - 可横向比较
  - 能支撑毕设写作与最终交付

## 2. 文档职责

- 本文件 `guide.md`：
  - 当前正在做什么
  - 先做什么、后做什么
  - 运行哪些入口
  - 检查哪些结果
  - 当前交付物应该长什么样
- `PLAN.md`：
  - 仓库当前处于哪个阶段
  - 已完成什么里程碑
  - 下一阶段是什么
  - 长期路线如何分段推进
- `AGENTS.md`：
  - 用户习惯
  - 协作规则
  - 工程约束
  - 文档同步规则
- `README.md`：
  - 仓库总入口
  - 新读者首先该看什么
  - 长期稳定边界
- `CHANGE_LOGS.md`：
  - 已经发生了什么变更

文档同步规则：

- 当“当前执行内容 / 顺序 / 检查项 / 交付要求”发生变化时，先更新 `guide.md`
- 当“阶段定位 / 阶段目标 / 长期路线 / 已完成里程碑”发生变化时，先更新 `PLAN.md`
- 当“用户习惯 / 协作方式 / 工程约束”发生变化时，先更新 `AGENTS.md`
- 之后必须同步检查并更新：
  - `README.md`
  - `CHANGE_LOGS.md`
- 不允许出现 `guide.md`、`PLAN.md`、`README.md` 叙述冲突的情况

## 3. 正式执行边界

正式入口：

- 各项目只使用：
  - `scripts/run_single.py`
  - `scripts/run_batch.py`
  - `scripts/run_matrix.py`

正式配置：

- 只使用 `configs/runs/`
- 分层来源应清晰落在：
  - `configs/scenarios/`
  - `configs/presets/`
- 顶层 `configs/` 现在只保留 `SiouxFalls / Anaheim` 正式配置面
- `smoke / matrix / Chengdu / 历史兼容` 配置统一放入 `configs/legacy/`

正式产物：

- `artifacts/official/`

调参与候选产物：

- `artifacts/tuning/`

历史快照：

- `outputs/` 视为历史或聚合产物，不作为子项目正式结果目录

comparison 约束：

- `comparison` 只做只读聚合
- 不把 `comparison` 改成子项目执行器

frontend 约束：

- 根级 `frontend/` 是独立的只读结果查看面
- `frontend/` 只读取：
  - `*_R/artifacts/official/benchmarks/`
  - `frontend/config/maps/`
- `frontend/` 当前不直接触发任何子项目训练或 batch 运行
- 当前前端启用两个地图配置：
  - `SiouxFalls`：公开 `shared_train_10 + shared_eval_10` 共 `20` 个 OD
  - `Anaheim`：公开与 `GE_DDRL_R` 当前最大 destination cluster 对齐的 `dest30` 共 `37` 个 OD

环境约束：

- 统一使用根级 `uv` 环境
- 正式命令优先写为：
  - `uv run python ...`
  - `uv run pytest ...`
- benchmark 元数据中的正式环境标签保持 `uv-py312`

## 4. 当前执行总目标

当前毕设主线目标是：

1. 冻结 `SiouxFalls + Anaheim` 的双主 benchmark 论文主线
2. 完成 7 个项目在 `SiouxFalls` 与 `Anaheim` 两个主 benchmark 面上的统一运行、审查与结果收口
3. 将 `Chengdu` 保留为仓库侧补充 benchmark，只在具备可信公共路径的算法上继续补证，但当前不写入论文正文
4. 固化适合主 benchmark 的正式参数与结果合同
5. 形成仓库级 `comparison`
6. 输出可直接支撑论文结论的结果、图表、配置与说明

默认原则：

- 第一优先级：科学可比性
- 第二优先级：正式运行可复现
- 第三优先级：最小必要修改
- 第四优先级：受控调参

## 5. 当前执行阶段

当前阶段不再是 `Chengdu weekday_peak single_slot`。

当前正式主阶段是：

- `SiouxFalls + Anaheim` 主 benchmark，`Chengdu weekday_peak` 补充 benchmark

当前阶段定义：

- 主 benchmark：
  - `SiouxFalls shared v1`
  - `Anaheim shared_50x50 v1`
- `Chengdu` 补充 benchmark 面：
  - `shared_eval_tuned5`
  - `shared_eval_100`
- 单 OD `shared_smoke`：只做数据流和算法基本效果 sanity
- `single_slot`：只保留为历史阶段产物与 sanity 参考，不再承担主 winner 选择

统一数据入口：

- `data/datasets/chengdu/weekday_peak/edges.csv`
- `data/datasets/chengdu/weekday_peak/demand.csv`
- `data/datasets/chengdu/weekday_peak/odlists.yaml`

统一 OD 定义：

- tuned5 调参面：
  - `train_ods_ref = shared_eval_tuned5`
  - `eval_ods_ref = shared_eval_tuned5`
- 补充 multi-OD 面：
  - `train_ods_ref = shared_eval_100`
  - `eval_ods_ref = shared_eval_100`

论文审计缓存：

- 不再每次重读 PDF
- 统一使用 [docs/PAPER_NOTES.md](docs/PAPER_NOTES.md)

## 6. 当前执行任务

### 6.1 当前必须做

1. 先将毕业设计实验规划冻结到 `MyPaper/docs/experiment_plan.md`，明确：
   - 研究问题
   - 实验包
   - 表图清单
   - 时间窗
   - 风险降级策略
2. 构建统一论文阅读缓存：
   - `docs/PAPER_NOTES.md`
   - `MyPaper/docs/paper_zip_extracted/`
   - `.paper/` 原始 PDF 的统一摘要
3. 先稳定并审查 `SiouxFalls shared v1` 七项目共享基线
4. 再稳定并审查 `Anaheim shared_50x50` 七项目中等规模验证面
5. 仅对具备可信公共路径的算法继续推进 `Chengdu tuned5 / multi_od` 仓库侧补充 benchmark
6. 确保每个主 benchmark 项目产出完整：
   - `result.json`
   - `benchmark_report.json`
7. 审查 `SiouxFalls / Anaheim` 主 benchmark 结果是否合理，并对照论文定位判断异常
8. 对 `Chengdu` 已完成的补充结果只做仓库侧边界审查，不再把它并入当前论文正文主线
9. 修正异常项：
   - 配置错误
   - 数据入口错误
   - 评测口径错误
   - 必要的算法代码问题
   - 当前新增：`CTD_R` 配置体系重构为 YAML-first，并实现真实 GPU 训练路径
10. 统一训练型项目的设备契约：
   - `SEGAC_R`：当前维护中的 `SiouxFalls / Anaheim / Chengdu` 正式 batch 预设显式请求 `cuda`，加载后在线评测保留 CPU 指标
   - `GE_DDRL_R`：当前维护中的 `SiouxFalls / Anaheim / Chengdu` 正式 batch 预设显式请求 `cuda`，加载后在线评测保留 CPU 指标
   - `CTD_R`：当前维护中的 `SiouxFalls / Anaheim / Chengdu` 单跑和 batch 预设显式请求 `cuda`，在线评测保留 CPU 指标
   - `GP3_R`：当前维护中的 `SiouxFalls / Anaheim / Chengdu` 预设默认请求 `cuosqp`，优先走 OSQP CUDA backend；若 CUDA backend 不可用，则诚实回退 builtin OSQP，并保留 `solver_backend_resolved / requested_device / resolved_device`
   - `DDP_R / FMA_R / GP4_R`：当前仍保持 CPU 规划/评测路径，不伪造 GPU 支持
11. 对具备泛化语义的方法，在正式主指标之外增加一套“未训练过 OD”的 supplementary evaluation，并将其写入结果与 comparison：
   - 当前已纳入 `SiouxFalls shared v1` supplementary unseen-OD audit 的方法：`SEGAC_R`、`GE_DDRL_R`
   - supplementary 指标不得覆盖主指标，只能作为补充解释字段
12. 论文正文只围绕 `SiouxFalls + Anaheim` 收口，不再为 `Chengdu` 预留独立章节
13. 形成论文可直接使用的最终结论与交付物
14. 当前新增：
   - `SEGAC_R` 正式路径按原仓库 `SEGAC/` 语义重构
   - 正式 single 保持单 OD upstream 训练语义
   - 正式 batch 改为“逐个 OD 运行 single，再做 split 聚合”，不再使用 shared multi-OD learner 作为 formal path
15. 当前新增：
   - 基于 `comparison/outputs/view/` 的正式结果回填 `MyPaper/张晏瑜本科毕设_正文未修改.md` 第 4 章 `4.4` 到 `4.7`
   - 结果回填只使用 `SiouxFalls + Anaheim` 两个主 benchmark 的 official rows
   - 不跨任务族构造单一总冠军结论
   - 对当前 comparison 视图中没有数值补报的能力项，只写 capability fact，不编造 quantitative unseen-OD 结论
16. 当前新增：
   - 明确 `MyPaper` 第 4 章需要的图表分工
   - 将可直接落成正文的协议类表格改写为 Markdown 正文表
   - 将剩余图占位改成“建议形式 + 必含信息 + 数据来源 + 建议工具”的可执行占位
17. 当前新增：
   - 重写 `MyPaper/张晏瑜本科毕设_正文未修改.md` 第 3 章，使其从“工程组织说明”转向“架构原理、信息流、输出形式与主指标接口”
   - 第 3 章继续保留七个算法逐项分析，但弱化脚本、目录、配置和文件级描述
   - 第 3 章重点服务于第 4 章：解释为什么七种方法能够进入同一比较框架，以及它们应如何被分类和解读
18. 当前新增：
   - 将第 3 章七个算法的占位图统一改写为简洁的“架构示意图”说明
   - 清理 `MyPaper/张晏瑜本科毕设_正文未修改.md` 第 4 章与第 5 章中的草稿/回填式表述
   - 将第 5 章改写为更正式的结论章，并把“不足”聚焦到本毕业设计的研究范围、证据层级与方法覆盖边界
19. 当前新增：
   - 对 `MyPaper/论文正文_从摘要到结束.md` 做全文级终稿化改写，从摘要到文末声明删除草稿口吻、仓库管理语言与未完成式表述
   - 第 2 章按统一比较模板重写七种方法介绍，明确目标类型、输入先验、输出形式、核心机制与适用边界
   - 第 3、4 章改写为“统一实现协议 + 统一基准测试分析”的作者工作表达，弱化脚本、目录、产物命名等工程噪声
   - 第 5 章按正式结论章收束，并清理文末授权与 AI 使用声明中的占位模板和提示性文字
20. 当前新增：
   - 继续收紧 `MyPaper/论文正文_从摘要到结束.md` 第 5 章 `5.2 主要结论`
   - 将任务族级结论细化为算法级结论，明确各方法更适合的应用场景、主要优势与不宜优先使用的条件
   - 结论保持论文口吻，不构造跨任务族总冠军
21. 当前新增：
   - 继续优化 `MyPaper/论文正文_从摘要到结束.md` 的 `1.1` 到 `2.2`
   - 基于 `SOTA / CTP / 不确定拓扑网络` 的整理材料，重写前两章前半段的背景、问题定义与文献脉络
   - 保持本文题目与七算法统一比较主线不变，只收紧叙述逻辑、学术口吻和章节衔接
22. 当前新增：
   - 按用户给出的章节结构意见继续收紧 `MyPaper/论文正文_从摘要到结束.md` 的第 3、4、5 章
   - 第 3 章保留“统一实现的工程事实”，第 4 章保留“实验结果的解释与发现”
   - 将 `4.5.3` 固定为三条跨数据集发现，并把 `5.1/5.2` 改成更清晰的“总-分结构”结论章
23. 当前新增：
   - 按用户给出的详细问题清单，继续修改 `MyPaper/毕设第1-5章整理稿_v2.md` 的第 `3`、`4`、`5` 章
   - 第 `3` 章收紧为“原论文方法 - 当前实现对象 - 当前实现边界”的实现分析，不重复第 `4` 章实验解释
   - 第 `4` 章收紧为“benchmark 设计服务于结果发现”，压缩协议说明，强化 `SiouxFalls` 与 `Anaheim` 两个主结果面的总括判断
   - 第 `5` 章改成更明确的“工作总结 - 总体结论 - 算法级判断 - 研究不足 - 展望”收口结构
   - 本轮不新增实验，不改变主 benchmark 数值，只重写章节结构、表达层级和实现/结果边界
24. 当前新增：
   - 在根级新增独立 `frontend/` 目录，构建一个只读官方结果前端
   - 前端当前启用 `SiouxFalls` 与 `Anaheim` 两个地图配置，用户可选择目标 OD 与算法，并查看最终路径与公共可比性能指标
25. 当前新增：
   - 为发布到 `KDH-KDHKDH/RSP_R`，先整理当前工作区改动并按主题分批提交
   - 清理失效文档入口与本地缓存噪音，避免把非正式缓存混入提交
   - 使用仓库级 `git config` 配置当前发布身份与远端 `origin`
   - 地图不硬编码在页面中，而是通过 `frontend/config/maps/*.yaml` 配置驱动
   - 路径合同要求当前展示面上的每个算法都必须输出一条路径；若官方结果缺少可直接读取的路径，则前端适配层必须显式给出来源说明或 surrogate note
25. 当前新增：
   - 阅读 `MyPaper/机器人可靠导航算法实现与测试_正文提取.md`
   - 将其中对七算法统一比较、五类任务族、统一实现五层结构和双主 benchmark 叙事的总结并入 `docs/PAPER_NOTES.md`
   - 使后续论文、comparison 与前端公共叙事优先对齐这份 thesis-side 提取稿，而不再依赖零散口头理解
26. 当前新增：
   - 将论文第 3 章从“统一实现分析”进一步收束为“可靠导航系统设计与实现”
   - 当前建议结构固定为：
     - `3.1 系统需求与整体架构`
     - `3.2 算法执行与结果构建实现`
     - `3.3 前端可视化与交付实现`
     - `3.4 本章小结`
   - 第 3 章写作重点从“逐文件工程说明”转向“系统闭环、模块职责、结果交付与可复核性”
27. 当前新增：
   - 继续按分步实现方式补强第 3 章，而不是再次整章重写
   - 当前补强重点是：
     - 为 `3.1`、`3.2`、`3.3` 增加图表位和模块级说明
     - 为前端交付系统补入模块职责表
     - 继续压缩第 4 章前半段与第 3 章的重复系统说明
28. 当前新增：
   - 在第 3 章骨架稳定后，继续收紧第 4 章 `4.2~4.3`
   - 当前目标不是改结果结论，而是减少与系统设计章的重复，实现“第 3 章讲系统，第 4 章讲 benchmark”的更清晰分工
29. 当前新增：
   - 当前论文主任务切换为修改润色 `MyPaper/张晏瑜本科毕设_正文未修改.md`
   - 当前用户明确要求将“算法实现”与“前端（界面）设计与实现”拆成两个独立章节，不再继续并入同一章
   - 当前建议章节分工调整为：
     - 第 `3` 章：系统总体设计
     - 第 `4` 章：后端算法实现
     - 第 `5` 章：前端设计与实现
     - 第 `6` 章：Benchmark 设计与结果分析
     - 第 `7` 章：总结与展望
   - 当前推荐总分结构为：
     - 先在系统总体设计章给出全局目标、分层架构、模块边界和数据流
     - 再在后端算法实现章展开共享数据层、分层配置、七算法执行层、官方结果合同与验证机制
     - 再在前端设计与实现章展开界面目标、配置驱动、bundle 构建、路径适配、交互与可视化
     - 最后再进入 benchmark 设计与结果分析
   - 当前重构时应优先复用：
     - `MyPaper/resource/原稿2.md` 中偏系统总述的结构与表述
     - `MyPaper/resource/原稿1.md` 中偏逐算法实现分析的结构与表述
     - `MyPaper/张晏瑜本科毕设_正文未修改.md` 中当前较成熟的 benchmark 与总结内容
   - 本轮已完成：
     - 第 `3` 章重构为系统总体设计
     - 第 `4` 章重构为后端算法实现
     - 第 `5` 章重构为前端设计与实现
     - 第 `6` 章保留为 benchmark 设计与结果分析
     - 第 `7` 章保留为总结与展望
   - 当前后续若继续修改，应以这套章序为唯一基线，不再回退到旧的“算法实现 -> 系统设计与界面 -> benchmark”结构

### 6.1.2 当前 SEGAC_R 重构执行约束

- 本轮 `SEGAC_R` 的 formal path 必须与原仓库 `SEGAC/` 对齐，不再继续沿当前 shared multi-OD trainer 打补丁。
- `SEGAC_R/scripts/run_single.py`：
  - 保持单 OD 训练与单 OD after-load 评估。
  - 状态表达、网络结构、off-policy 更新语义优先对齐 upstream。
- `SEGAC_R/scripts/run_batch.py`：
  - 改为外层批量编排器。
  - 对 `train_ods_ref` 与 `eval_ods_ref` 中的每个 OD 分别执行一次单 OD 正式训练与评估。
  - `train` 与 `eval` 聚合结果分开列出，再统一汇总。
- `SEGAC_R` batch 主指标：
  - 仍保留 `eval_ods_ref` 聚合均值作为公共主指标。
  - 但语义改为 `per_od_single_train_then_loaded_policy_eval_same_od`，不再声称 shared learner 的跨 OD 泛化训练。
- `SEGAC_R` 文档必须明确：
  - 论文原仓库是单 OD 训练范式。
  - 当前维护版 batch 只是对多个单 OD 正式运行做仓库级聚合。

### 6.1.2.1 当前 SEGAC_R 加速修正边界

- 本轮允许做的加速只限于不改变算法原理和正式指标口径的工程收敛：
  - 修正 `single` 对 `eval` 配置的绑定，让顶层 preset 的评估预算真正生效
  - 将 child `single` 的 `after_train` 评估改为可关闭，并在 formal `batch` 默认关闭
  - 移除 off-policy replay 中未被 actor / critic 实际使用的 importance `weights` 计算
  - 为 `batch` 增加 OD 级分片 / 并行执行能力，但不改每个 child run 的训练语义
- 本轮 `SEGAC_R` 加速后的新增配置面：
  - `eval.eval_test_per_epoch`：single 训练期评估间隔默认来源
  - `eval_after_train.enable`：是否执行 child single 的 `after_train` 评估
  - `batch_runtime.max_workers`：batch 本地并行 worker 数
  - `batch_runtime.shard_count / shard_index`：batch OD 分片执行
- 本轮不允许：
  - 修改 SEGAC 的 actor / critic 更新公式
  - 修改 reward / budget / success 定义
  - 将 formal path 改回 shared multi-OD learner

### 6.1.3 当前 SEGAC_R 正式命令

正式运行命令：

```bash
uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml
uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/anaheim_shared_50x50_batch.yaml
```

本轮重构后的最小验证命令：

```bash
uv run python -m pytest -q SEGAC_R/tests/test_template_entrypoints.py SEGAC_R/tests/test_offpolicy_stability.py SEGAC_R/tests/test_trainer_early_stop.py
uv run python -m pytest -q test_replication_layout.py
```

### 6.1.1 当前主 benchmark OD 合同

- `SiouxFalls` 正式合同现在只保留：
  - `shared_train_10`
  - `shared_eval_10`
- `SiouxFalls` 继续尽量保持 all-to-one 形式，正式 destination 为 `22`。
- `DDP_R` maintained batch path:
  - `train_ods_ref = shared_train_10`
  - `eval_ods_ref = shared_eval_10`
  - `od_limit = 20`
- `GP3_R` maintained batch path:
  - `train_ods_ref = shared_train_10`
  - `eval_ods_ref = shared_eval_10`
  - `effective_od_pair_count = 20`
- `CTD_R` maintained batch path:
  - `train_ods_ref = shared_train_10`
  - `eval_ods_ref = shared_eval_10`
  - `effective_od_pair_count = 20`
- `FMA_R` maintained batch path:
  - `train_ods_ref = shared_train_10`
  - `eval_ods_ref = shared_eval_10`
  - `effective_od_pair_count = 20`
- 其余 3 个当前正式 batch 面也统一记录 split 合同：
  - `SEGAC_R / GE_DDRL_R`：原生使用 `shared_train_10 -> shared_eval_10`
  - `GP4_R`：formal scenario 同样记录 `shared_train_10 -> shared_eval_10`，当前公开 batch 汇总现 materialize merged `20` 个 OD
- `Anaheim` 正式合同现在只保留：
  - `shared_train_50`
  - `shared_eval_50`
- `Anaheim` 在公开需求矩阵上无法凑成严格单 destination 的 `50 + 50`，因此当前 formal contract 采用“尽量 all-to-one”的分块方式：
  - `shared_train_50`：以 destination `30` 为主，补少量 destination `38`
  - `shared_eval_50`：以 destination `18` 为主，补少量 destination `29`
- `DDP_R` maintained Anaheim batch path:
  - `train_ods_ref = shared_train_50`
  - `eval_ods_ref = shared_eval_50`
  - `od_limit = 100`
- `GP3_R` maintained Anaheim batch path:
  - `train_ods_ref = shared_train_50`
  - `eval_ods_ref = shared_eval_50`
  - `effective_od_pair_count = 100`
- `CTD_R` maintained Anaheim batch path:
  - `train_ods_ref = shared_train_50`
  - `eval_ods_ref = shared_eval_50`
  - `effective_od_pair_count = 100`
- `FMA_R` maintained Anaheim batch path:
  - `train_ods_ref = shared_train_50`
  - `eval_ods_ref = shared_eval_50`
  - `effective_od_pair_count = 100`
- `SEGAC_R / GE_DDRL_R` maintained Anaheim batch path:
  - `train_ods_ref = shared_train_50`
  - `eval_ods_ref = shared_eval_50`
- `GE_DDRL_R` Anaheim 当前实际执行语义：
  - 从当前 `shared_train_50 + shared_eval_50` 的 `100` 个 OD 中提取 `4` 个同 destination split 组
  - 依次训练 `4` 次，再统一聚合评估结果
  - train-side 和 eval-side after-load 评估分开列出，再统一汇总
- `GP4_R` maintained Anaheim batch path:
  - `train_ods_ref = shared_train_50`
  - `eval_ods_ref = shared_eval_50`
  - `effective_od_pair_count = 100`

### 6.2 当前应该做

1. 对所有 official run config 先做 loader 校验，再做长跑
2. 不再维护仓库级一键启动脚本；批量运行时直接使用本文件列出的项目级 `uv run python ...` 正式命令
3. 对训练型项目结果统一记录：
   - `training_device_requested`
   - `training_device_resolved`
   - `online_eval_device_requested`
   - `online_eval_device_resolved`
   - `cpu_after_load_eval_time_s` 或同类字段
4. 清理已确认中断的半成品日志和无效输出，避免误读
5. comparison 输出中明确：
   - 设备说明
   - 代理 / surrogate / approximation 边界
   - 哪些项目只能做参考对照
6. 当前机器若 `cuda` 不可用，结果中必须诚实保留：
   - `requested_device = cuda`
   - `resolved_device = cpu`
7. 子项目清理时，优先删除：
   - `artifacts/logs` 下的历史 comparison / smoke / scan 日志
   - `artifacts/tuning` 下的旧 smoke / single-slot / 临时目录
   - legacy `outputs/` 目录中的历史快照
   - 临时测试目录和明显无效的空目录
   - 明显错误或废弃的 configs 目录项
8. 清理时保留：
   - 当前 `artifacts/official/benchmarks/*` 正式结果
   - 当前正在运行或刚完成的正式任务相关目录
   - 仍被测试或 README 引用的 configs 文件
9. 当前新增：在继续 `Anaheim` 长跑前，优先审计并修复 `GP4_R` 在轻量参数下仍约 `12` 分钟 / OD 的 CPU 瓶颈，重点排查：
   - 重复的 Gaussian posterior / covariance 子块构造
   - backbone 重复求值
   - 评估阶段不必要的重复 rollout
   - 可缓存但未缓存的状态与路径计算
10. 当前新增：优先收紧 `CTD_R` 训练核心中与算法更新无关的重复开销，先做：
   - 仅在 `interval / final episode` 计算 policy extraction 与 `current_objective`
   - 将训练期 policy extraction 改为 tensor-native，避免每轮 `q_table` Python 化
11. 当前新增：继续修复 `CTD_R` 在 `Anaheim destination 18 / 30 / 38` 上的系统性失稳，重点排查：
   - `path_matches_reference = false` 的 destination 簇级聚集模式
   - `policy_path_success_rate = 0` 与频繁路径冲突的共同失稳来源
   - 训练更新、候选路径生成与最终 selection rule 在大图上的 Anaheim 适配性
12. 为 `comparison` 维护一个只读 notebook 调试面：
   - 扫描各项目 `artifacts/official/benchmarks/` 的顶层 `benchmark_report.json`
   - 明确显示最新产物时间
   - 允许一页查看项目 x benchmark 状态矩阵
   - 允许直接查看已生成的 `comparison/outputs/*.json` 时间与行数
13. 当前新增：为根级 `frontend/` 维护一个静态结果 bundle 与本地 serve 入口：
   - `frontend/scripts/build_frontend_bundle.py`
   - `frontend/scripts/serve.py`
   - `frontend/web/data/result_explorer_bundle.json`

### 6.3 当前可选补充

1. 对泛化型方法补充 disjoint train/eval supplementary audit
2. 补充更多 CPU after-load 在线规划性能测试
3. 提高 resume / checkpoint 恢复能力

### 6.4 当前 Anaheim 验证任务

1. 以 `anaheim_shared_50x50_v1` 作为中等规模 formal verification surface
2. 审查 7 个项目 `Anaheim` smoke 与 batch 结果是否完整
3. 明确哪些项目已完成 batch，哪些项目当前只完成 smoke
4. 在论文和 comparison 中把 `Anaheim` 写成双主 benchmark 的第二层，而不是附录降级面
5. 在论文中把 `Anaheim` 写成双主 benchmark 的第二面，而不是附录降级面

## 7. 当前执行顺序

严格按下面顺序推进：

### 阶段 P0：毕业设计实验规划文档化

1. 基于当前工程状态冻结 `MyPaper/docs/experiment_plan.md`
2. 将实验部分固定为：
   - `EP0` 系统正确性验证
   - `EP1` SiouxFalls 共享基线
   - `EP2` Anaheim 中等规模验证
   - `EP3` 跨数据集对照与 supplementary audit
3. 把第 4 章的表图清单、章节顺序和风险降级策略一起固定下来
4. 将论文结果叙事固定为 benchmark-first，而不是工程执行日志式写法

### 阶段 A：SiouxFalls 共享基线校验

1. 重建并审查 7 项目 `SiouxFalls shared v1` 项目侧结果
2. 固定 shared baseline、supplementary audit 和分层 comparison 口径
3. 明确 `SiouxFalls` 作为默认共享 benchmark 的论文表述和结论边界

### 阶段 B：Anaheim 中等规模验证

1. 确认 `Anaheim` 当前正式面固定为尽量 all-to-one 的 `50 + 50` 合同
2. 先完成 `GP4_R` Anaheim 单 OD 性能热点审计与缓存修复，再继续该项目的正式 batch
3. 先修复 `CTD_R` 在 `destination 18 / 30 / 38` 上的系统性失稳，再继续把该项目 Anaheim 结果视作正式可比较面
4. 审查 7 项目 `anaheim_shared_50x50_v1` formal config 与结果目录
5. 跑通并记录 7 项目 `Anaheim` 中等规模验证结果
6. 明确哪些项目完成到 smoke，哪些完成到正式 batch

### 阶段 C：论文缓存与阅读基线

1. 统一读取 `.paper/` 中的 7 篇原始论文 PDF
2. 解压 `MyPaper/docs/Paper.zip` 并将 7 份说明保留到仓库内固定目录
3. 将以上信息统一写入 `docs/PAPER_NOTES.md`
4. 记录 benchmark 组织参考论文 `SEVAC` 的章节写法与可借鉴实验结构

### 阶段 D：Chengdu 配置与入口校验

1. 检查 7 个 tuned5 official run config 是否能被各自 loader 正常解析
2. 检查 run / scenario / preset 是否与 `shared_eval_tuned5` 一致
3. 检查 output 路径、benchmark 元数据、日志目录是否正确

### 阶段 E：跑通 Chengdu supplementary surfaces

1. 使用正式入口运行：
   - `DDP_R`
   - `GP3_R`
   - `CTD_R`
   - `SEGAC_R`
   - `FMA_R`
   - `GP4_R`
   - `GE_DDRL_R`
2. 只把已经具备可信公共路径的项目作为仓库侧补充 benchmark 证据
3. 允许长跑，但必须保留可判断进度的日志
4. 出现失败时优先修根因，不做无关重构

### 阶段 F：结果审查与修正

1. 对照 `docs/PAPER_NOTES.md` 审查 `SiouxFalls / Anaheim` 主 benchmark 结果是否合理
2. 对照 `docs/PAPER_NOTES.md` 审查 `Chengdu` 已完成补充结果的边界是否写清楚，但不并入当前论文正文
2. 如结果明显异常，优先检查：
   - 预算定义
   - 训练轮数
   - rollout / evaluation 样本数
   - output schema
   - surrogate/reference 口径
3. 必要时允许小范围修改算法代码和数据适配

### 阶段 G：设备与性能口径收口

1. 将 `SEGAC_R` / `GE_DDRL_R` 的训练设备和 CPU after-load 在线评测字段写入正式结果
2. 将 `CTD_R` 的训练设备和 CPU 在线评测字段写入正式结果
3. 将 `DDP_R / GP3_R / FMA_R / GP4_R` 明确标记为当前 CPU-only 规划路径
4. 在 comparison 中明确设备使用差异

### 阶段 H：补充 benchmark 延展

1. 从 tuned5 结果微调到 `50 / 100 OD`
2. 只在补充 benchmark 角色明确后再固化 Chengdu 参数
3. 生成主 benchmark comparison 与 `Chengdu` supplementary evidence summary
4. 输出论文文字结论

## 8. comparison 职责

comparison 的职责已经固定为：

- 分别读取 `Sioux`、`Anaheim` 和 `Chengdu` 的正式结果
- 按同项目、同任务族、同可比指标做比较
- 不做一个混合总榜
- 可以提供 notebook 调试查询入口，但 notebook 也必须保持只读：
  - 只扫描项目侧 benchmark 结果与 `comparison/outputs/`
  - 不执行任何子项目 runner
  - 不引入第二套 comparison 真值

与 `frontend/` 的边界：

- `comparison` 继续承担仓库级结果聚合和 notebook 调试
- `frontend/` 只承担面向用户的地图配置驱动查看面
- 两者都不得直接变成子项目运行器

比较方式：

- `Mean-Std` 方法一组
- `SOTA / on-time` 方法一组
- `Universal` 方法单独保留其任务族语义
- `FMA_R` 保持 lower-bound 语义
- `DDP_R` 保持 `CTP` 语义

最终必须明确：

- 哪些是严格同口径对比
- 哪些只是参考对比
- 哪些存在 surrogate / approximation / dataset contract 偏离

## 9. 交付物要求

当前阶段至少要维护这些产物：

- [docs/PAPER_NOTES.md](docs/PAPER_NOTES.md)
- [docs/chengdu_tuned5_status.md](docs/chengdu_tuned5_status.md)
- [MyPaper/docs/experiment_plan.md](MyPaper/docs/experiment_plan.md)
- [MyPaper/docs/paper_zip_extracted/README.md](MyPaper/docs/paper_zip_extracted/README.md)
- [frontend/README.md](frontend/README.md)
- [frontend/web/data/result_explorer_bundle.json](frontend/web/data/result_explorer_bundle.json)

在最终四场景 comparison 阶段，还必须新增或更新：

- Chengdu 最终状态文档
- Sioux vs Chengdu comparison 总结文档
- 论文图表与结果说明对应文档

每次正式收口应至少包含：

- 哪些文件被改动
- 为什么改
- 每个项目最终配置路径
- 每个项目最终运行命令
- 每个项目最终主指标
- 调参摘要
- 设备说明
- 与论文一致或必要偏离的边界说明

### 9.1 仓库级运行命令索引

以下命令默认都从仓库根 `RSPPaperReplication/` 执行。

前端命令：

- `uv run python frontend/scripts/build_frontend_bundle.py`
- `uv run python frontend/scripts/serve.py`

`SiouxFalls` 正式命令：

- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/siouxfalls_shared_batch.yaml` (`CPU-only`)
- `uv run python GP3_R/scripts/run_batch.py GP3_R/configs/runs/siouxfalls_shared_batch.yaml` (`cuOSQP requested; fallback to builtin OSQP if CUDA backend unavailable`)
- `uv run python CTD_R/scripts/run_batch.py CTD_R/configs/runs/sioux_shared_benchmark_batch.yaml` (`GPU train + CPU online eval`)
- `uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml` (`GPU train + CPU after-load eval`)
- `uv run python FMA_R/scripts/run_batch.py FMA_R/configs/runs/sioux_shared_benchmark_batch.yaml` (`CPU-only`)
- `uv run python GP4_R/scripts/run_batch.py GP4_R/configs/runs/sioux_shared_benchmark_batch.yaml` (`CPU-only`)
- `uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/sioux_shared_benchmark_batch.yaml` (`GPU train + CPU after-load eval`)

`Anaheim` 正式命令：

- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`CPU-only`, internal contract = `anaheim_shared_50x50_v1`)
- `uv run python GP3_R/scripts/run_batch.py GP3_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`cuOSQP requested; fallback to builtin OSQP if CUDA backend unavailable`, internal contract = `anaheim_shared_50x50_v1`)
- `uv run python CTD_R/scripts/run_batch.py CTD_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`GPU train + CPU online eval`, internal contract = `anaheim_shared_50x50_v1`)
- `uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`GPU train + CPU after-load eval`, internal contract = `anaheim_shared_50x50_v1`)
- `uv run python FMA_R/scripts/run_batch.py FMA_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`CPU-only`, internal contract = `anaheim_shared_50x50_v1`)
- `uv run python GP4_R/scripts/run_batch.py GP4_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`CPU-only`, internal contract = `anaheim_shared_50x50_v1`)
- `uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`GPU train + CPU after-load eval`, internal contract = `anaheim_shared_50x50_v1`)

当前 `GP4_R` 的 Anaheim 正式入口已经从 shared default 分离，固定使用 `configs/presets/gp4_anaheim_default.yaml`：

- `sampling_count = 4`
- `backbone_sample_count = 2`
- `evaluation_samples = 4`
- `max_rollout_steps = 64`

原因：

- 原 shared default `64 / 16 / 128 / 128` 在 Anaheim 上过重
- `anaheim_shared_smoke` 旧参数下第 `1/128` 个 episode 就耗时约 `307s`
- 切到 Anaheim 专用 preset 后，同一 smoke 已先收敛到约 `42.8s`，随后进一步把 `evaluation_samples` 减到 `4` 后收敛到约 `29.7s`
- 首个正式 batch OD `19 -> 30` 单跑约 `18.7s`

`Chengdu tuned5` 补充调参命令（统一使用 `configs/legacy/runs/`）：

- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml` (`CPU-only`)
- `uv run python GP3_R/scripts/run_batch.py GP3_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml` (`cuOSQP requested; fallback to builtin OSQP if CUDA backend unavailable`)
- `uv run python CTD_R/scripts/run_batch.py CTD_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml` (`GPU train + CPU online eval`)
- `uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml` (`GPU train + CPU after-load eval`)
- `uv run python FMA_R/scripts/run_batch.py FMA_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml` (`CPU-only`)
- `uv run python GP4_R/scripts/run_batch.py GP4_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml` (`CPU-only`)
- `uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/legacy/runs/chengdu_weekday_peak_tuned5_official.yaml` (`GPU train + CPU after-load eval`)

`Chengdu` 补充 multi-OD 命令（统一使用 `configs/legacy/runs/`）：

- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/chengdu_weekday_peak_multi_od_official.yaml` (`CPU-only`)
- `uv run python GP3_R/scripts/run_batch.py GP3_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml` (`cuOSQP requested; fallback to builtin OSQP if CUDA backend unavailable`)
- `uv run python CTD_R/scripts/run_batch.py CTD_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.json` (`CPU-only`)
- `uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml` (`GPU train + CPU after-load eval`)
- `uv run python FMA_R/scripts/run_batch.py FMA_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml` (`CPU-only`)
- `uv run python GP4_R/scripts/run_batch.py GP4_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml` (`CPU-only`)
- `uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/legacy/runs/chengdu_weekday_peak_multi_od_official.yaml` (`GPU train + CPU after-load eval`)

## 10. 当前注意事项

- `nvidia-smi` 当前不可用时，不要假装已经完成 GPU 训练
- 对训练型项目，可以先把设备契约写对，再在 GPU 环境恢复后真正重跑
- 单 OD 不再作为主调参面
- 不要把 `single_slot` 的旧结果混进 tuned5 或最终 comparison
- 不要删除正式入口
- 不要将临时脚本伪装成正式路径

## 11. 当前下一步

当前最近一步任务是：

1. 先整理当前工作区改动，修正文档失效入口，并按 `SEGAC_R / comparison+frontend / MyPaper+docs` 主题分批提交
2. 为当前仓库配置发布用的仓库级 `git` 身份，并将远端 `origin` 指向 `https://github.com/KDH-KDHKDH/RSP_R`
3. 在提交历史与远端配置稳定后，再继续回到 `SiouxFalls + Anaheim` 主 benchmark 与论文主线收口

## 11.1 用户执行命令

本轮 `SiouxFalls 10+10 / Anaheim 50+50` 数据合同收口后，需要由用户手动执行以下验证命令。

数据与配置层断言：

- `uv run python -m pytest -q test_canonical_anaheim_data.py test_canonical_siouxfalls_data.py test_replication_layout.py`
- `uv run python -m pytest -q DDP_R/tests/test_phase1_skeleton.py GP3_R/tests/test_phase0_scaffold.py GP3_R/tests/test_source_alignment.py`
- `uv run python -m pytest -q CTD_R/tests/test_single_run.py CTD_R/tests/test_batch_run.py`
- `uv run python -m pytest -q SEGAC_R/tests/test_template_entrypoints.py FMA_R/tests/test_phase1_single_run.py GP4_R/tests/test_phase0_scaffold.py GE_DDRL_R/tests/test_phase0_scaffold.py`

正式批量算法运行：

- 按本文件前述 `SiouxFalls` / `Anaheim` 项目级正式命令逐项执行

## 12. 执行要求

- 每一轮开始前先审计并重述用户当前要求，再判断是否需要更新本文件中的当前任务、执行顺序或交付要求
- 先读代码、配置、现有 artifacts，再修改
- 每做完一个关键阶段，先进行最小验证
- 发现错误时优先修最靠近根因的一层
- 修改必须局部化、可解释、可审计
- 任何新的当前任务、当前顺序、当前检查项变化，都先更新本文件
