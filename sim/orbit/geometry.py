"""地面站与视线几何：经纬高 → ECEF，站心 ENU，仰角/方位角，多普勒。"""

from __future__ import annotations

import numpy as np

from sim.orbit.simple_leo import OMEGA_EARTH, R_EARTH_M

SPEED_OF_LIGHT = 2.99792458e8  # m/s


def llh_to_ecef(
    latitude_deg: float,
    longitude_deg: float,
    altitude_m: float = 0.0,
    earth_radius_m: float = R_EARTH_M,
) -> np.ndarray:
    """经纬高 → ECEF（球模型，m）。"""
    lat = np.deg2rad(latitude_deg)
    lon = np.deg2rad(longitude_deg)
    r = earth_radius_m + altitude_m
    return np.array(
        [
            r * np.cos(lat) * np.cos(lon),
            r * np.cos(lat) * np.sin(lon),
            r * np.sin(lat),
        ]
    )


def ecef_to_enu(delta_ecef: np.ndarray, latitude_deg: float, longitude_deg: float) -> np.ndarray:
    """ECEF 差值向量 → 站心 ENU 分量 [E, N, U]（m）。"""
    lat = np.deg2rad(latitude_deg)
    lon = np.deg2rad(longitude_deg)
    dx, dy, dz = delta_ecef[0], delta_ecef[1], delta_ecef[2]

    e = -np.sin(lon) * dx + np.cos(lon) * dy
    n = (
        -np.sin(lat) * np.cos(lon) * dx
        - np.sin(lat) * np.sin(lon) * dy
        + np.cos(lat) * dz
    )
    u = np.cos(lat) * np.cos(lon) * dx + np.cos(lat) * np.sin(lon) * dy + np.sin(lat) * dz
    return np.stack([e, n, u], axis=0) if np.ndim(dx) != 0 else np.array([e, n, u])


def elevation_azimuth(
    delta_ecef: np.ndarray, latitude_deg: float, longitude_deg: float
) -> tuple[float | np.ndarray, float | np.ndarray]:
    """由 ECEF 视线差向量计算仰角/方位角（度）。方位角从正北顺时针。"""
    enu = ecef_to_enu(delta_ecef, latitude_deg, longitude_deg)
    e, n, u = enu[0], enu[1], enu[2]
    horizontal = np.hypot(e, n)
    elevation = np.rad2deg(np.arctan2(u, horizontal))
    azimuth = np.rad2deg(np.arctan2(e, n))
    azimuth = np.mod(azimuth, 360.0)
    return elevation, azimuth


def ground_station_eci_velocity(latitude_deg: float, longitude_deg: float) -> np.ndarray:
    """地面站随地球自转的 ECI 速度（m/s）。v = omega_E × r。"""
    r = llh_to_ecef(latitude_deg, longitude_deg)
    return np.array([-OMEGA_EARTH * r[1], OMEGA_EARTH * r[0], 0.0])


def doppler_hz(
    sat_pos_eci: np.ndarray,
    sat_vel_eci: np.ndarray,
    stn_pos_eci: np.ndarray,
    stn_vel_eci: np.ndarray,
    frequency_hz: float,
) -> np.ndarray | float:
    """视线多普勒频移（Hz）。正值表示接近（接收频率升高）。"""
    if np.ndim(sat_pos_eci) == 2:
        if np.ndim(stn_pos_eci) == 1:
            stn_pos_eci = np.repeat(stn_pos_eci[:, None], sat_pos_eci.shape[1], axis=1)
        if np.ndim(stn_vel_eci) == 1:
            stn_vel_eci = np.repeat(stn_vel_eci[:, None], sat_vel_eci.shape[1], axis=1)
    los = sat_pos_eci - stn_pos_eci
    rel_vel = sat_vel_eci - stn_vel_eci
    wavelength = SPEED_OF_LIGHT / frequency_hz
    if np.ndim(los) == 2:
        dist = np.linalg.norm(los, axis=0)
        radial_velocity = np.sum(rel_vel * los, axis=0) / dist
        return radial_velocity / wavelength
    dist = float(np.linalg.norm(los))
    radial_velocity = float(np.dot(rel_vel, los)) / dist
    return radial_velocity / wavelength
