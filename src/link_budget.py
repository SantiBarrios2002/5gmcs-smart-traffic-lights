"""Link budget for the 5G smart-traffic-lights corridor.

Covers both radio paths of the design:
  PC5 sidelink at 5.9 GHz  - V2V, V2I (vehicle -> RSU) and I2V (RSU -> vehicle, SPaT/MAP)
  Uu on n78 at 3.5 GHz     - vehicle -> small cell (priority requests), junction uplink, downlink

For each link it computes the SNR at a set of distances and the maximum range at which
the link still closes for EDGE_RELIABILITY of positions (log-normal shadowing margin).

Run:  python src/link_budget.py      -> results/link_budget.md, results/link_budget.csv,
                                        figures/lb_*.png
"""
import csv
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.stats import norm

import params as P
import propagation as prop

ROOT = Path(__file__).resolve().parents[1]
RES, FIG = ROOT / "results", ROOT / "figures"


def se_from_snr(snr_db):
    """Attenuated Shannon: spectral efficiency (bit/s/Hz) from SNR (dB)."""
    snr_db = np.asarray(snr_db, float)
    se = P.ALPHA * np.log2(1 + 10 ** (snr_db / 10))
    se = np.where(snr_db < P.SNR_MIN_DB, 0.0, se)
    return np.minimum(se, P.SE_MAX)


def snr_for_se(se):
    """Inverse of se_from_snr."""
    if se > P.SE_MAX:
        return math.inf
    return 10 * math.log10(2 ** (se / P.ALPHA) - 1)


@dataclass
class Link:
    name: str
    flows: str
    radio: str
    fc_ghz: float
    tx_dbm: float          # conducted power over the allocation (or EIRP if eirp=True)
    tx_gain_dbi: float
    rx_gain_dbi: float
    rx_nf_db: float
    misc_loss_db: float
    alloc_hz: float        # bandwidth occupied by this transmission
    duty: float            # share of time the link direction is available (TDD)
    target_bps: float      # bit rate the flow needs while transmitting
    pathloss: callable
    sigma_db: float
    interference_db: float
    note: str = ""

    def required_se(self):
        return self.target_bps / (self.alloc_hz * self.duty)

    def required_snr_db(self):
        return snr_for_se(self.required_se())

    def noise_dbm(self):
        return P.K_T_DBM_HZ + 10 * math.log10(self.alloc_hz) + self.rx_nf_db

    def eirp_dbm(self):
        return self.tx_dbm + self.tx_gain_dbi - self.misc_loss_db / 2

    def snr_db(self, d):
        rx = self.eirp_dbm() + self.rx_gain_dbi - self.misc_loss_db / 2 - self.pathloss(d)
        return rx - self.noise_dbm()

    def margins_db(self):
        shadow = norm.ppf(P.EDGE_RELIABILITY) * self.sigma_db
        return shadow, self.interference_db

    def max_pathloss_db(self):
        shadow, intf = self.margins_db()
        return (self.eirp_dbm() + self.rx_gain_dbi - self.misc_loss_db / 2
                - self.noise_dbm() - self.required_snr_db() - shadow - intf)

    def max_range_m(self, dmax=1000.0):
        d = np.linspace(5, dmax, 20000)
        ok = self.pathloss(d) <= self.max_pathloss_db()
        return float(d[ok].max()) if ok.any() else 0.0


def pc5_alloc():
    """Bandwidth and slot needed for one secured periodic message on PC5."""
    p = P.PC5
    bits = (P.MSG_BYTES + P.SECURITY_BYTES) * 8 + 24          # + CRC
    prb_hz = 12 * p["scs_khz"] * 1e3
    n_sub = 3                                                  # 30 PRB of the 51 PRB channel
    alloc = n_sub * p["subchannel_prb"] * prb_hz
    rate = bits / (p["slot_ms"] * 1e-3)                        # message sent in one slot
    return alloc, rate, n_sub


