# YOLO 摄像头目标检测

在本目录运行 `python -m pip install -r requirements.txt`。两个检测入口都需要桌面显示、可用的 0 号摄像头和支持 YOLO26 的 Ultralytics。默认权重为 `yolo26n.pt`，本地没有权重时可能需要联网下载。模型和训练数据需另行准备。

| 入口 | 操作 |
|---|---|
| [OpenCV 窗口](detect_cam_simple.py) | 运行 `python detect_cam_simple.py`，按 `s` 保存标注图，按 `q` 退出。 |
| [Tkinter 界面](detect_cam_gui.py) | 安装带 Tk 支持的 Python，运行 `python detect_cam_gui.py`。启动摄像头后可调整置信度、切换模型、查看当前帧的分类计数和保存截图。 |

切换模型时只应用最后一次选择的加载结果。加载失败时保留原模型。切换成功后丢弃旧模型迟到的预测结果和异常，当前模型的预测错误或相机故障仍会结束采集。Tkinter 每次刷新最多取两帧，只绘制其中最新的有效帧，然后将控制权交还给事件循环。界面只保存当前相机会话和已加载模型的结果。停止相机或成功切换模型会取消尚未处理的旧截图请求。两个入口均在写入成功后显示截图路径。FPS 按采集处理循环的间隔计算，界面另显示一次完整 `predict` 调用的耗时。这两项指标不能用于推算界面实际刷新率或单独的网络前向耗时。

## 自定义数据训练模板

运行 `python train_yolo.py`。缺少 `my_custom_dataset/dataset.yaml` 时，脚本只生成配置样例并退出。按[脚本说明](train_yolo.py)准备训练集和验证集的图片与 YOLO 格式标签，核对配置中的数据路径与类别，再运行同一命令。默认用 CPU 微调 50 轮，随后执行验证和 ONNX 导出，导出需要相应的 ONNX 依赖。任一阶段失败时进程返回非零退出码。

## 离线回归

在含 Tkinter 和 Pillow 的环境中运行 `python -B -m unittest -v test_detection`。[测试](test_detection.py)使用相机和模型替身，覆盖连续供帧时的刷新行为、模型加载顺序、相机收尾、切换模型时的迟到异常和截图归属、截图失败及训练模板行为。
