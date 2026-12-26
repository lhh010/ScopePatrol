"""Check paired initialization and reload both M2 checkpoints on a few val frames."""
import argparse
import json
from pathlib import Path

import cv2
import torch
from ultralytics import YOLO
from ultralytics.data.augment import LetterBox


@torch.no_grad()
def probe(path, images):
    model = YOLO(str(path)).model.eval()
    fusion = model.model[-1].fusion
    gates = []

    def capture(module, inputs):
        _, fine, context = inputs
        gates.append(module.spatial_gate(context, fine.shape[-2:]))

    hook = fusion.register_forward_pre_hook(capture)
    normal = model(images)[0]
    hook.remove()
    g, = gates
    variance = g.var(dim=(-1, -2), unbiased=False).mean().item()
    print(path, "alpha", fusion.alpha.item(), "G_mean", g.mean().item(), "G_spatial_var", variance)
    for mode in ("mean", "flip"):
        fusion.intervention = mode
        delta = (model(images)[0] - normal).abs().max().item()
        print(mode, "max_abs_output_delta", delta)
        if not torch.isfinite(torch.tensor(delta)):
            raise ValueError("Non-finite output")
        if not delta:
            print("WARNING: no change on probe frames. Check alpha, gate and training steps.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("groups", nargs=3, help="M0 M1 M2 run names in that order")
    parser.add_argument("--val", type=Path, default=Path("../cleansight-yolo/unified_6cls/images/val"))
    args = parser.parse_args()
    runs = [Path("runs") / name for name in args.groups]
    meta = [json.loads((run / "fusion.json").read_text(encoding="utf-8")) for run in runs]
    for i, row in enumerate(meta):
        if row.pop("mode") != f"M{i}" or row != meta[0]:
            raise ValueError("Check mode order, seed, software versions and initialization hashes")
    print("Matched initialization", meta[0])
    files = sorted(p for p in args.val.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
    if not files:
        raise ValueError(f"No val images in {args.val}")
    resize = LetterBox(new_shape=(640, 640))
    frames = [resize(image=cv2.imread(str(p))) for p in files[::max(1, len(files) // 4)][:4]]
    images = torch.stack([torch.from_numpy(x) for x in frames]).permute(0, 3, 1, 2).flip(1).float() / 255
    for name in ("best.pt", "last.pt"):
        probe(runs[2] / "weights" / name, images)


if __name__ == "__main__":
    main()
