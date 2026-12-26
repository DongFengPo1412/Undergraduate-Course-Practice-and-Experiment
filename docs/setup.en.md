# Course archive — Setup

[简体中文](setup.zh-CN.md) · [English](setup.en.md) · [日本語](setup.ja.md) · [Overview](../README.md)

## Select a project

Use the actual course directory. Read IDE/library versions from project configuration; old reports do not establish universal tool compatibility. Boards, licensed simulators, or course data may be required beyond cloning.

## Run and direct outputs

Inspect entry points for sound playback, device access, long training, and writes to the working directory. Use a separate working copy/output location while preserving resource-relative paths. Training and input checks for modulation classification and both SOH workflows ran in separate copies, preserving the archived checkpoints and plots.

Classification checks the six class folders before training. In a working copy of the regression assignment, run `python preprocess_data.py` followed by `python train_regressor.py`. Preprocessing replaces `battery_data.npz` only on success. Training rechecks SHA-256 for all eight workbooks. Regenerate older caches before training.

## Current verification

Two SOH loader tests use synthetic Excel data without network training or historical weights. Historic accuracy, FPGA timing, course hardware, and PLECS dynamics were not revalidated.
