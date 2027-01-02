#!/usr/bin/env python3
"""从全量 val 或 test 预测复算候选覆盖、同误报召回和固定工作点 F1。

在 pipeline/ 下运行:
    python 18_m_metrics.py M0-s0 M1-s0 M2-s0 --out runs/M-s0-metrics
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from PIL import Image

from utils.common import DATASETS, RUNS, SPLIT_SIZES, prediction_dir

NAMES = ["hand", "scope_control_body", "scope_mid_section",
         "syringe", "scope_distal_end", "short_brush"]
FOCUS = ("syringe", "scope_distal_end", "short_brush")
COVER_RULES = (
    ("iou30", 0.30, 0.0),
    ("iou50", 0.50, 0.0),
    ("iou50_conf05", 0.50, 0.05),
    ("iou50_conf25", 0.50, 0.25),
    ("iou75", 0.75, 0.0),
)


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def load_gt(label, width, height):
    out = []
    for line in label.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        cls, cx, cy, w, h = line.split()
        cx, cy, w, h = map(float, (cx, cy, w, h))
        out.append((int(cls), ((cx - w / 2) * width, (cy - h / 2) * height,
                               (cx + w / 2) * width, (cy + h / 2) * height)))
    return out


def load_predictions(path, image_names):
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    by_name = defaultdict(list)
    for row in rows:
        name = row.get("file_name") or f"{row['image_id']}.jpg"
        if name not in image_names:
            raise ValueError(f"预测帧不在指定划分: {name}")
        if row["category_id"] not in range(1, len(NAMES) + 1):
            raise ValueError(f"预测类别超出六类范围: {row['category_id']}")
        x, y, w, h = row["bbox"]
        by_name[name].append((x, y, x + w, y + h, float(row["score"]), int(row["category_id"]) - 1))
    return by_name


def load_split(dataset="unified_6cls", split="val"):
    root = DATASETS / dataset
    images = sorted((root / "images" / split).glob("*.jpg"))
    frames = []
    for img in images:
        with Image.open(img) as im:
            width, height = im.size
        gt = load_gt(root / "labels" / split / f"{img.stem}.txt", width, height)
        frames.append((img.name, gt))
    return frames


def coverage(frames, preds):
    counts = {name: {rule: 0 for rule, _, _ in COVER_RULES} | {"gt": 0} for name in NAMES}
    for image, gts in frames:
        boxes = preds.get(image, [])
        for cls, box in gts:
            name = NAMES[cls]
            counts[name]["gt"] += 1
            same = [p for p in boxes if p[5] == cls]
            for rule, thr, conf in COVER_RULES:
                if any(p[4] >= conf and iou(box, p[:4]) >= thr for p in same):
                    counts[name][rule] += 1
    return counts


def _match_one(pred, gts, used, thr=0.5):
    best_iou, best_i = 0.0, -1
    for i, (cls, box) in enumerate(gts):
        if i in used or cls != pred[5]:
            continue
        overlap = iou(box, pred[:4])
        if overlap > best_iou:
            best_iou, best_i = overlap, i
    if best_i >= 0 and best_iou >= thr:
        used.add(best_i)
        return True
    return False


def recall_at_fp_budget(frames, preds, budget, thr=0.5):
    """同类一对一匹配。按分数降序扫描，同分整组纳入，取误报不超过预算时的最高召回。"""
    gt_n = {c: 0 for c in range(len(NAMES))}
    by_frame = {}
    packed = []
    for image, gts in frames:
        by_frame[image] = gts
        for cls, _ in gts:
            gt_n[cls] += 1
        for pred in preds.get(image, []):
            packed.append((pred[4], image, pred))
    packed.sort(key=lambda row: (-row[0], row[1]))

    result = {}
    for cls, name in enumerate(NAMES):
        used = {image: set() for image, _ in frames}
        tp = fp = 0
        best = {"recall": 0.0, "tp": 0, "fp": 0, "score": None, "gt": gt_n[cls]}
        i = 0
        class_rows = [row for row in packed if row[2][5] == cls]
        while i < len(class_rows):
            score = class_rows[i][0]
            j = i
            while j < len(class_rows) and class_rows[j][0] == score:
                _, image, pred = class_rows[j]
                if _match_one(pred, by_frame[image], used[image], thr):
                    tp += 1
                else:
                    fp += 1
                j += 1
            if fp <= budget:
                recall = tp / gt_n[cls] if gt_n[cls] else 0.0
                best = {"recall": recall, "tp": tp, "fp": fp, "score": score, "gt": gt_n[cls]}
            else:
                break
            i = j
        result[name] = best
    return result


def f1_at_conf(frames, preds, conf=0.25, thr=0.5):
    stats = {name: {"tp": 0, "fp": 0, "fn": 0} for name in NAMES}
    for image, gts in frames:
        boxes = [p for p in preds.get(image, []) if p[4] >= conf]
        boxes.sort(key=lambda p: -p[4])
        used = set()
        for pred in boxes:
            if _match_one(pred, gts, used, thr):
                stats[NAMES[pred[5]]]["tp"] += 1
            else:
                stats[NAMES[pred[5]]]["fp"] += 1
        for i, (cls, _) in enumerate(gts):
            if i not in used:
                stats[NAMES[cls]]["fn"] += 1
    out = {}
    f1s = []
    for name in NAMES:
        tp, fp, fn = stats[name]["tp"], stats[name]["fp"], stats[name]["fn"]
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        out[name] = {"precision": precision, "recall": recall, "f1": f1, **stats[name]}
        f1s.append(f1)
    out["macro_f1"] = sum(f1s) / len(f1s)
    return out


def evaluate_run(name, frames, split="val"):
    pred_path = prediction_dir(RUNS, name, split) / "predictions.json"
    preds = load_predictions(pred_path, {image for image, _ in frames})
    budget = len(frames) // 100
    return {
        "split": split,
        "predictions": str(pred_path),
        "frames": len(frames),
        "fp_budget": budget,
        "coverage": coverage(frames, preds),
        "recall_fp100": recall_at_fp_budget(frames, preds, budget),
        "f1_conf25": f1_at_conf(frames, preds),
    }


def _pct(hit, total):
    return "—" if not total else f"{hit}/{total} ({hit / total:.3f})"


def write_report(path, results, split="val"):
    lines = [f"# M 系列机制指标 · {split}", "",
             f"{SPLIT_SIZES[split]} 帧，单类误报预算 {SPLIT_SIZES[split] // 100}。扫描所得分数下限仅供描述，勿用于调参。", "",
             "覆盖允许一个预测对应多个同类标注，不是正式召回。",
             "同误报召回按同类一对一匹配，每 100 帧最多 1 个误报，同分整组纳入。",
             "F1 使用 conf≥0.25、IoU≥0.5。", ""]
    lines += ["## 三类候选覆盖", "",
              "| 编号 | 类别 | 标注 | IoU≥0.30 | IoU≥0.50 | IoU≥0.50 且分数≥0.05 | IoU≥0.50 且分数≥0.25 | IoU≥0.75 |",
              "|---|---|---:|---:|---:|---:|---:|---:|"]
    for run, payload in results.items():
        for name in FOCUS:
            row = payload["coverage"][name]
            lines.append(
                f"| {run} | {name} | {row['gt']} | {_pct(row['iou30'], row['gt'])} | "
                f"{_pct(row['iou50'], row['gt'])} | {_pct(row['iou50_conf05'], row['gt'])} | "
                f"{_pct(row['iou50_conf25'], row['gt'])} | {_pct(row['iou75'], row['gt'])} |")
    lines += ["", "## 每 100 帧最多 1 个误报时的召回", "",
              "| 编号 | 类别 | 召回 | TP | FP | 分数下限 |",
              "|---|---|---:|---:|---:|---:|"]
    for run, payload in results.items():
        for name in NAMES:
            row = payload["recall_fp100"][name]
            score = "—" if row["score"] is None else f"{row['score']:.6f}"
            lines.append(f"| {run} | {name} | {row['recall']:.6f} | {row['tp']} | {row['fp']} | {score} |")
    lines += ["", "## conf≥0.25、IoU≥0.5 的 F1", "",
              "| 编号 | 类别 | precision | recall | F1 |",
              "|---|---|---:|---:|---:|"]
    for run, payload in results.items():
        for name in NAMES:
            row = payload["f1_conf25"][name]
            lines.append(f"| {run} | {name} | {row['precision']:.6f} | {row['recall']:.6f} | {row['f1']:.6f} |")
        lines.append(f"| {run} | macro | — | — | {payload['f1_conf25']['macro_f1']:.6f} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("groups", nargs="+")
    parser.add_argument("--split", choices=["val", "test"], default="val")
    parser.add_argument("--out", type=Path, required=True, help="指定输出目录，避免不同种子覆盖同一份报告")
    args = parser.parse_args()
    if args.split == "test" and any((args.out / f).exists() for f in ("metrics.json", "report.md")):
        parser.error("test 输出已存在，请使用独立的 --out 目录")
    frames = load_split(split=args.split)
    expected = SPLIT_SIZES[args.split]
    if len(frames) != expected:
        raise SystemExit(f"{args.split} 帧数不是 {expected}: {len(frames)}")
    results = {name: evaluate_run(name, frames, args.split) for name in args.groups}
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    write_report(args.out / "report.md", results, args.split)
    print(args.out / "report.md")


if __name__ == "__main__":
    main()
