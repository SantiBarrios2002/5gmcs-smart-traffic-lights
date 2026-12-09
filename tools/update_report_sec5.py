"""Update chapter 5, the executive summary and the conclusions of the v2 report to the NPV v2 model."""
import copy
import re
import sys

import docx
from docx.table import Table

SRC, DST = sys.argv[1], sys.argv[2]
d = docx.Document(SRC)
P = d.paragraphs


def find(start):
    hits = [p for p in P if p.text.startswith(start)]
    assert len(hits) == 1, (start, len(hits))
    return hits[0]


def set_text(p, text, bold_lead=None):
    """Replace a paragraph's runs, keeping the first run's formatting for the body."""
    runs = p.runs
    proto = copy.deepcopy(runs[-1]._r)
    for r in runs:
        r._r.getparent().remove(r._r)
    if bold_lead:
        p.add_run(bold_lead).bold = True
        p.add_run(" ")
    for part in re.split(r"(\[\d+\](?:, \[\d+\])*)", text):
        if part:
            r = copy.deepcopy(proto)
            for t in r.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t")[1:]:
                t.getparent().remove(t)
            p._p.append(r)
            p.runs[-1].text = part
            p.runs[-1].bold = None


def table_after(caption_start):
    p = find(caption_start)
    el = p._p.getnext()
    while not el.tag.endswith("}tbl"):
        el = el.getnext()
    return Table(el, p._parent)


def cell(t, r, c, text):
    para = t.rows[r].cells[c].paragraphs[0]
    for run in para.runs[1:]:
        run._r.getparent().remove(run._r)
    para.runs[0].text = text


def add_row_before(t, idx, values):
    new = copy.deepcopy(t.rows[idx - 1]._tr)
    t.rows[idx]._tr.addprevious(new)
    for c, v in enumerate(values):
        cell(t, idx, c, v)


# ---------------------------------------------------------------- executive summary
set_text(find("We apply the case to Carrer Balmes"),
    "We apply the case to Carrer Balmes in Barcelona, which is one-way southbound between Gran Via and "
    "Avinguda Diagonal: 11 signalised junctions over 1.28 km. The case is a public-value case: the return "
    "comes mainly as travel-time savings, valued with the method of the European Commission's 5G "
    "socio-economic study, and all costs are counted whoever pays them. The CAPEX is about 0.63 million euro "
    "(about 57,000 euro per junction), plus 0.18 million euro to renew the electronics in year 6. Because "
    "buses could already get priority from loop detectors without 5G, we credit 5G only with what it adds "
    "over that: about 5 s per bus trip in our simulation. On that basis the 10-year NPV is -0.39, +0.29 and "
    "+2.32 million euro in the low, base and high scenarios, so the case depends on how much of the car "
    "delay saving can be attributed to 5G. Against a corridor with no bus priority at all the NPV would be "
    "3.5 to 6.2 million euro, but most of that value does not need 5G. Vehicle and bus flows come from our "
    "own calculation on official data (Open Data BCN counts and TMB schedules) and the bus saving from our "
    "own simulation; the other inputs are assumptions, so the results are indicative.")

# ---------------------------------------------------------------- 5 intro and 5.1
p = find("The case is a public-value case: the city pays")
set_text(p, p.text.replace("the city pays for junction hardware and a slice service, and the return",
                           "the city pays for junction hardware and a slice service, the operator co-funds "
                           "the small cells, and the return")
         .replace("(Balmes_NPV_model.xlsx)", "(Balmes_NPV_model_v2.xlsx)"))

set_text(find("Costs are those of the city;"),
    "Costs follow a social cost-benefit analysis: every cost is counted, including the share of the small "
    "cells that the mobile operator would fund, because the benefits counted are those of all travellers. "
    "Table 9 gives the unit values and Table 10 the totals for 11 junctions. The electronics (RSU hardware, "
    "junction edge boxes and on-board units) are renewed once, in year 6, assuming a 5 to 7 year life. Only "
    "the RSU price has a public source: the US Department of Transportation reports about 3,000–5,000 USD per "
    "roadside unit for hardware and integration, excluding development and testing, and about 30–40 USD plus "
    "50–200 USD per month per unit for operation and maintenance [26]. Every other unit cost is our "
    "assumption. The CAPEX does not deduct any equipment left from DGT 3.0.")

