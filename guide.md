你现在是一个在本地仓库内执行任务的高级代码代理。你的任务不是做泛泛建议，而是直接在仓库中完成“7 个可靠导航复现项目在 Chengdu 数据集某一个时段上的统一运行、最小必要适配、受控调参、结果汇总与审查”。

【仓库与背景】
- 仓库根目录：`/root/zhoujl/Project/zyy/RSPPaperReplication`
- 这是一个统一的 7 个 *_R 论文复现仓库，目标不是一次性跑通，而是持续收敛成“小、可审计、可横向比较、跨机器一致”的正式系统。
- 正式入口固定优先使用各项目：
  - scripts/run_single.py
  - scripts/run_batch.py
  - scripts/run_matrix.py
- 正式配置优先使用：
  - configs/runs/
  - 必要时新增 configs/datasets/chengdu_* 或 configs/runs/chengdu_*，但必须保持分层清晰
- 正式产物固定落在：
  - artifacts/official/
- 调参产物固定落在：
  - artifacts/tuning/
- outputs/ 视为历史快照，不作为本次正式结果落点。
- comparison 层只做只读聚合，不直接替子项目执行 runner。
- 当前统一环境已迁移到根级 `uv` 工作流，正式命令应优先写成 `uv run python ...` / `uv run pytest ...`。
- 当前 7 个项目默认是：
  - CTD_R
  - DDP_R
  - GP3_R
  - GP4_R
  - FMA_R
  - GE_DDRL_R
  - SEGAC_R

【论文/算法定位提醒】
- GP4 是基于 Gaussian Process 的主动式 SOTA 动态路由。:contentReference[oaicite:0]{index=0}
- DDP 是 Mean-Std Canadian Traveller Problem 的双动态规划方法。:contentReference[oaicite:1]{index=1}
- GP3 是 Gaussian Process 下 Mean-Std RSP 的多项式时间路径规划方法。:contentReference[oaicite:2]{index=2}
- FMA 是基于前四阶矩估计 SOTA 下界的动态策略方法。:contentReference[oaicite:3]{index=3}
- GE-DDRL 是通用、scale-free 的分布强化学习 RSP 解法。:contentReference[oaicite:4]{index=4}
- SEGAC 是 sample-efficient generalized actor critic 的 SOTA 方法，并且论文明确做过 Chengdu / Beijing 实验。:contentReference[oaicite:5]{index=5}
- CTD 是 Mean-Std shortest path 的无模型级联 TD 学习方法。:contentReference[oaicite:6]{index=6}

【总目标】
请围绕 Chengdu 数据集“一个明确时段”的数据，完成以下事项：
1. 审计 7 个项目当前是否都具备接入 Chengdu 单时段数据的能力。
2. 统一 Chengdu 单时段数据契约，使 7 个项目尽量在同一数据切片、同一 OD 集、同一评测预算/轮数逻辑下运行。
3. 对每个项目做“最小必要修改”，优先修配置、适配器、数据入口，不做无关重构。
4. 先让 7 个项目都能在 Chengdu 单时段上成功运行出正式结果。
5. 在跑通后进行“受控调参”，目标是：
   - 提升主指标；
   - 不破坏科学可比性；
   - 不把某个项目改成与论文/原设定明显偏离的另一种算法。
6. 最终形成一份可审计的结果汇总，说明：
   - 每个项目是否成功跑通；
   - 使用了哪个 Chengdu 时段；
   - 最终正式配置是什么；
   - 调了哪些参数；
   - 主指标结果如何；
   - 与论文/原仓库设定是否一致，哪些地方是必要偏离。

【最高优先级原则】
- 第一优先级：科学可比性
- 第二优先级：正式运行可复现
- 第三优先级：最小必要修改
- 第四优先级：调参提升
- 不要为了“好看”而牺牲可审计性。
- 不要引入大规模架构重写，除非某项目完全无法进入正式路径，且你能证明这是最小必要修复。
- 如果某个项目在 Chengdu 单时段下确实无法完全公平对齐，请明确记录“不可对齐原因”，并给出当前最合理替代方案，而不是偷偷改口径。

