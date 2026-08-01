# spaceflight-communication

航天智能通信研究项目——**当前聚焦 LEO 卫星通信信道与物理层仿真**，以 Python（`sim/`）+ MATLAB（`matlab/`）双语言验证，
深度学习/强化学习在仿真地基成熟后切入（信道估计、资源分配）。

参考教材：代健美《航天智能通信原理与应用》

## 快速开始（第一个实验）

```powershell
# 1. 安装最小依赖（numpy/scipy/matplotlib/pyyaml/pytest）
pip install -r requirements.txt

# 2. 跑第一个实验：LEO 下行链路（轨道几何 → 链路预算 → BPSK BER）
python projects/01_leo_downlink/run.py

# 3. 回归测试
python -m pytest tests/ -v
```

实验输出（图 + summary.json）写入 `projects/01_leo_downlink/results/`。

## 项目定位

- **做什么**：LEO 下行链路全链条仿真——轨道几何（距离/仰角/多普勒）→ 链路预算 → 信道模型 → 调制解调 → BER/SNR 指标。
- **不做什么**（当前阶段）：星座优化、光通信、DTN、物理层安全、5G NTN 协议细节——保留目录，不进当前路线图。
- **AI 引入条件**：先有可复用的信道/物理层仿真库，再做 DL/RL 应用，不提前铺开。

研究路线与阶段目标见 [docs/roadmap.md](docs/roadmap.md)。

## 目录速览

| 目录 | 角色 |
|------|------|
| `sim/` | Python 可复用仿真库（被 import） |
| `matlab/` | MATLAB 算法原型（与 sim/ 同名 12 域） |
| `projects/` | 自包含实验（编号目录，每个可独立复现） |
| `scripts/` | 可执行入口脚本 |
| `notebooks/` | Jupyter 探索分析 |
| `tests/` | 回归测试（镜像 sim/ 结构） |
| `configs/` | 共享 YAML 配置 Schema |
| `docs/` | 路线图、设计笔记、公式推导 |

完整约定见 [AGENTS.md](AGENTS.md)。
