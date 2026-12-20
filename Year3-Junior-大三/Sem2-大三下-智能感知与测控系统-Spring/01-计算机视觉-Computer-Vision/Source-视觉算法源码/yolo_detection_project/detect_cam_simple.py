import cv2
import time
import os
from datetime import datetime
from ultralytics import YOLO

def main():
    # 1. 初始化YOLO26模型 (首次运行会自动下载权重文件 yolo26n.pt)
    print("正在加载 YOLO26 目标检测模型...")
    model_name = "yolo26n.pt"
    try:
        model = YOLO(model_name)
        print(f"成功加载模型: {model_name}")
    except Exception as e:
        print(f"加载模型失败: {e}")
        print("请检查权重路径、网络连接和 Ultralytics 安装。")
        return 1

    # 2. 打开摄像头 (参数0通常表示电脑内置摄像头)
    print("正在启动电脑摄像头...")
    cap = cv2.VideoCapture(0)
    try:
        return detect(model, cap, model_name)
    finally:
        cap.release()
        cv2.destroyAllWindows()


def detect(model, cap, model_name):
    if not cap.isOpened():
        print("错误: 无法打开摄像头。请检查摄像头连接或权限设置。")
        return 1

    print("\n-------------------------------------------")
    print(" 键盘快捷键说明:")
    print("   [q] : 退出检测")
    print("   [s] : 保存当前帧的检测截图")
    print("-------------------------------------------\n")

    # 3. 循环读取并检测摄像头帧
    prev_time = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            print("错误: 无法获取摄像头画面。")
            return 1

        # 实时计算并显示 FPS
        current_time = time.perf_counter()
        fps = 1 / (current_time - prev_time) if current_time > prev_time > 0 else 0
        prev_time = current_time

        # 使用 YOLO26 进行目标检测推理
        # conf=0.25 表示只显示置信度高于 25% 的目标
        # verbose=False 减少控制台输出，使界面更干净
        results = model.predict(source=frame, conf=0.25, verbose=False)

        # 获取标有检测框和类别的画面 (results[0].plot() 会自动绘制漂亮的边界框)
        annotated_frame = results[0].plot()

        # 在画面左上角绘制当前的采集处理 FPS (保留1位小数)
        cv2.putText(
            annotated_frame,
            f"FPS: {fps:.1f}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 255, 0),  # 绿色字体
            2,
            cv2.LINE_AA
        )

        # 在画面左下角绘制当前加载的模型名称
        cv2.putText(
            annotated_frame,
            f"Model: {model_name}",
            (20, annotated_frame.shape[0] - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            1,
            cv2.LINE_AA
        )

        # 显示画面
        cv2.imshow("YOLO26 Camera Detection (Simple)", annotated_frame)

        # 键盘事件监听
        key = cv2.waitKey(1) & 0xFF

        # 按 'q' 键退出
        if key == ord('q'):
            print("退出检测...")
            break

        # 按 's' 键截图
        elif key == ord('s'):
            filename = datetime.now().strftime("yolo_detect_%Y%m%d_%H%M%S_%f.jpg")
            try:
                if not cv2.imwrite(filename, annotated_frame):
                    raise OSError(filename)
            except (cv2.error, OSError) as exc:
                print(f"保存截图失败: {exc}")
            else:
                print(f"成功保存截图: {os.path.abspath(filename)}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