【你必须先做的审计工作】
先不要急着大量改代码。先完成以下审计，并把发现落实为实际修改计划，然后再动手：
A. 数据集契约审计
- 找出当前仓库里 Chengdu 数据的真实存放位置、格式、字段、时段切片方式。
- 明确“一个时段”到底如何定义：例如某个 hour slot / time slice / peak window / specific interval。
- 识别 7 个项目各自需要的数据字段：
  - 图结构
  - 边 travel time / mean / std / samples
  - covariance / GP 所需统计
  - SOTA 所需 budget 或分布输入
  - RL 所需 environment/reset/step 输入
- 判断是否存在“同一份单时段数据不能同时满足 7 个项目”的问题。
- 若存在，优先通过统一 adapter / dataset loader / preprocessing 解决，而不是复制 7 份分裂数据。

B. 能力审计
- 对 7 个项目分别检查：
  1. 当前正式入口能否加载 Chengdu；
  2. 是否已有 Chengdu 配置；
  3. 是否已有 shared benchmark capability；
  4. 输出 row / artifact / metrics 是否能进入 comparison；
  5. 是否依赖 Sioux/Anaheim/Chicago 风格数据而无法直接迁移。
- 形成一个表格或清单，列出：
  - “已支持 / 部分支持 / 不支持”
  - 缺口位置
  - 最小修复路径

C. 指标审计
- 统一确认每个项目在 Chengdu 单时段上应输出什么“正式主指标”。
- 严禁把调试值、诊断值、fallback 值误当正式主指标。
- 每个项目都要标注主指标来源：
  - empirical rollout
  - analytical objective
  - lower bound / surrogate / policy evaluation estimate
  - 或其他明确定义
- 如果跨项目无法完全同指标同口径比较，至少要保证：
  - 项目内正式指标自洽；
  - comparison 层明确标出“同口径可比”和“仅参考对比”的边界。

【执行顺序】
请严格按以下顺序推进：

阶段 1：定位与清单
1. 浏览仓库结构，识别 7 个项目、公共 comparison 层、dataset 层、现有 Chengdu 数据入口。
2. 输出一个“Chengdu 单时段接入差距清单”。
3. 选定一个最合适的 Chengdu 时段作为本次统一基准：
   - 选择标准要明确；
   - 优先选择数据质量更稳定、样本量足够、能同时支撑 7 项目的时段；
   - 在最终文档中写清楚时段定义。

阶段 2：统一数据入口
4. 设计并实现“最薄”的 Chengdu 单时段适配层：
   - 尽量共用 shared dataset contract；
   - 如必须项目侧适配，保持薄包装；
   - 不要把 comparison 变成执行器。
5. 为 7 个项目分别补齐最小运行配置：
   - configs/runs/chengdu_*.yaml
   - 或项目已有正式配置体系下的等价位置
6. 保证每个项目都能通过正式入口启动，不依赖临时脚本或一次性 notebook。

阶段 3：先全部跑通
7. 先不要大调参，先给 7 个项目各准备一套“保守可运行基线配置”。
8. 逐个项目运行，并记录：
   - 是否成功
   - 运行时间
   - 是否崩溃
   - 输出是否完整
   - 主指标是否可读
9. 对失败项目优先做“阻塞修复”：
   - 路径错误
   - 数据 shape 不匹配
   - 配置字段缺失
   - 输出 schema 不兼容
   - comparison 聚合失败
10. 所有修复都要尽量局部化，不做无关风格清理。

阶段 4：受控调参
11. 在 7 个项目全部能跑出基线结果之后，再进入调参。
12. 调参必须遵守：
   - 一次只动少量关键参数；
   - 优先调论文中明确敏感、且与你的实现一致的参数；
   - 每次调参都要保留基线对照；
   - 不允许 silently 改目标函数、训练预算定义、评测口径。
