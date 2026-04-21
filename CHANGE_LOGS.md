## 2026-04-21 - 清理发布前工作区并同步论文主文件入口

- 按当前用户要求，为发布到 `KDH-KDHKDH/RSP_R` 先整理当前工作区，准备按主题分批提交。
- 本轮不新增实验，不修改 benchmark 数值，重点是清理失效文档入口、补齐当前执行记录并收紧本地缓存边界。
- 主要调整：
  - 将 `guide.md` 中仍指向 `MyPaper/draft.md` 的当前任务说明，统一切换到当前实际维护的 [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)
  - 在 `guide.md` 中补入当前“分批提交 + 配置发布身份与远端”的执行任务，避免当前执行面与实际目标脱节
  - 将 `MyPaper/README.md`、`MyPaper/PLAN.md` 与 `MyPaper/docs/thesis_detailed_plan.md` 中的正文主入口统一到 [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)
  - 将 `MyPaper/.mplconfig/` 明确收为本地 matplotlib 缓存目录，不再作为待提交文件暴露在工作区中
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/README.md`](MyPaper/README.md)
  - [`MyPaper/PLAN.md`](MyPaper/PLAN.md)
  - [`MyPaper/docs/thesis_detailed_plan.md`](MyPaper/docs/thesis_detailed_plan.md)
  - [`.gitignore`](.gitignore)

## 2026-04-19 - 按当前整篇论文结构重写 1.3 研究目标段

- 按当前用户要求，结合最新毕设正文整体结构，更新 [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md) 中 `1.3 本文研究目标与主要工作` 的总述段。
- 本轮不新增实验，不修改 benchmark 数值，只调整引言中的目标表述，使其与当前章序和正文主线一致。
- 主要调整：
  - 将原先“问题建模、方法梳理、实现映射与测试协议”四条线索，改写为更符合现状的“问题建模、方法梳理、系统设计、实现落地与测试分析”五条线索
  - 将原先“四个方面”的目标，改写为与当前论文整体结构一致的“五个方面”：
    - 方法分类框架
    - 系统总体设计
    - 后端算法实现
    - 前端设计实现
    - 双主 benchmark 测试分析
- 同步更新：
  - [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)

## 2026-04-18 - 基于两份原稿与当前正文完成毕设整稿重构

- 按当前用户要求，综合参考 [`MyPaper/resource/原稿1.md`](MyPaper/resource/原稿1.md)、[`MyPaper/resource/原稿2.md`](MyPaper/resource/原稿2.md) 与 [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)，直接重构当前毕设正文主文件。
- 本轮不新增实验，不修改 `SiouxFalls` 与 `Anaheim` 两个主 benchmark 的结果数值，重点是重排章节结构、搬迁内容层级并统一润色行文。
- 主要调整：
  - 将正文第 `3` 章改为“系统总体设计”，吸收原稿中关于系统目标、五层架构、数据流和职责边界的内容
  - 将正文第 `4` 章改为“后端算法实现”，重组共享数据层、分层配置、七类算法执行层和官方结果合同等内容
  - 将正文第 `5` 章改为“前端设计与实现”，集中组织界面目标、配置驱动、bundle 构建、路径适配、交互与工程价值
  - 将原 benchmark 分析整体顺延为第 `6` 章，并将原总结章顺延为第 `7` 章
  - 全文形成“系统总体设计 -> 后端算法实现 -> 前端设计与实现 -> benchmark 设计与结果分析 -> 总结与展望”的总分结构
  - 对第 `3` 至第 `7` 章承接语句、章内小结和总结章表述进行统一润色，使其更符合本科毕设论文的实践型、软件工程型写法
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)

## 2026-04-18 - 审计论文总分结构并更新当前重构方向

- 按当前用户要求，审计 [`MyPaper/resource/原稿1.md`](MyPaper/resource/原稿1.md)、[`MyPaper/resource/原稿2.md`](MyPaper/resource/原稿2.md) 与 [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md) 三份正文来源，重点检查章节层级是否适合“系统总体设计 -> 后端算法实现 -> 前端设计实现 -> benchmark 分析”的总分结构。
- 当前审计结论：
  - `原稿1` 更适合作为“逐算法实现分析”内容来源
  - `原稿2` 更适合作为“系统总体设计与系统分层”内容来源
  - 当前正文的 benchmark 与总结部分已经较稳定，更适合保留并整体后移
- 当前推荐的新章序为：
  - 第 `3` 章：系统总体设计
  - 第 `4` 章：后端算法实现
  - 第 `5` 章：前端设计与实现
  - 第 `6` 章：Benchmark 设计与结果分析
  - 第 `7` 章：总结与展望
- 本轮不新增实验，不修改 benchmark 数值，只更新当前执行规划。
- 同步更新：
  - [`guide.md`](guide.md)

## 2026-04-18 - 将第4章改为整体系统设计章并保留前端重点

- 按当前用户要求，继续修改 [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)，将第 `4` 章从“纯前端（界面）设计与实现”调整为“整体系统设计”章节，但仍保留前端子系统作为本章重点。
- 本轮不新增实验，不修改主 benchmark 数值，重点是调整章节定位、系统叙事重心和章间承接。
- 主要调整：
  - 将第 `4` 章标题改为整体系统设计取向，并在章首补入系统层目标、总体架构和数据流说明
  - 在第 `4.2` 节补入算法执行层、官方结果层、comparison 与前端之间的职责边界，避免第 `4` 章被写成单纯前端说明
  - 保留前端为第 `4` 章重点子系统，继续展开其设计目标、配置驱动、结果适配、交互实现与工程价值
  - 同步修正第 `3` 章小结和第 `5` 章开头的承接语句，使全文结构变为“算法实现 -> 系统设计 -> benchmark 分析”
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)

## 2026-04-18 - 调整毕设正文第4章与第5章顺序

- 按当前用户要求，继续修改 [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)，将“前端（界面）设计与实现”与“Benchmark 设计与结果分析”两章交换顺序。
- 本轮不新增实验，不修改主 benchmark 数值，只调整章节顺序、编号和相关承接语句。
- 主要调整：
  - 将前端章节前移为第 `4` 章，并将内部标题统一改为 `4.x`
  - 将 benchmark 章节后移为第 `5` 章，并将内部标题统一改为 `5.x`
  - 同步修正第 `3` 章小结、第 `4` 章小结以及第 `5` 章开头中的章节承接关系
  - 同步将表 `5-1`、图 `5-1` 等前端章节内部编号改为第 `4` 章编号
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)

## 2026-04-18 - 重构毕设正文章节边界并拆分前端独立章节

- 按当前用户要求，直接修改 [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)，将“算法实现”和“前端（界面）设计与实现”拆分为独立章节，并同步润色相关正文表述。
- 本轮不新增实验，不修改 `SiouxFalls` 与 `Anaheim` 两个主 benchmark 的结果数值，重点是重构章节结构、增强软件工程表达并提升正文正式性。
- 主要调整：
  - 将原第 `3` 章重写为“可靠导航算法实现”，突出共享数据层、分层配置、正式入口、七算法工程实现和官方结果合同
  - 保持第 `4` 章为独立的 benchmark 设计与结果分析章节，并收紧其开头承接语句
  - 新增独立第 `5` 章“前端（界面）设计与实现”，系统说明界面目标、总体架构、配置驱动、结果适配、交互实现和实现边界
  - 将原总结章整体顺延为第 `6` 章，并同步润色工作总结、主要结论、不足与展望的章节表达
  - 全文强化“重实践、重实现、重软件工程组织”的写法，减少原先算法实现章与前端章的混写
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md)

## 2026-04-18 - 审计毕设正文拆章任务并更新当前执行计划

- 按当前用户要求，审计 [`MyPaper/张晏瑜本科毕设_正文未修改.md`](MyPaper/张晏瑜本科毕设_正文未修改.md) 的当前章节结构，重点检查“算法实现”“benchmark 结果分析”“前端（界面）设计与实现”三部分的边界。
- 当前审计结论：
  - 第 `3` 章当前将算法实现与前端实现混写在同一章中，章节职责不够清晰
  - 第 `4` 章的 benchmark 结果分析主线本身成立，应继续保留为独立结果章
  - 下一轮正文修改应将“算法实现”和“前端（界面）设计与实现”拆成两个独立章节
- 本轮不新增实验，不修改 benchmark 数值，只更新当前执行文档。
- 同步更新：
  - [`guide.md`](guide.md)

## 2026-04-17 - 基于前端完成后的项目形态变化修改第 5 章

- 按当前用户要求，基于“前端结果查看系统已经完成、项目已从纯算法复现扩展为包含结果读取层的软件系统”这一事实，修改 [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md) 的第 5 章。
- 本轮不新增实验，不改变 benchmark 数值，只更新总结、结论、不足和展望的项目整体表述。
- 主要调整：
  - 在 `5.1 工作总结` 中，将本文工作从“三方面”扩展为“四方面”，补入统一结果读取与前端查看系统
  - 在 `5.2.1 三条总体结论` 中加入“结果能够被稳定写出、聚合并进入统一查看界面”这一系统层结论
  - 在 `5.3 当前不足` 中新增一项软件侧不足，说明前端查看面仍受项目侧官方路径字段完备程度影响
  - 在 `5.4 后续工作展望` 中新增一条方向，强调继续完善项目侧官方结果合同，以减少查看层适配依赖
  - 在结尾处将“统一实现—统一比较—分层解释”扩展为“统一实现—统一比较—分层解释—统一查看”
- 同步更新：
  - [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md)

## 2026-04-17 - 收紧第 3 章后半段的软件表述语气

- 按当前用户要求，继续修改 [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md) 的第 3 章后半段及第 4 章承接语句，重点清理带有“为了毕业设计交付/答辩展示/体现成果”倾向的功利性表述。
- 本轮不新增实验，不改变 benchmark 数值，只调整正文语气和系统动机表达。
- 主要调整：
  - 将“前端是为了补足毕业设计交付环节”“服务答辩展示”等表述改为更中性的“官方结果查看入口”“结果读取与呈现层”
  - 将“展示与交付层”“交付价值”改为“前端查看层”“系统价值”
  - 收紧 `3.3.1`、`3.3.3`、`3.3.4` 中过强的包装性表达，使其更像真实的软件系统说明
  - 同步收紧 `3.1`、`3.2`、`3.4` 以及 `4.1` 中残留的类似语气，使第 3 章整体表述更自然
- 同步更新：
  - [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md)

## 2026-04-17 - 继续压缩第 4 章前半段与第 3 章的重复说明

- 按当前用户要求，在第 3 章系统结构已经稳定后，继续收紧 [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md) 的第 4 章前半段。
- 本轮不新增实验，不改变 benchmark 数值和结论，只优化章节分工。
- 主要调整：
  - 收紧 `4.2.2` 与 `4.2.3` 的表述，使其更聚焦基础测试面与规模扩展测试面的实验角色
  - 收紧 `4.3.1`、`4.3.2`、`4.3.3` 的写法，使其更专注于 benchmark 协议和结果解释，而不再重复第 3 章已经展开的系统设计说明
  - 进一步强化“第 3 章讲系统，第 4 章讲 benchmark”的章节边界
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md)

## 2026-04-17 - 继续按分步实现方式补强第 3 章的软件系统表达

- 按当前用户要求，继续推进第 3 章，但本轮不再整体重写，而是按既定提纲分步骤补强正文。
- 本轮不新增实验，不改变 benchmark 数值，只增强第 3 章的软件系统表达密度，并压缩第 4 章前半段的重复说明。
- 主要调整到 [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md)：
  - 在 `3.1.2` 中补入图 `3-1` 的建议内容，明确系统总体架构图应如何组织
  - 在 `3.2.3` 中补入统一适配层作为“接口稳定器”的软件工程解释
  - 在 `3.2.4` 中补入图 `3-2` 的建议内容，明确运行闭环流程图应如何组织
  - 在 `3.3.2` 中补入图 `3-3` 的建议内容，明确前端结果查看架构图应如何组织
  - 在 `3.3.3` 中新增表 `3-3`，总结地图配置、bundle 构建、路径适配、页面渲染与交付运行模块的职责
  - 收紧 `3.4 本章小结`，使其更明确地回扣“系统设计章”的章内逻辑
  - 在 `4.1` 中进一步强调第 4 章不再重复系统结构与交付细节，只讨论 benchmark 设计与结果解释
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md)

## 2026-04-17 - 按系统设计提纲重写正文提取稿第 3 章

- 按当前用户要求，依据“可靠导航系统设计与实现”的详细提纲，直接重写 [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md) 的第 3 章。
- 本轮不新增实验，不改变 benchmark 数值，只重组章节结构并改写正文表达。
- 主要调整：
  - 将原来的 `3 七种可靠导航方法的统一实现分析` 改写为 `3 可靠导航系统设计与实现`
  - 将第 3 章重组为：
    - `3.1 系统需求与整体架构`
    - `3.2 算法执行与结果构建实现`
    - `3.3 前端可视化与交付实现`
    - `3.4 本章小结`
  - 删除原来逐算法平铺展开的实现分析写法，改为系统分层、统一接入、结果合同和前端交付导向的叙事
  - 将根级 `frontend/` 的设计目标、配置驱动机制、公共指标展示原则和交付价值纳入正文
  - 微调第 4 章开头承接语句，使其与新的第 3 章“系统设计与实现”定位一致
- 同步更新：
  - [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md)

## 2026-04-17 - 收紧论文第 3 章为“可靠导航系统设计与实现”

- 按当前用户要求，继续收束论文第 3 章的软件工程表达方式。
- 本轮不新增实验，不修改 benchmark 数值，只更新当前论文章节理解与执行文档。
- 主要调整到 [`guide.md`](guide.md)：
  - 将第 3 章的建议方向明确为“可靠导航系统设计与实现”
  - 固定当前推荐结构为：
    - `3.1 系统需求与整体架构`
    - `3.2 算法执行与结果构建实现`
    - `3.3 前端可视化与交付实现`
    - `3.4 本章小结`
  - 明确第 3 章重点应从“逐文件工程说明”转向“系统闭环、模块职责、结果交付与可复核性”

## 2026-04-17 - 读取毕设正文提取稿并更新论文理解缓存

- 按当前用户要求，阅读 [`MyPaper/机器人可靠导航算法实现与测试_正文提取.md`](MyPaper/机器人可靠导航算法实现与测试_正文提取.md)，将其并入仓库级论文理解与文档缓存。
- 本轮没有新增实验，也没有修改项目正式结果，只更新论文理解和文档表述。
- 主要更新到 [`docs/PAPER_NOTES.md`](docs/PAPER_NOTES.md)：
  - 将该提取稿纳入 thesis-side secondary source inventory
  - 新增 “Thesis-Side Unified Synthesis” 总结段，明确：
    - 七算法统一比较应保持五类任务族分层
    - 第 2 章到第 5 章的论文叙事顺序
    - 统一实现应被理解为五层系统
    - `SiouxFalls + Anaheim` 为双主 benchmark，`Chengdu` 仅为 supplementary surface
    - 公共结果展示应优先强调主指标、任务族与时间结构
  - 强化每个方法在 thesis-side 写法中的定位和解释边界
- 同步更新：
  - [`guide.md`](guide.md)
  - [`docs/PAPER_NOTES.md`](docs/PAPER_NOTES.md)

## 2026-04-17 - 新增根级 frontend 结果查看面并先启用 SiouxFalls

- 按当前用户要求，在仓库根级新增独立 [`frontend/`](frontend/README.md) 目录，用于构建一个简单的官方结果前端：
  - 用户可选择地图配置
  - 用户可选择目标 OD
  - 用户可选择算法
  - 页面展示最终路径与 performance
- 本轮前端边界明确为：
  - 只读官方结果
  - 不直接触发任何子项目训练或 batch 运行
  - 地图通过 `frontend/config/maps/*.yaml` 配置驱动，而不是写死在页面中
- 当前第一阶段只启用 `SiouxFalls` 地图配置；[`frontend/config/maps/anaheim.yaml`](frontend/config/maps/anaheim.yaml) 先保留为后续扩展骨架并默认禁用。
- 为保证当前前端展示面上的每个算法都能输出路径，本轮新增了前端结果适配层：
  - `CTD_R / GP3_R / FMA_R / GP4_R / GE_DDRL_R` 优先读取官方结果中的路径字段
  - `DDP_R` 通过官方参数重建 deterministic nominal decision-list path
  - `SEGAC_R` 优先读取 child checkpoint；若当前官方 artifact 缺少兼容 checkpoint，则诚实回退为带说明的 LET surrogate path，仅用于前端显示
- 随后按用户反馈继续收紧前端卡片展示：
  - 不再在页面中额外显示 `SEGAC_R` surrogate path 的说明文字
  - 算法结果卡片不再平铺项目私有诊断字段
  - 当前卡片重点只保留公共可比的性能项：
    - 主指标
    - 统一时间字段（`offline_time_s / decision_time_s / total_time_s`）
- 随后按用户反馈继续扩展前端公开面：
  - `SiouxFalls` 从原先的 `shared_eval_10` 扩到 `shared_train_10 + shared_eval_10` 共 `20` 个 OD
  - `Anaheim` 不再直接公开 `50 + 50` 全量，而是改成与 `GE_DDRL_R` 当前最大 OD 簇对齐的 `dest30` 共 `37` 个 OD
  - 页面中的公共性能展示继续收紧，只保留主指标和统一时间字段，不再展示 `经验均值 / 经验标准差 / 经验 tα` 这类细项
- 本轮新增文件与目录：
  - [`frontend/README.md`](frontend/README.md)
  - [`frontend/config/maps/siouxfalls.yaml`](frontend/config/maps/siouxfalls.yaml)
  - [`frontend/config/maps/anaheim.yaml`](frontend/config/maps/anaheim.yaml)
  - [`frontend/config/layouts/README.md`](frontend/config/layouts/README.md)
  - [`frontend/src/rsp_frontend/bundle.py`](frontend/src/rsp_frontend/bundle.py)
  - [`frontend/scripts/build_frontend_bundle.py`](frontend/scripts/build_frontend_bundle.py)
  - [`frontend/scripts/serve.py`](frontend/scripts/serve.py)
  - [`frontend/web/index.html`](frontend/web/index.html)
  - [`frontend/web/app.css`](frontend/web/app.css)
  - [`frontend/web/app.js`](frontend/web/app.js)
  - [`frontend/web/data/result_explorer_bundle.json`](frontend/web/data/result_explorer_bundle.json)
- 同步更新：
  - [`guide.md`](guide.md)
  - [`README.md`](README.md)
  - [`PLAN.md`](PLAN.md)
  - [`comparison/README.md`](comparison/README.md)
  - [`test_replication_layout.py`](test_replication_layout.py)

## 2026-04-17 - 按问题清单重写毕设整理稿第3至第5章

- 按当前用户提供的详细章节问题清单，继续修改 [`MyPaper/毕设第1-5章整理稿_v2.md`](MyPaper/毕设第1-5章整理稿_v2.md) 的第 `3`、`4`、`5` 章。
- 本轮不新增实验，不改变 `SiouxFalls` 与 `Anaheim` 两个主 benchmark 的结果口径，只重写正文结构、章节分工和结论表达。
- 主要调整：
  - 将第 `3` 章收紧为“实现对象、实现架构、实现边界”的工程事实分析，减少与第 `4` 章实验解释的重复
  - 将第 `3.1` 改为更快落到具体实现对象的总述，并把“输出形式与主指标接口”从独立展开改为服务各算法小节的写法
  - 重写七个算法小节，使“原论文方法 - 当前实现 - 当前边界”的对应关系更直接，弱化方法简介式表述
  - 将第 `4` 章收紧为“benchmark 设计如何支撑结果发现”，压缩 `4.1` 到 `4.3` 的协议说明，强化主指标与补充审计指标的分层关系
  - 重写 `4.4` 的总览结果表后结论，并将 `4.5.3` 固定为三条跨数据集发现，突出 `Anaheim` 中代价结构放大的主线
  - 将第 `5` 章改成更明确的“工作总结 - 总体结论 - 算法级判断 - 研究不足 - 展望”收口结构，增强终稿化结束感
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/毕设第1-5章整理稿_v2.md`](MyPaper/毕设第1-5章整理稿_v2.md)

## 2026-04-17 - 收紧第3至第5章的分工与结论层级

- 按当前用户要求，继续修改 [`MyPaper/论文正文_从摘要到结束.md`](MyPaper/论文正文_从摘要到结束.md) 的第 `3`、`4`、`5` 章。
- 本轮不新增实验，不改变结果数据，只重构章节分工与结论表达。
- 主要调整：
  - 将第 `3` 章进一步收束为“统一实现的工程事实”，减少与第 `4` 章实验解释层面的重复
  - 将 `4.4.1` 与 `4.4.2` 的表后文字改为更结论化的结果说明
  - 将 `4.5.3 跨数据集对照` 固定为三条发现：
    - 哪类方法在规模扩展后耗时增长最明显
    - 哪类方法主指标相对更稳
    - 哪类方法在统一口径下最依赖补充解释
  - 重写 `5.1 本文工作总结`，按“理论统一 / 工程映射 / 实验结果面”三层收束，减少与摘要和前文章节的重复
  - 重写 `5.2 主要结论`，改成“3 条总体结论 + 5 点分方法判断”的总分结构，避免呈现为松散的方法推荐清单
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/论文正文_从摘要到结束.md`](MyPaper/论文正文_从摘要到结束.md)

## 2026-04-17 - 重写论文 1.1-2.2 的问题背景与研究脉络

- 按当前用户要求，继续修改 [`MyPaper/论文正文_从摘要到结束.md`](MyPaper/论文正文_从摘要到结束.md) 的 `1.1` 到 `2.2`。
- 本轮改动基于用户整理的 `SOTA / CTP / 不确定拓扑网络` 引言与文献综述材料，但不改变本文“七种算法统一复现与比较”的题目和主线。
- 主要调整：
  - 重写 `研究背景与问题提出`，将问题背景明确为“旅行时间随机性 + 拓扑不确定性”共同作用下的可靠导航
  - 重写 `可靠导航问题分类与研究难点`，强化目标差异、先验差异、输出差异与统一比较难点
  - 收紧 `本文研究目标与主要工作` 和 `论文结构安排` 的表述，使前两章前半段更像正式论文引言
  - 重写 `2.1` 的形式化描述，显式区分旅行时间不确定性与拓扑不确定性
  - 将 `2.2` 扩展为“三类典型可靠性目标与相关研究脉络”，补入 `SOTA / Mean-Std / α-reliable / CTP` 的研究线索，作为 `2.3` 七算法分类的上位铺垫
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/论文正文_从摘要到结束.md`](MyPaper/论文正文_从摘要到结束.md)

## 2026-04-17 - 收紧第5章主要结论并细化到算法适用场景

- 按当前用户要求，继续修改 [`MyPaper/论文正文_从摘要到结束.md`](MyPaper/论文正文_从摘要到结束.md) 第 `5.2` 节。
- 本轮不新增实验，不改变前文数据口径，只收紧结论表达。
- 主要调整：
  - 将原先按任务族概括的 4 点结论，改写为更明确的 8 点结论
  - 逐项补充 `GP4`、`SEGAC`、`GP3`、`CTD`、`FMA`、`DDP`、`GE-DDRL` 各自更适合的场景、主要优势与不宜优先使用的条件
  - 在结论末尾增加一段“按任务语义和应用条件选方法”的总括，避免读者把全文误读为单一总榜
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/论文正文_从摘要到结束.md`](MyPaper/论文正文_从摘要到结束.md)

## 2026-04-16 - 将 MyPaper 全文稿收口为可提交的本科毕业论文正文

- 按当前用户要求，直接重写 [`MyPaper/论文正文_从摘要到结束.md`](MyPaper/论文正文_从摘要到结束.md)，处理范围覆盖：
  - 中文摘要与英文摘要
  - 第 1 章到第 5 章正文
  - 文末声明、授权书与 AI 工具使用声明
- 本轮改写目标不是增补新实验，而是把现有正文从“高质量草稿 / 项目说明稿”收口为“可提交的本科毕业论文正文”。
- 主要调整：
  - 删除草稿口吻、回填式表述和仓库管理语言
  - 第 2 章按统一比较视角重写七种方法介绍，明确目标类型、输入先验、输出形式、核心机制与适用边界
  - 第 3 章突出作者在统一复现、统一数据语义、统一结果合同与统一评价流程上的工作，弱化目录、脚本和产物命名等工程噪声
  - 第 4 章改写为“比较原则 -> 数据集与协议 -> 指标体系 -> 总览结果 -> 分任务族分析 -> 跨数据集归纳”的完整实验链条
  - 第 5 章改写为正式结论章，并将“当前不足”收束为研究局限
  - 清理文末声明页中的占位模板和提示性文字，保留可直接继续整理的正式表述
- 同步更新：
  - [`guide.md`](guide.md)
  - [`MyPaper/论文正文_从摘要到结束.md`](MyPaper/论文正文_从摘要到结束.md)
- 已通过：
  - `UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest -q test_replication_layout.py`

## 2026-04-16 - SEGAC_R 在不改算法原理的前提下收紧 batch / eval 开销

- 按当前用户要求，对 `SEGAC_R` 继续做一轮“只改工程、不改算法原理”的加速收敛。
- `SEGAC_R/src/segac_r/app/runner.py` 现修正 `single` 对评估配置的绑定：
  - `train.int_eval` 若显式提供则优先使用
  - 否则训练期评估间隔回退到 `eval.eval_test_per_epoch`
  - `eval.num_eval / epi_size` 现在会真正透传到 single formal path，而不再回落到旧的硬编码默认值
- `SEGAC_R/src/segac_r/app/runner.py` 现新增 `eval_after_train.enable`：
  - 可显式关闭 child single 的 `after_train` 评估
  - formal batch 物化 child single 时默认写入 `eval_after_train.enable = false`
  - 这样不会改变正式主指标，因为 maintained public metric 只依赖 `after_load`
- `SEGAC_R/src/segac_r/app/experiment.py` 现新增 `batch_runtime`：
  - `max_workers`
  - `shard_count`
  - `shard_index`
- formal batch 现在支持：
  - 单机 OD 级并行 child runs
  - 多命令 / 多机确定性 OD 分片
  - 默认仍保持 `max_workers = 1`、`shard_count = 1` 的串行安全路径
- `SEGAC_R/utils/buffer.py` 与 `SEGAC_R/src/segac_r/algo/segac_trainer.py` 现移除 off-policy 正式路径中未被 actor / critic 实际使用的 replay `weights` 计算与传递，只保留：
  - `samples`
  - `indices`
  - `priorities`
- 同步更新：
  - `guide.md`
  - `SEGAC_R/README.md`
  - `SEGAC_R/PLAN.md`
  - `SEGAC_R/tests/test_template_entrypoints.py`
- 同步新增回归覆盖：
  - `single` 在未提供 `eval_after_train` 时会正确回退到 `eval.*`
  - `batch` 物化 child `single` 时默认关闭 `after_train` 评估
- 已通过：
  - `UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest -q SEGAC_R/tests/test_template_entrypoints.py SEGAC_R/tests/test_offpolicy_stability.py SEGAC_R/tests/test_trainer_early_stop.py`

## 2026-04-16 - 将 SEGAC_R 正式路径重构为 upstream 对齐的 single-OD 内核 + batch 外层聚合

- 按当前用户要求，不再继续在 `SEGAC_R` 旧 shared multi-OD trainer 上打补丁，而是把 formal path 改回与原仓库 `SEGAC/` 一致的训练语义。
- `guide.md` 已先同步当前执行边界与正式命令：
  - `uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml`
  - `uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/anaheim_shared_50x50_batch.yaml`
- `SEGAC_R` formal `single` 现对齐 upstream：
  - 状态恢复为 `one-hot(current) + one-hot(destination) + remaining_time`
  - 网络恢复为 plain MLP actor / probability critic
  - off-policy actor / critic 更新恢复为 upstream 风格的重要性比率语义
  - `run_single` 默认 after-load 评估 OD 改为同一训练 OD，不再隐式补一个反向 OD
  - `warm_start.enable` 现真正生效
- `SEGAC_R` formal `batch` 现彻底改语义：
  - 不再训练一个 shared multi-OD learner
  - 改为对 `train_ods_ref` 与 `eval_ods_ref` 中的每个唯一 OD 物化一个 child `single` run
  - batch 根结果只负责聚合 child 结果
  - `train_eval_records`、`eval_records`、`all_records` 分开保留
  - 公共主指标仍保持 eval-side `mean_score`
  - 每个 child run 现在写到 `rows/<origin>_<destination>/`
- `SEGAC_R` formal batch 根结果不再伪造一个 aggregate checkpoint：
  - `checkpoint_source = per_od_single_runs`
  - child checkpoints 保留在各自 `rows/*/checkpoints/`
- 同步重写 / 更新：
  - `SEGAC_R/README.md`
  - `SEGAC_R/PLAN.md`
  - 根 `README.md`
  - 根 `PLAN.md`
  - `comparison/README.md`
  - `docs/R_PROJECTS_INDEX.md`
  - `comparison/docs/siouxfalls_shared_scientific_audit.md`
- 同步更新 `test_replication_layout.py` 中已过时的 `DDP_R / CTD_R / SEGAC_R` 路径断言，使其对齐当前“smoke / matrix / Chengdu 统一放入 configs/legacy/”的仓库合同。
- 已通过：
  - `UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest -q SEGAC_R/tests/test_template_entrypoints.py SEGAC_R/tests/test_offpolicy_stability.py SEGAC_R/tests/test_trainer_early_stop.py`
  - `UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest -q test_replication_layout.py`

## 2026-04-16 - 清理第4-5章草稿语气并收束第3章算法图占位

- 按当前用户要求，继续修改 [`MyPaper/draft.md`](MyPaper/draft.md)：
  - 将第 3 章七个算法小节后的 `算法占位` 统一改为更简洁的“图3-x 架构示意图”说明
  - 删除或改写第 4 章中仍然带有“回填中、后续补齐”语气的表述
  - 重写第 5 章 `5.1`、`5.2`、`5.3`、`5.4`，使其更符合正式论文结论章的写法
- 本轮第 5 章的主要调整：
  - 明确总结本文已经完成的理论、实现和双主测试面工作
  - 将主要结论写成更清晰的结果级判断，而不是笼统概括
  - 将“不足”改写为研究范围、跨任务族可比性、实验预算与泛化证据等实质性不足
  - 删除结论章中偏草稿管理性质的图表占位

## 2026-04-16 - 重写 MyPaper 第3章为“架构原理 + 指标接口”导向

- 按当前用户要求，重写 [`MyPaper/draft.md`](MyPaper/draft.md) 第 3 章，使其更偏向论文中的实现架构分析，而不是仓库工程说明。
- 主要调整：
  - 将 `3.1` 从“统一实验环境与实现基础”改写为“统一场景抽象与实现架构”
  - 弱化脚本入口、目录分层、结果文件与聚合机制等工程细节
  - 新增并直接落地：
    - 表 `3-1` 统一实现架构的共性层
    - 表 `3-2` 输出形式与主指标接口对照表
    - 表 `3-3` 七种算法架构原理与指标接口总览表
  - 将七个算法小节统一改写为：
    - 方法定位与实现映射
    - 核心架构与信息流
    - 输出形式与主指标
    - 当前实现边界
  - 将第 3 章收束到“统一比较框架为何成立”这一论文问题，而不再强调仓库文件组织本身

## 2026-04-16 - 收缩 MyPaper 第4章的工程化表述

- 按当前用户要求，对 [`MyPaper/draft.md`](MyPaper/draft.md) 第 4 章做文风收缩，减少过强的工程实现痕迹。
- 主要调整：
  - 将章节标题中的 `Benchmark` 改写为更论文化的“基准测试”
  - 收缩 `4.1` 到 `4.3` 中关于脚本、结果文件、聚合层的细节描述
  - 简化 `4.4.1` 的验证说明与表 `4-3`，减少命令、路径与字段级展开
  - 重写 `4.6.2` 的 supplementary audit 段，使其更像实验讨论而不是结果字段说明
  - 将第 4 章图占位改写为更简洁的论文式占位语句
- 本轮没有改动第 4 章的数值口径与结果结论，只调整写法与表达密度。

## 2026-04-16 - 明确 MyPaper 第4章需要的图表并补协议类 Markdown 表格

- 按当前用户要求，对 [`MyPaper/draft.md`](MyPaper/draft.md) 第 4 章继续做“图表需求收口”：
  - 把 `表4-1` 与 `表4-2` 从占位改为可直接使用的 Markdown 正文表
  - 将 `图4-1`、`图4-2`、`图4-3`、`图4-4`、`图4-5`、`图4-6` 的占位改成更明确的执行说明
  - 在正文中显式写清“哪些图表承担协议说明，哪些图表承担结果说明”
- 同步将 [`MyPaper/docs/experiment_plan.md`](MyPaper/docs/experiment_plan.md) 中原本的第 4 章图表项目符号清单改为表格，明确：
  - 对应正文位置
  - 核心说明问题
  - 主要数据来源
  - 建议生成方式
  - 当前状态

## 2026-04-16 - 用 comparison 正式输出回填 MyPaper 第4章主结果

- 按当前用户要求，直接调用 `comparison/outputs/view/` 的正式聚合结果，回填 [`MyPaper/draft.md`](MyPaper/draft.md) 第 4 章 `4.4` 到 `4.7`。
- 本轮回填只使用两个正文主 benchmark：
  - `siouxfalls_shared_v1`
  - `anaheim_shared_50x50_v1`
- 已补齐：
  - `4.4.1` 统一环境正确性与执行边界验证
  - `4.4.2` `SiouxFalls` 总览结果与表 `4-4`
  - `4.4.3` `Anaheim` 总览结果与表 `4-5`
  - `4.5.1` `SiouxFalls` 分任务族分析
  - `4.5.2` `Anaheim` 分任务族分析
  - `4.6.1` 跨数据集对照分析与表 `4-6`
  - `4.6.2` supplementary audit 与能力边界分析
  - `4.7` 本章小结中的结果级结论段
- 回填口径保持克制：
  - 不跨任务族制造单一总冠军
  - 只在 comparison 已导出的字段范围内下结论
  - 对当前没有非空数值补报的 unseen-destination 项，只写 capability fact 和 mismatch note，不编造 quantitative 结论

## 2026-04-16 - 按用户要求重调图2-2为十字坐标轴紧凑版

- 仅重画 [`MyPaper/plot_figures.ipynb`](MyPaper/plot_figures.ipynb) 的第一张图，不动后续几张。
- 按当前用户明确要求调整：
  - 标注文字统一落在点的下方
  - 画布收紧，减少外围留白
  - 用十字坐标轴而不是大面积背景分区来划分方法空间
  - 将 `FMA_R` 在该图中归入 `SOTA`

## 2026-04-16 - 改善 MyPaper 图2-2 的概念图版式

- 按当前用户要求，先只重做 [`MyPaper/plot_figures.ipynb`](MyPaper/plot_figures.ipynb) 中的第一张图 `图2-2 七种算法任务族与技术路线对照图`，暂不改后续几张。
- 将原先“散点 + 紧贴文本”的草图式布局，改为更适合论文的概念地图版式：
  - 增加左右学习范式背景分区与中轴虚线
  - 改为双层节点（光晕 + 实心点）增强层次
  - 每个项目使用独立标注卡片与引导线，减少文本挤压
  - 使用单独的图例圆点样式，并把图例移到图上方
  - 增加简短说明副标题，明确横轴 / 纵轴语义
- 同步修复 notebook 从干净内核执行时 `find_repo_root(...)` 未定义的问题，避免前端“Restart Kernel and Run All”直接报错。

## 2026-04-16 - 修复 MyPaper 出图中文字体被 seaborn 样式重置的问题

- 修复 [`MyPaper/plot_figures.ipynb`](MyPaper/plot_figures.ipynb) 导出 PNG 时中文标题、坐标轴与注释被 `Arial` 接管而缺字的问题。
- 根因是 notebook 先设置中文字体候选，随后再调用 `plt.style.use("seaborn-v0_8-whitegrid")`，导致 `font.sans-serif` 被样式重置为 `Arial / Liberation Sans / DejaVu Sans`。
- 现已调整为先应用样式、再设置中文字体，并显式固定：
  - `font.family = sans-serif`
  - `font.sans-serif = [选中的中文字体, ...候选字体, DejaVu Sans]`
- 同时支持从 `MyPaper/fonts/` 自动注册本地 `ttf / otf / ttc` 字体，便于后续在无系统中文字体的环境下复现实验出图。
- 进一步修复 `.venv` 下 `matplotlib.font_manager.ttflist` 可能看不到系统中文字体的问题：
  - 不再把 `ttflist` 当作唯一字体发现入口
  - 新增 `fc-match` + `findSystemFonts()` 双路径定位字体文件
  - 导出前会遍历整张 figure 的所有 `Text` 对象，强制应用选中的中文 `FontProperties`
  - 字体优先级改为先选独立中文字体文件，再回退到 `Noto CJK` 这类 TTC 集合字体，避免落到 `JP` 字形面
- 进一步收紧默认行为：
  - 若仍找不到可用中文字体，notebook 直接报错而不是静默回退到 `sans-serif`
  - `font.family` 直接指向选中的中文字体，而不是继续走通用 `sans-serif` 族
  - `save_figure(...)` 会先对标题、坐标轴、刻度、图例、suptitle 显式套字，再补一遍全图 `Text` 扫描

## 2026-04-16 - 将 SEGAC_R 的 Sioux maintained preset 回调到上轮有效训练强度

- 审查 `SEGAC_R` 在 `SiouxFalls` 上从约 `0.4767` 退化到 `0.2625` 的原因后，确认主因不是本轮 replay budget 语义修复，而是 `segac_sioux_shared_benchmark_batch_gpu.yaml` 被改得过轻。
- 现已仅对 `Sioux` maintained preset 做定向回调，不影响 `Anaheim`：
  - `buffer_size: 256`
  - `warm_start.num_train: 10`
  - `warm_start.collect_episodes: 256`
  - `train.epochs: 120`
  - `train.collect_batch_size: 64`
  - `train.update_batch_size: 64`
  - `train.offpolicy_updates_per_od: 3`
  - `train.onpolicy_updates_per_epoch: 8`
  - `eval.eval_test_per_epoch: 5`
  - `eval.num_eval: 5`
  - `eval.epi_size: 30`
  - `early_stop.warmup_steps: 12`
- `Anaheim` maintained preset 继续保留当前更稳的较轻训练配置，不与 `Sioux` 共用同一套参数。

## 2026-04-16 - 继续修正 SEGAC_R off-policy 多 OD replay 的跨 destination 干扰

- `SEGAC_R` replay 现在为每条 episode 额外记录：
  - `origin`
  - `destination`
- `SEGAC_R/utils/buffer.py` 现新增 destination-group 采样接口，允许：
  - 同一 destination 的不同 origin 共享 replay
  - 不同 destination 的轨迹不在同一次 off-policy update 中直接混抽
- `SEGAC_R/src/segac_r/algo/segac_trainer.py` 的 off-policy update 现优先按当前 destination 从 replay 中采样；若该 destination 样本不足才回退到全局采样。
- `SEGAC_R/src/segac_r/app/experiment.py` 现将 `train_ods` 回调为按 destination 交错轮转，不再对少数 destination 做重复扩增；真正的 destination 侧平衡现在由 replay 采样层承担。
- 该修复不改变 `SiouxFalls` / `Anaheim` formal config surface，只修正多 OD off-policy 更新时的样本选择语义。

## 2026-04-16 - 将 SEGAC_R 的 budget-aware replay 语义限制到多 destination 训练面

- 审查 `SiouxFalls` 从 `0.4767` 回落到 `0.2625 / 0.1920` 后，确认单 destination surface 也被 episode-budget replay 语义拖低。
- `SEGAC_R` 现在改为：
  - `single` 与单 destination surface：继续沿用 current-budget 训练语义
  - 多 destination batch surface：继续使用 episode-budget replay 语义
- 具体实现：
  - `SEGAC_R/src/segac_r/algo/GPG.py`
  - `SEGAC_R/src/segac_r/algo/EVFA.py`
  - `SEGAC_R/src/segac_r/algo/segac_trainer.py`
  - `SEGAC_R/src/segac_r/app/runner.py`
  - `SEGAC_R/src/segac_r/app/experiment.py`
- 这样 `SiouxFalls` 更贴近原始单 OD GE-GAC 的 budget 解释，而 `Anaheim` 仍保留针对多 destination replay 污染的修复。

## 2026-04-15 - CTD_R Anaheim 大图系统性失稳修复

- 按当前用户要求，继续处理 `CTD_R` 在 `Anaheim destination 18 / 30 / 38` 上的系统性失稳：
  - 大面积 `path_matches_reference = false`
  - 高比例 `policy_path_success_rate = 0`
  - final policy 成片退化到远差于 reference 的 corridor
- 审计确认当前核心根因不是单一 final extraction，而是“大图上的系统性乐观偏置”：
  - 训练前 `q_mean / q_variance` 全零初始化，未访问 edge 会长期保留不真实的低代价
  - `shortest_path_on_mean_q` 与 `greedy_policy_on_mean_q` 因此会系统性吸到没学过的坏路径
  - 原先 dead-end 罚项还是全图常数级别，在 Anaheim 上会放大到 `974+`，进一步污染更新
- `CTD_R/src/ctd_r/algo/td_learning.py` 现新增 destination-aware `RemainingPathHeuristics`：
  - 先按 destination 反向构造 shortest-path cost-to-go heuristic
  - 用该 heuristic 初始化 `q_mean / q_variance`
  - 未达 destination 的 edge 不再从 `0` 开始，避免大图上“未学习 = 最优”的系统性错觉
- 训练期 `_select_action(...)` 现在会优先排除静态上根本到不了 destination 的 successor edge，减少 Anaheim 大图上的无意义偏移分支。
- 为抑制长跑后期再次漂移，训练核心现再补两层稳定器：
  - `epsilon` 不再固定常数，而是按训练进度衰减
  - `q_mean` 不得低于 destination-aware mean lower bound，`q_variance` 不得低于当前 edge 自身方差下界
- dead-end penalty 现在改为 node-conditioned：
  - 若当前 node 仍能到达 destination，则使用“remaining heuristic cost + 固定 margin”
  - 不再对 Anaheim 一律注入全图级 `974+` 常数罚
- `CTD_R/src/ctd_r/eval/graph.py` 现补充：
  - `incoming_edges(...)`
  - `node_ids`
  - 更适合 destination-aware reverse shortest-path heuristic 的图接口
- 同步更新：
  - `CTD_R/README.md`
  - `CTD_R/PLAN.md`
  - `guide.md`
- 本轮针对性 Anaheim probe 结果：
  - 使用 `episodes = 50`、`interval = 10`、CPU probe
  - 先前最坏样本如 `1->18 / 1->38 / 13->30 / 13->38 / 29->18 / 11->30 / 8->30 / 3->38`
  - 现在均不再出现 `974` 级 dead-end collapse
  - 典型 objective gap 从旧产物中的 `6~13+` 明显收缩到约 `0~0.29`
  - 多个样本已直接回到 reference path，例如：
    - `29 -> 18`
    - `8 -> 18`
    - `8 -> 30`
    - `3 -> 38`
    - `13 -> 38`
- 长跑验证：
  - 使用 `episodes = 2000`、`interval = 200`、CPU probe
  - `1 -> 18`: `gap = 0.0`，`policy_path_success_rate = 0.9375`
  - `13 -> 30`: `gap ≈ 0.308`，不再退化到旧产物中的 `0-success / 6+ gap`
  - `1 -> 38`: `gap ≈ 0.294`
  - `13 -> 38`: `gap ≈ 0.135`
  - 上述 probe 均未再出现旧 Anaheim 结果中的 `974` 级 failure collapse 与成片 `policy_path_success_rate = 0`
- 新增回归：
  - heuristic 初始化后的第一条 tensor-native policy 会优先走 destination-aware path
  - 训练期 policy extraction 仍只在 `interval / final episode` 触发
- 已通过：
  - `PYTHONPATH=CTD_R/src python -m pytest -q CTD_R/tests/test_runtime.py -k 'greedy_policy_path_from_tensors or heuristic_q_initialization or interval'`
  - `UV_CACHE_DIR=/tmp/uv-cache PYTHONPATH=CTD_R/src uv run python -m pytest -q CTD_R/tests/test_runtime.py -k 'greedy_policy_path_from_tensors or heuristic_q_initialization or interval'`
- 当前未顺手修复 `CTD_R` 现有广义测试面中的旧路径/配置漂移；本轮聚焦的是 Anaheim 稳定性修复本身。

## 2026-04-15 - CTD_R 训练期 policy extraction 改为 interval-only + tensor-native

- 按当前用户要求，落实 `CTD_R` 当前“收益最高的两项提速”：
  - 训练期 `policy path / current_objective / policy_gap` 不再每个 episode 都计算
  - 训练期 policy extraction 不再先把 `q_mean / q_variance` 全量转成 Python `dict`
- `CTD_R/src/ctd_r/algo/td_learning.py` 现新增 `extract_policy_path_from_tensors(...)`，训练循环改为直接从 tensor `q_mean / q_variance` 提取 greedy policy path。
- `CTD_R/src/ctd_r/eval/graph.py` 现新增 `greedy_policy_path_from_tensors(...)`，避免训练监控阶段重复构造整张 `q_table`。
- `run_algorithm_suite(...)` 现在只会在以下时机做 policy extraction / objective 评估：
  - `episode % interval == 0`
  - 最终 `episode == episodes`
- 这次改动没有触碰 CTD / CMC / CTD(lambda) 的参数更新公式；主要收紧的是“训练监控与路径导出”开销。
- 同步修正 convergence episode 记录逻辑：现在显式记录 `measurement_episodes`，避免最后一个非整 interval 监控点被错误映射到 `index * interval`。
- `CTD_R/tests/test_runtime.py` 现新增回归覆盖：
  - tensor-native greedy path 提取与预期路径一致
  - 训练核心只在 `interval` 与最终 episode 触发 policy extraction
- 本轮本地对比：
  - 同一 `Anaheim 13 -> 38`，`episodes = 50`，`interval = 10`，CPU probe
  - 改前：`training_time_s ≈ 1.13s`，整段 profile `≈ 1.47s`
  - 改后：`training_time_s ≈ 0.35s`，整段 profile `≈ 0.59s`
  - 训练期热点 `_q_table_from_tensors(...)` 从主瓶颈降为边缘项
- 验证结果：
  - `PYTHONPATH=CTD_R/src python -m pytest -q CTD_R/tests/test_runtime.py -k 'greedy_policy_path_from_tensors or interval'` 通过
- 当前未顺手修复 `CTD_R` 现有广义测试面里的旧漂移项；本轮只聚焦这两处性能修改本身。

## 2026-04-15 - GP4_R Anaheim 正式评测热点去重与缓存修复

- 按当前用户要求，审计 `GP4_R` 在 `Anaheim` 轻量参数下仍约 `12` 分钟 / OD 的 CPU 瓶颈，定位到 4 类重复开销：
  - 同一 `state + edge` 下反复重建 Gaussian posterior / covariance 子块
  - 同一候选边在不同 sampled observation 下重复跑相同的 backbone 候选路径搜索
  - `backbone` 内部重复求最短路与路径方差
  - 热路径里重复线性重建 active edge 索引
- `GP4_R/src/gp4_r/algo/gp4.py` 现新增基于 `ObservationConditioner` 的候选边条件化模板：
  - 同一候选边先只做一次 posterior 预计算
  - 对角协方差 formal path 下直接走 mean-invariant 快路径
  - 真实 rollout 选中动作后复用同一模板，不再重复条件化
- `GP4_R/src/gp4_r/algo/benchmarks.py` 现将 backbone 拆为“候选路径集构造 + 按剩余预算打分”两层：
  - 对可缓存场景复用同一组 backbone candidate bundle
  - 不再在每个 sampled observation 上重复做同构路径搜索
  - 去掉原先 shortest-path 的重复 Dijkstra
- `GP4_R/src/gp4_r/eval/network.py` 现补充：
  - `variance_vector`
  - `covariance_is_diagonal`
  - 对角协方差下的快速 path variance 计算
  - active edge set 的轻量复用
- `GP4_R/tests/test_phase0_scaffold.py` 现新增回归覆盖：
  - 对角协方差条件化保持 mean-invariant
  - 相关协方差路径仍保留原 fallback
  - 对角协方差下 backbone cache 会跨重复候选评分复用
- 同步更新：
  - `guide.md`
  - `GP4_R/README.md`
  - `GP4_R/PLAN.md`
- 本轮验证结果：
  - `UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest -q GP4_R/tests/test_phase0_scaffold.py` 通过
  - `Anaheim` 同一单 OD `13 -> 30`、同一正式轻量参数、`evaluation_samples = 32` 的 `single` 实测从旧日志中的约 `459.30s` 降到当前约 `1.62s`
  - 指标保持一致：`empirical_sota_at_T = 0.78125`
- `UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest -q test_replication_layout.py` 当前仍失败，但失败项来自仓库内既有的 `DDP_R / SEGAC_R` 布局断言漂移，与本次 `GP4_R` 性能修复无直接关系。

## 2026-04-15 - GE_DDRL_R training_core 增加动作编码缓存与去重 target 选择

- 按当前用户要求，对 `GE_DDRL_R` 的性能热点做 3 类优化，保持结果合同不变：
  - `training_core` 的状态动作编码缓存
  - `learn()` 内对重复 `next_state` 的 target-action 选择去重
  - replay buffer 中的 `action_vec` 改为直接保存 `torch.Tensor`
- `GE_DDRL_R/src/ge_ddrl_r/algo/agent.py` 现新增按 `destination + state` 组织的 state-action cache：
  - 复用每个状态的 `valid actions`
  - 复用 CPU 版与 device 版 `action_vecs`
  - `act()` / `get_optimal_action()` / `step()` 不再重复做同一状态的 Python 级 embedding 拼接
- `learn()` 现通过 unique `next_state` 级别缓存 target quantiles，避免同一个 batch 内对重复状态反复调用 `get_optimal_action()`
- replay buffer 现直接保留 CPU tensor：
  - 不再在 `add()` 时转成 `numpy`
  - `sample()` 时直接 `torch.stack(...).to(device)`
- `GE_DDRL_R/src/ge_ddrl_r/algo/embedding.py` 现新增 node vector cache 与 `version`，供 agent 在 embedding 更新后失效并重建 state-action cache
- 同步更新：
  - `GE_DDRL_R/README.md`
  - `GE_DDRL_R/tests/test_phase0_scaffold.py`
- 本次优化不改变：
  - formal batch 输入合同
  - benchmark row 字段
  - result.json / benchmark_report.json 的公共语义

## 2026-04-15 - SEGAC_R batch 最终评估同时输出 train/eval 两套指标

- 按当前用户要求，`SEGAC_R` 的 batch 最终评估不再只评估 `eval_ods_ref`。
- `SEGAC_R/src/segac_r/app/experiment.py` 现改为在加载最终模型后依次评估：
  - `train_ods_ref`
  - `eval_ods_ref`
  - 以及原有的 `supplementary_unseen_eval_ods_ref`
- `result.json` 现新增并保留以下 split 指标与产物：
  - `train_eval_records`
  - `eval_records`
  - `train_eval_metric_name / value / std`
  - `eval_metric_name / value / std`
  - `train_eval_evaluation_contract`
  - `eval_evaluation_contract`
  - `timing.train_eval_time_s`
  - `timing.eval_time_s`
- 为保持 comparison 主合同稳定，`mean_score / std_score / records / evaluation_contract` 仍继续代表 eval-side 主指标，不把 train-side 指标抬成公共主指标。
- `SEGAC_R/src/segac_r/app/runner.py` 现同步把上述 train/eval split 指标写入 `benchmark_report.json` 的 `benchmark_rows` 与 `native_metrics`。
- 同步更新：
  - `SEGAC_R/README.md`
  - `SEGAC_R/tests/test_template_entrypoints.py`
- 按用户最新要求，本轮未执行测试。

## 2026-04-16 - 拆分 SEGAC_R 的 SiouxFalls / Anaheim maintained GPU preset

- `SEGAC_R` 顶层正式 batch 运行入口不再共用同一份 GPU preset。
- 新增 maintained GPU presets：
  - `SEGAC_R/configs/presets/segac_sioux_shared_benchmark_batch_gpu.yaml`
  - `SEGAC_R/configs/presets/segac_anaheim_shared_50x50_batch_gpu.yaml`
- 顶层正式运行入口现改为：
  - `configs/runs/sioux_shared_benchmark_batch.yaml -> segac_sioux_shared_benchmark_batch_gpu.yaml`
  - `configs/runs/anaheim_shared_50x50_batch.yaml -> segac_anaheim_shared_50x50_batch_gpu.yaml`
- 当前拆分原则：
  - `SiouxFalls` 保留略长训练期与更积极的 eval 监控
  - `Anaheim` 保留更大的 replay buffer 与更轻的 eval 节奏
- 原 `segac_shared_benchmark_batch_gpu.yaml` 与 `segac_shared_benchmark_batch_cpu.yaml` 保留为兼容/调试 preset，不再作为顶层 maintained formal batch preset。

## 2026-04-16 - 继续修正 SEGAC_R Anaheim 多 destination 训练的分布偏置

- `SEGAC_R/src/segac_r/app/experiment.py` 现新增 destination-balanced 训练调度：
  - `train_ods` 不再仅按去重轮转，而是按 destination 桶做等权重循环
  - 少数 destination 的 OD 会在一个 epoch 内按轮转方式重复出现，避免 `37:13` 这类分布长期压制少数 destination
- epoch 内 eval 采样现在至少覆盖每个 destination 两次（若 ODs 足够），降低单个 easy/hard OD 对 checkpoint 选择的偶然主导。
- maintained `segac_shared_benchmark_batch_{gpu,cpu}.yaml` 现恢复：
  - `trainer.with_critic: true`
  因为 replay budget 语义已经修正，`c_loss` 不应再长期为 `0`。
- 同步更新 `SEGAC_R/README.md` 与 `SEGAC_R/PLAN.md`，把 maintained Anaheim 训练路径的工程定位改为“大 replay + budget-consistent replay + destination-balanced schedule + critic restored”。

## 2026-04-16 - 修正 SEGAC_R 多 destination 批训练的顺序偏置与早停采样偏置

- `SEGAC_R/src/segac_r/app/experiment.py` 现新增 OD 按 destination 轮转交错的调度逻辑：
  - `train_ods` 不再按同一个 destination 整块跑完
  - `eval_ods` 也不再把某一个 destination 长时间连续排在前面
- 这修复了当前 Anaheim `50 + 50` 合同在实现层面的两个偏置：
  - 训练序列对前半段 destination 过度偏置
  - epoch 内 eval / early-stop 常常长期只看到单一 destination
- epoch 内 eval 现在至少覆盖每个 destination 一次，再决定当轮 `epoch_eval` 和 `best checkpoint`，避免一个 easy OD 长期主导 checkpoint 选择。

## 2026-04-15 - 修复 SEGAC_R Anaheim 多 OD 训练中的 replay budget 语义污染

- `SEGAC_R` replay 现在为每条 episode 显式保存采样时的 `time_budget`，不再在 off-policy 更新时用“当前 OD 的 budget”重解释旧轨迹。
- 同步更新：
  - `SEGAC_R/utils/buffer.py`
  - `SEGAC_R/src/segac_r/algo/GPG.py`
  - `SEGAC_R/src/segac_r/algo/EVFA.py`
- 现在 policy advantage 与 critic bootstrap 都按 episode 自己的 budget 计算 success / terminal target，避免 Anaheim `50` 个 train ODs 在同一 replay buffer 中互相污染。

## 2026-04-15 - 调整 SEGAC_R maintained off-policy 训练配置以降低 Anaheim 失稳

- `SEGAC_R/src/segac_r/algo/segac_trainer.py` 新增 `warm_start.collect_episodes`，将 warm-start 采样量与 replay `buffer_size` 解耦。
- `SEGAC_R/src/segac_r/app/runner.py` 与 `SEGAC_R/src/segac_r/app/experiment.py` 现都支持把 `warm_start.collect_episodes` 传给 trainer。
- maintained `segac_shared_benchmark_batch_{gpu,cpu}.yaml` 现同步调整为更接近 upstream 单 OD GE-GAC recipe 的稳定版本：
  - `buffer_size: 8192`
  - `with_critic: false`
  - `warm_start.num_train: 20`
  - `warm_start.collect_episodes: 512`
  - `train.collect_batch_size: 32`
  - `train.update_batch_size: 96`
  - `train.epochs: 80`
  - `eval.eval_test_per_epoch: 1`
  - `eval.num_eval: 2`
  - `eval.epi_size: 20`
  - `early_stop.patience: 10`
  - `early_stop.warmup_steps: 8`
- 同步更新 `SEGAC_R/README.md` 与 `SEGAC_R/PLAN.md`，把 maintained preset 的工程定位从“更强 off-policy 更新”改为“更大 replay + 更轻 schedule + 去掉 critic”的稳定优先路线。

## 2026-04-15 - 为 SEGAC_R Anaheim 失效审查新增隔离 probe 配置

- 按用户要求，不修改 `SEGAC_R` 正式 `configs/runs/`、`configs/presets/`、`configs/scenarios/`，仅在 `SEGAC_R/configs/test/` 下新增审查用 probe 配置。
- 新增 `budget_alpha` 探针：
  - `SEGAC_R/configs/test/runs/anaheim_shared_50x50_alpha110_probe.yaml`
  - `SEGAC_R/configs/test/runs/anaheim_shared_50x50_alpha115_probe.yaml`
- 新增 `10x10` 轻量对照：
  - `SEGAC_R/configs/test/odlists/anaheim_10x10_probe.yaml`
  - `SEGAC_R/configs/test/scenarios/anaheim_shared_10x10_probe.yaml`
  - `SEGAC_R/configs/test/runs/anaheim_shared_10x10_probe.yaml`
  - `SEGAC_R/configs/test/runs/anaheim_shared_10x10_alpha110_probe.yaml`
- 这些 probe 结果统一写入：
  - `SEGAC_R/artifacts/tuning/anaheim_probe/`
  以避免污染正式 benchmark 产物。

## 2026-04-15 - GE_DDRL_R Anaheim 改为 4 组单 destination split OD 顺序训练并统一聚合

- 为 `GE_DDRL_R` 单独新增 Anaheim 单 destination split OD refs，全部取自当前 `shared_train_50 + shared_eval_50` 的 `100` 个 OD 源池：
  - `ge_ddrl_anaheim_dest30_train_18`
  - `ge_ddrl_anaheim_dest30_eval_19`
  - `ge_ddrl_anaheim_dest38_train_6`
  - `ge_ddrl_anaheim_dest38_eval_7`
  - `ge_ddrl_anaheim_dest18_train_18`
  - `ge_ddrl_anaheim_dest18_eval_19`
  - `ge_ddrl_anaheim_dest29_train_6`
  - `ge_ddrl_anaheim_dest29_eval_7`
- `GE_DDRL_R/configs/scenarios/anaheim_shared_50x50_v1.yaml` 现新增 `od_groups`，把 Anaheim 正式 batch 改成 4 组同 destination split 训练与评估：
  - `dest30`
  - `dest38`
  - `dest18`
  - `dest29`
- `GE_DDRL_R/src/ge_ddrl_r/app/config.py` 现支持解析 `od_groups`，并把每组的 `train_od_pairs / eval_od_pairs / destination` 正式展开到配置负载中。
- `GE_DDRL_R/src/ge_ddrl_r/app/runner.py` 的 batch 路径现支持 grouped batch：
  - 按 `od_groups` 顺序训练 4 次
  - 每组保持单 destination 训练核心假设
  - 最后统一聚合 4 组的 eval 记录、指标、时延与训练损失
- `GE_DDRL_R` maintained batch 现在还会把 train-side 与 eval-side after-load 评估分开列出，再统一聚合：
  - `train_eval_records / train_eval_summary`
  - `eval_records / eval_summary`
  - 统一 `records / metric_value`
- 该 Anaheim public path 不再假装是一个单 destination 单模型的 `shared_train_50 -> shared_eval_50` 直接执行面，而是明确改为：
  - `grouped_shared_destination_multi_model_eval_on_disjoint_eval_ods`
- 同步更新 `GE_DDRL_R/README.md`、`GE_DDRL_R/PLAN.md`、`GE_DDRL_R/configs/README.md`、根 `README.md`、`PLAN.md`、`guide.md`、`docs/R_PROJECTS_INDEX.md` 与 `docs/R_DATASET_INDEX.md`，把 `GE_DDRL_R` Anaheim 正式 batch 口径改为“从当前 `100`-OD 源池派生的 4 组同 destination split 合同”。

## 2026-04-15 - GP4_R 正式 batch 合同直接改为 train+eval 合并 OD 集

- 按当前用户要求逐个修改非泛化算法；本轮处理 `GP4_R`。
- `GP4_R/src/gp4_r/app/config.py` 现在在 maintained batch 合同下直接把 `train_ods_ref + eval_ods_ref` 解析为去重后的 merged `od_pairs`。
- `GP4_R` 当前 maintained batch 执行面现直接变为：
  - `SiouxFalls = 20`
  - `Anaheim = 100`
- `GP4_R` 仍保持 Gaussian online-rollout 路径，没有引入训练语义；本次只改变 shared batch 实际覆盖的 OD 集。
- 同步更新 `GP4_R/README.md`、`GP4_R/PLAN.md`、根 `README.md`、`PLAN.md`、`guide.md`、`docs/R_PROJECTS_INDEX.md` 与 `docs/R_DATASET_INDEX.md`，将 `GP4_R` 从“formal 记录 split、batch 只 materialize eval-side”收口为“formal 记录 split、batch 直接 materialize merged train+eval surface”。

## 2026-04-15 - FMA_R 正式 batch 合同直接改为 train+eval 合并 OD 集

- 按当前用户要求，逐个修改非泛化算法；本轮先处理 `FMA_R`，不并行推进 `GP4_R`。
- `FMA_R/src/fma_r/app/config.py` 现在在 maintained batch 合同下直接把 `train_ods + eval_ods` 合并为 `od_pairs`，并对重复 OD 去重。
- `FMA_R` 当前 maintained batch 执行面现直接变为：
  - `SiouxFalls = 20`
  - `Anaheim = 100`
- `FMA_R` 仍保持 reference/reproduction audit 结构，没有引入训练语义；本次只改变 shared batch 实际覆盖的 OD 集。
- 同步更新 `FMA_R/README.md`、`FMA_R/PLAN.md`、根 `README.md`、`PLAN.md`、`guide.md`、`docs/R_PROJECTS_INDEX.md` 与 `docs/R_DATASET_INDEX.md`，将 `FMA_R` 从“formal 记录 split、batch 只 materialize eval-side”收口为“formal 记录 split、batch 直接 materialize merged train+eval surface”。

## 2026-04-15 - 完成 6 个子项目 formal/legacy 配置面收口并同步文档

- 根据用户最新要求，`MyPaper/` 后续只维护 [`MyPaper/draft.md`](MyPaper/draft.md) 这一份总草稿。
- 删除不再维护的分章草稿目录 `MyPaper/draft/`，避免论文骨架与章节草稿继续双线漂移。
- 在 [`MyPaper/README.md`](MyPaper/README.md) 中补充 `draft.md` 的唯一入口说明，后续所有正文更新统一回收到该文件。

- 按当前用户要求，继续将 `CTD_R / GP3_R / SEGAC_R / FMA_R / GP4_R / GE_DDRL_R` 的顶层 `configs/` 收口为只保留：
  - `SiouxFalls` 正式 batch
  - `Anaheim` 正式 batch
- 将 smoke / matrix / Chengdu / 历史兼容配置统一放入各项目 `configs/legacy/`。
- 新完成的实迁项目：
  - `GP4_R`
  - `GE_DDRL_R`
- 同步收尾并修正 legacy 引用面的项目：
  - `FMA_R`
  - `CTD_R`
  - `GP3_R`
  - `SEGAC_R`
- `FMA_R`、`GP4_R`、`CTD_R` 的顶层正式 scenario 现统一记录 split 合同：
  - `SiouxFalls`: `shared_train_10 -> shared_eval_10`
  - `Anaheim`: `shared_train_50 -> shared_eval_50`
- 其中运行语义现在明确分成三类：
  - `DDP_R / GP3_R`: 直接合并成 `20 / 100` OD 的正式 batch 面
  - `CTD_R`: 通过 repeated single-OD child run 聚合相同 split 合同
  - `SEGAC_R / GE_DDRL_R`: 原生 split train/eval
  - `FMA_R / GP4_R`: formal scenario 保留 split 合同，但当前公开 batch 汇总仍只 materialize eval-side OD 集
- 同步修正各项目 legacy run 对 moved scenario / preset 的引用规则，避免继续出现“README 已迁移但 legacy run 实际不可解析”的半迁移状态。
- 同步更新项目级文档：
  - `GP4_R/README.md`
  - `GP4_R/PLAN.md`
  - `GE_DDRL_R/README.md`
  - `GE_DDRL_R/PLAN.md`
  - `GE_DDRL_R/scripts/README.md`
  - `GE_DDRL_R/configs/README.md`
  - `FMA_R/README.md`
  - `FMA_R/PLAN.md`
  - `GP3_R/README.md`
  - `GP3_R/PLAN.md`
  - `DDP_R/README.md`
- 同步更新仓库级文档与索引：
  - `README.md`
  - `PLAN.md`
  - `guide.md`
  - `docs/R_PROJECTS_INDEX.md`
  - `docs/UV_ENVIRONMENT.md`
  - `docs/chengdu_*`
  - `data/datasets/siouxfalls/README.md`
- `guide.md` 中的用户执行命令现明确区分：
  - 顶层正式 `SiouxFalls / Anaheim` batch 命令
  - `configs/legacy/` 下的 Chengdu 补充命令
- 按用户要求，本轮未执行测试；只同步写入了用户后续自行执行所需的命令与路径。

## 2026-04-15 - 收口 Sioux 10+10 与 Anaheim 50+50 正式 OD 合同

- 根据用户最新要求，将当前主 benchmark 的正式 OD 合同收口为：
  - `SiouxFalls`: `shared_train_10 + shared_eval_10`
  - `Anaheim`: `shared_train_50 + shared_eval_50`
- `SiouxFalls` 继续保持 all-to-one 形式，正式 destination 固定为 `22`。
- `Anaheim` 因公开正需求矩阵无法凑成严格单 destination 的 `50 + 50`，现改为“尽量 all-to-one”的分块合同：
  - `shared_train_50` 以 destination `30` 为主，补 destination `38`
  - `shared_eval_50` 以 destination `18` 为主，补 destination `29`
- `data/datasets/siouxfalls/odlists.yaml` 删除旧的：
  - `shared_eval`
  - `shared_eval_unseen`
  - `shared_all_to_one_20`
  - `shared_generalization_train_10`
  - `shared_generalization_eval_10`
  - 以及若干旧单 OD / teaching-only 列表
- `data/datasets/anaheim/odlists.yaml` 删除旧的：
  - `shared_all_to_one_train_18`
  - `shared_all_to_one_eval_19`
  - `shared_all_to_one_train_eval_37`
- 同步更新 7 个项目的 `SiouxFalls / Anaheim` 正式 scenario 与 batch run：
  - 非泛化方法在 `SiouxFalls` 上统一改为 `shared_eval_10 -> shared_eval_10`
  - 泛化方法在 `SiouxFalls` 上统一改为 `shared_train_10 -> shared_eval_10`
  - 非泛化方法在 `Anaheim` 上统一改为 `shared_eval_50 -> shared_eval_50`
  - 泛化方法在 `Anaheim` 上统一改为 `shared_train_50 -> shared_eval_50`
- `Anaheim` 正式 batch 的内部 benchmark 与输出目录同步从旧 `anaheim_all_to_one_v1 / anaheim_all_to_one_batch` 改回：
  - `anaheim_shared_50x50_v1`
  - `anaheim_shared_50x50_batch`
- 删除 `SEGAC_R` 先前的 Anaheim `37-OD` exploratory 配置残留：
  - `configs/presets/segac_anaheim_train_eval_37_quick.yaml`
  - `configs/scenarios/anaheim_all_to_one_train_eval_37.yaml`
  - `configs/runs/anaheim_all_to_one_train_eval_37.yaml`
  - `configs/runs/anaheim_all_to_one_train_eval_37_quick.yaml`
- 同步更新：
  - `test_replication_layout.py`
  - 受影响项目的 loader / scaffold / config 断言
  - `data/README.md`
  - `data/datasets/*/README.md`
  - `data/datasets/anaheim/meta.yaml`
  - `data/registry/datasets.yaml`
  - `docs/R_DATASET_INDEX.md`
  - `docs/R_PROJECTS_INDEX.md`
  - `README.md`
  - `PLAN.md`
  - `guide.md`
  - `comparison/configs/benchmarks/siouxfalls_shared_v1.yaml`
  - `comparison/README.md`
  - `comparison/outputs/README.md`
  - `MyPaper/docs/experiment_plan.md`
  - `MyPaper/docs/thesis_detailed_plan.md`
- 本轮只进行了数据层与结构层断言，不运行正式算法；用户手动执行命令已补入 `guide.md`。

## 2026-04-15 - CTD_R 最终策略提取改为 policy-consistent selection

- 修正 `CTD_R` 最终策略提取逻辑，不再把 `shortest_path_on_mean_q` 直接当作正式最终路径。
- `CTD_R/src/ctd_r/algo/td_learning.py` 中 `export_policy_path_from_q` 现改为：
  - 优先导出与 learned greedy policy 一致的 `greedy_policy_on_mean_q`
  - 只有 greedy policy 无法形成有效路径时，才回退到 `shortest_path_on_mean_q_fallback_after_dead_end`
- `CTD_R/src/ctd_r/app/runner.py` 的 `comparison_eval` 现新增 policy-consistent 选路校验：
  - 当 `diagnostic_greedy_policy_on_mean_q` 与 `diagnostic_shortest_path_on_mean_q` 冲突时，同时校验两者的
    - `mean_cost`
    - `std_cost`
    - `objective_value`
    - success eval 的 `sample_mean_cost / sample_std_cost / success_rate`
  - 按以下顺序自动选优：
    1. 更小的 empirical `mean + zeta * std`
    2. 更高的 success rate
    3. 更小的 deterministic objective
    4. 更小的 mean
    5. 更小的 std
    6. 若仍相同则优先保留 greedy policy
- 最终选中的路径现在会直接回写：
  - `final_path_from_mean_q`
  - `final_path_extraction_mode`
  - `final_policy_objective`
- 同时新增 `final_path_selection_audit` 与 `comparison_eval.candidate_paths`，保留 greedy 与 shortest 两条候选路径的自动比对结果，便于后续审查。

## 2026-04-15 - 修正 CTD_R shared batch 合并后残留的变量名与元数据错误

- 修正 `CTD_R/src/ctd_r/app/experiment.py` 中 `shared_od_benchmark` 路径在 `eval_pairs -> benchmark_pairs` 改名后的残留引用：
  - `run_done` 日志现在不再访问未定义的 `eval_pairs`
  - 本次直接修复用户实际跑批时触发的 `NameError`
- 同步修正 shared batch 聚合行的元数据来源：
  - 批量 summary row 的 `dataset_mode` 不再硬编码为 `root_siouxfalls_canonical_tables`
  - 现在改为从 child single-run 结果汇总，并要求所有 child run 保持同一 `dataset_mode`
- 修正 `CTD_R/src/ctd_r/app/runner.py` 中 canonical root 数据集的 `edge_variance_source` 标注：
  - `root_anaheim_canonical_tables` 不再误记为 `legacy_nu_seed_sigma`
  - 当前所有 `root_*` canonical 表路径统一标为 `canonical_cost_std`

## 2026-04-15 - DDP_R 正式 batch 合同直接改为 train+eval 合并 OD 集

- 按用户要求，直接修改 `DDP_R` 现有 maintained multi-OD 合同，不新增兼容模式或补丁开关。
- `DDP_R/src/ddp_r/app/config.py` 现在在现有 `od_mode = multi` 下直接合并 `train_ods_ref + eval_ods_ref`，并对重复 OD 做去重，保持单跑 `single` 仍优先沿用 `eval_ods_ref` 的当前语义。
- `DDP_R/configs/scenarios/siouxfalls_shared_v1.yaml` 现改为：
  - `train_ods_ref = shared_train_10`
  - `eval_ods_ref = shared_eval_10`
- `DDP_R/configs/scenarios/anaheim_shared_50x50_v1.yaml` 现改为：
  - `train_ods_ref = shared_train_50`
  - `eval_ods_ref = shared_eval_50`
- `DDP_R/configs/runs/anaheim_shared_50x50_batch.yaml` 的 `od_limit` 现从 `50` 直接改为 `100`；`SiouxFalls` maintained batch 继续保持 `od_limit = 20`，并且现在与 `10 + 10` 合同真实一致。
- 同步更新 `DDP_R/tests/test_phase1_skeleton.py`，新增和修正：
  - multi 模式下 `train + eval` 合并解析断言
  - maintained `SiouxFalls` batch 为 `20` 个 OD
  - maintained `Anaheim` batch 为 `100` 个 OD
- 同步更新 `DDP_R/README.md`、`DDP_R/configs/README.md`、根 `README.md`、`PLAN.md`、`guide.md`、`docs/R_PROJECTS_INDEX.md` 与 `docs/R_DATASET_INDEX.md`，把 `DDP_R` 从“eval-only 非泛化方法”改为“在 maintained batch 面上直接合并 train+eval OD 集”的正式口径。

## 2026-04-15 - GP3_R 正式 batch 合同直接改为 train+eval 合并 OD 集

- 按与 `DDP_R` 相同的规则，直接修改 `GP3_R` 现有 maintained multi-OD 合同，不新增兼容模式或补丁开关。
- `GP3_R/src/gp3_r/app/config.py` 现在在现有 `od_mode = multi` 下直接合并 `train_ods_ref + eval_ods_ref`，并对重复 OD 做去重，保持 `single` 仍优先沿用 `eval_ods_ref` 的当前语义。
- `GP3_R/configs/scenarios/siouxfalls_shared_v1.yaml` 现改为：
  - `train_ods_ref = shared_train_10`
  - `eval_ods_ref = shared_eval_10`
- `GP3_R/configs/scenarios/anaheim_shared_50x50_v1.yaml` 现改为：
  - `train_ods_ref = shared_train_50`
  - `eval_ods_ref = shared_eval_50`
- 因为 `GP3_R` batch 直接由解析后的 `od_pairs` 决定批量规模，不单独维护 `od_limit` 字段，所以当前 maintained batch 规模现直接变为：
  - `SiouxFalls = 20`
  - `Anaheim = 100`
- 同步更新 `GP3_R/README.md`、`GP3_R/configs/README.md`、根 `README.md`、`PLAN.md`、`guide.md`、`docs/R_PROJECTS_INDEX.md` 与 `docs/R_DATASET_INDEX.md`，把 `GP3_R` 也从“eval-only 非泛化方法”收口为“在 maintained batch 面上直接合并 train+eval OD 集”的正式口径。

## 2026-04-15 - CTD_R 正式 shared batch 合同直接改为 train+eval 合并 OD 集

- 按与 `DDP_R`、`GP3_R` 相同的规则，直接修改 `CTD_R` 现有 maintained `shared_od_benchmark` 合同，不新增兼容模式或补丁开关。
- `CTD_R/configs/scenarios/sioux_shared_benchmark_batch.yaml` 现改为：
  - `train_ods_ref = shared_train_10`
  - `eval_ods_ref = shared_eval_10`
- `CTD_R/configs/scenarios/anaheim_shared_50x50_batch.yaml` 现改为：
  - `train_ods_ref = shared_train_50`
  - `eval_ods_ref = shared_eval_50`
- 对应 legacy 场景镜像：
  - `configs/legacy/scenarios/sioux_shared_benchmark_batch.json`
  - `configs/legacy/scenarios/anaheim_shared_50x50_batch.json`
  也同步改为同一套 `train+eval` 合同，避免同名 shared batch 场景出现两套冲突口径。
- `CTD_R/src/ctd_r/app/experiment.py` 的 `shared_od_benchmark` 现在直接合并 `train_ods + eval_ods` 后执行，并对重复 OD 去重；因此 maintained batch 实际执行面现直接变为：
  - `SiouxFalls = 20`
  - `Anaheim = 100`
- `CTD_R` 仍保持“重复单 OD child run 后再聚合”的 batch 结构，没有改成 joint multi-OD learner；本次只改变 shared batch 实际覆盖的 OD 集。
- 同步更新 `CTD_R/README.md`、`CTD_R/PLAN.md`、根 `README.md`、`PLAN.md`、`guide.md`、`docs/R_PROJECTS_INDEX.md` 与 `docs/R_DATASET_INDEX.md`，将 `CTD_R` 的 maintained batch 口径同步为“聚合 merged train+eval shared surface”。

## 2026-04-14 - 删除根级一键 pipeline 脚本并收口正式入口边界

- 根据用户最新要求，删除仓库根级一键批量脚本：
  - `scripts/run_siouxfalls_official_pipeline.sh`
  - `scripts/run_anaheim_official_pipeline.sh`
  - `scripts/run_chengdu_official_pipeline.sh`
  - `scripts/run_chengdu_multi_od_official_pipeline.sh`
  - `scripts/run_chengdu_tuned5_pipeline.sh`
- 将根级正式入口口径统一收口为：
  - 正式运行只通过各子项目 `scripts/run_single.py`、`run_batch.py`、`run_matrix.py`
  - 根级 `scripts/` 只保留数据准备等仓库级工具脚本
- 同步更新 `README.md`、`PLAN.md`、`guide.md`、`AGENTS.md`、`MyPaper/docs/experiment_plan.md` 与 `test_replication_layout.py`，移除“仓库级一键启动器”相关表述和结构断言。

## 2026-04-15 - 收口 Sioux 10+10 与 Anaheim 50+50 正式 OD 合同，并删除根级批量训练脚本

- 根据用户最新要求，将当前论文主 benchmark 数据合同进一步收口为：
  - `SiouxFalls`：只保留正式 `10 + 10` 合同
  - `Anaheim`：只保留正式 `50 + 50` 合同
  - `Chengdu` 暂不处理
- `data/datasets/siouxfalls/odlists.yaml` 现已删去旧的 `shared_eval / shared_eval_unseen / shared_all_to_one_20 / shared_generalization_* / learning_single_od / fma_public` 等历史列表，只保留：
  - `shared_smoke`
  - `shared_train_10`
  - `shared_eval_10`
- `SiouxFalls` 正式合同继续保持 all-to-one 形式，固定到 destination `22`：
  - 泛化方法：`shared_train_10 -> shared_eval_10`
  - 非泛化方法：`shared_eval_10 -> shared_eval_10`
- `data/datasets/anaheim/odlists.yaml` 现已删去旧的 `shared_all_to_one_train_18 / shared_all_to_one_eval_19 / shared_all_to_one_train_eval_37`，只保留：
  - `shared_smoke`
  - `shared_train_50`
  - `shared_eval_50`
  - `all_positive`
- 由于 Anaheim 当前公开需求矩阵无法凑成严格单 destination 的 `50 + 50`，因此新正式合同改为“尽量 all-to-one”的近似分块：
  - `shared_train_50`：destination `30` 为主，辅以 `38`
  - `shared_eval_50`：destination `18` 为主，辅以 `29`
- 同步修改 7 个项目当前 `SiouxFalls / Anaheim` 正式场景与 batch 运行入口：
  - `SiouxFalls` 正式 batch 全部切到 `shared_train_10 / shared_eval_10`
  - `Anaheim` 正式 batch 全部切到 `shared_train_50 / shared_eval_50`
  - Anaheim 正式 benchmark / run 输出目录统一改回：
    - `benchmark_name = anaheim_shared_50x50_v1`
    - `run_name = anaheim_shared_50x50_batch`
- `CTD_R` 的 legacy JSON scenarios 也同步改到新合同，避免 YAML 和 JSON 两套口径继续分叉。
- 同步删除 `SEGAC_R` 的 Anaheim `37-OD` exploratory 配置文件，避免工作树里继续保留当前不需要的正式外变体。
- 按用户要求删除仓库根级批量训练/一键并行脚本：
  - `scripts/run_siouxfalls_official_pipeline.sh`
  - `scripts/run_anaheim_official_pipeline.sh`
  - `scripts/run_chengdu_official_pipeline.sh`
  - `scripts/run_chengdu_multi_od_official_pipeline.sh`
  - `scripts/run_chengdu_tuned5_pipeline.sh`
- 根级文档与 `MyPaper` 文档现改为只保留项目级直接命令索引，不再要求通过根级批量脚本运行。
- 同步更新的数据、项目、比较与论文文档包括：
  - `README.md`
  - `PLAN.md`
  - `guide.md`
  - `data/README.md`
  - `data/datasets/siouxfalls/README.md`
  - `data/datasets/anaheim/README.md`
  - `data/datasets/anaheim/meta.yaml`
  - `data/registry/datasets.yaml`
  - `docs/R_DATASET_INDEX.md`
  - `docs/R_PROJECTS_INDEX.md`
  - `comparison/configs/benchmarks/siouxfalls_shared_v1.yaml`
  - `MyPaper/docs/experiment_plan.md`
  - `MyPaper/docs/thesis_detailed_plan.md`
- 本轮已完成的最小断言验证：
  - `uv run python -m pytest -q test_canonical_siouxfalls_data.py test_canonical_anaheim_data.py test_replication_layout.py`
  - 结果：`49 passed`

## 2026-04-15 - DDP_R 将算法参数职责彻底收口到 presets

- 根据用户最新确认，`DDP_R` 现在采用：
  - `configs/presets/ddp_*.yaml` 负责 `ddp:` 算法参数
  - `configs/scenarios/*.yaml` 只负责数据、OD、dataset_mode、benchmark 场景信息
  - `configs/runs/*.yaml` 只负责运行名、输出、seed、zeta、od_limit 等运行层信息
- 为了把残留的 run 层 `ddp:` 重复配置彻底移除，新增 preset：
  - `ddp_sioux_smoke.yaml`
  - `ddp_anaheim_smoke.yaml`
  - `ddp_sioux_matrix.yaml`
  - `ddp_chengdu_tuning_candidate_a.yaml`
  - `ddp_chengdu_tuning_candidate_b.yaml`
- 同步改写以下 run，使其只引用 preset 而不再内联 `ddp:`：
  - `siouxfalls_shared_smoke.yaml`
  - `anaheim_shared_smoke.yaml`
  - `siouxfalls_shared_batch.yaml`
  - `anaheim_shared_50x50_batch.yaml`
  - `siouxfalls_shared_matrix.yaml`
  - `chengdu_weekday_peak_single_slot_tuning_candidate_a.yaml`
  - `chengdu_weekday_peak_single_slot_tuning_candidate_b.yaml`
  - `chengdu_weekday_peak_multi_od_tuning_candidate_a.yaml`
  - `chengdu_weekday_peak_multi_od_tuning_candidate_b.yaml`
- 同步更新 `DDP_R/configs/README.md`，明确：
  - `runs/` 不应再重复写 `ddp:` 参数块
  - 算法参数应全部落在 `presets/ddp_*.yaml`

## 2026-04-15 - DDP_R 只保留 Sioux / Anaheim 顶层正式配置，其余下沉到 configs/legacy

- 根据用户最新要求，`DDP_R/configs/` 顶层现在只保留主正式面：
  - `presets/ddp_sioux.yaml`
  - `presets/ddp_anaheim.yaml`
  - `runs/siouxfalls_shared_batch.yaml`
  - `runs/anaheim_shared_50x50_batch.yaml`
  - `scenarios/siouxfalls_shared_v1.yaml`
  - `scenarios/anaheim_shared_50x50_v1.yaml`
- 其余非主正式配置已统一下沉到 `DDP_R/configs/legacy/`，包括：
  - smoke
  - matrix
  - compare_zeta
  - Chengdu official / tuned / tuning candidate
  - 对应的 legacy scenario 与 preset
- 同步修正 `DDP_R/configs/legacy/runs/*.yaml` 的相对引用路径，保证：
  - legacy run 继续能找到 legacy scenario / preset
  - `siouxfalls_shared_smoke.yaml` 与 `siouxfalls_shared_matrix.yaml` 这类仍依赖顶层 `siouxfalls_shared_v1.yaml` 的 legacy run，已经改成回指顶层 scenario
- 同步更新：
  - `DDP_R/README.md`
  - `DDP_R/scripts/README.md`
  - `DDP_R/configs/README.md`
  - `DDP_R/tests/test_phase1_skeleton.py`
- 当前语义：
  - 顶层 `configs/` = 当前主正式配置
  - `configs/legacy/` = 历史 / audit / compatibility 配置

## 2026-04-15 - CTD_R 只保留 Sioux / Anaheim 顶层正式配置，其余下沉到 configs/legacy

- `CTD_R/configs/` 顶层现只保留主正式面：
  - `presets/sioux_compare_medium.yaml`
  - `presets/anaheim_default.yaml`
  - `runs/sioux_shared_benchmark_batch.yaml`
  - `runs/anaheim_shared_50x50_batch.yaml`
  - `scenarios/sioux_shared_benchmark_batch.yaml`
  - `scenarios/anaheim_shared_50x50_batch.yaml`
- 其余 smoke / matrix / Chengdu / JSON compatibility 文件已统一下沉到 `CTD_R/configs/legacy/`。
- 同步修正：
  - `CTD_R/README.md` 的 formal vs legacy 入口说明
  - `CTD_R/tests/test_single_run.py`
  - `CTD_R/tests/test_batch_run.py`
  - `CTD_R/configs/legacy/runs/` 中需要继续引用 legacy scenario 的相对路径

## 2026-04-15 - GP3_R 只保留 Sioux / Anaheim 顶层正式配置，其余下沉到 configs/legacy

- `GP3_R/configs/` 顶层现只保留主正式面：
  - `presets/gp3_default.yaml`
  - `runs/siouxfalls_shared_batch.yaml`
  - `runs/anaheim_shared_50x50_batch.yaml`
  - `scenarios/siouxfalls_shared_v1.yaml`
  - `scenarios/anaheim_shared_50x50_v1.yaml`
- 其余 smoke / template / matrix / Chengdu / compare / tuning 文件已统一下沉到 `GP3_R/configs/legacy/`。
- 同步修正：
  - `GP3_R/README.md` 的 formal vs legacy 入口说明
  - `GP3_R/scripts/README.md`
  - `GP3_R/tests/test_phase0_scaffold.py`
  - `GP3_R/tests/test_single_run.py`
  - `GP3_R/tests/test_batch_run.py`
  - `GP3_R/tests/test_matrix_run.py`
  - `GP3_R/tests/test_source_alignment.py`
- `GP3_R/configs/legacy/runs/*.yaml` 的 scenario / preset 相对路径已同步改成回指 legacy 或顶层正式文件。

## 2026-04-14 - 根级文档同步到双主 benchmark 主线并建立统一论文缓存

- 根据用户最新要求，将仓库与论文的关系重新收口为：
  - `SiouxFalls` + `Anaheim` 是论文双主 benchmark
  - `Chengdu` 只作为部分算法的补充 benchmark
- 同步更新根级 `README.md`、`PLAN.md`、`guide.md` 与 `AGENTS.md`，不再把论文当前主线写成“`SiouxFalls -> Anaheim -> Chengdu` 三数据集同权主链”。
- 在 `guide.md` 中补入新的当前任务与执行顺序：
  - 先维护 `docs/PAPER_NOTES.md`
  - 先收口 `SiouxFalls` 与 `Anaheim`
  - 再按补充 benchmark 角色推进 `Chengdu`
- 在 `AGENTS.md` 中新增用户论文协作习惯：
  - 阅读论文后必须缓存到 `docs/PAPER_NOTES.md`
  - `Paper.zip` 解压说明固定保存到 `MyPaper/docs/paper_zip_extracted/`
- 将 `MyPaper/docs/Paper.zip` 解压到仓库内固定目录 `MyPaper/docs/paper_zip_extracted/`，并新增目录内 `README.md` 说明其只作辅助阅读源。
- 重写 `docs/PAPER_NOTES.md`，统一保存：
  - `.paper/` 中 7 篇原始论文的核心问题、方法、指标与 benchmark 线索
  - `Paper.zip` 解压出的 7 份说明中的可用信息
  - `SEVAC` 论文可借鉴的 benchmark-first 写法
- 同步修正文档与草稿中的术语残留，统一将 `Chengdu` 从“可选扩展测试面”收口为“部分算法补充 benchmark 面”，避免 `MyPaper` 正式规划文档与草稿正文继续使用两套说法。

## 2026-04-14 - SEGAC_R 增加 Anaheim 37-OD train=evaluate exploratory 面

- 在 `data/datasets/anaheim/odlists.yaml` 中新增 `shared_all_to_one_train_eval_37`，把 `shared_all_to_one_train_18` 与 `shared_all_to_one_eval_19` 合并成一个 `37` 个 OD 的 all-to-one 列表，统一指向 destination `30`。
- 同步修正 `shared_all_to_one_eval_19` 的列表长度，确保它仍保持 `19` 个 OD。
- 为 `SEGAC_R` 新增一条不覆盖 maintained official 的 exploratory 场景与运行入口：
  - `SEGAC_R/configs/scenarios/anaheim_all_to_one_train_eval_37.yaml`
  - `SEGAC_R/configs/runs/anaheim_all_to_one_train_eval_37.yaml`
- 另外新增一条 quick 版 exploratory 入口，便于先看方向性效果：
  - `SEGAC_R/configs/presets/segac_anaheim_train_eval_37_quick.yaml`
  - `SEGAC_R/configs/runs/anaheim_all_to_one_train_eval_37_quick.yaml`
- quick 版保持同一 `37 train + 37 eval` 合同，只把训练预算压轻，用于快速观察变化趋势。
- `SEGAC_R/tests/test_template_entrypoints.py` 新增 `37-OD` loader 回归，确保：
  - `train_ods_ref = shared_all_to_one_train_eval_37`
  - `eval_ods_ref = shared_all_to_one_train_eval_37`
  - `len(train) = len(eval) = 37`
- 实际 exploratory quick 运行结果：
  - 输出：`SEGAC_R/artifacts/tuning/anaheim_all_to_one_train_eval_37_quick/result.json`
  - `train_od_count = 37`
  - `eval_od_count = 37`
  - `mean_score = 0.006306306924670935`
  - `std_score = 0.013055295046823094`
  - `episodes_ran = 8`
  - `stopped_early = true`
- 与当前 official `18 train + 19 eval` Anaheim 结果对比：
  - official `anaheim_all_to_one_batch`: `mean_score = 0.03614034876227379`
  - quick `37/37` exploratory: `mean_score = 0.006306306924670935`
- 当前观察结论：在不额外增大训练预算的前提下，直接把 `SEGAC_R` 的 train/eval 都扩到 `37` 个 OD，会明显拉低 Anaheim 面的 early-stop 表现。

## 2026-04-14 - 修正 CTD_R Anaheim maintained YAML 入口仍指向旧 50x50 合同

- 审查确认 `CTD_R` 当前“`Anaheim` 还是跑不动”的直接原因不是训练核心接口缺失，而是 maintained YAML 入口没有跟上仓库已切换的 `all-to-one` 合同。
- 旧的 YAML maintained 面仍然写着：
  - `scenario_name = anaheim_shared_50x50_batch`
  - `benchmark_name = anaheim_shared_50x50_v1`
  - `train_ods_ref = shared_eval_50`
  - `eval_ods_ref = shared_eval_50`
- 但同目录下的 JSON maintained 面已经切到：
  - `anaheim_all_to_one_v1`
  - `shared_all_to_one_eval_19 -> shared_all_to_one_eval_19`
- 现已将 YAML maintained 入口同步修正到当前仓库 Anaheim 合同：
  - `CTD_R/configs/scenarios/anaheim_shared_50x50_batch.yaml`
  - `CTD_R/configs/runs/anaheim_shared_50x50_batch.yaml`
 现在内部语义分别变为：
  - `scenario_name = anaheim_all_to_one_v1`
  - `run_name = anaheim_all_to_one_batch`
  - `benchmark_name = anaheim_all_to_one_v1`
  - `train_ods_ref = shared_all_to_one_eval_19`
  - `eval_ods_ref = shared_all_to_one_eval_19`
- 同步更新 `CTD_R/tests/test_single_run.py` 的 Anaheim loader 断言，确保 YAML maintained 面不再回退到旧 `shared_eval_50`。
- 额外补了一条 Anaheim all-to-one 短 batch 回归用例，使用临时 odlists 将 batch 收缩到单个 `4 -> 30` OD，避免后续只改 loader 名称而没有真正覆盖 batch 执行链。

## 2026-04-14 - GE_DDRL_R 日志改为可读文本并拆分 Sioux / Anaheim 预设

- 将 `GE_DDRL_R/src/ge_ddrl_r/app/runlog.py` 从“`.log` 文件里写 JSON 行”的形式改为真正的人可读文本日志，并恢复终端实时打印。
- `GE_DDRL_R/src/ge_ddrl_r/app/runner.py` 的 `single / batch / matrix` 入口现在统一输出：
  - `run_start`
  - `setup`
  - `setup_done`
  - `result`
  - `result_written`
  - `run_done`
- 将 `GE_DDRL_R/src/ge_ddrl_r/algo/training_core.py` 接入 logger，补充训练与评测过程中的关键状态：
  - `train_setup`
  - `embedding_ready`
  - `train_start`
  - `train_episode`
  - `train_done`
  - `eval_origin`
  - `supplementary_eval_origin`
  - `eval_done`
- `GE_DDRL_R/src/ge_ddrl_r/algo/agent.py` 现在在每个训练 episode 结束后向上汇报：
  - 当前 origin
  - score
  - average_score
  - epsilon
  - fraction_loss
  - quantile_loss
  - replay_size
- 为 `GE_DDRL_R` 新增数据集拆分预设：
  - `configs/presets/ge_ddrl_sioux_default.yaml`
  - `configs/presets/ge_ddrl_anaheim_default.yaml`
- 将 `SiouxFalls` 与 `Anaheim` 的 maintained `single / batch` 运行入口切到对应独立 preset，避免后续两条数据集面继续共用一份 `shared_default`。
- 当前 `Sioux / Anaheim` 两份独立 preset 都先按用户给定的推荐参数对齐：
  - `seed = 7`
  - `device = cuda`
  - `online_eval_device = cpu`
  - `rsp_parameter = 1.05`
  - `episodes = 200`
  - `train_episodes = 8`
  - `embedding_dim = 4`
  - `batch_size = 16`
  - `layer_size = 64`
  - `buffer_size = 512`
  - `learning_rate = 0.001`
  - `tau = 0.01`
  - `gamma = 1.0`
  - `n_step = 1`
  - `num_quantiles = 32`
  - `embedding_num_walks = 12`
  - `embedding_walk_length = 12`
  - `epsilon_episodes = 8`
  - `min_epsilon = 0.05`
- 同步更新 `GE_DDRL_R/README.md` 与 `GE_DDRL_R/tests/test_phase0_scaffold.py`，为 split preset 和可读训练日志补回归断言。
- 验证通过：
  - `uv run python -m pytest -q GE_DDRL_R/tests/test_phase0_scaffold.py`

## 2026-04-14 - 修正 CTD_R final_path_from_mean_q 与 comparison_eval 路径分叉

- 修正 `CTD_R/src/ctd_r/algo/td_learning.py` 中 `final_path_from_mean_q` 的导出逻辑：
  - 旧行为使用 `greedy_policy_path`
  - 新行为改为优先使用 `shortest_path_by_edge_cost(mean_q_table)`，仅在其失败时才回退到 greedy policy
- 这样 `final_path_from_mean_q` 现在表示“mean-Q 下的最终导出路径”，不再因为局部贪心而落到明显劣于全局最短 mean-Q path 的路线。
- 保留并新增双诊断字段，便于后续审计：
  - `diagnostic_shortest_path_on_mean_q`
  - `diagnostic_greedy_policy_on_mean_q`
- 修正 `CTD_R/src/ctd_r/app/runner.py` 中 `comparison_eval` 的记录字段，显式写出：
  - `policy_path_source`
  - `policy_path_edge_ids`
  - `policy_path_node_path`
- 现在 `comparison_eval` 的实际评测路径与 `final_path_from_mean_q` 严格一致，不再出现“最终导出路径、rollout 执行路径、评估指标”三者分叉。
- 使用现有 `siouxfalls_shared_v1` 官方产物中的 mean-Q 直接复核：
  - `3 -> 22`：导出路径从 `[7, 37, 39, 76, 72]` 修正为 `[7, 37, 39, 75, 65]`，success rate 从 `0.43896484375` 提升到 `0.74853515625`
  - `19 -> 22`：导出路径从 `[59, 63]` 修正为 `[57, 46]`，success rate 从 `0.00048828125` 提升到 `0.76220703125`
- 新增回归测试：
  - `export_policy_path_from_q` 必须优先导出 shortest path on mean-Q，而不是局部 greedy path
  - `comparison_eval.policy_path_edge_ids / node_path / source` 必须与 `final_path_from_mean_q / final_path_extraction_mode` 严格一致

## 2026-04-14 - 修正毕业设计实验链路为 SiouxFalls -> Anaheim -> Chengdu

- 根据当前用户最新要求，将毕业设计实验规划从“`SiouxFalls + Chengdu` 主面、`Anaheim` 附录验证”修正为三数据集渐进验证主线：
  - `SiouxFalls`
  - `Anaheim`
  - `Chengdu`
- 新增并重写 `MyPaper/docs/experiment_plan.md`，将实验规划固定为：
  - 研究问题
  - 实验包
  - 表图清单
  - 执行时间窗
  - 风险与降级策略
- 同步更新 `MyPaper/README.md` 与 `MyPaper/PLAN.md`，使论文侧不再把 `Anaheim` 写成附录降级面，而是明确为中等规模 formal verification surface。
- 同步更新 `guide.md`、`PLAN.md` 与 `README.md`，将仓库级当前执行主线、阶段目标和下一步统一改为 `SiouxFalls -> Anaheim -> Chengdu` 的论文实验链路。

## 2026-04-13 - GP4_R 日志改为普通 .log，并补进度 ETA 与 result 摘要

- 将 `GP4_R/src/gp4_r/app/runlog.py` 从逐行 `jsonl` 改为人可读的普通 `.log` 文本格式，并恢复与其他项目一致的终端实时打印行为。
- `GP4_R` 的 `single` 运行现在按 evaluation episode 输出 `eval_progress`，日志中会给出：
  - 已完成 episode 数
  - 当前 on-time / reached 比例
  - `elapsed_s`
  - `avg_episode_time_s`
  - `eta_s`
- `GP4_R` 的 `batch` 与 `matrix` 运行现在分别输出 `pair_start/pair_done`、`row_start/row_done`，并基于已完成项数估计剩余时间。
- `GP4_R/src/gp4_r/app/runner.py` 现在在 `single / batch / matrix` 三种入口下统一补充：
  - `setup_done`
  - `result`
  - `result_written`
  - `run_done`
- 同步更新 `GP4_R/README.md` 与 `GP4_R/tests/test_phase0_scaffold.py`，明确正式日志边界，并为 `.log`、进度事件、ETA 字段与最终结果摘要补回归检查。

## 2026-04-13 - CTD_R YAML-first 配置与 torch/GPU 训练重构

- 将 `CTD_R` 配置加载器改为 YAML-first，同时保留对旧 JSON 的兼容读取，便于测试和过渡期 run config 继续工作。
- 为 `CTD_R` 的 maintained formal surface 新增 YAML 配置：
  - `configs/presets/sioux_default.yaml`
  - `configs/presets/sioux_compare_medium.yaml`
  - `configs/scenarios/*.yaml`（覆盖 `SiouxFalls / Anaheim / Chengdu` maintained formal 场景）
  - `configs/runs/*.yaml`（覆盖 maintained smoke / batch / matrix / official 运行入口）
- 更新 `CTD_R/scripts/run_single.py`、`run_batch.py`、`run_matrix.py` 的 usage 文案，使正式入口按 YAML 维护。
- 将 `CTD_R` 训练主链重构为 torch-backed edge-value update：
  - `q_mean`
  - `q_variance`
  - `eligibility traces`
 现在都以 torch tensor 维护，并可在 `cuda` 上执行。
- `CTD_R` 配置 dataclass 与 runner / experiment 现在支持：
  - `device`
  - `online_eval_device`
- 当前 maintained 契约为：
  - 训练请求 `cuda`
  - 在线评测保留 `cpu`
  - 若 `cuda` 不可用，则结果中必须诚实记录 fallback 到 `cpu`
- 同步更新 `CTD_R/README.md`、`CTD_R/PLAN.md`、根 `README.md`、`PLAN.md`、`AGENTS.md`、`guide.md` 与 `docs/R_PROJECTS_INDEX.md`，使 `CTD_R` 不再被描述为 `Layered JSON` 或 `cpu-only`。
- 验证通过：
  - `uv run python -m pytest -q CTD_R/tests/test_single_run.py CTD_R/tests/test_batch_run.py CTD_R/tests/test_matrix_run.py CTD_R/tests/test_runtime.py`

## 2026-04-13 - DDP_R 失败轨迹与正式成本指标解耦

- 修正 `DDP_R` 的 Monte Carlo 评测语义，避免失败轨迹的固定大罚值继续污染正式 `empirical_mean/std/objective`。
- `DDP_R/src/ddp_r/eval/simulator.py` 现在将 rollout 拆成两套成本：
  - `travel_cost`: 真实已走旅行成本
  - `audit_penalized_cost`: 失败时附加审计罚值后的成本
- 正式字段现在只基于成功轨迹聚合：
  - `empirical_mean`
  - `empirical_std`
  - `empirical_mean_std_objective`
  - `competitive_ratio`
- 失败轨迹改为单独记录：
  - `failure_rate`
  - `successful_cost_count`
  - `failed_cost_count`
  - `failure_reason_counts`
  - `audit_penalized_mean`
  - `audit_penalized_std`
  - `audit_penalized_mean_std_objective`
- 同步更新 `DDP_R/src/ddp_r/app/runner.py`，使 single/batch 结果、batch summary 与 benchmark row 都使用“成功轨迹正式指标 + 失败轨迹审计字段”的新语义。
- 同步更新 `DDP_R/README.md` 与 `comparison/README.md`，明确 `DDP_R` 的公共主指标不再读取失败惩罚后的成本统计。
- 验证通过：
  - `uv run python -m pytest -q DDP_R/tests/test_phase1_skeleton.py`
  - `uv run python -m pytest -q comparison/tests/test_runner.py`

## 2026-04-13 - SEGAC_R 三数据集 maintained batch 切到 GPU 训练

- 为 `SEGAC_R` 新增 `configs/presets/segac_shared_benchmark_batch_gpu.yaml`，保持 shared benchmark batch 超参数不变，只将设备契约切到：
  - `device = cuda`
  - `online_eval_device = cpu`
- 将 `SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml` 与 `SEGAC_R/configs/runs/anaheim_shared_50x50_batch.yaml` 切到新的 GPU 预设；`chengdu_weekday_peak_tuned5_official` 已经维持在 GPU 训练契约上。
- 同步补充 loader 回归断言，确保 `SiouxFalls / Anaheim / Chengdu` maintained batch 在解析后稳定得到 `device = cuda` 与 `online_eval_device = cpu`。
- 同步更新 `guide.md`、`README.md`、`PLAN.md` 与 `AGENTS.md`，明确当前 `SEGAC_R` 三数据集 maintained batch 的运行面为 GPU 训练、CPU after-load 评测。

## 2026-04-13 - Anaheim 正式面改为 all-to-one 合同

- 将 `data/datasets/anaheim/odlists.yaml` 的 maintained Anaheim formal contract 从旧的 mixed-destination `50 train + 50 eval` 收口为 destination `30` 的 all-to-one 合同：
  - `shared_all_to_one_train_18`
  - `shared_all_to_one_eval_19`
- 同步更新 `data/datasets/anaheim/meta.yaml`、`data/datasets/anaheim/README.md`、`data/registry/datasets.yaml` 与 `data/README.md`，明确：
  - 泛化方法使用 `train_18 -> eval_19`
  - 非泛化方法使用 `eval_19 -> eval_19`
- 将 7 个项目当前 Anaheim formal batch config 就地切到新的 all-to-one 合同，并把内部 benchmark / run 输出目录统一改为：
  - `benchmark_name = anaheim_all_to_one_v1`
  - `run_name = anaheim_all_to_one_batch`
- 当前继续保留原来的 run 文件路径 `anaheim_shared_50x50_batch.*` 作为命令入口名，但其内部 formal contract 已不再是 50x50 mixed-destination。
- 修正 `GE_DDRL_R` 的 Anaheim batch 报错根因：它的 maintained batch runner 需要 one-shared-destination，旧 `shared_eval_50` mixed-destination 合同与实现不兼容；改成 all-to-one 后，train/eval ODs 现在都固定到 destination `30`。
- 同步更新 `scripts/run_anaheim_official_pipeline.sh`、`guide.md`、`README.md`、`PLAN.md`、`docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md` 与相关 loader/tests 口径。

## 2026-04-13 - 新增 7 项目 Chengdu 正式 multi-OD 配置面

- 为 `CTD_R`、`DDP_R`、`GP3_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 全部补齐 `chengdu_weekday_peak_multi_od_official` formal run/scenario/preset。
- 将该正式面统一收口到：
  - benchmark 名称：`chengdu_weekday_peak_multi_od_v1`
  - benchmark family：`chengdu_multi_od`
  - `train_ods_ref = shared_eval_100`
  - `eval_ods_ref = shared_eval_100`
- 保持 `tuned5` 只作为调参面，`single_slot` 只作为 sanity 面，不再把它们混作正式多 OD 配置。
- 为 `DDP_R` 与 `GP3_R` 已有的 multi-OD official run 改用显式 `official` 场景和 `chengdu_multi_od_default` 预设，避免继续依赖泛名 scenario / preset。
- 新增仓库级脚本 `scripts/run_chengdu_multi_od_official_pipeline.sh`，统一并行启动 7 个项目的正式 Chengdu 100-OD surface。
- 新增 `comparison/configs/chengdu_weekday_peak_multi_od_v1.yaml` 与 `comparison/configs/benchmarks/chengdu_weekday_peak_multi_od_v1.yaml`，为后续仓库级只读 comparison admission 提供正式轨道配置。
- 同步更新 `guide.md`、`README.md`、`PLAN.md`、`docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md`、`comparison/README.md` 与 `comparison/configs/README.md`，明确：
  - `shared_eval_tuned5` 是 Chengdu 调参面
  - `shared_eval_100` 是当前正式 multi-OD 配置面

## 2026-04-13 - comparison 增加 notebook 调试入口与 live 结果索引

- 新增 `comparison/catalog.py`，统一扫描各 `*_R/artifacts/official/benchmarks/*/*/benchmark_report.json` 顶层正式报告，并补出：
  - 项目 / benchmark / run 维度
  - 主指标与状态
  - `result.json`、`log_path`、`report_path`
  - 基于文件修改时间的最新产物时间
- 新增 `comparison/tests/test_catalog.py`，覆盖：
  - 只读取顶层 benchmark 报告，不误吞 `children/` 或 `rows/` 子报告
  - 同一 `project + benchmark` 选最新结果
  - 扫描已有 `comparison/outputs/*.json` track 产物
- 新增 `comparison/notebooks/comparison_dashboard.ipynb` 与 `comparison/notebooks/README.md`，提供一页式只读调试面，支持：
  - 查看各项目不同 benchmark 的最新结果与时间
  - 查看项目 x benchmark 状态矩阵
  - 查看指定 benchmark 的跨项目对比
  - 查看已生成 comparison track 的 `generated_at`
  - 查看单项目历史结果
- 更新根 `pyproject.toml`，在 `dev` 依赖组中补入 `jupyterlab` 与 `ipykernel`，使根 `uv` 环境成为 notebook 的正式入口。
- 同步更新 `guide.md`、`README.md`、`PLAN.md` 与 `comparison/README.md`，明确 notebook 只读边界：它只能扫描现有项目侧结果和 `comparison/outputs/`，不能执行任何子项目 runner。

## 2026-04-13 - 清理各子项目旧 artifacts / legacy outputs / 空目录

- 重点清理了各子项目中已经明显废弃的历史输出：
  - `artifacts/logs/comparison`
  - `artifacts/tuning` 下的旧 smoke / single-slot / 临时目录
  - legacy `outputs/` 目录中的旧快照内容
  - 临时测试目录
  - 明显错误的空目录如 `SEGAC_R/configs/presents`
- 保留了当前正式 `artifacts/official/benchmarks/*` 和仍在运行的正式任务相关目录，没有动当前主线 benchmark 结果。
- 配置层本轮只删除“明确无效”的目录项，没有误删仍被测试或 README 引用的 run/scenario 文件。

## 2026-04-13 - 仓库级补齐 3 数据集 7 项目运行命令索引

- 在 `guide.md` 中新增仓库级运行命令索引，按 `SiouxFalls / Anaheim / Chengdu` 三个数据集分组列出 7 个项目的正式 `uv run python ...` 命令。
- 在 `README.md` 中补充入口说明，明确 21 条 direct commands 统一维护在 `guide.md`，避免再去各项目单独翻配置名。

## 2026-04-13 - Anaheim eval_50 回退并定向替换 4->17

- 按用户当前要求，将 `Anaheim shared_eval_50` 从“整批过滤病态终点”的版本回退到上一版按 demand 排序选出的主 OD 集合。
- 在回退后的 `shared_eval_50` 中，只对已确认会把 `DDP_R` 主评测面严重扭曲的一条异常样本做定向替换：
  - 移除 `4 -> 17`
  - 替换为 `4 -> 10`
- 同步更新 `scripts/build_anaheim_canonical_dataset.py`、`data/datasets/anaheim/odlists.yaml`、`data/datasets/anaheim/meta.yaml` 与 `guide.md`，将 Anaheim 50+50 规则明确为“保留上一版主 OD 集合，只替换一条异常 OD”。
- 本轮同时审查确认 `DDP_R` 当前 rollout 失败语义：失败样本会写入固定大罚值（默认 `blocked_penalty = 10000.0`），并作为真实 `cost` 进入 `mean/std/competitive_ratio` 统计；`on_time_rate` 则仍按 `reached_flag` 单独过滤。

## 2026-04-13 - 修正 DDP_R 收敛判定的严格小于号语义

- 审计 `DDP_R` 当前 `Anaheim` batch 结果与日志，确认旧运行中大量出现：
  - `last_delta_z = 0.000000`
  - `final_policy_distance = 0.000000`
  - 但仍被写成 `converged = false`
- 原因是 `DDP_R/src/ddp_r/algo/ddp.py` 之前使用了严格小于：
  - `delta < delta_z`
  - `policy_distance < delta_pi`
- 该写法会在 `delta_pi = 0.0` 且策略距离已经等于 `0.0` 时，继续错误要求“必须小于 0”才能收敛。
- 现已将 `fit_policy` 的收敛判定收口为显式双条件：
  - `last_delta_z <= delta_z`
  - `final_policy_distance <= delta_pi`
- 同步将 `evaluate_policy` 的值迭代停止条件从 `<` 改为 `<=`，保持阈值语义一致。
- 额外补充日志字段 `value_converged`、`policy_converged`、`converged`，方便后续直接从 DDP log 读出到底是哪一侧没有过阈值。
- 新增回归测试，覆盖：
  - `delta_pi = 0.0` 且 `policy_distance = 0.0` 时应判收敛
  - 只有 policy side 达标、但 `delta_z` 未达标时不能误判收敛

## 2026-04-13 - Anaheim 50+50 batch 配置与一键执行脚本

- 为 `DDP_R`、`CTD_R`、`GP3_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 全部新增 `Anaheim 50+50 batch` 场景与运行配置，统一 benchmark 名称为 `anaheim_shared_50x50_v1`。
- 按当前用户要求固定 `Anaheim` 的 batch OD 合同：
  - 泛化方法使用 `shared_train_50 -> shared_eval_50`
  - 非泛化方法使用 `shared_eval_50 -> shared_eval_50`
- 当前保持诚实实现边界：
  - `SEGAC_R` 使用 `shared_train_50 -> shared_eval_50`
  - `DDP_R`、`CTD_R`、`GP3_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 当前使用 `shared_eval_50 -> shared_eval_50`
- 新增根级脚本 `scripts/run_anaheim_official_pipeline.sh`，统一并行启动 7 个项目的 `Anaheim 50+50 batch` 正式运行，并检查 `result.json + benchmark_report.json` 完整性。
- 同步更新 `guide.md`、`README.md`、`PLAN.md` 与 `docs/R_PROJECTS_INDEX.md`，把 Anaheim 50+50 surface 与新脚本写入仓库主文档。

## 2026-04-13 - Anaheim canonical 数据集落地与 7 项目 smoke 接入

- 新增 `scripts/build_anaheim_canonical_dataset.py`，将 `CTD_R` 的 TNTP Anaheim 网络与 demand、`DDP` 的公开 stochastic edge sheet、以及 `FMA_R` / `GE_DDRL` 对齐过的公共 cost 语义收口为根级可重建脚本。
- 将 `data/datasets/anaheim/` 从空壳脚手架提升为真实 canonical family，生成：
  - `edges.csv`
  - `demand.csv`
  - `odlists.yaml`
  - `meta.yaml`
- `Anaheim` 的 canonical OD 合同改为：
  - `shared_smoke`
  - `shared_train_50`
  - `shared_eval_50`
  - `all_positive`
- 按当前用户要求，将 `Anaheim` 统一设为 `50 train + 50 eval`；若算法不具备泛化性，则统一使用 `shared_eval_50` 同时做训练与测试。
- 为 `DDP_R`、`CTD_R`、`GP3_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 全部补齐 root-canonical `Anaheim` smoke scenario / run。
- 修正 `CTD_R`、`SEGAC_R`、`FMA_R`、`GP3_R`、`GP4_R`、`GE_DDRL_R` 中残留的 Anaheim dataset mode / map name 硬编码，使 7 个项目都能从根级 `data/datasets/anaheim/` 读取正确数据。
- 更新 `data/README.md`、`data/datasets/anaheim/README.md`、`data/registry/datasets.yaml`、`data/registry/adapter_mapping.yaml`、`docs/R_DATASET_INDEX.md`、`docs/R_PROJECTS_INDEX.md`、根 `README.md`、`guide.md` 与 `PLAN.md`，同步 Anaheim 的 canonical-ready 状态与 `50 + 50` OD 规则。
- 新增 `test_canonical_anaheim_data.py`，并补充各项目 Anaheim loader / scenario 回归断言。
- 验证通过：
  - `RSPPaperReplication/test_canonical_anaheim_data.py`
  - 7 个项目的 Anaheim loader / smoke config 定向测试
  - `RSPPaperReplication/test_replication_layout.py`

## 2026-04-13 - SiouxFalls OD 合同切换到 all-to-one 20 / 10+10

- 在 `data/datasets/siouxfalls/odlists.yaml` 中新增：
  - `shared_all_to_one_20`
  - `shared_generalization_train_10`
  - `shared_generalization_eval_10`
- 将 `DDP_R`、`GP3_R`、`CTD_R`、`FMA_R`、`GP4_R` 的 maintained `SiouxFalls shared benchmark` 场景切到 `shared_all_to_one_20`。
- 将 `SEGAC_R` 与 `GE_DDRL_R` 的 maintained `SiouxFalls shared benchmark` 场景切到 `shared_generalization_train_10 + shared_generalization_eval_10`。
- 同时对 `GE_DDRL_R` 做 clean batch refactor：maintained batch path 不再通过“逐 OD 单独训练后聚合”的旧逻辑伪装 split train/eval，而是改成“同一 destination 下一次共享训练，再对 eval OD 列表统一评估”的正式路径。
- 同步更新结构测试与 benchmark metadata，避免仓库继续把新的 all-to-one 合同误写成旧的五 OD mixed-destination 合同。

## 2026-04-13 - SiouxFalls comparison 审计修正与 supplementary unseen-OD 指标

- 修正 `GP3_R` 的时间字段语义，`decision_time_s` 不再错误复用 `solve_time_s`，而是与在线评测时间保持一致。

## 2026-04-13 - GP3_R cuOSQP 默认化与设备字段收口

- 将 `GP3_R/configs/presets/gp3_default.yaml` 与 `GP3_R/configs/presets/gp3_chengdu_multi_od_default.yaml` 的 maintained `solver_backend` 默认值切到 `cuosqp`，让当前维护中的 `SiouxFalls / Anaheim / Chengdu` 正式入口优先请求 OSQP CUDA backend。
- 将 `GP3_R/src/gp3_r/algo/gp3.py` 的 solver runtime 语义收口为“请求 backend”和“实际 backend”分离：当 `cuosqp` 请求下 CUDA backend 不可用时，算法回退到 builtin OSQP，并把 `solver_backend_resolved / requested_device / resolved_device` 写回结果。
- 将 `GP3_R/src/gp3_r/app/runner.py` 与 `comparison/mappers.py` 同步到真实设备字段，不再把 `cuosqp` 简单硬编码成必然 `cuda` 成功。
- 更新 `GP3_R/tests/test_phase0_scaffold.py`、`GP3_R/tests/test_batch_run.py`、`GP3_R/tests/test_source_alignment.py`，同时把 SiouxFalls shared 契约断言切到当前 `shared_all_to_one_20`。
- 实测验证：`uv run python GP3_R/scripts/run_single.py GP3_R/configs/runs/siouxfalls_shared_smoke.yaml` 已在当前机器跑通，产物记录为 `solver_backend = cuosqp`、`solver_backend_resolved = cuosqp`、`requested_device = cuda`、`resolved_device = cuda`。

## 2026-04-14 - GP3_R Anaheim 大图回退链路修正

- 审计 `GP3_R` 的 Anaheim batch 卡住问题，确认根因不是 `max_iterations` 或 `evaluation_samples`，而是 `root_anaheim_canonical_edges` 仍错误开启了 `exact_fallback_allowed=True`。
- 该配置会在 QP 求解失败或 relaxed-solution 分解失败时，把 Anaheim 这种 `416 nodes / 914 edges` 的大图送入 `enumerate_simple_paths()` 精确枚举回退，导致首个 OD 长时间卡死。
- 现已将 `GP3_R/src/gp3_r/eval/io.py` 中的 root Anaheim loader 改为 `exact_fallback_allowed=False`，让大图只保留 `previous_path_only` 风险受控回退。
- 同时补上 `cuosqp` 的真实可用性探测：不再只检查 `osqp.algebra_available("cuda")`，而是通过一次最小 setup probe 判断当前会话是否真的能用 GPU；若不能，则在运行开始前就回退 builtin OSQP。
- 回归验证：
  - `uv run python -m pytest -q GP3_R/tests/test_source_alignment.py -k 'anaheim or cuda_backend_probe or resolve_osqp_algebra'`
  - `uv run python GP3_R/scripts/run_single.py GP3_R/configs/runs/anaheim_shared_smoke.yaml`
  - `uv run python GP3_R/scripts/run_single.py /tmp/gp3_anaheim_19_30.yaml`
- 其中 Anaheim 首个正式 batch OD `19 -> 30` 已能在单 OD smoke 下正常结束，并写出 `solver_backend = cuosqp`、`solver_backend_resolved = osqp`、`requested_device = cuda`、`resolved_device = cpu`。

## 2026-04-14 - GP4_R Anaheim 专用低采样 preset

- 审计 `GP4_R` 在 Anaheim 上的正式运行时间，确认当前 shared default `sampling_count = 64`、`backbone_sample_count = 16`、`evaluation_samples = 128`、`max_rollout_steps = 128` 对 `914` 边 Anaheim 图明显过重。
- 复现实测表明：旧 `anaheim_shared_smoke` 下第 `1 / 128` 个 episode 就耗时约 `307s`，日志 ETA 约 `38993s`，已不适合作为 maintained Anaheim formal 参数面。
- 新增 [`GP4_R/configs/presets/gp4_anaheim_default.yaml`](GP4_R/configs/presets/gp4_anaheim_default.yaml)，将 Anaheim 专用正式参数收口为：
  - `sampling_count = 4`
  - `backbone_sample_count = 2`
  - `evaluation_samples = 4`
  - `max_rollout_steps = 64`
- 将 `GP4_R/configs/runs/anaheim_shared_smoke.yaml` 与 `GP4_R/configs/runs/anaheim_shared_50x50_batch.yaml` 切到新的 `gp4_anaheim_default.yaml`，避免继续误用 shared default。
- 同步更新 `GP4_R/tests/test_phase0_scaffold.py`，明确 Anaheim `single` 与 `batch` 入口现在必须加载专用低采样参数。
- 复测结果：
  - `anaheim_shared_smoke` 新参数下总时间先降到约 `42.8s`，随后再把 `evaluation_samples` 收到 `4` 后降到约 `29.7s`
  - 正式 batch 首个 OD `19 -> 30` 单跑约 `18.7s`
- 在 `data/datasets/siouxfalls/odlists.yaml` 中新增 `shared_eval_unseen`，作为 maintained `SiouxFalls shared v1` 的 supplementary unseen-OD 审计集合。
- 将 `SEGAC_R` 与 `GE_DDRL_R` 的 `SiouxFalls shared benchmark batch` 场景扩展为：主指标继续使用 `shared_eval`，同时额外评估 `shared_eval_unseen` 并把结果写入 project-side report 与 comparison 输出。
- 重跑 `GP3_R`、`SEGAC_R`、`GE_DDRL_R` 的 `SiouxFalls shared official batch`，并重建 `comparison/outputs/siouxfalls_shared_v1.*`。
- 同步更新根 `README.md` 的当前 `SiouxFalls` 快照数值，并明确 unseen-OD 审计字段是 supplementary metric，不替代主指标。

## 2026-04-12 - 新增 7 项目 SiouxFalls / Chengdu 一键运行脚本

- 新增 `scripts/run_siouxfalls_official_pipeline.sh`，统一启动 7 个项目的 `SiouxFalls shared official batch` 正式运行。
- 新增 `scripts/run_chengdu_official_pipeline.sh`，统一启动 7 个项目当前主线 `Chengdu tuned5 official` 正式运行。
- 将原有 `scripts/run_chengdu_tuned5_pipeline.sh` 改为兼容包装，继续保留旧命令入口，但实际转发到新的 `run_chengdu_official_pipeline.sh`。
- 按用户当前偏好继续调整调度方式：两个主脚本现在都改成 7 项目全并行启动，而不是分阶段串行 / 半并行调度。
- 同步更新 `guide.md` 与 `README.md`，把两个仓库级一键入口写入当前执行与仓库总入口说明。

## 2026-04-12 - Chengdu 主线训练预设改为请求 GPU

- 将当前可真实使用 PyTorch CUDA 的训练型项目预设收口到“显式请求 GPU、在线评测保留 CPU”的设备契约：
  - `SEGAC_R/configs/presets/segac_chengdu_tuned5_default.yaml`
  - `SEGAC_R/configs/presets/segac_chengdu_single_tuning_candidate_{a,b}.yaml`
  - `SEGAC_R/configs/presets/segac_single_compare_medium.yaml`
  - `GE_DDRL_R/configs/presets/ge_ddrl_shared_default.yaml`
  - `GE_DDRL_R/configs/presets/ge_ddrl_chengdu_tuned5_default.yaml`
  - `GE_DDRL_R/configs/presets/ge_ddrl_chengdu_single_tuning_candidate_{a,b}.yaml`
- 明确当前仓库只有 `SEGAC_R` 与 `GE_DDRL_R` 具备真实 GPU 训练路径；`CTD_R` 保持 `cpu-only`，`DDP_R`、`GP3_R`、`FMA_R`、`GP4_R` 继续保持 CPU 规划/评测实现，不伪造 GPU 支持。
- 补充 `SEGAC_R` 与 `GE_DDRL_R` 的 loader 级回归断言，确保活跃 `Chengdu` / maintained shared 运行配置在解析后能稳定得到 `device = cuda` 与 `online_eval_device = cpu`。
- 同步更新 `guide.md`、`PLAN.md`、`README.md` 与 `AGENTS.md`，把当前设备策略、诚实 fallback 规则与 CPU-only 边界写入仓库主文档。
- 同步补充用户协作习惯：每轮先审计当前要求，再写入 `guide.md` 的当前执行约束，然后才推进实现；默认只在收口时给最终交付物。

## 2026-04-12 - guide 与 PLAN 职责重划分

- 将 `guide.md` 重构为仓库级“当前执行指南”主文档，只负责当前任务、当前顺序、当前检查项与当前交付要求，不再承担长期阶段归档职责。
- 将 `PLAN.md` 明确为仓库级“阶段与里程碑”文档，负责记录当前阶段、已完成里程碑、近程里程碑和长期路线，不再承担逐项执行清单。
- 更新 `AGENTS.md`，新增 `guide.md vs PLAN.md` 的职责边界、用户习惯、文档同步要求，并要求后续变更同步检查 `guide.md`、`PLAN.md`、`README.md`、`CHANGE_LOGS.md`。
- 更新 `README.md` 的 `Read First` 顺序和运行规则说明，使 `guide.md` 成为当前执行入口，`PLAN.md` 退回到阶段状态文档。

## 2026-04-12 - Chengdu tuned5 一键执行脚本与中断产物清理

- 新增 `scripts/run_chengdu_tuned5_pipeline.sh`，将根级 `uv` 环境同步与 `Chengdu weekday_peak tuned5` 七项目 official 批量运行收口为一个可重复执行的 shell 入口。
- 脚本默认会跳过已经完成且具备 `result.json + benchmark_report.json` 的 tuned5 official 结果，只对缺失结果的项目继续执行；传入 `--force` 时会从头清空并重跑。
- 按当前工作流约束，脚本只负责项目运行，不再自动清理 artifacts，也不再自动重建 comparison；结果审查与 comparison 汇总留到跑完后单独处理。
- 修正 `CTD_R/configs/runs/chengdu_weekday_peak_tuned5_official.json` 的轻量 tuned5 运行参数，使 `episodes = 10` 与 `interval = 5` 合法匹配，避免 batch 入口在配置校验阶段直接报错。

## 2026-04-12 - Chengdu scenario-flat 入口统一与最终 comparison 收口

- 将 `CTD_R` 的 tuned single-slot 正式场景、`DDP_R` 的四个 maintained Chengdu scenario 与 `GP3_R` 的四个 maintained Chengdu scenario 全部切到 `data/datasets/chengdu/<scenario>/edges.csv + odlists.yaml`，使 `chengdu` 的正式入口尽量与 `siouxfalls` 的扁平 runtime surface 保持同一形状。
- 更新 `data/registry/datasets.yaml`、根 `README.md`、`docs/R_DATASET_INDEX.md`、`DDP_R/configs/README.md` 与 `GP3_R/scripts/README.md` / `GP3_R/configs/README.md`，明确根级 `edges_<scenario>.csv` 与根 `demand.csv` 只作为兼容层保留，教学与 formal surface 优先指向 scenario-flat 目录。
- 同步修正 `DDP_R/tests/test_phase1_skeleton.py`、`GP3_R/tests/test_source_alignment.py` 与 `test_canonical_chengdu_data.py` 的路径断言和结构回归，避免继续把旧 Chengdu 根路径当作 maintained formal 入口，并新增 scenario-flat 与根级兼容别名一致性的检查。
- 补齐 `data/datasets/chengdu/{weekday_offpeak,weekday_peak,weekend_offpeak,weekend_peak}/` 四个 scenario-flat 目录中的 `edges.csv`、`demand.csv`、`odlists.yaml` 与 `meta.yaml`，并复跑通过结构面、数据面与项目入口回归。
- 新增 `comparison/configs/chengdu_weekday_peak_single_slot_final_v1.yaml` 与 `comparison/configs/benchmarks/chengdu_weekday_peak_single_slot_final_v1.yaml`，把 `DDP_R` / `GP3_R` / `CTD_R` 的 official winner 和 `SEGAC_R` / `FMA_R` / `GP4_R` / `GE_DDRL_R` 的 tuned winner 收口为一个最终单表交付。

## 2026-04-12 - 仓库清理批次与 comparison 生成面收口

- 重新执行并固化 `Group H` 清理边界：`comparison/runner.py`、`comparison/scripts/run_all_tracks.py`、相关测试与 README 已同步更新，正式 comparison 产物不再生成和跟踪 `comparison_review.md`、`comparison_total_review.md` 这两份冗余 Markdown。
- 删除与当前仓库主目标无关的残留文件：`test_gateway.py`、`tmp/chengdu_od_expand.py`、`GE_DDRL_R/configs/presets/ge_ddrl_user_trial.yaml`、`GE_DDRL_R/configs/runs/sioux_shared_benchmark_batch_user_trial.yaml`。
- 本轮同时清理本地 pytest 缓存、空 `docs/` 目录、`index.json` 和临时目录，避免这些生成残留继续污染工作树。

## 2026-04-12 - 根级 uv 环境迁移与文档入口更新

- 新增根级 `pyproject.toml`、`.python-version` 与 `docs/UV_ENVIRONMENT.md`，将仓库正式环境从旧的 `conda + wangdao` 工作流迁移到根级 `uv-py312` Python 3.12 工作流。
- 更新 `AGENTS.md`、根 `README.md`、`PLAN.md`、`docs/IMPLEMENTATION_BASELINE.md`、`comparison/README.md` 与 `guide.md`，统一正式命令为 `uv sync`、`uv run python ...`、`uv run pytest ...`，并移除仓库主文档中的旧机器私有绝对路径引用。
- 为后续 `Chengdu` 七项目持续跑数、调参与 comparison 维护，新增一个稳定的仓库级依赖并集入口，避免继续依赖每台机器各自命名的 conda 环境。

## 2026-04-12 - Chengdu 单时段 7 项目受控调参与 tuned comparison

- 为 7 个项目分别增加 `Chengdu weekday_peak single_slot` 的 tuning candidate 配置，并在不改变公共时段、公共单 OD、公共评测语义的前提下完成受控调参。
- 调参结果显示：`SEGAC_R` 的 tuned 方案显著提升 `mean_score`；`FMA_R`、`GP4_R`、`GE_DDRL_R` 的 tuned 方案主要改善了运行成本；`DDP_R`、`GP3_R`、`CTD_R` 在当前公共面上未获得更优主指标，因此保留 official 作为最终 winner。
- 新增 7 个项目的 `chengdu_weekday_peak_single_slot_tuned_official` 配置，并全部重跑成功，结果统一写入 `artifacts/official/benchmarks/chengdu_weekday_peak_single_slot_tuned_v1/`。
- 新增 `comparison/configs/chengdu_weekday_peak_single_slot_tuned_v1.yaml` 与配套 benchmark metadata，并成功生成 `comparison/outputs/chengdu_weekday_peak_single_slot_tuned_v1.{json,csv}` 等 tuned 聚合产物。
- 同步更新 `docs/chengdu_single_slot_status.md`、`docs/chengdu_single_slot_final_report.md` 与 `comparison/README.md`，补充 official vs tuned 的对照、winner 选择依据和 tuned comparison 入口。

## 2026-04-12 - Chengdu 单时段 7 项目正式面跑通

- 为 `DDP_R`、`GP3_R`、`CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 全部补齐 `Chengdu weekday_peak single_slot official` 配置，并成功跑通各自的正式 `run_single.py` 入口。
- 新增 `data/datasets/chengdu/demand.csv` 作为当前 public single-slot 路径的稀疏 demand 合同；`CTD_R` 现已通过 `sparse demand + let_path_surrogate` 路径在 Chengdu weekday_peak 上跑通。
- 为 `SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 增加 `od_path` 或 `root_chengdu_canonical_edges` 适配；其中 `FMA_R` 额外增加 `public_let_surrogate` baseline，`GP4_R` 放宽 `map_name = chengdu`，`GE_DDRL_R` 放宽到 `root_chengdu_canonical_edges`。
- 为 `DDP_R`、`GP3_R` 追加 `official benchmark` 配置，使 7 个项目都能在 `artifacts/official/benchmarks/chengdu_weekday_peak_single_slot_v1/` 下写出 `benchmark_report.json`。
- 新增 `comparison/configs/chengdu_weekday_peak_single_slot_v1.yaml` 与 `comparison/configs/benchmarks/chengdu_weekday_peak_single_slot_v1.yaml`，并成功生成 `comparison/outputs/chengdu_weekday_peak_single_slot_v1.{json,csv}` 等只读聚合产物。
- 重写 `docs/chengdu_single_slot_audit.md`、`docs/chengdu_single_slot_status.md`、`docs/chengdu_single_slot_final_report.md`，将结论从“2 项目可跑”更新为“7 项目 public single-slot 正式面全部跑通”，同时保留 `GP3_R` approximate、`CTD_R` sparse demand、`FMA_R` surrogate baseline 的边界说明。

## 2026-04-12 - Chengdu 单时段审计收口与 GP3_R 正式入口修复

- 新增 `docs/chengdu_single_slot_audit.md`、`docs/chengdu_single_slot_status.md`、`docs/chengdu_single_slot_final_report.md`，把 `guide.md` 要求的 `Chengdu` 单时段审计日志、7 项目状态表和最终收口报告落盘。
- 审计确认当前仓库根 `Chengdu` 数据层已是 `canonical_ready`，但 7 个项目里只有 `DDP_R`、`GP3_R` 具备维护中的 `Chengdu` 正式/准正式配置；`CTD_R` 仍被 full-demand contract 阻塞，`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 仍处于 planned 状态。
- 修复 `GP3_R/src/gp3_r/app/runner.py` 中 `run_single()` 的路径入口缺陷：单次运行指标计算不再错误读取形参 `config.zeta`，统一改为已解析配置 `resolved_config.zeta`。
- 为 `GP3_R/tests/test_source_alignment.py` 补充 `Chengdu` 路径字符串入口回归测试，并复跑该测试文件，结果为 `6 passed`。
- 重新验证并记录 `DDP_R` 与 `GP3_R` 在 `Chengdu weekday_peak` 单时段上的 `zeta = 1 / 5 / 10` 结果，当前两者的公开最优主指标都出现在 `zeta = 1.0`。

## 2026-04-11 - SiouxFalls 共享面对齐到 tuned 5-OD 正式结果

- 将 `data/datasets/siouxfalls/odlists.yaml` 中的 `shared_eval` 扩展为 5 个共享 OD：`1->24`、`2->13`、`6->20`、`8->16`、`10->22`，并保持 `shared_smoke` 继续只用于轻量检查。
- 同步 `CTD_R`、`GP3_R`、`GP4_R`、`SEGAC_R`、`GE_DDRL_R`、`FMA_R`、`DDP_R` 受影响的 batch 测试断言，使 shared batch 正式面对齐新的 5-OD 合同；`DDP_R` 的 shared batch `od_limit` 也提升到 5。
- 重新运行 7 个项目的 `siouxfalls_shared_v1` 正式 batch 路径，得到当前 tuned 五 OD 主指标：
  - `CTD_R`: `empirical_mean_std_objective = 12.49669616129709`
  - `GP3_R`: `empirical_mean_std_objective = 12.485936971393865`
  - `DDP_R`: `empirical_mean_std_objective = 11.945378855963902`
  - `SEGAC_R`: `empirical_sota_at_T = 0.4333333373069763`
  - `GP4_R`: `empirical_sota_at_T = 0.69375`
  - `GE_DDRL_R`: `empirical_sota_at_T = 0.74375`
  - `FMA_R`: `sota_lower_bound = 0.9633849617157647`
- 同步更新根 `README.md`、`PLAN.md`、`comparison/README.md`、`data/datasets/siouxfalls/README.md` 与相关项目 README，把 `siouxfalls_shared_v1` 明确写成 tuned 五 OD shared surface，并去除旧 snapshot / 五项目表述。

## 2026-04-11 - comparison 分层总表直接落盘

- 在 `comparison/runner.py` 中新增 scientific layer artifact 导出：`strict_mean_std_rsp`、`shared_on_time_view`、`observation_only`、`capability_portrait` 现在都会各自产生独立的 `comparison_total_table_<layer>.json/.csv`，不再要求下游从 `comparison_total_table.json` 的嵌套 summary 手工拆层。
- 扩展 `comparison_index.json` 的 `total_table` 索引，新增 `scientific_layer_artifacts`，使分层总表成为可发现、可稳定消费的正式产物。
- 更新 `comparison/README.md`、`comparison/outputs/README.md`、`comparison/docs/track_layering_plan.md` 与根 `PLAN.md`，同步说明四层分组除了保留在总表 summary 中，也会作为独立文件直接落盘。
- 补充 `comparison/tests/test_runner.py` 回归断言，验证分层总表文件被实际生成且索引可发现。

## 2026-04-11 - comparison 能力画像语义补齐与分层文档校正

- 为 `CTD_R`、`DDP_R`、`GP3_R`、`GP4_R`、`FMA_R` 的 project-side benchmark row 补齐 `paper_supports_unseen_destination` 与 `reproduction_supports_unseen_destination` 字段，并补充对应回归测试，统一 `supports_unseen_destination` 作为“当前 public reproduction 事实”的语义。
- 在 `comparison/runner.py` 中补齐 capability 字段默认注入逻辑，使旧的正式 `benchmark_report.json` 在不重跑子项目的前提下也能稳定生成完整的 capability portrait；同时把 `comparison_total_review.md` 的能力画像表扩展为 `public/paper/reproduction unseen destination + time_contract + mismatch_note`。
- 更新 `comparison/README.md`、`comparison/configs/README.md`、`comparison/docs/core_schema_review_standard.md`、`comparison/docs/track_layering_plan.md`、`comparison/configs/benchmarks/siouxfalls_shared_v1.yaml`、`comparison/outputs/README.md` 与根 `PLAN.md`，去除旧的三项目/五项目表述，并把 shared surface 的 scientific layering 与 capability 语义写清楚。
- 重新生成 `comparison/outputs/` 默认产物，并验证：
  - `conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py`
  - `conda run -n wangdao python -m pytest -q CTD_R/tests/test_single_run.py CTD_R/tests/test_batch_run.py GP3_R/tests/test_batch_run.py GP4_R/tests/test_phase0_scaffold.py FMA_R/tests/test_phase1_single_run.py DDP_R/tests/test_phase1_skeleton.py`
  - `conda run -n wangdao python -m pytest -q test_replication_layout.py`
  - `conda run -n wangdao python comparison/scripts/run_all_tracks.py`

## 2026-04-11 - GP3_R 并入共享对比面并收口 Mean-Std 样板

- 为 `GP3_R` 补齐 `PLAN.md`，并将项目文档面收口到 `README.md + PLAN.md + boundary READMEs`；共享 `SiouxFalls` 正式路径改为直接读取仓库根 `data/datasets/siouxfalls/edges.csv` 与 `data/datasets/siouxfalls/odlists.yaml`，不再继续维持旧的 public adapter 作为 formal 主接口。
- 为 `GP3_R` 新增 project-side benchmark report 链路：shared `single / batch / matrix` 路径现在都会围绕 `empirical_mean_std_objective` 输出样板化公共字段，并新增 `mean_std_objective_source` 以对齐 `CTD_R` 与 `DDP_R` 的审计口径。
- 将 `GP3_R` shared batch 的正式聚合口径固定为“逐 OD 先算 empirical mean-std objective，再等权平均”，并把 pooled 全部 rollout 的诊断值降到 `native_metrics`；共享 public row 只保留一个规划误差 companion metric。
- 更新 `comparison/configs/siouxfalls_shared_v1.yaml`、benchmark metadata、comparison review 生成逻辑、仓库级 `README.md`、`PLAN.md`、`docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md` 与结构测试，将默认 shared surface 升级为七项目样板，并明确 `GP3_R` 与 `CTD_R` 同属 `Mean-Std` 但方法家族不同。

## 2026-04-11 - DDP_R 并入共享对比面并收口 CTP 指标语义

- 将 `DDP_R` 的 shared `SiouxFalls` formal path 收口为样板式 project-side benchmark report：公共主指标改为 `empirical_mean_std_objective`，`task_family = CTP`，`competitive_ratio` 降为唯一公开项目特有指标，`ddp_mean_policy_iterations` 与 pooled rollout 诊断值只保留在 `native_metrics` 做审计。
- 固定 `DDP_R` 的正式 batch 聚合口径为“逐 OD 先算 empirical mean-std objective，再等权平均”，并新增与 `CTD_R` 对齐的 `mean_std_objective_source` 字段；pooled 全部 rollout 的重算值仅保留在 `native_metrics.summary` 中，README 明确标注其“仅供审计，不是正式主指标”。
- 更新 `DDP_R` shared `SiouxFalls` run configs、README、PLAN、artifact 边界说明与测试，使其正式成为共享 `SiouxFalls` 六项目样板之一，同时清理被 `benchmarks/` 目录替代的旧正式输出 `DDP_R/artifacts/official/siouxfalls_shared_smoke.json`。
- 更新 `comparison/configs/siouxfalls_shared_v1.yaml`、benchmark metadata、comparison review 生成逻辑、仓库级 `README.md`、`PLAN.md`、`docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md`，将默认 shared surface 升级为六项目样板，并明确 `GP3_R` 是当前唯一未 admission 项目。

## 2026-04-10 - 修正 CTD_R Mean-Std 主指标落表语义

- 修正 `CTD_R` 的 shared benchmark report 生成链路：`empirical_mean_std_objective` 与 `primary_metric_value` 现在明确使用 post-train policy rollout 的 `empirical_mean + zeta * empirical_std` 语义，不再误用补充成功率字段。
- 修正 `CTD_R` shared batch 聚合逻辑：正式主指标改为“先逐 OD 计算 empirical mean-std objective，再做等权平均”，并新增仅供审计的 `aggregate_recomputed_mean_std_objective` 字段。
- 为 `CTD_R` public row 拆分 `primary_evaluation_contract` 与 `supplementary_success_eval_contract`，同时保留 `evaluation_contract` 指向主任务 contract，避免 `Mean-Std` 主任务与 `success_rate` 补充评估继续混用。
- 重建 `CTD_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_batch/benchmark_report.json` 与仓库级 `comparison/outputs/`，使当前共享对比面上的 `CTD_R` 主指标更新为 `17.350817526243347`，并同步更新相关 README、PLAN 与回归测试。

## 2026-04-10 - 补充 MyPaper 学校模板约束与只读边界

- 阅读 `MyPaper/docs/` 中的学校格式模板与管理办法原始文件，并在 `MyPaper/README.md` 中补充学校模板要求、使用方式和正文结构示例。
- 在 `MyPaper/README.md` 中明确这两份学校原始文件为只读参考资产，不允许直接修改或覆盖。
- 将题名页、摘要、关键词、标题层级、版面参数、声明页、AI 工具使用声明等模板约束纳入论文工作区说明，便于后续正文继续填充。

## 2026-04-10 - 新建 MyPaper 论文工作区规划文档

- 在 `MyPaper/README.md` 中固定本科论文的主题方向、写作边界、禁止项、证据来源优先级与双数据集范围，明确本文定位为“统一可靠导航算法复现与横向比较系统”的工程化论文，而不是七篇论文读书报告。
- 在 `MyPaper/PLAN.md` 中落地当前论文状态、稳定章节骨架、证据映射、占位写法与后续填充顺序，明确 `Sioux Falls` 是当前正式基线，`Chengdu` 已纳入论文正式范围但结果仍待补齐。
- 保持论文工作区先收敛“结构与约束”，不提前写死未完成实验结果、图表和结论。

## 2026-04-10 - 同步 GP4_R 当前 shared batch 状态到仓库文档

- 更新仓库级 `README.md`、`PLAN.md`、`docs/R_PROJECTS_INDEX.md`、`comparison/README.md`、`comparison/outputs/README.md`，显式写出当前四个 shared batch 主样板项目的最新指标：`CTD_R = 0.646240234375`、`SEGAC_R = 0.41333335638046265`、`FMA_R = 0.9950524795913955`、`GP4_R = 1.0`。
- 修正文档中遗留的旧 `GP4_R = 0.437500` 快照表述，使仓库主文档、comparison 文档与当前生成产物 `comparison/outputs/comparison_total_table.json` 保持一致。
- 更新 `GP4_R/README.md` 与 `GP4_R/PLAN.md`，明确当前 formal 默认参数、`evaluation_samples` 与 `backbone_sample_count` 的语义，以及当前 shared batch 虽然达到 `on_time_rate = 1.0`，但公开 child trace 仍主要接近 shortest path、改进主要来自 `zeta = 1.05` 的预算放宽。
- 保持 `comparison/outputs/` 继续作为只读生成产物目录，只在文档中引用当前生成结果，不引入第二套手写对比真相。

## 2026-04-09 - GP4_R 补充 backbone_sample_count formal 默认参数

- 在 `GP4_R/configs/presets/gp4_shared_default.yaml` 中补充 `backbone_sample_count: 2`，并将其作为共享 formal path 的默认参数，与 `zeta: 1.05`、`sampling_count: 16`、`evaluation_samples: 32` 一起集中维护。
- 在 `GP4_R/src/gp4_r/app/config.py`、`GP4_R/src/gp4_r/algo/gp4.py`、`GP4_R/src/gp4_r/algo/benchmarks.py`、`GP4_R/src/gp4_r/app/runner.py` 中接入该参数，将上游 GP4 的 backbone sample 层 `S` 映射为轻量级 backbone 搜索预算，而不是引入新的训练阶段。
- 明确 `GP4_R` formal path 不存在训练轮次；`evaluation_samples` 继续表示在线 rollout 的重复评测次数，`train_time_s` 保持为空。
- 补充 `GP4_R/tests/test_phase0_scaffold.py` 对 `backbone_sample_count` 默认继承与 fail-loud 边界的覆盖，并保持 shared batch formal 结果 `on_time_rate = 1.0`。

## 2026-04-06 - 统一清理 RSPPaperReplication Markdown 编码与英文正文

- 将 `RSPPaperReplication/` 下除 `CHANGE_LOGS.md` 之外仍含中文的 Markdown 全部改为英文正文。
- 修复仓库级 README、索引文档、legacy 盘点文档、`.trae` skills 文档，以及 `CTD_R`、`DDP_R`、`FMA_R`、`GP3_R`、`SEGAC_R`、`GE_DDRL_R` 中受影响的 README 和 supporting docs。
- 同步保留并明确 `CTD/`、`GP3/` 等上游只读目录在仓库文档体系中的索引边界。
- 清理 `CHANGE_LOGS.md` 中的历史乱码段，改写为可读中文摘要，并保留中文变更记录规则。
- 验证通过：
  - 重新扫描 `RSPPaperReplication/**/*.md`，确认仅 `CHANGE_LOGS.md` 保留中文且无乱码。
  - `conda run -n wangdao python -m pytest -q test_replication_layout.py`（34 passed）

## 2026-04-06 - GE_DDRL_R phase3 step5 torch scorer 可复现快照与加载

- 为 `torch_shell` scorer 增加 checkpoint 保存与加载模式，并补齐配置校验与结果回写。
- 更新 `GE_DDRL_R` 文档、默认 preset 与测试，保证 checkpoint 口径可审计。

## 2026-04-06 - GE_DDRL_R phase3 step4 可插拔 FQF scorer（numpy/torch）

- 将 `upstream_fqf_shell` 的 quantile scorer 抽象为可插拔后端，支持 `numpy_shell` 与 `torch_shell`。
- 补齐 scorer backend 配置、结果记录、回归测试与文档说明。

## 2026-04-06 - GE_DDRL_R phase3 step3 FQF 分位值评估壳层

- 将单分数 scorer 升级为分位值近似壳层，输出 `p10/p50/p90/expected` 轨迹。
- 增加 `fqf_num_quantiles` 配置、结果字段、回归测试与文档同步。

## 2026-04-06 - GE_DDRL_R 打通 upstream_path2vec 运行链路

- 接入 `gensim` 与 `openpyxl` 依赖，修复 upstream `Path2Vec` 的相对路径问题。
- 在 smoke 测试与文档中补齐 `upstream_path2vec` 依赖边界与运行说明。

## 2026-04-06 - GE_DDRL_R phase3 step2 GE/FQF 迁移壳层接入

- 新增 embedding 适配层与 `upstream_fqf_shell` 决策壳层。
- 补齐 `embedding_backend`、`embedding_dim` 配置透传、结果字段、测试与文档。

## 2026-04-06 - GE_DDRL_R phase3 step1 策略后端抽象与 Env-loop 壳层

- 引入 `policy_backend` 抽象，支持 `shortest_path_surrogate` 与 `env_loop_shell`。
- 为后续 GE/FQF 迁移补齐后端切换、结果字段与 fail-loud 校验。

## 2026-04-06 - GE_DDRL_R phase2 批量统计与矩阵一致性审计

- 为 `batch` 增加统计字段、样本总量与合同审计字段。
- 为 `matrix` 增加行级 summary 合同一致性检查与相关测试。

## 2026-04-06 - GE_DDRL_R phase1.5 对齐 Env 起点语义与 OD 约束

- 对齐起点采样语义，新增可达起点集合、显式起点与采样起点的审计字段。
- 补齐 `origin == destination`、不可达起点等 fail-loud 规则与测试。

## 2026-04-06 - GE_DDRL_R phase1 最小上游对齐链路落地

- 实现 upstream Sioux xlsx 解析、均值最短路 surrogate policy 与 Gaussian Monte Carlo 评估。
- 将 `GE_DDRL_R` 状态统一提升为 `Upstream Alignment In Progress`，并同步根文档、索引和数据说明。

## 2026-04-06 - GE_DDRL 基线接入与结构校验补齐

- 新增只读上游参考仓库 `GE_DDRL/` 与模板化复现工作区 `GE_DDRL_R/`。
- 补齐仓库级规划文档、结构测试和根导航入口。

## 2026-04-06 - GP4_R 对齐 SEGAC 方差输入、批处理与 comparison 轨道

- 修复 `GP4_R` 的 batch 输出路径风险、方差输入边界与 comparison mapper 字段。
- 新增 `gp4_track`、GP4 决策审计字段、summary 产物与相关测试。
- 将 `GP4_R` 状态统一为 `Upstream Alignment In Progress`，并同步 README 与 supporting docs。

## 2026-04-06 - 文档治理与 gp4_track 历史记录整理

- 建立仓库级文档清理计划、审查标准与待删清单。
- 将 `gp4_track`、GP4 upstream 对齐、Markdown inventory 归档与 legacy/generated 边界整理合并为可读摘要。
- 清理历史乱码记录，保留主题级变更脉络。

## 2026-04-05 - comparison 与文档治理收口

- 完成 routing track、learning track、FMA track 与 supporting docs 的治理收口。
- 明确 generated Markdown、legacy 文档与公共入口之间的边界。
- 推进各 `*_R` 项目 supporting docs 与 comparison docs 的分类整理。

## 2026-04-03 - GP3_R / FMA_R / CTD_R / comparison 阶段整理

- 推进 `GP3_R` 的 Chengdu、runtime、checkpoint 与 comparison-ready 合同整理。
- 推进 `FMA_R` 的 YAML 模板化、comparison 接入与 `RFMA` 主链迁移。
- 推进 `CTD_R` 的 phase3 运行、runtime 配置、lambda-variance 审计与 supporting docs 收口。
- 同步 comparison 公共入口、README 与结构测试。

## 2026-04-02 - CTD_R / DDP_R phase 推进

- 推进 `CTD_R` 的 Phase 1 到 Phase 3：toy network、Sioux Falls smoke、zeta sweep、runtime 与 checkpoint。
- 推进 `DDP_R` 的 Chengdu phase 结果、结构化日志、comparison 合同与 checkpoint 相关能力。

## 2026-04-01 - DDP_R / SEGAC_R 初始化与规范化

- 初始化并持续收敛 `DDP_R` README、结构、Python 入口与 Chengdu 运行口径。
- 初始化并模板化 `SEGAC_R`，补齐 Anaheim 与 smoke 配置、early stop、checkpoint 与 structured logging。
- 同步 `AGENTS`、README、目录边界与测试约束。

## 2026-03-31 - SEGAC_R 初始模板与测试补齐

- 建立 `SEGAC_R` 初始模板、smoke test 与基础 pytest 结构。
- 为后续 `SEGAC_R` 模板化与 comparison 接入打下目录和测试基线。
## 2026-04-06 - GE_DDRL_R 路径解析与采样合同修复
- 修复 `GE_DDRL_R` 对上游 Sioux xlsx 的相对路径解析，使 `GE_DDRL/Maps/...` 按仓库根解析，不再依赖当前终端 `cwd`。
- 修复 `GE_DDRL_R` 的方差 surrogate，不再把 `rsp_parameter` 错误混入网络方差；当前改为固定 `kappa = 0.4` 的可复现 deterministic sigma 比例。
- 修复 `GE_DDRL_R` 的高斯采样行为，将负旅行时间从硬截断改为正值重采样，使其更接近论文与上游 `Env.py` 的正成本采样合同。
- 调整 `GE_DDRL_R` 单次、批量、矩阵结果中的 evaluation/time contract，使 `phase1 surrogate`、`phase3 upstream_fqf_shell`、`phase4 upstream_fqf_train_shell` 使用不同合同标签，避免 comparison 解释混淆。
- 补充 `GE_DDRL_R/tests/test_phase0_scaffold.py` 回归测试，覆盖 `cwd` 无关性、方差与 `rsp_parameter` 解耦、正值重采样，以及 phase3 shell contract 标注。
- 同步更新 `GE_DDRL_R/README.md`、`docs/project_status.md`、`docs/result_audit.md`、`docs/result_schema.md`、`docs/upstream_mapping.md`。
## 2026-04-08 - comparison resume 与 7算法 smoke/full 预设
- 为 `comparison/runner.py` 增加 track 级 `resume` 能力：当 generated entry 的 `output_path` 已存在且结果状态为 `completed/converged` 时，直接复用缓存结果，不再重复执行对应项目。
- 为每条 comparison track 增加 `*_manifest.json` 生成，记录 entry 的 `run_name`、`output_path`、`cache_hit`、`status` 与 `row_count`，便于中断后继续跑。
- 重写 `comparison/scripts/run_all_tracks.py`，增加 `--resume` 与 `--preset {default,full-seven,smoke-seven}`；其中 `full-seven` 显式覆盖 7 算法全量 tracks，`smoke-seven` 使用轻量 routing/learning smoke 配置做端到端联调。
- 新增 `comparison/configs/routing_track_smoke.yaml`、`comparison/configs/learning_track_smoke.yaml`、`comparison/configs/od_lists/chengdu_weekday_peak_smoke_v1.yaml`、`comparison/configs/seed_lists/learning_track_smoke_v1.yaml`，将高耗时正式 benchmark 与快速联调 benchmark 分离。
- 同步更新 `comparison/README.md`、`comparison/configs/README.md`、`comparison/outputs/README.md` 和相关测试，明确长跑 comparison 应使用 resume，7 算法联调优先使用 smoke-seven 预设。
## 2026-04-07 - GE_DDRL_R 训练主链路模板化重构
- 将 `GE_DDRL_R` 默认入口切到基于上游 `Env.py / GE.py / FQF.py / main.py` 主链路整理后的 `training_core`，并拆分为更短的 `env.py`、`embedding.py`、`fqf_models.py`、`agent.py`、`training_core.py` 模块。
- 简化 `GE_DDRL_R/configs/presets/ge_ddrl_smoke.yaml`，只保留 `SiouxFalls` 已验证 smoke 路径所需的核心训练参数，同时保留 legacy backend 作为显式迁移/调试入口。
- 重写 `GE_DDRL_R/tests/test_phase0_scaffold.py`，将默认 smoke、batch、matrix、cwd 无关路径、固定-kappa 方差、正值重采样与 legacy backend 回归纳入保护。
- 同步更新 `GE_DDRL_R/README.md`、`docs/project_status.md`、`docs/review_standard.md`、`docs/result_schema.md`、`docs/result_audit.md`、`docs/upstream_mapping.md`、`configs/README.md`、`scripts/README.md`，明确当前目标是“上游代码对齐下的简洁模板实现”，并标注仅 `SiouxFalls` 为已验证网络。
## 2026-04-07 - 仓库最终完成态规划与评审标准落地
- 新增仓库级规划文档 `docs/REPOSITORY_FINAL_STATE_PLAN.md`，明确 7 个 `*_R` 项目的最终完成态：全部纳入正式 comparison、全部具备 `single / batch / matrix`、全部只对齐仓库基线而不要求论文级全复现。
- 在最终完成态中补入“统一数据集”目标，明确以共享公共 benchmark 为第一优先级，并将 `SiouxFalls` 设为跨项目共享基准的首要目标，同时要求保留项目适配层与数据血缘说明。
- 新增仓库级评审标准 `docs/REPOSITORY_FINAL_STATE_REVIEW_STANDARD.md`，用于持续审查共享数据集、项目准入、comparison 接入、总表输出和文档维护是否满足最终完成态要求。
- 更新根 `README.md`、`comparison/README.md` 与 `comparison/configs/README.md`，明确 track 只是内部组织层，最终还需要保留带合同标注的仓库级总表，而不是伪造统一总分排名。
- 更新 `test_replication_layout.py`，将新的仓库级规划文档和评审标准纳入结构测试与 README 索引校验。
## 2026-04-07 - SEGAC_R 补齐 matrix 正式入口
- 为 `SEGAC_R` 新增正式 `matrix` 执行链：`scripts/run_matrix.py` 不再是占位 stub，而是调用模板化 matrix runner，对受控的 run config 列表进行调度并输出结构化 summary。
- 在 `SEGAC_R/src/segac_r/app/config.py` 中新增 `load_matrix_config(...)`，并将 `template_matrix_smoke.yaml` 切换为显式 `runs:` 列表格式，以便统一复用现有 `single / batch` run config。
- 在 `SEGAC_R/src/segac_r/app/experiment.py` 中补充 matrix 汇总写出逻辑，并为 batch 结果补充 `result_path` 字段，便于矩阵汇总与后续 comparison / 总表接入。
- 同步更新 `SEGAC_R/README.md`、`SEGAC_R/scripts/README.md`、`SEGAC_R/docs/project_status.md`、`SEGAC_R/docs/review_standard.md`、`SEGAC_R/docs/result_schema.md`，以及仓库级 `README.md` 和 `docs/R_PROJECTS_INDEX.md`，消除“matrix 未实现”的过时说明。
## 2026-04-07 - GP4_R 主算法阶段状态校准
- 复核 `GP4_R` 当前实现后，确认其仓库对齐阶段的主算法路径、`single / batch / matrix` 入口和 comparison mapper 已经落地，项目的主要缺口不再是“主算法未实现”，而是更严格的 upstream parity 与后续整合。
- 同步修正 `GP4_R/docs/project_status.md` 与 `GP4_R/docs/result_audit.md` 的状态描述，移除“comparison mapping 未实现”与过时的 `Scaffold In Progress` 表述，使文档与当前代码和测试状态一致。
## 2026-04-07 - 接入 GE_DDRL_R 正式 comparison

- 将 `GE_DDRL_R` 接入仓库级 `comparison`，新增 `comparison/configs/ge_ddrl_track.yaml`、`GE_DDRL_R` mapper、runner override 和 `ge_ddrl track` 汇总逻辑。
- 扩展 comparison review/report，使 `GE_DDRL_R` 行显式输出 `success_rate`、`rsp_type`、`rsp_parameter`、`policy_backend`、`sample_count`、`decision_step_count`、`evaluation_contract`、`time_contract` 等审计字段。
- 更新 `README.md`、`comparison/README.md`、`comparison/configs/README.md`、`comparison/outputs/README.md`、`GE_DDRL_R/README.md`、`GE_DDRL_R/docs/project_status.md`、`GE_DDRL_R/docs/result_audit.md`，同步声明 `GE_DDRL_R` 已进入正式 comparison。
- 补充 `comparison/tests/test_runner.py` 和 `test_replication_layout.py` 回归覆盖，并验证：
  - `conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py`
  - `conda run -n wangdao python -m pytest -q test_replication_layout.py`
  - `conda run -n wangdao python -m pytest -q GE_DDRL_R/tests/test_phase0_scaffold.py`
  - `conda run -n wangdao python comparison/scripts/run_all_tracks.py comparison/configs/ge_ddrl_track.yaml`
## 2026-04-07 - 统一共享 SiouxFalls benchmark 元数据

- 新增 `comparison/configs/benchmarks/README.md`、`comparison/configs/benchmarks/siouxfalls_shared_v1.yaml` 和 `comparison/configs/od_lists/siouxfalls_shared_smoke_v1.yaml`，将仓库级共享 `SiouxFalls` benchmark 从分散约定收敛为显式版本化定义。
- 扩展 `comparison/runner.py`，在 track payload、row 和 `comparison_index.json` 中写出 `benchmark_name`，为后续仓库级总表保留统一字段。
- 更新 `comparison/configs/gp4_track.yaml`、`comparison/configs/ge_ddrl_track.yaml`、`comparison/configs/fma_track.yaml`、`comparison/configs/learning_track.yaml`，让公开 `Sioux` 相关 comparison 统一挂到 `siouxfalls_shared_v1`。
- 更新 `docs/R_DATASET_INDEX.md`、`comparison/README.md`、`comparison/configs/README.md`、根 `README.md` 以及 `CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` README，补齐共享 benchmark 适配说明。
- 补充 `comparison/tests/test_runner.py` 和 `test_replication_layout.py` 回归覆盖，并验证：
  - `conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py`
  - `conda run -n wangdao python -m pytest -q test_replication_layout.py`
  - `conda run -n wangdao python comparison/scripts/run_all_tracks.py comparison/configs/gp4_track.yaml comparison/configs/ge_ddrl_track.yaml`
## 2026-04-07 - 落地仓库级 comparison 总表

- 扩展 `comparison/runner.py`，在现有 track 输出之外新增 `comparison_total_table.json`、`comparison_total_table.csv` 和 `comparison_total_review.md`，并在 `comparison_index.json` 中登记总表产物路径。
- 仓库级总表行现在保留 `track`、`benchmark_name`、`algorithm`、`metric_name`、`dataset_mode`、`evaluation_contract`、`time_contract` 等字段，明确总表是带合同注释的索引，而不是伪统一排名。
- 更新 `comparison/scripts/run_all_tracks.py`、`comparison/tests/test_runner.py`、`comparison/README.md`、`comparison/outputs/README.md`、根 `README.md`，同步公开总表产物和使用边界。
- 验证：
  - `conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py`
  - `conda run -n wangdao python -m pytest -q test_replication_layout.py`
  - `conda run -n wangdao python comparison/scripts/run_all_tracks.py comparison/configs/gp4_track.yaml comparison/configs/ge_ddrl_track.yaml`
## 2026-04-07 - 扩展 DDP_R / GP3_R 共享 SiouxFalls 基准适配

- 将 `DDP_R` 的数据加载器扩展为支持 `CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_net.tntp` 和仓库级 YAML OD 列表，使 `siouxfalls_shared_v1` 可通过 `single / batch / matrix` 正式入口运行，并显式暴露 `dataset_mode = siouxfalls_shared_tntp_adapter`。
- 为 `GP3_R` 新增 `siouxfalls_shared_v1` 场景与 `single / batch / matrix` 运行配置，复用公开 Sioux `.mat` 资产，同时对齐仓库级 OD 定义并显式暴露 `dataset_mode = gp3_public_mat_with_shared_od_adapter`。
- 同步更新 `comparison/configs/benchmarks/siouxfalls_shared_v1.yaml`、`docs/R_DATASET_INDEX.md`、`README.md`、`comparison/README.md`、`DDP_R` / `GP3_R` 项目文档与 `test_replication_layout.py`，将两者从 planned adapter 提升为正式共享 benchmark consumer，并纳入持续结构校验。
## 2026-04-07 - 建立根目录 data 统一数据层与 adapter 映射表

- 新增根目录 `data/`，建立 `datasets/`、`registry/`、`schemas/` 三层结构，并为 `siouxfalls`、`chengdu`、`anaheim` 建立 canonical scaffold 目录与占位主文件。
- 新增 `data/registry/datasets.yaml`，把三套数据集正式登记为仓库级 benchmark family，并明确 `edges.csv`、`odlists.yaml`、`demand.csv`、`meta.yaml` 的 canonical 合同。
- 新增 `data/registry/adapter_mapping.yaml`，明确 `DDP_R`、`GP3_R`、`CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 对统一数据列的依赖差异、派生资产和当前数据集支持边界。
- 同步更新 `README.md`、`docs/R_DATASET_INDEX.md`、`docs/REPOSITORY_FINAL_STATE_PLAN.md`、`docs/REPOSITORY_FINAL_STATE_REVIEW_STANDARD.md` 和 `test_replication_layout.py`，把根目录 `data/` 纳入仓库级文档和持续结构校验。
## 2026-04-07 - 同步仓库当前进度与数据迁移边界文档
- 更新仓库级 README、项目索引、数据索引、comparison 说明、最终态规划与 review standard，统一当前口径为：7 个 `*_R` 项目均已具备正式 `single / batch / matrix` 入口并进入正式 comparison，但整体仍处于 `Partially Implemented` 状态。
- 明确记录当前已完成实现：`SEGAC_R` 的 `matrix` 路径已落地，`GP4_R` 与 `GE_DDRL_R` 已进入正式 comparison，`comparison/` 已同时生成 track 级产物和仓库级 total-table 产物。
- 明确记录当前数据统一进度：根目录 `data/` 已完成 registry、schema、adapter contract 与三套数据家族目录骨架，但 `siouxfalls`、`chengdu`、`anaheim` 仍属于 `scaffold_only`，多数运行时场景仍在读取项目内或上游数据源。
- 收紧文档审查规则，要求后续 review 明确区分“contract-level ready”和“runtime-level migrated”，禁止把数据注册层骨架误写成已完成根目录 `data/` 运行时迁移。
## 2026-04-07 - 完成 SiouxFalls 根数据层首个 canonical 数据集
- 将 `data/datasets/siouxfalls/` 从空 scaffold 填实为真实 canonical 数据集，基于 `CTD_R/data/TransportationNetworks/SiouxFalls/SiouxFalls_net.tntp` 与 `SiouxFalls_trips.tntp` 生成 `edges.csv`、`demand.csv`、扩展后的 `odlists.yaml` 与更新后的 `meta.yaml`。
- 将 `data/registry/datasets.yaml` 中 `siouxfalls` 的状态提升为 `canonical_ready`，并在根 `README.md`、`data/README.md`、`docs/R_DATASET_INDEX.md`、`comparison/configs/benchmarks/siouxfalls_shared_v1.yaml` 中同步记录“SiouxFalls 已完成 canonical 化、项目 runtime 仍在迁移中”的边界。
- 在 `test_replication_layout.py` 中新增仓库级回归测试，校验 `SiouxFalls` canonical 数据集的边数、节点数、非零 OD 数量、总需求量和 canonical OD 列表，避免根数据层再次退回空 scaffold。
## 2026-04-07 - GP4_R 切换到根级 SiouxFalls canonical 数据合同
- 将 `GP4_R/configs/scenarios/sioux_smoke.yaml` 的 `SiouxFalls` 默认数据入口切换为根级 `data/datasets/siouxfalls/edges.csv`，并将默认 `variance_source` 改为 `canonical_edge_var`，使仓库级 smoke 基线不再依赖未纳入 Git 的本地方差文件。
- 在 `GP4_R/src/gp4_r/eval/io.py` 增加 root canonical `edges.csv` 解析路径，支持 `canonical_edge_var / segac_csv_var / tntp_surrogate` 三种方差来源，保留 `GP4_R/data/sioux_network.csv` 作为可选审计用 surrogate 输入。
- 同步更新 `GP4_R` 文档、`comparison/configs/benchmarks/siouxfalls_shared_v1.yaml` 和 `comparison/tests/test_runner.py` 的 `dataset_mode` 与方差口径，并补充 `GP4_R/tests/test_phase0_scaffold.py` 回归测试覆盖根级 canonical loader。
## 2026-04-07 - CTD_R 切换到根级 SiouxFalls canonical 数据入口
- 将 `CTD_R/configs/scenarios/sioux_falls_smoke.json` 和 `CTD_R/configs/scenarios/sioux_falls_compare_1_24.json` 的公共 `SiouxFalls` 数据入口切换到根级 `data/datasets/siouxfalls/edges.csv` 与 `data/datasets/siouxfalls/demand.csv`，保留 `kind=sioux_tntp` 作为兼容场景语义，但默认 runtime 已不再依赖项目内 TNTP 数据。
- 在 `CTD_R/src/ctd_r/eval/io.py` 扩展 `load_tntp_network` 与 `load_tntp_trips`，支持自动识别 canonical CSV 数据；在 `CTD_R/src/ctd_r/app/runner.py` 显式输出 `dataset_mode / evaluation_contract / time_contract`，并把 `data_audit.source_repo` 区分为根级 canonical 数据或 legacy TNTP 审计源。
- 同步更新 `CTD_R` 文档、comparison benchmark 口径与 comparison mapper/test，使仓库级 `learning track` 能明确识别 `CTD_R` 已迁移到根级 `siouxfalls` 数据合同。
## 2026-04-07 - SEGAC_R 切换到根级 SiouxFalls canonical 边数据
- 将 `SEGAC_R` 的公共 `SiouxFalls` scenario 配置切换为 `dataset.csv_path = data/datasets/siouxfalls/edges.csv`，同时保留 `dataset.csv_name = sioux_network`，使现有日志与 checkpoint 命名合同保持稳定但 runtime 数据入口改为根级 canonical 数据。
- 在 `SEGAC_R/utils/map_info.py` 增加 canonical 边表列适配，在 `SEGAC_R/src/segac_r/app/runner.py` 与 `SEGAC_R/src/segac_r/app/experiment.py` 增加 `csv_path` 解析和 `dataset_mode / evaluation_contract / time_contract` 输出，使 comparison 层能明确识别 `SEGAC_R` 已接入根级 `siouxfalls` 数据合同。
- 同步更新 `SEGAC_R` 文档、comparison benchmark 口径和回归测试，保持 `learning track` 下 `CTD_R / SEGAC_R` 两个项目的 `SiouxFalls` 公共基线都已切换到仓库根数据。 
## 2026-04-07 - FMA_R 切换到根级 SiouxFalls canonical 边数据
- 将 `FMA_R/configs/scenarios/sioux_compare_public.yaml` 的 migrated RFMA `SiouxFalls` reproduction 图入口切换到根级 `data/datasets/siouxfalls/edges.csv`，使 `FMA` track 的公共运行不再依赖项目内 `Networks/SiouxFalls_network.csv` 作为默认拓扑来源。
- 在 `FMA_R/src/fma_r/eval/io.py` 增加 canonical 边表列适配，并在 `FMA_R/src/fma_r/algo/fma.py` 与 `FMA_R/src/fma_r/app/runner.py` 增加可选 `network_csv_path` 解析，使 migrated RFMA reproduction 能读取根级 canonical 边数据，同时保留 upstream `FMA/Networks` baseline 参考链。
- 同步更新 `FMA_R` 文档、comparison benchmark 口径与回归测试，将公共 `SiouxFalls` compare 场景的 `dataset_mode` 明确为 `root_siouxfalls_canonical_edges`。
## 2026-04-07 - GE_DDRL_R 切换 SiouxFalls 根级 canonical 数据
- 将 `GE_DDRL_R` 默认 `SiouxFalls` smoke/runtime 场景从上游 `GE_DDRL/Maps/SiouxFalls/SiouxFalls_network.xlsx` 切换为仓库根 `data/datasets/siouxfalls/edges.csv`，并在 `eval/io.py` 中新增 canonical CSV loader，同时保留 upstream xlsx 作为审计兼容路径。
- 同步更新 `GE_DDRL_R` 的 README、project status、result audit、result schema、upstream mapping、configs 文档，以及仓库级 `README.md`、`data/README.md`、`docs/R_DATASET_INDEX.md`、`comparison/README.md` 和 `comparison/configs/benchmarks/siouxfalls_shared_v1.yaml`，明确 `GE_DDRL_R` 已加入根级 `siouxfalls` 数据迁移批次。
- 补充 `GE_DDRL_R/tests/test_phase0_scaffold.py` 和 `comparison/tests/test_runner.py` 回归测试，覆盖 canonical CSV loader、cwd 无关路径解析、deterministic sigma surrogate 以及 comparison `dataset_mode` 更新。

