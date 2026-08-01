# 01_leo_downlink — LEO 下行链路端到端仿真

## 问题

一颗 550 km 高度 LEO 卫星以 S 波段（2.2 GHz）向地面站下行传输，链路的
几何随时间如何变化？信号质量（C/N0、Eb/N0）随仰角如何变化？BPSK 误码率
能否用理论曲线预测？

## 方法

一条完整的链路仿真链条（全部可复用模块在 `sim/`）：

1. **轨道几何**（`sim/orbit/`）：无摄动圆轨道 → ECI/ECEF 位置速度 →
   地面站仰角、距离、多普勒频移
2. **链路预算**（`sim/link_budget/`）：FSPL → 接收功率 → C/N0 → Eb/N0
3. **误码率**（`sim/physical_layer/modulation/`）：BPSK 理论 BER
   （0.5·erfc(√(Eb/N0))）与 AWGN 蒙特卡洛仿真对照

对应教材：第 1-2 章（LEO 信道特性与链路预算基础）。

## 运行

```powershell
python projects/01_leo_downlink/run.py
```

MATLAB 版（需要系统 Python 与 PyYAML 供 yaml_bridge 中转配置）：

```matlab
cd projects/01_leo_downlink
run
```

## 输出

| 文件 | 内容 |
|------|------|
| `results/elevation_vs_time.png` | 过顶仰角曲线与可见窗口 |
| `results/link_budget_vs_time.png` | C/N0 与多普勒随时间变化 |
| `results/ber_curve.png` | BPSK 理论 vs 蒙特卡洛 BER |
| `results/summary.json` | 关键指标（过顶时间、最大仰角、链路余量等） |

`results/` 不进 Git（见 .gitignore），换参数重跑即可复现。

## 复现与调参

所有参数在 `config.yaml`：

- 换地面站：改 `ground_station.latitude_deg/longitude_deg`，并把
  `orbit.mean_anomaly_deg`、`gmst0_deg` 调整为过顶时刻（方法见
  docs/derivations/01_leo_pass_geometry.md，尚未撰写则参考 run.py 注释）
- 换卫星：改 `orbit.altitude_km / inclination_deg`
- 换链路：改 `link_budget.*`（功率、增益、速率）
- 蒙特卡洛精度：`waveform.bits_per_trial` 越大 BER 越平滑，运行越慢

## 完成标准（P0 验收）

- [x] Python 端可复现运行，产出 3 图 + summary.json
- [ ] 阅读笔记：`literature/notes/` 新增 1 篇（教材第 1-2 章 LEO 信道特性）
- [ ] 用 `config.yaml` 换一个地面站（如北京）重跑，观察过顶曲线变化

## 下一步（P1）

- 信道模型升级：Rician/Rayleigh 多径衰落 + 时变多普勒
- QPSK 调制解调与符号同步
- 对应 sim/ 模块补回归测试
