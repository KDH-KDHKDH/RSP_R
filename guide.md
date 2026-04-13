# RSPPaperReplication Execution Guide

本文件是仓库级“当前执行指南”主文档。

从现在开始：

- 所有当前回合正在执行的任务、执行顺序、运行入口、交付检查项，都先写入本文件。
- `comparison`、各 `*_R` 项目、数据集、脚本调整，都必须先对齐本文件中的当前执行约束。
- `PLAN.md` 不再承担逐项执行清单职责；它只保留阶段状态、里程碑和长期路线。

## 1. 仓库定位

- 仓库根目录：`/root/zhoujl/Project/zyy/RSPPaperReplication`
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

正式产物：

- `artifacts/official/`

调参与候选产物：

- `artifacts/tuning/`

历史快照：

- `outputs/` 视为历史或聚合产物，不作为子项目正式结果目录

comparison 约束：

- `comparison` 只做只读聚合
- 不把 `comparison` 改成子项目执行器

环境约束：

- 统一使用根级 `uv` 环境
- 正式命令优先写为：
  - `uv run python ...`
  - `uv run pytest ...`
- benchmark 元数据中的正式环境标签保持 `uv-py312`

## 4. 当前执行总目标

当前毕设主线目标是：

1. 完成 7 个项目在 `Chengdu` 数据集上的统一运行、调参与审查
2. 在调参收口后扩展到更多 OD 面，例如 `50 / 100 OD`
3. 固化适合 `Sioux + Chengdu` 的最终正式参数
4. 形成仓库级 `comparison`
5. 输出可直接支撑论文结论的结果、图表、配置与说明

默认原则：

- 第一优先级：科学可比性
- 第二优先级：正式运行可复现
- 第三优先级：最小必要修改
- 第四优先级：受控调参

## 5. 当前执行阶段

当前阶段不再是 `Chengdu weekday_peak single_slot`。

当前正式主阶段是：

- `Chengdu weekday_peak + tuned5_to_multi_od_100`

当前阶段定义：

- 主调参与科学比较面：`shared_eval_tuned5`
- 正式多 OD 配置面：`shared_eval_100`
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
- 正式 multi-OD 面：
  - `train_ods_ref = shared_eval_100`
  - `eval_ods_ref = shared_eval_100`

论文审计缓存：

- 不再每次重读 PDF
- 统一使用 [docs/PAPER_NOTES.md](docs/PAPER_NOTES.md)

## 6. 当前执行任务

### 6.1 当前必须做

1. 跑完 7 个项目的 `chengdu_weekday_peak_tuned5_official`
2. 为 7 个项目补齐正式 `chengdu_weekday_peak_multi_od_official` 配置面，并固定到 `shared_eval_100 -> shared_eval_100`
3. 确保每个项目产出完整：
   - `result.json`
   - `benchmark_report.json`
4. 审查 Chengdu tuned5 结果是否合理，并对照论文定位判断异常
5. 修正异常项：
   - 配置错误
   - 数据入口错误
   - 评测口径错误
   - 必要的算法代码问题
   - 当前新增：`CTD_R` 配置体系重构为 YAML-first，并实现真实 GPU 训练路径
6. 统一训练型项目的设备契约：
   - `SEGAC_R`：当前维护中的 `SiouxFalls / Anaheim / Chengdu` 正式 batch 预设显式请求 `cuda`，加载后在线评测保留 CPU 指标
   - `GE_DDRL_R`：当前维护中的 `SiouxFalls / Anaheim / Chengdu` 正式 batch 预设显式请求 `cuda`，加载后在线评测保留 CPU 指标
   - `CTD_R`：当前维护中的 `SiouxFalls / Anaheim / Chengdu` 单跑和 batch 预设显式请求 `cuda`，在线评测保留 CPU 指标
   - `GP3_R`：当前维护中的 `SiouxFalls / Anaheim / Chengdu` 预设默认请求 `cuosqp`，优先走 OSQP CUDA backend；若 CUDA backend 不可用，则诚实回退 builtin OSQP，并保留 `solver_backend_resolved / requested_device / resolved_device`
   - `DDP_R / FMA_R / GP4_R`：当前仍保持 CPU 规划/评测路径，不伪造 GPU 支持
