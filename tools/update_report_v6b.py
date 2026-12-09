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


p = find("Bus priority and the counterfactual")
set_text(p, p.text.rstrip() + " Each bus is assumed to carry 20 passengers through the corridor. TMB's 2025 figures give "
    "14.1 passengers on board on average across the whole network (220.45 million trips of 2.60 km over 40.65 million "
    "vehicle-km) [63]. Line 7, the only one of the four Balmes lines among TMB's ten busiest, had 6.4 million validations "
    "in 2024 [65] over about 0.93 million vehicle-km a year (our calculation on the GTFS feed [13]), 1.32 times the "
    "network's boardings per vehicle-km, which points to about 19 passengers on board along its whole route. The central "
    "Balmes stretch is one of the busier parts of these routes, so we use 20, and test 14.1 to 30 in the sensitivity "
    "analysis.", bold_lead=None)

t = d.tables[12]
assert t.rows[8].cells[0].text.startswith("Passengers per bus")
cell(t, 8, 2, "TMB network average 14.1 [63]; line 7 about 19 (own calculation [13], [65]); sensitivity 14.1–30")

last = [q for q in d.paragraphs if q.text.startswith('HEATCO, "Deliverable 5')][0]
new = copy.deepcopy(last._p); last._p.addnext(new)
np_ = Paragraph(new, last._parent)
for r in np_.runs[1:]:
    r._r.getparent().remove(r._r)
np_.runs[0].text = ('TMB, "Les línies de bus H6, H4 i H8, les més utilitzades durant l\'any 2024" (line 7: 6.4 million '
    'validations, seventh busiest line; 215.3 million bus validations in total), press release, 2025, '
    'https://noticies.tmb.cat/sala-de-premsa/linies-de-bus-h6-h4-h8-mes-utilitzades-durant-lany-2024')
d.save(DST)
print("ok")
