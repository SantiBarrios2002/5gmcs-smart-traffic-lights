"""Monte Carlo of a southbound bus on Carrer Balmes (Diagonal -> Gran Via), 11 signals.

Compares the signal delay per corridor trip with
  1. no priority,
  2. priority from a loop detector near the stop line (short warning), and
  3. priority from a V2X request sent over Uu/PC5 (long warning, known before the bus arrives),
using two standard transit-signal-priority actions: green extension and early green.

It is a deliberately simple model to sanity-check the NPV model's assumed 20% bus delay
reduction. It ignores queues of cars in front of the bus and the cost to cross streets.

Run:  python src/bus_priority_sim.py  -> results/bus_priority.md, figures/bus_*.png
"""
from pathlib import Path

import numpy as np

import params as P

ROOT = Path(__file__).resolve().parents[1]
RES, FIG = ROOT / "results", ROOT / "figures"

CYCLE = 90.0            # ASSUM s, typical Eixample cycle
GREEN = 50.0            # ASSUM s green for Balmes
INTERGREEN = 5.0        # ASSUM amber + all-red
MIN_CROSS_GREEN = 20.0  # ASSUM cross-street minimum green (pedestrian crossing)
WAVE_KMH = 30.0         # ASSUM green-wave speed set for cars
BUS_KMH = 20.0          # ASSUM bus cruise speed between stops
STOPS_BEFORE = {2, 4, 6, 8}  # ASSUM near-side stops before these junctions (index from north)
DWELL_MEAN, DWELL_SD = 25.0, 10.0   # ASSUM s
MAX_EXT = 10.0          # ASSUM s maximum green extension
MAX_EARLY = 10.0        # ASSUM s maximum red truncation
LOOP_LEAD = 6.0         # ASSUM s warning from a loop ~35 m upstream
V2X_LEAD = 30.0         # ASSUM s warning from the V2X request (report scenario "30 s upstream")
DECISION_LEAD = INTERGREEN  # need this much notice to end the cross-street green
N_TRIPS = 20000
# DATA Open Data BCN signal inventory: a bus tag detector (DetteletagBUS, 2014) at Balmes/Diagonal,
# so the business-as-usual case already has loop-type priority at that junction (index 0 from north).
PRIORITY_TODAY = {0}

RNG = np.random.default_rng(7)


def junction_positions():
    gaps = list(reversed(P.JUNCTION_GAPS_M))  # north (Diagonal) to south (Gran Via)
    return np.concatenate([[0.0], np.cumsum(gaps)])


def trip(mode, start, dwell):
    pos = junction_positions()
    offsets = pos / (WAVE_KMH / 3.6)
    v = BUS_KMH / 3.6
    t, delay, last_x, k = start, 0.0, 0.0, 0
    last_departure = start
    for j, x in enumerate(pos):
        t += (x - last_x) / v
        if j in STOPS_BEFORE:
            t += dwell[k]
            k += 1
            last_departure = t       # prediction is only reliable after the dwell
        last_x = x
        phase = (t - offsets[j]) % CYCLE        # 0..GREEN is green
        if phase < GREEN:
            continue
        jmode = "loop" if (mode == "today" and j in PRIORITY_TODAY) else ("none" if mode == "today" else mode)
        lead = {"none": 0.0, "loop": LOOP_LEAD,
                "v2x": min(V2X_LEAD, t - last_departure + LOOP_LEAD)}[jmode]
        if jmode == "none":
            wait = CYCLE - phase
        else:
            late = phase - GREEN
            # green extension: decided before the green ends
            if late <= min(MAX_EXT, lead):
                wait = 0.0
            else:
                # early green: cross street has had red_start + intergreen + its min green
                normal_wait = CYCLE - phase
                earliest = INTERGREEN + MIN_CROSS_GREEN + INTERGREEN  # from Balmes green end
                cut = min(MAX_EARLY, (CYCLE - GREEN) - earliest)
                new_wait = max(normal_wait - cut, 0.0)
                # needs DECISION_LEAD notice before the new green
                known_at = -lead                      # relative to bus arrival (t = 0)
                if known_at > new_wait - DECISION_LEAD:
                    new_wait = min(normal_wait, known_at + DECISION_LEAD)
                wait = max(new_wait, 0.0)
        delay += wait
        t += wait
    return delay


