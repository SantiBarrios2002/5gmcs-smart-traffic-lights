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

# 1  EC figures (section 2.1)
replace_in("Signal plans today are time-of-day",
    "The need is real: the European Commission study estimates that the average driver spends 11% of travel time "
    "in congestion and that traffic management can cut congestion CO₂ by 7–12% [1]. [TBD: check these figures in the study.]",
    "The need is real: in 2025 journeys in Barcelona took 41.1% longer than in free flow, and a rush-hour commuter "
    "lost 109 hours over the year [27].")
replace_in("Lower emissions and fuel",
    "traffic management reduces congestion CO₂ by 7–12% [1]; ",
    "fewer stops and less idling in queues save fuel and CO₂, which we value at the EU shadow cost of carbon [28]; ")
replace_in("The 24,400 vehicles per day",
    "For context, the EC study [1] estimates that congestion costs the EU nearly 100 billion euro a year (about 1% of GDP) "
    "and that traffic management reduces congestion CO₂ by 7–12%. It also assumes",
    "The scenario savings follow the method of the EC study [1], which takes a 10% congestion reduction from real-time "
    "traffic data and attributes half of it to 5G. It also assumes")

# 2  DGT 3.0 status
replace_in("In the sources we found, DGT 3.0",
    " [TBD: confirm the current status and scope of DGT 3.0 with the Ajuntament.]",
    " DGT 3.0 itself still operates in 2026, but the services the DGT lists are interurban warnings (connected V-16 "
    "beacons, emergency vehicles, roadworks) and no traffic-light data [56], so we assume that the Balmes signal feed "
    "is no longer in operational use.")

# 3  bus lane, cross streets
replace_in("The corridor is Carrer Balmes between",
    "[TBD: confirm whether the bus lane is exclusive all day, and which junctions have one-way or restricted cross streets.]",
    "No public source gives the hours of the bus lane, so we assume it is reserved for buses and taxis all day, which is "
    "the stricter case for the signal design. Since the pilot of 18 September 2026, cars turning right do so from the "
    "adjacent lane and give way to buses [10]. We take the direction of the cross streets from the street map; it "
    "changes the phase plans but not the radio design.")

# 4  SPaT/MAP size (Table 3, row F2)
t = d.tables[2]
assert t.rows[2].cells[0].text.startswith("F2")
cell(t, 2, 2, "SPATEM about 100–350 B, MAPEM about 0.5–1.4 kB, plus about 100 B of security; SPaT 10 Hz, MAP 1 Hz")
cell(t, 2, 4, "TS 22.185 R-5.2.1-003, R-5.2.3-001 [2]; SPATEM/MAPEM [17], [18]; size and rate [48], [49], [50]")

# 5  5QI
replace_in("TS 23.501 also defines delay-critical",
    "TS 23.501 also defines delay-critical V2X 5QIs down to 5 ms (5QI 85, 86) for remote driving and collision avoidance [15]. "
    "Showing that we do not need them is part of right-sizing the design. [TBD: check the 5QI numbers and values against the release the team fixes.]",
    "TS 23.501 (Table 5.7.4-1) also defines delay-critical GBR 5QIs with a 5 ms packet delay budget for V2X: 5QI 85 for "
    "remote driving and 5QI 86 for collision avoidance and high-automation platooning [15]. Showing that we do not need "
    "them is part of right-sizing the design.")

# 6  pole fibre
replace_in("Small cells (n78) on traffic-light",
    " [TBD: check pole fibre availability with the city.]",
    " Barcelona's municipal fibre shares ducts with the signal network, and the city's ICT specification allows a "
    "telecom module in signal cabinets and up to two telecom devices per signal pole [57]. Not every street has fibre "
    "[58], so we assume fibre at the Balmes cabinets and keep a connectivity cost per junction in the budget as a fallback.")

