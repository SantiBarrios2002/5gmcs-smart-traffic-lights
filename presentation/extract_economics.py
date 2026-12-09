"""Pull the economics figures for the deck from the NPV model and the bus simulation.

Writes presentation/economics.json, which build.js reads for slides 11-14 and their notes.
Rerun it whenever the model changes (for example the passengers per bus), then rebuild:

    python3 extract_economics.py [../npv/Balmes_NPV_model_vN.xlsx]
    node build.js && python3 add_video_timing.py deck_raw.pptx 5GMCS_Team1_Final_Presentation.pptx

Defaults to the newest npv/Balmes_NPV_model_v*.xlsx. Cells are found by their labels, not by
position, so new rows in the model do not break it. If the workbook has no cached values (it was
written by openpyxl and never opened), it is recalculated with LibreOffice first.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def newest_model():
    files = glob.glob(os.path.join(ROOT, "npv", "Balmes_NPV_model_v*.xlsx"))
    return max(files, key=lambda f: int(re.search(r"_v(\d+)\.xlsx$", f).group(1)))


def load(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    if wb["Scenarios"]["B6"].value is None:  # no cached results: recalculate
        tmp = tempfile.mkdtemp()
        subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, path],
                       check=True, capture_output=True)
        wb = openpyxl.load_workbook(os.path.join(tmp, os.path.basename(path)), data_only=True)
        shutil.rmtree(tmp)
    return wb


def row(ws, label, ncols=1):
    """Values to the right of the first cell in column A that starts with `label`."""
    for r in ws.iter_rows(min_col=1, max_col=1):
        v = r[0].value
        if isinstance(v, str) and v.strip().lower().startswith(label.lower()):
            vals = [ws.cell(row=r[0].row, column=2 + i).value for i in range(ncols)]
            if any(x is None for x in vals):
                raise SystemExit(f"{ws.title}: '{label}' has empty cells")
            return vals if ncols > 1 else vals[0]
    raise SystemExit(f"{ws.title}: no row starting with '{label}'")


def npv(flows, r):
    return sum(f / (1 + r) ** t for t, f in enumerate(flows))


def bus_table():
    md = open(os.path.join(ROOT, "results", "bus_priority.md"), encoding="utf-8").read()
    out = {}
    for name, key in [("No priority anywhere", "none"), ("Today", "today"),
                      ("Loop detector priority", "loop"), ("V2X priority", "v2x")]:
        m = re.search(r"\|\s*" + re.escape(name) + r"[^|]*\|\s*([\d.]+)\s*\|\s*[\d.]+\s*\|\s*(-?\d+)%", md)
        if not m:
            raise SystemExit(f"results/bus_priority.md: no row '{name}'")
        out[key] = {"mean_s": float(m.group(1)), "reduction_pct": int(m.group(2))}
    return out


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else newest_model()
    wb = load(path)
    sc, inp, mo = wb["Scenarios"], wb["Inputs"], wb["Model"]
    flows = [row(sc, f"Net flow, {s}", 11) for s in ("Low", "Base", "High")]
    e = {
        "model_file": os.path.basename(path),
        "scenarios": ["Low", "Base", "High"],
        "delay_saving": row(sc, "Delay saving", 3),
        "npv": row(sc, "NPV, 10 years", 3),
        "bcr": row(sc, "Benefit-cost ratio", 3),
        "irr": row(sc, "IRR", 3),
        "payback": row(sc, "Payback year", 3),
        "benefits": row(sc, "Annual benefits", 3),
        "npv_3pct": [npv(f, 0.03) for f in flows],
        "loop_npv": row(sc, "NPV of the loop", 1),
        "delta_vs_loop": row(sc, "5G option minus loop", 3),
        "breakeven": row(sc, "Break-even car delay saving", 1),
        "loop_capex": row(mo, "Loop TSP CAPEX", 1),
        "base_benefits": {
            "car": row(mo, "Time savings, car occupants"),
            "bus": row(mo, "Time savings, bus passengers"),
            "fuel": row(mo, "Fuel savings"),
            "co2": row(mo, "CO2 savings"),
            "co2_t": row(mo, "CO2 avoided"),
        },
        "capex": row(mo, "Total CAPEX"),
        "capex_per_junction": row(mo, "CAPEX per junction"),
        "opex": row(mo, "Total OPEX per year"),
        "renewal": row(mo, "Renewal of electronics"),
        "residual": row(mo, "Residual value at year 10"),
        "passengers_per_bus": row(inp, "Passengers per bus"),
        "co2_price": row(inp, "CO2 price"),
        "value_of_time": row(inp, "Value of time"),
        "discount_rate": row(inp, "Public discount rate"),
        "bus_saving_v2x_s": row(inp, "Bus signal delay saved per trip, V2X"),
        "bus_saving_loop_s": row(inp, "Bus signal delay saved per trip, loop"),
        "bus_sim": bus_table(),
    }
    if row(inp, "Scenario selected") != 2:
        raise SystemExit("Set Inputs 'Scenario selected' to 2 (Base): the Model sheet breakdown must be the base case")
    out = os.path.join(HERE, "economics.json")
    json.dump(e, open(out, "w"), indent=2)
    print("wrote", out, "from", e["model_file"])
    print("NPV M€:", [round(x / 1e6, 2) for x in e["npv"]], "loops:", round(e["loop_npv"] / 1e6, 2),
          "5G-loops:", [round(x / 1e6, 2) for x in e["delta_vs_loop"]], "break-even:", round(e["breakeven"] * 100, 1), "%")


if __name__ == "__main__":
    main()
