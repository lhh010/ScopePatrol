# M 系列机制指标

覆盖允许一个预测对应多个同类标注，不是正式召回。
同误报召回按同类一对一匹配，每 100 帧最多 1 个误报，同分整组纳入。
F1 使用 conf≥0.25、IoU≥0.5。

## 三类候选覆盖

| 编号 | 类别 | 标注 | IoU≥0.30 | IoU≥0.50 | IoU≥0.50 且分数≥0.05 | IoU≥0.50 且分数≥0.25 | IoU≥0.75 |
|---|---|---:|---:|---:|---:|---:|---:|
| M2-s0-newbest | syringe | 786 | 721/786 (0.917) | 592/786 (0.753) | 374/786 (0.476) | 218/786 (0.277) | 46/786 (0.059) |
| M2-s0-newbest | scope_distal_end | 3270 | 1380/3270 (0.422) | 804/3270 (0.246) | 530/3270 (0.162) | 271/3270 (0.083) | 7/3270 (0.002) |
| M2-s0-newbest | short_brush | 461 | 167/461 (0.362) | 142/461 (0.308) | 20/461 (0.043) | 0/461 (0.000) | 27/461 (0.059) |
| M2-s0-newlast | syringe | 786 | 590/786 (0.751) | 388/786 (0.494) | 235/786 (0.299) | 168/786 (0.214) | 17/786 (0.022) |
| M2-s0-newlast | scope_distal_end | 3270 | 272/3270 (0.083) | 262/3270 (0.080) | 145/3270 (0.044) | 124/3270 (0.038) | 39/3270 (0.012) |
| M2-s0-newlast | short_brush | 461 | 162/461 (0.351) | 73/461 (0.158) | 6/461 (0.013) | 2/461 (0.004) | 10/461 (0.022) |
| M2-s0-newlast-mean | syringe | 786 | 594/786 (0.756) | 384/786 (0.489) | 240/786 (0.305) | 171/786 (0.218) | 19/786 (0.024) |
| M2-s0-newlast-mean | scope_distal_end | 3270 | 267/3270 (0.082) | 257/3270 (0.079) | 144/3270 (0.044) | 114/3270 (0.035) | 65/3270 (0.020) |
| M2-s0-newlast-mean | short_brush | 461 | 162/461 (0.351) | 73/461 (0.158) | 7/461 (0.015) | 2/461 (0.004) | 8/461 (0.017) |
| M2-s0-newlast-flip | syringe | 786 | 594/786 (0.756) | 382/786 (0.486) | 232/786 (0.295) | 170/786 (0.216) | 19/786 (0.024) |
| M2-s0-newlast-flip | scope_distal_end | 3270 | 269/3270 (0.082) | 256/3270 (0.078) | 146/3270 (0.045) | 122/3270 (0.037) | 61/3270 (0.019) |
| M2-s0-newlast-flip | short_brush | 461 | 162/461 (0.351) | 73/461 (0.158) | 8/461 (0.017) | 2/461 (0.004) | 7/461 (0.015) |
| M2-s0-newalpha0 | syringe | 786 | 719/786 (0.915) | 588/786 (0.748) | 374/786 (0.476) | 220/786 (0.280) | 48/786 (0.061) |
| M2-s0-newalpha0 | scope_distal_end | 3270 | 1383/3270 (0.423) | 804/3270 (0.246) | 524/3270 (0.160) | 268/3270 (0.082) | 7/3270 (0.002) |
| M2-s0-newalpha0 | short_brush | 461 | 165/461 (0.358) | 142/461 (0.308) | 20/461 (0.043) | 0/461 (0.000) | 27/461 (0.059) |

## 每 100 帧最多 1 个误报时的召回

