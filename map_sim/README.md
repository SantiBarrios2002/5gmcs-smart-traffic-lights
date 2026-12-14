# Map simulation: Balmes bus priority on the real street map

The same southbound bus trip, Diagonal → Gran Via, drawn twice on the OpenStreetMap geometry of
Carrer de Balmes: on top with today's signals (fixed green wave, bus detector at Diagonal only),
below with 5G priority (the bus sends a priority request over Uu up to 30 s ahead; the junction
holds its green or ends the cross-street green early). Each scenario has a corridor overview and a
zoomed view that follows the bus.

| File | What it is |
|---|---|
| `web/index.html` | Interactive page: play, speed, scrub, *Random trip*, *Typical trip*. Open it in a browser, no server or internet needed. |
| `out/BalmesMapSim.mp4` | 61 s video for the slides (1920×1080, 30 fps, 8× real time), and `_cover.png` for its poster frame. |
| `web/model.js` | Line-by-line JavaScript port of `trip()` in `src/bus_priority_sim.py`, plus the signal plan with the priority actions painted in. |
| `check_model.py` | Runs the 20,000-trip Monte Carlo in Python and in `model.js` on the same draws and compares them trip by trip. |
| `build_data.py` | Writes `web/data.js`: OSM geometry, junction positions, the model parameters, the Monte Carlo means from `results/bus_priority.md`, the request latency from `results/latency_budget.md`, and the "typical trip" shown by default. |
| `data/osm_corridor.txt` | OpenStreetMap extract: streets within ~320 m of Balmes and the traffic-signal nodes on it, in local metres (see `osm.py`). |
| `render_video.js` | Renders the page frame by frame into the MP4 with Playwright and ffmpeg. |

## Same numbers as the report

Nothing in the page is tuned for the picture. Cycle, greens, green-wave offsets, bus speed, stops,
dwell times, priority limits and warning times all come from `bus_priority_sim.py`, and
`check_model.py` confirms the port:

```
none   Python mean   78.9 s   JS mean   78.9 s   max trip diff 9.9e-14 s
today  Python mean   76.9 s   JS mean   76.9 s   max trip diff 1.1e-13 s
loop   Python mean   26.4 s   JS mean   26.4 s   max trip diff 9.9e-14 s
v2x    Python mean   21.3 s   JS mean   21.3 s   max trip diff 9.9e-14 s
OK: the map runs the report's model
```

The default trip is the Monte Carlo trip (same seed) closest to both means: 77.1 s at red lights
today, 20.9 s with 5G, and it reaches Gran Via 56 s sooner. It shows all three outcomes of the
model: an early green that saves the whole wait (Rosselló, Aragó), one that only shortens it
because the request could only be sent after the stop (Còrsega, 19.8 s instead of 29.8 s), and a
green extension (Gran Via).

## What is drawn and where it comes from

- **Streets**: OpenStreetMap (© OpenStreetMap contributors, ODbL), API 0.6 map call, read 9 Dec 2026.
  Junction positions are where Balmes crosses each cross street in OSM. OSM's junction spacing
  (1,266 m in total) differs by a few metres per block from `params.JUNCTION_GAPS_M` (1,281 m);
  the bus is mapped junction by junction, so it is at each stop line exactly when the model says.
- **Cross-street directions**: as in `docs/TBD_findings.md` (OSM, 9 Dec 2026).
- **Signals**: Balmes green 50 s, amber 3 s, all-red 2 s, cross green 30 s, cross amber 3 s,
  all-red 2 s (90 s cycle; amber and all-red as in `latency_budget.py`). Offsets give the 30 km/h
  green wave of the model.
- **Equipment**: one RSU in the middle of each junction, one 5G small cell every three junctions,
  one corridor MEC with fibre to every controller (report, section 4). PC5 lines are the bus's CAMs
  to the next RSU; the rings are SPaT, drawn at 1 Hz (the real rate is 10 Hz). A priority request
  takes 164 ms end to end (`results/latency_budget.md`); its line is drawn over a few seconds so it
  can be seen.
- **Cars**: illustration only. Intelligent-driver-model cars (~700 veh/h on Balmes, ~250 veh/h per
  cross-street direction) obey the same signals, with the same random arrivals in both scenarios.
  They never enter the bus lane, so, as in the report, they do not delay the bus, and the cost of
  priority to cross streets is not counted.

## Rebuild

```bash
python map_sim/build_data.py          # after changing params.py or rerunning bus_priority_sim.py
python map_sim/check_model.py         # needs Node
node map_sim/render_video.js 8        # needs Playwright (Chromium) and ffmpeg
```
