# 验收报告 · M2-s0-newbest

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.376 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.121 | ≥ 0.3 |
| 平均 precision | 0.677 | — |
| 平均 recall | 0.386 | — |
| AP_small (area<32²) | 0.056 | — |
| 推理 FPS | 86 | — |
| 参数量 | 9496164 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.801 | 0.874 | 0.851 |
| scope_control_body | 0.468 | 0.625 | 0.481 |
| scope_mid_section | 0.668 | 0.357 | 0.452 |
| syringe | 0.333 | 0.351 | 0.271 |
| scope_distal_end | 0.789 | 0.108 | 0.156 |
| short_brush | 1.000 | 0.000 | 0.045 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.376 < 0.5
- 整体 mAP50-95 0.121 < 0.3
- scope_control_body recall 0.625 < 0.7
- scope_control_body precision 0.468 < 0.5
- scope_mid_section recall 0.357 < 0.7
- syringe recall 0.351 < 0.7
- syringe precision 0.333 < 0.5
- scope_distal_end recall 0.108 < 0.7
- short_brush recall 0.000 < 0.7
