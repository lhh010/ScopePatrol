"""Regression tests for isolated final evaluation, without using the real test set."""
import importlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
metrics = importlib.import_module("18_m_metrics")
validate = importlib.import_module("02_validate")


class SplitTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for module, attr in ((metrics, "RUNS"), (validate, "RUNS"), (metrics, "DATASETS")):
            override = patch.object(module, attr, self.root)
            override.start()
            self.addCleanup(override.stop)

    def test_test_report_leaves_validation_intact(self):
        thr = dict.fromkeys(("overall_map50", "overall_map50_95", "per_class_recall",
                             "per_class_precision"), 0.5)
        values = dict.fromkeys(("map50", "map50_95", "precision", "recall"), 0.3)
        val = validate.write_report("A", values, [], False, ["low"], thr)
        old = val.read_bytes()
        test = validate.write_report("A", values, [], False, ["low"], thr, split="test")
        self.assertEqual(test.parent, self.root / "final_test/A")
        self.assertEqual(val.read_bytes(), old)

    def test_predictions_and_labels_follow_split(self):
        for split, cls in (("val", 3), ("test", 5)):
            base = self.root / "unified_6cls"
            images, labels = base / "images" / split, base / "labels" / split
            images.mkdir(parents=True)
            labels.mkdir(parents=True)
            Image.new("RGB", (10, 10)).save(images / f"{split}.jpg")
            (labels / f"{split}.txt").write_text(f"{cls} 0.5 0.5 1 1")
            dest = self.root / ("A_val" if split == "val" else "final_test/A")
            dest.mkdir(parents=True)
            pred = [{"image_id": split, "category_id": cls + 1, "bbox": [0, 0, 10, 10], "score": 1}]
            (dest / "predictions.json").write_text(json.dumps(pred))
        frames = metrics.load_split()
        self.assertEqual(metrics.evaluate_run("A", frames)["f1_conf25"]["syringe"]["f1"], 1)
        test = metrics.load_split(split="test")
        res = metrics.evaluate_run("A", test, "test")
        self.assertEqual(res["f1_conf25"]["short_brush"]["f1"], 1)
        with self.assertRaises(ValueError):
            metrics.evaluate_run("A", frames, "test")

    def test_wrong_count_and_existing_report(self):
        with patch.object(metrics, "load_split", return_value=[]), patch.object(
                sys, "argv", ["metrics", "A", "--split", "test", "--out", str(self.root)]):
            with self.assertRaisesRegex(SystemExit, "6786"):
                metrics.main()
            f = self.root / "metrics.json"
            f.write_text("keep")
            with self.assertRaises(SystemExit):
                metrics.main()
            self.assertEqual(f.read_text(), "keep")
