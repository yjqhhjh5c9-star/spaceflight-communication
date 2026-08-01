# 航天智能通信研究项目 — AGENTS.md

## 项目概述

研究方向：航天智能通信。**当前阶段聚焦 LEO 卫星通信信道与物理层**的仿真验证（Python + MATLAB），
以「轨道几何 → 链路预算 → 信道模型 → 调制解调 → 性能指标」为主线；深度学习/强化学习是**后续切入手段**
（信道估计、资源分配等），在仿真地基成熟后再引入，不提前铺开。

工作空间涵盖：标准追踪、文献管理、仿真验证（Python + MATLAB）、实验管理、论文写作、教学课件。

参考教材：代健美《航天智能通信原理与应用》

## 研究定位与边界（重要）

- **做什么**：LEO 下行链路全链条仿真——轨道几何（距离/仰角/多普勒）→ 链路预算 → 信道模型 → 调制解调 → BER/SNR 指标。
- **不做什么**（当前阶段）：星座优化、光通信 PAT、DTN 协议栈、物理层安全、5G NTN 协议细节。目录保留，
  但不进入当前路线图，避免战线过长。
- **AI 引入条件**：先有可复用的信道/物理层仿真库（路线图 P1 完成），再做 DL 信道估计、DRL 资源分配（P3），
  不提前铺开 ai_models 的全部场景。
- **新课题准入**：每个新增课题必须能回答——对应教材哪一章？复用哪个 `sim/` 模块？第一个可运行实验是什么？
  答不上来就推迟，不立新方向。

## 目录结构总览

```
spaceflight-communication/
├── papers/                 # 论文写作
├── literature/             # 文献管理
├── standards/              # 协议标准文档
├── notebooks/              # Jupyter 探索性分析
├── sim/                    # Python 仿真库（可复用的 import 代码）
├── matlab/                 # MATLAB 独立算法验证（与 sim/ 镜像）
├── ai_models/              # 智能算法模型（按应用场景细分）
├── data/                   # 数据存储
├── experiments/            # 实验管理（配置、日志、结果）
├── scripts/                # 可执行入口脚本（import 自 sim/）
├── projects/               # 自包含实验目录（编号，每个独立可复现）
├── configs/                # 共享配置 Schema（Python + MATLAB 通用）
├── tests/                  # 回归测试（镜像 sim/ 结构）
├── docs/                   # 研究文档
├── tools/                  # 辅助脚本
├── teaching/               # 教学课件/作业
├── Makefile                # 多语言流水线编排
├── requirements.txt        # Python 依赖
├── environment.yml         # Conda 环境定义
├── AGENTS.md               # 本文件
└── .gitignore
```

## 统一的 12 个研究域

以下研究域命名在 `sim/`、`matlab/`、`notebooks/`、`scripts/`、`tests/` 中保持一致：

| # | 目录名 | 研究内容 |
|---|--------|---------|
| 1 | `channel/` | 信道建模：多径衰落、多普勒、大气衰减（ITU-R P.618）、降雨衰减 |
| 2 | `physical_layer/` | 物理层：调制解调（QPSK/APSK）、编译码（LDPC/Turbo/Polar）、同步 |
| 3 | `mac/` | MAC 层：多址接入（MF-TDMA/DAMA/ALOHA）、资源调度、NOMA |
| 4 | `network/` | 网络层：IP over Satellite、移动性管理、星上交换 |
| 5 | `system/` | 系统级：端到端仿真、覆盖分析、容量评估 |
| 6 | `dtn/` | DTN：CCSDS Bundle Protocol (BPv7)、LTP、CGR 路由 |
| 7 | `transport/` | 传输层：TCP PEP、QUIC-in-space、性能增强代理 |
| 8 | `link_budget/` | 链路预算：EIRP、G/T、自由空间损耗、链路可用度 |
| 9 | `constellation/` | 星座设计：Walker Delta、星间链路(ISL)规划、覆盖优化 |
| 10 | `optical/` | 光通信：自由空间光(FSO)、激光 ISL、捕获跟踪瞄准(PAT) |
| 11 | `phy_security/` | 物理层安全：抗干扰、低截获(LPD/LPI)、物理层认证 |
| 12 | `utils/` | 通用工具：坐标变换、单位换算、星座计算、时间系统 |

## 各目录详细约定

### papers/ — 论文写作