def build_links():
    p, u = P.PC5, P.UU
    alloc, rate, _ = pc5_alloc()
    prb_uu = 12 * u["scs_khz"] * 1e3
    f = p["fc_ghz"]
    links = [
        Link("V2V, same street (LOS)", "CAM, CPM, DENM", "PC5 5.9 GHz", f, p["ue_tx_dbm"],
             p["ue_ant_dbi"], p["ue_ant_dbi"], p["ue_nf_db"], p["misc_loss_db"], alloc, 1.0, rate,
             lambda d: prop.v2v_los(d, f), prop.V2V_SIGMA["LOS"], p["interference_margin_db"]),
        Link("V2V, behind a bus (NLOSv)", "CAM, CPM, DENM", "PC5 5.9 GHz", f, p["ue_tx_dbm"],
             p["ue_ant_dbi"], p["ue_ant_dbi"], p["ue_nf_db"], p["misc_loss_db"], alloc, 1.0, rate,
             lambda d: prop.v2v_los(d, f) + prop.nlosv_extra_db("behind_bus"),
             prop.V2V_SIGMA["NLOSv"], p["interference_margin_db"]),
        Link("V2V, around a corner (NLOS)", "CAM, CPM, DENM", "PC5 5.9 GHz", f, p["ue_tx_dbm"],
             p["ue_ant_dbi"], p["ue_ant_dbi"], p["ue_nf_db"], p["misc_loss_db"], alloc, 1.0, rate,
             lambda d: prop.v2v_nlos(d, f), prop.V2V_SIGMA["NLOS"], p["interference_margin_db"]),
        Link("V2I, vehicle to RSU (LOS)", "F1 CAM, F3 SREM", "PC5 5.9 GHz", f, p["ue_tx_dbm"],
             p["ue_ant_dbi"], p["rsu_ant_dbi"], p["rsu_nf_db"], p["misc_loss_db"], alloc, 1.0, rate,
             lambda d: prop.umi_los(d, f, p["h_rsu_m"], p["h_ue_m"]), prop.UMI_SIGMA["LOS"],
             p["interference_margin_db"]),
        Link("V2I, vehicle on cross street to RSU (NLOS)", "F1 CAM", "PC5 5.9 GHz", f,
             p["ue_tx_dbm"], p["ue_ant_dbi"], p["rsu_ant_dbi"], p["rsu_nf_db"], p["misc_loss_db"],
             alloc, 1.0, rate, lambda d: prop.umi_nlos(d, f, p["h_rsu_m"], p["h_ue_m"]),
             prop.UMI_SIGMA["NLOS"], p["interference_margin_db"]),
        Link("I2V, RSU to vehicle (LOS)", "F2 SPATEM, MAPEM", "PC5 5.9 GHz", f,
             p["rsu_eirp_dbm"], 0.0, p["ue_ant_dbi"], p["ue_nf_db"], 0.0, alloc, 1.0, rate,
             lambda d: prop.umi_los(d, f, p["h_rsu_m"], p["h_ue_m"]), prop.UMI_SIGMA["LOS"],
             p["interference_margin_db"], "33 dBm is EIRP"),
        Link("V2N uplink, vehicle to small cell (LOS)", "F3 SREM, F6", "Uu n78", u["fc_ghz"],
             u["ue_tx_dbm"], u["ue_ant_dbi"], u["gnb_ant_dbi"], u["gnb_nf_db"], u["misc_loss_db"],
             20 * prb_uu, u["ul_fraction"], 1e6,
             lambda d: prop.umi_los(d, u["fc_ghz"], u["h_gnb_m"], u["h_ue_m"]),
             prop.UMI_SIGMA["LOS"], u["interference_margin_db"], "1 Mbit/s on 20 PRB"),
        Link("V2N uplink, vehicle to small cell (NLOS)", "F3 SREM, F6", "Uu n78", u["fc_ghz"],
             u["ue_tx_dbm"], u["ue_ant_dbi"], u["gnb_ant_dbi"], u["gnb_nf_db"], u["misc_loss_db"],
             20 * prb_uu, u["ul_fraction"], 1e6,
             lambda d: prop.umi_nlos(d, u["fc_ghz"], u["h_gnb_m"], u["h_ue_m"]),
             prop.UMI_SIGMA["NLOS"], u["interference_margin_db"], "1 Mbit/s on 20 PRB"),
        Link("Junction uplink, 4 raw video streams (LOS)", "F4 if sent over radio", "Uu n78",
             u["fc_ghz"], u["ue_tx_dbm"], 6.0, u["gnb_ant_dbi"], u["gnb_nf_db"], u["misc_loss_db"],
             u["n_prb"] * prb_uu, u["ul_fraction"], 40e6,
             lambda d: prop.umi_los(d, u["fc_ghz"], u["h_gnb_m"], 3.0),
             prop.UMI_SIGMA["LOS"], u["interference_margin_db"], "40 Mbit/s, full carrier"),
        Link("Junction uplink, object lists (LOS)", "F4 after edge analytics", "Uu n78",
             u["fc_ghz"], u["ue_tx_dbm"], 6.0, u["gnb_ant_dbi"], u["gnb_nf_db"], u["misc_loss_db"],
             20 * prb_uu, u["ul_fraction"], 1e6,
             lambda d: prop.umi_los(d, u["fc_ghz"], u["h_gnb_m"], 3.0),
             prop.UMI_SIGMA["LOS"], u["interference_margin_db"], "1 Mbit/s on 20 PRB"),
        Link("V2N downlink, small cell to vehicle (NLOS)", "F2 over Uu, F3 SSEM", "Uu n78",
             u["fc_ghz"], u["gnb_tx_dbm"], u["gnb_ant_dbi"], u["ue_ant_dbi"], u["ue_nf_db"],
             u["misc_loss_db"], u["n_prb"] * prb_uu, u["dl_fraction"], 10e6,
             lambda d: prop.umi_nlos(d, u["fc_ghz"], u["h_gnb_m"], u["h_ue_m"]),
             prop.UMI_SIGMA["NLOS"], u["interference_margin_db"], "10 Mbit/s, full carrier"),
    ]
    return links


