"""SimpleLEO 轨道模型回归测试。"""

import numpy as np
import pytest

from sim.orbit.geometry import elevation_azimuth, llh_to_ecef
from sim.orbit.simple_leo import R_EARTH_M, SimpleLEO


def test_period_leo_550km():
    """550 km 圆轨道周期应在 90~100 分钟（真实 LEO 约 95 分钟）。"""
    sat = SimpleLEO(altitude_km=550, inclination_deg=53)
    assert 90 * 60 < sat.period_s < 100 * 60


def test_position_and_speed_magnitude():
    """位置模长 = 地心距，速度模长应接近 7.6 km/s（LEO 典型值）。"""
    sat = SimpleLEO(altitude_km=550, inclination_deg=53)
    pos = sat.eci_position(120.0)
    vel = sat.eci_velocity(120.0)
    assert np.isclose(np.linalg.norm(pos), R_EARTH_M + 550_000.0, rtol=1e-9)
    assert 7_000.0 < np.linalg.norm(vel) < 8_000.0


def test_nadir_elevation_90_deg():
    """卫星在赤道正上方（i=0, nu=0, gmst=0）时，赤道地面站仰角应为 90°。"""
    sat = SimpleLEO(altitude_km=550, inclination_deg=0, raan_deg=0, mean_anomaly_deg=0)
    pos_ecef = sat.ecef_position(0.0, gmst0_deg=0.0)
    stn = llh_to_ecef(0.0, 0.0)
    el, _ = elevation_azimuth(pos_ecef - stn, 0.0, 0.0)
    assert el == pytest.approx(90.0, abs=1e-6)


def test_low_elevation_ground_distance_grows():
    """低仰角时刻的星地距离应大于过顶时刻（10° 时约 1800 km+，过顶约 550 km）。"""
    sat = SimpleLEO(altitude_km=550, inclination_deg=0, raan_deg=0, mean_anomaly_deg=0)
    stn = llh_to_ecef(0.0, 0.0)
    # 卫星运行一段后偏离正上方
    t = sat.period_s * 0.15
    pos_ecef = sat.ecef_position(t, gmst0_deg=0.0)
    dist = np.linalg.norm(pos_ecef - stn)
    assert dist > 1_500_000.0