| 子目录 | 用途 |
|--------|------|
| `drafts/` | 各篇论文草稿，一篇一个子目录，内含 LaTeX 源码 |
| `figures/` | 论文图表（PDF 矢量图优先，.tikz 源文件一并保留） |
| `templates/` | LaTeX/Word 模板 |
| `submissions/` | 投递版本快照（按 `{期刊}_{日期}` 命名） |

### literature/ — 文献管理

| 子目录 | 用途 |
|--------|------|
| `pdfs/` | 论文/教材 PDF，以 `作者_年份_标题简写.pdf` 命名，按主题分子目录。**大文件不进 Git**（规则见 .gitignore），需要时另建索引 |
| `notes/` | 阅读笔记 `{引用key}.md`，统一模板：**问题 / 方法 / 结论 / 我的思考** |
| `bib/` | BibTeX 引用库，主文件 `main.bib` |

### standards/ — 协议标准

| 子目录 | 覆盖内容 |
|--------|----------|
| `ccsds/` | CCSDS 蓝皮书/绿皮书/橙皮书 |
| `dvb/` | DVB-S2/S2X/RCS2 |
| `3gpp/` | 5G NTN (TR 38.811, TR 38.821) |

标准文档 PDF 不进 Git（大文件、版权），见各子目录 `index.md` 索引。

### notebooks/ — 探索性分析

按 12 个研究域分目录。命名规则：`{YYYYMMDD}_{主题}.ipynb`

每个 notebook 第一个 cell 必须包含：**标题 / 日期 / 目的 / 依赖**。

### sim/ — Python 仿真库

**这是可复用库代码**（被 import），不是可执行脚本。

- 按 12 个研究域分
- 新增研究方向直接加子目录，不修改现有结构
- 每个子目录内按具体课题建下级，如 `sim/physical_layer/modulation/`
- 可混放 .m 脚本（通过 `matlab.engine` 调用或单独运行）

### matlab/ — MATLAB 独立算法验证

**与 sim/ 采用完全相同的 12 域命名体系**，方便跨语言对照。

纯 .m 脚本与函数，利用 MATLAB 工具链做快速原型验证：
- Communications Toolbox、DSP System Toolbox
- Phased Array System Toolbox、Antenna Toolbox
- Satellite Communications Toolbox

**注意事项：**
- MATLAB 中的 AI 原型验证代码（Deep Learning Toolbox / Reinforcement Learning Toolbox）放在对应**领域子目录**下，如 `matlab/physical_layer/channel_estimation_dl/`
- 不要使用 `dl/`、`rl/` 等通用目录名——AI 场景代码归属于 `ai_models/`，MATLAB 只负责算法快速原型

### ai_models/ — 智能算法模型

按**应用场景**细分：

| 子目录 | 应用场景 | 典型方法 |
|--------|----------|----------|
| `channel_est/` | 信道估计 | DL-based CSI estimation |
| `signal_detection/` | 信号检测 | DL-based MIMO detection, GNN |
| `mod_recognition/` | 调制识别 | AMC (Automatic Modulation Classification) |
| `resource_alloc/` | 资源分配 | DRL for beam-hopping, power allocation |
| `beam_mgmt/` | 波束管理 | RL-based beam tracking, prediction |
| `trained/` | 训练权重 | 按 `{模块名}_{场景}_{日期}.pt` 命名 |

### data/ — 数据存储

| 子目录 | 用途 | 进 Git |
|--------|------|--------|
| `raw/` | 原始数据（STK 导出、实测数据） | ❌ |
| `processed/` | 预处理后数据 | 按需 |
| `synthetic/` | 仿真生成的合成数据 | 按需 |

### experiments/ — 实验管理

三段式命名关联：

1. `configs/{实验名}.yaml` — 实验配置（按 configs/SCHEMA.md 格式）
2. `logs/{实验名}_{日期}.log` — 运行日志
3. `results/{实验名}/` — 结果（图表、指标）+ `README.md` 复现说明

### scripts/ — 可执行入口

**这是可执行脚本**，import 自 `sim/`。与 `sim/` 分离的原因：
- `scripts/` = 你运行的东西（run_*.py）
- `sim/` = 你 import 的东西（库代码）

同样按 12 个研究域分目录。根级 `test.py` 保留不动（快速冒烟测试）。

### projects/ — 自包含实验

每个实验一个编号目录，自包含 config + 代码 + 结果：

```
projects/
├── _template/           # 新实验模板（复制此目录）
│   ├── config.yaml
│   ├── run.py
│   ├── run.m
│   ├── results/
│   └── README.md
├── 01_leo_downlink/     # 第一个实验：LEO 下行链路（轨道→链路预算→BER）
└── README.md            # 编号速查表
```

