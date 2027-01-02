# 验收报告 · M0-s0

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.342 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.116 | ≥ 0.3 |
| 平均 precision | 0.517 | — |
| 平均 recall | 0.353 | — |
| AP_small (area<32²) | 0.020 | — |
| 推理 FPS | 144 | — |
| 参数量 | 9430114 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.768 | 0.850 | 0.719 |
| scope_control_body | 0.516 | 0.408 | 0.438 |
| scope_mid_section | 0.774 | 0.256 | 0.311 |
| syringe | 0.550 | 0.580 | 0.550 |
| scope_distal_end | 0.345 | 0.020 | 0.025 |
| short_brush | 0.147 | 0.004 | 0.007 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.342 < 0.5
- 整体 mAP50-95 0.116 < 0.3
- scope_control_body recall 0.408 < 0.7
- scope_mid_section recall 0.256 < 0.7
- syringe recall 0.580 < 0.7
- scope_distal_end recall 0.020 < 0.7
- scope_distal_end precision 0.345 < 0.5
- short_brush recall 0.004 < 0.7
- short_brush precision 0.147 < 0.5
