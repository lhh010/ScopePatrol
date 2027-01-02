# 验收报告 · M2-s1-mean

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.341 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.116 | ≥ 0.3 |
| 平均 precision | 0.506 | — |
| 平均 recall | 0.381 | — |
| AP_small (area<32²) | 0.036 | — |
| 推理 FPS | 96 | — |
| 参数量 | 9496164 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.776 | 0.886 | 0.823 |
| scope_control_body | 0.450 | 0.548 | 0.399 |
| scope_mid_section | 0.751 | 0.355 | 0.423 |
| syringe | 0.360 | 0.440 | 0.313 |
| scope_distal_end | 0.697 | 0.054 | 0.086 |
| short_brush | 0.000 | 0.000 | 0.001 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.341 < 0.5
- 整体 mAP50-95 0.116 < 0.3
- scope_control_body recall 0.548 < 0.7
- scope_control_body precision 0.450 < 0.5
- scope_mid_section recall 0.355 < 0.7
- syringe recall 0.440 < 0.7
- syringe precision 0.360 < 0.5
- scope_distal_end recall 0.054 < 0.7
- short_brush recall 0.000 < 0.7
- short_brush precision 0.000 < 0.5
