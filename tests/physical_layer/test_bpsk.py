"""BPSK 调制与误码率回归测试。"""

import numpy as np

from sim.physical_layer.modulation.bpsk import (
    ber_monte_carlo,
    ber_theory_awgn,
    demodulate,
    modulate,
)


def test_modulate_demodulate_roundtrip():
    """调制再解调应恢复原始比特。"""
    bits = np.array([0, 1, 0, 1, 1, 0])
    assert np.array_equal(demodulate(modulate(bits)), bits)


def test_ber_theory_reference_values():
    """与教科书参考值对照：Eb/N0=0 dB → ~0.0786，6 dB → ~2.39e-3。"""
    assert np.isclose(ber_theory_awgn(0.0), 0.0786, atol=5e-4)
    assert np.isclose(ber_theory_awgn(6.0), 2.39e-3, atol=2e-4)


def test_ber_monte_carlo_matches_theory():
    """100 万比特蒙特卡洛仿真应与理论曲线误差 < 2e-3。"""
    mc = ber_monte_carlo(6.0, n_bits=1_000_000, seed=42)
    theory = ber_theory_awgn(6.0)
    assert abs(mc - theory) < 2e-3


def test_ber_decreases_with_ebn0():
    """Eb/N0 增大时误码率应单调下降。"""
    ber0 = ber_theory_awgn(2.0)
    ber8 = ber_theory_awgn(8.0)
    assert ber8 < ber0
