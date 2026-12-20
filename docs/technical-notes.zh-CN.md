# Course archive — Technical notes

[简体中文](technical-notes.zh-CN.md) · [English](technical-notes.en.md) · [日本語](technical-notes.ja.md) · [Overview](../README_ZH.md)

## 版本、来源与权利

原始课程文件不自动等于最终完成系统；同名副本和后补整理目录可能并存。独立项目的 2026 年修复不自动回写课程归档，也不证明历史演示使用过修复版。

## 明确的维护范围

296 个文件按签名与路径确认属于 .vs 索引、预编译头、日志、COFF 对象、调试数据库和增量链接产物；仅从索引移除，本地实物逐个 SHA-256 核对。仿真模型、HDL、编译配置、报告、权重、图片和演示文件保留。SOH 整理版曾在入口使用未定义的 current_dir，本轮修正；原始 train_regressor.py 作为另一历史版本保留。

- **相机模型。** [camera_undistort.py](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/01-%E8%AE%A1%E7%AE%97%E6%9C%BA%E8%A7%86%E8%A7%89-Computer-Vision/Source-%E8%A7%86%E8%A7%89%E7%AE%97%E6%B3%95%E6%BA%90%E7%A0%81/camera_undistort.py) 用 `undistortPoints` 将畸变输出像素映射回理想坐标，再用 `remap` 采样。在 600 × 600 棋盘格上取 k₁ = −0.25、k₂ = 0.05，JPEG 编码前的 356,973 个有效像素上，校正使平均绝对像素误差从 70.54 降至 2.62。
- **调制分类。** [train_classifier.py](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/03-%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0-Machine-Learning/Project1-%E8%B0%83%E5%88%B6%E4%BF%A1%E5%8F%B7%E5%88%86%E7%B1%BB-Modulation-Classification/src/train_classifier.py) 和 [predict_classifier.py](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/03-%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0-Machine-Learning/Project1-%E8%B0%83%E5%88%B6%E4%BF%A1%E5%8F%B7%E5%88%86%E7%B1%BB-Modulation-Classification/src/predict_classifier.py) 均使用脚本同目录的 `modulation_model.pth`，并输出权重文件的 SHA-256。
- **USART1 回显。** [main.c](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem2-%E5%A4%A7%E4%BA%8C%E4%B8%8B-%E6%8E%A7%E5%88%B6%E7%90%86%E8%AE%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%A1%AC%E4%BB%B6-Spring/02-%E5%BE%AE%E6%9C%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%B3%BB%E7%BB%9F-Micro-Embedded-Systems/5DMAreceive-%E4%B8%B2%E5%8F%A3DMA%E6%8E%A5%E6%94%B6/Core/Src/main.c) 在 DMA 发送完成前保留当前发送缓冲区，另可暂存一帧，单帧最多 50 字节。队列满时丢弃新帧并累计 `droppedEchoes`。归档 ELF 来自修订前的版本，使用新逻辑需配合 STM32F746 工程及 HAL 头文件重编译。

[Python 测试](../tests/test_course_examples.py)检查相机往返变换与权重路径。[DMA 测试](../tests/test_dma_echo.py)通过 Clang、WebAssembly 和 Node.js 在模拟 HAL 上运行实际回调。

## 数学参考与剩余限制

课程图像拼接调用 OpenCV Stitcher，并非全部自行实现 SIFT/ORB 或相机优化；增量 PID 不天然抗积分饱和。机器学习历史曲线和数值不作为本轮复现结果。[untitled.m](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/04-%E6%A8%A1%E5%BC%8F%E8%AF%86%E5%88%AB-Pattern-Recognition/Docs-%E5%A4%A7%E4%BD%9C%E4%B8%9A3%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99-to-student/matlab/untitled.m) 使用合成样本绘制线性核和 RBF 核 SVM 的决策边界。人脸分类使用独立脚本，需配套数据和兼容的 LIBSVM MATLAB 二进制文件。

[Reference formulas](reference-formulas.zh-CN.md)