7. 对具备泛化语义的方法，在正式主指标之外增加一套“未训练过 OD”的 supplementary evaluation，并将其写入结果与 comparison：
   - 当前已纳入 `SiouxFalls shared v1` supplementary unseen-OD audit 的方法：`SEGAC_R`、`GE_DDRL_R`
   - supplementary 指标不得覆盖主指标，只能作为补充解释字段
8. 用 tuned5 结果继续扩展到更多 OD 面，并形成最终 `Sioux + Chengdu` 正式 comparison
9. 形成论文可直接使用的最终结论与交付物

### 6.1.1 当前 SiouxFalls shared 合同

- 当前仓库正在把 `SiouxFalls shared v1` 从旧的五个 mixed-destination OD，切换到新的 `all-to-one` 合同。
- 非泛化性方法：
  - `train_ods_ref = shared_all_to_one_20`
  - `eval_ods_ref = shared_all_to_one_20`
- 具备泛化语义且当前 runner 原生支持分离训练/评估的路径：
  - `train_ods_ref = shared_generalization_train_10`
  - `eval_ods_ref = shared_generalization_eval_10`
- 当前已正式切到该分离合同的 maintained path：
  - `SEGAC_R`
  - `GE_DDRL_R`
8. 将 `anaheim` 从 scaffold 数据集整理为真实 canonical family，并补齐 7 个项目的最小 smoke 读取链路

### 6.2 当前应该做

1. 对所有 official run config 先做 loader 校验，再做长跑
2. 维护仓库级一键启动脚本，至少保留：
   - `scripts/run_siouxfalls_official_pipeline.sh`
   - `scripts/run_chengdu_official_pipeline.sh`
   - `scripts/run_chengdu_multi_od_official_pipeline.sh`
   - 当前默认调度策略：7 个项目全部并行启动，最后统一检查结果完整性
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
7. 为 `comparison` 维护一个只读 notebook 调试面：
   - 扫描各项目 `artifacts/official/benchmarks/` 的顶层 `benchmark_report.json`
   - 明确显示最新产物时间
   - 允许一页查看项目 x benchmark 状态矩阵
   - 允许直接查看已生成的 `comparison/outputs/*.json` 时间与行数

### 6.3 当前可选补充

1. 对泛化型方法补充 disjoint train/eval supplementary audit
2. 补充更多 CPU after-load 在线规划性能测试
3. 提高 resume / checkpoint 恢复能力

### 6.4 当前新增数据层任务

1. 审计 `Anaheim` 现有源资产，统一根级 canonical 语义
2. 生成真实 `data/datasets/anaheim/edges.csv`、`demand.csv`、`odlists.yaml`、`meta.yaml`
3. 更新 registry、adapter mapping、README 与数据索引，把 `anaheim` 从脚手架提升到可读数据家族
4. 为 `DDP_R`、`CTD_R`、`FMA_R`、`GP3_R`、`SEGAC_R`、`GP4_R`、`GE_DDRL_R` 补齐最小 `Anaheim` smoke 场景与读取链路
5. `Anaheim` OD 合同改为 all-to-one；当前维护目标 destination 固定为 `30`
6. 具备泛化语义的方法使用：
   - `train_ods_ref = shared_all_to_one_train_18`
   - `eval_ods_ref = shared_all_to_one_eval_19`
7. 不具备泛化语义的方法统一使用：
   - `train_ods_ref = shared_all_to_one_eval_19`
   - `eval_ods_ref = shared_all_to_one_eval_19`
8. 为 7 个项目补齐 Anaheim all-to-one batch 正式运行配置，并提供仓库级一键启动脚本
7. 先验证 loader / scenario / 数据结构正确，再决定是否把 `Anaheim` 提升到 comparison 正式面

## 7. 当前执行顺序

严格按下面顺序推进：

### 阶段 A0：Anaheim canonical 数据整理