新建实验：复制模板后修改编号与内容

```bash
# PowerShell（Windows）
Copy-Item -Recurse projects/_template projects/02_xxx/
# Git Bash / Linux
cp -r projects/_template projects/02_xxx/
```

每个实验必须可独立复现：`config.yaml` 定参数、`run.py`/`run.m` 出结果、`results/` 存输出、`README.md` 写清
「问题 / 方法 / 结果 / 与教材章节对应」。

### configs/ — 共享配置 Schema

`configs/SCHEMA.md` 定义了 YAML 配置文件的字段规范，保证 Python 和 MATLAB 读取同一份配置时解析一致。

- Python 侧：`from sim.utils import load_config`
- MATLAB 侧：`config = read_config('path/to/config.yaml')`

### tests/ — 回归测试

与 `sim/` 结构一一镜像（12 域），使用 pytest。
`tests/conftest.py` 提供共享 fixtures（project_root, sim_path）。

### docs/ — 研究文档

| 子目录 | 用途 |
|--------|------|
| `design-notes/` | 架构决策记录（ADR） |
| `derivations/` | 公式推导草稿（供代码实现参考） |
| `roadmap.md` | 研究路线图 |

### teaching/ — 教学

| 子目录 | 用途 |
|--------|------|
| `slides/` | 课程课件 |
| `assignments/` | 课程实验/作业 |

教学材料与研究代码物理隔离。

## sim/ vs matlab/ vs scripts/ 的分工

| 目录 | 角色 | 语言 | 被谁使用 |
|------|------|------|---------|
| `sim/` | 可复用库 | Python | `scripts/`、`projects/`、`notebooks/` import |
| `matlab/` | 算法原型 | MATLAB | 独立运行或通过 `matlab.engine` 被 Python 调用 |
| `scripts/` | 可执行入口 | Python | 从命令行 `python scripts/xxx/run_yyy.py` |

## 环境

### Python（推荐 conda，你使用 Windows）

最小依赖（第一个实验只需这些）：

```text
numpy、scipy、matplotlib、pyyaml、pytest
```

PyTorch 等深度学习依赖等进入 AI 实验（路线图 P3）时再安装。

```bash
conda env create -f environment.yml
conda activate spaceflight
```

或 pip-only（PowerShell）：

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### MATLAB

- 版本：R2022b+
- 必备 Toolbox：Communications、DSP System、Phased Array System、Antenna
- 可选：Deep Learning、Reinforcement Learning、Satellite Communications

## 常用命令（Makefile）

```bash
make install       # 创建/更新 conda 环境
make test          # 运行 pytest
make lab           # 启动 Jupyter Lab
make lint          # ruff 代码检查
make clean         # 清理缓存
PROJ=01_xxx make experiment  # 运行单个实验
```

Windows 无 make 时的 PowerShell 等价命令：

```powershell
python -m pytest tests/ -v
python projects/01_leo_downlink/run.py
jupyter lab notebooks/
```

运行实验的输出统一写入 `projects/<编号>/results/`，不进 Git。

## Commit 格式

```
sim:        仿真库代码变更
matlab:     MATLAB 代码变更
model:      ai_models 模型变更
notebook:   Jupyter notebook
scripts:    可执行脚本
data:       数据处理
exp:        实验配置/结果
paper:      论文草稿
docs:       研究文档/设计笔记
test:       回归测试
tools:      辅助工具
teaching:   教学课件
chore:      CI/配置/依赖/Makefile
```

示例：
- `sim: add LDPC decoder for LEO downlink channel`
- `model: DQN-based beam scheduling for MEO constellation`
- `scripts: entry point for link budget sweep analysis`
- `test: regression tests for QPSK modulator`

## 跨语言配置桥

Python 和 MATLAB 共享同一份 YAML 配置文件的机制：

```
config.yaml  →  sim/utils/load_config.py  →  Python dict
             →  matlab/utils/yaml_bridge.py  →  .json  →  matlab/utils/read_config.m  →  MATLAB struct
```

MATLAB 端因不支持原生 YAML，经 JSON 中转。配置格式规范见 `configs/SCHEMA.md`。

## 红线（必须先确认）

- 删除文件/目录/git 历史
- 修改 `.env`、密钥、token
- git push / rebase / reset --hard
- 安装全局依赖