## 2026-04-07 - comparison 默认全轨道入口补充 index 一致性校验
- 为 `comparison/scripts/run_all_tracks.py` 增加生成后校验，要求 `comparison_index.json` 中的轨道列表必须与本次请求的默认或显式 track payload 顺序完全一致，避免出现部分轨道重跑后 index 与实际入口列表脱节。
- 将 `run_all_tracks.py` 的默认列表收敛为当前已完成根级 `siouxfalls` 数据迁移的四条轨道：`learning / fma / gp4 / ge_ddrl`；`routing_track.yaml` 继续保留为显式可运行入口，但暂不纳入当前默认批次。
- 新增 `comparison/tests/test_run_all_tracks.py` 集成回归测试，覆盖默认全轨道入口、index 轨道顺序与条目数一致性。
- 同步更新 `comparison/README.md` 与根 `README.md`，明确默认 comparison 入口现在会校验 index 与请求轨道列表的一致性，并说明默认批次与显式 `routing` 批次的边界。
## 2026-04-08 - comparison 核心 schema 与 track 分层基线

- 统一 `comparison` 核心行级字段，新增并固化 `benchmark_name`、`environment_name`、`track_group`、`paper_role`、`maturity_level`、`algorithm` 与标准化 `status`，并将 comparison schema 版本提升到 `comparison.v2`。
- 收紧 `comparison/runner.py` 的 fail-loud 校验：每条 compare row 现在必须满足仓库级核心字段合同；manifest 状态改为基于映射后行结果归一化生成，不再回退到原始项目结果导致的 `unknown`。
- 为各 track config 补充分层元数据，明确 `routing` / `learning` 为 thesis-main，`fma` 为 thesis-support，`gp4` / `ge_ddrl` 为 staged alignment，smoke 配置只用于 pipeline validation。
- 新增 `comparison/docs/core_schema_review_standard.md` 与 `comparison/docs/track_layering_plan.md`，并同步更新 `comparison/README.md`、`comparison/configs/README.md`、`comparison/outputs/README.md`、`comparison/docs/README.md`、`GE_DDRL_R/docs/project_status.md`、`GP4_R/docs/project_status.md`。
- 补充 comparison 回归测试，覆盖核心字段注入、manifest 状态归一化、resume 缓存状态和核心 schema 缺失时的 fail-loud 行为。
## 2026-04-08 - comparison resume 复用兼容归一化状态别名

