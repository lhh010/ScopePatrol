#!/usr/bin/env python3
"""
在验证集或测试集上评测各组权重,输出逐类指标 + 按 config.acceptance 判 PASS/FAIL,并写验收报告。
有任一组 FAIL 时进程退出码非零(便于交付卡口 / CI)。

需 torch + ultralytics —— 用本项目 .venv/bin/python(见 requirements.txt)。

用法(在 pipeline/ 下执行):
    python 02_validate.py M0-s0 --split test --batch 1
    python 02_validate.py      # 全部有权重的实验
    python 02_validate.py B0 --batch 1   # 用较小批量验证已有权重
"""
import argparse
import json
import sys
from importlib.util import find_spec
from pathlib import Path

from utils.coco_metrics import coco_ap_small
from utils.common import DATASETS, RUNS, install_dataset_path_fix, load_config, prediction_dir, SPLIT_SIZES


def data_yaml_of(group):
    """数据路径以该次 run 的 args.yaml 为准。没有记录时才用同名数据集目录。"""
    args_path = RUNS / group / "args.yaml"
    if args_path.exists():
        import yaml
        recorded = (yaml.safe_load(args_path.read_text(encoding="utf-8")) or {}).get("data")
        if recorded:
            return Path(recorded)
    return DATASETS / group / "data.yaml"


def scale_and_speed(metrics):
    """AP_small 取 COCO area<32²；FPS 只计推理耗时。COCO 统计若是百分数则换回 0–1。"""
    infer_ms = float((getattr(metrics, "speed", None) or {}).get("inference") or 0.0)
    fps = (1000.0 / infer_ms) if infer_ms > 0 else None
    raw = (getattr(metrics, "area_ap", None) or {}).get("metrics/mAP_small(B)")
    if raw is None:
        return None, fps
    raw = float(raw)
    return (raw / 100.0 if raw > 1 else raw), fps


def _num(value, spec):
    return "—" if value is None else format(value, spec)


def result_name(group, gate):
    return group if gate == "normal" else f"{group}-{gate}"


