# 论文交接 · 固定预测网格下的细节融合

[PDF](../paper/main.pdf) 和 [LaTeX](../paper/main.tex) 已同步。正文 7 页，参考文献 1 页。

论文由两位主笔同学负责统稿和定稿。本次修订供主笔审阅，实验同学负责核对数据、补充实验记录并说明结果的适用范围。

## 对照手写批注和新实验的修订

- §1–3 从刷洗和注液引出任务，说明按视频划分、尺寸分桶和关键帧匹配的局限。多只手可能同时出现，位置变化不能证明标错。
- §4 和图 4 解释细节分支如何保持 8,400 个预测位置，补充空间门控、零初始化和 M3 通道扩展。
- §5.1 和表 4 已纳入[三种子配对消融](post-presentation-experiments.md)。三类平均 AP50 依次为 0.170、0.158、0.159。头端 AP50 在三个种子上均有 M2 高于 M1，但翻转空间权重对六类 mAP50 的影响至多为 0.001。尚不能把头端收益归因于门控学到了空间对应关系。
- §5.3 和表 7 把候选覆盖与一对一匹配分开。M2 在 461 个短毛刷框中分别覆盖 142、118、81 个，置信度达到 0.25 的只剩 0、1、0 个。每百帧允许一次误报时，全验证集的单类误报上限为 51。
- §6–7 给出可验证的后续对照，包括训练期使用空间均值门控，以及按操作人员和遮挡情况补标短毛刷。两项均未执行。

## 定稿前核对

1. M3 只有 CPU 检查。正式训练和干预结果到齐后，再按下表补录。seed 0 与另两个种子使用的 PyTorch 版本不同，保留配对比较。
2. **定稿**。核对真实作者、学号、内部报告及参考文献。已迁移至课程提供的 CVPR 2027 v1 署名版，当前含参考文献 8 页；按[编译说明](../paper/README.md)重建引用，复查正文不超过 8 页。当前正文只列验证集实验。历史跨视角分析已用过 test，勿声称从未看过测试集，禁止将其用于调参。最后按[课程要求](course-requirements.md)整理权重、日志和论文。

## 数字从哪里来

| 内容 | 证据与限制 |
|---|---|
| 表 1、2 | [关键帧统计](viewpoint-stats.md)、[尺寸分桶](fpn-stats-gt.md)。前者含全部 split，后者仅 train + val。尺寸分桶不是实际正样本分配。 |
| 表 3 | [模块](../pipeline/utils/detail_fusion.py)、[测试](../pipeline/tests/test_detail_fusion.py)与本地模型计数。640 输入固定 8,400 个位置。 |
| 表 4、7 | [配对实验与阈值分析](post-presentation-experiments.md) 和下方逐次报告。历史 B0 不参加配对。 |
| 表 5、图 5 | [各组验收报告](../pipeline/runs/)，B1 用[合并结果](../pipeline/runs/B1_merged/summary.json)。B0 为 0.377，E1 的同批量对照是 [B0-b4-s0](../pipeline/runs/B0-b4-s0/acceptance_report.md) 的 0.384。图 5 取 E1 减 B0-b4。C2a 只用重跑版。 |
| §5.2 尺度召回 | [B0-b4](../pipeline/runs/B0-b4-s0/vis/scale_recall.md) 与 [E1](../pipeline/runs/E1/vis/scale_recall.md)，全量同类一对一匹配。 |
| 表 6 | [B0 候选覆盖](post-presentation-experiments.md)。允许重复覆盖，不能写作召回率。 |
| §5.5 与表 8 | [切片整图配对](../pipeline/runs/tiled_eval/B0/report.md) 用 0.342 作对照。[E5](../pipeline/runs/E5_rescue/smallwin/) 区分全量几何检查与均匀抽样 300 帧分类。耗时含裁窗、后处理和统计，不与纯推理 FPS 比。 |

## 正式消融回填表

下表链接到各次验证。三类 AP50 顺序为注射器、内镜头端和短毛刷。推理耗时由各报告的整数 FPS 换算，单位为 ms/帧，批量为 1。横线表示没有对应离线 F1 记录。干预组不参与三种子汇总。

