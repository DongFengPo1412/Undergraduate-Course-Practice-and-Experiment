# Course archive — Setup

[简体中文](setup.zh-CN.md) · [English](setup.en.md) · [日本語](setup.ja.md) · [Overview](../README_ZH.md)

## 选择工程

按课程索引进入实际目录。IDE/库版本以工程配置为准，不以旧报告推断所有工具版本都兼容。需要实体板、授权仿真器或课程数据的内容不能仅靠克隆运行。

- 02、06 · [Visual Studio 工程](../Year1-Freshman-%E5%A4%A7%E4%B8%80/Sem2-%E5%A4%A7%E4%B8%80%E4%B8%8B-%E5%B7%A5%E7%A8%8B%E7%BC%96%E7%A8%8B%E4%B8%8E%E6%A8%A1%E6%8B%9F%E7%94%B5%E8%B7%AF-Spring/02-C%E8%AF%AD%E8%A8%80%E7%A8%8B%E5%BA%8F%E8%AE%BE%E8%AE%A1-C-Programming-Labs/README.md)。使用 v143 工具集和 Windows SDK，保留相邻源码目录。同一实验有多个入口时，每次只编译一个。
- 03、16 · [FPGA 计算器](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem1-%E5%A4%A7%E4%BA%8C%E4%B8%8A-%E7%94%B5%E5%AD%90%E7%94%B5%E8%B7%AF%E4%B8%8E%E7%B3%BB%E7%BB%9F%E5%9F%BA%E7%A1%80-Fall/01-%E6%95%B0%E5%AD%97%E7%94%B5%E5%AD%90%E6%8A%80%E6%9C%AF%E4%B8%8EFPGA-Digital-Electronics-and-FPGA/Simple_Calculator_FPGA-%E7%AE%80%E6%98%93%E8%AE%A1%E7%AE%97%E5%99%A8/README.md)和[数据采集工程](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem2-%E5%A4%A7%E4%B8%89%E4%B8%8B-%E6%99%BA%E8%83%BD%E6%84%9F%E7%9F%A5%E4%B8%8E%E6%B5%8B%E6%8E%A7%E7%B3%BB%E7%BB%9F-Spring/02-%E6%95%B0%E6%8D%AE%E9%87%87%E9%9B%86%E4%B8%8E%E5%A4%84%E7%90%86-Data-Acquisition-and-Processing/Source-%E9%87%87%E9%9B%86%E4%B8%AD%E6%96%AD%E5%B7%A5%E7%A8%8B-epr2/adda_test_5_stu/adda_test_5/adda_test_5.xpr)。建议将仓库放在短路径下。用 Vivado 打开对应的 `.xpr`，按需重新生成厂商 IP。采集实验的学生工程复用教师工程的 ADC FIFO 和 ILA 配置。浮点计算器与 74HC595 串行显示保留为实验片段。
- 04 · [DTMF 示例](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem1-%E5%A4%A7%E4%BA%8C%E4%B8%8A-%E7%94%B5%E5%AD%90%E7%94%B5%E8%B7%AF%E4%B8%8E%E7%B3%BB%E7%BB%9F%E5%9F%BA%E7%A1%80-Fall/02-%E4%BF%A1%E5%8F%B7%E4%B8%8E%E7%B3%BB%E7%BB%9F-Signals-and-Systems/README.md)。采样率 8 kHz，每段 1,001 个样本。2,048 点 FFT 按幅值差小于 10 选取峰值附近的索引，再与自生成模板匹配。脚本末尾会播放合成音。
- 08 · [STM32F746 实验](../Year2-Sophomore-%E5%A4%A7%E4%BA%8C/Sem2-%E5%A4%A7%E4%BA%8C%E4%B8%8B-%E6%8E%A7%E5%88%B6%E7%90%86%E8%AE%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%A1%AC%E4%BB%B6-Spring/02-%E5%BE%AE%E6%9C%BA%E4%B8%8E%E5%B5%8C%E5%85%A5%E5%BC%8F%E7%B3%BB%E7%BB%9F-Micro-Embedded-Systems/README.md)。进入课程目录，用 Python 3.9 或更高版本执行 `python export_f746.py <新目录>`。目标目录须位于仓库外且尚不存在，随后用 STM32CubeIDE 导入各工程。
- 13 · [直流电机模型](../Year3-Junior-%E5%A4%A7%E4%B8%89/Sem1-%E5%A4%A7%E4%B8%89%E4%B8%8A-%E5%85%88%E8%BF%9B%E6%8E%A7%E5%88%B6%E4%B8%8E%E9%A9%B1%E5%8A%A8%E7%BD%91%E7%BB%9C-Fall/03-%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E4%B8%8E%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6-Motor-Drives-and-Motion-Control/README.md)。两份独立模型均需 Specialized Power Systems。优先使用 R2023b 版，负载系数为 20.46。R2016a 版是接线练习，电机等模块存在未接端口。要在 R2016a 版采用相同设置，先在 MATLAB 中执行 `TeN = 20.46;`。全零的旧副本仅作存档。

## 运行与输出

先阅读入口，确认脚本是否播放声音、打开设备、长时间训练或向当前目录写结果。运行前指定独立工作副本/输出位置；保留依赖资源相对路径。调制分类和两套 SOH 流程在独立副本中完成了训练与读取检查，保留了归档权重和图表。

分类训练前核对六类目录。回归作业请在工作副本中依次运行 `python preprocess_data.py` 和 `python train_regressor.py`。预处理成功后才替换 `battery_data.npz`。训练前会重新计算八份工作簿的 SHA-256，旧版缓存应先重新生成。

新训练的 SOH 模型将缩放参数保存为列表。脚本以 `weights_only=True` 回读暂存的权重，并用一条测试样本检查预测。仓内 Project2 历史模型保留原有 NumPy 格式。若 R² 无定义，回归作业在 `regression_metrics.json` 中写入 `r2_score: null` 和 `r2_reason`。

## 本轮验证

三项 SOH 加载测试使用合成工作簿。另有回归用例检查单样本与恒定目标、模型回读、无效权重和异常分类输出。历史实验指标仍按原报告保留。
