# Course archive — Setup

[简体中文](setup.zh-CN.md) · [English](setup.en.md) · [日本語](setup.ja.md) · [Overview](../README.md)

## Select a project

Use the actual course directory. Read IDE/library versions from project configuration; old reports do not establish universal tool compatibility. Boards, licensed simulators, or course data may be required beyond cloning.

- 02, 06 · [Visual Studio solutions](../Year1-Freshman-%E5%A4%A7%E4%B8%80/Sem2-%E5%A4%A7%E4%B8%80%E4%B8%8B-%E5%B7%A5%E7%A8%8B%E7%BC%96%E7%A8%8B%E4%B8%8E%E6%A8%A1%E6%8B%9F%E7%94%B5%E8%B7%AF-Spring/02-C%E8%AF%AD%E8%A8%80%E7%A8%8B%E5%BA%8F%E8%AE%BE%E8%AE%A1-C-Programming-Labs/README.md). Use the v143 tools and Windows SDK. Keep adjacent source directories together and select one entry point at a time.
- 03, 16 · [FPGA calculator](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem1-%E5%A4%A7%E4%BA%8C%E4%B8%8A-%E7%94%B5%E5%AD%90%E7%94%B5%E8%B7%AF%E4%B8%8E%E7%B3%BB%E7%BB%9F%E5%9F%BA%E7%A1%80-Fall/01-%E6%95%B0%E5%AD%97%E7%94%B5%E5%AD%90%E6%8A%80%E6%9C%AF%E4%B8%8EFPGA-Digital-Electronics-and-FPGA/Simple_Calculator_FPGA-%E7%AE%80%E6%98%93%E8%AE%A1%E7%AE%97%E5%99%A8/README.md) and [data acquisition](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/02-%E6%95%B0%E6%8D%AE%E9%87%87%E9%9B%86%E4%B8%8E%E5%A4%84%E7%90%86-Data-Acquisition-and-Processing/Source-%E9%87%87%E9%9B%86%E4%B8%AD%E6%96%AD%E5%B7%A5%E7%A8%8B-epr2/adda_test_5_stu/adda_test_5/adda_test_5.xpr). Use a short checkout path, open the relevant `.xpr` in Vivado and regenerate vendor IP as needed. The student acquisition project shares the instructor’s ADC FIFO and ILA configurations. The floating-point calculator and the 74HC595 serial display are partial experiments.
- 04 · [DTMF exercise](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem1-%E5%A4%A7%E4%BA%8C%E4%B8%8A-%E7%94%B5%E5%AD%90%E7%94%B5%E8%B7%AF%E4%B8%8E%E7%B3%BB%E7%BB%9F%E5%9F%BA%E7%A1%80-Fall/02-%E4%BF%A1%E5%8F%B7%E4%B8%8E%E7%B3%BB%E7%BB%9F-Signals-and-Systems/README.md). Each tone has 1,001 samples at 8 kHz. The script selects bins within 10 magnitude units of each peak in a 2,048-point FFT, matches them against its own templates and plays the synthesized sequence.
- 08 · [STM32F746 labs](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem2-%E5%A4%A7%E4%BA%8C%E4%B8%8B-%E6%8E%A7%E5%88%B6%E7%90%86%E8%AE%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%A1%AC%E4%BB%B6-Spring/02-%E5%BE%AE%E6%9C%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%B3%BB%E7%BB%9F-Micro-Embedded-Systems/README.md). From the course directory run `python export_f746.py <new-directory>` with Python 3.9 or later. Choose a new directory outside the repository, then import each project into STM32CubeIDE.
- 13 · [DC motor models](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem1-%E5%A4%A7%E4%B8%89%E4%B8%8A-%E5%85%88%E8%BF%9B%E6%8E%A7%E5%88%B6%E4%B8%8E%E9%A9%B1%E5%8A%A8%E7%BD%91%E7%BB%9C-Fall/03-%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E4%B8%8E%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6-Motor-Drives-and-Motion-Control/README.md). Both copies require Specialized Power Systems. Start with the R2023b copy, which uses a load factor of 20.46. The R2016a wiring exercise has open ports, including the motor input. To apply the same setting in the R2016a copy, run `TeN = 20.46;` in MATLAB first. The zero-filled file is retained only as an archive record.

## Run and direct outputs

Inspect entry points for sound playback, device access, long training, and writes to the working directory. Use a separate working copy/output location while preserving resource-relative paths. Training and input checks for modulation classification and both SOH workflows ran in separate copies, preserving the archived checkpoints and plots.

Classification checks the six class folders before training. In a working copy of the regression assignment, run `python preprocess_data.py` followed by `python train_regressor.py`. Preprocessing replaces `battery_data.npz` only on success. Training rechecks SHA-256 for all eight workbooks. Regenerate older caches before training.

New SOH checkpoints store scaling values as lists. Each script reloads the staged file with `weights_only=True` and checks a prediction on one test sample. The historical Project2 checkpoint retains its NumPy format. When R² is undefined, the regression assignment records `r2_score: null` and `r2_reason` in `regression_metrics.json`.

## Current verification

Three SOH loader tests use synthetic workbooks. Other regressions cover single and constant targets, checkpoint reloads, invalid weights and non-finite classifier outputs. Historical metrics remain as reported.
