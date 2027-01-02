# 验收报告 · M2-s0-newlast-flip

结论: **FAIL ❌**

## 整体指标

| 指标 | 值 | 门槛 |
|------|----|----|
| mAP@0.5 | 0.288 | ≥ 0.5 |
| mAP@0.5:0.95 | 0.102 | ≥ 0.3 |
| 平均 precision | 0.482 | — |
| 平均 recall | 0.311 | — |
| AP_small (area<32²) | 0.049 | — |
| 推理 FPS | 89 | — |
| 参数量 | 9496164 | — |

## 逐类指标

| 类别 | precision | recall | mAP@0.5 |
|------|-----------|--------|---------|
| hand | 0.774 | 0.865 | 0.771 |
| scope_control_body | 0.587 | 0.449 | 0.453 |
| scope_mid_section | 0.783 | 0.229 | 0.280 |
| syringe | 0.291 | 0.267 | 0.184 |
| scope_distal_end | 0.435 | 0.042 | 0.038 |
| short_brush | 0.021 | 0.013 | 0.003 |

门槛:逐类 recall ≥ 0.7、precision ≥ 0.5

## 未达标项

- 整体 mAP50 0.288 < 0.5
- 整体 mAP50-95 0.102 < 0.3
- scope_control_body recall 0.449 < 0.7
- scope_mid_section recall 0.229 < 0.7
- syringe recall 0.267 < 0.7
- syringe precision 0.291 < 0.5
- scope_distal_end recall 0.042 < 0.7
- scope_distal_end precision 0.435 < 0.5
- short_brush recall 0.013 < 0.7
- short_brush precision 0.021 < 0.5