def cell_capacity_note():
    """Why raw video does not go over the radio: it is a capacity problem, not a range one."""
    u = P.UU
    prb_hz = 12 * u["scs_khz"] * 1e3
    L = [l for l in build_links() if l.name.startswith("Junction uplink, 4 raw")][0]
    out = ["## Uplink capacity of one n78 small cell (shared by about 3 junctions)", ""]
    for d in (50, 150):
        shadow, intf = L.margins_db()
        se = float(se_from_snr(L.snr_db(d) - intf))
        cap = se * u["n_prb"] * prb_hz * u["ul_fraction"] / 1e6
        out.append(f"* Whole-carrier uplink at {d} m: SE {se:.2f} bit/s/Hz -> {cap:.0f} Mbit/s for the cell.")
    out.append("* Raw video from 3 junctions x 4 cameras x 10 Mbit/s = 120 Mbit/s: about the whole "
               "cell uplink even in these ideal single-user conditions, leaving nothing for vehicles. Object lists (~1 Mbit/s per junction) "
               "use a few percent.")
    return "\n".join(out)


def main():
    RES.mkdir(exist_ok=True)
    FIG.mkdir(exist_ok=True)
    links = build_links()
    need_m = P.REQUIRED_RANGE_S * 2 * P.URBAN_SPEED_KMH / 3.6   # two cars closing at 50 km/h

    rows = []
    for L in links:
        shadow, intf = L.margins_db()
        rows.append(dict(
            link=L.name, flows=L.flows, radio=L.radio,
            eirp_dbm=round(L.eirp_dbm(), 1), rx_gain_dbi=L.rx_gain_dbi,
            alloc_mhz=round(L.alloc_hz / 1e6, 2), noise_dbm=round(L.noise_dbm(), 1),
            target_mbps=round(L.target_bps / 1e6, 2), required_se=round(L.required_se(), 2),
            required_snr_db=round(L.required_snr_db(), 1),
            shadow_margin_db=round(shadow, 1), interference_margin_db=intf,
            max_pathloss_db=round(L.max_pathloss_db(), 1),
            snr_at_150m_db=round(float(L.snr_db(150.0)), 1),
            max_range_m=(">1000" if L.max_range_m() >= 999 else round(L.max_range_m())),
            note=L.note))

    with open(RES / "link_budget.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

    hdr = ["Link", "Flows", "EIRP dBm", "BW MHz", "Noise dBm", "Req. SNR dB",
           "Margins dB", "Max PL dB", "SNR @150 m", "Max range m"]
    lines = ["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
    for r in rows:
        lines.append("| " + " | ".join(str(x) for x in [
            r["link"], r["flows"], r["eirp_dbm"], r["alloc_mhz"], r["noise_dbm"],
            r["required_snr_db"], f'{r["shadow_margin_db"]} + {r["interference_margin_db"]}',
            r["max_pathloss_db"], r["snr_at_150m_db"], r["max_range_m"]]) + " |")
    alloc, rate, nsub = pc5_alloc()
    text = [
        "# Link budget results",
        "",
        f"PC5 message: {P.MSG_BYTES} B + {P.SECURITY_BYTES} B security, sent in one "
        f"{P.PC5['slot_ms']} ms slot on {nsub} subchannels ({alloc/1e6:.1f} MHz): "
        f"{rate/1e6:.2f} Mbit/s while transmitting.",
        f"Required range (TS 22.185, 4 s at a 100 km/h closing speed): {need_m:.0f} m.",
        f"Edge reliability {P.EDGE_RELIABILITY:.0%} (shadowing margin = "
        f"{norm.ppf(P.EDGE_RELIABILITY):.2f} sigma).",
        "",
        *lines,
        "",
        "Ranges are capped at 1 km: beyond that the limit is interference and channel load, "
        "not noise (see sidelink_load.py).",
        "",
        cell_capacity_note(),
        "",
    ]
    (RES / "link_budget.md").write_text("\n".join(text))
    print("\n".join(text))
    make_figures(links, need_m)


def make_figures(links, need_m):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from style import apply_style, PALETTE
    apply_style()
    d = np.linspace(10, 1000, 600)

    # 1. path-loss models
    fig, ax = plt.subplots(figsize=(7, 4.2))
    p, u = P.PC5, P.UU
    curves = [
        ("V2V LOS, 5.9 GHz (TR 37.885)", prop.v2v_los(d, 5.9)),
        ("V2V NLOS, 5.9 GHz (TR 37.885)", prop.v2v_nlos(d, 5.9)),
        ("Vehicle-RSU LOS, 5.9 GHz (UMi)", prop.umi_los(d, 5.9, p["h_rsu_m"], 1.5)),
        ("Vehicle-small cell LOS, 3.5 GHz (UMi)", prop.umi_los(d, 3.5, u["h_gnb_m"], 1.5)),
        ("Vehicle-small cell NLOS, 3.5 GHz (UMi)", prop.umi_nlos(d, 3.5, u["h_gnb_m"], 1.5)),
    ]
    for (lab, y), c in zip(curves, PALETTE):
        ax.plot(d, y, label=lab, color=c, lw=2)
    ax.set_xscale("log")
    ax.set_xlabel("Distance (m)")
    ax.set_ylabel("Path loss (dB)")
    ax.set_title("Path loss models used in the link budget")
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "lb_pathloss.png", dpi=200)
    plt.close(fig)

    # 2. SNR margin vs distance for PC5 links
    fig, ax = plt.subplots(figsize=(7, 4.2))
    pc5 = [L for L in links if L.radio.startswith("PC5")]
    for L, c in zip(pc5, PALETTE):
        shadow, intf = L.margins_db()
        margin = L.snr_db(d) - L.required_snr_db() - shadow - intf
        ax.plot(d, margin, label=L.name, color=c, lw=2)
    ax.axhline(0, color="0.3", lw=1)
    ax.axvline(need_m, color="0.3", lw=1, ls="--")
    ax.text(need_m * 1.03, ax.get_ylim()[1] * 0.9, f"required\n{need_m:.0f} m", fontsize=8)
    ax.axvline(P.BLOCK_PITCH_M, color="0.6", lw=1, ls=":")
    ax.text(P.BLOCK_PITCH_M * 1.03, ax.get_ylim()[0] * 0.9 + 5, "one block\n133 m", fontsize=8)
    ax.set_xscale("log")
    ax.set_xlabel("Distance (m)")
    ax.set_ylabel("Link margin (dB), >0 = link closes")
    ax.set_title("PC5 sidelink at 5.9 GHz: margin for one 400 B message")
    ax.legend(fontsize=7.5, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "lb_pc5_margin.png", dpi=200)
    plt.close(fig)

    # 3. Uu achievable rate vs distance
    fig, ax = plt.subplots(figsize=(7, 4.2))
    uu = [L for L in links if L.radio.startswith("Uu")]
    for L, c in zip(uu, PALETTE):
        shadow, intf = L.margins_db()
        rate = se_from_snr(L.snr_db(d) - shadow - intf) * L.alloc_hz * L.duty / 1e6
        ax.plot(d, rate, label=f"{L.name} [{L.note}]", color=c, lw=2)
        ax.axhline(L.target_bps / 1e6, color=c, lw=0.8, ls=":")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Distance to small cell (m)")
    ax.set_ylabel("Achievable rate at 90% edge (Mbit/s)")
    ax.set_title("Uu on n78: rate vs distance (dotted = what the flow needs)")
    ax.legend(fontsize=7, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "lb_uu_rate.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
