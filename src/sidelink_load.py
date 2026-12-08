"""PC5 sidelink channel load around one RSU on Carrer Balmes.

Question it answers: how many vehicles can share one 20 MHz sidelink channel at 10 Hz,
and what does congestion control (DCC) have to do when the street is jammed?

Model (analytic, no packet-level simulation):
  * capacity = slots per second x messages per slot, from the PRB grid and the MCS;
  * channel busy ratio CBR = offered messages / capacity (the share of resources in use);
  * DCC lowers each vehicle's rate so that CBR stays at or below CBR_TARGET, never below
    1 Hz (the ETSI CAM minimum). Above that point the channel is overloaded.

Run:  python src/sidelink_load.py  -> results/sidelink_load.md, figures/sl_*.png
"""
import math
from pathlib import Path

import numpy as np

import params as P

ROOT = Path(__file__).resolve().parents[1]
RES, FIG = ROOT / "results", ROOT / "figures"

CBR_TARGET = 0.65      # ASSUM typical DCC target (ETSI TS 103 574 uses CBR-based limits)
RANGE_M = 300.0        # ASSUM urban sidelink range used in the report
JAM_SPACING_M = 7.0    # ASSUM
LANE_KM_PER_KM2 = 50.0 # ASSUM Eixample grid (report section 3.4)

MCS = {                # bits per data resource element (code rate x modulation order)
    "QPSK 1/2": 1.0,
    "16QAM 1/2": 2.0,
}


def capacity_msgs_per_s(bits_per_re):
    p = P.PC5
    bits = (P.MSG_BYTES + P.SECURITY_BYTES) * 8 + 24
    prb_needed = math.ceil(bits / (p["data_re_per_prb"] * bits_per_re))
    sub_needed = math.ceil(prb_needed / p["subchannel_prb"])
    sub_per_slot = p["n_prb"] // p["subchannel_prb"]
    msgs_per_slot = sub_per_slot // sub_needed
    slots_per_s = 1000 / p["slot_ms"]
    return msgs_per_slot * slots_per_s, prb_needed, sub_needed, msgs_per_slot


def vehicles_in_range(penetration, jam_share=1.0):
    area = math.pi * (RANGE_M / 1000) ** 2
    jam_density = LANE_KM_PER_KM2 * 1000 / JAM_SPACING_M
    return jam_density * area * jam_share * penetration


def main():
    RES.mkdir(exist_ok=True)
    FIG.mkdir(exist_ok=True)
    lines = ["# Sidelink channel load (one 20 MHz PC5 channel)", ""]
    full = vehicles_in_range(1.0)
    lines.append(f"Vehicles within {RANGE_M:.0f} m at full jam, 100% equipped: {full:.0f}")
    lines.append("")
    lines.append("| MCS | PRB per msg | Subchannels per msg | Msgs per slot | Capacity (msg/s) "
                 "| Useful Mbit/s | Vehicles at 10 Hz | Vehicles at 1 Hz |")
    lines.append("|---|---|---|---|---|---|---|---|")
    caps = {}
    for name, b in MCS.items():
        cap, prb, sub, mps = capacity_msgs_per_s(b)
        caps[name] = cap
        mbps = cap * (P.MSG_BYTES + P.SECURITY_BYTES) * 8 / 1e6
        lines.append(f"| {name} | {prb} | {sub} | {mps} | {cap:.0f} | {mbps:.1f} | "
                     f"{CBR_TARGET * cap / 10:.0f} | {CBR_TARGET * cap / 1:.0f} |")
    lines.append("")
    lines.append(f"Vehicles columns: how many fit at CBR {CBR_TARGET}.")
    lines.append("")
    lines.append("| Scenario | Vehicles in range | CBR at 10 Hz (QPSK) | DCC rate (QPSK) "
                 "| CBR at 10 Hz (16QAM) | DCC rate (16QAM) |")
    lines.append("|---|---|---|---|---|---|")
    scen = [("Free flow, 30% equipped", 0.3, 0.15), ("Peak, 30% equipped", 0.3, 0.5),
            ("Jam, 30% equipped", 0.3, 1.0), ("Peak, 100% equipped", 1.0, 0.5),
            ("Jam, 100% equipped", 1.0, 1.0)]
    for lab, pen, js in scen:
        n = vehicles_in_range(pen, js)
        row = [lab, f"{n:.0f}"]
        for name in MCS:
            cap = caps[name]
            cbr = n * 10 / cap
            rate = min(10.0, CBR_TARGET * cap / n)
            rtxt = f"{rate:.1f} Hz" if rate >= 1 else f"overload ({rate:.2f} Hz needed)"
            row += [f"{cbr:.2f}", rtxt]
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    lines.append("Reading: CBR above 1 means more messages are offered than the channel can carry. "
                 "Jam share = share of the full-jam density present (0.15 free flow, 0.5 peak, 1 jam).")
    text = "\n".join(lines)
    (RES / "sidelink_load.md").write_text(text)
    print(text)
    figures(caps)


def figures(caps):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from style import apply_style, PALETTE
    apply_style()
    n = np.linspace(1, 2200, 500)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4))
    for (name, cap), c in zip(caps.items(), PALETTE):
        a1.plot(n, n * 10 / cap, color=c, lw=2, label=f"{name}, everyone at 10 Hz")
        rate = np.clip(CBR_TARGET * cap / n, None, 10)
        cbr = n * np.maximum(rate, 1) / cap
        a1.plot(n, cbr, color=c, lw=2, ls="--", label=f"{name}, with DCC")
        a2.plot(n, rate, color=c, lw=2, label=name)
    a1.axhline(1, color="0.3", lw=1)
    a1.axhline(CBR_TARGET, color="0.5", lw=1, ls=":")
    a1.text(30, CBR_TARGET + 0.05, f"DCC target {CBR_TARGET}", fontsize=8)
    a1.set_ylim(0, 4)
    a1.set_xlabel("Equipped vehicles within 300 m")
    a1.set_ylabel("Channel busy ratio")
    a1.set_title("Offered load on one 20 MHz channel")
    a1.legend(fontsize=7, frameon=False)
    for pen, lab in [(0.3, "jam, 30%"), (1.0, "jam, 100%")]:
        x = vehicles_in_range(pen)
        for ax in (a1, a2):
            ax.axvline(x, color="0.7", lw=1, ls=":")
        a1.text(x + 15, 3.6, lab, fontsize=8)
    a2.axhline(1, color="0.3", lw=1)
    a2.text(30, 1.1, "1 Hz floor (ETSI CAM minimum)", fontsize=8)
    a2.set_yscale("log")
    a2.set_xlabel("Equipped vehicles within 300 m")
    a2.set_ylabel("Message rate DCC allows (Hz)")
    a2.set_title("What congestion control has to do")
    a2.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "sl_channel_load.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
