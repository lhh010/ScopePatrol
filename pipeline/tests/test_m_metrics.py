"""Coverage, FP-budget recall, and fixed-threshold F1."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import importlib
metrics = importlib.import_module("18_m_metrics")


class MetricTests(unittest.TestCase):
    def test_reject_invalid_class_before_indexing(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "predictions.json"
            path.write_text('[{"image_id":"a","category_id":0,"bbox":[0,0,1,1],"score":1}]')
            with self.assertRaises(ValueError):
                metrics.load_predictions(path, {"a.jpg"})

    def test_duplicate_boxes_only_match_once(self):
        frames = [("a.jpg", [(3, (0, 0, 10, 10))])]
        preds = {"a.jpg": [(0, 0, 10, 10, 0.25, 3)] * 2}
        row = metrics.f1_at_conf(frames, preds)["syringe"]
        self.assertEqual((row["tp"], row["fp"], row["fn"]), (1, 1, 0))
        self.assertAlmostEqual(row["f1"], 2 / 3)

    def test_coverage_separates_iou_from_score(self):
        frames = [("a.jpg", [(3, (0, 0, 10, 10))])]
        preds = {"a.jpg": [(0, 0, 10, 10, 0.10, 3)]}
        row = metrics.coverage(frames, preds)["syringe"]
        self.assertEqual(row["iou50"], 1)
        self.assertEqual(row["iou50_conf05"], 1)
        self.assertEqual(row["iou50_conf25"], 0)

    def test_fp_budget_keeps_tied_scores_together(self):
        frames = [("a.jpg", [(5, (0, 0, 10, 10))]), ("b.jpg", [])]
        preds = {
            "a.jpg": [(0, 0, 10, 10, 0.9, 5), (20, 20, 30, 30, 0.4, 5)],
            "b.jpg": [(0, 0, 10, 10, 0.4, 5)],
        }
        # budget 0: the tied 0.4 group adds a false positive, so it stays out.
        row = metrics.recall_at_fp_budget(frames, preds, budget=0)["short_brush"]
        self.assertEqual(row["tp"], 1)
        self.assertEqual(row["fp"], 0)
        self.assertEqual(row["recall"], 1.0)

    def test_f1_counts_low_score_hit_as_miss(self):
        frames = [("a.jpg", [(4, (0, 0, 10, 10))])]
        preds = {"a.jpg": [(0, 0, 10, 10, 0.20, 4)]}
        row = metrics.f1_at_conf(frames, preds)["scope_distal_end"]
        self.assertEqual(row["fn"], 1)
        self.assertEqual(row["f1"], 0.0)


if __name__ == "__main__":
    unittest.main()