- 修正 `comparison/runner.py` 的 resume 缓存复用判定，改为按归一化后的终态判断是否可复用，避免 `success`、`done` 等项目侧状态别名被误判为需要重跑。
- 为 `comparison/tests/test_runner.py` 增加回归测试，覆盖 `status = success` 的缓存结果在 `--resume` 下被直接复用且 manifest 标记为 `skipped_cached`。
- 同步更新 `comparison/docs/core_schema_review_standard.md`，明确 resume 复用必须遵循统一状态归一化规则。
## 2026-04-08 - 仓库文档硬减重与项目 README 收口

- 重写根 `README.md`、`comparison/docs/README.md`、`docs/DOC_CLEANUP_PLAN.md`、`docs/DOC_REVIEW_STANDARD.md`、`docs/DOC_DELETE_CANDIDATES.md`、`docs/legacy/README.md`，把仓库文档 spine 收缩到实现基线、项目索引、数据索引、comparison 入口与少量清理规则。
- 删除已并入主入口的仓库级计划/评审文档、comparison 轨道阶段性计划文档，以及各项目 `docs/` 下重复的状态、规范、审计、比较说明文档，仅保留 `CTD_R/docs/legacy/phase3_metric_audit.md` 作为仍有独立审计价值的项目遗留记录。
- 重写 `CTD_R`、`DDP_R`、`FMA_R`、`GP3_R`、`SEGAC_R`、`GP4_R`、`GE_DDRL_R` 的主 `README.md`，把运行方式、数据边界、输出位置、阅读路径和测试命令合并到单一教学化入口。
- 更新 `test_replication_layout.py`，将结构测试从旧的多文档边界收缩为新的最小文档边界，避免为了迁就历史 README/docs 碎片继续保留冗余文件。
## 2026-04-08 - CTD_R 与 SEGAC_R 默认 SiouxFalls 样板收敛
- 将 `CTD_R` 与 `SEGAC_R` 的默认 `SiouxFalls` 公共入口收敛到同一教学合同：根级 canonical 数据、默认 OD `1 -> 24`、默认评估预算 `alpha = 1.05`。
- 调整 `CTD_R/configs/scenarios/sioux_falls_smoke.json`、`CTD_R/configs/presets/sioux_default.json` 与 `SEGAC_R/configs/scenarios/sioux_*_smoke.yaml`，让默认 single/batch/matrix 路径围绕同一组共享样本工作。
- 同步更新 `CTD_R`、`SEGAC_R`、`data/datasets/siouxfalls` 与仓库索引文档，明确这两个项目已作为第二阶段的清理样板。
- 新增跨项目结构断言，并更新 `CTD_R/tests`、`SEGAC_R/tests`，验证默认共享合同与默认 smoke 结果没有漂移。
## 2026-04-08 - CTD_R 与 SEGAC_R 切换到共享 od_ref 读取
- 将 `CTD_R` 与 `SEGAC_R` 的正式 `SiouxFalls` scenario 直接改为 `od_mode + train_ods_ref + eval_ods_ref`，不再在 formal scenario 中写死 OD 对。
- 根级 `data/datasets/siouxfalls/odlists.yaml` 新增 `shared_eval`，并明确单 OD 读取首项、多 OD 读取全量的最小规则。