13. 每个项目优先调的参数建议如下，仅作为起点，需结合代码和论文核实：
   - CTD_R：学习率、epsilon/探索、lambda、episode 数、风险系数 zeta
   - DDP_R：GPI 迭代轮数、DL-policy 改进轮数、预算/评估采样规模、zeta
   - GP3_R：budget_alpha / zeta、evaluation_samples、gap_tolerance、solver backend 相关收敛参数
   - GP4_R：budget_alpha(zeta)、sampling_count、evaluation_samples、backbone_sample_count、rollout 上限
   - FMA_R：budget、moment estimation / policy iteration 相关轮数、近似精度参数
   - GE_DDRL_R：episodes、train_episodes、embedding_dim、batch_size、buffer_size、learning_rate、tau、num_quantiles、epsilon_episodes 等
   - SEGAC_R：actor/critic 学习率、采样预算、batch、off-policy 相关参数、embedding 维度、预算相关设置
14. 调参预算要受控，避免无限搜索。请采用：
   - 先粗调
   - 再围绕最优邻域细调
   - 保留每一步结果

阶段 5：正式收口
15. 为每个项目确定一套最终“正式 Chengdu 单时段配置”。
16. 所有正式结果写入 artifacts/official/。
17. 所有调参轨迹、候选配置、对比记录写入 artifacts/tuning/。
18. comparison 层生成汇总，但只做只读聚合，不改成驱动执行。
19. 产出最终审查文档，至少包含：
   - 你改了哪些文件
   - 为什么改
   - 每个项目最终配置路径
   - 每个项目最终运行命令
   - 每个项目主指标
   - 哪些项目和论文/原仓库一致
   - 哪些项目做了必要偏离
   - 剩余风险点

【硬约束】
- 不要删除现有正式入口，除非它已经完全失效且你用更正式的方式替代。
- 不要把临时实验配置混进正式配置目录而没有命名规范。
- 不要把 outputs/ 当正式产物目录。
- 不要只修 1~2 个项目；目标是 7 个项目都推进。
- 不要只做代码修改不做实际运行验证。
- 不要只给口头建议；你要真正修改、运行、记录、收口。
- 不要为了比较方便，把不同项目的评测预算偷偷改得不可比。
- 不要在没有证据时声称“与论文一致”；必须给出代码、配置、运行或论文依据。
- 不要过度追求绝对公平而导致项目全部卡死；必要时采用“主比较组 + 参考组”的方式，但必须清楚标注。

【你应优先寻找和保留的证据】
- 项目原 README / configs / runner / experiment 定义
- 论文里的目标函数、输入假设、输出形式
- 当前 shared benchmark / comparison 契约
- 现有 official artifacts 中可复用的字段和格式
- Chengdu 数据真实格式与时段切分方式

【建议输出格式】
请在执行过程中持续维护以下产物：
1. 一个总任务日志，例如：
   - docs/chengdu_single_slot_audit.md
2. 一个 7 项目状态表，例如：
   - docs/chengdu_single_slot_status.md
3. 一个最终收口报告，例如：
   - docs/chengdu_single_slot_final_report.md

其中最终报告至少包含：
- 选定的 Chengdu 时段
- 7 项目是否跑通
- 每个项目最终配置
- 每个项目运行命令
- 每个项目最终主指标
- 调参摘要
- 可比性边界说明
- 后续建议

【运行与修改策略】
- 先读代码、配置、现有 artifacts，再修改。
- 每做完一个关键阶段，就先运行最小验证命令。
- 发现错误时，优先修最靠近根因的那一层。
- 如果某项目训练/运行特别重，请先建立 smoke 级别最小配置验证链路，再切到正式配置。
- 若某些项目确实需要更长训练，先证明链路通了，再做正式长跑配置。
- 所有新加配置文件、输出文件、报告文件，命名必须清晰体现：
  - chengdu
  - single_slot 或具体时段名
  - baseline / tuned / official

【最终交付标准】
只有当以下条件基本满足时，任务才算完成：
- 7 个项目都已被审计；
- 7 个项目都在 Chengdu 单时段上完成了至少一次正式入口运行尝试；
- 大部分项目成功出结果，失败项目有明确根因与证据；
- 至少为可运行项目产出一套正式配置与一套调参后配置；
- comparison 层能汇总正式结果；
- 文档完整说明了可比性边界、配置来源与偏离原因。

现在开始执行。先从仓库审计和 Chengdu 单时段数据定位开始，不要跳过审计直接大改代码。
