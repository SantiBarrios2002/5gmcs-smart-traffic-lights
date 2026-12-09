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

set_text(find("We apply the case to Carrer Balmes"),
    "We apply the case to Carrer Balmes in Barcelona, which is one-way southbound between Gran Via and "
    "Avinguda Diagonal: 11 signalised junctions over 1.28 km. The case is a public-value case: the return "
    "comes mainly as travel-time savings, valued with the method of the European Commission's 5G "
    "socio-economic study, and all costs are counted whoever pays them. The CAPEX is about 0.63 million euro "
    "(about 57,000 euro per junction), plus 0.18 million euro to renew the electronics in year 6. Against "
    "business as usual (no signal priority on Balmes today) the 10-year NPV is 3.6, 4.2 and 6.3 million euro "
    "in the low, base and high scenarios, mostly from faster buses. Because buses could also get priority from "
    "loop detectors without 5G, we compare the two options: the 5G design is worth more than loop-based "
    "priority in the base and high scenarios (by 0.6 and 2.6 million euro) and about the same in the low one. "
    "It breaks even with the loop option at a 5.5% reduction in car delay, close to the share of the "
    "congestion benefit that the European Commission attributes to 5G. Vehicle and bus flows come from our own "
    "calculation on official data and the bus saving from our own simulation; the other inputs are "
    "assumptions, so the results are indicative.")

p = find("The case is a public-value case: the city pays")
set_text(p, p.text.replace("(Balmes_NPV_model_v2.xlsx)", "(Balmes_NPV_model_v3.xlsx)"))

p = find("Costs follow a social cost-benefit analysis")
set_text(p, p.text.replace("assuming a 5 to 7 year life.",
    "assuming a 5 to 7 year life, and the residual value of the assets at year 10 is credited, as EU "
    "appraisal guidance requires [28] (0.14 million euro: small cells, civil works and integration on a "
    "15-year life, renewed electronics on a 6-year life)."))

bus_p = find("Bus priority: what 5G adds.")
set_text(bus_p,
    "Following EU appraisal guidance [28], the project is compared with business as usual: Balmes has no "
    "signal priority today, and the September 2026 bus pilot changed only the street layout [10]. The bus "
    "benefit therefore uses the simulated saving against no priority, 57.6 s per trip (Table 16). Loop-based "
    "transit signal priority, which needs no 5G, is evaluated as an alternative option with US DOT unit costs "
    "[47]: about 8,000 euro per junction plus the bus emitters, 124,000 euro in total. It would capture 52.5 s "
    "of those 57.6 s, so it is the benchmark the 5G design has to beat.",
    "Bus priority and the counterfactual.")

t12 = table_after("Table 12.")
cell(t12, 2, 1, "284 bus trips per day × 330 days × 57.6 s saved by V2X priority / 3,600, times 30 "
                "passengers and 12 EUR/h")
cell(t12, 2, 2, "1,500 bus-hours, 44,986 passenger-hours saved")
cell(t12, 2, 3, "539,827")
cell(t12, 5, 3, "713,245")

t13 = table_after("Table 13.")
cell(t13, 9, 0, "Bus signal delay saved per trip, V2X priority vs business as usual")
cell(t13, 9, 1, "57.6 s")
cell(t13, 9, 2, "Own simulation (Table 16): 78.9 s -> 21.3 s")
cell(t13, 10, 0, "Bus signal delay saved per trip, loop-based priority (alternative option)")
cell(t13, 10, 1, "52.5 s")
cell(t13, 10, 2, "Own simulation (Table 16): 78.9 s -> 26.4 s")

set_text(find("Here I0 is the corridor CAPEX"),
    "Here I0 is the corridor CAPEX, Bt the yearly benefits and Ct the yearly costs (OPEX, plus the renewal of "
    "the electronics in year 6, minus the residual value in year 10), and r is the public discount rate. We "
    "use 4% as a prudent base: the EU appraisal guidance for 2021–2027 gives 3% as the default real social "
    "discount rate, and 4% was the value in the 2014–2020 guidance [28]. At 3% the NPV would be 3.8, 4.5 and "
    "6.6 million euro in the Low, Base and High scenarios (3.8 million for the loop-based option). We also "
    "report the payback year, the IRR and the benefit-cost ratio.")

cap14 = find("Table 14.")
for r in [r for r in cap14.runs if "CAPEX in year 0" in r.text]:
    r.text = r.text.replace("CAPEX in year 0 and renewal in year 6, 70% of benefits in year 1; buses credited "
                            "with what V2X adds over loop-based priority)",
                            "CAPEX in year 0, renewal in year 6, residual value in year 10, 70% of benefits in "
                            "year 1; against business as usual, with loop-based priority as the alternative "
                            "option)")
