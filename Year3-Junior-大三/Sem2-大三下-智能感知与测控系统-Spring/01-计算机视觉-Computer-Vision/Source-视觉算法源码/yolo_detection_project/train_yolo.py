"""
YOLO26 自定义数据集训练指南及模板脚本
========================================
一、 数据集目录结构准备
--------------------
请在训练前，将您的图片和标注文件整理成以下标准 YOLO 目录结构：

my_custom_dataset/
├── dataset.yaml                # 数据集配置文件
├── train/
│   ├── images/                 # 训练集图片 (如 0001.jpg, 0002.png...)
│   └── labels/                 # 训练集标注文件 (与图片同名的 .txt 标签文件)
└── val/
    ├── images/                 # 验证集图片
    └── labels/                 # 验证集标注文件 (与图片同名的 .txt 标签文件)

*注：每个标注文件中的内容格式如下（每一行代表一个边界框）：
<类别ID> <中心点X> <中心点Y> <宽度W> <高度H>
类别 ID 为从 0 开始的整数，中心坐标与宽高归一化到 [0, 1]。

二、 配置文件 dataset.yaml 示例内容
-------------------------------
path: /absolute/path/to/my_custom_dataset
train: train/images # 训练集图片相对于 path 的相对路径
val: val/images     # 验证集图片相对于 path 的相对路径

# 类别字典定义
names:
  0: hand
  1: cup
"""

import os
from pathlib import Path

def main():
    # 1. 定义数据集配置文件路径 (请将这里的路径修改为您实际标注好的 YAML 文件路径)
    dataset_yaml_path = "my_custom_dataset/dataset.yaml"

    # 检查 YAML 文件是否存在 (演示目的，若不存在则打印提示)
    if not os.path.exists(dataset_yaml_path):
        print(f"提示: 未检测到数据集配置文件 '{dataset_yaml_path}'。")
        os.makedirs("my_custom_dataset", exist_ok=True)
        with open(dataset_yaml_path, "w", encoding="utf-8") as f:
            f.write(
                "# 课程设计示例数据集配置\n"
                f"path: {Path('my_custom_dataset').resolve().as_posix()}\n"
                "train: train/images\n"
                "val: val/images\n\n"
                "names:\n"
                "  0: hand\n"
                "  1: cup\n"
            )
        print(f"示例配置文件已生成在: {os.path.abspath(dataset_yaml_path)}\n")
        print("请准备带标注的训练集和验证集，核对配置中的路径和类别后再运行。")
        return 0

    try:
        from ultralytics import YOLO

        print("正在加载 YOLO26 预训练权重以准备训练...")
        model = YOLO("yolo26n.pt")
        model.train(
            data=dataset_yaml_path,
            epochs=50,          # 推荐训练轮数
            imgsz=640,          # 图像缩放大小
            batch=8,            # 批次大小
            device="cpu",       # 默认使用 CPU 进行演示，如果有英伟达显卡可以改为 device=0
            workers=2,          # 线程数
            project="runs/detect", # 结果保存的主目录
            name="custom_yolo26_train" # 本次训练结果子文件夹名称
        )
        print("\n========================================")
        print("训练执行完毕！")
        print(f"训练输出目录: {model.trainer.save_dir}")

        # 4. 在验证集上评估模型表现 (mAP 精度)
        print("正在进行模型验证评估...")
        metrics = model.val()
        print(f"验证集评估 mAP50-95: {metrics.box.map:.4f}")

        # 5. 将训练好的模型导出为 ONNX 格式 (方便在其他平台或硬件部署推理)
        print("正在将模型导出为 ONNX 格式...")
        onnx_path = model.export(format="onnx")
        print(f"模型导出成功，路径为: {onnx_path}")

    except Exception as exc:
        print(f"训练、验证或导出失败: {exc}")
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
