# Course archive — Technical notes

[简体中文](technical-notes.zh-CN.md) · [English](technical-notes.en.md) · [日本語](technical-notes.ja.md) · [Overview](../README.md)

## Versions, provenance, and rights

Original course files do not automatically constitute a completed system. Duplicate and later reorganized versions may coexist. Repairs in standalone projects in 2026 are not automatically backported here or proof of historical deployment.

## Maintenance scope

Signatures and paths identify 296 .vs indexes, precompiled headers, logs, COFF objects, debug databases, and incremental-link artifacts. Only index entries were removed; local bytes were checked with SHA-256. Simulation models, HDL, build configuration, reports, weights, images, and demos remain. The reorganized SOH entry point used undefined current_dir; that defect is repaired. Original train_regressor.py remains a separate historical version.

## Formula reference and remaining limitations

Panorama code calls OpenCV Stitcher rather than independently implementing every SIFT/ORB or camera optimizer. Incremental PID does not inherently prevent windup. Historic ML curves and numbers are not current reproduction results. The archived [untitled.m](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/04-%E6%A8%A1%E5%BC%8F%E8%AF%86%E5%88%AB-Pattern-Recognition/Docs-%E5%A4%A7%E4%BD%9C%E4%B8%9A3%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99-to-student/matlab/untitled.m) visualizes linear and RBF SVMs on synthetic samples. Face classification uses a separate script and requires compatible LIBSVM MATLAB binaries and data.

[Reference formulas](reference-formulas.en.md)
