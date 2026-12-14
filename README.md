# 5GMCS Team 1: 5G smart traffic lights, calculations and animations

Scripts behind the radio-engineering numbers of the report (*5G-Enabled Smart Traffic Lights
Network*, Carrer Balmes), plus Manim animations for the final presentation.

Every parameter, with its status (SPEC / DATA / ASSUM) and source, is in `src/params.py`.
Change values there, rerun, and the tables and figures are regenerated.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt      # Manim also needs ffmpeg and pango (apt install libpango1.0-dev ffmpeg)
```

## Calculations (`src/`)

| Script | What it answers | Outputs |
|---|---|---|
| `link_budget.py` | Does each radio link close, and how far? PC5 at 5.9 GHz (V2V, V2I, I2V) and Uu on n78 (uplink, downlink, junction video). TR 38.901 UMi and TR 37.885 V2V path loss, 90% edge reliability. | `results/link_budget.md/.csv`, `figures/lb_*.png` |
| `sidelink_load.py` | How many vehicles fit on one 20 MHz sidelink channel, and what congestion control has to do in a jam. | `results/sidelink_load.md`, `figures/sl_channel_load.png` |
| `latency_budget.py` | Where the time goes for F1, F2, F3 and F5, and the ambulance pre-emption timeline. | `results/latency_budget.md`, `figures/lat_budget.png` |
| `bus_priority_sim.py` | Monte Carlo of a southbound bus through the 11 signals: no priority vs loop-based vs V2X priority. Sanity check for the NPV model's 20% assumption. | `results/bus_priority.md`, `figures/bus_priority_delay.png` |

```bash
cd src && for s in link_budget sidelink_load latency_budget bus_priority_sim; do python $s.py; done
```

## Animations (`animations/`)

3Blue1Brown-style scenes made with Manim Community (Text only, no LaTeX needed):

| Scene | Shows |
|---|---|
| `ProtocolStacks` | Who talks to whom: a CAM going down the ETSI stack, over PC5, and up again; then the same message over Uu → UPF → MEC → controller. |
| `LinkBudget` | A car drives away from the RSU while the EIRP / received power / noise bars update and the margin goes from green to red. |
| `SidelinkCongestion` | Cars fill the RSU range, the resource grid saturates, then congestion control brings the CBR back to 0.65. |
| `AmbulancePreemption` | Ambulance 500 m up Balmes sends its request over 5G; the junctions turn green in sequence. |

```bash
manim -qm animations/scenes.py LinkBudget     # quick 720p preview
bash animations/render_all.sh                 # all scenes at 1080p60 -> animations/out/
```

## Map simulation (`map_sim/`)

The bus priority Monte Carlo replayed on the real street map (OpenStreetMap): the same trip with
today's signals and with 5G priority, side by side, with signal states, RSUs, small cells and the
priority requests. `map_sim/web/index.html` is the interactive page (opens offline);
`map_sim/out/BalmesMapSim.mp4` is a 61 s video for the slides. `map_sim/check_model.py` confirms the
page runs exactly the Python model (all 20,000 trips). Details in `map_sim/README.md`.

## Caveats

These are engineering estimates for a course project. Values marked ASSUM in `params.py`
(powers, gains, heights, noise figures, signal timings, bus parameters) should be justified or
replaced before quoting results as more than indicative. The bus simulation ignores car queues
and the cost of priority to cross streets.

## NPV model (`npv/`)

Marcos's techno-economic model, revised in three steps. Each script turns one version into the
next (`python npv/make_npv_v3.py npv/Balmes_NPV_model_v2.xlsx out.xlsx`); the v1 input is not in
the repo. The presentation reads the newest version (`presentation/extract_economics.py`).

**v2** (`npv/make_npv_v2.py`): the bus benefit uses the simulated delay saving (and by default credits
V2X only with what it adds over loop-based priority, Inputs B53), costs follow a social CBA (the
operator share of small cells is counted, B54), electronics are renewed once in year 6 (B55), and
the MEC hardware is included in maintenance.

**v3** (`npv/make_npv_v3.py`): the counterfactual is business as usual
(no bus priority on Balmes today), as EU appraisal guidance requires; loop-based transit signal
priority is evaluated as an alternative option with US DOT unit costs, with the break-even car delay
saving at which 5G beats it (5.5%); residual value of the assets is credited at year 10.

**v4** (`npv/make_npv_v4.py`): passengers per bus sourced from TMB data (20, sensitivity 14.1 to 30),
EU shadow cost of carbon, and the existing bus detector at Balmes/Diagonal credited in today's baseline.

The one-off scripts that patched the report .docx from v2 to v6 were removed, since they only run on
one exact earlier copy of the report. They are in the git history (`git show df597f4:tools/`).