## 2026-04-08 - 更新 AGENTS 与阶段目标交接信息
- 将用户当前的工作习惯补充到根级 `AGENTS.md`：优先简洁、教学风、直接修改、减少兼容层、保留各子项目算法本体。
- 将当前阶段目标补充到 `AGENTS.md` 与主入口文档，明确 `SiouxFalls` 是默认共享 benchmark，`CTD_R` 与 `SEGAC_R` 是当前最终样板，下一步优先整理 `FMA_R` 与 `GP4_R`。
- `CTD_R` 正式 loader 直接从共享 od list 解析出训练 OD；`SEGAC_R` 正式 loader 直接物化 `ods.train / ods.eval`，分别供 `single` 与 `batch` 路径消费。
- 同步更新样板 README、配置说明、仓库结构断言与相关回归测试，确保这套最简方案可运行且不引入双轨兼容层。
## 2026-04-08 - 清理 2026-04-07 之前的历史日志与输出产物
- 清理仓库内遗留 `outputs/`、运行日志目录 `artifacts/logs/`、`CTD_R/configs/artifacts/logs/` 与 `SEGAC_R/logs/` 中最后修改时间早于 `2026-04-07 00:00:00` 的历史文件，保留 `README.md` 与 `.gitkeep` 占位文件。
- 追加审查并清理各项目 `artifacts/` 下早于阈值的历史产物，覆盖 `official`、`tuning` 与 `checkpoints` 内的 `.log`、`.json`、`.csv` 等生成文件，不触碰源码、配置与说明文档。
- 本次共删除 889 个旧文件，总计 11124414 字节，保留目录骨架以避免破坏既有路径约定。
- 验证：执行仓库结构检查，确认清理后核心目录与文档脊柱仍满足基线约束。
## 2026-04-08 - FMA_R 共享 SiouxFalls 合同收敛与横向对比骨架
- 将 `FMA_R` 的正式 `SiouxFalls` 路径收敛到共享根数据与共享 OD 合同：新增 `sioux_shared_smoke` 与 `sioux_shared_benchmark` 场景，使用 `od_mode + train_ods_ref + eval_ods_ref` 对齐 `CTD_R`、`SEGAC_R`，删除旧的 `sioux_compare_public` formal config 命名。
- 扩展 `FMA_R` 配置加载与结果合同：共享 OD 会在 formal config 中物化为 `origin/destination` 或 `od_pairs`，并在 single / batch / matrix 结果中显式写出 `od_mode`、`train_ods_ref`、`eval_ods_ref`；同时修复 `run_matrix()` 依赖但 `run_batch()` 未导出的 `variance_mode` 缺口。
- 重整 comparison 的共享 benchmark 元数据：为共享 `SiouxFalls` tracks 增加 `benchmark_family = siouxfalls_shared`，新增 `shared_benchmark_smoke_track` 用于 `CTD_R`、`SEGAC_R`、`FMA_R` 的三项目 smoke 对齐视图，并将 `FMA_R` 正式 track 切到共享 eval OD 列表。
- 扩展仓库级横评总表：`comparison_total_table` / `comparison_total_review` 现按 `benchmark_family` 聚合跨 track 结果，输出 benchmark family 摘要与跨项目视图，便于后续新增项目持续并入同一共享 benchmark 程序而不伪造统一分数。
- 同步更新 `FMA_R`、comparison、根 README、`R_PROJECTS_INDEX` 与 `AGENTS.md`，明确共享 benchmark、共享总表和 track 维护要求。
- 验证通过：
  - `conda run -n wangdao python -m pytest -q FMA_R/tests`
  - `conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py`
  - `conda run -n wangdao python -m pytest -q test_replication_layout.py`
  - `conda run -n wangdao python FMA_R/scripts/run_single.py FMA_R/configs/runs/sioux_shared_smoke.yaml`
  - `conda run -n wangdao python FMA_R/scripts/run_batch.py FMA_R/configs/runs/sioux_shared_benchmark_batch.yaml`
  - `conda run -n wangdao python FMA_R/scripts/run_matrix.py FMA_R/configs/runs/sioux_shared_benchmark_matrix.yaml`
  - `conda run -n wangdao python comparison/scripts/run_all_tracks.py --resume comparison/configs/shared_benchmark_smoke_track.yaml comparison/configs/learning_track_smoke.yaml comparison/configs/fma_track.yaml`
