#!/usr/bin/env python
"""01_leo_downlink: LEO 下行链路端到端仿真。

链条：轨道几何（距离/仰角/多普勒）→ 链路预算（FSPL/Pr/C/N0/Eb/N0）
      → BPSK 误码率（理论 vs 蒙特卡洛）。

用法（在项目根目录或本目录均可）：
    python projects/01_leo_downlink/run.py

输出写入 results/：3 张图 + summary.json。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 无头环境安全，Windows 下同样适用
import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from sim.link_budget.budget import cn0_db_hz, eb_n0_db, freespace_loss_db, rx_power_dbm
from sim.orbit.geometry import (
    doppler_hz,
    elevation_azimuth,
    ground_station_eci_velocity,
    llh_to_ecef,
)
from sim.orbit.simple_leo import OMEGA_EARTH, SimpleLEO, ecef_to_eci
from sim.physical_layer.modulation.bpsk import ber_monte_carlo, ber_theory_awgn
from sim.utils.load_config import load_config


def compute_link_series(sat: SimpleLEO, config: dict) -> dict:
    """沿一个轨道周期计算几何与链路量序列。"""
    t0 = -sat.period_s / 2.0
    t1 = sat.period_s / 2.0
    dt = config["orbit"].get("time_step_s", 10)
    # 网格以 t=0（过顶时刻）对齐，避免采样漏掉仰角峰值
    half = (sat.period_s / 2.0) // dt * dt
    t = np.arange(-half, half + dt, dt)

    gs = config["ground_station"]
    lat, lon = gs["latitude_deg"], gs["longitude_deg"]
    stn_ecef = llh_to_ecef(lat, lon, gs.get("altitude_m", 0.0))
    stn_vel_eci = ground_station_eci_velocity(lat, lon)

    gmst0_deg = config["orbit"].get("gmst0_deg", 0.0)
    theta = np.deg2rad(gmst0_deg) + OMEGA_EARTH * t
    stn_pos_eci = ecef_to_eci(stn_ecef, theta)

    sat_pos_eci = sat.eci_position(t)
    sat_vel_eci = sat.eci_velocity(t)
    sat_pos_ecef = sat.ecef_position(t, gmst0_deg=gmst0_deg)

    los_ecef = sat_pos_ecef - stn_ecef[:, None]
    dist_m = np.linalg.norm(los_ecef, axis=0)
    elevation, azimuth = elevation_azimuth(los_ecef, lat, lon)

    f = config["link_budget"]["frequency_hz"]
    doppler = doppler_hz(sat_pos_eci, sat_vel_eci, stn_pos_eci, stn_vel_eci, f)

    fspl = freespace_loss_db(dist_m, f)
    pr = rx_power_dbm(
        config["link_budget"]["tx_power_dbm"],
        config["link_budget"]["tx_gain_dbi"],
        config["link_budget"]["rx_gain_dbi"],
        fspl + config["link_budget"]["system_loss_db"],
    )
    cn0 = cn0_db_hz(pr, config["link_budget"]["noise_temperature_k"])
    eb_n0 = eb_n0_db(cn0, config["link_budget"]["data_rate_bps"])

    return {
        "t_s": t,
        "dist_km": dist_m / 1000.0,
        "elevation_deg": elevation,
        "azimuth_deg": azimuth,
        "doppler_hz": doppler,
        "fspl_db": fspl,
        "rx_power_dbm": pr,
        "cn0_db_hz": cn0,
        "eb_n0_db": eb_n0,
    }


def visible_window(el: np.ndarray, t: np.ndarray, min_el_deg: float) -> tuple[float, float]:
    """仰角 ≥ 门限的连续窗口 [t_start, t_end]（s）。无窗口返回 NaN。"""
    mask = el >= min_el_deg
    if not np.any(mask):
        return float("nan"), float("nan")
    idx = np.flatnonzero(mask)
    return float(t[idx[0]]), float(t[idx[-1]])


def plot_elevation(series: dict, config: dict, out_dir: Path) -> None:
    min_el = config["ground_station"]["min_elevation_deg"]
    t_min = series["t_s"] / 60.0
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(t_min, series["elevation_deg"], lw=1.6)
    ax.axhline(min_el, color="r", ls="--", lw=1, label=f"min elevation {min_el} deg")
    mask = series["elevation_deg"] >= min_el
    if np.any(mask):
        ax.fill_between(t_min, 0, series["elevation_deg"], where=mask, alpha=0.15, label="visible")
    imax = int(np.argmax(series["elevation_deg"]))
    ax.annotate(
        f"max {series['elevation_deg'][imax]:.1f} deg",
        xy=(t_min[imax], series["elevation_deg"][imax]),
        xytext=(8, 8),
        textcoords="offset points",
    )
    ax.set_xlabel("Time since closest approach (min)")
    ax.set_ylabel("Elevation (deg)")
    ax.set_title("LEO satellite pass elevation profile")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "elevation_vs_time.png", dpi=150)
    plt.close(fig)


def plot_link(series: dict, config: dict, out_dir: Path) -> None:
    t_min = series["t_s"] / 60.0
    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    axes[0].plot(t_min, series["cn0_db_hz"], lw=1.6, color="C0")
    axes[0].set_ylabel("C/N0 (dB Hz)")
    axes[0].set_title("Link quality over the pass")
    axes[0].grid(alpha=0.3)
    axes[1].plot(t_min, series["doppler_hz"] / 1e3, lw=1.6, color="C1")
    axes[1].set_ylabel("Doppler shift (kHz)")
    axes[1].set_xlabel("Time since closest approach (min)")
    axes[1].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_dir / "link_budget_vs_time.png", dpi=150)
    plt.close(fig)


def plot_ber(eb_n0_range: np.ndarray, ber_theory: np.ndarray, ber_mc: np.ndarray, out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.semilogy(eb_n0_range, ber_theory, "o-", label="theory (AWGN)")
    ax.semilogy(eb_n0_range, ber_mc, "s--", label="Monte Carlo")
    ax.set_xlabel("Eb/N0 (dB)")
    ax.set_ylabel("BER")
    ax.set_title("BPSK BER over AWGN channel")
    ax.grid(alpha=0.3, which="both")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "ber_curve.png", dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="LEO 下行链路端到端仿真")
    parser.add_argument("--config", default=str(Path(__file__).parent / "config.yaml"))
    args = parser.parse_args()

    config = load_config(args.config)
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(exist_ok=True)

    orb = config["orbit"]
    sat = SimpleLEO(
        altitude_km=orb["altitude_km"],
        inclination_deg=orb["inclination_deg"],
        raan_deg=orb.get("raan_deg", 0.0),
        mean_anomaly_deg=orb.get("mean_anomaly_deg", 0.0),
        epoch_offset_s=orb.get("epoch_offset_s", 0.0),
    )

    series = compute_link_series(sat, config)
    t_start, t_end = visible_window(
        series["elevation_deg"], series["t_s"], config["ground_station"]["min_elevation_deg"]
    )

    # BPSK 误码率：理论 + 蒙特卡洛
    eb_n0_range = np.asarray(config["channel"]["snr_db_range"], dtype=float)
    n_bits = config["waveform"]["bits_per_trial"]
    seed_base = config["simulation"]["seed"]
    ber_theory = np.asarray(ber_theory_awgn(eb_n0_range))
    ber_mc = np.array([ber_monte_carlo(float(x), n_bits, seed_base + i) for i, x in enumerate(eb_n0_range)])

    # 出图
    plot_elevation(series, config, out_dir)
    plot_link(series, config, out_dir)
    plot_ber(eb_n0_range, ber_theory, ber_mc, out_dir)

    # 摘要
    imax = int(np.argmax(series["elevation_deg"]))
    in_pass = ~np.isnan(t_start)
    pass_cn0 = series["cn0_db_hz"][
        (series["t_s"] >= t_start) & (series["t_s"] <= t_end)
    ] if in_pass else np.array([])

    summary = {
        "experiment": config["simulation"]["name"],
        "orbit": {
            "altitude_km": orb["altitude_km"],
            "inclination_deg": orb["inclination_deg"],
            "period_min": round(sat.period_s / 60.0, 2),
        },
        "geometry": {
            "max_elevation_deg": round(float(series["elevation_deg"][imax]), 2),
            "min_distance_km": round(float(series["dist_km"][imax]), 2),
            "pass_start_s": round(float(t_start), 1) if in_pass else None,
            "pass_end_s": round(float(t_end), 1) if in_pass else None,
            "pass_duration_min": round(float((t_end - t_start) / 60.0), 2) if in_pass else None,
            "max_doppler_khz": round(float(np.max(np.abs(series["doppler_hz"]))) / 1e3, 2),
        },
        "link_at_max_elevation": {
            "fspl_db": round(float(series["fspl_db"][imax]), 2),
            "rx_power_dbm": round(float(series["rx_power_dbm"][imax]), 2),
            "cn0_db_hz": round(float(series["cn0_db_hz"][imax]), 2),
            "eb_n0_db": round(float(series["eb_n0_db"][imax]), 2),
        },
        "link_min_cn0_in_pass_db_hz": round(float(np.min(pass_cn0)), 2) if len(pass_cn0) else None,
        "ber": {
            "eb_n0_db_range": eb_n0_range.tolist(),
            "ber_theory": ber_theory.tolist(),
            "ber_monte_carlo": ber_mc.tolist(),
        },
    }
    with open(out_dir / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    # 控制台摘要
    print(f"Experiment : {summary['experiment']}")
    print(f"Orbit      : {orb['altitude_km']} km, incl {orb['inclination_deg']} deg, period {summary['orbit']['period_min']} min")
    print(f"Pass       : max elev {summary['geometry']['max_elevation_deg']} deg, "
          f"min dist {summary['geometry']['min_distance_km']} km, "
          f"duration {summary['geometry']['pass_duration_min']} min")
    print(f"Max doppler: {summary['geometry']['max_doppler_khz']} kHz")
    if summary["link_at_max_elevation"]["eb_n0_db"] is not None:
        lb = summary["link_at_max_elevation"]
        print(f"Link (max el): FSPL {lb['fspl_db']} dB, Pr {lb['rx_power_dbm']} dBm, "
              f"C/N0 {lb['cn0_db_hz']} dBHz, Eb/N0 {lb['eb_n0_db']} dB")
    print(f"BER sweep  : Eb/N0 {eb_n0_range[0]}-{eb_n0_range[-1]} dB, "
          f"theory vs MC max diff {float(np.max(np.abs(ber_theory - ber_mc))):.4f}")
    print(f"Outputs    : {out_dir}")


if __name__ == "__main__":
    main()
