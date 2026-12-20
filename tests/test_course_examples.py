"""Self-contained checks of the maintained camera and classifier examples."""
import ast
import runpy
import unittest
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CAMERA = next(ROOT.glob("Year3*/*/01-*/Source-*/camera_undistort.py"))
CLASSIFIER = next(ROOT.glob("Year3*/*/03-*/Project1-*/src/train_classifier.py")).parent


class CourseExamples(unittest.TestCase):
    def test_barrel_distortion_round_trip(self):
        demo = runpy.run_path(str(CAMERA))
        grid = demo["draw_checkerboard"]()
        distort = demo["distort_image"]
        warped, k, d = distort(grid, -0.25, 0.05)
        result = cv2.undistort(warped, k, d)
        mask, _, _ = distort(np.full(grid.shape[:2], 255, np.uint8), -0.25, 0.05)
        valid = cv2.undistort(mask, k, d) == 255
        self.assertGreater(valid.mean(), 0.95)
        before = cv2.absdiff(grid, warped)[valid].mean()
        after = cv2.absdiff(grid, result)[valid].mean()
        self.assertGreater(before, 40.0)
        self.assertLess(after, 3.0)
        self.assertLess(after, 0.05 * before)

    def test_checkpoint_paths_are_relative_to_scripts(self):
        # Inspect the actual save/load arguments without running the training loop.
        for name in ("train_classifier.py", "predict_classifier.py"):
            tree = ast.parse((CLASSIFIER / name).read_text(encoding="utf-8"))
            assignments = {n.targets[0].id: ast.unparse(n.value) for n in ast.walk(tree)
                           if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
            self.assertEqual(assignments["current_dir"], "os.path.dirname(os.path.abspath(__file__))")
            self.assertEqual(assignments["model_path"], "os.path.join(current_dir, 'modulation_model.pth')")
            calls = [ast.unparse(n) for n in ast.walk(tree) if isinstance(n, ast.Call)]
            expected = ("torch.save(model.state_dict(), model_path)" if name.startswith("train")
                        else "open(model_path, 'rb')")
            self.assertIn(expected, calls)
