# ScopePatrol 实验交接（2027-01-02）

> [PR #16](https://github.com/lhh010/ScopePatrol/pull/16) 已完成 M0–M2 三种子对照、门控干预和换机复验。M3 通道门控已实现并通过 CPU 流程检查，正式 GPU 实验待跑。

> 新接手的组员从这份文档开始。配套:[TODO.md](../TODO.md)(任务池)、
[experiment-registry.md](experiment-registry.md)(实验编号与命令)、
[task-assignments.md](task-assignments.md)(分工)、
[innovation-plan.md](innovation-plan.md)(创新点设计)。

## M0–M3 单卡实验交接

**截止前安排**　M0–M2 三种子的训练和 val 已完成。优先保留 10 组最终 test 推理机时，按第 1 节准备环境后直接执行下方「最终 Test 跑批」。M3 若来不及完成 val，先锁定 P0 方案。

**三种子结果已归档，不要重复启动。** [结果与判断标准](post-presentation-experiments.md)记录了 M0/M1/M2 的配对统计。M2 最佳权重都来自前两轮；best 的空间干预在报告精度下最多改变六类 mAP50 0.001。三组均未达业务验收线，但训练、验证和离线复算均已正常结束。

| 优先级 | 任务 | 状态 / 操作 |
|---|---|---|
| P0 | 最终 test，M0–M2 三种子及 B0 | 待跑，见下方命令 |
| P0 | M0/M1/M2 三种子配对（val） | ✅ 已完成，结果见注册表与论文交接 |
| P0 | M2 last、α=0、mean、flip 诊断 | ✅ 已完成，不参与选模 |
| P0 | 候选覆盖、同误报召回、固定阈值 F1 | ✅ 已完成，报告在 runs/M-s*-metrics |
| P1 | M3 单轮检查、seed 0 与两次通道干预 | 待 GPU，第 3a 节，复用同 seed 的 M2 |
| P2 | M3 seed 1、2，空间干预 | 视机时安排 |

### 1　准备环境

以下示例假定 origin 指向 lhh010/ScopePatrol。使用 fork 时先将上游 dev 同步到包含本次 M3 实现的工作分支，保留 PR #16 的本地记录和权重，跳过示例的切换与拉取操作。在干净的仓库根目录、已安装 CUDA 版 PyTorch 的环境下执行。以下各段共用同一个 Bash 会话。单卡示例用 0 号卡，已有调度器分配时遵守分配。数据与原始 `yolo11s.pt` 需另行准备，勿用 B0 的 best.pt 替代。必须保留本仓库 `pipeline/utils`，自定义权重重载依赖它。

```bash
set -euo pipefail
git switch dev
git pull --ff-only origin dev
git rev-parse HEAD
cd pipeline
python 01_train.py --help | grep -F M3
export CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0}
python -m pip install -r requirements.txt ultralytics==8.4.230 faster-coco-eval
python -c 'import torch,ultralytics; assert torch.cuda.is_available(); print(torch.__version__,ultralytics.__version__,torch.cuda.get_device_name(0))'
test -s yolo11s.pt
cat ../cleansight-yolo/unified_6cls/data.yaml
python -m unittest discover -s tests -v
```

核对 unified_6cls 六类顺序与数据版本，train 23,196 帧、val 5,173 帧。训练与选模只用 train 和 val。三组用同一环境、同一张卡和同一份权重。以下命令使用默认 patience 20，单卡运行，不加 `--model` 或 `--noise-aware`。

### 最终 Test 跑批

**P0 待跑，先冻结方案。** 用 val 选好的 best.pt 做推理，禁止按 test 改阈值、挑种子、调参或换权重。M0–M2 的三种子实验和补充干预均只用 val。B0 历史上已用 test 做过跨机位分析，论文中需披露。此次不重训，不跑 last、mean、flip 或 alpha0。若计划加入 M3，先完成 val 选模并锁定参评名单，再查看任何 test 结果。

| 顺序 | 评估范围 | 用途 |
|---|---|---|
| P0 | M0、M1、M2 × seed 0/1/2，共 9 组 | 论文主表，按相同 seed 比较 |
| P0 | B0，共 1 组 | 同协议的历史参考，不混入三种子统计 |
| P1 | B0-b4-s0、E1 | 同 batch 的 P2 对照 |
| P1 | 已冻结的 M3 | 仅与同 seed 的 M2 比，单次结果单列 |
| P2 | 其他预先选定的历史实验 | 机时不足可省略，机位分析复用预测 |

按第 1 节准备环境后，在 GPU 机的 `pipeline/` 下用同一 Bash 会话执行以下命令。Git 没有权重和全量预测，先从原训练机收齐各组的 `runs/<组名>/weights/best.pt`，保留 args.yaml 和 fusion.json。若分机运行，每台只执行持有的组，再集中汇总。test 统一读取本机 `../cleansight-yolo/unified_6cls/data.yaml`，不会沿用训练机绝对路径。核对 path 和六类顺序，确认 test 指向 images/test。

```bash
set -euo pipefail
python 02_validate.py --help | grep -F -- '--split'
python 18_m_metrics.py --help | grep -F -- '--split'
python -c 'import torch, faster_coco_eval, ultralytics; assert torch.cuda.is_available(); print(torch.__version__, ultralytics.__version__, torch.cuda.get_device_name(0))'
cat ../cleansight-yolo/unified_6cls/data.yaml
final=runs/final_test
mkdir -p "$final"
run_final() {
    local g=$1 rc=0 file
    local dest="$final/$g"
    test -s "runs/$g/weights/best.pt" || { echo "Missing best.pt: $g"; return 1; }
    if [[ -e "$dest" ]]; then echo "Check existing output: $dest"; return 1; fi
    git rev-parse HEAD > "$final/$g.source.log"
    sha256sum "runs/$g/weights/best.pt" >> "$final/$g.source.log"
    python 02_validate.py "$g" --split test --ckpt best --batch 1 --workers 4 \
        > "$final/$g.eval.log" 2>&1 || rc=$?
    tail -n 15 "$final/$g.eval.log"
    if (( rc != 0 && rc != 2 )); then return "$rc"; fi
    for file in acceptance_report.md metrics.json predictions.json; do
        test -s "$dest/$file" || { echo "Missing $dest/$file"; return 1; }
    done
    if (( rc == 2 )); then grep -Fq '未通过验收' "$final/$g.eval.log" || return 1; fi
}
# P0，按 seed 完成配对。中断后只补缺失组，已完成的不要重跑。
for seed in 0 1 2; do
    for mode in M0 M1 M2; do run_final "$mode-s$seed"; done
done
run_final B0
```

**离线复算 P0**。将相应的 `runs/final_test/<组名>/`（含 predictions.json）汇集到同一台机器后执行。仅需 CPU。每个 --out 使用新目录，不能指向单模型目录或已有 val 报告。若仅离线步骤失败，保留预测并换一个空目录复算。

```bash
set -euo pipefail
for seed in 0 1 2; do
    python 18_m_metrics.py "M0-s$seed" "M1-s$seed" "M2-s$seed" \
        --split test --out "runs/final_test/summary-s$seed"
done
python 18_m_metrics.py B0 --split test --out runs/final_test/summary-B0
```

**P1 可选**。复用上面的 run_final，只有方案中预先纳入对应模型时才执行。M3 的示例假定 seed 0 已完成正式训练。

```bash
run_final B0-b4-s0
run_final E1
python 18_m_metrics.py B0-b4-s0 E1 --split test --out runs/final_test/summary-P2
# run_final M3-s0
# python 18_m_metrics.py M2-s0 M3-s0 --split test --out runs/final_test/summary-M3-s0
```

**收数与异常处理**

- 02 默认 val，test 必须显式指定组名。退出 2 只有在日志明确为未通过验收且三项产物完整时才可继续。其他错误先查日志、路径、数据和显存。残缺目录先另存排查，勿覆盖。固定 640 输入的上述模型保持相同评估环境与 batch。
- 核对每组 6,786 帧、六类顺序、AP_small 非空。18 汇总目录含 report.md 和 metrics.json。固定 F1 用 conf≥0.25、IoU≥0.50；单类每百帧一个误报的预算为 67。扫描所得召回只作曲线描述，不将 test 分数下限作为部署阈值。候选覆盖允许重复匹配。
- 给论文主笔提交各组验收 Markdown 和离线报告。保留原始 JSON、日志、权重哈希供核查，大文件不要提交 Git。用未四舍五入的 metrics.json 统计六类 mAP50、mAP50–95、AP_small、逐类 AP50、宏 F1。每个 seed 先算注射器、内镜头端、短毛刷 AP50 的算术平均，再报三种子均值和样本标准差，以及同 seed 的 M1−M0、M2−M1 和 M2−M0。val 和 test 分表呈现。

### 2　加载训练和验证函数

```bash
batch=16
workers=4
train_group() {
    local mode=$1 seed=$2 epochs=$3 name=$4
    if [[ -e "runs/$name" || -e "$name.train.log" ]]; then echo "Existing run: $name"; return 1; fi
    python 01_train.py unified_6cls --fusion "$mode" --weights yolo11s.pt \
        --seed "$seed" --epochs "$epochs" --imgsz 640 --batch "$batch" \
        --workers "$workers" --device 0 --exp "$name" 2>&1 | tee "$name.train.log"
}
validate_group() {
    local name=$1 gate=${2:-normal} rc=0 out=$1
    if [[ "$gate" != normal ]]; then out="$name-$gate"; fi
    if [[ -e "runs/$out/acceptance_report.md" || -e "runs/${out}_val" ]]; then
        echo "Existing validation output for $out"; return 1
    fi
    python 02_validate.py "$name" --batch 1 --workers "$workers" --gate "$gate" || rc=$?
    if [[ $rc != 0 && $rc != 2 ]]; then return "$rc"; fi
    test -s "runs/$out/acceptance_report.md"
    test -s "runs/${out}_val/predictions.json"
}
```

以下仅供新环境单轮复核。已有 smoke 的机器跳过此段。

```bash
for mode in M0 M1 M2; do
    train_group "$mode" 0 1 "$mode-s0-smoke"
    validate_group "$mode-s0-smoke"
done
python 17_check_fusion.py M0-s0-smoke M1-s0-smoke M2-s0-smoke
```

- `17_check_fusion.py` 按 M0、M1、M2 顺序核对 seed、环境、预训练文件和六类初始参数哈希。再用最多四帧检查 M2 的 α、G 均值、空间方差和干预前后的最大输出差。哈希不一致先停。α 从 0 开始，第一次更新门控梯度可为零。若两份权重都提示无变化，检查有效优化步数、梯度和模型加载，再决定是否开长跑。
- 本地 CPU 用真实数据子集 24 张训练、8 张验证，160 输入、batch 2，三组各跑一轮。M2 加跑四轮后，best 仍为常数门控，last 的 G 空间方差约 1.31×10⁻⁶，两种干预均改变预测。此检查只说明分支能学习。正式评测统一用 best，不能因 last 更活跃就换权重。
- 仅 `02_validate.py` 完整生成报告及预测时，退出码 2 可按业务指标未达标记录。其他报错、缺报告、缺预测均先排查。显存不足就三组统一降到 batch 4，使用新编号从 M0 重跑。名称必须未占用，重跑请同步改训练、验证与检查名称，保留旧日志。

### 3　正式实验与干预

```bash
run_seed() {
    local seed=$1 mode name
    for mode in M0 M1 M2; do
        name="$mode-s$seed"
        train_group "$mode" "$seed" 100 "$name"
        validate_group "$name"
    done
    python 17_check_fusion.py "M0-s$seed" "M1-s$seed" "M2-s$seed" | tee "check-s$seed.log"
    validate_group "M2-s$seed" mean
    validate_group "M2-s$seed" flip
}
# 只启动缺少的完整组。部分完成时按第 2 节函数单独补缺。
run_seed 1
run_seed 2
```

mean 把每张图的门控替换为空间均值，flip 水平翻转门控。两者复用同一 M2 best，无需重训。报告分别保存在 `runs/M2-s0-mean/` 与 `runs/M2-s0-flip/`。若 best 的门控几乎恒定，先报告这一事实，不能据此断言空间信息无用。

**交付**　记录提交号、GPU、命令、训练时长和峰值显存。将各组 `args.yaml`、`fusion.json`、`results.csv`、`acceptance_report.md` 和检查结果汇总到[注册表](experiment-registry.md)。按同 seed 报告六类 mAP50、mAP50-95、逐类 AP50、AP_small、参数量和 batch 1 推理耗时，重点看短毛刷、内镜头端和其余四类的变化。保留原始日志、best/last 和 `runs/<编号>_val/predictions.json` 供复核，大文件不进 Git。单种子结果仅作初步观察。

### 3a　M3 通道门控（P1，单独运行）

先完成第 1 节、加载第 2 节的两个函数。在原 GPU 环境的 pipeline 目录运行，沿用 640 / batch 16 / workers 4、100 轮上限、patience 20。**第 3 节 run_seed 只跑 M0–M2，已有这三组时直接跳到这里。** 从同一份原始 yolo11s.pt 初始化，不能接着 M2 的 best 训练。

先做一次单轮检查。原机器若无前三组 smoke 的 fusion.json，可先跑 M3 冒烟和独立验证，正式比较前务必找回同 seed 的四份元数据及 M2 权重。PR 的训练记录不含权重。

```bash
train_group M3 0 1 M3-s0-smoke
validate_group M3-s0-smoke
python 17_check_fusion.py M0-s0-smoke M1-s0-smoke M2-s0-smoke M3-s0-smoke
```

单轮检查正常再跑正式组。下列函数会在训练前检查配对材料，M3 每个 seed 只训练一次。若只剩验证未跑，调用 validate_group，不要从头启动训练。

```bash
run_m3() {
    local seed=$1 mode gate name="M3-s$1"
    for mode in M0 M1 M2; do
        test -s "runs/$mode-s$seed/fusion.json"
    done
    test -s "runs/M2-s$seed/weights/best.pt"
    test -s "runs/M2-s$seed/weights/last.pt"
    train_group M3 "$seed" 100 "$name"
    python 17_check_fusion.py "M0-s$seed" "M1-s$seed" "M2-s$seed" "$name" | tee "check-$name.log"
    for gate in normal channel-mean channel-off; do
        validate_group "$name" "$gate"
    done
}
run_m3 0
# M0–M2 同种子齐全且有机时再补
# run_m3 1
# run_m3 2
```

- 17_check_fusion 校验四组初始权重、seed 和软件版本。核对 args.yaml 的实际配置、日志中优化器及训练集版本。默认只取四张验证帧，看 best 和 last 的 α、空间方差、通道方差及跨图方差。通道方差大而跨图方差小，可能只学到了固定偏好。探针统计不能代表全量性能。
- channel-mean 对每张图的 128 个权重取均值，保留平均增益。channel-off 把通道权重置为 1，保留空间门控。两次都复用同一 M3 best，**关闭通道不等于重训 M2**。mean 和 flip 只干预空间门控，有余量再跑。输出分别为 runs/M3-s0、runs/M3-s0-channel-mean、runs/M3-s0-channel-off，各自预测目录后缀为 _val。
- 初始 α=0，最后一层通道投影也为零。第一步先更新 α，再更新输出投影，之后隐藏层才可能有梯度。若正式训练的 best 和 last 都无变化，先查有效优化步数、梯度、半精度舍入及权重加载。不要直接归为负结果。
- 正式比较先按同 seed 算 M3−M2，主指标为注射器、内镜头端、短毛刷 AP50 的等权均值，另报逐类 AP50、六类 mAP50、mAP50–95、AP_small、F1 和延迟。若只有单次结果，明确标注。两个通道干预都不改变指标时，不主张提升来自通道选择。
- 本地已用 24 张训练和 8 张验证帧，160 输入、batch 2、CPU 跑 6 轮，重载及五种推理路径通过。小样本未达业务验收线，不计入论文精度表。

### 4　已有 seed 0 权重的补实验

在原训练机器的 pipeline 目录运行，先加载第 2 节的函数。PR 只提供训练记录，权重和全量预测需从原实验目录读取。先确认 M2-s0 的 args.yaml 仍指向同一份 unified_6cls。以下命令只创建独立诊断目录，原 best 和 last 保持不变。已有同名输出时先核对，勿覆盖。

```bash
set -euo pipefail
test -s runs/M2-s0/weights/last.pt
test -s runs/M2-s0/weights/best.pt
python - <<'PY'
from pathlib import Path
from shutil import copyfile
from ultralytics import YOLO
import torch
src = Path("runs/M2-s0")
for suffix in ("last", "last-mean", "last-flip", "alpha0"):
    for tail in ("", "_val"):
        path = Path(f"{src}-{suffix}{tail}")
        if path.exists():
            raise FileExistsError(path)
for suffix in ("last", "alpha0"):
    dst = Path(f"{src}-{suffix}")
    (dst / "weights").mkdir(parents=True)
    copyfile(src / "args.yaml", dst / "args.yaml")
    out = dst / "weights/best.pt"
    if suffix == "last":
        copyfile(src / "weights/last.pt", out)
    else:
        model = YOLO(str(src / "weights/best.pt"))
        with torch.no_grad():
            model.model.model[-1].fusion.alpha.zero_()
        model.save(str(out))
        assert YOLO(str(out)).model.model[-1].fusion.alpha.item() == 0
PY
# P0，02_validate 默认读 best.pt，诊断目录中的文件是 last.pt 的副本
for gate in normal mean flip; do
    validate_group M2-s0-last "$gate"
done
# P1，仅在 M2 best 上关闭整个细节残差
validate_group M2-s0-alpha0
```

分别比较 last 的三种推理，以及原 best 与 alpha0。不要跨轮次归因。关闭 α 同时移除细节与门控，无法单独验证空间选择。记录每组检查点来源、逐类 AP50、三类均值和六类 mAP50，保留未舍入值。若只有三位小数，注明精度限制。

### 5　CPU 评估可与 GPU 训练并行

- P0　从 [候选复核代码](post-presentation-experiments.md) 出发，将 B0_val 依次换成 M0-s0_val、M1-s0_val、M2-s0_val，读取各自的 predictions.json。核对 5,173 帧、22,544 个标注和指纹 c0efed31ebf58b8e。报三类在 IoU 0.30 / 0.50 / 0.75 的覆盖数，并在 IoU 0.50 下另列分数 ≥0.05 和 ≥0.25。缺文件请从原 best 复验到新目录，勿把缺数据记为零。
- P1　同帧同类、IoU ≥0.50 一对一匹配。每类按置信度降序扫描，同分整组纳入，累计 FP ≤51 时取最高召回。固定分数 ≥0.25 另报 TP、FP、FN 和 F1 = 2TP / (2TP + FP + FN)，六类 F1 取等权平均。候选覆盖允许重复命中，不能拿来算 F1。
- 回传精简结果表和复算脚本，原始权重和预测保留在实验机。按[论文交接](PAPER-HANDOVER.md)填表。

## 1. 项目一页纸

- 任务:内镜清洗消毒视频的 6 类目标检测(hand / scope_control_body / scope_mid_section / syringe / scope_distal_end / short_brush)
- 数据:ModelScope `cleansight-yolo`(35k 帧统一数据集),视频级 split 无泄漏
- 已证实的核心难点:① 同图 40× 尺度悬殊(distal_end 中位 0.30% 面积);② 约 68.8% 监督框推定来自插值(31.2% 关键率);③ 类不平衡 14×
- 三条实验主线:解耦谱系(B0→B1→D→级联)/ 元信息感知训练(keyflags、ec_tags)/ 分层架构(E5 两阶段救援)

## 2. 当前状态

**汇报用的同批量对比见 §7.2。** B0-b4-s0 与 E1 均使用 640 输入、训练 batch 4、seed 0。实验命令见[注册表](experiment-registry.md)。

**汇报已于 12-23 完成。论文提交:2027-01-05。**

| 实验 | 状态 | 六类 mAP50 | 说明 |
|---|---|---|---|
| B0 单模型基线 | 已验证 | **0.377** | 640、训练 batch 16，保留作原始基线 |
| [B0-b4-s0](../pipeline/runs/B0-b4-s0/acceptance_report.md) | 已验证 | 0.384 | 640、batch 4，作为 E1 的标准模型对照 |
| M0 统一入口复现 | ✅ 三种子 | 0.360 ± 0.017 | 三类 AP50 均值 0.170 ± 0.042 |
| M1 浅层细节 | ✅ 三种子 | 0.364 ± 0.019 | 三类 AP50 均值 0.158 ± 0.033 |
| M2 空间门控 | ✅ 三种子 | 0.363 ± 0.019 | 三类 AP50 均值 0.159 ± 0.026；头端相对 M1 三次均升 |
| M3 空间 + 通道门控 | CPU 流程通过 | — | GPU 待跑，不能填入精度表 |
| B1 双模型分组 | ✅ | 0.338 | 拆分更差,参数×2 |
| D 单骨干双头 | ✅ 12-18 | 0.325 | 拆 assigner 更差;syringe 未复现 E1 收益 |
| E1 +P2 头 | ✅ | 0.385 | 相比 B0-b4-s0，注射器 AP50 +0.189，头端 −0.092 |
| E2 960 | 已验证 | 0.349 | 训练 batch 4，与 E12 配对 |
| E12 P2+960 | 已验证 | 0.383 | 注射器 AP50 0.535 |
| E3 切片推理 | 已完成 | 0.342 / 0.198 / 0.125 | 独立脚本，依次为整图、原尺寸切片、放大切片 |
| C-sch1 日程包 | ✅ 12-18 | 0.361 | 干净负结果 |
| A3 copy-paste | ✅ 12-18 | 0.348 | 干净负结果(brush 粘贴源仅 229) |
| C2a 整帧筛选 | 已完成 | 0.346 / 0.326 / 0.242 | 仅筛训练集，依次为 30%、50%、70%。首轮误筛验证集的结果作废 |
| E5 滑窗分类 | 全量几何检查、300 帧分类及 64px 小窗 GPU 对照完成 | — | 三类小目标单独评测，见 §7.1 |
| E4 关闭拼图 | 已完成 | 0.337 | 低于 B0 |
| C-cap1 YOLO11m | 已完成 | 0.375 | 头端提高，注射器下降 |
| C2b 图像降权 | 单轮检查通过 | — | 尚无正式降权效果对照 |

**P2 配对结果。** 两种分辨率均固定训练 batch 4、seed 0。640 下 B0-b4-s0 → E1 的 mAP50 为 0.384 → 0.385，mAP50–95 为 0.140 → 0.133，AP_small 为 0.035 → 0.046。注射器 AP50 提高 0.189，头端下降 0.092，短刷均为 0.004。960 下 E2 → E12 的注射器 AP50 从 0.230 升至 0.535，头端从 0.061 降至 0.050。每组仅一个种子，不能据此推断所有小目标均受益。

## 3. 上手步骤(GPU 机器)

```bash
git clone https://github.com/lhh010/ScopePatrol.git && cd ScopePatrol
# 数据集:ModelScope 申请下载 cleansight-yolo,解压到 ScopePatrol/cleansight-yolo/
cd pipeline
pip install ultralytics==8.3.* pyyaml   # 训练/验证还需 torch(CUDA 版)
python 00_build_unified.py              # 重建 unified_6cls(硬链接,几分钟)
python 03_build_keyflags.py             # 重建 keyflags(需要 ../data/ls_exports/ 见下)
python 01_train.py unified_6cls --exp B0   # 训练入口,--model/--exp/--imgsz/--noise-aware 见 docstring
```

注意:LS 导出 JSON(`data/ls_exports/project-*.json`,含关键帧)不入 git;
需要重建 keyflags 时向项目负责人要文件,或从 LS 重新导出 yolo-train/yolo-test 两个项目。
E5 救援实验的裁片数据(`runs/E5_rescue/crops/`)同在本机不入 git,重建命令:注册表 E5 行。

## 4. 红线(违反=返工)

1. **test 集只在最终报告跑一次**;选模型/调超参一律用 val
2. 训练预算所有实验一致:yolo11s、默认超参、epochs 100 / patience 20;消融一次只开一个开关
3. `runs/<实验名>/` 是提交物(2)训练日志,**不许删**;新例外规则已允许 results.csv/args.yaml/md 入 git——跑完就 commit
4. 实验命名按注册表编号(B0/B1/E1/D/C2a...),别自造名字
5. fps 漂移:任何用 LS 帧号的脚本必须过 lsexport.py 的 fps_scale(cleansight 踩过的坑)
6. 改动走 dev 分支 PR,别直接 push main

## 5. 论文状态 → 详见 [PAPER-HANDOVER.md](PAPER-HANDOVER.md)(论文已交接给组员)

- `paper/main.tex` → `main.pdf`:**已迁移至课程提供的 CVPR 2027 v1 署名版 + BibTeX**,当前含参考文献 7 页(本机 pdflatex 编译通过)。正文围绕固定预测网格上的浅层细节融合展开;三种子结果与 M3 待测状态见[论文交接](PAPER-HANDOVER.md)。
- 论文中区分 E5 几何覆盖、分类与成框结果。C2b 已跑通一轮，正式训练和级联实验待做。
- 汇报使用本地 `slides/pre-1223/ScopePatrol-final.pptx`。PPT 和讲稿仅保存在本地，勿用旧脚本覆盖。

- 截止 2027-01-05,elearning 三件套:代码+权重(外链)、训练日志(runs)、论文 PDF(正文 ≤8 页)

## 6. 脚本速查(pipeline/ 下)

| 脚本 | 用途 | 需 GPU? |
|---|---|---|
| 00_build_unified.py | 两组合并成 6 类数据集 | 否 |
| 01_train.py | 训练(所有实验入口) | 是 |
| 02_validate.py / 02_validate_b1.py | 验收报告 | 是 |
| 03_build_keyflags.py | 关键帧/插值标记(噪声感知数据) | 否 |
| 04_fpn_stats.py | FPN 层级证据图(GT 侧无需 GPU) | 可选 |
| 05_tiled_eval.py | E3 切片推理评测 | 是 |
| 06_visualize.py | 尺度召回、混淆矩阵与样例 | 读验证 JSON 无需 GPU，直接用权重推理时需要 |
| 07_stitch_demo.py | 检测回拼 demo 视频 | 是 |
| 08_collect_results.py | 汇总 runs → 论文主表 | 否 |
| 09_viewpoint_stats.py | 跨视角统计/分组 AP | 视角 AP 需 GPU |
| 10_roi_rescue.py | E5 两阶段救援(build 本机可跑) | train/eval 是 |
| 11_paste_aug.py | A3 copy-paste 数据集生成 | 否 |
| 12_paper_figures.py | 论文用图(fig1-3) | 否 |
| 13_charts.py | 论文/PPT 图表(B0 逐类条形、cost-accuracy 散点) | 否 |
| 14_ppt_figures.py | PPT 专用图(尺度/关键帧/分化哑铃/解耦谱系) | 否 |
| 15_class_cards.py | PPT 六类目标卡片 | 否 |
| 16_e5_smallwin.py | E5 全量几何检查及均匀抽样小窗分类 | 几何检查用 CPU，分类用 GPU |
| utils/kf_filter.py | C2a 数据集(12-18 修正:**只过滤 train**) | 否 |

## 7. 实验交接

- [x] C2a 重跑、E4、C-cap1、A3 和 E5 阈值复测已归档。B0 与 E1 的全量尺度召回和混淆矩阵已提交。
- [x] E5 小窗、E3 放大切片、C2a 三档阈值、C2b 单轮检查及 B0-b4-s0 验证已归档。
- [x] 完成 §7.2 的 B0-b4-s0 与 E1 全量诊断。原 B0 的尺度召回与混淆矩阵仍对应 batch 16。
- [ ] 提交前检查课程模板、作者与导师信息、训练日志及模型权重，计时排练。

## 7.1 E5 小滑窗对照实验

**已确认的结果**　[原始实现](../pipeline/10_roi_rescue.py)使用 192 × 192 窗口、64 像素步长。ResNet18 只判断类别，最终用相邻同类窗口的外接矩形定位。[阈值 0.6](../pipeline/runs/E5_rescue/report_thr0.6_fullval.md) 覆盖 5,173 帧，[0.3](../pipeline/runs/E5_rescue/report_thr0.3_limit300.md) 和 [0.4](../pipeline/runs/E5_rescue/report_thr0.4_limit300.md) 各测前 300 帧。全量评测三类 AP50 均为零。两次低阈值报告中，注射器和短刷均没有真实框，不能用报告中的零值评价这两类，也不能据此断言三个阈值下效果相同。

**为什么改窗口**　预测框面积至少为 192²，交集至多等于真实框面积。验证集中三类小目标的 4,517 个真实框都小于 192²/2，因此现有成框规则下没有一个能达到 IoU ≥ 0.5。降低分类阈值不能解除这个限制，也不能据此认定分类器已塌缩。

以第 15 页约 69 × 65 的短刷框为例，192 窗口完全覆盖它时，IoU 约为 4485/36864 = 0.122。若 64 窗口完全落在标注框内，IoU 最高可达 4096/4485 = 0.913。后者是忽略步长的单窗口理论上限，实际网格未必对齐。窗口过小也会截掉器械。

### 为什么会出现 0/300

**不要直接用原脚本的 --limit 300 判断短刷是否可检。** 按文件名排序的前 300 帧来自同一视频。三类小目标中只有 300 个内镜头端框，注射器和短刷各 0 个。头端框面积约 1,189 平方像素，64 × 64 窗口即使完全覆盖它，IoU 也至多为 1,189 / 4,096 ≈ 0.290。因此步长 64、32、16 都是 0/300。另两类的分母为零，记作“无样本”。同一批图改为 32/8 后，头端几何命中为 300/300。

### 全量几何覆盖率（已完成，无需权重）

验证集共 5,173 帧，原图均为 640 × 480。沿用 E5 的实际网格，从左上角起步，窗口不越界，右侧和底部不额外补窗。表中每格为至少存在一个窗口与该真实框 IoU ≥ 0.5 的框数 / 该类真实框总数。每个真实框最多计一次。**未运行分类器、阈值筛选和成框后处理，不能当作检测召回率或 AP50。**

| 窗口边长/步长（像素） | 注射器 | 内镜头端 | 短毛刷 |
|---|---:|---:|---:|
| 192/64 | 0 / 786（0.0%） | 0 / 3,270（0.0%） | 0 / 461（0.0%） |
| 64/64 | 3 / 786（0.4%） | 0 / 3,270（0.0%） | 83 / 461（18.0%） |
| 64/32 | 52 / 786（6.6%） | 0 / 3,270（0.0%） | 142 / 461（30.8%） |
| 64/16 | 102 / 786（13.0%） | 0 / 3,270（0.0%） | 218 / 461（47.3%） |
| 64/8 | 126 / 786（16.0%） | 0 / 3,270（0.0%） | 220 / 461（47.7%） |
| 32/8 | 8 / 786（1.0%） | 3,270 / 3,270（100.0%） | 3 / 461（0.7%） |
| 40/8 | 92 / 786（11.7%） | 2,781 / 3,270（85.0%） | 212 / 461（46.0%） |
| 48/8 | 157 / 786（20.0%） | 1,454 / 3,270（44.5%） | 232 / 461（50.3%） |
| 80/16 | 52 / 786（6.6%） | 0 / 3,270（0.0%） | 236 / 461（51.2%） |
| 96/32 | 48 / 786（6.1%） | 0 / 3,270（0.0%） | 229 / 461（49.7%） |
| 六尺度联合 | 210 / 786（26.7%） | 3,270 / 3,270（100.0%） | 461 / 461（100.0%） |

六尺度联合取 32/8、40/8、48/8、64/16、80/16、96/32 的候选并集。逐框取最大 IoU，不能把各行命中数相加。短刷从 64/16 到 64/8 只多覆盖 2 个框，优先保留步长 16。头端需要更小的窗口。注射器即使联合六种方窗也只有 26.7% 覆盖，可在后续检查长宽比与矩形窗口。


### 64 像素小窗 GPU 对照（已完成）

[小窗脚本](../pipeline/16_e5_smallwin.py)先计算[全量覆盖](../pipeline/runs/E5_rescue/smallwin/coverage_full.md)，再按 `sorted_imgs[i * N // 300]` [均匀抽取 300 帧](../pipeline/runs/E5_rescue/smallwin/coverage_uniform300.md)。其中有 46 个注射器、192 个头端和 26 个短刷标注。上表其他窗口尺寸是补充 CPU 检查，当前脚本默认只枚举 192/64、64/64、64/16。

| 窗口 / 步长 | 窗口数/帧 | 短刷几何覆盖 | 三类合并前命中 | 外接框命中 | 同类 NMS 命中 | 短刷 AP50（NMS） | 耗时/帧 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [64/64](../pipeline/runs/E5_rescue/smallwin/report_win64_stride64_uniform300.md) | 70 | 4/26 | 4 | 0 | 4 | 0.008 | 303 ms |
| [64/16](../pipeline/runs/E5_rescue/smallwin/report_win64_stride16_uniform300.md) | 999 | 13/26 | 11 | 0 | 9 | 0.003 | 4,906 ms |

固定 ResNet18、128 × 128 分类输入、阈值 0.6。64/16 下三类共 19 个标注有合格窗口，11 个有正确分类，合并相邻窗口后全部失配，同类 NMS 保留 9 个。加密网格使耗时增至约 16 倍，短刷 AP50 未提高。RTX 4090 计时含读图、裁窗、分类、两种后处理与命中统计，不含 B0 整图预测和最后的 AP 汇总。不能与纯推理 FPS 或全量 B0 的 AP 直接比较。

复现时从 `pipeline/` 运行 `python 16_e5_smallwin.py 300`，需要 `runs/E5_rescue/model.pt` 和 `runs/B0/weights/best.pt`。先备份同名输出。32/8、48/8 和多尺度检测仍待验证，需扩展网格和 GPU 筛选条件，并分批处理窗口。

## 7.2 汇报前实验记录与复现

汇报已结束。以下记录保留用于复现，新增任务以文首计划为准。

### P0　B0-b4-s0 与 E1 的同批量诊断（已完成）

标准模型[配置](../pipeline/runs/B0-b4-s0/args.yaml)与[逐轮日志](../pipeline/runs/B0-b4-s0/results.csv)已归档，训练 37 轮，第 17 轮最佳。以 [best.pt 独立验证](../pipeline/runs/B0-b4-s0/acceptance_report.md)为准。退出码 2 表示未达验收门槛，训练与验证均已完成。

两组均覆盖验证集 5,173 帧、22,544 个标注，帧与标注指纹为 `c0efed31ebf58b8e`。保留置信度 ≥ 0.25 的预测，按 IoU ≥ 0.5 优先做同类一对一匹配。漏检取混淆矩阵的 `miss` 列，错分单列。

| 指标 | B0-b4-s0 | E1 | E1 相对标准模型的变化 |
|---|---:|---:|---:|
| 真实框占比 [0.2%, 0.5%) 的召回率 | 61/3,293（1.85%） | 118/3,293（3.58%） | +1.73 个百分点 |
| [0.5%, 2%) 的召回率 | 2,140/4,074（52.53%） | 2,236/4,074（54.88%） | +2.36 个百分点 |
| ≥ 2% 的召回率 | 9,074/15,177（59.79%） | 9,202/15,177（60.63%） | +0.84 个百分点 |
| 注射器漏检（共 786 个） | 540 | 404 | −136 |
| 内镜头端漏检（共 3,270 个） | 3,209 | 3,152 | −57 |
| 内镜中段误判为操控部（共 4,503 个中段标注） | 128 | 307 | +179 |

面积占比低于 0.2% 的区间没有标注。在最小非空区间，E1 多命中 57 个框，召回率仍仅为 3.58%。表中召回率及其差值均用原始计数计算，再保留两位小数。

注射器漏检减少 136 个，同类命中净增 134 个，错分为短刷的数量从 0 增至 2。固定阈值下，头端漏检减少 57 个，背景误报为头端的数量从 29 增至 52。头端 AP50 从 0.158 降至 0.066。AP50 综合多个置信度阈值下的精确率和召回率，单个阈值的漏检数无法说明整条曲线的变化。以上为单种子对照。

原表见 B0-b4-s0 的[尺度召回](../pipeline/runs/B0-b4-s0/vis/scale_recall.md)和[混淆矩阵](../pipeline/runs/B0-b4-s0/vis/confusion.md)，以及 E1 的[尺度召回](../pipeline/runs/E1/vis/scale_recall.md)和[混淆矩阵](../pipeline/runs/E1/vis/confusion.md)。

复现时在保存预测的集群上进入 `pipeline/`，使用与验证时相同的数据集执行以下命令。

```bash
python 06_visualize.py runs/B0-b4-s0_val/predictions.json unified_6cls --split val --limit 0 --conf 0.25 --iou 0.5
```

- 复核时，各档命中数之和应与混淆矩阵六类对角线之和一致。B0-b4-s0 为 11,275，E1 为 11,556。权重、预测 JSON 和图片保留在集群。
- 仅当预测丢失或损坏时，恢复对应权重后运行 `python 02_validate.py B0-b4-s0 --batch 1`。这里的 1 是验证批量，训练批量仍为 4。

### 已完成的对照与后续安排

| 实验 | 已有证据 | 下一步 |
|---|---|---|
| E3 | [原尺寸](../pipeline/runs/tiled_eval/B0/report.md)与[放大切片](../pipeline/runs/tiled_eval/B0_tile320_in640/report.md)均低于同脚本整图对照。461 个短刷框均有切片完整包含 | 不单独归因于边界截断。切片重训与 E12 组合留到汇报后 |
| C2a | [30%](../pipeline/runs/C2a-t30/acceptance_report.md)、[50%](../pipeline/runs/C2a/acceptance_report.md)、[70%](../pipeline/runs/C2a-t70/acceptance_report.md)分别保留 12,094、6,679、1,621 帧。70% 只剩 46 个注射器框和 45 个短刷框 | 筛选同时改变训练量，不能单独归因于插值质量 |
| C2b | [单轮检查](../pipeline/runs/C2b-smoke/smoke_check.md)通过，23,196 张有框图片均匹配标记，λ=0.5 时有 22,276 张被降权 | Mosaic 沿用首图权重。正式对照需统一拼图策略、初始化和训练预算，先比较 λ=1 与 0.5 |
| E5 | 见 §7.1，64 像素两组已完成 GPU 抽样对照 | 有额外机时再测 32/8 头端和 48/8，优先核对小批量耗时，避免全量密扫占用汇报前机时 |

**汇报后 GPU 顺序**　先做 M0/M1/M2 及配对复验，再考虑 P2 多种子与 C2b。下表为备选。

### 其余实验的实施细节

| 方向 | GPU 工作与对照 | 前置条件及输出 |
|---|---|---|
| E3 与 E12 组合 | 在 E12 权重上单独比较整图与切片 | 固定评测脚本、输入尺寸和重叠比例，报告逐类 AP50 与耗时 |
| E3 切片重训 | 固定推理流程，比较整图训练、训练集切片训练，检查训练和推理视野是否匹配 | 预先约定边缘截断标注规则，按原始视频先划分后裁片。验证统一回整图 |
| E5 多尺度与局部级联 | 先做 §7.1 多尺度，再按需补小窗口裁片重训及边界框回归。另比较整图 P2、手与镜体区域内 Faster R-CNN、两路融合 | 已测两倍区域覆盖短刷中心 53.8%，尚未训练局部检测器。分别报区域内外漏检、短刷和头端 AP50、增量耗时 |
| 定向补拍 | 数量相同的随机抽帧与困难样本对照，固定训练预算 | 先采集模糊、反光、遮挡、白布等干扰物以及多人多镜片段。采集视频与评估视频隔离。报分组召回和每百帧误报 |
| 时序补标与教师模型 | 在训练视频上生成短间隔候选，人工复核后重训，与原标签比较。教师模型辅助筛选单独做扩展 | 优先复用逐帧预测。验证集 18 个候选中 9 个匹配仅为预查，不写回。记录实际新增和纠正数、复核工时、逐类增益 |
| A6 / C-frz1 / C-res1 | 分别比较默认 scale 0.5 与 --scale 0.9、冻结前 10 层与全量微调、640 权重热启动 960 与直接训练 960 | 独立运行，勿叠加改动。冻结用 --freeze 10。热启动用 --model 指定 B0 的 best.pt，另记总训练预算。1280 输入为额外待做，显存允许再试 |
| C-tta1 / C-ens1 | 单次推理对比测试时增强，另比较 B0+E1 与 B0+D 的同类框融合 | TTA 需要给验证入口增加开关并确认模型支持。集成有同帧、低阈值预测可离线做，缺失再推理。统一评测与计时，保留单模型结果 |

### 最终评估与交付

- **一次最终测试。** 验证集锁定模型与阈值后保存整套测试预测。按上方「最终 Test 跑批」使用 --split test，保存到 runs/final_test。使用同一批预测做最终机位分析及 A5 暗光、水面反光、快速模糊子集评估，注明帧数、视频数、实例数和缺失标签。B0 已有探索性机位统计，不能说所有模型的最终测试都已完成。ec_tags 仅用于测试分组，不回流训练。若模型与缓存完全相同则复用。
- **提交内容。** 每组独立目录保存命令、代码版本、数据清单、环境、权重来源、seed、batch、实际轮数、评测报告及预测位置。训练附 args.yaml 和 results.csv。统一设备、预热、输入与 batch 记录峰值显存、每帧总耗时及纯推理耗时。每项完成后同步注册表和 PPT，明确预查或全量。模型更换如 RT-DETR 属远期候选，当前未排入必做训练。

## 7.5 Git 历史注意事项(2026-12-15 决策)

- **不要重写历史 / force push**。历史中有 4 个提交包含 64 个训练可视化图(22.4 MB),系早期 gitignore 规则路径写错(`runs/*` 应为 `pipeline/runs/*`)所致,已在 PR#7 修复并 `git rm --cached` 移出跟踪(本地文件保留)。
- **决策:保留历史不改写**——助教可能审阅 git 历史作为过程证据,重写会抹掉真实开发轨迹(含此问题的发现与修复)。代价仅为仓库 +22 MB,可接受。
- 当前 `.gitignore` 规则已验证生效;新增训练产物不会再入库。若未来确需清理,须全分支协调并通知所有克隆者,参考 `git filter-repo`。

## 8. 历史里程碑

- 11-21 仓库建立、管线精简、TODO/注册表
- 12-02 keyflags 全量覆盖、C2a 三阈值数据集、论文骨架、分析工具链 04-09
- 12-03 助教确认可用预训练权重
- 12-08 B0/B1 完成(PotassiumFl);E5 架构实验就绪;曦源调研结论入库
- 12-10 E3 完成(切片负结果)
- 12-13/14 E1/E2/E12 完成(aurora-wy):P2 分化效应发现
- 12-15 gitignore 修复(历史保留);E5 首轮(评测口径有误)
- 12-18 **D 完成 → 解耦谱系四点闭合**;C-sch1/A3 完成(负结果);E5 重跑(conf 修复);**kf_filter bug 修复(val/test 误过滤)**
- 12-18 论文 7 页 + PPT 17 页(尝试全景叙事)
- 12-20 完成 E5 小滑窗复测、E3 放大切片、C2a 阈值与 C2b 单轮检查，补齐 B0-b4-s0 同批量基线。
- 01-02 PR #16 完成 M0–M2 三种子配对、门控干预、换机复验与离线机制指标；合并时保留 dev 的 M3 通道门控、CVPR 2027 模板和论文迁移。

## 9. 经验教训(给后来人)

1. **数据构建脚本的 split 处理要显式写死**:kf_filter 默认过滤了 val/test,一轮实验(40 min GPU)因此作废。任何生成数据集的脚本,重建后第一件事是核对三个 split 的帧数与基线一致。
2. **评测口径必须对齐**:E5 首轮大类掉分是 conf 0.25 vs 0.001;E3 与 B0 主表不同口径也要在 caption 注明。自定义评测脚本优先复用 ultralytics 的 AP 实现。
3. **研究代码先 smoke**:D 解耦头按 8.3 写、环境是 8.4,parse_model 不给自定义头注入通道 —— 组员先跑 1 epoch smoke 才没浪费全量训练。
4. **负结果要带机理**:B1/D/E3/C-sch1/A3 全是负结果,但每个都有解释,合起来支撑了"共享胜出"的主结论 —— 这比一个孤立的正结果更有说服力。