def evaluate(group, thr, batch=None, gate="normal", workers=None, ckpt="best",
             out_name=None, alpha0=False, split="val"):
    """评估指定划分,返回 (metrics_dict, per_class_list, passed, reasons)。"""
    from ultralytics import YOLO

    weight = RUNS / group / "weights" / f"{ckpt}.pt"
    # Recorded training paths can refer to another GPU host. Final evaluation
    # always uses the same local six-class dataset as 18_m_metrics.
    data = DATASETS / "unified_6cls" / "data.yaml" if split == "test" else data_yaml_of(group)
    dest = prediction_dir(RUNS, result_name(out_name or group, gate), split)
    if not weight.exists():
        return None, None, None, [f"缺权重 {weight},先跑 01_train.py"]
    if not data.exists():
        return None, None, None, [f"缺 data.yaml {data}"]

    if split == "test":
        import yaml
        spec = yaml.safe_load(data.read_text(encoding="utf-8"))
        root = data.parent / spec.get("path", ".")
        if not spec.get("test") or (root / spec["test"]).resolve() != (data.parent / "images/test").resolve():
            raise ValueError(f"{data} must point test to local unified_6cls/images/test")
        if spec.get("val") and (root / spec["val"]).resolve() == (root / spec["test"]).resolve():
            raise ValueError("val and test must be different directories")
        images = list((data.parent / "images/test").glob("*.jpg"))
        if len(images) != SPLIT_SIZES[split] or any(
                not (data.parent / "labels/test" / f"{img.stem}.txt").is_file() for img in images):
            raise ValueError(f"Expected {SPLIT_SIZES[split]} test images with corresponding labels")
        if dest.exists():
            raise FileExistsError(f"已有 test 输出，请先核对 {dest}")
    model = YOLO(str(weight))
    if split == "test" and len(model.names) != 6:
        raise ValueError("Final test requires a six-class checkpoint")
    fusion = getattr(model.model.model[-1], "fusion", None)
    if gate != "normal":
        if fusion is None or fusion.gate is None:
            raise ValueError("--gate mean/flip requires an M2 or M3 checkpoint")
        if gate.startswith("channel-") and not hasattr(fusion, "channel"):
            raise ValueError("Channel interventions require an M3 checkpoint")
        fusion.intervention = gate
    if alpha0:
        if fusion is None:
            raise ValueError("--alpha0 requires an M1, M2 or M3 checkpoint")
        fusion.alpha.data.zero_()
    n_params = int(sum(p.numel() for p in model.model.parameters()))
    validator = None

    def capture_validator(**kwargs):
        from ultralytics.models.yolo.detect import DetectionValidator

        nonlocal validator
        validator = DetectionValidator(**kwargs)
        return validator

    batch_args = {} if batch is None else {"batch": batch}
    if workers is not None:
        batch_args["workers"] = workers
    has_coco = find_spec("faster_coco_eval") is not None
    m = model.val(validator=capture_validator if has_coco or split == "test" else None,
                  data=str(data), split=split, save_json=True, verbose=False,
                  project=str(dest.parent), name=dest.name, exist_ok=True, **batch_args)
    if split == "test":
        images = validator.dataloader.dataset.im_files
        if len(images) != SPLIT_SIZES[split] or validator.seen != len(images):
            raise ValueError(f"Incomplete test evaluation: {validator.seen}/{SPLIT_SIZES[split]}")
        # Ultralytics skips JSON export for zero detections.
        if not (dest / "predictions.json").exists():
            if validator.jdict:
                raise RuntimeError(f"Missing prediction export in {dest}")
            (dest / "predictions.json").write_text("[]", encoding="utf-8")
    names = model.names
    box = m.box
    ap_small, fps = scale_and_speed(m)
    if ap_small is None and has_coco and validator is not None and not (validator.is_coco or validator.is_lvis):
        from ultralytics.data.utils import img2label_paths

        images = validator.dataloader.dataset.im_files
        ap_small = coco_ap_small(zip(images, img2label_paths(images)),
                                 [names[i] for i in sorted(names)], [(validator.jdict, 0)])

    overall = {
        "map50": float(box.map50), "map50_95": float(box.map),
        "precision": float(box.mp), "recall": float(box.mr),
        "ap_small": ap_small, "fps": fps,
        "params": n_params,
    }
    per_class = []
    for i, cidx in enumerate(list(box.ap_class_index)):
        per_class.append({
            "name": names[int(cidx)],
            "precision": float(box.p[i]), "recall": float(box.r[i]),
            "map50": float(box.ap50[i]),
        })

    reasons = []
    if overall["map50"] < thr["overall_map50"]:
        reasons.append(f"整体 mAP50 {overall['map50']:.3f} < {thr['overall_map50']}")
    if overall["map50_95"] < thr["overall_map50_95"]:
        reasons.append(f"整体 mAP50-95 {overall['map50_95']:.3f} < {thr['overall_map50_95']}")
    labeled = {pc["name"] for pc in per_class}
    for name in names.values():
        if name not in labeled:
            reasons.append(f"类别 {name} {split} 集无样本/未检出(无法评估)")
    for pc in per_class:
        if pc["recall"] < thr["per_class_recall"]:
            reasons.append(f"{pc['name']} recall {pc['recall']:.3f} < {thr['per_class_recall']}")
        if pc["precision"] < thr["per_class_precision"]:
            reasons.append(f"{pc['name']} precision {pc['precision']:.3f} < {thr['per_class_precision']}")

    return overall, per_class, (len(reasons) == 0), reasons


