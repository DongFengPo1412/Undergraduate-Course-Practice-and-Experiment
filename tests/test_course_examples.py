"""Self-contained checks of the maintained camera and classifier examples."""
import ast
import json
import runpy
import shutil
import sys
import tempfile
from unittest.mock import MagicMock, patch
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

    def test_archived_assignment_uses_shared_images_and_separate_checkpoint(self):
        old = next(CLASSIFIER.parents[1].glob("Projects-*/分类作业-Dir"))
        for name in ("train_classifier.py", "predict_classifier.py"):
            module = runpy.run_path(str(old / name))
            self.assertEqual(module["dataset_path"](), CLASSIFIER / "dataset")
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "standalone" / "assignment"
            copy.mkdir(parents=True)
            for name in ("train_classifier.py", "predict_classifier.py"):
                shutil.copyfile(old / name, copy / name)
            with self.assertRaises(FileNotFoundError):
                runpy.run_path(str(copy / "train_classifier.py"))["main"]()
            with patch.object(sys, "argv", ["predict_classifier.py"]), self.assertRaises(FileNotFoundError):
                runpy.run_path(str(copy / "predict_classifier.py"), run_name="__main__")
            self.assertFalse((copy / "verification_results.json").exists())
            (copy / "dataset").mkdir()
            self.assertEqual(runpy.run_path(str(copy / "predict_classifier.py"))["dataset_path"](),
                             copy.resolve() / "dataset")

    def test_classifier_split_is_reproducible(self):
        import torch
        from torchvision.datasets import ImageFolder

        module = runpy.run_path(str(CLASSIFIER / "train_classifier.py"))
        dataset = ImageFolder(CLASSIFIER / "dataset")
        with tempfile.TemporaryDirectory() as directory, torch.random.fork_rng(devices=[]):
            path = Path(directory) / "split.json"
            reports = []
            for seed in (7, 123):
                torch.random.default_generator.manual_seed(seed)
                train, test = module["split_dataset"](dataset)
                module["save_split"](path, train, test)
                reports.append(json.loads(path.read_text(encoding="utf-8")))
        self.assertEqual(reports[0], reports[1])
        train, test = reports[0]["train"], reports[0]["test"]
        self.assertEqual((len(train), len(test)), (2400, 600))
        self.assertEqual(len(set(train + test)), len(dataset))
        self.assertTrue(all((dataset.root / p).is_file() and not Path(p).is_absolute()
                            for p in train + test))

    def test_blend_uses_supplied_paths(self):
        script = next(CAMERA.parents[1].glob("Tasks-*/cv1.py"))
        mp = MagicMock()
        detector = mp.solutions.face_detection.FaceDetection.return_value.__enter__.return_value
        detector.process.return_value.detections = []
        with patch.dict(sys.modules, {"mediapipe": mp}), tempfile.TemporaryDirectory() as directory:
            demo = runpy.run_path(str(script))
            for name in ("input.jpg", "style_cyborg.jpg"):
                self.assertIsNotNone(demo["read_image"](demo["ASSETS"] / name))
            left, right, result = [Path(directory) / f"{s}.png" for s in "左右图"]
            for path, level in [(left, 25), (right, 210)]:
                img = np.full((64, 240, 3), level, np.uint8)
                cv2.imencode(".png", img)[1].tofile(str(path))
            with patch.object(cv2, "imshow"), patch.object(cv2, "waitKey"), patch.object(cv2, "destroyAllWindows"):
                demo["create_half_half_blend"](left, right, result)
            image = demo["read_image"](result)
            self.assertLess(abs(int(image[0, 0, 0]) - 25), 2)
            self.assertLess(abs(int(image[0, -1, 0]) - 210), 2)

    def test_soh_verification_matches_one_based_plot_including_last_sample(self):
        script = next(CLASSIFIER.parents[1].glob("Projects-*/回归作业-Dir/train_regressor.py"))
        rows = runpy.run_path(str(script))["verification_rows"]
        for size in (99, 100, 499, 500, 999, 1000, 1913):
            with self.subTest(size=size):
                actual = np.arange(size, dtype=float)
                predicted = actual + 0.25
                expected = [{"cycle": cycle, "actual_soh": cycle - 1,
                             "predicted_soh": cycle - 0.75, "error": 0.25}
                            for cycle in (100, 500, 1000) if cycle <= size]
                self.assertEqual(rows(actual, predicted), expected)

    def test_archived_battery_input(self):
        # All writes, including failed preprocessing, stay inside the fixture.
        script = next(CLASSIFIER.parents[1].glob("Projects-*/回归作业-Dir/preprocess_data.py"))
        data = next(CLASSIFIER.parents[1].glob("Project2-*/src/CLACEdata"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copy = root / "archive" / "regression"
            copy.mkdir(parents=True)
            shutil.copyfile(script, copy / script.name)
            inputs = root / data.parents[1].name / "src" / "CLACEdata"
            shutil.copytree(data, inputs)
            demo = runpy.run_path(str(copy / script.name))
            demo["main"]()
            cache = copy / "battery_data.npz"
            X, y, X_test, y_test = demo["load_prepared_data"](cache)
            self.assertEqual((X.shape, y.shape), ((7117, 4), (7117,)))
            self.assertEqual((X_test.shape, y_test.shape), ((1913, 4), (1913,)))
            before = cache.read_bytes()
            with patch.object(np, "savez", side_effect=OSError), self.assertRaises(OSError):
                demo["main"]()
            self.assertEqual(cache.read_bytes(), before)
            book = inputs / "CX2_36.xlsx"
            book.rename(book.with_suffix(".saved"))
            with self.assertRaises(FileNotFoundError):
                demo["main"]()
            self.assertEqual(cache.read_bytes(), before)
            with self.assertRaises(FileNotFoundError):
                demo["load_prepared_data"](cache)
            book.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "stale"):
                demo["load_prepared_data"](cache)
            np.savez(cache, X_train=X, y_train=y, X_test=X_test, y_test=y_test)
            with self.assertRaisesRegex(ValueError, "preprocess"):
                demo["load_prepared_data"](cache)

    def test_missing_soh_training_input_or_cache_fails(self):
        script = next(CLASSIFIER.parents[1].glob("Project2-*/src/battery_soh_regressor.py"))
        train = next(CLASSIFIER.parents[1].glob("Projects-*/回归作业-Dir/train_regressor.py"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = root / "CLACEdata"
            inputs.mkdir()
            for name in ("CS2_33.xlsx", "CX2_36.xlsx"):
                (inputs / name).touch()
            for source, missing in ((script, "CS2_34.xlsx"), (train, "battery_data.npz")):
                copy = root / source.name
                shutil.copyfile(source, copy)
                with self.assertRaisesRegex(FileNotFoundError, missing):
                    runpy.run_path(str(copy))["main"]()

    def test_classifier_requires_the_prediction_class_mapping(self):
        expected = ("8PSK", "BPSK", "PAM4", "QAM16", "QAM64", "QPSK")
        self.assertEqual(runpy.run_path(str(CLASSIFIER / "predict_classifier.py"))["CLASSES"], expected)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            train = root / "train_classifier.py"
            shutil.copyfile(CLASSIFIER / train.name, train)
            checkpoint = root / "modulation_model.pth"
            checkpoint.write_bytes(b"keep")
            demo = runpy.run_path(str(train))
            self.assertEqual(demo["CLASSES"], expected)
            with self.assertRaises(FileNotFoundError):
                demo["main"]()
            for name in (*expected[:-1], "other", "QPSK"):
                folder = root / "dataset" / name
                folder.mkdir(parents=True)
                (folder / "sample.png").touch()
                if name in ("QAM64", "other", "QPSK"):
                    with self.subTest(name=name), self.assertRaisesRegex(ValueError, "class folders"):
                        demo["main"]()
                    self.assertEqual(checkpoint.read_bytes(), b"keep")
                    self.assertFalse((root / "modulation_split.json").exists())

    def test_predict_requires_model_and_image(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "predict_classifier.py"
            shutil.copyfile(CLASSIFIER / path.name, path)
            predict = runpy.run_path(str(path))["predict"]
            with self.assertRaisesRegex(FileNotFoundError, "Model"):
                predict("missing.png")
            (path.parent / "modulation_model.pth").touch()
            with self.assertRaisesRegex(FileNotFoundError, "Image"):
                predict("missing.png")
