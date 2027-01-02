# 验收报告 · M2-s0-newlast-mean

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.288 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.102 | ≥ 0.3 |
| 平均 precision | 0.485 | — |
| 平均 recall | 0.309 | — |
| AP_small (area<32²) | 0.047 | — |
| 推理 FPS | 84 | — |
| 参数量 | 9496164 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.777 | 0.863 | 0.771 |
| scope_control_body | 0.594 | 0.446 | 0.456 |
| scope_mid_section | 0.785 | 0.225 | 0.279 |
| syringe | 0.303 | 0.268 | 0.185 |
| scope_distal_end | 0.432 | 0.040 | 0.035 |
| short_brush | 0.020 | 0.011 | 0.003 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.288 < 0.5
- 整体 mAP50-95 0.102 < 0.3
- scope_control_body recall 0.446 < 0.7
- scope_mid_section recall 0.225 < 0.7
- syringe recall 0.268 < 0.7
- syringe precision 0.303 < 0.5
- scope_distal_end recall 0.040 < 0.7
- scope_distal_end precision 0.432 < 0.5
- short_brush recall 0.011 < 0.7
- short_brush precision 0.020 < 0.5
