# 验收报告 · M2-s0-smoke

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.284 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.101 | ≥ 0.3 |
| 平均 precision | 0.313 | — |
| 平均 recall | 0.322 | — |
| AP_small (area<32²) | 0.016 | — |
| 推理 FPS | 133 | — |
| 参数量 | 9496164 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.728 | 0.913 | 0.813 |
| scope_control_body | 0.428 | 0.478 | 0.354 |
| scope_mid_section | 0.382 | 0.390 | 0.408 |
| syringe | 0.003 | 0.004 | 0.013 |
| scope_distal_end | 0.306 | 0.140 | 0.108 |
| short_brush | 0.033 | 0.004 | 0.004 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.284 < 0.5
- 整体 mAP50-95 0.101 < 0.3
- scope_control_body recall 0.478 < 0.7
- scope_control_body precision 0.428 < 0.5
- scope_mid_section recall 0.390 < 0.7
- scope_mid_section precision 0.382 < 0.5
- syringe recall 0.004 < 0.7
- syringe precision 0.003 < 0.5
- scope_distal_end recall 0.140 < 0.7
- scope_distal_end precision 0.306 < 0.5
- short_brush recall 0.004 < 0.7
- short_brush precision 0.033 < 0.5