# 7  spectrum (section 4.3)
replace_in("PC5 sidelink at 5.9 GHz",
    "The 5905–5925 MHz part is limited to infrastructure-to-vehicle use, so for bidirectional sidelink we choose a channel "
    "below 5905 MHz [21]. [TBD: confirm the national assignment in the Spanish frequency table (CNAF) and the coexistence with ITS-G5.]",
    "A 20 MHz channel at 5905–5925 MHz is limited to infrastructure-to-vehicle use, and 5915–5925 MHz is shared with "
    "urban rail [21], so for bidirectional sidelink we use 5875–5895 MHz. In Spain the band is attributed to ITS in the "
    "national frequency table (CNAF) approved by Orden TDF/732/2026 [51], which predates the 20 MHz option. There is no "
    "agreed way for C-V2X and ITS-G5 to share a channel [52]; our choice follows the industry proposal that leaves "
    "5895–5915 MHz to ITS-G5 [53].")

# 8  operator
replace_in("Uu at 3.5 GHz (n78)",
    "so the carrier width depends on the operator chosen [TBD: choose the operator].",
    "so the usable carrier is 80 to 100 MHz depending on the operator; we assume a generic operator with a 100 MHz carrier.")

# 9  controller protocol
replace_in("Wired links at the junction",
    " [TBD: confirm which protocol Barcelona's controllers use.]",
    " No public source names the protocol of Barcelona's controllers, which are linked over TCP/IP to the city's "
    "central traffic system [58] and maintained by Etra and Kapsch [59]; we assume the supplier's own IP protocol, "
    "reached through the adapter.")

# 10 controller interfaces
replace_in("The five Balmes controllers were integrated once",
    " [TBD: check the controller interfaces with the Ajuntament.]",
    " Barcelona is renewing about 3,200 controllers under its 2026 maintenance contract, with remote real-time "
    "communication required [59], so we assume that the Balmes controllers offer an IP interface the adapter can use.")

# 11 phase-2 target
replace_in("Phase 2, the whole Balmes corridor",
    "Gate: a measurable improvement, e.g. 10% bus travel time [TBD: target].",
    "Gate: at least 10% lower mean peak bus travel time over the corridor (about 40 s per bus) and at least 35% less "
    "signal delay per bus, against the before baseline. Transit signal priority typically cuts bus travel time by "
    "8–12% [60], and our simulation saves 57.6 s per bus, about 13% of the corridor travel time at TMB's average commercial speed.")

# 12 existing detection (Table 13 row)
for tb in d.tables:
    for ri, r in enumerate(tb.rows):
        if "[TBD: check existing detection]" in r.cells[-1].text:
            cell(tb, ri, len(r.cells) - 1, "Assumption: the rest reuse existing loops (one per lane is usual in Barcelona [58])")

# 16 EU co-funding
replace_in("Funding: municipal public infrastructure",
    " [TBD: EU co-funding programmes].",
    ". EU co-funding could come from a Connecting Europe Facility Transport call for smart and interoperable mobility "
    "(Barcelona is a TEN-T urban node) [55] or from ERDF 2021–2027 urban development funds; the NextGenerationEU "
    "programme for urban transport is closed.")

# 17 route to market
replace_in("Route to market through Barcelona",
    " [TBD: validate this with the Ajuntament.]",
    " As a university project we have not contacted these partners; this is the route we would propose.")

# 18 spectrum (section 5.5)
replace_in("Spectrum: 5875–5925 MHz",
    "C-V2X and ITS-G5 must coexist [TBD: national assignment in the CNAF].",
    "C-V2X and ITS-G5 must coexist, with no agreed sharing mechanism yet [52], [53]; in Spain the band is attributed "
    "to ITS in the CNAF [51].")

# 19 NIS2
replace_in("Cybersecurity: C-ITS security",
    "the Commission sent Spain a reasoned opinion on 7 May 2025 for not having completed its transposition, and we found "
    "no completed transposition [29] [TBD: confirm the current status].",
    "Spain has not transposed it: after a reasoned opinion in May 2025 [29], the Commission referred Spain to the Court "
    "of Justice on 8 July 2026 [54], and the draft Spanish law lapsed when parliament was dissolved for the November "
    "2026 election, so the NIS1 rules still apply. Once transposed, the city's traffic centre would be covered as a road "
    "authority responsible for traffic management.")

# 3GPP releases in the reference list
for p in d.paragraphs:
    if "release to be fixed by the team" in p.text:
        rel = "Release 15 (V15.3.0)" if "TR 37.885" in p.text else "Release 17"
        set_text(p, p.text.replace("release to be fixed by the team", rel))
    if p.text.startswith("Specification clause numbers refer to the text read for each document"):
        set_text(p, "3GPP documents are cited at Release 17, except TR 37.885 (Release 15 study).")

