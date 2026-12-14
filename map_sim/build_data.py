"""Write map_sim/web/data.js: OSM corridor geometry + the bus priority model's parameters.

The page and the video read everything from data.js, so the signal timings, bus speed, stops,
priority limits and Monte Carlo results stay the ones in src/ and results/.

Run:  python map_sim/build_data.py
"""
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))

import bus_priority_sim as B  # noqa: E402
import params as P  # noqa: E402
import osm  # noqa: E402

# The 11 signalised junctions, north to south, as named in OpenStreetMap, with the cross-street
# direction of travel recorded in docs/TBD_findings.md (OSM, 9 Dec 2026): "B" one-way towards the
# Besòs, "L" one-way towards the Llobregat, "2" two-way.
JUNCTIONS = [
    ("Diagonal", ["Avinguda Diagonal"], "2"),
    ("París", ["Carrer de París"], "B"),
    ("Còrsega", ["Carrer de Còrsega"], "L"),
    ("Rosselló", ["Carrer del Rosselló"], "B"),
    ("Provença", ["Carrer de Provença"], "L"),
    ("Mallorca", ["Carrer de Mallorca"], "L"),
    ("València", ["Carrer de València"], "B"),
    ("Aragó", ["Carrer d'Aragó"], "L"),
    ("Consell de Cent", ["Carrer del Consell de Cent"], "B"),
    ("Diputació", ["Carrer de la Diputació"], "L"),
    ("Gran Via", ["Gran Via de les Corts Catalanes"], "2"),
]
# Report 4.3: one small cell every three junctions (~400 m apart), line of sight along Balmes.
SMALL_CELLS = [1, 4, 7, 10]
STOP_LINE_SETBACK_M = 11.0   # stop line to junction centre (half of a 20 m Eixample street + 1 m)


def balmes_chain(ways):
    segs = [w["pts"] for w in ways if w["name"] == "Carrer de Balmes" and w["highway"] == "secondary"]
    nxt = {tuple(p[0]): p for p in segs}
    start = (set(tuple(p[0]) for p in segs) - set(tuple(p[-1]) for p in segs)).pop()
    chain, cur = [start], start
    while cur in nxt:
        chain += [tuple(q) for q in nxt[cur][1:]]
        cur = chain[-1]
    return chain


def chainage(chain):
    c = [0.0]
    for a, b in zip(chain, chain[1:]):
        c.append(c[-1] + math.dist(a, b))
    return c


def seg_intersect(p1, p2, p3, p4):
    d = (p2[0] - p1[0]) * (p4[1] - p3[1]) - (p2[1] - p1[1]) * (p4[0] - p3[0])
    if d == 0:
        return None
    t = ((p3[0] - p1[0]) * (p4[1] - p3[1]) - (p3[1] - p1[1]) * (p4[0] - p3[0])) / d
    u = ((p3[0] - p1[0]) * (p2[1] - p1[1]) - (p3[1] - p1[1]) * (p2[0] - p1[0])) / d
    if -0.02 <= t <= 1.02 and -0.02 <= u <= 1.02:
        return t, (p4[0] - p3[0], p4[1] - p3[1])
    return None


def junctions(ways, chain, cum):
    """Chainage of each junction along Balmes and the cross street's direction of travel."""
    a, b = chain[0], chain[-1]
    L = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L     # Balmes, towards the sea
    besos = (-uy, ux)                                 # Eixample streets are square to Balmes
    out = []
    for label, names, way in JUNCTIONS:
        hits = []
        for w in ways:
            if w["name"] not in names:
                continue
            for i in range(len(chain) - 1):
                for p, q in zip(w["pts"], w["pts"][1:]):
                    r = seg_intersect(chain[i], chain[i + 1], p, q)
                    if r:
                        e = (w["pts"][-1][0] - w["pts"][0][0], w["pts"][-1][1] - w["pts"][0][1])
                        hits.append((cum[i] + r[0] * (cum[i + 1] - cum[i]), e))
        s = sum(h[0] for h in hits) / len(hits)   # Consell de Cent and Gran Via: several carriageways
        if label == "Diagonal":                   # not square to the grid: take OSM's direction
            e = max((h[1] for h in hits), key=lambda e: math.hypot(*e))
            n = math.hypot(*e)
            d = (e[0] / n, e[1] / n)
        else:
            d = besos if way in "B2" else (-besos[0], -besos[1])
        out.append(dict(name=label, s=round(s, 1), cross_dir=[round(d[0], 4), round(d[1], 4)],
                        cross_oneway=way != "2"))
    return out


