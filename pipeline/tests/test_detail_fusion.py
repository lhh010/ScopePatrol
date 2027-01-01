"""CPU structural and gradient checks, no downloaded weights required."""
import copy
import sys
import unittest
from pathlib import Path

import torch
from ultralytics.nn.tasks import DetectionModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.detail_fusion import attach, DetailFusion


class FusionTests(unittest.TestCase):
    def test_initial_outputs_and_strides(self):
        torch.manual_seed(0)
        base = DetectionModel("yolo11s.yaml", nc=6, verbose=False).eval()
        x = torch.rand(1, 3, 640, 640)
        with torch.no_grad():
            reference = base(x)[0]
            self.assertEqual(tuple(reference.shape), (1, 10, 8400))
            for mode in ("M0", "M1", "M2", "M3"):
                model = attach(copy.deepcopy(base), mode)
                for name, param in base.named_parameters():
                    self.assertTrue(torch.equal(param, model.get_parameter(name)), name)
                y, raw = model(x)
                self.assertEqual([t.shape[-1] for t in raw["feats"]], [80, 40, 20])
                torch.testing.assert_close(y, reference, rtol=0, atol=0)

    def test_channel_gradient_and_ablation(self):
        torch.manual_seed(13)
        m = DetailFusion(8, 16, 32, True, channel=True)
        s, f, c = torch.rand(3, 8, 16, 24), torch.rand(3, 16, 8, 12), torch.rand(3, 32, 4, 6)
        torch.testing.assert_close(m.channel_gate(c), torch.ones(3, 16, 1, 1))
        opt = torch.optim.SGD(m.parameters(), lr=0.001)
        for step in range(3):
            opt.zero_grad()
            (m(s, f, c) * torch.randn_like(f)).sum().backward()
            # Alpha learns first, then the final projection, then the hidden layer.
            if step == 2:
                for p in m.channel.parameters():
                    self.assertTrue(torch.isfinite(p.grad).all())
                    self.assertGreater(p.grad.abs().sum().item(), 0)
            opt.step()
        g = m.channel_gate(c)
        self.assertGreater(g.var(dim=1).mean().item(), 0)
        self.assertGreater(g.var(dim=0).mean().item(), 0)
        m.intervention = "channel-mean"
        torch.testing.assert_close(m.channel_gate(c), g.mean(1, keepdim=True))
        m.intervention = "channel-off"
        torch.testing.assert_close(m.channel_gate(c), torch.ones_like(g))
        self.assertTrue(torch.equal(m(s, f, c), f + m.alpha * (m.detail(s) * m.spatial_gate(c, f.shape[-2:]))))

    def test_empty_targets(self):
        from ultralytics.cfg import get_cfg
        model = attach(DetectionModel("yolo11s.yaml", nc=6, verbose=False), "M2")
        model.args = get_cfg()
        loss, _ = model({"img": torch.rand(2, 3, 128, 128), "cls": torch.empty(0, 1),
                         "batch_idx": torch.empty(0), "bboxes": torch.empty(0, 4)})
        self.assertTrue(torch.isfinite(loss).all())
        loss.sum().backward()

    def test_gradients_and_interventions(self):
        torch.manual_seed(0)
        s = torch.rand(2, 8, 16, 24)
        f = torch.rand(2, 16, 8, 12)
        c = torch.rand(2, 32, 4, 6)
        for gated in (False, True):
            m = DetailFusion(8, 16, 32, gated)
            opt = torch.optim.SGD(m.parameters(), lr=0.001)
            for step in range(2):
                opt.zero_grad()
                (m(s, f, c) * torch.randn_like(f)).sum().backward()
                for name, param in m.named_parameters():
                    if step or name == "alpha":
                        self.assertTrue(torch.isfinite(param.grad).all(), name)
                        self.assertGreater(param.grad.abs().sum().item(), 0, name)
                opt.step()
            if gated:
                g = m.spatial_gate(c, f.shape[-2:])
                self.assertGreater(g.std().item(), 0)
                m.intervention = "mean"
                torch.testing.assert_close(m.spatial_gate(c, f.shape[-2:]), g.mean((2, 3), keepdim=True))
                m.intervention = "flip"
                torch.testing.assert_close(m.spatial_gate(c, f.shape[-2:]), g.flip(-1))


if __name__ == "__main__":
    unittest.main()
