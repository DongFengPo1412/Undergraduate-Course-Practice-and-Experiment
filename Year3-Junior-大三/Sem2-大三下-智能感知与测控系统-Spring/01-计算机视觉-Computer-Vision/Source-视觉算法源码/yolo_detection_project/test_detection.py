"""Offline regression tests. No model downloads, camera or Tk window."""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import queue
import sys
import tempfile
import threading
import unittest
from unittest.mock import MagicMock, patch


HERE = Path(__file__).resolve().parent


def load(name, backend):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, ultralytics=backend, cv2=MagicMock()):
        spec.loader.exec_module(module)
    return module


class DetectionTests(unittest.TestCase):
    def setUp(self):
        self.backend = MagicMock()
        self.gui = load("detect_cam_gui", self.backend)
        self.simple = load("detect_cam_simple", self.backend)
        app = self.gui.YOLODetectionApp.__new__(self.gui.YOLODetectionApp)
        self.app = app
        app.model_lock, app.screenshot_lock = threading.Lock(), threading.Lock()
        app.model_request, app.camera_session = 0, 1
        app.active_model_name = "old"
        app.frame_queue, app.events = queue.Queue(maxsize=2), queue.SimpleQueue()
        app.current_model = MagicMock()
        app.current_model.predict.return_value = [MagicMock(boxes=None)]
        app.confidence = 0.25
        app.is_running = True
        app.save_screenshot_flag = False
        for name in ("btn_camera", "btn_screenshot", "list_objects", "lbl_fps",
                     "lbl_latency", "set_status", "draw_placeholder", "model_name_var"):
            setattr(app, name, MagicMock())

    def test_late_load_cannot_replace_selection_or_error(self):
        app = self.app
        pending = []
        with patch.object(threading, "Thread", side_effect=lambda target, daemon:
                          MagicMock(start=lambda: pending.append(target))):
            app.load_yolo_model("A")
            app.load_yolo_model("B")
        self.backend.YOLO.side_effect = lambda name: name
        pending[1]()
        pending[0]()
        app._handle_events()
        self.assertEqual(app.current_model, "B")
        self.assertIn("B", app.set_status.call_args.args[0])
        app.events.put(("model", 1, "A", None, "old error"))
        app._handle_events()
        app.model_name_var.set.assert_not_called()

    def test_camera_errors_end_only_current_session(self):
        app = self.app
        for fault in ("open", "read", "predict"):
            with self.subTest(fault=fault), patch.object(self.gui, "cv2") as cv:
                app.is_running = True
                cap = cv.VideoCapture.return_value
                cap.isOpened.return_value = fault != "open"
                cap.read.return_value = (fault != "read", object())
                app.current_model.predict.side_effect = RuntimeError("model error")
                app.camera_thread(1)
                app._handle_events()
                cap.release.assert_called_once()
                self.assertFalse(app.is_running)
                self.assertTrue(app.set_status.call_args.kwargs["is_error"])
        app.camera_session = 2
        app.is_running = True
        app.events.put(("end", 1, "stale"))
        app._handle_events()
        self.assertTrue(app.is_running)

    def test_close_waits_for_camera_cleanup(self):
        app = self.app
        app.window, app.worker = MagicMock(), MagicMock()
        app.worker.is_alive.side_effect = [True, False]
        with patch.object(self.gui.messagebox, "askokcancel", return_value=True) as ask:
            app.on_closing()
            self.assertFalse(app.is_running)
            app.window.destroy.assert_not_called()
            app.window.after.call_args.args[1]()
            app.window.destroy.assert_called_once()
            ask.assert_called_once()

    def test_gui_screenshot_failure(self):
        app = self.app
        app.save_screenshot_flag = True
        with patch.object(self.gui, "cv2") as cv:
            cv.error = RuntimeError
            cv.imwrite.return_value = False
            cv.VideoCapture.return_value.read.side_effect = [(True, object()), (False, None)]
            app.camera_thread(1)
            app._handle_events()
        messages = [call.args[0] for call in app.set_status.call_args_list]
        self.assertTrue(any("截图保存失败" in s for s in messages))
        self.assertFalse(any("截图已保存" in s for s in messages))

    def test_cli_screenshot_and_inference_failures(self):
        with patch.object(self.simple, "cv2") as cv, contextlib.redirect_stdout(io.StringIO()) as log:
            cv.error = RuntimeError
            cv.imwrite.return_value = False
            cv.waitKey.side_effect = [ord("s"), ord("q")]
            cap = cv.VideoCapture.return_value
            cap.read.return_value = (True, object())
            self.simple.main()
            self.assertIn("保存截图失败", log.getvalue())
            self.assertNotIn("成功保存截图", log.getvalue())
            self.backend.YOLO.return_value.predict.side_effect = RuntimeError("model error")
            with self.assertRaises(RuntimeError):
                self.simple.main()
            self.assertEqual(cap.release.call_count, 2)

    def test_template_only_then_training_failure(self):
        training = load("train_yolo", self.backend)
        with tempfile.TemporaryDirectory() as folder, patch.dict(sys.modules, ultralytics=self.backend):
            previous = os.getcwd()
            try:
                os.chdir(folder)
                self.assertEqual(training.main(), 0)
                self.assertTrue(Path("my_custom_dataset/dataset.yaml").exists())
                self.backend.YOLO.assert_not_called()
                self.backend.YOLO.return_value.train.side_effect = RuntimeError("training failed")
                self.assertNotEqual(training.main(), 0)
            finally:
                os.chdir(previous)


if __name__ == "__main__":
    unittest.main()
