"""BPSK 调制解调：理论误码率与 AWGN 蒙特卡洛仿真。"""

from __future__ import annotations

import numpy as np
from scipy.special import erfc


def ber_theory_awgn(eb_n0_db: float | np.ndarray) -> float | np.ndarray:
    """AWGN 信道 BPSK 理论误码率 Pb = 0.5 * erfc(sqrt(Eb/N0))。"""
    eb_n0_linear = 10.0 ** (np.asarray(eb_n0_db) / 10.0)
    return 0.5 * erfc(np.sqrt(eb_n0_linear))


def modulate(bits: np.ndarray) -> np.ndarray:
    """比特 {0,1} → BPSK 符号 {+1,-1}。"""
    bits = np.asarray(bits)
    if np.any((bits != 0) & (bits != 1)):
        raise ValueError("bits 必须为 0/1")
    return 1.0 - 2.0 * bits


def demodulate(symbols: np.ndarray) -> np.ndarray:
    """硬判决：符号 > 0 → 0，否则 → 1。"""
    return (np.asarray(symbols) < 0).astype(np.uint8)


def ber_monte_carlo(eb_n0_db: float, n_bits: int, seed: int) -> float:
    """AWGN 下 BPSK 蒙特卡洛误码率。Es=Eb=1，噪声方差 N0/2 每维。"""
    if n_bits <= 0:
        raise ValueError("n_bits 必须为正数")
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, size=n_bits)
    symbols = modulate(bits)

    eb_n0_linear = 10.0 ** (eb_n0_db / 10.0)
    noise_std = np.sqrt(1.0 / (2.0 * eb_n0_linear))
    received = symbols + rng.normal(0.0, noise_std, size=n_bits)

    errors = np.count_nonzero(demodulate(received) != bits)
    return errors / n_bits
