"""End-to-end latency budget per flow, and the ambulance pre-emption timeline.

Each component is an ASSUMPTION (typical values) unless marked; the point is to show where
the time goes and how much margin each flow keeps against its 3GPP requirement.

Run:  python src/latency_budget.py  -> results/latency_budget.md, figures/lat_*.png
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES, FIG = ROOT / "results", ROOT / "figures"

# (component, ms). Worst-case-ish values, not means.
FLOWS = {
    "F1 vehicle status, PC5 (V2I)": dict(req=100, parts=[
        ("Encode CAM + sign (TS 103 097)", 5),
        ("Sidelink Mode 2 resource wait", 20),
        ("Air time (1 slot)", 0.5),
        ("RSU verify signature", 5),
        ("Junction edge fusion", 20),
    ]),
    "F2 SPaT broadcast, PC5 (I2V)": dict(req=100, parts=[
        ("Controller state to RSU (Ethernet)", 10),
        ("Encode SPATEM + sign", 5),
        ("Sidelink resource wait", 20),
        ("Air time (1 slot)", 0.5),
        ("Vehicle verify + HMI", 10),
    ]),
    "F3 priority request, Uu (V2N)": dict(req=1000, target=500, parts=[
        ("Encode SREM + sign", 5),
        ("Wait for UL slot (configured grant, DDDSU = 2.5 ms)", 2.5),
        ("Air time + 2 HARQ retransmissions", 7.5),
        ("gNB to edge UPF (local breakout)", 2),
        ("AMQP broker to corridor app", 5),
        ("Corridor priority logic", 20),
        ("Corridor edge to junction edge (fibre)", 2),
        ("Junction edge to controller (UNE 135401 / vendor)", 100),
        ("SSEM status back to the vehicle", 20),
    ]),
    # Same worst-case controller hop as in F3 (100 ms); the 200 ms target is our assumption.
    "F5 control loop, wired": dict(req=200, target=200, parts=[
        ("Optimiser decision", 30),
        ("Command to controller (UNE 135401 / vendor)", 100),
        ("Controller acknowledges", 20),
    ]),
}


def main():
    RES.mkdir(exist_ok=True)
    FIG.mkdir(exist_ok=True)
    out = ["# Latency budget per flow", ""]
    for name, f in FLOWS.items():
        tot = sum(ms for _, ms in f["parts"])
        lim = f.get("target", f["req"])
        out.append(f"## {name}: {tot:.1f} ms of {lim} ms "
                   f"({'design target' if 'target' in f else '3GPP requirement'})")
        for comp, ms in f["parts"]:
            out.append(f"* {comp}: {ms} ms")
        out.append("")
    out += ambulance_timeline()
    text = "\n".join(out)
    (RES / "latency_budget.md").write_text(text)
    print(text)
    figure()


PED_MIN_GREEN_S = 20.0  # ASSUM cross-street minimum green with a pedestrian crossing (as in bus_priority_sim.py)


def ambulance_timeline(distance_m=500.0, speed_kmh=50.0, amber_s=3.0, all_red_s=2.0,
                       min_green_s=7.0):
    v = speed_kmh / 3.6
    arrive = distance_m / v
    req = sum(ms for _, ms in FLOWS["F3 priority request, Uu (V2N)"]["parts"]) / 1000
    worst_clear = req + min_green_s + amber_s + all_red_s
    return [
        "## Ambulance pre-emption timeline",
        f"* Request sent {distance_m:.0f} m before the junction at {speed_kmh:.0f} km/h: "
        f"arrives in {arrive:.1f} s.",
        f"* Network + decision: {req:.2f} s.",
        f"* Worst case the cross street just got green: minimum green {min_green_s} s, "
        f"amber {amber_s} s, all-red {all_red_s} s.",
        f"* Junction clear for the ambulance after at most {worst_clear:.1f} s, "
        f"{arrive - worst_clear:.1f} s before it arrives.",
        f"* The signal timings dominate; the network is {100 * req / worst_clear:.0f}% of it.",
        f"* With the {PED_MIN_GREEN_S:.0f} s pedestrian minimum green used in bus_priority_sim.py the "
        f"junction clears after {req + PED_MIN_GREEN_S + amber_s + all_red_s:.1f} s, still "
        f"{arrive - (req + PED_MIN_GREEN_S + amber_s + all_red_s):.1f} s before it arrives.",
        "",
    ]


def figure():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from style import apply_style, PALETTE
    apply_style()
    fig, ax = plt.subplots(figsize=(8, 3.4))
    names = list(FLOWS)
    for i, n in enumerate(names):
        left = 0
        f = FLOWS[n]
        lim = f.get("target", f["req"])
        for j, (comp, ms) in enumerate(f["parts"]):
            ax.barh(i, ms / lim * 100, left=left, color=PALETTE[j % len(PALETTE)],
                    edgecolor="white", height=0.6)
            left += ms / lim * 100
        ax.text(left + 1, i, f"{left:.0f}% of {lim} ms", va="center", fontsize=8)
    ax.axvline(100, color="0.3", lw=1)
    ax.set_yticks(range(len(names)), names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 130)
    ax.set_xlabel("Share of the latency budget used (%)")
    ax.set_title("Where the time goes, per flow")
    fig.tight_layout()
    fig.savefig(FIG / "lat_budget.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
