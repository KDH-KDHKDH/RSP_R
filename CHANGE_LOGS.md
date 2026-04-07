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
