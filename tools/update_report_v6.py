"""Update chapter 5, the executive summary and the conclusions of the v2 report to the NPV v2 model."""
import copy
import re
import sys

import docx
from docx.text.paragraph import Paragraph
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



def add_row_after_last(t, values):
    new = copy.deepcopy(t.rows[-1]._tr)
    t.rows[-1]._tr.addnext(new)
    for c, v in enumerate(values):
        cell(t, len(t.rows) - 1, c, v)


def replace_in(start, old, new):
    p = find(start)
    assert old in p.text, (start, old)
    set_text(p, p.text.replace(old, new))

def tbl(caption):
    return table_after(caption)

# Executive summary
replace_in("We apply the case to Carrer Balmes",
    "Against business as usual (no signal priority on Balmes today) the 10-year NPV is 3.6, 4.2 and 6.3 million euro "
    "in the low, base and high scenarios, mostly from faster buses. Because buses could also get priority from loop "
    "detectors without 5G, we compare the two options: the 5G design is worth more than loop-based priority in the base "
    "and high scenarios (by 0.6 and 2.6 million euro) and about the same in the low one. It breaks even with the loop "
    "option at a 5.5% reduction in car delay, close to the share of the congestion benefit that the European Commission "
    "attributes to 5G.",
    "Against business as usual (bus priority today only at the Diagonal junction) the 10-year NPV is 2.1, 2.7 and 4.8 "
    "million euro in the low, base and high scenarios, mostly from faster buses. Because buses could also get priority "
    "from loop detectors without 5G, we compare the two options: the 5G design is worth more than loop-based priority "
    "in the base and high scenarios (by 0.5 and 2.5 million euro) and slightly less in the low one (0.19 million euro). "
    "It breaks even with the loop option at a 6.4% reduction in car delay, just above the share of the congestion "
    "benefit that the European Commission attributes to 5G.")
replace_in("We apply the case to Carrer Balmes", "the other inputs are assumptions", "the other inputs are sourced or assumed")

# Corridor: cross streets from OpenStreetMap
replace_in("The corridor is Carrer Balmes between",
    "We take the direction of the cross streets from the street map; it changes the phase plans but not the radio design.",
    "Gran Via and Diagonal are two-way; Diputació, Aragó, Mallorca, Provença and Còrsega are one-way towards the "
    "Llobregat, València, Rosselló and París one-way towards the Besòs, and Consell de Cent is a traffic-calmed green "
    "axis [61]. The directions change the phase plans but not the radio design.")

# Controllers in the inventory
replace_in("The five Balmes controllers were integrated once",
    "Barcelona is renewing about 3,200 controllers",
    "The city's signal inventory lists a controller at each of the 11 junctions, most of them installed in 2009–2011 "
    "[62]. Barcelona is renewing about 3,200 controllers")

# Phase 2
replace_in("Phase 2, the whole Balmes corridor", "saves 57.6 s per bus", "saves 55.6 s per bus")

# Section 5 intro
replace_in("The case is a public-value case: the city pays", "Balmes_NPV_model_v3.xlsx", "Balmes_NPV_model_v4.xlsx")
replace_in("The case is a public-value case: the city pays",
    "the unit costs, the value of time and the bus parameters are assumptions (marked as such in the tables below) until "
    "supplier quotes and TMB data are available.",
    "the passengers per bus, the value of time and the CO₂ price come from TMB data and EU and Spanish appraisal "
    "values; the unit costs are assumptions (marked as such in the tables below) until supplier quotes are available.")

replace_in("Step 1: baseline delay", "it would raise the base NPV to about 0.52 million euro",
           "it would raise the base NPV by about 0.24 million euro")

replace_in("Bus priority and the counterfactual",
    "Balmes has no signal priority today, and the September 2026 bus pilot changed only the street layout [10]. The bus "
    "benefit therefore uses the simulated saving against no priority, 57.6 s per trip (Table 16).",
    "the September 2026 bus pilot changed only the street layout [10], and the city's signal inventory shows a bus "
    "detector only at the Diagonal junction [62], so we assume that buses get priority there today and nowhere else on "
    "the corridor. The simulation includes that junction in the baseline (76.9 s of signal delay per trip), and the bus "
    "benefit uses the saving against it, 55.6 s per trip (Table 16).")
