# 实验注册表(论文表格 ↔ runs 目录映射)

> **01/02 更新**　[方法设计、B0 候选诊断与消融排期](post-presentation-experiments.md)。M0/M1/M2 三种子对照与门控诊断已完成。

| 新编号 | 变量 | 状态 |
|---|---|---|
| M3-s0-smoke | 空间和通道门控，GPU 单轮 | CPU 子集另已验证，GPU 待跑 |
| M3-s0 | 与 M2 同配置，仅增加通道门控 | 待跑 |
| M3-s0-channel-mean / M3-s0-channel-off | 同一 best 的通道均值 / 单位增益 | 待 M3，无需重训 |
| M3-s1 / M3-s2 | 同种子配对复验 | 视机时安排 |

> 每次训练前查这张表取实验编号;跑完在下方勾选并填一行结果。
`runs/<编号>/`(含 weights、results.csv、args.yaml)就是提交物(2)训练日志,**不许删**。

## 命名与总则

- 实验目录:`runs/<编号>[_备注]/`,如 `runs/B0/`、`runs/E1_p2/`
- 公平性红线:所有实验 **epochs/patience/模型规模一致**,一次只改一个变量
- 选型看 **val**;test 结果只在最终报告统一跑一次
- 每个实验记录:日期 / GPU / 命令 / val mAP50 / 关键逐类 AP(直接抄 02_validate 输出)

## 汇报后方法消融（seed 0、1、2 已完成）

[单卡命令及交付要求](HANDOVER.md)按新入口重跑三组。

| 编号 | 设计 | 状态 |
|---|---|---|
| M0-s0 | 原始 YOLO11s，统一入口与初始化 | 01-01 已完成。val mAP50 0.342，验收 FAIL |
| M1-s0 | P3 加入浅层细节，固定门控为 1 | 01-01 已完成。val mAP50 0.342，验收 FAIL |
| M2-s0 | 相同细节分支，P4 预测空间门控 | 01-01 已完成。val mAP50 0.376，验收 FAIL。best 为第 1 轮 |
| M2-s0-mean / M2-s0-flip | 复用 M2 权重，空间均值或翻转门控 | 01-01 已完成。两者 val mAP50 均为 0.376 |