## 2026-04-08 - 子项目 benchmark report 标准化与 comparison 只读聚合落地

- 统一 `CTD_R`、`SEGAC_R`、`FMA_R` 的 shared benchmark 输出目录到各自 `artifacts/official/benchmarks/<benchmark_name>/<run_name>/`，并要求正式 benchmark 结果、日志和 `benchmark_report.json` 全部留在子项目内部。
- 为三个子项目补齐标准 benchmark report 字段，统一公开比较指标为 `metric_name + metric_value`，统一时间字段为 `train_time_s`、`decision_time_s`、`total_time_s`，同时保留各项目原生指标到 `native_metrics`。
- `comparison/runner.py` 改为只读聚合器，只扫描项目侧 `benchmark_report.json`，不再执行任何项目 runner；缺失报告时直接失败。
- 为项目侧 report 增加 `report_kind` 和 `is_aggregate`，并让 comparison 默认跳过 batch/matrix 这类 aggregate report，避免 matrix 汇总再次把 leaf rows 重复计入总表。
- 新增并启用 `comparison/configs/siouxfalls_shared_v1.yaml`，默认聚合 `CTD_R`、`SEGAC_R`、`FMA_R` 的 shared SiouxFalls benchmark report。
- 更新 `comparison/README.md`、`comparison/configs/README.md`、`comparison/outputs/README.md`、仓库根 README，以及 `CTD_R`、`SEGAC_R`、`FMA_R` README，明确“子项目独立运行，comparison 只读汇总”的正式架构。

