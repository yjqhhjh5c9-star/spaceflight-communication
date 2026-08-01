"""链路预算函数回归测试。"""

import numpy as np

from sim.link_budget.budget import (
    cn0_db_hz,
    eb_n0_db,
    freespace_loss_db,
    noise_psd_dbm_hz,
    rx_power_dbm,
)


def test_freespace_loss_2ghz_1000km():
    """FSPL(2 GHz, 1000 km) 约 158.5 dB（与经典链路预算手册一致）。"""
    loss = freespace_loss_db(distance_m=1_000_000.0, frequency_hz=2.0e9)
    assert np.isclose(loss, 158.5, atol=0.2)


def test_rx_power_dbm():
    """Pr = 30 + 0 + 0 - (158.5 + 3) = -131.5 dBm。"""
    loss = freespace_loss_db(distance_m=1_000_000.0, frequency_hz=2.0e9)
    pr = rx_power_dbm(30.0, 0.0, 0.0, loss + 3.0)
    assert np.isclose(pr, -131.5, atol=0.3)


def test_noise_psd_290k():
    """kT @290K ≈ -174 dBm/Hz（经典值 -174）。"""
    n0 = noise_psd_dbm_hz(290.0)
    assert np.isclose(n0, -174.0, atol=0.1)


def test_eb_n0_consistency():
    """C/N0=50 dBHz、Rb=1 Mbps → Eb/N0 = 50 - 60 = -10 dB。"""
    cn0 = cn0_db_hz(-124.0, 290.0)  # 含 -174 dBm/Hz 噪声
    assert np.isclose(cn0, 50.0, atol=0.2)
    assert np.isclose(eb_n0_db(cn0, 1e6), -10.0, atol=0.3)
