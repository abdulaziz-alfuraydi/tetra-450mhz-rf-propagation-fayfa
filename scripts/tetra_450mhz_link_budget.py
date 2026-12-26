"""Tactical TETRA 450 MHz UHF RF Link Budget & Knife-Edge Diffraction Analyzer.

Analytical companion to the CloudRF / Longley-Rice Irregular Terrain Model (ITM)
propagation study over the Fayfa Mountains (Saudi Arabia).

Parameters (verified hardware profile):
  - Carrier frequency: 450 MHz (lambda = 0.6662 m)
  - TX power: 25 W (+43.98 dBm)
  - Base antenna: 6.0 dBi omnidirectional at 15 m AGL
  - Feeder loss: 1.32 dB (LMR-400 coax)
  - Handheld RX sensitivity: -105.0 dBm (0 dBi unity-gain portable assumption)
"""
import math
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

C_M_S = 299_792_458.0
FREQ_MHZ = 450.0
LAMBDA_M = C_M_S / (FREQ_MHZ * 1e6)
TX_POWER_W = 25.0
TX_POWER_DBM = 10.0 * math.log10(TX_POWER_W * 1000.0)  # +43.98 dBm
TX_ANT_GAIN_DBI = 6.0
FEEDER_LOSS_DB = 1.32
RX_ANT_GAIN_DBI = 0.0
RX_SENS_DBM = -105.0

EIRP_DBM = TX_POWER_DBM + TX_ANT_GAIN_DBI - FEEDER_LOSS_DB
MAPL_DB = EIRP_DBM + RX_ANT_GAIN_DBI - RX_SENS_DBM


def fspl_db(dist_km: np.ndarray, freq_mhz: float = FREQ_MHZ) -> np.ndarray:
    """Free-Space Path Loss (dB) for distance in km and frequency in MHz."""
    return 32.44 + 20.0 * np.log10(dist_km) + 20.0 * np.log10(freq_mhz)


def fresnel_radius_m(d1_km: float, d2_km: float, freq_mhz: float = FREQ_MHZ) -> float:
    """First Fresnel zone radius F1 (m) at obstacle distances d1_km and d2_km."""
    d1 = d1_km * 1000.0
    d2 = d2_km * 1000.0
    lam = C_M_S / (freq_mhz * 1e6)
    return math.sqrt(lam * d1 * d2 / (d1 + d2))


def itu_p526_knife_edge_loss_db(nu: np.ndarray) -> np.ndarray:
    """ITU-R P.526 single knife-edge diffraction loss J(nu) in dB for nu > -0.78."""
    nu_arr = np.asarray(nu, dtype=float)
    loss = np.zeros_like(nu_arr)
    mask = nu_arr > -0.78
    v = nu_arr[mask]
    loss[mask] = 6.9 + 20.0 * np.log10(np.sqrt((v - 0.1) ** 2 + 1.0) + v - 0.1)
    return loss


def generate_plot(out_png: str) -> None:
    plt.rcParams["pdf.fonttype"] = 42
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), layout="constrained")
    fig.patch.set_facecolor("white")

    # Panel A: Received power vs distance (FSPL vs 25 dB / 45 dB mountain diffraction shadow)
    d_km = np.linspace(0.5, 35.0, 300)
    prx_fspl = EIRP_DBM + RX_ANT_GAIN_DBI - fspl_db(d_km)
    prx_mod_ridge = prx_fspl - 25.0
    prx_steep_ridge = prx_fspl - 45.0
    prx_steep_4x_power = prx_steep_ridge + 6.02  # 4x TX power (100 W) only recovers 6 dB!

    ax1.plot(d_km, prx_fspl, color="#0072B2", lw=2.0, ls="-", label="Free-Space LOS (0 dB obstruction)")
    ax1.plot(d_km, prx_mod_ridge, color="#009E73", lw=2.0, ls="--", label="Moderate Ridge Shadow (-25 dB)")
    ax1.plot(d_km, prx_steep_ridge, color="#D55E00", lw=2.0, ls="-.", label="Steep Mountain Shadow (-45 dB, 25 W)")
    ax1.plot(d_km, prx_steep_4x_power, color="#CC79A7", lw=1.8, ls=":", label="Steep Shadow + 4x TX Power (100 W, +6 dB)")
    ax1.axhline(RX_SENS_DBM, color="#333333", lw=1.5, ls="--", label="Handheld Sensitivity (-105 dBm)")
    ax1.set_title("A. 450 MHz TETRA Received Power vs. Range", fontsize=10.5, fontweight="bold")
    ax1.set_xlabel("Path Distance (km)")
    ax1.set_ylabel("Received Power (dBm)")
    ax1.set_ylim(-140, -40)
    ax1.grid(True, alpha=0.25)
    ax1.legend(fontsize=7.8, loc="upper right")

    # Panel B: Knife-edge diffraction loss vs obstacle height above LOS at 5 km midpoint of 10 km link
    h_obs = np.linspace(-30.0, 120.0, 250)
    f1 = fresnel_radius_m(5.0, 5.0)  # 40.81 m
    nu = h_obs * math.sqrt(2.0) / f1
    j_db = itu_p526_knife_edge_loss_db(nu)
    ax2.plot(h_obs, j_db, color="#0072B2", lw=2.2, label="ITU-R P.526 Knife-Edge Loss J(v)")
    ax2.axvline(0.0, color="#333333", lw=1.2, ls="--", label="Grazing LOS (h = 0 m, Loss = 6.0 dB)")
    ax2.axvline(-0.6 * f1, color="#009E73", lw=1.2, ls=":", label=f"60% F1 Clearance (-{0.6*f1:.1f} m)")
    ax2.set_title("B. Terrain Diffraction Loss (450 MHz, 10 km Midpoint)", fontsize=10.5, fontweight="bold")
    ax2.set_xlabel("Ridge Intrusion Above LOS, h (m)")
    ax2.set_ylabel("Additional Diffraction Loss (dB)")
    ax2.set_ylim(0, 32)
    ax2.grid(True, alpha=0.25)
    ax2.legend(fontsize=8.0, loc="upper left")

    fig.savefig(out_png, dpi=300, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    f1_mid = fresnel_radius_m(5.0, 5.0)
    print("=== Tactical TETRA 450 MHz Link Budget (Fayfa Mountains Profile) ===")
    print(f"  Frequency      : {FREQ_MHZ:.1f} MHz (lambda = {LAMBDA_M:.4f} m)")
    print(f"  TX Power       : {TX_POWER_W:.1f} W ({TX_POWER_DBM:+.2f} dBm)")
    print(f"  TX Antenna     : +{TX_ANT_GAIN_DBI:.2f} dBi @ 15 m AGL")
    print(f"  LMR-400 Feeder : -{FEEDER_LOSS_DB:.2f} dB")
    print(f"  EIRP           : {EIRP_DBM:+.2f} dBm")
    print(f"  RX Sensitivity : {RX_SENS_DBM:.1f} dBm")
    print(f"  MAPL           : {MAPL_DB:.2f} dB")
    print(f"  F1 (5+5 km)    : {f1_mid:.2f} m (60% clearance = {0.6*f1_mid:.2f} m)")
    for d in [2.0, 5.0, 10.0, 20.0]:
        pl = float(fspl_db(np.array([d]))[0])
        margin = MAPL_DB - pl
        print(f"  LOS @ {d:4.1f} km  : FSPL = {pl:6.2f} dB | Fade Margin = {margin:+6.2f} dB")

    out_png = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "tetra_450mhz_link_budget.png")
    generate_plot(out_png)
    print(f"  Saved figure   : {out_png}")