下表记录首组结果，跨种子统计见[配对消融](post-presentation-experiments.md#三种子配对消融2027-01-02)。seed 0 原始报告、权重和预测保持不动。

**M0-s0**　2027-01-01，RTX 4090，提交 `026c370`，ultralytics 8.4.230，torch 2.7.0a0。先跑 `M0-s0-smoke`（1 轮，val mAP50 0.305，报告和预测齐全，退出码 2），再跑正式训练。命令：`python 01_train.py unified_6cls --fusion M0 --weights yolo11s.pt --seed 0 --epochs 100 --imgsz 640 --batch 16 --workers 4 --device 0 --exp M0-s0`，随后 `python 02_validate.py M0-s0 --batch 1 --workers 4`。训练 36 轮、1.037 小时，第 16 轮最佳，峰值显存 5187 MiB。验证 5,173 帧：mAP50 **0.342**，mAP50-95 0.116，AP_small 0.020，FPS 144，参数量 9,430,114。逐类 AP50：hand 0.719 / ctrl 0.438 / mid 0.311 / syringe 0.550 / distal 0.025 / brush 0.007。报告见 [M0-s0](../pipeline/runs/M0-s0/acceptance_report.md)。单种子结果只作初步观察。

**M1-s0 / M2-s0**　同一天、同一张卡、同一初始化哈希。smoke 检查：M1 val mAP50 0.290，M2 0.284；`17_check_fusion.py` 确认三组 seed、版本和初始哈希一致。M2 smoke 的 mean/flip 最大输出差为 7.32 / 10.22。正式训练命令与 M0 相同，只改 `--fusion` 和 `--exp`。M1 训练 32 轮、0.979 小时，第 12 轮最佳。M2 训练 21 轮、0.658 小时，第 1 轮最佳。本段队列峰值显存 5489 MiB。

| 编号 | val mAP50 | mAP50-95 | AP_small | FPS | 参数量 | hand | ctrl | mid | syringe | distal | brush |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M0-s0 | 0.342 | 0.116 | 0.020 | 144 | 9,430,114 | 0.719 | 0.438 | 0.311 | 0.550 | 0.025 | 0.007 |
| M1-s0 | 0.342 | 0.123 | 0.044 | 143 | 9,495,907 | 0.839 | 0.428 | 0.338 | 0.401 | 0.044 | 0.002 |
| M2-s0 | 0.376 | 0.121 | 0.056 | 141 | 9,496,164 | 0.851 | 0.481 | 0.452 | 0.271 | 0.156 | 0.045 |
| M2-s0-mean | 0.376 | 0.121 | 0.056 | 136 | 9,496,164 | 0.851 | 0.481 | 0.452 | 0.271 | 0.156 | 0.045 |
| M2-s0-flip | 0.376 | 0.121 | 0.056 | 135 | 9,496,164 | 0.851 | 0.481 | 0.452 | 0.271 | 0.156 | 0.045 |

M2 best 的 α=0.0040，G 均值 0.968，空间方差 1.85×10⁻⁴；mean/flip 最大输出差为 0.036 / 0.032，验证指标与 normal 几乎相同。last 的 α=0.122，G 空间方差 0.043，干预输出差约 17。正式评测仍用 best。门控在 best 上几乎恒定，这一点先单独记录。检查日志见 `pipeline/check-s0-smoke.log` 与 `pipeline/check-s0.log`。

按报告三位小数，注射器、内镜头端、短毛刷 AP50 等权均值：M0-s0 **0.194**，M1-s0 **0.149**，M2-s0 **0.157**。M2 相对 M0 的六类 mAP50 从 0.342 升到 0.376，注射器 AP50 从 0.550 降到 0.271，抵消了头端和短刷的上升。seed 0 上还不能认定空间门控有效。

**seed 0 覆盖、同误报召回与 F1**　用三组 best 的全量 val 预测复算，报告见 [M-s0-metrics](../pipeline/runs/M-s0-metrics/report.md)，完整精度保留在本地 `metrics.json`。覆盖允许一个预测对应多个同类标注。IoU≥0.50 看定位，再叠加分数门槛看置信度过滤。

| 编号 | 类别 | IoU≥0.50 | IoU≥0.50 且分数≥0.05 | IoU≥0.50 且分数≥0.25 | IoU≥0.75 |
|---|---|---:|---:|---:|---:|
| M0-s0 | syringe | 661/786 (0.841) | 516/786 (0.656) | 396/786 (0.504) | 131/786 (0.167) |
| M0-s0 | scope_distal_end | 243/3270 (0.074) | 91/3270 (0.028) | 53/3270 (0.016) | 35/3270 (0.011) |
| M0-s0 | short_brush | 49/461 (0.106) | 5/461 (0.011) | 1/461 (0.002) | 3/461 (0.007) |
| M1-s0 | syringe | 633/786 (0.805) | 455/786 (0.579) | 314/786 (0.399) | 80/786 (0.102) |
| M1-s0 | scope_distal_end | 288/3270 (0.088) | 189/3270 (0.058) | 72/3270 (0.022) | 115/3270 (0.035) |
| M1-s0 | short_brush | 64/461 (0.139) | 0/461 (0.000) | 0/461 (0.000) | 5/461 (0.011) |
| M2-s0 | syringe | 592/786 (0.753) | 374/786 (0.476) | 218/786 (0.277) | 46/786 (0.059) |
| M2-s0 | scope_distal_end | 804/3270 (0.246) | 530/3270 (0.162) | 271/3270 (0.083) | 7/3270 (0.002) |
| M2-s0 | short_brush | 142/461 (0.308) | 20/461 (0.043) | 0/461 (0.000) | 27/461 (0.059) |

M2 的头端和短刷在 IoU≥0.50 上覆盖更高；头端 IoU≥0.75 只有 7/3270。注射器从定位到 conf≥0.25 的覆盖由 0.753 降到 0.277。短刷在 conf≥0.25 上三组都接近 0。

每 100 帧最多 1 个误报（5,173 帧预算 51）时的召回，以及 conf≥0.25、IoU≥0.5 的 F1：

| 编号 | syringe 召回 | distal 召回 | brush 召回 | 六类宏 F1 |
|---|---:|---:|---:|---:|
| M0-s0 | 0.302799 | 0.011927 | 0.008677 | 0.368837 |
| M1-s0 | 0.234097 | 0.021407 | 0.000000 | 0.363063 |
| M2-s0 | 0.104326 | 0.084404 | 0.041215 | 0.384369 |

逐类 FP/100 召回和 F1 见同一报告。val 为 5,173 帧、22,544 个标注，指纹 `c0efed31ebf58b8e`，覆盖计数与交接文档中的复核代码一致。

### 01/01–02 换机复验和补充训练

以 `1481ddc` 为基线，使用交接包的验证和离线指标脚本。新机器为 RTX 4090，驱动 570.211.01，Python 3.11、PyTorch 2.8.0+cu128、torchvision 0.23.0+cu128、Ultralytics 8.4.230、faster-coco-eval 1.8.1。所有组使用同一 YOLO11s 预训练文件。三个种子分别通过组内初始化哈希检查，见各组 `fusion.json`。seed 0 在原机器训练。

[复现命令](HANDOVER.md)使用 640 输入、训练 batch 16、验证 batch 1、workers 4、上限 100 轮和 patience 20。下表耗时与 GPU_mem 取训练日志，显存列为进度条显示最大值，未采集设备级峰值。新组 `args.yaml` 的数据和输出路径已改为相对 `pipeline/` 的路径。六组均完成验证，均未达到项目验收门槛。

| 编号 | 最佳轮/总轮 | 小时 | GPU_mem | mAP50 | mAP50–95 | AP_small | FPS | 参数量 | hand | ctrl | mid | syringe | distal | brush |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [M0-s1](../pipeline/runs/M0-s1/acceptance_report.md) | 10/30 | 1.186 | 4.51G | 0.365 | 0.127 | 0.029 | 93 | 9430114 | 0.827 | 0.647 | 0.351 | 0.333 | 0.027 | 0.003 |
| [M1-s1](../pipeline/runs/M1-s1/acceptance_report.md) | 10/30 | 1.241 | 4.78G | 0.371 | 0.127 | 0.042 | 91 | 9495907 | 0.803 | 0.556 | 0.281 | 0.521 | 0.062 | 0.003 |
| [M2-s1](../pipeline/runs/M2-s1/acceptance_report.md) | 2/22 | 0.948 | 4.80G | 0.341 | 0.116 | 0.036 | 93 | 9496164 | 0.823 | 0.399 | 0.423 | 0.313 | 0.086 | 0.001 |
| [M0-s2](../pipeline/runs/M0-s2/acceptance_report.md) | 2/22 | 1.555 | 4.53G | 0.374 | 0.127 | 0.033 | 102 | 9430114 | 0.788 | 0.401 | 0.473 | 0.493 | 0.091 | 0.001 |
| [M1-s2](../pipeline/runs/M1-s2/acceptance_report.md) | 2/22 | 1.579 | 4.79G | 0.379 | 0.130 | 0.025 | 101 | 9495907 | 0.881 | 0.530 | 0.470 | 0.336 | 0.043 | 0.014 |
| [M2-s2](../pipeline/runs/M2-s2/acceptance_report.md) | 1/21 | 1.512 | 4.82G | 0.371 | 0.131 | 0.054 | 101 | 9496164 | 0.829 | 0.336 | 0.506 | 0.491 | 0.064 | 0.002 |

- [seed 0 换机诊断](../pipeline/runs/M-s0-newmetrics/report.md)包括 newbest、newalpha0、newlast、newlast-mean、newlast-flip。复验 best 与原组六类 mAP50 同为 0.376。last 只与同一 last 的干预结果配对。
- [seed 1](../pipeline/runs/M-s1-metrics/report.md)和 [seed 2](../pipeline/runs/M-s2-metrics/report.md)各含三组 best 与两个 M2 门控干预。逐项报告及换机验证见[论文交接表](PAPER-HANDOVER.md#正式消融回填表)。
- 原始日志、预测、权重、全精度指标在本地结果包保留。新增 15 次验证均有报告和预测，未使用 test。验收 FAIL 表示指标低于门槛。



## 实验矩阵

| 编号 | 内容 | 命令(pipeline/ 下) | 状态 |
|------|------|--------------------|------|
| B0 | 单模型 6 类基线,默认超参 | `python 01_train.py unified_6cls --exp B0` | ✅ 完成(12-08,PotassiumFl) |
| B0-b4-s0 | 标准 YOLO11s，640、batch 4，与 E1 配对 | `python 01_train.py unified_6cls --model yolo11s.pt --imgsz 640 --batch 4 --epochs 100 --exp B0-b4-s0` → `python 02_validate.py B0-b4-s0 --batch 1` | 12-20 已完成（aurora-wy，seed 0） |
| B1 | 双模型分组(曦源现状) | `python 01_train.py group1_large --exp B1_large` + `group2_small --exp B1_small` | ✅ 完成(12-08,PotassiumFl,PR#3) |
| E1 | B0 + P2 检测头 | python 01_train.py unified_6cls --model models/yolo11s-p2.yaml --exp E1 | ✅ 完成(12-13,aurora-wy,PR#5) |
| E2 | B0 + 高分辨率 960 | `python 01_train.py unified_6cls --imgsz 960 --exp E2` | ✅ 完成(12-14,aurora-wy,PR#6;⚠️ batch=4 见结果表注) |
| E12 | E1+E2 组合 | `python 01_train.py unified_6cls --model models/yolo11s-p2.yaml --imgsz 960 --exp E12` | ✅ 完成(12-14,aurora-wy,PR#6;⚠️ batch=4 见结果表注) |
| E4 | B0 + mosaic_off(曦源探针:对 distal_end 有利) | `python 01_train.py unified_6cls --exp E4 --mosaic 0` | ✅ 完成(12-18,PR#10) |
| E5/R1 | 两阶段 ROI 分类救援(改架构:大类=B0,小类=滑窗+ResNet18+聚类成框;曦源生产路线的可出框版) | `python 10_roi_rescue.py build` → `train runs/E5_rescue` → `eval runs/E5_rescue runs/B0/weights/best.pt` | ✅ 裁片、阈值复测及 64px 小滑窗 GPU 对照已完成，见[交接 §7.1](HANDOVER.md) |
| E3 | B0 + SAHI 切片推理(推理侧,无训练) | `python 05_tiled_eval.py runs/B0/weights/best.pt unified_6cls --tile 320 --imgsz 640 --limit 100000` | ✅ 完成(12-10,PotassiumFl) |
| D | 解耦双检测头 | `python 01_train.py unified_6cls --model models/yolo11s-decoupled.yaml --exp D` | ✅ 完成(12-18,PotassiumFl,PR#8;含 D-smoke) |
| C2a | 噪声感知·数据级(关键帧占比过滤) | 数据集已预生成(见下 C2a 小节) | 已完成，t30/t50/t70 的 mAP50 分别为 0.346/0.326/0.242 |
| C-cap1 | 模型容量 yolo11m | python 01_train.py unified_6cls --model yolo11m.pt --exp C-cap1 | ✅ 完成(12-18,PR#10) |
| C-sch1 | 日程包:cos lr + label smoothing + close_mosaic | --cos-lr --label-smoothing 0.1 --close-mosaic 10 | ✅ 完成(12-18,PR#9) |
| C-res1 | 渐进分辨率(640→960 热启动) | --model runs/B0/weights/best.pt --imgsz 960 | 待做 |
| C-tta1 | TTA 推理 | 02_validate 加 augment=True | 待做，需透传 |
| C2b | 噪声感知·loss 级(插值降权) | `python 01_train.py unified_6cls --noise-aware --exp C2b` | 待做，先修路径再 smoke |
| A3 | copy-paste 增强(粘贴源=keyflags=1 人工框,类均匀采样) | `python 01_train.py unified_6cls_cp --exp A3`(数据集已生成:8,000 增强帧,brush/syr/distal 各 ~5,300 实例) | 已完成，mAP50 0.348 |

### 后续排期

详见 [GPU 实验交接 §7.2](HANDOVER.md)。B0-b4-s0 已完成独立验证。以下按方向登记，执行前先核对已有报告。

| 待做方向 | 对照与依赖 |
|---|---|
| P2 配对复验 | 已补齐 640、batch 4、seed 0 的标准模型，按资源补充 640 和 960 的配对种子 |
| E5 小窗、E3 放大与切片训练 | 分离窗口尺寸、步长、合并方式，补测 E12 切片 |
| C2a-t30 / t70、C2b | 固定验证集。C2b 先修路径，比较 λ=1、0.5、0.3、0.7 |
| A6 / C-frz1 | 分别用 --scale 0.9 或 --freeze 10，逐项训练 |
| 级联与数据补充 | 局部检测、定向补拍、训练集复核补标分别做对照 |
| C-ens1 / C-thr1 / 跟踪 | 优先离线处理，缺预测再补推理 |
| A5 与最终机位评估 | 锁定最终模型后共用一次 test 推理 |

## Smoke test(研究代码上卡第一步,1 epoch 几分钟)

```bash
# D 解耦头:能训完 1 epoch + 02_validate 能出 mAP 即通过
python 01_train.py unified_6cls --model models/yolo11s-decoupled.yaml --exp D-smoke --epochs 1 --batch 4
# C2b 噪声 loss:loss 曲线非零、数值不爆炸即通过
python 01_train.py unified_6cls --noise-aware --exp C2b-smoke --epochs 1 --batch 4
```

失败处理:D/C2b 是研究代码(按 ultralytics 8.3.x 接口写,本机无 GPU 未实跑):
报 AttributeError/签名不符 → 打开 site-packages/ultralytics/utils/loss.py 和
models/yolo/detect/train.py 对照修改 `utils/dualhead.py` / `utils/noise_aware.py` 的对应行;
E1(yaml 标准)和 C2a(纯数据)不依赖这些接口,不会失败。

## C2a 分组验收

t50 的有效重跑保留 6,679 张训练图。旧版各阈值计数包含被过滤的验证与测试样本，不再用作验收。t30、t70 在 `pipeline/` 下运行以下准备命令。生成脚本会重建目标目录，使用未占用的新路径。

```bash
python utils/kf_filter.py ../cleansight-yolo/unified_6cls ../cleansight-yolo/unified_6cls_kf30_v2 ../cleansight-yolo/keyflags 0.3
python utils/kf_filter.py ../cleansight-yolo/unified_6cls ../cleansight-yolo/unified_6cls_kf70_v2 ../cleansight-yolo/keyflags 0.7
```

逐一核对 val 5,173 帧、test 6,786 帧及文件名与原版完全一致后，用 `01_train.py` 分别训练两个新目录，实验名为 `C2a-t30` 和 `C2a-t70`。

只过滤训练集后的保留量：

| 阈值 | 训练帧 | hand | ctrl | mid | syringe | distal | brush | val mAP50 |
|---|---|---|---|---|---|---|---|---|
| t30 | 12094 | 20901 | 9440 | 9741 | 3935 | 6190 | 892 | 0.346 |
| t50 | 6679 | 10757 | 5444 | 5725 | 1548 | 2867 | 217 | 0.326 |
| t70 | 1621 | 2068 | 1335 | 1429 | 46 | 597 | 45 | 0.242 |

t70 的注射器和短刷训练框分别只剩 46 和 45，这两类验证 AP50 为 0。

## 配套分析/可视化(实验出结果后跑)

- FPN 层级证据图:`04_fpn_stats.py unified_6cls [weights]`(GT 侧现在就能跑)
- 画廊/混淆矩阵/尺度-召回:`06_visualize.py runs/<exp>/weights/best.pt unified_6cls`
- demo 视频:`07_stitch_demo.py runs/<exp>/weights/best.pt --video b004acff --split val`
- 论文主表:`08_collect_results.py`

## 已完成实验记录

(实验跑完后按此格式追加)

| 日期 | 编号 | GPU | val mAP50 | 关键逐类 AP | 备注 |
|------|------|-----|-----------|------------|------|
| 12-08 | B0 | 远程卡(53 min,epoch 29 早停) | **0.377** | hand 0.802 / ctrl 0.577 / mid 0.415 / syr 0.352 / **distal 0.112** / **brush 0.006**;AP_small 0.051 | 全默认超参,协议合规;验收 FAIL 符合预期——小类崩塌即论文动机 |
| 12-20 | [B0-b4-s0](../pipeline/runs/B0-b4-s0/acceptance_report.md) | RTX 4090 | **0.384** | hand 0.807 / ctrl 0.553 / mid 0.489 / syr 0.294 / distal 0.158 / brush 0.004 | 640、batch 4，训练 37 轮（第 17 轮最佳），验证 5,173 帧、22,544 个标注，mAP50–95 0.140，AP_small 0.035 |
| 12-13 | [E1](../pipeline/runs/E1/acceptance_report.md) | RTX 4090 | **0.385** | hand 0.805 / ctrl 0.488 / mid 0.462 / syr 0.483 / distal 0.066 / brush 0.004 | 640、batch 4，P2 头，mAP50–95 0.133，AP_small 0.046 |
| 12-08 | B1 | 同卡 | **0.338**(合并后) | hand 0.817 / ctrl 0.537 / mid 0.356 / syr 0.180 / distal 0.138 / brush 0.000;AP_small 0.031 | **双模型分组完败 B0**:mAP50 -0.039、AP_small 近半、参数 18.86M vs 9.43M、FPS 540 vs 1076 —— "分组=工程妥协"假设被证伪,解耦谱系研究价值成立 |
| 12-14 | E2(960) | 同卡 | **0.349** | hand 0.718 / ctrl 0.559 / mid 0.522 / syr 0.230 / distal 0.061 / brush 0.003;AP_small 0.016 | 低于 B0(0.377),全类下降 |
| 12-14 | E12(P2+960) | 同卡 | **0.383** | hand 0.751 / ctrl 0.526 / mid 0.429 / **syr 0.535(全场最佳)** / distal 0.050 / brush 0.008;AP_small 0.027 | syr 继续受益于 P2;distal 仍无起色 |
| 12-18 | D(解耦双头) | 同卡 | **0.325** | hand 0.783 / ctrl 0.444 / mid 0.319 / syr 0.373 / distal 0.031 / brush 0.000;AP_small 0.043;FPS 625;参数 9.36M | **解耦谱系四点完整**:B0 0.377 > E1 0.385(仅 syr)> B1 0.338 ≈ D 0.325。D 比 B1 还低且 syringe 未复现 E1 的收益 —— 小头带 P2 却没继承收益,提示拆分 assigner 后每头各自训练信号变弱(P2 锚点代价仍在)。**结论:在本数据上,任何形式的检测解耦都不如共享;P2 的收益来自共享头下的额外正样本,而非解耦本身**。注:D 的实现为研究代码(组员已修 8.4 兼容),不排除更精细的 loss 平滑可改善 |

| 12-18 | C-sch1(日程包) | 同卡 | 0.361 | hand 0.787 / ctrl 0.589 / mid 0.384 / syr 0.361 / distal 0.037;AP_small 0.015 | 低于 B0(0.377):cos lr + label smoothing + close_mosaic 无益。干净的负结果 |
| 12-18 | A3(copy-paste) | 同卡 | 0.348 | hand 0.812 / ctrl 0.685 / mid 0.324 / syr 0.250 / distal 0.017;AP_small 0.014 | 低于 B0。ctrl +0.11 但小类全降 —— 粘贴源太少(brush 229 框),合成增强在此场景无效。干净的负结果 |
| PR #11 | [C2a 全量重跑](../pipeline/runs/C2a/acceptance_report.md) | 见日志 | **0.326** | ctrl 0.283 / mid 0.555 / syringe 0.148 | 只过滤训练集，阈值 0.5 |
| 12-18 | C2a(首轮,**无效**) | 同卡 | (0.342)* | mid 0.925*、distal 0.242*、ctrl 0.089*、AP_small 0.192* | **数字不可用**:kf_filter 把 val/test 也过滤了(val 仅剩 995/5173),在简单子集上评测。已修复为只过滤 train 并重建三套数据集(val/test=5173/6786 与 B0 一致)。**已重跑，见上方有效结果**;ctrl 崩到 0.089 提示过滤可能系统性去掉某类样本(该类关键率 40.9%),重跑后要查 |
| 12-18 | E5 重跑 | 同卡 | 救援类全 0 | 大类回升(hand 0.696,仍低于 B0 0.802);救援类在 thr=0.6 下仍 0.0 | conf 修复生效(大类回升)。后续 0.3、0.4 各测前 300 帧，三类 AP50 仍为 0。192 像素窗口限制定位，不能据此判定分类器塌缩。见[交接 §7.1](HANDOVER.md) |
| 12-18 | C-cap1(yolo11m) | 同卡 | 0.375 | hand 0.810 / ctrl 0.449 / **mid 0.627(+0.21)** / syr 0.194 / **distal 0.159(+0.047)** / brush —;AP_small — | ≈ B0(0.377):**容量不是瓶颈**。mid 大涨、distal 小涨,但 syr 大跌(−0.16)—— 大模型重新分配了容量,最小类仍不行。yolo11m 参数 ~20M、训练时间×2,性价比低 |
| 12-18 | E4(mosaic off) | 同卡 | 0.337 | hand 0.803 / ctrl 0.375 / mid 0.384 / syr 0.389 / distal 0.059;AP_small — | < B0。**曦源探针的 distal +0.027 未复现**(0.059 vs 0.112);ctrl −0.20。mosaic 在全量训练下仍是正则化主力,关掉弊大于利。干净的负结果 |

**P2 配对比较**　同为 batch 4、seed 0，按 P2 版减标准版计算。640 下（E1 − B0-b4-s0）mAP50 为 +0.001，注射器 AP50 为 +0.189，头端为 −0.092，短刷按三位小数持平。960 下（E12 − E2）三类 AP50 分别变化 +0.305、−0.011、+0.005。两组中注射器均提高，头端均降低。每个配置只有一次结果，尚不能判断统计显著性。原 B0 使用 batch 16，单独保留作历史参照。

| 12-10 | E3 | RTX 4090 | **0.198**(切片) | hand 0.521 / ctrl 0.271 / mid 0.245 / syr 0.086 / distal 0.052 / brush 0.011;AP_small 0.034 | 同脚本整图 mAP50 0.342、mAP50-95 0.113、AP_small 0.054、FPS 125;切片 FPS 23、参数 9.43M。tile 320、overlap 0.25、val 全量 5173。六类 AP@0.5 全部下降。主表 B0 的 0.377 来自 `model.val()`,与这一列不是同一次推理。**解读:负结果 = 整图@640 训练与 tile@320 推理的尺度分布错配,佐证 E1(网络内尺度处理)优于无重训练盲切片;论文写为"slicing without retraining is not free"** |