t9 = table_after("Table 9.")
cell(t9, 6, 0, "Small cell on pole (counted in full; operator co-funds)")
cell(t9, 10, 0, "Maintenance (8% of hardware incl. MEC node, 439,000 EUR)")
cell(t9, 10, 3, "35,120")
add_row_before(t9, 9, ["Renewal of RSU hardware, edge boxes and OBUs", "CAPEX", "once, year 6",
                       "180,000", "Assumption (5–7 year life)"])

t10 = table_after("Table 10.")
cell(t10, 5, 0, "Small cells (4 cells, counted in full)")
cell(t10, 5, 1, "100,000"); cell(t10, 5, 2, "9,091")
cell(t10, 8, 1, "625,000"); cell(t10, 8, 2, "56,818")
cell(t10, 9, 1, "83,420"); cell(t10, 9, 2, "7,584")
add_row_before(t10, 9, ["Renewal of electronics in year 6", "180,000", "16,364"])
for c in t10.rows[9].cells:
    for r in c.paragraphs[0].runs:
        r.bold = False
cap = find("Table 10.")
# caption text lives in the last run
cap.runs[-1].text = cap.runs[-1].text.replace("(EUR).", "(EUR, social cost-benefit view).")

# ---------------------------------------------------------------- 5.2 benefits
p = find("Step 1: baseline delay.")
set_text(p, p.text.replace("Step 1: baseline delay. ", "").replace(
    "it would raise the base NPV to about 2.4 million euro.", "it would raise the base NPV to about 0.52 million euro."),
    "Step 1: baseline delay.")
p = find("Step 3: value.")
set_text(p, p.text.replace("Step 3: value. ", ""), "Step 3: value.")
new_bus = copy.deepcopy(p._p)
p._p.addnext(new_bus)
from docx.text.paragraph import Paragraph
bus_p = Paragraph(new_bus, p._parent)
set_text(bus_p,
    "The bus benefit uses the simulated signal delay of a bus trip through the 11 junctions (section 5.3, "
    "Table 16) instead of an assumed percentage. Transit signal priority triggered by loop detectors is a "
    "mature technology that the city could deploy without 5G, so the base case credits V2X only with what "
    "it adds over loop-based priority: 5.1 s per trip (57.6 s against no priority, 52.5 s with loops). "
    "Crediting 5G with the whole saving against no priority is shown as an upper bound in Table 15.",
    "Bus priority: what 5G adds.")

t12 = table_after("Table 12.")
cell(t12, 2, 1, "284 bus trips per day × 330 days × 5.1 s saved by V2X over loop-based priority / 3,600, "
                "times 30 passengers and 12 EUR/h")
cell(t12, 2, 2, "133 bus-hours, 3,983 passenger-hours saved")
cell(t12, 2, 3, "47,797")
cell(t12, 5, 3, "221,215")

t13 = table_after("Table 13.")
cell(t13, 9, 0, "Bus signal delay saved per trip, V2X over loop-based priority")
cell(t13, 9, 1, "5.1 s")
cell(t13, 9, 2, "Own simulation (Table 16): 26.4 s with loops, 21.3 s with V2X")
cell(t13, 10, 0, "Bus signal delay saved per trip, V2X over no priority (upper bound)")
cell(t13, 10, 1, "57.6 s")
cell(t13, 10, 2, "Own simulation (Table 16): 78.9 s without priority")

p = find("Here I0 is the corridor CAPEX")
set_text(p,
    "Here I0 is the corridor CAPEX, Bt the yearly benefits and Ct the yearly costs (OPEX, plus the renewal of "
    "the electronics in year 6), and r is the public discount rate. We use 4% as a prudent base: the EU "
    "appraisal guidance for 2021–2027 gives 3% as the default real social discount rate, and 4% was the value "
    "in the 2014–2020 guidance [28]. At 3% the NPV would be -0.38, 0.34 and 2.48 million euro in the Low, Base "
    "and High scenarios. We also report the payback year, the IRR and the benefit-cost ratio.")

# ---------------------------------------------------------------- 5.3 results
cap14 = find("Table 14.")
for r in [r for r in cap14.runs if "CAPEX in year 0" in r.text]:
    r.text = r.text.replace("CAPEX in year 0, 70% of benefits in year 1)",
                            "CAPEX in year 0 and renewal in year 6, 70% of benefits in year 1; buses credited "
                            "with what V2X adds over loop-based priority)")