1. 审计 `CTD_R`、`DDP`、`SEGAC_R`、`FMA_R`、`GE_DDRL` 中现有 `Anaheim` 源资产
2. 在根级 `data/datasets/anaheim/` 生成真实 canonical 边表、demand 表和共享 OD 列表
3. 更新 registry、adapter mapping、README 与数据索引
4. `odlists.yaml` 固化为 `shared_smoke + shared_all_to_one_train_18 + shared_all_to_one_eval_19 + all_positive`
5. `Anaheim` 当前正式面固定为 destination `30` 的 all-to-one 合同
6. `SEGAC_R` 与 `GE_DDRL_R` 在 Anaheim 正式 batch 上使用 split train/eval；其余项目使用同一组 eval ODs 做 train/eval
7. 新增仓库级 `Anaheim` 一键执行脚本，保持与 `SiouxFalls / Chengdu` 主脚本相同的并行调度和结果完整性检查风格
8. 先验证 loader / scenario / 数据结构正确，再继续更大规模实验接入

### 阶段 A：配置与入口校验

1. 检查 7 个 tuned5 official run config 是否能被各自 loader 正常解析
2. 检查 run / scenario / preset 是否与 `shared_eval_tuned5` 一致
3. 检查 output 路径、benchmark 元数据、日志目录是否正确

### 阶段 B：跑通 Chengdu tuned5

1. 使用正式入口运行：
   - `DDP_R`
   - `GP3_R`
   - `CTD_R`
   - `SEGAC_R`
   - `FMA_R`
   - `GP4_R`
   - `GE_DDRL_R`
2. 允许长跑，但必须保留可判断进度的日志
3. 出现失败时优先修根因，不做无关重构

### 阶段 C：结果审查与修正

1. 对照 `docs/PAPER_NOTES.md` 审查每个项目的结果是否合理
2. 如结果明显异常，优先检查：
   - 预算定义
   - 训练轮数
   - rollout / evaluation 样本数
   - output schema
   - surrogate/reference 口径
3. 必要时允许小范围修改算法代码和数据适配

### 阶段 D：设备与性能口径收口

1. 将 `SEGAC_R` / `GE_DDRL_R` 的训练设备和 CPU after-load 在线评测字段写入正式结果
2. 将 `CTD_R` 的训练设备和 CPU 在线评测字段写入正式结果
3. 将 `DDP_R / GP3_R / FMA_R / GP4_R` 明确标记为当前 CPU-only 规划路径
4. 在 comparison 中明确设备使用差异

### 阶段 E：扩展到更多 OD 与最终比较

1. 从 tuned5 结果微调到 `50 / 100 OD`
2. 固化最终参数
3. 跑 `Sioux + Chengdu` 最终正式面
4. 生成 comparison 与文字结论

## 8. comparison 职责

comparison 的职责已经固定为：

- 分别读取 `Sioux` 和 `Chengdu` 的训练面结果
- 按同项目、同任务族、同可比指标做比较
- 不做一个混合总榜
- 可以提供 notebook 调试查询入口，但 notebook 也必须保持只读：
  - 只扫描项目侧 benchmark 结果与 `comparison/outputs/`
  - 不执行任何子项目 runner
  - 不引入第二套 comparison 真值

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

`SiouxFalls` 正式命令：

- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/siouxfalls_shared_batch.yaml` (`CPU-only`)
- `uv run python GP3_R/scripts/run_batch.py GP3_R/configs/runs/siouxfalls_shared_batch.yaml` (`cuOSQP requested; fallback to builtin OSQP if CUDA backend unavailable`)
- `uv run python CTD_R/scripts/run_batch.py CTD_R/configs/runs/sioux_shared_benchmark_batch.yaml` (`GPU train + CPU online eval`)
- `uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/sioux_shared_benchmark_batch.yaml` (`GPU train + CPU after-load eval`)
- `uv run python FMA_R/scripts/run_batch.py FMA_R/configs/runs/sioux_shared_benchmark_batch.yaml` (`CPU-only`)
- `uv run python GP4_R/scripts/run_batch.py GP4_R/configs/runs/sioux_shared_benchmark_batch.yaml` (`CPU-only`)
- `uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/sioux_shared_benchmark_batch.yaml` (`GPU train + CPU after-load eval`)

`Anaheim` 正式命令：

- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`CPU-only`, internal contract = `anaheim_all_to_one_v1`)
- `uv run python GP3_R/scripts/run_batch.py GP3_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`cuOSQP requested; fallback to builtin OSQP if CUDA backend unavailable`, internal contract = `anaheim_all_to_one_v1`)
- `uv run python CTD_R/scripts/run_batch.py CTD_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`GPU train + CPU online eval`, internal contract = `anaheim_all_to_one_v1`)
- `uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`GPU train + CPU after-load eval`, internal contract = `anaheim_all_to_one_v1`)
- `uv run python FMA_R/scripts/run_batch.py FMA_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`CPU-only`, internal contract = `anaheim_all_to_one_v1`)
- `uv run python GP4_R/scripts/run_batch.py GP4_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`CPU-only`, internal contract = `anaheim_all_to_one_v1`)
- `uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/anaheim_shared_50x50_batch.yaml` (`GPU train + CPU after-load eval`, internal contract = `anaheim_all_to_one_v1`)

