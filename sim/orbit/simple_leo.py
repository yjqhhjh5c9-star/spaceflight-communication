"""简化 LEO 圆轨道模型（ECI/ECEF 位置与速度）。

适用场景：链路几何教学仿真、覆盖/可见性初算。
限制：圆轨道、无摄动（J2 等）、地球取平均半径球体。
坐标约定：
    - ECI: 地心惯性系，Z 轴沿地球自转轴，X 轴指向春分点
    - ECEF: 地心地固系，由 ECI 绕 Z 轴旋转格林尼治恒星时角得到
"""

from __future__ import annotations

import numpy as np

# 常量（SI）
MU_EARTH = 3.986004418e14  # m^3/s^2
R_EARTH_M = 6_371_000.0  # 平均半径（简化球模型）
OMEGA_EARTH = 7.2921159e-5  # rad/s


class SimpleLEO:
    """无摄动圆轨道卫星。

    参数：
        altitude_km: 轨道高度（km）
        inclination_deg: 轨道倾角（度）
        raan_deg: 升交点赤经 RAAN（度）
        mean_anomaly_deg: 初始平近点角（度），t=0 时刻
        epoch_offset_s: 时间偏移（s），位置公式中用 t + offset
    """

    def __init__(
        self,
        altitude_km: float,
        inclination_deg: float,
        raan_deg: float = 0.0,
        mean_anomaly_deg: float = 0.0,
        epoch_offset_s: float = 0.0,
    ) -> None:
        if altitude_km <= 0:
            raise ValueError("altitude_km 必须为正数")
        self.altitude_km = float(altitude_km)
        self.radius_m = (R_EARTH_M / 1000.0 + self.altitude_km) * 1000.0

        self.inclination_rad = np.deg2rad(inclination_deg)
        self.raan_rad = np.deg2rad(raan_deg)
        self.m0_rad = np.deg2rad(mean_anomaly_deg)
        self.epoch_offset_s = float(epoch_offset_s)

        self.mean_motion = np.sqrt(MU_EARTH / self.radius_m**3)  # rad/s
        self.period_s = 2.0 * np.pi / self.mean_motion

    # ---- 基础轨道要素 ----

    def mean_anomaly(self, t_s: np.ndarray | float) -> np.ndarray | float:
        """t 时刻的平近点角（rad）。"""
        return self.m0_rad + self.mean_motion * (np.asarray(t_s) + self.epoch_offset_s)

    # ---- ECI 位置/速度 ----

    def eci_position(self, t_s: np.ndarray | float) -> np.ndarray:
        """ECI 位置向量（m），shape (3,) 或 (3, N)。"""
        nu = self.mean_anomaly(t_s)
        c_o, s_o = np.cos(self.raan_rad), np.sin(self.raan_rad)
        c_i, s_i = np.cos(self.inclination_rad), np.sin(self.inclination_rad)
        c_n, s_n = np.cos(nu), np.sin(nu)

        x = c_o * c_n - s_o * s_n * c_i
        y = s_o * c_n + c_o * s_n * c_i
        z = s_n * s_i

        if np.ndim(nu) == 0:
            return self.radius_m * np.array([x, y, z])
        return self.radius_m * np.stack([x, y, z], axis=0)

    def eci_velocity(self, t_s: np.ndarray | float) -> np.ndarray:
        """ECI 速度向量（m/s）。圆轨道速度 = n * r * d(方向)/d(nu)。"""
        nu = self.mean_anomaly(t_s)
        c_o, s_o = np.cos(self.raan_rad), np.sin(self.raan_rad)
        c_i, s_i = np.cos(self.inclination_rad), np.sin(self.inclination_rad)
        c_n, s_n = np.cos(nu), np.sin(nu)

        # d(单位位置方向)/d(nu)
        dx = -c_o * s_n - s_o * c_n * c_i
        dy = -s_o * s_n + c_o * c_n * c_i
        dz = c_n * s_i

        speed = self.mean_motion * self.radius_m
        if np.ndim(nu) == 0:
            return speed * np.array([dx, dy, dz])
        return speed * np.stack([dx, dy, dz], axis=0)

    # ---- ECEF ----

    def ecef_position(
        self, t_s: np.ndarray | float, gmst0_deg: float = 0.0
    ) -> np.ndarray:
        """ECEF 位置向量（m）。gmst0_deg: t=0 时刻的格林尼治恒星时角（度）。"""
        pos_eci = self.eci_position(t_s)
        theta = np.deg2rad(gmst0_deg) + OMEGA_EARTH * np.asarray(t_s)
        return eci_to_ecef(pos_eci, theta)


def eci_to_ecef(pos_eci: np.ndarray, theta_rad: np.ndarray | float) -> np.ndarray:
    """ECI → ECEF 绕 Z 轴旋转。theta_rad: 恒星时角（rad）。"""
    c, s = np.cos(theta_rad), np.sin(theta_rad)
    if np.ndim(theta_rad) == 0:
        x, y, z = pos_eci
        return np.array([x * c + y * s, -x * s + y * c, z])
    x, y, z = pos_eci[0], pos_eci[1], pos_eci[2]
    if np.ndim(x) == 0:
        # 单个位置向量 + 时间数组：广播到每个时刻
        x, y, z = np.full_like(c, x), np.full_like(c, y), np.full_like(c, z)
    return np.stack([x * c + y * s, -x * s + y * c, z], axis=0)


def ecef_to_eci(pos_ecef: np.ndarray, theta_rad: np.ndarray | float) -> np.ndarray:
    """ECEF → ECI 绕 Z 轴反向旋转。"""
    return eci_to_ecef(pos_ecef, -theta_rad)
