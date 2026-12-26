# Course archive — Setup

[简体中文](setup.zh-CN.md) · [English](setup.en.md) · [日本語](setup.ja.md) · [Overview](../README_ZH.md)

## 选择工程

按课程索引进入实际目录。IDE/库版本以工程配置为准，不以旧报告推断所有工具版本都兼容。需要实体板、授权仿真器或课程数据的内容不能仅靠克隆运行。

## 运行与输出

先阅读入口，确认脚本是否播放声音、打开设备、长时间训练或向当前目录写结果。运行前指定独立工作副本/输出位置；保留依赖资源相对路径。调制分类和两套 SOH 流程在独立副本中完成了训练与读取检查，保留了归档权重和图表。

分类训练前核对六类目录。回归作业请在工作副本中依次运行 `python preprocess_data.py` 和 `python train_regressor.py`。预处理成功后才替换 `battery_data.npz`。训练前会重新计算八份工作簿的 SHA-256，旧版缓存应先重新生成。

新训练的 SOH 模型将缩放参数保存为列表。脚本以 `weights_only=True` 回读暂存的权重，并用一条测试样本检查预测。仓内 Project2 历史模型保留原有 NumPy 格式。若 R² 无定义，回归作业在 `regression_metrics.json` 中写入 `r2_score: null` 和 `r2_reason`。

## 本轮验证

三项 SOH 加载测试使用合成工作簿。另有回归用例检查单样本与恒定目标、模型回读、无效权重和异常分类输出。历史实验指标仍按原报告保留。