`Chengdu tuned5` 调参命令：

- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml` (`CPU-only`)
- `uv run python GP3_R/scripts/run_batch.py GP3_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml` (`cuOSQP requested; fallback to builtin OSQP if CUDA backend unavailable`)
- `uv run python CTD_R/scripts/run_batch.py CTD_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml` (`GPU train + CPU online eval`)
- `uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml` (`GPU train + CPU after-load eval`)
- `uv run python FMA_R/scripts/run_batch.py FMA_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml` (`CPU-only`)
- `uv run python GP4_R/scripts/run_batch.py GP4_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml` (`CPU-only`)
- `uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/chengdu_weekday_peak_tuned5_official.yaml` (`GPU train + CPU after-load eval`)

`Chengdu` 正式 multi-OD 命令：

- `uv run python DDP_R/scripts/run_batch.py DDP_R/configs/runs/chengdu_weekday_peak_multi_od_official.yaml` (`CPU-only`)
- `uv run python GP3_R/scripts/run_batch.py GP3_R/configs/runs/chengdu_weekday_peak_multi_od_official.yaml` (`cuOSQP requested; fallback to builtin OSQP if CUDA backend unavailable`)
- `uv run python CTD_R/scripts/run_batch.py CTD_R/configs/runs/chengdu_weekday_peak_multi_od_official.json` (`CPU-only`)
- `uv run python SEGAC_R/scripts/run_batch.py SEGAC_R/configs/runs/chengdu_weekday_peak_multi_od_official.yaml` (`GPU train + CPU after-load eval`)
- `uv run python FMA_R/scripts/run_batch.py FMA_R/configs/runs/chengdu_weekday_peak_multi_od_official.yaml` (`CPU-only`)
- `uv run python GP4_R/scripts/run_batch.py GP4_R/configs/runs/chengdu_weekday_peak_multi_od_official.yaml` (`CPU-only`)
- `uv run python GE_DDRL_R/scripts/run_batch.py GE_DDRL_R/configs/runs/chengdu_weekday_peak_multi_od_official.yaml` (`GPU train + CPU after-load eval`)

`Chengdu` 正式 multi-OD 一键命令：

- `./scripts/run_chengdu_multi_od_official_pipeline.sh`

## 10. 当前注意事项

- `nvidia-smi` 当前不可用时，不要假装已经完成 GPU 训练
- 对训练型项目，可以先把设备契约写对，再在 GPU 环境恢复后真正重跑
- 单 OD 不再作为主调参面
- 不要把 `single_slot` 的旧结果混进 tuned5 或最终 comparison
- 不要删除正式入口
- 不要将临时脚本伪装成正式路径

## 11. 当前下一步

当前最近一步任务是：

1. 保持 `chengdu_weekday_peak_tuned5_official` 作为调参面
2. 将 7 个项目的正式 `chengdu_weekday_peak_multi_od_official` 配置固定到 `shared_eval_100 -> shared_eval_100`
3. 新正式面稳定后，再收集项目侧结果并进入 comparison 阶段

## 12. 执行要求

- 每一轮开始前先审计并重述用户当前要求，再判断是否需要更新本文件中的当前任务、执行顺序或交付要求
- 先读代码、配置、现有 artifacts，再修改
- 每做完一个关键阶段，先进行最小验证
- 发现错误时优先修最靠近根因的一层
- 修改必须局部化、可解释、可审计
- 任何新的当前任务、当前顺序、当前检查项变化，都先更新本文件