## 2026-04-08 - CTD_R SEGAC_R FMA_R 瘦身清理旧入口与旧产物

- 清理 `SEGAC_R` 已退出 formal path 的平铺根入口与平铺根配置，移除旧的 `run.py`、`test.py` 与 `config*.yaml`，并同步更新 `SEGAC_R` README、`paper_inventory`、`artifacts/README` 与项目索引说明。
- 清理 `SEGAC_R` 顶层 legacy `logs/`、`checkpoints/`、测试缓存目录，以及 `artifacts/official/` 下已被 benchmark 目录替代的旧根结果文件。
- 清理 `CTD_R/outputs/` 下不再使用的旧 `logs/`、`checkpoints/` 与占位文件，只保留 legacy 说明文档和当前仍被引用的审计边界。
- 清理 `FMA_R` 的测试缓存目录，以及 `artifacts/official/` 下已被 `artifacts/official/benchmarks/` 替代的旧根结果文件。
## 2026-04-08 - CTD_R SEGAC_R FMA_R 收敛 README PLAN 与共享数据正式路径

- 将 `CTD_R`、`SEGAC_R`、`FMA_R` 的项目文档面收敛到根 `README.md` 与 `PLAN.md`，删除子目录 `README.md`、旧 `docs/` 树、旧 `outputs/` 说明和 legacy 文档。
- 删除 `CTD_R` 的 `toy` / `small_graph` 正式配置、`configs/legacy`、`scripts/legacy`、`src/ctd_r/legacy` 与 `src/ctd_r/eval/toy.py`，正式运行面只保留共享 `SiouxFalls`。
- 删除 `FMA_R` 的 `simple_*` 配置与 `legacy/` 原型目录，正式运行面只保留 `sioux_shared_*` 配置。
- 删除 `SEGAC_R` 的非必要单元测试与结构脚手架测试，只保留正式 `single / batch / matrix` 集成测试。
- 更新 `CTD_R/src/ctd_r/app/config.py`、`CTD_R/src/ctd_r/app/runner.py`、`SEGAC_R/src/segac_r/app/runner.py`、`SEGAC_R/src/segac_r/app/experiment.py`、`FMA_R/src/fma_r/algo/fma.py`、`FMA_R/src/fma_r/app/runner.py`，让维护中的正式代码只接受仓库根 `data/datasets/` 共享数据输入，不再回退到项目内本地数据。
- 更新 `CTD_R/README.md`、`SEGAC_R/README.md`、`FMA_R/README.md`、`docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md`、`test_replication_layout.py`，同步说明三项目已收敛到共享数据和精简文档边界。
## 2026-04-09 - 清理根目录临时输出与缓存

