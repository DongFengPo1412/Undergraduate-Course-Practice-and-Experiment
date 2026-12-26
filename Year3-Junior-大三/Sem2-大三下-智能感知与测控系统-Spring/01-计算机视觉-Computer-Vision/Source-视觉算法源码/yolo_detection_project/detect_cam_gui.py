import tkinter as tk
from tkinter import ttk, messagebox
import cv2
import PIL.Image, PIL.ImageTk
import threading
import queue
import time
import os
from datetime import datetime
from collections import Counter
from ultralytics import YOLO

class YOLODetectionApp:
    def __init__(self, window):
        self.window = window
        self.window.title("YOLO26 实时目标检测控制台")
        self.window.geometry("1150x700")
        self.window.configure(bg="#121212")

        # 线程安全队列，用于传输视频帧和识别数据
        self.frame_queue = queue.Queue(maxsize=2)
        self.is_running = False
        self.current_model = None
        self.model_lock = threading.Lock()
        self.model_request = self.camera_session = 0
        self.active_model_name = ""
        self.events = queue.SimpleQueue()
        self.worker = None
        self.confidence = 0.25
        # 截图请求与模型切换共用 model_lock。
        self.save_screenshot_flag = False

        # 设置UI样式
        self.setup_styles()

        # 初始化UI组件
        self.create_widgets()

        # 默认选中的模型
        self.model_name_var.set("yolo26n.pt")
        self.load_yolo_model("yolo26n.pt")

        # 窗口关闭事件处理
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)

        # 启动定时器轮询帧队列
        self.update_gui_loop()

    def setup_styles(self):
        # 调整Tkinter默认控件的外观
        style = ttk.Style()
        style.theme_use("clam")

        # 黑暗主题配置
        style.configure(".", background="#121212", foreground="#EEEEEE")
        style.configure("TFrame", background="#1E1E1E")
        style.configure("TLabelframe", background="#1E1E1E", foreground="#00ADB5", bordercolor="#333333")
        style.configure("TLabelframe.Label", background="#1E1E1E", foreground="#00ADB5", font=("Microsoft YaHei", 10, "bold"))

        # 下拉框样式
        style.configure("TCombobox", fieldbackground="#2D2D2D", background="#3F3F3F", foreground="#EEEEEE", arrowcolor="#00ADB5")

        # 标签字号
        style.configure("TLabel", background="#1E1E1E", foreground="#EEEEEE", font=("Microsoft YaHei", 10))
        style.configure("Title.TLabel", background="#1E1E1E", foreground="#00ADB5", font=("Microsoft YaHei", 16, "bold"))

    def create_widgets(self):
        # ---------------- 顶部标题栏 ----------------
        self.header_frame = tk.Frame(self.window, bg="#1E1E1E", height=60)
        self.header_frame.pack(fill=tk.X, side=tk.TOP)
        self.header_frame.pack_propagate(False)

        title_label = ttk.Label(self.header_frame, text="YOLO26 实时智能目标检测系统", style="Title.TLabel")
        title_label.pack(side=tk.LEFT, padx=20, pady=10)

        self.status_bar = tk.Label(self.window, text="状态: 系统就绪", bd=1, relief=tk.SUNKEN, anchor=tk.W, bg="#1E1E1E", fg="#888888", font=("Microsoft YaHei", 9))
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

        # ---------------- 主容器 ----------------
        self.main_container = tk.Frame(self.window, bg="#121212")
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # ---------------- 左侧控制面板 ----------------
        self.left_panel = ttk.LabelFrame(self.main_container, text=" 控制面板 ")
        self.left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        # 内部容器，添加内边距
        left_inner = tk.Frame(self.left_panel, bg="#1E1E1E", width=250)
        left_inner.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        left_inner.pack_propagate(False)

        # 模型选择
        ttk.Label(left_inner, text="1. 选择YOLO模型").pack(anchor=tk.W, pady=(0, 5))
        self.model_name_var = tk.StringVar()
        self.model_combo = ttk.Combobox(
            left_inner,
            textvariable=self.model_name_var,
            values=["yolo26n.pt", "yolo26s.pt", "yolo11n.pt", "yolov10n.pt", "yolov8n.pt"],
            state="readonly"
        )
        self.model_combo.pack(fill=tk.X, pady=(0, 20))
        self.model_combo.bind("<<ComboboxSelected>>", self.on_model_changed)

        # 置信度滑块
        ttk.Label(left_inner, text="2. 置信度阈值 (Confidence)").pack(anchor=tk.W, pady=(0, 5))
        self.conf_var = tk.DoubleVar(value=0.25)
        self.conf_slider = tk.Scale(
            left_inner,
            from_=0.05,
            to=1.0,
            resolution=0.05,
            orient=tk.HORIZONTAL,
            variable=self.conf_var,
            bg="#1E1E1E",
            fg="#EEEEEE",
            troughcolor="#2D2D2D",
            activebackground="#00ADB5",
            highlightthickness=0
        )
        self.conf_slider.pack(fill=tk.X, pady=(0, 30))

        # 摄像头开关按钮
        self.btn_camera = tk.Button(
            left_inner,
            text="▶ 启动摄像头",
            font=("Microsoft YaHei", 10, "bold"),
            bg="#10B981", # 绿色
            fg="#FFFFFF",
            activebackground="#059669",
            activeforeground="#FFFFFF",
            bd=0,
            padx=10,
            pady=8,
            cursor="hand2",
            command=self.toggle_camera
        )
        self.btn_camera.pack(fill=tk.X, pady=(0, 15))

        # 截图保存按钮
        self.btn_screenshot = tk.Button(
            left_inner,
            text="📷 保存检测截图",
            font=("Microsoft YaHei", 10, "bold"),
            bg="#00ADB5", # 蓝绿色
            fg="#FFFFFF",
            activebackground="#008B90",
            activeforeground="#FFFFFF",
            bd=0,
            padx=10,
            pady=8,
            cursor="hand2",
            state=tk.DISABLED,
            command=self.trigger_screenshot
        )
        self.btn_screenshot.pack(fill=tk.X, pady=(0, 15))

        # ---------------- 中间视频画布 ----------------
        self.center_panel = ttk.LabelFrame(self.main_container, text=" 实时视频流 ")
        self.center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.canvas = tk.Canvas(self.center_panel, bg="#151515", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.canvas.bind("<Configure>", self.on_canvas_resize)

        # 默认画布提示文字
        self.canvas_width = 640
        self.canvas_height = 480
        self.draw_placeholder()

        # ---------------- 右侧统计面板 ----------------
        self.right_panel = ttk.LabelFrame(self.main_container, text=" 数据统计 ")
        self.right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))

        right_inner = tk.Frame(self.right_panel, bg="#1E1E1E", width=200)
        right_inner.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        right_inner.pack_propagate(False)

        # 运行信息
        ttk.Label(right_inner, text="性能参数", font=("Microsoft YaHei", 10, "bold"), foreground="#00ADB5").pack(anchor=tk.W, pady=(0, 10))

        self.lbl_fps = ttk.Label(right_inner, text="采集处理帧率: -- FPS")
        self.lbl_fps.pack(anchor=tk.W, pady=(0, 5))

        self.lbl_latency = ttk.Label(right_inner, text="预测调用耗时: -- ms")
        self.lbl_latency.pack(anchor=tk.W, pady=(0, 25))

        # 检测目标统计
        ttk.Label(right_inner, text="检测到的物体", font=("Microsoft YaHei", 10, "bold"), foreground="#00ADB5").pack(anchor=tk.W, pady=(0, 10))

        # 使用Listbox展示检测到的物体列表
        self.list_objects = tk.Listbox(
            right_inner,
            bg="#151515",
            fg="#EEEEEE",
            selectbackground="#00ADB5",
            selectforeground="#FFFFFF",
            font=("Consolas", 10),
            bd=0,
            highlightthickness=1,
            highlightbackground="#333333"
        )
        self.list_objects.pack(fill=tk.BOTH, expand=True)

    def draw_placeholder(self):
        self.canvas.delete("all")
        self.canvas.image = None
        self.canvas.create_rectangle(0, 0, self.canvas_width, self.canvas_height, fill="#151515")
        self.canvas.create_text(
            self.canvas_width // 2,
            self.canvas_height // 2,
            text=("等待当前模型的首帧检测结果…" if self.is_running else
                  "📷 摄像头未启动\n\n请点击左侧控制面板的【启动摄像头】开始实时检测"),
            fill="#888888",
            justify=tk.CENTER,
            font=("Microsoft YaHei", 11)
        )

    def on_canvas_resize(self, event):
        self.canvas_width = event.width
        self.canvas_height = event.height
        if not self.is_running:
            self.draw_placeholder()

    def load_yolo_model(self, model_name):
        self.model_request += 1
        request = self.model_request
        self.set_status(f"正在后台加载模型: {model_name}...")

        def bg_load():
            try:
                model = YOLO(model_name)
            except Exception as exc:
                self.events.put(("model", request, model_name, None, str(exc)))
            else:
                self.events.put(("model", request, model_name, model, None))

        threading.Thread(target=bg_load, daemon=True).start()

    def _handle_events(self):
        # Only the Tk thread may publish a selection or update the widgets.
        while True:
            try:
                kind, token, *args = self.events.get_nowait()
            except queue.Empty:
                return
            if kind == "model":
                if token != self.model_request:
                    continue
                name, model, error = args
                if error is not None:
                    self.model_name_var.set(self.active_model_name)
                    self.set_status(f"无法加载 {name}: {error}", is_error=True)
                    continue
                with self.model_lock:
                    self.save_screenshot_flag = False
                    self.current_model = model
                    self.active_model_name = name
                self._clear_preview()
                self.set_status(f"成功载入模型: {name}")
            elif token == self.camera_session and self.is_running:
                if kind == "end":
                    self._stop_camera()
                    if args[0]:
                        self.set_status(args[0], is_error=True)
                elif kind == "screenshot":
                    self.set_status(args[0], is_error=args[1])

    def on_model_changed(self, event):
        model_name = self.model_name_var.get()
        self.load_yolo_model(model_name)

    def set_status(self, text, is_error=False):
        color = "#EF4444" if is_error else "#888888"
        self.status_bar.config(text=f"状态: {text}", fg=color)

    def _stop_camera(self):
        with self.model_lock:
            self.is_running = False
            self.save_screenshot_flag = False
        self.btn_camera.config(text="▶ 启动摄像头", bg="#10B981", activebackground="#059669")
        self.btn_screenshot.config(state=tk.DISABLED)
        self._clear_preview()
        self.set_status("摄像头已停止。")

    def _clear_preview(self):
        self.lbl_fps.config(text="采集处理帧率: -- FPS")
        self.lbl_latency.config(text="预测调用耗时: -- ms")
        self.list_objects.delete(0, tk.END)
        self.draw_placeholder()

    def toggle_camera(self):
        if self.is_running:
            self._stop_camera()
            return
        if self.worker is not None and self.worker.is_alive():
            self.set_status("摄像头正在释放，请稍后重试。")
            return
        self.camera_session += 1
        self.is_running = True
        self.btn_camera.config(text="■ 停止摄像头", bg="#EF4444", activebackground="#DC2626")
        self.btn_screenshot.config(state=tk.NORMAL)
        self.set_status("正在启动摄像头并建立数据通道...")
        self.worker = threading.Thread(target=self.camera_thread, args=(self.camera_session,), daemon=True)
        self.worker.start()

    def trigger_screenshot(self):
        with self.model_lock:
            if not self.is_running or self.current_model is None:
                self.set_status("请在摄像头启动且模型加载完成后截图。", is_error=True)
                return
            self.save_screenshot_flag = True
        self.set_status("正在截取当前画面...")

    def camera_thread(self, session):
        cap, error = None, None
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                raise RuntimeError("无法打开摄像头，请检查连接和权限。")
            self._capture_frames(cap, session)
        except Exception as exc:
            error = f"采集或预测失败: {exc}"
        finally:
            try:
                if cap is not None:
                    cap.release()
            finally:
                self.events.put(("end", session, error))

    def _capture_frames(self, cap, session):
        prev_time = time.perf_counter()
        while self.is_running and session == self.camera_session:
            ret, frame = cap.read()
            if not ret:
                raise RuntimeError("无法读取摄像头画面。")
            conf_val = self.confidence
            # 保证读取模型时的线程安全
            with self.model_lock:
                model = self.current_model

            if model is None:
                # 模型还未加载完毕，显示等待
                cv2.putText(frame, "Loading YOLO model...", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
                annotated = frame
                labels = []
                latency = 0
            else:
                try:
                    # 记录推理起始时间
                    start_t = time.perf_counter()
                    results = model.predict(source=frame, conf=conf_val, verbose=False)
                    latency = (time.perf_counter() - start_t) * 1000  # ms

                    # 绘制目标边界框
                    annotated = results[0].plot()

                    # 统计检测到的类别
                    labels = []
                    if results[0].boxes is not None:
                        for box in results[0].boxes:
                            class_id = int(box.cls[0])
                            class_name = model.names[class_id]
                            labels.append(class_name)
                except Exception:
                    # Match the success path: obsolete results and errors belong
                    # to the replaced model, not to the next frame or screenshot.
                    with self.model_lock:
                        if model is not self.current_model:
                            continue
                    raise

            # 2. 计算 FPS
            curr_time = time.perf_counter()
            fps = 1.0 / (curr_time - prev_time) if curr_time - prev_time > 0 else 0
            prev_time = curr_time

            # A prediction can finish after Tk publishes a new model.
            with self.model_lock:
                if not self.is_running or session != self.camera_session:
                    return
                if model is not self.current_model:
                    continue
                save = self.save_screenshot_flag
                self.save_screenshot_flag = False
            if save:
                filename = datetime.now().strftime("yolo_detect_%Y%m%d_%H%M%S_%f.jpg")
                try:
                    if not cv2.imwrite(filename, annotated):
                        raise OSError(filename)
                except (cv2.error, OSError) as exc:
                    self.events.put(("screenshot", session, f"截图保存失败: {exc}", True))
                else:
                    self.events.put(("screenshot", session, f"截图已保存到: {os.path.abspath(filename)}", False))
            # 4. 转换色彩格式为 RGB，用于 Tkinter 显示
            rgb_frame = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

            # 将处理后的帧和性能参数送入队列
            data = {
                "session": session, "model": model,
                "frame": rgb_frame,
                "fps": fps,
                "latency": latency,
                "objects": labels
            }

            try:
                # 满队列时自动丢弃旧帧，防止延迟累积
                self.frame_queue.put(data, timeout=0.05)
            except queue.Full:
                try:
                    self.frame_queue.get_nowait()
                    self.frame_queue.put_nowait(data)
                except (queue.Empty, queue.Full):
                    pass


    # ---------------- GUI 渲染刷新循环 ----------------
    def update_gui_loop(self):
        self._handle_events()
        self.confidence = self.conf_var.get()
        # 每次只取一批，避免渲染期间生产者持续补帧占用 Tk 事件循环。
        data = None
        for _ in range(self.frame_queue.maxsize):
            try:
                candidate = self.frame_queue.get_nowait()
            except queue.Empty:
                break
            if (self.is_running and candidate["session"] == self.camera_session
                    and candidate["model"] is self.current_model):
                data = candidate

        if data is not None:
            # 渲染图像
            frame = data["frame"]
            h, w, _ = frame.shape

            # 适应 Canvas 大小进行等比例缩放
            scale_w = self.canvas_width / w
            scale_h = self.canvas_height / h
            scale = min(scale_w, scale_h)

            new_w = int(w * scale)
            new_h = int(h * scale)

            if new_w > 0 and new_h > 0:
                pil_img = PIL.Image.fromarray(frame).resize((new_w, new_h), PIL.Image.Resampling.LANCZOS)
                img_tk = PIL.ImageTk.PhotoImage(image=pil_img)

                # 绘制到 Canvas 中心
                self.canvas.delete("all")
                dx = (self.canvas_width - new_w) // 2
                dy = (self.canvas_height - new_h) // 2
                self.canvas.create_image(dx, dy, anchor=tk.NW, image=img_tk)
                self.canvas.image = img_tk  # 保持引用防止被GC回收

            # 更新 FPS 和 延时
            self.lbl_fps.config(text=f"采集处理帧率: {data['fps']:.1f} FPS")
            self.lbl_latency.config(text=f"预测调用耗时: {data['latency']:.0f} ms")

            # 更新统计列表
            self.list_objects.delete(0, tk.END)
            counts = Counter(data["objects"])
            for item, count in counts.items():
                self.list_objects.insert(tk.END, f" {item}: {count}")

        # 每隔 15 毫秒轮询一次 (大约对应 60FPS)
        self.window.after(15, self.update_gui_loop)

    def on_closing(self):
        if self.is_running and not messagebox.askokcancel("退出程序", "摄像头正在运行，确定要关闭程序吗？"):
            return
        self.is_running = False
        if self.worker is not None and self.worker.is_alive():
            self.window.after(50, self.on_closing)
            return
        self.window.destroy()

if __name__ == "__main__":
    # 创建主窗口并运行
    root = tk.Tk()
    app = YOLODetectionApp(root)
    root.mainloop()