| 编号 | 类别 | 召回 | TP | FP | 分数下限 |
|---|---|---:|---:|---:|---:|
| M2-s0-newbest | hand | 0.129158 | 1157 | 51 | 0.774980 |
| M2-s0-newbest | scope_control_body | 0.044678 | 204 | 51 | 0.692590 |
| M2-s0-newbest | scope_mid_section | 0.204308 | 920 | 50 | 0.656030 |
| M2-s0-newbest | syringe | 0.104326 | 82 | 50 | 0.510660 |
| M2-s0-newbest | scope_distal_end | 0.084404 | 276 | 50 | 0.245040 |
| M2-s0-newbest | short_brush | 0.041215 | 19 | 51 | 0.052890 |
| M2-s0-newlast | hand | 0.089529 | 802 | 50 | 0.856050 |
| M2-s0-newlast | scope_control_body | 0.171704 | 784 | 50 | 0.782880 |
| M2-s0-newlast | scope_mid_section | 0.106374 | 479 | 50 | 0.635750 |
| M2-s0-newlast | syringe | 0.086514 | 68 | 50 | 0.658870 |
| M2-s0-newlast | scope_distal_end | 0.031804 | 104 | 51 | 0.374580 |
| M2-s0-newlast | short_brush | 0.004338 | 2 | 50 | 0.256510 |
| M2-s0-newlast-mean | hand | 0.089529 | 802 | 50 | 0.856050 |
| M2-s0-newlast-mean | scope_control_body | 0.171704 | 784 | 50 | 0.782880 |
| M2-s0-newlast-mean | scope_mid_section | 0.106374 | 479 | 50 | 0.635750 |
| M2-s0-newlast-mean | syringe | 0.094148 | 74 | 50 | 0.664030 |
| M2-s0-newlast-mean | scope_distal_end | 0.027829 | 91 | 50 | 0.375350 |
| M2-s0-newlast-mean | short_brush | 0.004338 | 2 | 51 | 0.260420 |
| M2-s0-newlast-flip | hand | 0.089529 | 802 | 50 | 0.856050 |
| M2-s0-newlast-flip | scope_control_body | 0.171704 | 784 | 50 | 0.782880 |
| M2-s0-newlast-flip | scope_mid_section | 0.106374 | 479 | 50 | 0.635750 |
| M2-s0-newlast-flip | syringe | 0.096692 | 76 | 50 | 0.662700 |
| M2-s0-newlast-flip | scope_distal_end | 0.029052 | 95 | 51 | 0.386650 |
| M2-s0-newlast-flip | short_brush | 0.004338 | 2 | 51 | 0.266750 |
| M2-s0-newalpha0 | hand | 0.129158 | 1157 | 51 | 0.774980 |
| M2-s0-newalpha0 | scope_control_body | 0.044678 | 204 | 51 | 0.692590 |
| M2-s0-newalpha0 | scope_mid_section | 0.204308 | 920 | 50 | 0.656030 |
| M2-s0-newalpha0 | syringe | 0.101781 | 80 | 50 | 0.512260 |
| M2-s0-newalpha0 | scope_distal_end | 0.086850 | 284 | 50 | 0.234030 |
| M2-s0-newalpha0 | short_brush | 0.041215 | 19 | 51 | 0.052070 |

## conf≥0.25、IoU≥0.5 的 F1

| 编号 | 类别 | precision | recall | F1 |
|---|---|---:|---:|---:|
| M2-s0-newbest | hand | 0.826780 | 0.856776 | 0.841511 |
| M2-s0-newbest | scope_control_body | 0.540230 | 0.524967 | 0.532489 |
| M2-s0-newbest | scope_mid_section | 0.755452 | 0.323118 | 0.452636 |
| M2-s0-newbest | syringe | 0.402957 | 0.277354 | 0.328561 |
| M2-s0-newbest | scope_distal_end | 0.849530 | 0.082875 | 0.151017 |
| M2-s0-newbest | short_brush | 0.000000 | 0.000000 | 0.000000 |
| M2-s0-newbest | macro | — | — | 0.384369 |
| M2-s0-newlast | hand | 0.799790 | 0.851306 | 0.824744 |
| M2-s0-newlast | scope_control_body | 0.674444 | 0.405169 | 0.506225 |
| M2-s0-newlast | scope_mid_section | 0.822581 | 0.192538 | 0.312039 |
| M2-s0-newlast | syringe | 0.355180 | 0.213740 | 0.266878 |
| M2-s0-newlast | scope_distal_end | 0.571429 | 0.037920 | 0.071121 |
| M2-s0-newlast | short_brush | 0.033898 | 0.004338 | 0.007692 |
| M2-s0-newlast | macro | — | — | 0.331450 |
| M2-s0-newlast-mean | hand | 0.799644 | 0.851418 | 0.824719 |
| M2-s0-newlast-mean | scope_control_body | 0.674198 | 0.405169 | 0.506156 |
| M2-s0-newlast-mean | scope_mid_section | 0.822581 | 0.192538 | 0.312039 |
| M2-s0-newlast-mean | syringe | 0.367742 | 0.217557 | 0.273381 |
| M2-s0-newlast-mean | scope_distal_end | 0.567164 | 0.034862 | 0.065687 |
| M2-s0-newlast-mean | short_brush | 0.032258 | 0.004338 | 0.007648 |
| M2-s0-newlast-mean | macro | — | — | 0.331605 |
| M2-s0-newlast-flip | hand | 0.799539 | 0.851306 | 0.824611 |
| M2-s0-newlast-flip | scope_control_body | 0.673707 | 0.405169 | 0.506018 |
| M2-s0-newlast-flip | scope_mid_section | 0.822581 | 0.192538 | 0.312039 |
| M2-s0-newlast-flip | syringe | 0.364807 | 0.216285 | 0.271565 |
| M2-s0-newlast-flip | scope_distal_end | 0.583732 | 0.037309 | 0.070135 |
| M2-s0-newlast-flip | short_brush | 0.035714 | 0.004338 | 0.007737 |
| M2-s0-newlast-flip | macro | — | — | 0.332017 |
| M2-s0-newalpha0 | hand | 0.826780 | 0.856776 | 0.841511 |
| M2-s0-newalpha0 | scope_control_body | 0.539743 | 0.524967 | 0.532253 |
| M2-s0-newalpha0 | scope_mid_section | 0.755452 | 0.323118 | 0.452636 |
| M2-s0-newalpha0 | syringe | 0.403670 | 0.279898 | 0.330579 |
| M2-s0-newalpha0 | scope_distal_end | 0.848101 | 0.081957 | 0.149470 |
| M2-s0-newalpha0 | short_brush | 0.000000 | 0.000000 | 0.000000 |
| M2-s0-newalpha0 | macro | — | — | 0.384408 |
