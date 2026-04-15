# Chengdu 单时段 7 项目状态表

> 2026-04-12 更新：这个 `single_slot` 面现在只作为 sanity surface 使用，不再作为 Chengdu 调参或最终 winner 选择的主面。新的主调参面见 `docs/chengdu_tuned5_status.md`。

## Current status

This page is retained as the historical single-OD sanity board.
It should not be used as the primary Chengdu tuning or scientific comparison surface.
The maintained rule is now:

- `single_slot` only checks dataflow and basic algorithm effect
- Chengdu tuning should move to a small shared multi-OD surface such as `weekday_peak + shared_eval_tuned5`

统一时段：`weekday_peak`

统一单 OD：`1 -> 81`

official benchmark：`chengdu_weekday_peak_single_slot_v1`

tuned benchmark：`chengdu_weekday_peak_single_slot_tuned_v1`

## 7 项目 official 状态

| 项目 | official 配置 | official 主指标 | official 总耗时 | 状态 | 关键边界 |
| --- | --- | ---: | ---: | --- | --- |
| `DDP_R` | `DDP_R/configs/runs/chengdu_weekday_peak_single_slot_official.yaml` | `557.4949254781661` | `27.201598599999897s` | 成功 | `CTP` |
| `GP3_R` | `GP3_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml` | `490.44548910704765` | `22.806711799999903s` | 成功 | approximate public path |
| `CTD_R` | `CTD_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.json` | `734.6885479678049` | `3.82086460000005s` | 成功 | sparse demand + `let_path_surrogate` |
| `SEGAC_R` | `SEGAC_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml` | `0.3333333432674408` | `36.79657239999983s` | 成功 | 当前 public reproduction 不验证 unseen destination |
| `FMA_R` | `FMA_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml` | `0.23250636835923832` | `65.57976380000014s` | 成功 | public LET surrogate baseline |
| `GP4_R` | `GP4_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml` | `0.625` | `128.50971689999983s` | 成功 | Gaussian single-slot public path |
| `GE_DDRL_R` | `GE_DDRL_R/configs/legacy/runs/chengdu_weekday_peak_single_slot_official.yaml` | `0.25` | `12.380891599999813s` | 成功 | `Universal` |

## 7 项目 tuned winner

| 项目 | tuned winner | tuned 主指标 | tuned 总耗时 | 结论 |
| --- | --- | ---: | ---: | --- |
| `DDP_R` | 保持 official | `557.4949254781661` | `29.057448199999726s` | 调参未提升主指标 |
| `GP3_R` | 保持 official | `490.44548910704765` | `24.869280000000344s` | 调参未提升主指标 |
| `CTD_R` | 保持 official | `734.6885479678049` | `7.0309519999996155s` | 调参未提升主指标 |
| `SEGAC_R` | tuned | `0.6666666865348816` | `60.26600749999943s` | 主指标显著提升 |
| `FMA_R` | tuned | `0.23250636835923832` | `44.847137100000054s` | 指标不变但耗时更低 |
| `GP4_R` | tuned | `0.625` | `125.6905812s` | 指标不变且耗时略低 |
| `GE_DDRL_R` | tuned | `0.25` | `2.4746945000001688s` | 指标不变但耗时显著更低 |

## comparison 聚合状态

| 轨道 | 配置 | 输出 | 状态 |
| --- | --- | --- | --- |
| `chengdu_weekday_peak_single_slot_v1` | `comparison/configs/chengdu_weekday_peak_single_slot_v1.yaml` | `comparison/outputs/chengdu_weekday_peak_single_slot_v1.json` | 成功 |
| `chengdu_weekday_peak_single_slot_tuned_v1` | `comparison/configs/chengdu_weekday_peak_single_slot_tuned_v1.yaml` | `comparison/outputs/chengdu_weekday_peak_single_slot_tuned_v1.json` | 成功 |
| `chengdu_weekday_peak_single_slot_final_v1` | `comparison/configs/chengdu_weekday_peak_single_slot_final_v1.yaml` | `comparison/outputs/chengdu_weekday_peak_single_slot_final_v1.json` | 成功 |

## 当前结论

- 7 个项目已全部完成 `Chengdu weekday_peak single_slot` 的 official 和 tuned public surface 运行。
- 当前有明确主指标提升的项目是 `SEGAC_R`。
- `FMA_R`、`GP4_R`、`GE_DDRL_R` 的 tuned 版本主要改善了运行成本。
- 当前 `Chengdu` comparison 已具备 official、tuned 与 winner-selected final 三个只读轨道，但它们仍是 public single-slot surface，不等于最终 paper-facing 全合同 Chengdu benchmark。
