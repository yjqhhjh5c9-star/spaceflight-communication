# 共享配置 Schema

卫星通信仿真实验的统一 YAML 配置规范。Python 和 MATLAB 均可读取。

## 设计原则

- **所有数值用 SI 单位**：频率用 Hz，功率用 dBm 或 dBW，距离用 km，数据速率用 bps，时间用 s
- **所有角度用度**：仰角、方位角、倾角
- **YAML 仅为参数存储**：不做计算、不写模板表达式
- **顶层节统一命名**：所有实验共用

## 必选节

| 节名 | 内容 | 示例字段 |
|------|------|---------|
| `simulation` | 仿真全局参数 | `name`, `seed`, `num_trials` |

> `simulation.name` 是唯一硬性必填字段。其余节按实验类型选用，见下表。

## 可选节（按实验类型选用）

| 节名 | 适用实验 | 内容 | 示例字段 |
|------|----------|------|---------|
| `orbit` | 涉及轨道几何 | 轨道参数 | `altitude_km`, `inclination_deg`, `raan_deg`, `mean_anomaly_deg` |
| `link_budget` | 链路预算类（P0/P2） | 发射/接收链路参数 | `frequency_hz`, `tx_power_dbm`, `tx_gain_dbi`, `rx_gain_dbi`, `system_loss_db`, `noise_temperature_k`, `data_rate_bps` |
| `channel` | 信道仿真类 | 信道模型 | `model`, `snr_db_range`, `min_elevation_deg` |
| `waveform` | 物理层波形类 | 调制编码 | `modulation`, `coding`, `code_rate` |
| `protocol` | 协议仿真类 | 协议参数 | `bundle_size`, `custody_timeout_s` |
| `antenna` | 天线建模 | 天线参数 | `pattern`, `gain_dbi`, `beamwidth_deg` |
| `constellation` | 星座拓扑 | 星座参数 | `num_planes`, `sats_per_plane`, `phasing` |

## 扩展示例（P0 实验 `01_leo_downlink`）

```yaml
simulation:
  name: "01_leo_downlink"
  seed: 42
  num_trials: 100000

orbit:
  altitude_km: 550
  inclination_deg: 53
  raan_deg: 0
  mean_anomaly_deg: 0
  epoch_offset_s: 0

ground_station:
  latitude_deg: 31.23
  longitude_deg: 121.47
  altitude_m: 10
  min_elevation_deg: 10

link_budget:
  frequency_hz: 2.2e+9
  tx_power_dbm: 30
  tx_gain_dbi: 0
  rx_gain_dbi: 0
  system_loss_db: 3
  noise_temperature_k: 290
  data_rate_bps: 1.0e+6

channel:
  model: "awgn"
  snr_db_range: [0, 2, 4, 6, 8, 10]

waveform:
  modulation: "bpsk"
  bits_per_trial: 100000
```

## 注意事项

- 不要在配置文件中写任何代码逻辑
- **科学计数法必须带小数点和符号指数**：PyYAML 只把 `2.2e+9`、`1.0e+6` 解析为数值；`2.2e9`、`1e+6` 都会被当作字符串。统一写 `2.2e+9`、`1.0e+6`
- Python 侧通过 `sim/utils/load_config.py` 加载，仅校验 `simulation.name` 必填，不限制扩展
- MATLAB 侧通过 `matlab/utils/read_config.m` 经 JSON 桥接加载
