"""Turn Balmes_NPV_model.xlsx into v2: simulated bus savings, 5G-vs-loop counterfactual,
social cost of small cells, equipment renewal, MEC hardware in maintenance."""
import sys
from copy import copy
import openpyxl

src, dst = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src)
I, M, S, X, R = (wb[n] for n in ("Inputs", "Model", "Scenarios", "Sensitivity", "README"))

def style_like(dst_row, src_row, ws=I):
    for col in range(1, 6):
        s, d = ws.cell(src_row, col), ws.cell(dst_row, col)
        d.font, d.fill, d.border, d.alignment, d.number_format = (copy(s.font), copy(s.fill),
            copy(s.border), copy(s.alignment), s.number_format)

GREEN = copy(I["B7"].fill)          # sourced / data
# rows 15-16: simulated bus savings replace the 2 min x 20% assumption
I["A15"], I["B15"], I["C15"], I["D15"] = ("Bus signal delay saved per trip, V2X priority vs no priority",
                                          57.6, "s", "Own simulation")
I["E15"] = ("bus_priority_sim.py (repo), 20,000 southbound trips over the 11 signals: 78.9 s -> 21.3 s. "
            "Signal delay only, no queues; 90 s cycle, ext./early green <= 10 s.")
I["A16"], I["B16"], I["C16"], I["D16"] = ("Bus signal delay saved per trip, loop-detector priority vs no priority",
                                          52.5, "s", "Own simulation")
I["E16"] = "Same simulation with a loop ~6 s before the stop line: 78.9 s -> 26.4 s."
for c in ("B15", "B16"):
    I[c].number_format = "0.0"; I[c].fill = copy(GREEN)

# new option rows
hdr_src, opt_src = 48, 49
rows = [
    (52, "Counterfactual and full-cost options (v2)", None, None, None, None),
    (53, "Counterfactual for buses (1 = no priority today, 2 = loop-based priority already possible)", 2, "-",
     "Choice", "2 counts only what V2X adds over conventional transit signal priority (5.1 s per trip)."),
    (54, "Count the operator-funded share of small cells (1 = yes, social CBA; 0 = city costs only)", 1, "-",
     "Choice", "A social cost-benefit analysis counts every cost, whoever pays it."),
    (55, "Renewal year for electronics (RSU hardware, edge boxes, OBUs)", 6, "year",
     "Assumption", "Typical 5-7 year life for roadside and on-board electronics; renewed once in the 10-year horizon."),
]
for r, a, b, c, d, e in rows:
    style_like(r, hdr_src if b is None else opt_src)
    I.cell(r, 1, a)
    if b is not None:
        I.cell(r, 2, b).number_format = "0"; I.cell(r, 3, c); I.cell(r, 4, d); I.cell(r, 5, e)

# Model
M["A15"], M["B15"] = "Bus delay saved per trip used (s)", "=IF(Inputs!$B$53=1,Inputs!$B$15,Inputs!$B$15-Inputs!$B$16)"
M["B15"].number_format = "0.0"
M["B9"] = "=Inputs!$B$13*Inputs!$B$9*$B$15/3600*Inputs!$B$14*Inputs!$B$21"
M["B21"] = "=ROUNDUP(Inputs!$B$5/Inputs!$B$36,0)*Inputs!$B$35*IF(Inputs!$B$54=1,1,Inputs!$B$37)"
M["A21"] = "Small cells (all, or city share only; see Inputs B54)"
M["B29"] = "=Inputs!$B$45*($B$17+$B$18+$B$19+$B$21+$B$23+Inputs!$B$38)"
M["A26"], M["B26"] = "Renewal of electronics (in the renewal year)", "=Inputs!$B$5*Inputs!$B$28+$B$18+$B$23"
M["B26"].number_format = M["B24"].number_format
for col in "BCDEFGHIJKL":
    M[f"{col}39"] = f"=IF({col}$35=0,$B$24,0)+IF({col}$35=Inputs!$B$55,$B$26,0)"
    M[f"{col}39"].number_format = M["B39"].number_format
M["A39"] = "CAPEX (incl. renewal)"
M["B49"] = "=SUMPRODUCT(B38:L38,B37:L37)/(SUMPRODUCT(B39:L39,B37:L37)+SUMPRODUCT(B40:L40,B37:L37))"
M["A52"], M["B52"] = "PV of CAPEX incl. renewal", "=SUMPRODUCT(B39:L39,B37:L37)"
M["B52"].number_format = M["B48"].number_format

# Scenarios
S["A4"] = "PV of CAPEX incl. renewal (EUR)"
for c in "BCD":
    S[f"{c}4"] = "=Model!$B$52"
S["A10"] = ("Low = EC study 5G share (5%); Base = EC study (10%); High = Surtrac pilot (25%, upper bound). "
            "Bus benefit depends on the counterfactual in Inputs B53 and is the same in all three.")

# Sensitivity
for row in X.iter_rows():
    for cell in row:
        v = cell.value
        if isinstance(v, str) and v.startswith("="):
            v = v.replace("-Model!$B$24+", "-Model!$B$52+")
            v = v.replace("Inputs!$B$15*Inputs!$B$16/60", "Model!$B$15/3600")
            for col in "BCDE":
                v = v.replace(f"Inputs!$B$15*{col}$13/60", f"{col}$13/3600")
            cell.value = v
X["A12"] = ("NPV (EUR, 10 years): car delay saving (rows) against bus signal delay saved per trip (columns, s): "
            "0 = no bus benefit; 5.1 = V2X over loop-based priority; 24 = v1 assumption (2 min x 20%); "
            "57.6 = V2X over no priority.")
X["A13"] = "Car delay saving \\ Bus delay saved per trip (s)"
X["B13"], X["C13"], X["D13"], X["E13"] = 0, "=Inputs!$B$15-Inputs!$B$16", 24, "=Inputs!$B$15"
for c in "BCDE":
    X[f"{c}13"].number_format = "0.0"
leftover = [c.coordinate for r in X.iter_rows() for c in r
            if isinstance(c.value, str) and ("Model!$B$24" in c.value or "Inputs!$B$15*" in c.value)]
assert not leftover, leftover

# README
R["A1"] = "5G-enabled traffic lights on Carrer Balmes: techno-economic model (v2)"
R["A13"] = ("v2 (9 Dec 2026): costs follow a social CBA (operator share of small cells counted, Inputs B54); "
            "electronics renewed once (Inputs B55); MEC hardware included in maintenance; the bus benefit uses the "
            "simulated delay saving, and by default counts only what V2X adds over loop-based priority (Inputs B53). "
            "Accident savings (EC: -5%) are still excluded for lack of corridor data (conservative).")
wb.save(dst)
print("saved")
