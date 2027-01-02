# 验收报告 · M2-s0-newalpha0

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.377 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.121 | ≥ 0.3 |
| 平均 precision | 0.671 | — |
| 平均 recall | 0.390 | — |
| AP_small (area<32²) | 0.056 | — |
| 推理 FPS | 87 | — |
| 参数量 | 9496164 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.798 | 0.875 | 0.851 |
| scope_control_body | 0.461 | 0.634 | 0.481 |
| scope_mid_section | 0.663 | 0.361 | 0.453 |
| syringe | 0.326 | 0.356 | 0.269 |
| scope_distal_end | 0.775 | 0.112 | 0.155 |
| short_brush | 1.000 | 0.000 | 0.051 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.377 < 0.5
- 整体 mAP50-95 0.121 < 0.3
- scope_control_body recall 0.634 < 0.7
- scope_control_body precision 0.461 < 0.5
- scope_mid_section recall 0.361 < 0.7
- syringe recall 0.356 < 0.7
- syringe precision 0.326 < 0.5
- scope_distal_end recall 0.112 < 0.7
- short_brush recall 0.000 < 0.7