def sensitivity(starts, dwells):
    """How much V2X adds over loops as the loop warning and the allowed extension change."""
    global LOOP_LEAD, MAX_EXT, MAX_EARLY
    base = (LOOP_LEAD, MAX_EXT, MAX_EARLY)

    def means():
        return [np.mean([trip(m, s, d) for s, d in zip(starts, dwells)]) for m in ("loop", "v2x")]

    rows = ["", "## Sensitivity of the V2X gain over loop priority", "",
            "| Case | Loop priority (s) | V2X priority (s) | V2X gain (s) |", "|---|---|---|---|"]
    cases = [(f"Loop warning {lead:.0f} s" + (" (base)" if lead == base[0] else ""), lead, base[1])
             for lead in (4.0, 6.0, 10.0, 15.0)]
    cases.append((f"Loop warning {base[0]:.0f} s, extension and early green up to 15 s", base[0], 15.0))
    for label, lead, cap in cases:
        LOOP_LEAD, MAX_EXT, MAX_EARLY = lead, cap, cap
        loop, v2x = means()
        rows.append(f"| {label} | {loop:.1f} | {v2x:.1f} | {loop - v2x:.1f} |")
    LOOP_LEAD, MAX_EXT, MAX_EARLY = base
    return rows


def main():
    RES.mkdir(exist_ok=True)
    FIG.mkdir(exist_ok=True)
    starts = RNG.uniform(0, CYCLE, N_TRIPS)
    dwells = np.clip(RNG.normal(DWELL_MEAN, DWELL_SD, (N_TRIPS, len(STOPS_BEFORE))), 5, None)
    res = {m: np.array([trip(m, s, d) for s, d in zip(starts, dwells)])
           for m in ("none", "today", "loop", "v2x")}
    base = res["today"].mean()
    lines = ["# Bus priority on Carrer Balmes (signal delay per southbound trip)", "",
             "| Mode | Mean delay (s) | 90th pct (s) | Reduction vs today |", "|---|---|---|---|"]
    for m, lab in [("none", "No priority anywhere"), ("today", "Today: priority only at Diagonal"), ("loop", "Loop detector priority"),
                   ("v2x", "V2X priority")]:
        r = res[m]
        lines.append(f"| {lab} | {r.mean():.1f} | {np.percentile(r, 90):.1f} | "
                     f"{100 * (1 - r.mean() / base):.0f}% |")
    lines += ["", f"Assumptions: cycle {CYCLE:.0f} s, Balmes green {GREEN:.0f} s, green wave "
              f"{WAVE_KMH:.0f} km/h, bus {BUS_KMH:.0f} km/h, {len(STOPS_BEFORE)} stops with "
              f"{DWELL_MEAN:.0f}±{DWELL_SD:.0f} s dwell, extension ≤{MAX_EXT:.0f} s, "
              f"early green ≤{MAX_EARLY:.0f} s, loop warning {LOOP_LEAD:.0f} s, V2X warning "
              f"up to {V2X_LEAD:.0f} s.",
              "The NPV model uses the savings against today from the rows above "
              "(signal delay only, no queues)."]
    lines += sensitivity(starts, dwells)
    text = "\n".join(lines)
    (RES / "bus_priority.md").write_text(text)
    print(text)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from style import apply_style, PALETTE
    apply_style()
    fig, ax = plt.subplots(figsize=(7, 3.8))
    bins = np.arange(0, res["none"].max() + 10, 10)
    for (m, lab), c in zip([("today", "Today: detector at Diagonal only"), ("loop", "Loop priority"),
                            ("v2x", "V2X priority")], PALETTE):
        ax.hist(res[m], bins=bins, histtype="step", lw=2, color=c,
                label=f"{lab} (mean {res[m].mean():.0f} s)", density=True)
    ax.set_xlabel("Signal delay per corridor trip (s)")
    ax.set_ylabel("Share of trips")
    ax.set_title("Southbound bus on Balmes, 11 signals: Monte Carlo")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "bus_priority_delay.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
