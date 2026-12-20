# Course archive — Technical notes

[简体中文](technical-notes.zh-CN.md) · [English](technical-notes.en.md) · [日本語](technical-notes.ja.md) · [Overview](../README.md)

## Versions, provenance, and rights

Original course files do not automatically constitute a completed system. Duplicate and later reorganized versions may coexist. Repairs in standalone projects in 2026 are not automatically backported here or proof of historical deployment.

## Maintenance scope

Signatures and paths identify 296 .vs indexes, precompiled headers, logs, COFF objects, debug databases, and incremental-link artifacts. Only index entries were removed; local bytes were checked with SHA-256. Simulation models, HDL, build configuration, reports, weights, images, and demos remain. The reorganized SOH entry point used undefined current_dir; that defect is repaired. Original train_regressor.py remains a separate historical version.

- **Camera model.** [camera_undistort.py](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/01-%E8%AE%A1%E7%AE%97%E6%9C%BA%E8%A7%86%E8%A7%89-Computer-Vision/Source-%E8%A7%86%E8%A7%89%E7%AE%97%E6%B3%95%E6%BA%90%E7%A0%81/camera_undistort.py) maps each distorted output pixel back to its ideal coordinate with `undistortPoints`, then samples the image with `remap`. On the 600 × 600 grid (k₁ = −0.25, k₂ = 0.05), correction reduces mean absolute pixel error from 70.54 to 2.62 over 356,973 valid pixels before JPEG encoding.
- **Modulation classification.** [train_classifier.py](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/03-%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0-Machine-Learning/Project1-%E8%B0%83%E5%88%B6%E4%BF%A1%E5%8F%B7%E5%88%86%E7%B1%BB-Modulation-Classification/src/train_classifier.py) and [predict_classifier.py](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/03-%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0-Machine-Learning/Project1-%E8%B0%83%E5%88%B6%E4%BF%A1%E5%8F%B7%E5%88%86%E7%B1%BB-Modulation-Classification/src/predict_classifier.py) use `modulation_model.pth` next to the scripts and print the checkpoint SHA-256.
- **USART1 echo.** [main.c](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem2-%E5%A4%A7%E4%BA%8C%E4%B8%8B-%E6%8E%A7%E5%88%B6%E7%90%86%E8%AE%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%A1%AC%E4%BB%B6-Spring/02-%E5%BE%AE%E6%9C%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%B3%BB%E7%BB%9F-Micro-Embedded-Systems/5DMAreceive-%E4%B8%B2%E5%8F%A3DMA%E6%8E%A5%E6%94%B6/Core/Src/main.c) keeps the active DMA transmit buffer intact until completion. One additional frame of up to 50 bytes can wait. Excess frames increment `droppedEchoes`. The archived ELF predates this change. Rebuild with the STM32F746 project and HAL headers.

[Python checks](../tests/test_course_examples.py) cover the camera round trip and checkpoint paths. [DMA checks](../tests/test_dma_echo.py) exercise the actual callbacks with a simulated HAL using Clang, WebAssembly and Node.js.

## Formula reference and remaining limitations

Panorama code calls OpenCV Stitcher rather than independently implementing every SIFT/ORB or camera optimizer. Incremental PID does not inherently prevent windup. Historic ML curves and numbers are not current reproduction results. The archived [untitled.m](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/04-%E6%A8%A1%E5%BC%8F%E8%AF%86%E5%88%AB-Pattern-Recognition/Docs-%E5%A4%A7%E4%BD%9C%E4%B8%9A3%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99-to-student/matlab/untitled.m) visualizes linear and RBF SVMs on synthetic samples. Face classification uses a separate script and requires compatible LIBSVM MATLAB binaries and data.

[Reference formulas](reference-formulas.en.md)