t14 = table_after("Table 14.")
vals = [
    ["Annual benefits at full effect", "134,506", "221,215", "481,342"],
    ["of which bus passengers", "47,797", "47,797", "47,797"],
    ["Present value of CAPEX incl. renewal", "767,257", "767,257", "767,257"],
    ["Present value of OPEX", "676,611", "676,611", "676,611"],
    ["NPV", "-392,000", "287,000", "2,321,000"],
    ["Benefit-cost ratio", "0.7", "1.2", "2.6"],
    ["IRR", "-11%", "12%", "54%"],
    ["Payback (year)", "> 10", "7", "2"],
]
for r, row in enumerate(vals, start=1):
    for c, v in enumerate(row):
        cell(t14, r, c, v)

set_text(find("In the base scenario the annual benefits are about"),
    "In the base scenario the annual benefits are about 221,000 euro: 166,000 for car occupants' time, 48,000 "
    "for bus passengers, and only about 6,600 for fuel and 330 for CO₂ (about 10 t of CO₂ per year on a "
    "corridor of 1.3 km). The benefit-cost ratio is 1.2, the IRR about 12% and the payback in year 7. The low "
    "scenario, which credits 5G only with its share of the EC congestion effect, does not pay back (NPV -0.39 "
    "million euro). The case therefore rests on how much of the car delay saving 5G can claim, and Table 15 "
    "shows how it changes with the bus assumption.")

cap15 = find("Table 15.")
for r in [r for r in cap15.runs if "against the car" in r.text]:
    r.text = r.text.replace("against the car delay saving and the delay reduction for buses.",
                            "against the car delay saving and the bus signal delay saved per trip.")
t15 = table_after("Table 15.")
grid = [
    ["Car delay saving \\ bus delay saved per trip", "0 s (no bus benefit)", "5.1 s (V2X over loops, base)",
     "24 s (v1 assumption)", "57.6 s (V2X over no priority)"],
    ["5% (Low)", "-766", "-392", "994", "3,457"],
    ["10% (Base)", "-87", "287", "1,672", "4,135"],
    ["25% (High)", "1,948", "2,321", "3,707", "6,170"],
]
for r, row in enumerate(grid):
    for c, v in enumerate(row):
        cell(t15, r, c, v)

set_text(find("Without any bus benefit the case is negative"),
    "With buses credited only with what V2X adds over loops, the case is negative in the low scenario and "
    "modest in the base one; it becomes clearly positive only if the car delay saving is as large as in the "
    "Pittsburgh pilot. The base result is also sensitive to the value of time (NPV of -0.27 million euro at "
    "8 euro per hour and 1.40 million at 20 euro per hour) and to traffic volume (-0.39 million euro with "
    "half of the vehicles). The conclusion is that the 5G case cannot rest on bus priority alone, since most "
    "of that benefit is available without 5G; it needs the car-side effect of retiming from vehicle data to "
    "be measured in the pilot. [TBD: replace the assumed passengers per bus and value of time with TMB data "
    "and Spanish guidance.]")

p = find("Two results matter for the business case.")
set_text(p,
    "Two results matter for the business case. First, the simulated saving with V2X priority against no "
    "priority (about 58 s per trip) is more than twice the 24 s assumed in the first version of the model "
    "(20% of 2 min), even though the simulation ignores queues and the cost to cross streets. Second, most "
    "of that gain comes from the priority logic itself: priority triggered by a loop detector already gives "
    "67%, and V2X adds about 6 points (about 5 s per trip) through its earlier warning. The NPV therefore "
    "credits V2X only with those 5 s (section 5.2). The value of V2X over conventional loop-based priority is "
    "conditional, schedule-aware priority, coverage of every approach without cutting the road surface, and "
    "the ambulance case, rather than a large extra delay saving.")

# ---------------------------------------------------------------- conclusions
p = find("The design combines direct PC5 sidelink")
set_text(p, p.text.replace(
    "the city's CAPEX is about 0.58 million euro and the 10-year NPV is positive in all scenarios (1.3 to 4.0 "
    "million euro), but mostly thanks to bus priority and with several assumed inputs.",
    "the CAPEX is about 0.63 million euro plus 0.18 million euro of renewal in year 6. Crediting 5G only with "
    "what it adds over loop-based bus priority, the 10-year NPV is -0.39, +0.29 and +2.32 million euro in the "
    "low, base and high scenarios: the case depends on the car delay saving that retiming from vehicle data "
    "achieves, which the pilot must measure."))
assert "0.63 million" in p.text

d.save(DST)
print("ok")
