# 实验模板说明

## 目录结构

```
01_your_experiment/
├── config.yaml     # 实验参数（YAML 格式，Python 和 MATLAB 共享）
├── run.py          # Python 入口
├── run.m           # MATLAB 入口
├── results/        # 输出图表、数据文件（不进 Git）
└── README.md       # 本文件 — 实验说明
```

## 使用方式

1. 修改 `config.yaml` 中的参数
2. 根据主力语言选择运行 `run.py` 或 `run.m`
3. 结果写入 `results/`
4. 写完实验后，更新本 README 的实验说明
