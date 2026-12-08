"""Path-loss models used in the link budget.

* TR 38.901 Table 7.4.1-1, UMi - Street Canyon (LOS and NLOS): vehicle <-> small cell or RSU.
* TR 37.885 Table 6.2.1-1, V2V urban (LOS and NLOS): vehicle <-> vehicle at 1.5 m.

All functions take the 2D distance in metres and the carrier in GHz and return dB.
"""
import numpy as np

from params import C


def _d3d(d2d, h_a, h_b):
    return np.sqrt(np.asarray(d2d, float) ** 2 + (h_a - h_b) ** 2)


def umi_los(d2d, fc_ghz, h_bs, h_ut):
    """TR 38.901 UMi-Street Canyon LOS (10 m <= d2D <= 5 km)."""
    d3 = _d3d(d2d, h_bs, h_ut)
    d_bp = 4 * (h_bs - 1.0) * (h_ut - 1.0) * fc_ghz * 1e9 / C   # effective heights, h_E = 1 m
    pl1 = 32.4 + 21 * np.log10(d3) + 20 * np.log10(fc_ghz)
    pl2 = (32.4 + 40 * np.log10(d3) + 20 * np.log10(fc_ghz)
           - 9.5 * np.log10(d_bp ** 2 + (h_bs - h_ut) ** 2))
    return np.where(np.asarray(d2d) <= d_bp, pl1, pl2)


def umi_nlos(d2d, fc_ghz, h_bs, h_ut):
    """TR 38.901 UMi-Street Canyon NLOS = max(LOS, PL'_NLOS)."""
    d3 = _d3d(d2d, h_bs, h_ut)
    pl_n = 35.3 * np.log10(d3) + 22.4 + 21.3 * np.log10(fc_ghz) - 0.3 * (h_ut - 1.5)
    return np.maximum(umi_los(d2d, fc_ghz, h_bs, h_ut), pl_n)


UMI_SIGMA = {"LOS": 4.0, "NLOS": 7.82}          # shadow fading std, dB (TR 38.901)


def v2v_los(d2d, fc_ghz, h=1.5):
    """TR 37.885 V2V urban LOS (and NLOSv before the vehicle-blockage term)."""
    d3 = _d3d(d2d, h, h)
    return 38.77 + 16.7 * np.log10(d3) + 18.2 * np.log10(fc_ghz)


def v2v_nlos(d2d, fc_ghz, h=1.5):
    """TR 37.885 V2V urban NLOS (blocked by buildings, e.g. around a corner)."""
    d3 = _d3d(d2d, h, h)
    return 36.85 + 30 * np.log10(d3) + 18.9 * np.log10(fc_ghz)


V2V_SIGMA = {"LOS": 3.0, "NLOSv": 3.0, "NLOS": 4.0}  # TR 37.885


def nlosv_extra_db(case="mean"):
    """Mean extra loss when another vehicle blocks the path (TR 37.885), at short range.
    Both antennas below the blocker (car behind a bus): ~9 dB. Mixed: ~5 dB."""
    return {"behind_bus": 9.0, "mixed": 5.0}.get(case, 5.0)
