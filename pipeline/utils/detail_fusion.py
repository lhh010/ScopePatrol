"""YOLO11s M0/M1/M2. Keep Detect and its pretrained state-dict keys intact."""
import hashlib
import json
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F
import ultralytics
from ultralytics.models.yolo.detect.train import DetectionTrainer
from ultralytics.nn.modules import Detect


class DetailFusion(nn.Module):
    def __init__(self, shallow, fine, context, gated):
        super().__init__()
        self.detail = nn.Sequential(
            nn.PixelUnshuffle(2),
            nn.Conv2d(4 * shallow, fine, 1, bias=False),
            nn.BatchNorm2d(fine),
        )
        self.alpha = nn.Parameter(torch.zeros(1))
        self.gate = nn.Conv2d(context, 1, 1) if gated else None
        if gated:
            nn.init.zeros_(self.gate.weight)
            nn.init.zeros_(self.gate.bias)
        self.intervention = "normal"

    def spatial_gate(self, context, size):
        logits = F.interpolate(self.gate(context), size=size, mode="bilinear", align_corners=False)
        g = 2 * logits.sigmoid()
        if self.intervention == "mean":
            return g.mean((2, 3), keepdim=True)
        if self.intervention == "flip":
            return g.flip(-1)
        return g

    def forward(self, shallow, fine, context):
        detail = self.detail(shallow)
        if self.gate is not None:
            detail = detail * self.spatial_gate(context, fine.shape[-2:])
        return fine + self.alpha.to(fine.dtype) * detail


def _fuse_inputs(head, args):
    # Named, pickleable hook. Only the Detect input changes, not the PAN path.
    fine, context, coarse, shallow = args[0]
    return ([head.fusion(shallow, fine, context), context, coarse],)


def attach(model, mode):
    head = model.model[-1]
    if mode not in ("M0", "M1", "M2"):
        raise ValueError(mode)
    if (type(head) is not Detect or head.f != [16, 19, 22]
            or head.stride.tolist() != [8, 16, 32] or head.nc != 6):
        raise ValueError("Expected a standard six-class YOLO11s Detect head")
    channels = [model.model[i].cv2.conv.out_channels for i in (2, 16, 19)]
    if channels != [128, 128, 256]:
        raise ValueError(f"Unexpected YOLO11s channels: {channels}")
    if mode == "M0":
        return model
    # Do not change RNG state for the training loader or original detector.
    with torch.random.fork_rng(devices=[]):
        head.fusion = DetailFusion(*channels, gated=mode == "M2").to(next(head.parameters()))
    head.f = [*head.f, 2]
    model.save = sorted(set(model.save) | {2})
    head.register_forward_pre_hook(_fuse_inputs)
    return model


class FusionTrainer(DetectionTrainer):
    def __init__(self, mode, **kwargs):
        self.mode = mode
        super().__init__(**kwargs)

    def get_model(self, cfg=None, weights=None, verbose=True):
        if weights is None:
            raise ValueError("Supply the original YOLO11s checkpoint")
        model = super().get_model(cfg, weights, verbose)
        digest = hashlib.sha256()
        for key, value in model.state_dict().items():
            digest.update(key.encode())
            digest.update(value.detach().cpu().numpy().tobytes())
        attach(model, self.mode)
        metadata = dict(mode=self.mode, seed=self.args.seed, torch=str(torch.__version__),
                        ultralytics=ultralytics.__version__, base_sha256=digest.hexdigest(),
                        weights_sha256=hashlib.sha256(Path(self.args.model).read_bytes()).hexdigest())
        (self.save_dir / "fusion.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        print("fusion:", metadata)
        return model