| 实验 | 三类均值 | mAP50 | mAP50–95 | 注射器 | 头端 | 短毛刷 | 宏 F1 | 推理 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [M0-s0](../pipeline/runs/M0-s0/acceptance_report.md) | 0.194 | 0.342 | 0.116 | 0.550 | 0.025 | 0.007 | 0.369 | 6.94 |
| [M1-s0](../pipeline/runs/M1-s0/acceptance_report.md) | 0.149 | 0.342 | 0.123 | 0.401 | 0.044 | 0.002 | 0.363 | 6.99 |
| [M2-s0](../pipeline/runs/M2-s0/acceptance_report.md) | 0.157 | 0.376 | 0.121 | 0.271 | 0.156 | 0.045 | 0.384 | 7.09 |
| [M0-s1](../pipeline/runs/M0-s1/acceptance_report.md) | 0.121 | 0.365 | 0.127 | 0.333 | 0.027 | 0.003 | 0.393 | 10.75 |
| [M1-s1](../pipeline/runs/M1-s1/acceptance_report.md) | 0.195 | 0.371 | 0.127 | 0.521 | 0.062 | 0.003 | 0.403 | 10.99 |
| [M2-s1](../pipeline/runs/M2-s1/acceptance_report.md) | 0.133 | 0.341 | 0.116 | 0.313 | 0.086 | 0.001 | 0.381 | 10.75 |
| [M0-s2](../pipeline/runs/M0-s2/acceptance_report.md) | 0.195 | 0.374 | 0.127 | 0.493 | 0.091 | 0.001 | 0.404 | 9.80 |
| [M1-s2](../pipeline/runs/M1-s2/acceptance_report.md) | 0.131 | 0.379 | 0.130 | 0.336 | 0.043 | 0.014 | 0.377 | 9.90 |
| [M2-s2](../pipeline/runs/M2-s2/acceptance_report.md) | 0.186 | 0.371 | 0.131 | 0.491 | 0.064 | 0.002 | 0.398 | 9.90 |

### M2 推理干预与换机复验

| 实验 | 三类均值 | mAP50 | mAP50–95 | 注射器 | 头端 | 短毛刷 | 宏 F1 | 推理 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [M2-s0-mean](../pipeline/runs/M2-s0-mean/acceptance_report.md) | 0.157 | 0.376 | 0.121 | 0.271 | 0.156 | 0.045 | — | 7.35 |
| [M2-s0-flip](../pipeline/runs/M2-s0-flip/acceptance_report.md) | 0.157 | 0.376 | 0.121 | 0.271 | 0.156 | 0.045 | — | 7.41 |
| [M2-s1-mean](../pipeline/runs/M2-s1-mean/acceptance_report.md) | 0.133 | 0.341 | 0.116 | 0.313 | 0.086 | 0.001 | 0.381 | 10.42 |
| [M2-s1-flip](../pipeline/runs/M2-s1-flip/acceptance_report.md) | 0.133 | 0.340 | 0.116 | 0.311 | 0.086 | 0.001 | 0.380 | 10.31 |
| [M2-s2-mean](../pipeline/runs/M2-s2-mean/acceptance_report.md) | 0.186 | 0.371 | 0.131 | 0.491 | 0.064 | 0.002 | 0.398 | 10.31 |
| [M2-s2-flip](../pipeline/runs/M2-s2-flip/acceptance_report.md) | 0.186 | 0.371 | 0.131 | 0.491 | 0.064 | 0.002 | 0.398 | 9.80 |
| [M2-s0-newbest](../pipeline/runs/M2-s0-newbest/acceptance_report.md) | 0.157 | 0.376 | 0.121 | 0.271 | 0.156 | 0.045 | 0.384 | 11.63 |
| [M2-s0-newalpha0](../pipeline/runs/M2-s0-newalpha0/acceptance_report.md) | 0.158 | 0.377 | 0.121 | 0.269 | 0.155 | 0.051 | 0.384 | 11.49 |
| [M2-s0-newlast](../pipeline/runs/M2-s0-newlast/acceptance_report.md) | 0.073 | 0.288 | 0.102 | 0.177 | 0.040 | 0.003 | 0.331 | 11.36 |
| [M2-s0-newlast-mean](../pipeline/runs/M2-s0-newlast-mean/acceptance_report.md) | 0.074 | 0.288 | 0.102 | 0.185 | 0.035 | 0.003 | 0.332 | 11.90 |
| [M2-s0-newlast-flip](../pipeline/runs/M2-s0-newlast-flip/acceptance_report.md) | 0.075 | 0.288 | 0.102 | 0.184 | 0.038 | 0.003 | 0.332 | 11.24 |
| M3 | — | — | — | — | — | — | — | — |
| M3 channel-mean | — | — | — | — | — | — | — | — |
| M3 channel-off | — | — | — | — | — | — | — | — |

### M3 通道门控（待 GPU）

M3 已实现空间与通道门控，并通过 CPU 子集流程检查；尚无正式 GPU 结果，不能填入上表。按 [HANDOVER §3a](HANDOVER.md#3a-m3-通道门控p1单独运行) 先跑单轮检查，再跑 seed 0 的 normal、channel-mean、channel-off。只把同 seed 的 M3−M2 作为通道门控增量，干预组不参与跨种子汇总。
