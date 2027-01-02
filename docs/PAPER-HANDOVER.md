# 论文交接 · 汇报后英文初稿

[PDF](../paper/main.pdf) 和 [LaTeX](../paper/main.tex) 已同步。正文围绕一个问题展开：细化检测网格究竟提高了哪些器械的检出能力？原稿的实验数字有更新，请以本节和原始报告为准。

## 组员接下来写什么

1. **回填 §5.5**。三种子实验已完成。用[配对消融汇总](post-presentation-experiments.md#三种子配对消融2027-01-02)替换 Planned comparison，保留固定网格的解释。三类主指标 M0、M1、M2 依次为 0.170、0.158、0.159，门控增量方向随种子变化。不要用历史 B0 代替 M0。
2. **区分类别与机制**。内镜头端 AP50 在三组 M2 对 M1 的比较中均上升，但 best 的空间干预对整体 AP 影响很小。注射器存在代价。短毛刷应同时给出固定阈值 F1，避免只凭候选覆盖判断可用性。
3. **注明范围**。数据来自 val，seed 0 与 seed 1、2 采用不同 PyTorch 版本。现有 FPS 只覆盖模型推理，尚无端到端延迟分位数。
4. **回写结论**。按实测结果更新摘要、引言最后一项、§5.5、讨论和结论。若只有注射器改善，限定到该类。若门控无收益，仍保留 M1 对照和原因分析。CPU 短跑只支持实现可用。
5. **定稿**。核对真实作者、学号、内部报告及参考文献。已迁移至课程提供的 CVPR 2027 v1 署名版，当前含参考文献 7 页；按[编译说明](../paper/README.md)重建引用，复查正文不超过 8 页。当前正文只列验证集实验。历史跨视角分析已用过 test，勿声称从未看过测试集，禁止将其用于调参。最后按[课程要求](course-requirements.md)整理权重、日志和论文。

## 数字从哪里来

| 内容 | 证据与限制 |
|---|---|
| 表 1、2 | [关键帧统计](viewpoint-stats.md)、[尺寸分桶](fpn-stats-gt.md)。前者含全部 split，后者仅 train + val。尺寸分桶不是实际正样本分配。 |
| 表 3 | [模块](../pipeline/utils/detail_fusion.py)、[测试](../pipeline/tests/test_detail_fusion.py)与本地模型计数。640 输入固定 8,400 个位置。 |
| 表 4、图 4 | [各组验收报告](../pipeline/runs/)，B1 用[合并结果](../pipeline/runs/B1_merged/summary.json)。B0 为 0.377，E1 的同批量对照是 [B0-b4-s0](../pipeline/runs/B0-b4-s0/acceptance_report.md) 的 0.384。图 4 取 E1 减 B0-b4。C2a 只用重跑版。 |
| §5.1 尺度召回 | [B0-b4](../pipeline/runs/B0-b4-s0/vis/scale_recall.md) 与 [E1](../pipeline/runs/E1/vis/scale_recall.md)，全量同类一对一匹配。 |
| 表 5 | [B0 候选覆盖](post-presentation-experiments.md)。允许重复覆盖，不能写作召回率。 |
| §5.4 与表 6 | [切片整图配对](../pipeline/runs/tiled_eval/B0/report.md) 用 0.342 作对照。[E5](../pipeline/runs/E5_rescue/smallwin/) 区分全量几何检查与均匀抽样 300 帧分类。耗时含裁窗、后处理和统计，不与纯推理 FPS 比。 |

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
