# 论文交接 · 汇报后英文初稿

[PDF](../paper/main.pdf) 和 [LaTeX](../paper/main.tex) 已同步。正文围绕一个问题展开：固定预测网格后，上下文引导的浅层细节融合能否改善小目标检测？原稿的实验数字有更新，请以本节和原始报告为准。

## 01/01 更新

[PR #16](https://github.com/lhh010/ScopePatrol/pull/16) 已完成 seed 0。[数据表与口径](post-presentation-experiments.md)已更新，正文 §5.1 已回填单种子结果。M3 已写入 §4.2 和图 4，仅做 CPU 流程检查，正式结果留空。

> At seed 0, M2 improved six-class mAP50 from 0.342 to 0.376 over M0. However, mean AP50 across the three target instruments fell from approximately 0.194 to 0.157. The loss on syringes outweighed the gains on distal ends and short brushes. Replacing or flipping the gate at the selected first-epoch checkpoint left the reported AP values unchanged to three decimal places. This limits the evidence for a benefit from spatial alignment.

## 组员接下来写什么

1. **补正式消融**。按 [GPU 交接](HANDOVER.md) 补齐 M0、M1、M2 的 seed 1、2。在 §5.1 表 4 补同种子的 M3−M2，对比 M3 best 的 normal、channel-mean、channel-off。区分平均增益与逐通道选择。M1−M0 估计引入细节的效果，M2−M1 估计门控增量。不能拿历史 B0 代替同环境 M0。先按同 seed 比较，补足三组种子再报均值和标准差。
2. **核对门控**。保留 seed 0 best 已有三组干预结果，补同一 last 的 normal、mean、flip 和 best 的 α=0，记录 α、G 的空间方差、输出变化。若 best 仍为常数，照实报告。若 M2 优于 M1 但两次干预没有影响，证据还不足以把收益归给空间对齐。
3. **补指标和误报代价**。复用[候选分析与评测口径](post-presentation-experiments.md)，报告每 100 帧最多 1 次误报下的逐类召回。固定置信度 0.25、IoU 0.50 另算逐类及宏 F1。不能用验收报告中平均精确率与平均召回率反推宏 F1。
4. **回写结论**。按实测结果更新摘要、引言最后一项、§5.1、讨论和结论。若只有注射器改善，限定到该类。若门控无收益，仍保留 M1 对照和原因分析。CPU 短跑只支持实现可用。
5. **定稿**。核对真实作者、学号、内部报告及参考文献。已迁移至课程提供的 CVPR 2027 v1 署名版，当前含参考文献 7 页。定稿后按[编译说明](../paper/README.md)重建引用，复查正文不超过 8 页。当前正文只列验证集实验。历史跨视角分析已用过 test，勿声称从未看过测试集，禁止将其用于调参。最后按[课程要求](course-requirements.md)整理权重、日志和论文。

## 数字从哪里来

| 内容 | 证据与限制 |
|---|---|
| 表 1、2 | [关键帧统计](viewpoint-stats.md)、[尺寸分桶](fpn-stats-gt.md)。前者含全部 split，后者仅 train + val。尺寸分桶不是实际正样本分配。 |
| 表 4 | [PR #16](https://github.com/lhh010/ScopePatrol/pull/16) 的三份独立验收报告。三类均值与 AP_small 分开。 |
| 表 3、图 4 | [模块](../pipeline/utils/detail_fusion.py)、[测试](../pipeline/tests/test_detail_fusion.py)与本地模型计数。640 输入固定 8,400 个位置。 |
| 表 5、图 5 | [各组验收报告](../pipeline/runs/)，B1 用[合并结果](../pipeline/runs/B1_merged/summary.json)。B0 为 0.377，E1 的同批量对照是 [B0-b4-s0](../pipeline/runs/B0-b4-s0/acceptance_report.md) 的 0.384。图 5 取 E1 减 B0-b4。C2a 只用重跑版。 |
| §5.2 尺度召回 | [B0-b4](../pipeline/runs/B0-b4-s0/vis/scale_recall.md) 与 [E1](../pipeline/runs/E1/vis/scale_recall.md)，全量同类一对一匹配。 |
| 表 6 | [B0 候选覆盖](post-presentation-experiments.md)。允许重复覆盖，不能写作召回率。 |
| §5.5 与表 7 | [切片整图配对](../pipeline/runs/tiled_eval/B0/report.md) 用 0.342 作对照。[E5](../pipeline/runs/E5_rescue/smallwin/) 区分全量几何检查与均匀抽样 300 帧分类。耗时含裁窗、后处理和统计，不与纯推理 FPS 比。 |

## 正式消融回填表

下表为 seed 0。每个新 seed 复制空表，last 行只作诊断。横线表示待测，不能按零处理。另保留六类完整指标及运行日志。

| 组别 | mAP50 | mAP50–95 | 注射器 AP50 | 内镜头端 AP50 | 短毛刷 AP50 | 宏 F1 | ms/帧 |
|---|---|---|---|---|---|---|---|
| M0 | 0.342 | 0.116 | 0.550 | 0.025 | 0.007 | — | — |
| M1 | 0.342 | 0.123 | 0.401 | 0.044 | 0.002 | — | — |
| M2 | 0.376 | 0.121 | 0.271 | 0.156 | 0.045 | — | — |
| M2 mean | 0.376 | 0.121 | 0.271 | 0.156 | 0.045 | — | — |
| M2 flip | 0.376 | 0.121 | 0.271 | 0.156 | 0.045 | — | — |
| M2 best α=0 | — | — | — | — | — | — | — |
| M2 last normal | — | — | — | — | — | — | — |
| M2 last mean | — | — | — | — | — | — | — |
| M2 last flip | — | — | — | — | — | — | — |
| M3 | — | — | — | — | — | — | — |
| M3 channel-mean | — | — | — | — | — | — | — |
| M3 channel-off | — | — | — | — | — | — | — |