t14 = table_after("Table 14.")
vals = [
    ["Annual benefits at full effect", "626,536", "713,245", "973,372"],
    ["of which bus passengers", "539,827", "539,827", "539,827"],
    ["Present value of CAPEX, renewal and residual value", "670,426", "670,426", "670,426"],
    ["Present value of OPEX", "676,611", "676,611", "676,611"],
    ["NPV against business as usual", "3,554,000", "4,232,000", "6,267,000"],
    ["Benefit-cost ratio", "3.6", "4.1", "5.7"],
    ["IRR", "73%", "84%", "117%"],
    ["Payback (year)", "2", "2", "2"],
]
for r, row in enumerate(vals, start=1):
    for c, v in enumerate(row):
        cell(t14, r, c, v)
add_row_after_last(t14, ["NPV of the loop-based priority option", "3,623,000", "3,623,000", "3,623,000"])
add_row_after_last(t14, ["5G option minus loop-based option", "-69,000", "609,000", "2,644,000"])
for c in t14.rows[-1].cells:
    for r in c.paragraphs[0].runs:
        r.bold = True

set_text(find("In the base scenario the annual benefits are about"),
    "Against business as usual the 5G design pays back in year 2 in every scenario: in the base scenario the "
    "annual benefits are about 713,000 euro, of which 540,000 are for bus passengers, 166,000 for car "
    "occupants' time, and only about 6,600 for fuel and 330 for CO₂ (about 10 t of CO₂ per year on a corridor "
    "of 1.3 km). Most of the bus value, however, could also be obtained with loop-based priority, whose NPV "
    "is 3.6 million euro for a fifth of the cost. The decision between the two options depends on the car "
    "delay saving: the 5G design is better by 0.6 million euro in the base scenario and 2.6 million euro in "
    "the high one, and the two are practically equal in the low one (-0.07 million euro). The break-even "
    "point is a 5.5% reduction in car delay, just above the 5% share that the European Commission attributes "
    "to 5G and well below the 10% of the base scenario and the 25.8% measured in Pittsburgh.")

cap15 = find("Table 15.")
for r in [r for r in cap15.runs if "against the car" in r.text]:
    r.text = r.text.replace("and the bus signal delay saved per trip.",
                            "and the bus signal delay credited per trip.")
t15 = table_after("Table 15.")
grid = [
    ["Car delay saving \\ bus delay credited per trip", "0 s (no bus benefit)", "5.1 s (only what V2X adds "
     "over loops)", "24 s (v1 assumption)", "57.6 s (V2X vs business as usual, base)"],
    ["5% (Low)", "-669", "-295", "1,091", "3,554"],
    ["10% (Base)", "10", "383", "1,769", "4,232"],
    ["25% (High)", "2,044", "2,418", "3,804", "6,267"],
]
for r, row in enumerate(grid):
    for c, v in enumerate(row):
        cell(t15, r, c, v)

set_text(find("With buses credited only with what V2X adds over loops"),
    "Against business as usual the result stays positive under every sensitivity we tested: the base NPV is "
    "2.4 million euro at a value of time of 8 euro per hour and 7.9 million at 20 euro per hour, and 3.6 "
    "million euro with half of the vehicles. Table 15 also shows the most pessimistic reading, in which 5G is "
    "credited only with the 5.1 s it adds over loops: the case is then negative in the low scenario and "
    "modest in the base one. The conclusion is that the 5G design is justified over a conventional "
    "loop-based system when retiming from vehicle data reduces car delay by more than about 5.5%, which the "
    "literature values in Table 11 support. [TBD: replace the assumed passengers per bus and value of time "
    "with TMB data and Spanish guidance.]")

p = find("Two results matter for the business case.")
set_text(p, p.text.replace("The NPV therefore credits V2X only with those 5 s (section 5.2).",
                           "This is why the results above compare the 5G design with loop-based priority as an "
                           "alternative option, and not only with business as usual."))

p = find("The design combines direct PC5 sidelink")
old = p.text
i = old.index("the CAPEX is about 0.63 million euro")
j = old.index("Barcelona's earlier DGT 3.0 pilot")
set_text(p, old[:i] + "the CAPEX is about 0.63 million euro plus 0.18 million euro of renewal in year 6. Against "
    "business as usual the 10-year NPV is 3.6 to 6.3 million euro, mostly from bus priority. Compared with "
    "loop-based priority, which needs no 5G, the design is worth 0.6 million euro more in the base scenario "
    "and breaks even at a 5.5% reduction in car delay. " + old[j:])

last = [q for q in d.paragraphs if q.text.startswith("Team 1, 5GMCS, \"Link budget")][0]
new = copy.deepcopy(last._p)
last._p.addnext(new)
np_ = Paragraph(new, last._parent)
np_.runs[0].text = ('US Department of Transportation, ITS Joint Program Office, "Roadside Signal '
    'Preemption/Priority" (cost database entry: 5,000-6,000 USD capital and 200-1,000 USD per year O&M per '
    'intersection, 2005; 10-year life), https://www.itskrs.its.dot.gov/its/benecost.nsf/ID/55c8d6f87b7221bc85256f1f00618ecb')
for r in np_.runs[1:]:
    r._r.getparent().remove(r._r)

d.save(DST)
print("ok")
