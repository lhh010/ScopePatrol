# 验收报告 · M0-s1

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.365 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.127 | ≥ 0.3 |
| 平均 precision | 0.520 | — |
| 平均 recall | 0.417 | — |
| AP_small (area<32²) | 0.029 | — |
| 推理 FPS | 93 | — |
| 参数量 | 9430114 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.805 | 0.907 | 0.827 |
| scope_control_body | 0.560 | 0.700 | 0.647 |
| scope_mid_section | 0.867 | 0.278 | 0.351 |
| syringe | 0.362 | 0.597 | 0.333 |
| scope_distal_end | 0.514 | 0.010 | 0.027 |
| short_brush | 0.011 | 0.009 | 0.003 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.365 < 0.5
- 整体 mAP50-95 0.127 < 0.3
- scope_control_body recall 0.700 < 0.7
- scope_mid_section recall 0.278 < 0.7
- syringe recall 0.597 < 0.7
- syringe precision 0.362 < 0.5
- scope_distal_end recall 0.010 < 0.7
- short_brush recall 0.009 < 0.7
- short_brush precision 0.011 < 0.5