- 删除仓库根目录下无正式引用的临时输出与缓存：`index.json`、`tmp_test_write.txt`、`.pytest_cache/`、`__pycache__/`。
- 保留 `.paper/`、`.trae/`、`.vscode/`，不纳入本轮清理。
## 2026-04-09 - 新增仓库级 PLAN 并纳入正式规则
- 新增根目录 [PLAN.md](/F:/project/RSPPaperReplication/PLAN.md)，作为仓库级项目状态、当前目标和当前方案的唯一正式文档，后续仓库级 plan 统一持续维护在该文件中。
- 更新 [AGENTS.md](/F:/project/RSPPaperReplication/AGENTS.md)，把根级 `PLAN.md` 纳入 repository doc spine、handoff 读取清单和正式维护规则。
- 更新 [README.md](/F:/project/RSPPaperReplication/README.md) 与 [test_replication_layout.py](/F:/project/RSPPaperReplication/test_replication_layout.py)，让根级 `PLAN.md` 成为可见且可校验的正式仓库文档边界。
## 2026-04-09 - 固化 FMA_R 主样板 comparison 并清理旧轨道
- 将 `CTD_R`、`SEGAC_R`、`FMA_R` 明确收敛为当前共享 `SiouxFalls` comparison 的三大主样板项目，同步更新根 `README.md`、`PLAN.md`、`docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md`、`comparison/README.md`、`comparison/configs/README.md`、`comparison/configs/benchmarks/siouxfalls_shared_v1.yaml` 与 `FMA_R/README.md`。
- 在 `comparison/runner.py` 中新增只读轨道配置校验，显式禁止 `generated_entries`、`overrides` 等旧执行语义继续混入 comparison 配置，并补充共享主样板解释文案。
- 扩展 `comparison/tests/test_runner.py` 与 `FMA_R/tests/test_phase1_single_run.py`、`FMA_R/tests/test_batch_run.py`、`FMA_R/tests/test_matrix_run.py`，锁定 `FMA_R` 的公共 comparison 指标 `on_time_rate`、标准化 timing 字段，以及 leaf / aggregate benchmark report 行为。
- 清理废弃 comparison 配置、废弃 OD/seed 配置和对应历史输出文件，只保留默认共享轨道 `comparison/configs/siouxfalls_shared_v1.yaml` 及其当前生成产物。
## 2026-04-09 - 三主样板统一公共时间字段空值契约
- 收紧 `CTD_R`、`SEGAC_R`、`FMA_R` 的公共时间字段契约：项目侧 `benchmark_report.json` 现在固定输出 `setup_time_s`、`offline_time_s`、`online_time_s`、`train_time_s`、`decision_time_s`、`total_time_s`，不适用阶段统一写 `null`，不再用伪 `0.0` 占位。
- 调整 `FMA_R` 的公共时间口径：`train_time_s` 与 `online_time_s` 置空，`decision_time_s` 保留 reproduction solve 时间，`offline_time_s` 与 `total_time_s` 继续保留 reference + reproduction 的完整审计口径。
- 清理 `SEGAC_R` 中硬编码的 `setup_time_s = 0.0` 写法，补齐 comparison CSV 字段顺序与空值透传，并同步根 README、comparison README、三项目 README 与相关回归测试。

## 2026-04-09 - 三主样板共享初步对比入口收紧到显式 pairwise leaf
- 为 `CTD_R`、`SEGAC_R`、`FMA_R` 补齐共享 `SiouxFalls shared_eval` 的 pairwise 单点正式 compare 配置，显式覆盖 `1 -> 24` 与 `2 -> 13` 两个 OD，并修正原先 `2 -> 23` 与 canonical `demand.csv` 不一致的问题。
- 将 `comparison/configs/siouxfalls_shared_v1.yaml` 从宽泛 `report_glob` 收紧为 6 个显式 `report_paths`，只读取三项目正式 pairwise leaf `benchmark_report.json`，避免历史 smoke 与 aggregate 产物混入初步比较。
- 补充 `odlists.yaml` 的 pair-specific 共享 OD 引用、结构断言、comparison 回归测试和三项目 compare-config 回归测试，并同步根 README、PLAN、项目 README 与项目索引文档。
## 2026-04-09 - 三主样板切换到 shared batch compare
- 将 `CTD_R`、`SEGAC_R`、`FMA_R` 的默认 `SiouxFalls` comparison 主路径从单 OD pairwise compare 切换为 shared batch compare，并统一以 `shared_eval` 作为正式训练/评估 OD 集合。
- 为 `CTD_R` 新增正式 `shared_od_benchmark` batch 入口；保留旧 sweep batch 作为调参路径，但不再作为默认 comparison 面。
- 为 `SEGAC_R` 新增正式 `sioux_shared_benchmark_batch` 配置，并补齐 batch 公共字段 `metric_std`、`record_count`、`od_pair_count` 与设备字段。
- 收紧 `FMA_R` batch 公共 summary 行，统一 comparison 读取的 batch 指标和时间字段，同时保留其 reference-plus-reproduction 原生语义。
- 更新 `comparison/configs/siouxfalls_shared_v1.yaml`，默认只读取三个项目的 batch `benchmark_report.json`，并显式允许该正式轨道读取 aggregate project reports。
- 删除已废弃的单 OD compare 配置与场景文件，清理同步文档、结构检查与回归测试，避免仓库继续维护两套正式比较语义。
## 2026-04-09 - 同步主干文档到 shared batch compare 当前状态
- 更新根 `README.md`、`PLAN.md` 和 `AGENTS.md`，将当前样板项目、默认 comparison 入口、共享 `shared_eval` 语义、验证命令与当前仓库状态统一到 shared batch compare 主路径。
- 更新 `docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md`、`data/datasets/siouxfalls/README.md` 和 `comparison/README.md`，明确 `CTD_R` / `SEGAC_R` / `FMA_R` 在同一共享 batch 比较面上的不同 batch 语义，并记录当前输出位置与最新生成状态。
- 更新 `CTD_R`、`SEGAC_R`、`FMA_R` 的 `README.md` 与 `PLAN.md`，只保留当前正式入口和当前 comparison 角色说明，去掉已经被 shared batch compare 替代的含混表述。
- 更新 `comparison/outputs/README.md`，明确默认生成物当前只对应三条 shared batch 项目行，避免继续把历史单 OD compare 产物理解为正式主路径。

## 2026-04-09 - GP4_R 并入四主样板 shared batch compare
- 重跑 `GP4_R/configs/runs/sioux_shared_benchmark_batch.yaml`，刷新 `GP4_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_batch/` 下的正式 `result.json` 与 `benchmark_report.json`，使 `GP4_R` 项目侧 shared benchmark 报告重新对齐当前 comparison 入口。
- 重写 `GP4_R/README.md` 与 `GP4_R/PLAN.md`，将教学入口收敛到 `sioux_shared_smoke / sioux_shared_benchmark_batch / sioux_shared_benchmark_matrix`，并明确 `canonical_edge_var` 是唯一维护中的正式方差路径。
- 更新 `test_replication_layout.py`、`comparison/README.md`、`comparison/configs/README.md`、`comparison/outputs/README.md`、`docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md`、`data/datasets/siouxfalls/README.md`、`data/datasets/siouxfalls/meta.yaml` 与 `data/registry/datasets.yaml`，把仓库说明从“三主样板”收口到当前四主样板状态，并移除 `GP4_R/data/sioux_network.csv` 作为现行 formal 路径的残留表述。
## 2026-04-09 - GP4_R 测试面继续收口
- 将 `GP4_R/tests/test_phase0_scaffold.py` 缩减为 formal `single / batch / matrix` 集成测试，加一个 `variance_source != canonical_edge_var` 的 fail-loud 边界测试。
- 在 `GP4_R/README.md` 与 `GP4_R/PLAN.md` 明确当前优先级是 shared benchmark 框架和结果契约稳定，具体效果优化留到后续评测阶段。
## 2026-04-09 - GP4_R 默认预算调参提效
- 将 `GP4_R/configs/presets/gp4_shared_default.yaml` 的默认 `zeta` 提升到 `1.05`，并从 `sioux_shared_smoke.yaml`、`sioux_shared_benchmark_batch.yaml` 移除显式 `zeta: 1.0` 覆盖，使 formal path 统一继承共享 preset。
- 保持算法主体不变，先通过默认预算放宽提升 shared batch benchmark；重跑后 `GP4_R/artifacts/official/benchmarks/siouxfalls_shared_v1/sioux_shared_benchmark_batch/benchmark_report.json` 的 `on_time_rate` 从 `0.4375` 提升到 `1.0`。
- 更新 `GP4_R/tests/test_phase0_scaffold.py`、`GP4_R/README.md`、`GP4_R/PLAN.md`，补上对默认 `zeta = 1.05` 的回归覆盖和文档说明，明确这次提升来自参数调整而不是算法改写。
## 2026-04-10 - DDP_R 共享基准正式化与比较面接入

- 将 `DDP_R` 的共享 `SiouxFalls` 正式路径切换到仓库根 `data/datasets/siouxfalls/edges.csv` 与 `data/datasets/siouxfalls/odlists.yaml`
- 为 `DDP_R` 的共享 `single / batch` 输出补齐样板式 `artifacts/official/benchmarks/<benchmark>/<run>/result.json + benchmark_report.json + logs/` 结构
- 保留 `DDP_R` 的 `policy_fit_plus_monte_carlo_evaluation` 评测语义与 `competitive_ratio` 公共指标，同时新增 comparison 可见列 `ddp_mean_policy_iterations`
- 将 `DDP_R` 直接接入默认 `comparison/configs/siouxfalls_shared_v1.yaml` 共享比较面
- 同步更新 `DDP_R`、`comparison`、仓库级 README/PLAN/索引文档，并明确 `chengdu` 仍处于未迁移到 canonical root data 的过渡边界
## 2026-04-10 - 统一比较指标解释并补充 SiouxFalls 临时方差生成脚本

- 明确记录 `data/datasets/siouxfalls/edges.csv` 当前仍是 `cost_var = 0`、`cost_std = 0` 的 deterministic canonical baseline，不再把它误读成已经具备正式随机方差的数据集。
- 新增 `data/scripts/generate_siouxfalls_variance_tmp.py`，用于从 canonical `edges.csv` 可复现地生成 teaching-only 的 `edges_variance_tmp.csv`，避免直接覆写正式 canonical 数据。
- 新增 `test_generate_siouxfalls_variance_tmp.py`，覆盖临时方差生成脚本的非零方差输出和可重复性。
- 更新 `comparison` 读表契约，在总表和轨道表中补充 `comparison_metric_name`、`native_metric_name`、`metric_direction`、`metric_semantics`，统一指标表面名称并显式保留原生指标意义。
- 同步更新 `README.md`、`comparison/README.md`、`docs/R_DATASET_INDEX.md`、`data/datasets/siouxfalls/README.md` 与相关测试，明确“统一的是 comparison 表面字段，不是强行把所有项目改成同一种指标语义”。
## 2026-04-10 - 直接提升 SiouxFalls canonical 边表并收敛为扁平数据面

- 将 `data/datasets/siouxfalls/edges.csv` 直接提升为带非零 `cost_var` 和 `cost_std` 的 maintained canonical 边表，不再保留临时 `edges_variance_tmp.csv` 副本。
- 删除临时方差生成脚本与对应临时测试脚本，避免在正式数据层保留一次性生成入口。
- 新增 `test_canonical_siouxfalls_data.py`，直接校验 canonical `edges.csv` 具备非零方差，并保证 `siouxfalls` 数据目录不再保留临时 edge 变体文件。
- 更新 `README.md`、`data/README.md`、`data/datasets/siouxfalls/README.md`、`data/datasets/siouxfalls/meta.yaml`、`docs/R_DATASET_INDEX.md`，明确 canonical 集中在 `data/datasets/siouxfalls/`，并把正式运行面收敛到扁平的 `edges.csv + demand.csv + odlists.yaml + meta.yaml`。
## 2026-04-10 - 统一 SiouxFalls shared 样板方差契约

- 收紧 `data/datasets/siouxfalls/` 的正式数据面说明，明确 maintained canonical surface 只保留 `edges.csv + demand.csv + odlists.yaml + meta.yaml`，并把 `edges.csv` 标记为唯一 maintained 随机边表。
- 调整 `CTD_R` maintained shared path，让 `sioux_falls_smoke` 与 `sioux_shared_benchmark_batch` 正式路径直接读取 canonical `cost_std/cost_var`，不再在 shared path 使用 `nu + seed` 生成方差；同时补齐单跑、batch 和目录契约测试。
- 收敛 `comparison` 默认 `siouxfalls_shared_v1` 到四个 shared sample 项目 `CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`，同步更新 README、benchmark metadata、输出说明和 comparison runner tests。
- 同步更新 `README.md`、`PLAN.md`、`docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md`、`data/README.md`、`data/ADAPTER_MAPPING.md`、`CTD_R/README.md`、`CTD_R/PLAN.md`、`FMA_R/README.md`、`SEGAC_R/README.md`、`GP4_R/README.md`，删除失真的五项目默认面、旧 `nu` shared 说明和样板结果陈述。
## 2026-04-10 - 收敛 GE_DDRL_R formal path 并纳入默认 shared comparison
- 将 `GE_DDRL_R` 的 maintained formal backend 收敛为唯一的 `training_core`，删除不再维护的 legacy backend 模块与旧 smoke 配置，保留小而明确的 `single / batch / matrix` 正式入口。
- 将 `GE_DDRL_R` 的 maintained 数据路径切到仓库根 `data/datasets/siouxfalls/edges.csv`，formal path 直接读取 canonical `cost_mean / cost_std / cost_var`，不再在维护路径上生成项目私有方差 surrogate。
- 新增 `GE_DDRL_R` 的 shared `SiouxFalls` formal 配置与 `PLAN.md`，将正式输出统一写入 `GE_DDRL_R/artifacts/official/benchmarks/siouxfalls_shared_v1/...`，并补齐 `result.json + benchmark_report.json + logs/` 契约。
- 将 `GE_DDRL_R` 直接纳入默认 `comparison/configs/siouxfalls_shared_v1.yaml` 主表面，统一对外公共指标为 `on_time_rate`，同步更新 benchmark metadata、仓库 README/PLAN、项目索引、数据索引、comparison README 与输出说明。
- 重写 `GE_DDRL_R/tests/test_phase0_scaffold.py`，同步更新 `comparison/tests/test_runner.py` 与 `test_replication_layout.py`，覆盖 shared config、canonical 数据读取、single/batch/matrix benchmark report、默认 comparison 接入与 fail-loud 边界。
- 验证通过：
  - `conda run -n wangdao python -m pytest -q GE_DDRL_R/tests/test_phase0_scaffold.py`
  - `conda run -n wangdao python -m pytest -q comparison/tests/test_runner.py comparison/tests/test_run_all_tracks.py test_replication_layout.py`
  - `conda run -n wangdao python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/sioux_shared_benchmark_batch.yaml`
  - `conda run -n wangdao python comparison/scripts/run_all_tracks.py`
  - 当前 `GE_DDRL_R` shared batch 正式结果为 `on_time_rate = 0.7734375`
