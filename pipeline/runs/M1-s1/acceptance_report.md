# 验收报告 · M1-s1

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.371 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.127 | ≥ 0.3 |
| 平均 precision | 0.533 | — |
| 平均 recall | 0.380 | — |
| AP_small (area<32²) | 0.042 | — |
| 推理 FPS | 91 | — |
| 参数量 | 9495907 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.802 | 0.880 | 0.803 |
| scope_control_body | 0.605 | 0.529 | 0.556 |
| scope_mid_section | 0.754 | 0.235 | 0.281 |
| syringe | 0.518 | 0.551 | 0.521 |
| scope_distal_end | 0.493 | 0.065 | 0.062 |
| short_brush | 0.025 | 0.022 | 0.003 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.371 < 0.5
- 整体 mAP50-95 0.127 < 0.3
- scope_control_body recall 0.529 < 0.7
- scope_mid_section recall 0.235 < 0.7
- syringe recall 0.551 < 0.7
- scope_distal_end recall 0.065 < 0.7
- scope_distal_end precision 0.493 < 0.5
- short_brush recall 0.022 < 0.7
- short_brush precision 0.025 < 0.5
