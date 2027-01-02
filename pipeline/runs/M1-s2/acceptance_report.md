# 验收报告 · M1-s2

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.379 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.130 | ≥ 0.3 |
| 平均 precision | 0.528 | — |
| 平均 recall | 0.353 | — |
| AP_small (area<32²) | 0.025 | — |
| 推理 FPS | 101 | — |
| 参数量 | 9495907 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.825 | 0.910 | 0.881 |
| scope_control_body | 0.593 | 0.535 | 0.530 |
| scope_mid_section | 0.606 | 0.439 | 0.470 |
| syringe | 0.460 | 0.193 | 0.336 |
| scope_distal_end | 0.683 | 0.040 | 0.043 |
| short_brush | 0.000 | 0.000 | 0.014 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.379 < 0.5
- 整体 mAP50-95 0.130 < 0.3
- scope_control_body recall 0.535 < 0.7
- scope_mid_section recall 0.439 < 0.7
- syringe recall 0.193 < 0.7
- syringe precision 0.460 < 0.5
- scope_distal_end recall 0.040 < 0.7
- short_brush recall 0.000 < 0.7
- short_brush precision 0.000 < 0.5
