# 验收报告 · M0-s2

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.374 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.127 | ≥ 0.3 |
| 平均 precision | 0.518 | — |
| 平均 recall | 0.395 | — |
| AP_small (area<32²) | 0.033 | — |
| 推理 FPS | 102 | — |
| 参数量 | 9430114 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.790 | 0.855 | 0.788 |
| scope_control_body | 0.397 | 0.559 | 0.401 |
| scope_mid_section | 0.518 | 0.407 | 0.473 |
| syringe | 0.673 | 0.478 | 0.493 |
| scope_distal_end | 0.732 | 0.067 | 0.091 |
| short_brush | 0.000 | 0.000 | 0.001 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.374 < 0.5
- 整体 mAP50-95 0.127 < 0.3
- scope_control_body recall 0.559 < 0.7
- scope_control_body precision 0.397 < 0.5
- scope_mid_section recall 0.407 < 0.7
- syringe recall 0.478 < 0.7
- scope_distal_end recall 0.067 < 0.7
- short_brush recall 0.000 < 0.7
- short_brush precision 0.000 < 0.5