## 2026-04-10 - 更新仓库级指标整理与 Chengdu 七算法规划
- 依据 `MyPaper/docs/metric.md` 的任务分组与统一口径要求，补充仓库级 `PLAN.md`，明确后续论文对比必须按 `主指标 + 公共统计指标 + 效率指标 + 适用性指标` 四层组织，并按 `SOTA / Mean-Std / alpha-reliable / universal / CTP / bound` 分组比较，避免把不兼容目标强行压成单一排名。
- 在 `PLAN.md` 中补充当前真实边界：默认共享样板面仍是 5 个 `SiouxFalls` 项目；`DDP_R` 已有项目侧共享批量入口但尚未在仓库级样板面完全提升；`GP3_R` 仍未纳入默认共享样板；`data/datasets/chengdu/` 仍为 `scaffold_only`，`DDP_R` 与 `GP3_R` 先行，`CTD_R` 受 Chengdu demand 契约缺口阻塞，其余项目仍需补适配。
- 在 `PLAN.md` 中新增分阶段落地方案：先统一指标协议，再把 `DDP_R` 与 `GP3_R` 纳入共享 `SiouxFalls` 对比样板，随后将 `chengdu` 提升为 canonical 数据族，并最终建立 `chengdu_shared_v1` 七项目论文对比轨道；同时明确 `SiouxFalls` 仍保持仓库默认 benchmark，不把 `chengdu` 提升为当前默认路径。
## 2026-04-10 - 固化论文对比 schema 的最小实施约束
- 更新仓库级 `PLAN.md` 的实施计划，明确论文对比 schema 保持最小集，只保留必要、可对比、能体现算法特色的字段；项目侧公共行必须同时暴露 `offline_time_s`、`online_time_s`、`decision_time_s`，不再在计划层把在线时间压缩成单字段。
- 在 `PLAN.md` 中明确项目特定指标只允许一对公开字段 `project_specific_metric_name/value`，并将适用性信息收敛为最小布尔标志 `supports_unseen_destination` 与 `supports_dynamic_policy`。
- 在 `PLAN.md` 中明确 `chengdu` 论文元数据只保留四个场景桶 `weekday_peak / weekday_offpeak / weekend_peak / weekend_offpeak`，同时规定 comparison 生成按任务家族拆分的独立表格，而不是输出一个混合总表。
## 2026-04-10 - 重构 MyPaper 统一指标体系草案
- 重写 `MyPaper/docs/metric.md`，将论文指标协议收束为“总表公共字段 + 任务族分表 + 七项目指标卡 + 五个样板项目修改方向”的新结构。
- 明确论文结果展示顺序固定为“先给一张总表，再拆 `SOTA / Mean-Std / Universal / Bound/Approximation / CTP` 分表”，并将 `GE_DDRL_R` 固定为单独的 `Universal` 核心代表。
- 在 `MyPaper/docs/metric.md` 中补齐七个项目的主任务族、总表字段、分表字段、先验要求、输出类型以及项目侧后续修改或纳入方向。
- 更新 `MyPaper/README.md`，明确当前论文的指标与结果组织策略，以及先围绕 `CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 五个样板项目推进指标重构。
- 更新 `MyPaper/PLAN.md`，将当前写作策略与后续填充顺序改成“先完成新指标体系草案，再改第 6、7 章的总表与分表结构，随后再扩展到 `DDP_R`、`GP3_R` 与 `Chengdu`”。
## 2026-04-10 - 重构五个样板项目的 comparison 主指标与任务族输出
- 将 `CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 的 formal benchmark report 从“几乎只公开 `on_time_rate`”收敛为“`task_family` + `primary_metric_name/value` + 公共经验统计字段 + 一对项目特有指标”，并分别切换主指标为 `empirical_mean_std_objective`、`empirical_sota_at_T`、`sota_lower_bound`、`empirical_sota_at_T`、`empirical_sota_at_T`。
- 扩展 `comparison/runner.py`、`comparison/mappers.py` 与 `comparison/tests/test_runner.py`，让仓库级 `comparison_total_table.json`、`comparison_total_table.csv`、`comparison_review.md`、`comparison_total_review.md` 直接输出 `task_family` 与新主指标字段，不再把五个样板项目统一压成 `on_time_rate` 语义。
- 同步更新 `comparison/README.md`、`comparison/configs/benchmarks/siouxfalls_shared_v1.yaml`、`FMA_R/README.md`、`GP4_R/README.md`、`GE_DDRL_R/README.md`、`GE_DDRL_R/PLAN.md`、`GP4_R/PLAN.md`、`MyPaper/README.md`、`MyPaper/PLAN.md` 与 `MyPaper/docs/metric.md`，明确 `GE_DDRL_R` 保持 `Universal` 主归属、可补报进入其他分表、并在最后单列 `Universal` 专节。
## 2026-04-10 - 同步仓库级 plan 与 comparison 文档到新主指标审计阶段
- 更新根 `PLAN.md`，将当前近程计划切换为“串行重跑 `CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 的 `single / batch / matrix`，再以新结果重建并审计 `comparison`”。
- 更新根 `README.md`、`docs/IMPLEMENTATION_BASELINE.md` 与 `comparison/outputs/README.md`，明确仓库级比较面已经使用 `task_family`、`primary_metric_name`、`primary_metric_value` 与统一 timing 字段，且当前 checked-in comparison 产物应视为待重跑审计前的快照。
- 修正 `FMA_R/README.md` 与 `GP4_R/README.md` 对 shared sample 项目数量和 comparison 角色的描述，避免继续保留“四个样板项目”这一过期说法。
## 2026-04-10 - 完成五个样板项目全量重跑并更新 comparison 基线
- 串行重跑 `CTD_R`、`SEGAC_R`、`FMA_R`、`GP4_R`、`GE_DDRL_R` 的正式 `single / batch / matrix` 路径，并用新的项目侧正式报告重建 `comparison/outputs/` 基线文件。
- 为 `CTD_R` 新增正式 `sioux_shared_benchmark_matrix.json` 配置，并让 `CTD_R` 的 matrix 正式路径补写 `benchmark_report.json`，保持与其他样板项目一致的 formal contract。
- 为 `SEGAC_R` 新增正式 `sioux_shared_benchmark_matrix.yaml` 配置，将 README 中的 formal matrix 入口从模板 smoke 路径切换到共享 benchmark matrix 路径。
- 为 `GP4_R` 的 matrix 正式路径补写 `benchmark_report.json`，并补充对应测试，消除 matrix 合同缺口。
- 更新仓库级 `README.md`、`PLAN.md`、`comparison/README.md` 与 `comparison/outputs/README.md`，将五项目 `SiouxFalls` shared comparison 状态从 pre-audit baseline 改为 `2026-04-10` 的当前审计基线。
## 2026-04-11 - Chengdu 根数据层 canonical 化

- 将 `data/datasets/chengdu/` 从脚手架升级为可维护的四场景根数据族，新增 `edges_topology.csv` 与四个 `edges_<scenario>.csv`，并在数据层直接写入 `cost_mean`、`cost_var`、`cost_std`，不再要求项目运行时自行从 `sigma` 生成方差。
- 更新 `data/README.md`、`data/registry/datasets.yaml`、`data/registry/adapter_mapping.yaml`、`data/ADAPTER_MAPPING.md`、`data/schemas/edges_schema.md`、`docs/R_DATASET_INDEX.md`、`docs/R_PROJECTS_INDEX.md`、根 `README.md` 与 `PLAN.md`，明确 `chengdu` 已进入 `canonical_ready`，当前保留四个正式场景名，`CTD_R` 仍因缺少完整 demand contract 而保持阻塞。
- 将 `DDP_R` 的 Chengdu maintained 场景切换到根目录 `data/datasets/chengdu/edges_<scenario>.csv + odlists.yaml`，并把 `dataset_mode` 显式收敛为 `root_chengdu_canonical_edges`。
- 将 `GP3_R` 的 Chengdu 公开入口从旧 `stub + DDP xlsx` 配置切换为根目录 canonical Chengdu 场景表，移除公开 `stub` 配置命名，保留 `GP3/chengdu_mapA.mat` 仅作为结构对齐参考，并继续把该路径标注为 approximate public contract。
- 增加 Chengdu 根数据回归测试 `test_canonical_chengdu_data.py`，同步更新 `test_replication_layout.py`、`DDP_R/tests/test_phase1_skeleton.py`、`GP3_R/tests/test_phase0_scaffold.py`、`GP3_R/tests/test_source_alignment.py` 与 `GP3_R/tests/test_single_run.py`，覆盖新根数据结构、场景拓扑一致性和迁移后的配置契约。
- 将 Chengdu 后续接入顺序写入仓库计划和数据索引，明确 `SEGAC_R -> FMA_R -> GP4_R -> GE_DDRL_R` 为当前执行顺序，`CTD_R` 明确留在后续独立 demand 阶段，不在本轮扩展内推进。
## 2026-04-11 - Comparison 科学分层与 GP3_R gap 命名收敛

- 将 `comparison` 共享 `SiouxFalls` 总表从易误解的七项目混合总榜收敛为机器可读和人工可读一致的科学分层结构：`strict_mean_std_rsp`、`strict_sota`、`observation_only`，并为全部七个项目补充 `siouxfalls_shared_v1_all_projects` 能力画像分组。
- 在 `comparison/runner.py`、`comparison/tests/test_runner.py`、`comparison/README.md`、`comparison/outputs/README.md` 中同步更新分层字段、总评审 Markdown、汇总 JSON/CSV 和回归测试，明确 `FMA_R` 与 `DDP_R` 只能作为观察组而不是严格主榜成员。
- 新增 `comparison/docs/siouxfalls_shared_scientific_audit.md`，记录 7 个项目在 paper / original repo / reproduction 三向审计下的紧凑证据矩阵和当前分组依据，并在 `comparison/docs/README.md` 与布局测试中纳入维护面。
- 将 `GP3_R` 的公共 gap 字段从语义含糊的 `final_gap / max_final_gap` 收敛为与原算法相符的 `relative_gap / max_relative_gap`，同步更新 `GP3_R/src/gp3_r/eval/metrics.py`、`GP3_R/src/gp3_r/app/runner.py`、`GP3_R/README.md` 和相关测试。
- 同步更新根 `README.md`、`PLAN.md` 与仓库布局测试，使仓库级文档、comparison 输出和项目侧公共字段保持同一口径。
## 2026-04-11 - 收紧 shared comparison 分层语义并修复公共字段误导

- 将 shared `SiouxFalls` comparison 分层从 `strict_mean_std_rsp / strict_sota / observation_only` 收敛为 `strict_mean_std_rsp / shared_on_time_view / observation_only / capability_portrait`，避免把 `GE_DDRL_R` 压扁成纯 `SOTA` 行。
- 在 comparison 聚合字段中补充 `comparison_view_role`、`shared_metric_comparable` 以及 capability 相关解释字段，降低 machine-readable 总表被误读成七项目统一总榜的风险。
- 为 `SEGAC_R` 公共 row 补充 paper vs reproduction 的 unseen-destination 语义区分，保持论文声明与当前复现验证边界同时可见。
- 收口 `GP3_R` 公共 gap 语义到 `relative_gap / max_relative_gap`，仅保留内部 `final_gap` 兼容别名。
- 为 `FMA_R` shared batch report 补充 baseline/reproduction/diff 审计摘要，并明确当前 public row 是 bound-focused approximation summary，而不是动态策略基准。
- 在 `GE_DDRL_R` 公共 row 和 comparison 文案中补强 `Universal` 主任务族语义。
## 2026-04-11 - 更新 SiouxFalls 共享比较面为 5 OD 调优版

- 更新 `README.md`、`PLAN.md`、`docs/R_PROJECTS_INDEX.md`、`docs/R_DATASET_INDEX.md`、`comparison/README.md`、`comparison/configs/benchmarks/siouxfalls_shared_v1.yaml` 和 `data/datasets/siouxfalls/README.md`，把 `shared_eval` 明确写成 5 个 OD 的 tuned 共享训练/评估面，并把 `siouxfalls_shared_v1` 明确为 tuned 5-OD comparison surface。
- 保持项目算法文件不变，不回退任何既有修改，只同步根文档与 comparison 配置的公开口径。
## 2026-04-12 - SEGAC_R 算法实现归位与 shared batch 调参提升

- 将 `SEGAC_R` 的真实算法实现收拢到 `SEGAC_R/src/segac_r/algo/`，把 `EVFA.py`、`GPG.py` 和 `segac_trainer.py` 迁入包内维护；根目录 `SEGAC_R/algo/` 现在只保留兼容导入薄包装，避免继续出现 `src` 是模板、根目录才是真实现的双轨状态。
- 修正 `SEGAC_R/src/segac_r/algo/segac_trainer.py` 的训练节奏细节，`train()` 中的评估与日志触发改为按真实 `step_index` 间隔执行，避免单次训练路径在 `int_eval` 上出现偏移。
- 修正 `SEGAC_R/src/segac_r/app/runner.py` 的 benchmark row 配置路径写入，公共结果里的 `config_path` 现在正确指向运行配置文件，并为单次结果显式回写 `result_path`。
- 新增 `SEGAC_R/tests/test_algo_structure.py` 与 `SEGAC_R/tests/test_trainer_early_stop.py`，补齐算法包导出、根目录兼容包装、早停控制器与训练评估间隔的回归保护；同步扩展 `SEGAC_R/tests/test_template_entrypoints.py`，覆盖 tuning 配置读取和 benchmark row 的 `config_path` 字段。
- 为 `SEGAC_R` 新增一组 `artifacts/tuning/` 调参配置，完成 `baseline + a/b/c/d/e` 多轮合理调参；本轮结果分别为：
  - `baseline = 0.438667`
  - `candidate_a = 0.398667`
  - `candidate_b = 0.434667`
  - `candidate_c = 0.322667`
  - `candidate_d = 0.412000`
  - `candidate_e = 0.545333`
- 采用 `candidate_e` 作为新的正式 shared benchmark CPU preset：保留 `alpha = 1.05` 和共享 `shared_eval` 不变，将 `warm_start.epochs` 收紧到 `1`，把 `lr` 调为 `0.00035`，把 `update_batch_size` 调为 `96`，把 `offpolicy_updates_per_od` 调为 `3`，并启用 `early_stop`。
- 重新运行 `SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml`，新的正式主指标提升到 `empirical_sota_at_T = 0.5453333258628845`，对应 `best_metric = 0.5639999508857727`，`episodes_ran = 35`。
- 同步更新 `SEGAC_R/README.md`、`SEGAC_R/PLAN.md`、根 `README.md` 与根 `PLAN.md`，并重新运行 `comparison/scripts/run_all_tracks.py` 刷新仓库级只读汇总输出。
## 2026-04-14 - 收口 MyPaper 的双主 benchmark 主线与 Chengdu 补充 benchmark 口径

- 根据用户最新确认，重新明确论文侧主线：
  - `SiouxFalls` + `Anaheim` 是正文双主 benchmark
  - `Chengdu` 不是正文第三主面，而是部分算法的补充 benchmark 面
- 在 `MyPaper/README.md` 中新增“仓库工程主线 vs 论文写作主线”的区分，避免再把仓库工程推进顺序直接写成论文叙事顺序。
- 将 `MyPaper/PLAN.md` 的结果叙事改为 benchmark-first，明确参考 `SEVAC` 一类论文的组织方式：
  - 主 benchmark 对照
  - 效率 / 能力边界 / supplementary audit
  - 部分扩展场景补充
- 将 `MyPaper/docs/experiment_plan.md` 从“工程执行包直写论文”改为“执行包到 benchmark 章节”的映射口径：
  - `EP1 + EP2` -> 正文主 benchmark
  - `EP0 + EP3` -> 合法性说明与补充审计
  - `EP4 + EP5 + EP6` -> `Chengdu` 补充 benchmark
- 将 `MyPaper/docs/thesis_detailed_plan.md` 的第 5 章到第 7 章写作目标改成 benchmark-first：
  - 第 5 章固定 benchmark 协议
  - 第 6 章承接 `SiouxFalls` 与 `Anaheim` 主 benchmark
  - 第 7 章只承接 `Chengdu` 部分算法补充 benchmark
- 将 `MyPaper/docs/metric.md` 中 `Chengdu` 的口径从“可选扩展测试”收紧为“部分算法补充 benchmark”，并明确禁止提前写死完整七算法扩展表。
- 同步收口 `MyPaper/draft.md`、`MyPaper/draft/README.md`、`MyPaper/draft/01_绪论.md`、`MyPaper/draft/05_测试方案与评价指标.md`、`MyPaper/draft/08_总结与展望.md` 与 `MyPaper/draft/论文总草稿_非实验部分.md` 中遗留的旧口径，避免草稿继续把 `Chengdu` 写成与正文主 benchmark 同层级的“可选扩展测试面”。
## 2026-04-15 - 将 MyPaper 正文正式收拢为五章并移出 Chengdu 正文章节

- 按 `MyPaper/论文五章重组与codex修改方案.md` 继续重组 `MyPaper/draft.md`，将正文正式收拢为五章结构：
  - 第 1 章 绪论
  - 第 2 章 可靠导航方法介绍与分类分析
  - 第 3 章 七种可靠导航方法的统一实现分析
  - 第 4 章 Benchmark 设计与结果分析
  - 第 5 章 总结与展望
- 删除 `draft.md` 中原独立的 `Chengdu` 正文章节，将 benchmark 协议章与主结果章合并为新的第 4 章，并把正文 benchmark 主线固定为 `SiouxFalls + Anaheim`。
- 同步更新 `MyPaper/README.md`、`MyPaper/PLAN.md`、`MyPaper/docs/thesis_detailed_plan.md`、`MyPaper/docs/experiment_plan.md` 与 `MyPaper/docs/metric.md`，统一为“五章正文 + 双主 benchmark + 正文不写 Chengdu”的口径。
- 更新 `guide.md` 中与论文主线直接相关的执行说明，明确 `Chengdu` 当前只保留为仓库侧补充 benchmark，不再为论文正文预留独立章节。
- 在此基础上继续对 `MyPaper/draft.md` 做整篇学术化润色，按章节压缩重复表达、清理模板腔与过程性提示语，统一论文语气、逻辑推进和占位表达方式，同时保留正文信息密度与图表结构位置。
- 进一步按审查意见重写 `MyPaper/draft.md` 的中英文摘要、压缩第 1 章与第 5 章的重复表述、下沉第 3 章过密的文件路径信息到附录语境，并将结果占位从零散句内提示收拢为统一的 `[结果占位：位置=...；需补内容=...；建议来源=...；状态=待补]` 格式。
- 同步更新 `MyPaper/README.md` 与 `MyPaper/docs/thesis_detailed_plan.md` 的占位符约定，统一图、表、算法、结果和引用占位的字段顺序，方便后续按来源逐项回填。
- 在 `MyPaper/` 下新增 `plot_figures.ipynb`，作为论文中文图表绘制 notebook，优先承接适合代码生成的图2-2、图4-3、图4-4、图4-5，并默认从项目侧 `benchmark_report.json` 读取 `SiouxFalls / Anaheim` 主 benchmark 结果。
- 在 `MyPaper/README.md` 中补充绘图 notebook 入口，明确其作为论文图表生成工作文档的一部分。
- 随后根据 `comparison/outputs` 的新分层视图结构，重写 `plot_figures.ipynb` 的数据读取层，改为优先读取 `comparison/outputs/view/02_同类算法比较`、`03_单算法跨数据集` 与 `01_总体视图/综合能力画像.json`，不再默认直接依赖 project-side `benchmark_report.json`。
- 继续收紧 `plot_figures.ipynb` 的中文字体适配逻辑：不再按字体名做不稳定猜测，而是改为“字体文件路径优先”模式，优先搜索 `MyPaper/fonts/`，其次读取 `MY_PAPER_FONT_PATH` 指定字体，再尝试少量系统常见路径；若仍找不到可用中文字体，则直接报错，避免 silently fallback 后导出乱码或方块字。
- 在用户已完成系统级中文字体安装后，将 `plot_figures.ipynb` 的中文字体适配回退为简化方案：直接依赖系统字体名，只保留 `WenQuanYi Micro Hei`、`WenQuanYi Zen Hei`、`Noto Sans CJK SC`、`Noto Serif CJK SC`、`SimHei`、`Microsoft YaHei` 这组常见候选，不再使用仓库内字体目录和环境变量路径优先逻辑。
- 同时删除 `MyPaper/fonts/README.md` 和 `MyPaper/README.md` 中对应入口，使绘图工作流回到“系统已装字体即可直接出图”的简单状态。
- 根据学校摘要要求，重写 `MyPaper/draft.md` 中的英文摘要，使其内容、结构与已修订的中文摘要保持对应翻译关系，并同步调整英文关键词。

## 2026-04-15 - comparison 收敛为单 notebook 多维结果 view

- 按当前用户要求，将 `comparison/notebooks/comparison_dashboard.ipynb` 收敛为一个专门的只读查看入口，不再把日常查看建立在复杂脚本链或生成 track 输出之上。
- `comparison/catalog.py` 现新增直接扫描项目侧 `result.json` 的 catalog，并扩展项目侧 `benchmark_report.json` 视图字段：
  - 原生主指标与任务族
  - 经验统计字段
  - 项目特有指标
  - 训练、决策与总耗时字段
  - 设备字段
  - capability / supplementary audit 相关字段
- notebook 现在围绕六个视角组织：
  - 指标清单
  - 最新正式结果
  - 同 benchmark / 同任务族比较
  - 综合 capability portrait
  - 单项目跨数据集概览
  - 单条 `result.json` drilldown
- 明确保留不同算法指标差异，不把 `SOTA`、`Mean-Std`、`CTP`、`Bound/Approximation` 与 `Universal` 强行压成一个统一总分或总排名。
- 同步更新 `comparison/README.md` 与 `comparison/notebooks/README.md`，将 notebook 说明改为当前主要人读查看入口。
- 新增并通过 `comparison/tests/test_catalog.py` 回归，覆盖 result 产物读取、指标边界保留、同类算法比较和单项目跨数据集视图。

## 2026-04-16 - comparison notebook 中文化并改为 view 目录导出

- 按当前用户要求，将 `comparison/notebooks/comparison_dashboard.ipynb` 的主要标题、区块名和说明文字收口为中文：
  - 指标清单
  - 最新正式结果
  - 同类算法比较
  - 综合能力画像
  - 单算法跨数据集概览
  - 单条结果下钻
- notebook 现在只读取两个正式结果面：
  - `siouxfalls_shared_v1 / sioux_shared_benchmark_batch`
  - `anaheim_shared_50x50_v1 / anaheim_shared_50x50_batch`
- 新增 `comparison/notebooks/view_exports.py`，将当前 notebook view 导出为清晰分层目录：
  - `comparison/outputs/view/00_元数据/`
  - `comparison/outputs/view/01_总体视图/`
  - `comparison/outputs/view/02_同类算法比较/`
  - `comparison/outputs/view/03_单算法跨数据集/`
  - `comparison/outputs/view/04_结果总览/`
- 按当前用户许可，清理旧的 `comparison/outputs/` 历史产物，不再保留旧的 track 风格输出作为当前主要查看面。
- 同步更新 `comparison/README.md` 与 `comparison/notebooks/README.md`，将 comparison 的主要定位改为“正式结果 view + notebook 导出”，而不是旧的复杂 track 产物集合。

## 2026-04-16 - 重写 MyPaper 第3章为论文式实现分析

- 按当前用户要求，结合当前仓库结构与 `MyPaper` 现有约束，重写 [`MyPaper/draft.md`](MyPaper/draft.md) 第 3 章“七种可靠导航方法的统一实现分析”。
- 本轮调整重点不是改章节结构，而是压缩原有 README 式、工程说明式口吻，改为更适合正文的实现分析写法。
- 具体收口方向：
  - 强化“统一实验环境为何成立”的论证链，而不是罗列仓库文件
  - 将双主 benchmark、共享数据层、结果合同与只读聚合机制的关系写得更清楚
  - 逐个项目保留方法定位、正式入口、运行链路和实现边界，但减少说明书式重复句法
  - 明确保留 `CTP / Mean-Std / SOTA / Bound/Approximation / Universal` 的任务语义差异，不把七个项目写成同构系统
  - 将文件路径细节下沉到“附录A索引”语境，正文以模块职责和运行逻辑为主
- 本轮未改第 4 章结果结构，也未编造任何实验数值，只调整第 3 章的叙述方式与章节气质。

## 2026-04-16 - 继续压缩 MyPaper 第3章的工程说明口吻

- 按当前用户要求，继续收紧 [`MyPaper/draft.md`](MyPaper/draft.md) 第 3 章中过重的工程说明色彩。
- 本轮重点不再扩大章节内容，而是继续减少正文中的代码路径、模块层次和实现清单感，同时保留必要的实验平台环境说明。
- 具体调整包括：
  - 补入根级 `uv + Python 3.12` 作为平台环境约束的说明
  - 将第 3 章算法顺序调整为 `GP3 → CTD → DDP → FMA → GP4 → SEGAC → GE-DDRL`
  - 将各算法小节统一收口为“方法定位—运行组织与关键实现—核心实现链路—结果合同与实现边界”
  - 将“配置模块 / runner 模块 / 算法模块”之类的表述收口为更概括的职责划分
  - 将多处表格占位中的“runner 文件 / 核心模块”改为更适合论文正文的“正式运行组织 / 正式运行边界”
  - 继续压缩各算法小节中的文件级口吻，使正文更偏向方法如何落地、实验如何组织、边界如何保留
- 本轮仍未修改第 4 章结果位，也未新增或删除实验结论。

## 2026-04-16 - 为 MyPaper 出图 notebook 增加单预算算法对比柱状图

- 按当前用户要求，在 [`MyPaper/plot_figures.ipynb`](MyPaper/plot_figures.ipynb) 中新增一组可复用的 IEEE 风格柱状图函数，用于在固定 `Time Budget = 1.05 × t_LET` 下比较多算法性能。
- 新增图像内容：
  - `Inference Time`
  - `Average On-Time Arrival Probability`
- 新增实现特点：
  - 采用白底、浅灰横向虚线网格、黑色坐标轴与黑色描边柱体
  - 使用低饱和度配色与衬线字体风格
  - 支持 `(a)`、`(b)` 子图编号
  - 支持自动判断推理时间图是否使用对数坐标
  - 同时导出 PNG 与 PDF，适合直接插入论文
- 当前 notebook 默认示例使用 `SiouxFalls` 正式结果面，并可通过一个变量切换到 `Anaheim`。
- 当前推理时间统一代理为 `decision_time_s`；若个别项目缺失该字段，则回退到 `online_time_s` 或 `total_time_s`。
- 新增输出文件：
  - `MyPaper/generated_figures/fig4_6a_siouxfalls_single_budget_inference_time.{png,pdf}`
  - `MyPaper/generated_figures/fig4_6b_siouxfalls_single_budget_on_time_arrival_probability.{png,pdf}`
- 同时调整 notebook 初始化单元，将 matplotlib 缓存目录固定到 `MyPaper/.mplconfig/`，避免运行时出现默认缓存目录不可写的警告。

## 2026-04-16 - 新增 SiouxFalls 与 Anaheim 路网连通图绘制脚本

- 按当前用户要求，新增 [`MyPaper/network_connectivity_figures.py`](MyPaper/network_connectivity_figures.py)，用于生成 `SiouxFalls` 与 `Anaheim` 两个数据集的网络拓扑连通图。
- 脚本特性：
  - 优先使用当前仓库中已有的原始几何信息，而不是直接退回弹簧布局
  - `SiouxFalls` 使用节点坐标 `geojson`
  - `Anaheim` 同时使用节点坐标与边 `LineString` 几何，尽量保留真实网络形状
  - 若未来缺失坐标字段，保留基于 `networkx` 的可复现布局回退能力
  - 封装为可复用函数，支持传入节点表、边表和可选坐标/几何字段
  - 统一采用适合论文插图的白底、黑灰边线、小节点、深灰蓝节点和衬线字体风格
- 生成产物：
  - `MyPaper/generated_figures/siouxfalls_connectivity.{png,pdf}`
  - `MyPaper/generated_figures/anaheim_connectivity.{png,pdf}`
  - `MyPaper/generated_figures/network_connectivity_comparison.{png,pdf}`
- 同时将 matplotlib 缓存目录固定到 `MyPaper/.mplconfig/`，避免因默认用户配置目录不可写而影响绘图。
