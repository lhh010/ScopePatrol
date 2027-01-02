# 验收报告 · M2-s2-flip

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.371 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.131 | ≥ 0.3 |
| 平均 precision | 0.505 | — |
| 平均 recall | 0.401 | — |
| AP_small (area<32²) | 0.054 | — |
| 推理 FPS | 102 | — |
| 参数量 | 9496164 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.812 | 0.903 | 0.829 |
| scope_control_body | 0.380 | 0.549 | 0.336 |
| scope_mid_section | 0.665 | 0.443 | 0.506 |
| syringe | 0.633 | 0.459 | 0.491 |
| scope_distal_end | 0.540 | 0.053 | 0.064 |
| short_brush | 0.000 | 0.000 | 0.002 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.371 < 0.5
- 整体 mAP50-95 0.131 < 0.3
- scope_control_body recall 0.549 < 0.7
- scope_control_body precision 0.380 < 0.5
- scope_mid_section recall 0.443 < 0.7
- syringe recall 0.459 < 0.7
- scope_distal_end recall 0.053 < 0.7
- short_brush recall 0.000 < 0.7
- short_brush precision 0.000 < 0.5
