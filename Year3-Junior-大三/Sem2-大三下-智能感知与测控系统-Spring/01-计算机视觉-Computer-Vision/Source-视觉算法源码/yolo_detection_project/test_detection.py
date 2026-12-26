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
        app.model_lock = threading.Lock()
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

    def test_refresh_renders_only_latest_valid_frame_and_yields_to_tk(self):
        app = self.app
        app.window, app.conf_var = MagicMock(), MagicMock()
        app.canvas_width = app.canvas_height = 0
        frame = MagicMock()
        frame.shape = (10, 10, 3)
        data = dict(frame=frame, session=1, model=app.current_model, latency=10, objects=[])
        for fps in (1, 2):
            app.frame_queue.put_nowait(dict(data, fps=fps))

        def refill(**kwargs):
            if app.lbl_fps.config.call_count < 4:
                app.frame_queue.put_nowait(dict(data, fps=3))

        app.lbl_fps.config.side_effect = refill
        app.update_gui_loop()
        app.lbl_fps.config.assert_called_once_with(text="采集处理帧率: 2.0 FPS")
        app.window.after.assert_called_once_with(15, app.update_gui_loop)
        self.assertEqual(app.frame_queue.qsize(), 1)
        app.lbl_fps.config.side_effect = None
        app.frame_queue.put_nowait(dict(data, fps=4, model=MagicMock()))
        app.update_gui_loop()
        app.lbl_fps.config.assert_called_with(text="采集处理帧率: 3.0 FPS")

    def test_successful_switch_clears_display_until_first_matching_frame(self):
        app = self.app
        del app.draw_placeholder  # Use the actual placeholder with a fake canvas.
        app.window, app.conf_var, app.canvas = MagicMock(), MagicMock(), MagicMock()
        app.canvas_width = app.canvas_height = 80
        frame = MagicMock()
        frame.shape = (20, 20, 3)
        old = dict(frame=frame, session=1, model=app.current_model, latency=137,
                   objects=["cat"], fps=30)
        app.frame_queue.put_nowait(old)
        image = self.gui.PIL.Image.new("RGB", (20, 20))
        with patch.object(self.gui.PIL.Image, "fromarray", return_value=image), \
             patch.object(self.gui.PIL.ImageTk, "PhotoImage", side_effect=["A", "B"]):
            app.update_gui_loop()
            self.assertEqual(app.canvas.image, "A")
            app.canvas.delete.reset_mock()
            app.list_objects.delete.reset_mock()
            app.events.put(("model", 0, "bad", None, "load failed"))
            app.update_gui_loop()
            self.assertEqual(app.canvas.image, "A")
            app.list_objects.delete.assert_not_called()
            app.lbl_latency.config.assert_called_with(text="预测调用耗时: 137 ms")

            model = MagicMock()
            app.model_request += 1
            app.events.put(("model", app.model_request, "B", model, None))
            app.frame_queue.put_nowait(old)
            app.update_gui_loop()
            self.assertEqual(app.active_model_name, "B")
            app.canvas.delete.assert_called_once_with("all")
            self.assertIsNone(app.canvas.image)
            self.assertIn("首帧", app.canvas.create_text.call_args.kwargs["text"])
            app.list_objects.delete.assert_called_once_with(0, self.gui.tk.END)
            app.lbl_fps.config.assert_called_with(text="采集处理帧率: -- FPS")
            app.lbl_latency.config.assert_called_with(text="预测调用耗时: -- ms")

            app.frame_queue.put_nowait(dict(old, model=model, objects=["car"], latency=165))
            app.update_gui_loop()
            self.assertEqual(app.canvas.image, "B")
            app.lbl_latency.config.assert_called_with(text="预测调用耗时: 165 ms")
            app.list_objects.insert.assert_called_with(self.gui.tk.END, " car: 1")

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

    def test_old_inference_cannot_consume_new_model_screenshot(self):
        self._check_switch_during_prediction(None)

    def test_late_model_error_does_not_end_capture(self):
        self._check_switch_during_prediction("predict")

    def test_late_plot_error_does_not_end_capture(self):
        self._check_switch_during_prediction("plot")

    def _check_switch_during_prediction(self, fault):
        app = self.app
        old_result, new_result = MagicMock(boxes=None), MagicMock(boxes=None)
        new_model = MagicMock()
        new_model.predict.return_value = [new_result]

        def select_and_capture(**kwargs):
            app.events.put(("model", app.model_request, "B", new_model, None))
            app._handle_events()
            app.trigger_screenshot()
            if fault == "predict":
                raise RuntimeError("obsolete prediction")
            if fault == "plot":
                old_result.plot.side_effect = RuntimeError("obsolete plot")
            return [old_result]

        app.current_model.predict.side_effect = select_and_capture
        with patch.object(self.gui, "cv2") as cv:
            cv.VideoCapture.return_value.read.side_effect = [(True, 1), (True, 2), (False, None)]
            app.camera_thread(1)
            cv.VideoCapture.return_value.release.assert_called_once()
            new_model.predict.assert_called_once_with(source=2, conf=app.confidence, verbose=False)
            cv.imwrite.assert_called_once()
            self.assertIs(cv.imwrite.call_args.args[1], new_result.plot.return_value)

    def test_pending_screenshot_cannot_move_to_another_model(self):
        app = self.app
        app.trigger_screenshot()
        app.events.put(("model", app.model_request, "B", MagicMock(), None))
        app._handle_events()
        self.assertFalse(app.save_screenshot_flag)
        app.trigger_screenshot()
        app._stop_camera()
        self.assertFalse(app.save_screenshot_flag)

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
