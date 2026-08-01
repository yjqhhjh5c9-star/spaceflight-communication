"""链路预算基础计算：自由空间损耗、接收功率、C/N0、Eb/N0。"""

from __future__ import annotations

import numpy as np

SPEED_OF_LIGHT = 2.99792458e8  # m/s
BOLTZMANN_K = 1.380649e-23  # J/K


def freespace_loss_db(distance_m: float | np.ndarray, frequency_hz: float) -> float | np.ndarray:
    """自由空间损耗 L_fs = 20*log10(4*pi*d*f/c)（dB）。"""
    d = np.asarray(distance_m, dtype=float)
    if np.any(d <= 0) or frequency_hz <= 0:
        raise ValueError("distance_m 与 frequency_hz 必须为正数")
    loss = 20.0 * np.log10(4.0 * np.pi * d * frequency_hz / SPEED_OF_LIGHT)
    return float(loss) if np.ndim(loss) == 0 else loss


def rx_power_dbm(
    tx_power_dbm: float,
    tx_gain_dbi: float,
    rx_gain_dbi: float,
    loss_db: float,
) -> float | np.ndarray:
    """接收功率 Pr = Pt + Gt + Gr - L（dBm）。loss_db 包含 FSPL 与系统损耗。"""
    out = tx_power_dbm + tx_gain_dbi + rx_gain_dbi - np.asarray(loss_db)
    return float(out) if np.ndim(out) == 0 else out


def noise_psd_dbm_hz(noise_temperature_k: float) -> float:
    """噪声功率谱密度 N0 = k*T（dBm/Hz）。"""
    if noise_temperature_k <= 0:
        raise ValueError("noise_temperature_k 必须为正数")
    watts_per_hz = BOLTZMANN_K * noise_temperature_k
    return float(10.0 * np.log10(watts_per_hz * 1000.0))


def cn0_db_hz(rx_power_dbm: float | np.ndarray, noise_temperature_k: float) -> float | np.ndarray:
    """载噪密度比 C/N0 = Pr - N0（dB·Hz）。"""
    out = np.asarray(rx_power_dbm) - noise_psd_dbm_hz(noise_temperature_k)
    return float(out) if np.ndim(out) == 0 else out


def eb_n0_db(cn0_db_hz: float | np.ndarray, data_rate_bps: float) -> float | np.ndarray:
    """比特信噪比 Eb/N0 = C/N0 - 10*log10(Rb)（dB）。"""
    if data_rate_bps <= 0:
        raise ValueError("data_rate_bps 必须为正数")
    out = np.asarray(cn0_db_hz) - 10.0 * np.log10(data_rate_bps)
    return float(out) if np.ndim(out) == 0 else out