def write_report(group, overall, per_class, passed, reasons, thr, split="val"):
    lines = [f"# 验收报告 · {group} · {split}", "",
             f"结论: **{'PASS ✅' if passed else 'FAIL ❌'}**", "",
             "## 整体指标", "",
             "| 指标 | 值 | 门槛 |", "|------|----|----|",
             f"| mAP@0.5 | {overall['map50']:.3f} | ≥ {thr['overall_map50']} |",
             f"| mAP@0.5:0.95 | {overall['map50_95']:.3f} | ≥ {thr['overall_map50_95']} |",
             f"| 平均 precision | {overall['precision']:.3f} | — |",
             f"| 平均 recall | {overall['recall']:.3f} | — |",
             f"| AP_small (area<32²) | {_num(overall.get('ap_small'), '.3f')} | — |",
             f"| 推理 FPS | {_num(overall.get('fps'), '.0f')} | — |",
             f"| 参数量 | {overall.get('params', '—')} | — |", "",
             "## 逐类指标", "",
             "| 类别 | precision | recall | mAP@0.5 |", "|------|-----------|--------|---------|"]
    for pc in per_class:
        lines.append(f"| {pc['name']} | {pc['precision']:.3f} | {pc['recall']:.3f} | {pc['map50']:.3f} |")
    lines += ["", f"门槛:逐类 recall ≥ {thr['per_class_recall']}、precision ≥ {thr['per_class_precision']}", ""]
    if reasons:
        lines += ["## 未达标项", ""] + [f"- {r}" for r in reasons]
    else:
        lines += ["全部达标。"]
    folder = RUNS / group if split == "val" else prediction_dir(RUNS, group, split)
    out = folder / "acceptance_report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def main():
    parser = argparse.ArgumentParser(description="验证训练产出的检查点")
    parser.add_argument("groups", nargs="*", help="实验目录名称")
    parser.add_argument("--split", choices=["val", "test"], default="val")
    parser.add_argument("--batch", type=int, help="只覆盖验证的批量大小")
    parser.add_argument("--gate", choices=["normal", "mean", "flip", "channel-mean", "channel-off"], default="normal")
    parser.add_argument("--workers", type=int)
    parser.add_argument("--ckpt", choices=["best", "last"], default="best")
    parser.add_argument("--name", help="报告和预测目录名。默认与实验目录相同")
    parser.add_argument("--alpha0", action="store_true", help="推理时把融合系数 α 置 0")
    args = parser.parse_args()
    if "final_test" in args.groups or args.name == "final_test":
        parser.error("final_test is reserved for test outputs")
    if args.split == "test" and not args.groups:
        parser.error("--split test requires explicit run names")
    if args.gate != "normal" and not args.groups:
        parser.error("--gate requires an explicit M2 or M3 run")
    if (args.ckpt != "best" or args.alpha0) and not args.name:
        parser.error("--ckpt last 和 --alpha0 必须同时给出 --name，避免覆盖原报告")
    if args.name is not None and (not args.name or Path(args.name).name != args.name or args.name in {".", ".."} or "\\" in args.name):
        parser.error("--name 必须是单个目录名")
    if args.name and len(args.groups) != 1:
        parser.error("--name 只能配合一个实验目录")
    if (args.ckpt == "last" or args.alpha0) and args.name == args.groups[0]:
        parser.error("诊断输出必须与原实验目录分开")
    if args.batch is not None and args.batch < 1:
        parser.error("--batch 必须是正整数")

    install_dataset_path_fix()
    cfg = load_config()
    thr = cfg["acceptance"]
    if args.groups:
        groups = args.groups
    elif RUNS.exists():
        groups = [p.name for p in sorted(RUNS.iterdir()) if p.is_dir()]
    else:
        groups = []
    if not groups:
        raise SystemExit("没有可验证的组(先 01_train.py),或显式传组名。")

    any_error = any_fail = False
    for g in groups:
        print(f"\n=== {args.split} {g} ===")
        overall, per_class, passed, reasons = evaluate(
            g, thr, batch=args.batch, gate=args.gate, workers=args.workers,
            ckpt=args.ckpt, out_name=args.name, alpha0=args.alpha0, split=args.split)
        if overall is None:
            print(f"  [skip] {'; '.join(reasons)}")
            any_error = True
            continue
        print(f"  整体 mAP50={overall['map50']:.3f}  mAP50-95={overall['map50_95']:.3f}  "
              f"P={overall['precision']:.3f}  R={overall['recall']:.3f}  "
              f"AP_small={_num(overall.get('ap_small'), '.3f')}  "
              f"FPS={_num(overall.get('fps'), '.0f')}  "
              f"params={overall.get('params', '—')}")
        for pc in per_class:
            print(f"    {pc['name']:22s} P={pc['precision']:.3f} R={pc['recall']:.3f} "
                  f"mAP50={pc['map50']:.3f}")
        report_name = result_name(args.name or g, args.gate)
        report = write_report(report_name, overall, per_class, passed, reasons, thr, split=args.split)
        metrics_path = report.parent / "metrics.json"
        metrics_path.write_text(json.dumps(
            {"split": args.split, "overall": overall, "per_class": per_class}, indent=2), encoding="utf-8")
        print(f"  结论: {'PASS ✅' if passed else 'FAIL ❌'}   报告: {report}")
        if not passed:
            any_fail = True
            for r in reasons:
                print(f"      - {r}")

    if any_error:
        sys.exit(1)
    if any_fail:
        print("\n有组未通过验收(退出码 2)。")
        sys.exit(2)
    print("\n全部通过验收 ✅")


if __name__ == "__main__":
    main()
