# 验收报告 · M1-s0

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.342 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.123 | ≥ 0.3 |
| 平均 precision | 0.471 | — |
| 平均 recall | 0.365 | — |
| AP_small (area<32²) | 0.044 | — |
| 推理 FPS | 143 | — |
| 参数量 | 9495907 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.800 | 0.891 | 0.839 |
| scope_control_body | 0.488 | 0.502 | 0.428 |
| scope_mid_section | 0.708 | 0.277 | 0.338 |
| syringe | 0.334 | 0.483 | 0.401 |
| scope_distal_end | 0.498 | 0.037 | 0.044 |
| short_brush | 0.000 | 0.000 | 0.002 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.342 < 0.5
- 整体 mAP50-95 0.123 < 0.3
- scope_control_body recall 0.502 < 0.7
- scope_control_body precision 0.488 < 0.5
- scope_mid_section recall 0.277 < 0.7
- syringe recall 0.483 < 0.7
- syringe precision 0.334 < 0.5
- scope_distal_end recall 0.037 < 0.7
- scope_distal_end precision 0.498 < 0.5
- short_brush recall 0.000 < 0.7
- short_brush precision 0.000 < 0.5
