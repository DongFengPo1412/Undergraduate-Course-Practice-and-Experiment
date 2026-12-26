# Course archive — Setup

[简体中文](setup.zh-CN.md) · [English](setup.en.md) · [日本語](setup.ja.md) · [Overview](../README.md)

## Select a project

Use the actual course directory. Read IDE/library versions from project configuration; old reports do not establish universal tool compatibility. Boards, licensed simulators, or course data may be required beyond cloning.

## Run and direct outputs

Inspect entry points for sound playback, device access, long training, and writes to the working directory. Use a separate working copy/output location while preserving resource-relative paths. Training and input checks for modulation classification and both SOH workflows ran in separate copies, preserving the archived checkpoints and plots.

Classification checks the six class folders before training. In a working copy of the regression assignment, run `python preprocess_data.py` followed by `python train_regressor.py`. Preprocessing replaces `battery_data.npz` only on success. Training rechecks SHA-256 for all eight workbooks. Regenerate older caches before training.

New SOH checkpoints store scaling values as lists. Each script reloads the staged file with `weights_only=True` and checks a prediction on one test sample. The historical Project2 checkpoint retains its NumPy format. When R² is undefined, the regression assignment records `r2_score: null` and `r2_reason` in `regression_metrics.json`.

## Current verification

Three SOH loader tests use synthetic workbooks. Other regressions cover single and constant targets, checkpoint reloads, invalid weights and non-finite classifier outputs. Historical metrics remain as reported.