NEW_REFS = [
    'CAR 2 CAR Communication Consortium, "RS_2077: SPATMAP Automotive Requirements", Basic System Profile Release 1.5.2 (SPATEM 10 Hz, complete MAPEM within 1 s), https://www.car-2-car.org/fileadmin/documents/Basic_System_Profile/Release_1.5.2/C2CCC_RS_2077_SPATMAP_AutomotiveRequirements.pdf',
    'Agentschap Wegen en Verkeer, Mobilidata, "SPATEM" message documentation (UPER-encoded example of 345 bytes), https://mobilidata-documentation.wegenenverkeer.be/docs/doc/Messages/SPATEM',
    'US DOT FHWA, "FHWA-JPO-20-812: Connected vehicle message and application analysis" (Leidos, Jun. 2020), pp. 38 and 41 (SPaT 10 Hz, MAP 1 Hz), https://rosap.ntl.bts.gov/view/dot/50751/dot_50751_DS1.pdf',
    'Gobierno de España, Orden TDF/732/2026, de 10 de julio, por la que se aprueba el Cuadro Nacional de Atribución de Frecuencias, BOE 17 Jul. 2026, BOE-A-2026-15661, https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-15661',
    'ETSI, "TR 103 766 V1.1.1: Intelligent Transport Systems (ITS); Pre-standardization study on co-channel co-existence between IEEE- and 3GPP-based ITS technologies in the 5 GHz frequency band", Sep. 2021, https://www.etsi.org/deliver/etsi_tr/103700_103799/103766/01.01.01_60/tr_103766v010101p.pdf',
    '5GAA, "Position paper on European road ITS deployment", Mar. 2024, https://5gaa.org/content/uploads/2024/03/5gaa-position-paper-european-road-its-deployment.v3.pdf',
    'European Commission, "Commission refers Ireland, Spain, France and the Netherlands to the Court of Justice for failing to transpose rules on cybersecurity" (NIS2), press release IP/26/1499, 8 Jul. 2026, https://ec.europa.eu/commission/presscorner/detail/en/ip_26_1499',
    'European Climate, Infrastructure and Environment Executive Agency (CINEA), "Connecting Europe Facility, Transport: Intelligent Transport Systems", https://cinea.ec.europa.eu/programmes/connecting-europe-facility/transport-infrastructure/intelligent-transport-systems-eu_en',
    'Dirección General de Tráfico, "DGT 3.0" (updated 9 Jul. 2026), https://www.dgt.es/muevete-con-seguridad/tecnologia-e-innovacion-en-carretera/dgt-3.0, and "Más conectados, más visibles", 28 Apr. 2026, https://www.dgt.es/comunicacion/noticias/20260428-mas-conectados-mas-visibles',
    'Ajuntament de Barcelona, Institut Municipal d\'Informàtica, "Annex 3: Guia/Especificacions TIC en projectes d\'obres", https://bcnroc.ajuntament.barcelona.cat/jspui/bitstream/11703/84719/8/MG_PDTIC_Annex3.pdf',
    'P. Martí, "Sistema de control semafòric de Barcelona", bachelor\'s thesis, Universitat Autònoma de Barcelona, 2023, https://ddd.uab.cat/pub/tfg/2023/282737/TFG_PAU_MARTI.pdf',
    'Merca2, "Barcelona adjudica el mantenimiento de sus semáforos a Etra y Kapsch", 30 Jul. 2026, https://www.merca2.es/2026/07/30/barcelona-adjudica-mantenimiento-semaforos-etra-kapsch-2427106/',
    'US Department of Transportation, ITS Joint Program Office, benefits database entry 2013-B00847 (citing TCRP Synthesis 83, "Bus and Rail Transit Preferential Treatments in Mixed Traffic": bus travel time savings of 2-18%, typically 8-12%), https://www.itskrs.its.dot.gov/2013-b00847',
]
last = [q for q in d.paragraphs if q.text.startswith('US Department of Transportation, ITS Joint Program Office, "Roadside Signal')][0]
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