replace_in("Bus priority and the counterfactual", "It would capture 52.5 s of those 57.6 s",
           "It would capture 50.5 s of those 55.6 s")

replace_in("Here I0 is the corridor CAPEX",
    "At 3% the NPV would be 3.8, 4.5 and 6.6 million euro in the Low, Base and High scenarios (3.8 million for the "
    "loop-based option).",
    "At 3% the NPV would be 2.2, 2.9 and 5.1 million euro in the Low, Base and High scenarios (2.4 million for the "
    "loop-based option).")

set_text(find("Against business as usual the 5G design pays back"),
    "Against business as usual the 5G design pays back in year 2 in the base and high scenarios and in year 3 in the low "
    "one: in the base scenario the annual benefits are about 522,000 euro, of which 347,000 are for bus passengers, "
    "166,000 for car occupants' time, and only about 6,600 for fuel and 1,900 for CO₂ (about 10 t of CO₂ per year on a "
    "corridor of 1.3 km). Most of the bus value, however, could also be obtained with loop-based priority, whose NPV is "
    "2.2 million euro for a fifth of the cost. The decision between the two options depends on the car delay saving: the "
    "5G design is better by 0.5 million euro in the base scenario and 2.5 million euro in the high one, and slightly "
    "worse in the low one (-0.19 million euro). The break-even point is a 6.4% reduction in car delay, just above the 5% "
    "share that the European Commission attributes to 5G and well below the 10% of the base scenario and the 25.8% "
    "measured in Pittsburgh.")

set_text(find("Against business as usual the result stays positive"),
    "Against business as usual the result stays positive under every sensitivity we tested: the base NPV is 1.4 million "
    "euro at a value of time of 8 euro per hour and 5.4 million at 20 euro per hour, 2.1 million euro with half of the "
    "vehicles, and 1.9 million euro with the TMB network-average load of 14.1 passengers per bus (4.1 million with 30). "
    "Table 15 also shows the most pessimistic reading, in which 5G is credited only with the 5.1 s it adds over loops: "
    "the case is then negative in the low scenario and modest in the base one. The conclusion is that the 5G design is "
    "justified over a conventional loop-based system when retiming from vehicle data reduces car delay by more than "
    "about 6.4%, which the literature values in Table 11 support.")

replace_in("The design combines direct PC5 sidelink",
    "Against business as usual the 10-year NPV is 3.6 to 6.3 million euro, mostly from bus priority. Compared with "
    "loop-based priority, which needs no 5G, the design is worth 0.6 million euro more in the base scenario and breaks "
    "even at a 5.5% reduction in car delay.",
    "Against business as usual the 10-year NPV is 2.1 to 4.8 million euro, mostly from bus priority. Compared with "
    "loop-based priority, which needs no 5G, the design is worth 0.5 million euro more in the base scenario and breaks "
    "even at a 6.4% reduction in car delay.")

replace_in("Two results matter for the business case.",
    "the simulated saving with V2X priority against no priority (about 58 s per trip)",
    "the simulated saving with V2X priority against today (about 56 s per trip)")
replace_in("Two results matter for the business case.", "already gives 67%", "already gives 66%")

# Tables
T = d.tables
assert T[11].rows[2].cells[0].text.startswith("Bus passengers")
cell(T[11], 2, 1, "284 bus trips per day × 330 days × 55.6 s saved by V2X priority / 3,600, times 20 passengers and 12 EUR/h")
cell(T[11], 2, 2, "1,448 bus-hours, 28,949 passenger-hours saved")
cell(T[11], 2, 3, "347,389")
cell(T[11], 4, 1, "litres saved × 2.4 kg CO₂ per litre × 182 EUR/t")
cell(T[11], 4, 3, "1,865")
cell(T[11], 5, 3, "522,344")