def mc_results():
    text = (ROOT / "results" / "bus_priority.md").read_text(encoding="utf-8")
    rows = {}
    for lab, key in [("No priority anywhere", "none"), ("Today", "today"),
                     ("Loop detector priority", "loop"), ("V2X priority", "v2x")]:
        m = re.search(r"\| " + re.escape(lab) + r"[^|]*\| ([\d.]+) \| ([\d.]+) \|", text)
        rows[key] = dict(mean=float(m.group(1)), p90=float(m.group(2)))
    return rows


def latency_results():
    text = (ROOT / "results" / "latency_budget.md").read_text(encoding="utf-8")
    return {f.lower() + "_ms": float(re.search(r"## " + f + r" [^:]*: ([\d.]+) ms", text).group(1))
            for f in ("F1", "F2", "F3")}


def featured_trip(mc):
    """The Monte Carlo trip (same seed as bus_priority_sim.py) closest to both mean delays."""
    rng = __import__("numpy").random.default_rng(7)
    starts = rng.uniform(0, B.CYCLE, B.N_TRIPS)
    dwells = rng.normal(B.DWELL_MEAN, B.DWELL_SD, (B.N_TRIPS, len(B.STOPS_BEFORE))).clip(5, None)
    best = None
    for i in range(2000):
        d = [B.trip(m, starts[i], dwells[i]) for m in ("today", "v2x")]
        err = abs(d[0] - mc["today"]["mean"]) + abs(d[1] - mc["v2x"]["mean"])
        if best is None or err < best[0]:
            best = (err, i, d)
    _, i, d = best
    return dict(index=int(i), start=float(starts[i]), dwell=[float(x) for x in dwells[i]],
                delay_today=float(d[0]), delay_v2x=float(d[1]))


def main():
    ways, signals = osm.load()
    chain = balmes_chain(ways)
    cum = chainage(chain)
    J = junctions(ways, chain, cum)
    model = dict(
        CYCLE=B.CYCLE, GREEN=B.GREEN, INTERGREEN=B.INTERGREEN, MIN_CROSS_GREEN=B.MIN_CROSS_GREEN,
        WAVE_KMH=B.WAVE_KMH, BUS_KMH=B.BUS_KMH, STOPS_BEFORE=sorted(B.STOPS_BEFORE),
        DWELL_MEAN=B.DWELL_MEAN, DWELL_SD=B.DWELL_SD, MAX_EXT=B.MAX_EXT, MAX_EARLY=B.MAX_EARLY,
        LOOP_LEAD=B.LOOP_LEAD, V2X_LEAD=B.V2X_LEAD, DECISION_LEAD=B.DECISION_LEAD,
        PRIORITY_TODAY=sorted(B.PRIORITY_TODAY), N_TRIPS=B.N_TRIPS,
        JUNCTION_X=[float(x) for x in B.junction_positions()],
        AMBER=3.0, ALL_RED=2.0,   # latency_budget.py ambulance timeline: amber 3 s + all-red 2 s
    )
    mc = mc_results()
    data = dict(
        source="OpenStreetMap contributors (ODbL), API 0.6 map call, read 9 Dec 2026",
        origin=dict(lon0=osm.LON0, lat0=osm.LAT0, kx=osm.KX, ky=osm.KY),
        ways=[dict(n=w["name"], h=w["highway"], o=w["oneway"], l=w["lanes"], p=w["pts"])
              for w in ways],
        signals=signals,
        balmes=dict(chain=chain, s=[round(c, 2) for c in cum]),
        junctions=J,
        small_cells=SMALL_CELLS,
        stop_line_setback=STOP_LINE_SETBACK_M,
        model=model,
        mc=mc,
        featured=featured_trip(mc),
        latency=latency_results(),
    )
    out = HERE / "web" / "data.js"
    out.write_text("// Generated by map_sim/build_data.py. Do not edit.\nwindow.BALMES = "
                   + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    gaps = [J[i + 1]["s"] - J[i]["s"] for i in range(len(J) - 1)]
    print("OSM junction gaps N->S (m):", [round(g) for g in gaps], "sum", round(sum(gaps)))
    print("Model gaps N->S (m):       ", list(reversed(P.JUNCTION_GAPS_M)), "sum",
          sum(P.JUNCTION_GAPS_M))
    print("featured trip:", data["featured"])
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
