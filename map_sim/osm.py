"""Read map_sim/data/osm_corridor.txt (OpenStreetMap extract, see README) into polylines.

Coordinates are local metres: x = (lon - 2.16) * 83460, y = (lat - 41.39) * 111200.
"""
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "osm_corridor.txt"
HIGHWAY = ["primary", "secondary", "tertiary", "residential", "living_street", "pedestrian"]
LON0, LAT0, KX, KY = 2.16, 41.39, 83460.0, 111200.0


def to_latlon(x, y):
    return LAT0 + y / KY, LON0 + x / KX


def load():
    lines = DATA.read_text(encoding="utf-8").splitlines()
    names = lines[0].split("|")[1:]
    signals = [tuple(map(float, p.split(","))) for p in lines[1][2:].split(";")]
    ways = []
    for ln in lines[2:]:
        if not ln.strip():
            continue
        ni, hi, ow, lanes, coords = ln.split(" ")
        c = list(map(int, coords.split(",")))
        pts = [(c[0], c[1])]
        for i in range(2, len(c), 2):
            pts.append((pts[-1][0] + c[i], pts[-1][1] + c[i + 1]))
        if len(pts) == 2 and pts[0] == pts[1]:
            continue  # area mapped as a single point after simplification
        ways.append(dict(name=names[int(ni)], highway=HIGHWAY[int(hi)], oneway=int(ow),
                         lanes=None if lanes == "-" else int(lanes), pts=pts))
    return ways, signals
