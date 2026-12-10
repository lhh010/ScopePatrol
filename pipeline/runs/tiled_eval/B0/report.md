# 切片推理对比(E3)· B0
tile=320 overlap=0.25 split=val n=5173
conf=0.001,AP 用 Ultralytics 公式;AP_small 为 COCO area<32²;FPS 只计推理。

| 指标 | 整图 | 切片 | Δ |
|---|---|---|---|
| mAP50 | 0.342 | 0.198 | -0.144 |
| mAP50-95 | 0.113 | 0.068 | -0.045 |
| AP_small | 0.054 | 0.034 | -0.020 |
| FPS | 125 | 23 | -102 |

| 类别 | 整图 AP50 | 切片 AP50 | Δ |
|---|---|---|---|
| hand | 0.820 | 0.521 | -0.299 |
| scope_control_body | 0.518 | 0.271 | -0.247 |
| scope_mid_section | 0.430 | 0.245 | -0.185 |
| syringe | 0.173 | 0.086 | -0.086 |
| scope_distal_end | 0.084 | 0.052 | -0.032 |
| short_brush | 0.025 | 0.011 | -0.014 |