t = T[12]
assert t.rows[8].cells[0].text.startswith("Passengers per bus")
cell(t, 8, 1, "20")
cell(t, 8, 2, "TMB 2025 network average 14.1 [63], raised for the central trunk lines (assumption)")
cell(t, 9, 0, "Bus signal delay saved per trip, V2X priority vs business as usual")
cell(t, 9, 1, "55.6 s")
cell(t, 9, 2, "Own simulation (Table 16): 76.9 s -> 21.3 s")
cell(t, 10, 1, "50.5 s")
cell(t, 10, 2, "Own simulation (Table 16): 76.9 s -> 26.4 s")
cell(t, 12, 2, "HEATCO values for Spain, bus trips, updated to 2025 prices [64]")
cell(t, 15, 1, "182 EUR/t")
cell(t, 15, 2, "EU shadow cost of carbon for 2026 [28]")

t = T[13]
rows = [
    ["Annual benefits at full effect", "434,866", "522,344", "784,776"],
    ["of which bus passengers", "347,389", "347,389", "347,389"],
    ["Present value of CAPEX, renewal and residual value", "670,426", "670,426", "670,426"],
    ["Present value of OPEX", "676,611", "676,611", "676,611"],
    ["NPV against business as usual", "2,055,000", "2,739,000", "4,792,000"],
    ["Benefit-cost ratio", "2.5", "3.0", "4.6"],
    ["IRR", "47%", "59%", "93%"],
    ["Payback (year)", "3", "2", "2"],
    ["NPV of the loop-based priority option", "2,242,000", "2,242,000", "2,242,000"],
    ["5G option minus loop-based option", "-188,000", "497,000", "2,549,000"],
]
for i, vals in enumerate(rows, start=1):
    assert t.rows[i].cells[0].text.split()[0] == vals[0].split()[0], (t.rows[i].cells[0].text, vals[0])
    for c in (1, 2, 3):
        cell(t, i, c, vals[c])

t = T[14]
cell(t, 0, 4, "55.6 s (V2X vs business as usual, base)")
grid = [["-663", "-413", "510", "2,055"], ["22", "271", "1,195", "2,739"], ["2,074", "2,324", "3,247", "4,792"]]
for i, vals in enumerate(grid, start=1):
    for c, v in enumerate(vals, start=1):
        cell(t, i, c, v)

t = T[15]
assert t.rows[1].cells[0].text == "No priority"
cell(t, 0, 3, "Reduction vs today")
cell(t, 1, 0, "No priority anywhere")
cell(t, 1, 3, "-3%")
add_row_before(t, 2, ["Today: bus detector at Diagonal only", "76.9", "115.4", "0%"])
cell(t, 3, 3, "66%")
cell(t, 4, 3, "72%")

# Detection row (CAPEX table)
for tb in T:
    for ri, r in enumerate(tb.rows):
        if r.cells[-1].text.startswith("Assumption: the rest reuse existing loops"):
            cell(tb, ri, len(r.cells) - 1,
                 "Signal inventory [62]: 7 of 11 junctions have loop, camera or bus detectors; 4 have none")

NEW_REFS = [
    'OpenStreetMap contributors, street data for Carrer de Balmes and its cross streets (one-way tags), read through the Overpass API on 9 Dec. 2026, https://www.openstreetmap.org/',
    'Ajuntament de Barcelona, Open Data BCN, "Inventari dels elements de la regulació semafòrica" (Infraestructures_Inventari_Semafors.csv), https://datos.gob.es/es/catalogo/l01080193-inventario-de-los-elementos-de-la-regulacion-semaforica-de-la-red-de-infraestructuras-de-la-ciudad-de-barcelona',
    'TMB, "Dades bàsiques viatgers bus metro 2026" (2025 data: 220.45 million bus trips, 40.65 million vehicle-km, average trip 2.60 km), transparency portal, https://transparencia.tmb.cat/ca/serveis-publics/cartes-i-cataleg-serveis/cataleg-serveis-prestats/dades-basiques-i-demanda',
    'HEATCO, "Deliverable 5: Proposal for harmonised guidelines", EU 6th Framework Programme, 2006, Tables 0.3 and 0.4 (values of travel time savings for Spain)',
]
last = [q for q in d.paragraphs if q.text.startswith('US Department of Transportation, ITS Joint Program Office, benefits database entry 2013-B00847')][0]
for text in NEW_REFS:
    new = copy.deepcopy(last._p)
    last._p.addnext(new)
    np_ = Paragraph(new, last._parent)
    for r in np_.runs[1:]:
        r._r.getparent().remove(r._r)
    np_.runs[0].text = text
    last = np_

d.save(DST)
print("ok")
