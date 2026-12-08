"""Build the revised copy of the report: adds the protocol section, link budget, sidelink
capacity, latency budget and bus-priority check, renumbers tables and figures, adds refs."""
import copy
import csv
import re
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches

SRC, DST, REPO = sys.argv[1], sys.argv[2], sys.argv[3]
d = docx.Document(SRC)
body = d.element.body
P = d.paragraphs
anchor_para = {k: P[i] for k, i in dict(sl34=119, lb=157, arch=162, bus=212, core=165,
                                         concl=232, lastref=264).items()}
assert anchor_para["lb"].text.startswith("Link budget.")
assert anchor_para["arch"].text.startswith("Vehicles reach the junction directly")
assert anchor_para["bus"].text.startswith("Without any bus benefit")
assert anchor_para["sl34"].text.startswith("Sidelink channel load")
NEW = set()          # ids of elements we created


def mark(el):
    NEW.add(id(el))
    for sub in el.iter():
        NEW.add(id(sub))
    return el


def para(text, bold_lead=None, style="Body Text"):
    p = d.add_paragraph(style=style)
    if bold_lead:
        p.add_run(bold_lead).bold = True
        p.add_run(" ")
    # split [n] citations into their own runs like the original
    for part in re.split(r"(\[\d+\](?:, \[\d+\])*)", text):
        if part:
            p.add_run(part)
    return mark(p._p)


def heading2(text):
    p = d.add_paragraph(text, style="Heading 2")
    return mark(p._p)


def caption(kind, key, text):
    p = d.add_paragraph(style="Epígrafe")
    pPr = p._p.get_or_add_pPr()
    if kind == "Table":
        pPr.append(OxmlElement("w:keepNext"))
    p.add_run(f"{kind} ")
    for typ, val in [("begin", None), ("instr", f" SEQ {kind} \\* ARABIC "), ("separate", None),
                     ("num", f"@@{key}@@"), ("end", None)]:
        r = p.add_run()
        if typ == "instr":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = val
            r._r.append(it)
        elif typ == "num":
            r.text = val
        else:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), typ)
            r._r.append(fc)
    p.add_run(". " + text)
    return mark(p._p)


def figure(path, width=6.0):
    p = d.add_paragraph(style="Figure")
    p.add_run().add_picture(path, width=Inches(width))
    return mark(p._p)


def table(header, rows, widths):
    t = d.add_table(rows=1 + len(rows), cols=len(header))
    tbl = t._tbl
    tblPr = tbl.tblPr
    for el in list(tblPr):
        tblPr.remove(el)
    st = OxmlElement("w:tblStyle"); st.set(qn("w:val"), "Tablaconcuadrcula"); tblPr.append(st)
    w = OxmlElement("w:tblW"); w.set(qn("w:w"), str(sum(widths))); w.set(qn("w:type"), "dxa")
    tblPr.append(w)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    grid = tbl.tblGrid
    for gc, wd in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(wd))
    for ri, row in enumerate([header] + rows):
        tr = t.rows[ri]
        if ri == 0:
            trPr = tr._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit")); trPr.append(OxmlElement("w:tblHeader"))
        for ci, val in enumerate(row):
            cell = tr.cells[ci]
            tcPr = cell._tc.get_or_add_tcPr()
            tcw = OxmlElement("w:tcW"); tcw.set(qn("w:w"), str(widths[ci])); tcw.set(qn("w:type"), "dxa")
            tcPr.append(tcw)
            shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto")
            shd.set(qn("w:fill"), "D9E2F3" if ri == 0 else "FFFFFF"); tcPr.append(shd)
            p = cell.paragraphs[0]
            p.style = d.styles["Table Header" if ri == 0 else "Table Body"]
            sp = OxmlElement("w:spacing"); sp.set(qn("w:before"), "40"); sp.set(qn("w:after"), "40")
            p._p.get_or_add_pPr().append(sp)
            p.add_run(str(val))
    return mark(tbl)


def insert_after(anchor, elements):
    for el in elements:
        anchor.addnext(el)
        anchor = el
    return anchor


def replace_in_runs(p, old, new, unbold=False):
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            if unbold:
                r.bold = None
            return True
    raise SystemExit(f"not found: {old}")


# ------------------------------------------------------------------ data
lb = list(csv.DictReader(open(f"{REPO}/results/link_budget.csv")))
sl_rows = [l for l in open(f"{REPO}/results/sidelink_load.md").read().splitlines()
           if l.startswith("| ") and ("equipped" in l)]
bus_rows = [l for l in open(f"{REPO}/results/bus_priority.md").read().splitlines()
            if l.startswith("| ") and "priority" in l.lower() and "Mode" not in l]
cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
FIG = f"{REPO}/figures"

# ------------------------------------------------------------------ 3.4: one sentence
insert_after(anchor_para["sl34"]._p, [para(
    "Section 4.3 refines this estimate with the real resource grid: at 1 Hz a fully equipped "
    "jam still fills a QPSK channel, so the design uses 16QAM near the junction and relies on "
    "collective perception messages.")])

# ------------------------------------------------------------------ 4.3 link budget
lb_table_rows = []
for r in lb:
    lb_table_rows.append([r["link"], r["flows"], r["eirp_dbm"], r["alloc_mhz"],
                          r["required_snr_db"].replace("-0.0", "0.0"),
                          f'{r["shadow_margin_db"]} + {r["interference_margin_db"]}',
                          r["max_pathloss_db"], r["max_range_m"]])
els = [
    para("We computed the budget for every radio link of the design with the scripts in the "
         "project repository [46] (link_budget.py). Path loss follows the TR 38.901 UMi street-"
         "canyon model [23] for vehicle–RSU and vehicle–small-cell links (RSU at 5 m, small cell "
         "at 8 m, vehicle at 1.5 m) and the TR 37.885 urban model [42] for vehicle–vehicle links. "
         "The noise floor is −174 dBm/Hz plus the bandwidth actually occupied plus the receiver "
         "noise figure (9 dB vehicle, 7 dB RSU, 5 dB gNB). The required SNR follows from the bit "
         "rate each flow needs, through the attenuated Shannon bound fitted to LTE link curves, "
         "0.6·log2(1+SNR) [43]. Every link keeps a 3 dB interference margin and a shadowing "
         "margin of 1.28σ, so that it closes at 90% of positions at the edge. A PC5 message is "
         "300 B plus about 100 B of security overhead, sent in one 0.5 ms slot on 30 of the 51 "
         "PRB of the 20 MHz channel. Table @@T:lb@@ gives the results; transmit powers, gains "
         "and heights are our assumptions and are listed in the repository.", "Link budget."),
    caption("Table", "T:lb", "Link budget per radio link, 90% edge reliability (ranges above "
            "1 km are limited by interference and channel load, not by noise)."),
    table(["Link", "Flows", "EIRP (dBm)", "BW (MHz)", "Req. SNR (dB)", "Margins (dB)",
           "Max path loss (dB)", "Max range (m)"], lb_table_rows,
          [2050, 1350, 750, 750, 800, 950, 900, 850]),
    para(""),
    figure(f"{FIG}/lb_pc5_margin.png"),
    caption("Figure", "F:pc5", "Link margin of the PC5 links against distance. The dashed line "
            "is the range TS 22.185 requires (4 s at a 100 km/h closing speed, 111 m)."),
    para("Along Balmes every PC5 link closes far beyond the 111 m that TS 22.185 asks for and "
         "the 133 m between junctions: about 580 m from a vehicle to the RSU and 800 m from the "
         "RSU to a vehicle. A bus in between (NLOSv) costs about 9 dB and still leaves more than "
         "1 km.", "Range is not the limit in line of sight."),
    para("A vehicle on a cross street, with buildings in the way, reaches the RSU only up to "
         "about 115 m, and two vehicles around a corner only about 110 m. This is why the RSU "
         "sits in the middle of the junction, where it sees all four approaches in line of "
         "sight, and why it relays warnings between cross streets.", "Corners are the limit."),
    para("A 1 Mbit/s priority request on 20 PRB closes to about 800 m in line of sight but only "
         "about 170 m without it. One small cell every three junctions (about 400 m apart, so at "
         "most about 200 m to a vehicle) therefore works if the cells are placed with line of "
         "sight along the main street. The downlink, at 37 dBm, is not limiting.",
         "On n78 the vehicle uplink is the weak direction."),
    para("The radio link to a small cell closes, but four 10 Mbit/s cameras at each of three "
         "junctions need about 120 Mbit/s, roughly the whole uplink of a 100 MHz DDDSU carrier "
         "(114–130 Mbit/s even in ideal single-user conditions). Analysing video at the junction "
         "and sending object lists (about 1 Mbit/s) is therefore required, not just cheaper.",
         "Raw video is a capacity problem, not a range one."),
    para("The estimate of section 3.4 is refined in sidelink_load.py. One 400 B message needs "
         "30 PRB at QPSK rate 1/2 (one message per 0.5 ms slot: 2,000 messages/s, 6.4 Mbit/s "
         "useful) or 15 PRB at 16QAM rate 1/2 (two per slot: 4,000 messages/s). Within the "
         "RSU's 300 m there are about 2,000 vehicles at full jam in the Eixample grid. Table "
         "@@T:sl@@ gives the channel busy ratio (CBR) if every equipped vehicle sends at 10 Hz, "
         "and the rate that congestion control [44] has to impose to keep the CBR at 0.65.",
         "Sidelink capacity."),
    caption("Table", "T:sl", "Load on one 20 MHz PC5 channel within 300 m of the RSU."),
    table(["Scenario", "Vehicles in range", "CBR at 10 Hz, QPSK", "Allowed rate, QPSK",
           "CBR at 10 Hz, 16QAM", "Allowed rate, 16QAM"], [cells(l) for l in sl_rows],
          [1900, 1000, 1150, 1750, 1150, 1450]),
    para(""),
    figure(f"{FIG}/sl_channel_load.png"),
    caption("Figure", "F:sl", "Channel busy ratio and the message rate congestion control "
            "allows, against the number of equipped vehicles within 300 m."),
    para("Congestion control is already active at peak hour with 30% of vehicles equipped. "
         "With every vehicle equipped in a jam, QPSK cannot carry even the 1 Hz minimum CAM "
         "rate. The design therefore uses 16QAM near the junction, which still closes over "
         "several hundred metres in line of sight, and relies on collective perception: one "
         "RSU or vehicle reports many objects in a single CPM, so not every vehicle needs to "
         "transmit at 10 Hz."),
]
insert_after(anchor_para["lb"]._p, els)
anchor_para["lb"]._p.getparent().remove(anchor_para["lb"]._p)

# ------------------------------------------------------------------ new 4.5 protocols
proto_rows = [
    ["V2V", "Vehicle ↔ vehicle", "PC5 broadcast, 5.9 GHz", "CAM, DENM, CPM",
     "Facilities / TS 103 097 / BTP + GeoNetworking / LTE-V2X or NR-V2X sidelink", "Safety"],
    ["V2I", "Vehicle, bus → RSU", "PC5 broadcast", "CAM, CPM, SREM", "As V2V", "F1, F3"],
    ["I2V", "RSU → vehicles", "PC5 broadcast", "SPATEM, MAPEM, SSEM, DENM", "As V2V", "F2, F3"],
    ["V2N", "Vehicle, bus, ambulance ↔ corridor MEC", "Uu n78 → N3 → N6, V2X slice",
     "SREM, SSEM, CAM, SPATEM", "Same message / AMQP 1.0 / TLS / TCP / IP / NR user plane",
     "F3, F1 without RSU"],
    ["P2N", "Phone ↔ corridor MEC", "Uu n78", "VAM, crossing request, warning",
     "App over HTTPS or AMQP / IP / NR user plane", "F6"],
    ["Sensors", "Camera, radar → junction edge", "Ethernet or fibre", "Video, object lists",
     "RTSP/RTP, ONVIF", "F4"],
    ["Control", "Junction edge ↔ signal controller", "Ethernet in the cabinet",
     "Phase commands, signal state", "UNE 135401-4/-5 or vendor protocol", "F5"],
    ["Corridor", "Junction edge ↔ corridor MEC", "Fibre (Uu as backup)",
     "Object lists, queues, offsets", "AMQP 1.0 / TLS / IP", "F5, F7"],
    ["City", "Corridor MEC ↔ traffic centre", "IP backhaul", "Policies, plans, traffic data",
     "DATEX II, HTTPS", "F7"],
    ["Policy", "PCF → vehicle, gNB", "N1, N2 (control plane)", "V2X policy, PC5 QoS",
     "NAS, NGAP", "All PC5"],
    ["Security", "PKI ↔ vehicles, RSUs", "Uu or fixed IP",
     "Enrolment, authorisation tickets, revocation lists", "ETSI TS 102 941 over HTTPS", "All"],
    ["Time", "GNSS, PTP master → RSUs, controllers", "Satellite, fibre", "Time reference",
     "GNSS, IEEE 1588", "F2, green waves"],
]
els = [
    heading2("Links, interfaces and protocols"),
    para("This section answers, link by link, who talks to whom and with which protocol. Table "
         "@@T:proto@@ lists every link of Figure @@F:arch@@, and Figure @@F:lat@@ shows how each "
         "time-critical flow spends its latency budget."),
    para("Vehicles never address each other: on PC5 every message is a broadcast that any "
         "receiver in range may use. Three message types travel between vehicles. The "
         "Cooperative Awareness Message (CAM) carries position, speed, heading and vehicle type "
         "at 1–10 Hz [16]. The Decentralised Environmental Notification Message (DENM) reports an "
         "event, such as hard braking or an approaching ambulance, when it happens and while it "
         "lasts [36]. The Collective Perception Message (CPM) carries the objects that a "
         "vehicle's or RSU's sensors detect, including cars and pedestrians without V2X [37]. The "
         "junction adds SPATEM and MAPEM (light state, time to change and lane geometry) and "
         "answers a bus's or ambulance's SREM with an SSEM [17]. Pedestrians' phones use the VRU "
         "Awareness Message (VAM) [38].", "What vehicles say to each other."),
    para("The same ASN.1-encoded messages travel over both radio paths. On PC5 they use the "
         "ETSI ITS stack: facilities layer, security header and signature (TS 103 097) [34], the "
         "Basic Transport Protocol over GeoNetworking [31], [32], and the LTE-V2X access layer "
         "(EN 303 613) [33] or the NR-V2X sidelink, with no IP and no network involved. Over Uu "
         "they travel inside an IP PDU session of the V2X slice to the corridor MEC, using AMQP "
         "1.0 over TLS as in the C-Roads IP-based interface [39], with geographic topics so that "
         "a vehicle only receives messages for the junctions around it. This is what lets an "
         "ambulance 500 m away, out of PC5 range, still reach the corridor in about 0.16 s.",
         "One message set, two transports."),
    para("Between the gNB and the edge UPF the user plane runs over N3 (GTP-U) and leaves to the "
         "MEC over N6 (plain IP). The PCF provisions V2X policy and PC5 parameters to the vehicle "
         "over N1 and to the gNB over N2 [24]. V1, between the vehicle's V2X application and the "
         "V2X application server, carries the AMQP session; 3GPP leaves its content to the "
         "application [24].", "Inside the 5G system."),
    para("Cameras stream to the junction edge box over Ethernet or fibre (RTSP/RTP, with ONVIF "
         "for configuration), and only object lists leave the junction. The edge box talks to "
         "the signal controller over Ethernet in the controller's own protocol; Spanish "
         "controllers commonly implement UNE 135401-4 (type M) or UNE 135401-5 (type V) [40]. "
         "[TBD: confirm which protocol Barcelona's controllers use.] Traffic data leaves the "
         "corridor towards the city platform and third parties in DATEX II [41]. Vehicles and "
         "RSUs obtain their certificates from the PKI over HTTPS following ETSI TS 102 941 [35], "
         "and junction cabinets share a common time base (GNSS, with IEEE 1588 PTP over the "
         "fibre) [45] so that green-wave offsets line up.", "Wired links at the junction."),
    caption("Table", "T:proto", "Who talks to whom: every link, its interface, messages and "
            "protocol stack (flows as in Table @@T:flows@@)."),
    table(["Link", "Between", "Interface", "Messages", "Protocol stack (top to bottom)", "Flows"],
          proto_rows, [1050, 1650, 1400, 1500, 2450, 976]),
    para(""),
    figure(f"{FIG}/lat_budget.png"),
    caption("Figure", "F:lat", "Share of the latency budget used by each time-critical flow "
            "(colours are the successive components)."),
    para("Figure @@F:lat@@ breaks down the latency of each time-critical flow (latency_budget.py; "
         "the component values are typical figures and our assumptions). The PC5 flows use about "
         "half of their 100 ms. The priority request over Uu takes about 0.16 s of its 0.5 s "
         "target, and its largest single term is the last hop to the signal controller (about "
         "100 ms), not the radio. For an ambulance 500 m away at 50 km/h (36 s from the "
         "junction), even the worst case for clearing the cross street (7 s minimum green, 3 s "
         "amber and 2 s all-red) leaves 24 s of margin: the signal timings, not the network, set "
         "how early the request must be sent."),
]
insert_after(anchor_para["arch"]._p, els)

# ------------------------------------------------------------------ 5.3 bus check
els = [
    para("Because the case rests on bus priority, we simulated a southbound bus on Balmes "
         "through the 11 signals (bus_priority_sim.py: 90 s cycle, 50 s green on Balmes, bus at "
         "20 km/h, four stops, green extension and early green of up to 10 s each). Table "
         "@@T:bus@@ gives the signal delay per trip.", "Check of the bus assumption."),
    caption("Table", "T:bus", "Simulated signal delay of a southbound bus trip through the 11 "
            "junctions (20,000 trips; signal delay only, no queues)."),
    table(["Mode", "Mean delay (s)", "90th percentile (s)", "Reduction"],
          [cells(l) for l in bus_rows], [3026, 2000, 2000, 2000]),
    para(""),
    para("Two results matter for the business case. First, the simulated saving with V2X "
         "priority (about 58 s per trip) is more than twice the 24 s the model assumes (20% of "
         "2 min), so the bus-passenger benefit of Table @@T:res@@ looks conservative, even though "
         "the simulation ignores queues and the cost to cross streets. Second, most of the gain "
         "comes from the priority logic itself: priority triggered by a loop detector already "
         "gives 67%, and V2X adds about 6 points (about 5 s per trip) through its earlier "
         "warning. The value of V2X over conventional loop-based priority is therefore "
         "conditional, schedule-aware priority, coverage of every approach without cutting the "
         "road surface, and the ambulance case, rather than a large extra delay saving. [TBD: "
         "decide whether the NPV should use loop-based priority as the baseline.]"),
]
insert_after(anchor_para["bus"]._p, els)

# ------------------------------------------------------------------ small text edits
replace_in_runs(anchor_para["core"], "[TBD: detail the procedures from TS 23.287.]",
                "Section 4.5 lists the reference points used.", unbold=True)
replace_in_runs(anchor_para["concl"], "complete the link budgets and the national assignment",
                "complete the national assignment")

# ------------------------------------------------------------------ references 31-46
refs = [
    'ETSI, "EN 302 636-4-1: Intelligent Transport Systems (ITS); Vehicular Communications; GeoNetworking; Part 4: Geographical addressing and forwarding for point-to-point and point-to-multipoint communications; Sub-part 1: Media-Independent Functionality"',
    'ETSI, "EN 302 636-5-1: Intelligent Transport Systems (ITS); Vehicular Communications; GeoNetworking; Part 5: Transport Protocols; Sub-part 1: Basic Transport Protocol"',
    'ETSI, "EN 303 613 V1.1.1: Intelligent Transport Systems (ITS); LTE-V2X Access layer specification for Intelligent Transport Systems operating in the 5 GHz frequency band", 2020, https://www.etsi.org/deliver/etsi_en/303600_303699/303613/01.01.01_30/en_303613v010101v.pdf',
    'ETSI, "TS 103 097: Intelligent Transport Systems (ITS); Security; Security header and certificate formats"',
    'ETSI, "TS 102 941: Intelligent Transport Systems (ITS); Security; Trust and Privacy Management"',
    'ETSI, "EN 302 637-3: Intelligent Transport Systems (ITS); Vehicular Communications; Basic Set of Applications; Part 3: Specifications of Decentralized Environmental Notification Basic Service" (DENM)',
    'ETSI, "TS 103 324: Intelligent Transport Systems (ITS); Vehicular Communications; Basic Set of Applications; Collective Perception Service" (CPM)',
    'ETSI, "TS 103 300-3: Intelligent Transport Systems (ITS); Vulnerable Road Users (VRU) awareness; Part 3: Specification of VRU awareness basic service" (VAM)',
    'C-Roads Platform, "C-ITS IP Based Interface Profile" (AMQP 1.0, TLS, quadtree geographic addressing; summary at https://monotch-support.github.io/local-actor-api-v2/c-roads)',
    'AENOR, "UNE 135401-4:2003 IN and UNE 135401-5:2003 IN: Equipamiento para la señalización vial. Reguladores de tráfico. Protocolo de comunicaciones tipo M / tipo V"',
    'CEN, "EN 16157: Intelligent transport systems; DATEX II data exchange specifications for traffic management and information"',
    '3GPP, "TR 37.885: Study on evaluation methodology of new Vehicle-to-Everything (V2X) use cases for LTE and NR", Table 6.2.1-1 (V2V path loss), release to be fixed by the team',
    'P. Mogensen et al., "LTE Capacity Compared to the Shannon Bound", IEEE 65th Vehicular Technology Conference (VTC2007-Spring), 2007',
    'ETSI, "TS 103 574 V1.1.1: Intelligent Transport Systems (ITS); Congestion Control Mechanisms for the C-V2X PC5 interface; Access layer part", Nov. 2018, https://www.etsi.org/deliver/etsi_ts/103500_103599/103574/01.01.01_60/ts_103574v010101p.pdf',
    'IEEE, "1588-2019: IEEE Standard for a Precision Clock Synchronization Protocol for Networked Measurement and Control Systems"',
    'Team 1, 5GMCS, "Link budget, sidelink load, latency and bus-priority scripts and animations", project repository, 2026, https://github.com/SantiBarrios2002/5gmcs-smart-traffic-lights',
]
last = anchor_para["lastref"]._p
for txt in refs:
    new = copy.deepcopy(last)
    for r in new.findall(qn("w:r")):
        new.remove(r)
    rr = OxmlElement("w:r"); t = OxmlElement("w:t"); t.text = txt
    t.set(qn("xml:space"), "preserve"); rr.append(t); new.append(rr)
    last.addnext(mark(new))
    last = new

# ------------------------------------------------------------------ renumber tables, figures
seq_num = {"Table": 0, "Figure": 0}
old_map = {"Table": {}, "Figure": {}}
key_num = {}
for p in body.iter(qn("w:p")):
    instr = [it.text for it in p.iter(qn("w:instrText"))]
    kind = next((k for k in ("Table", "Figure") for s in instr if f"SEQ {k}" in s), None)
    if not kind:
        continue
    seq_num[kind] += 1
    n = seq_num[kind]
    # cached result is the run after 'separate'
    runs = p.findall(qn("w:r"))
    sep = next(i for i, r in enumerate(runs)
               if any(fc.get(qn("w:fldCharType")) == "separate" for fc in r.iter(qn("w:fldChar"))))
    tnode = runs[sep + 1].find(qn("w:t"))
    old = tnode.text
    if old.startswith("@@"):
        key_num[old.strip("@")] = n
    else:
        old_map[kind][int(old)] = n
    tnode.text = str(n)
key_num["T:flows"] = old_map["Table"][3]
key_num["F:arch"] = old_map["Figure"][1]
key_num["T:res"] = old_map["Table"][11]
print("old->new", old_map, "new keys", key_num)

pat = re.compile(r"\b(Table|Figure) (\d+)(?![.\d-])")
for t in body.iter(qn("w:t")):
    if not t.text:
        continue
    if "@@" not in t.text:
        t.text = pat.sub(lambda m: f"{m.group(1)} {old_map[m.group(1)].get(int(m.group(2)), m.group(2))}", t.text)
    t.text = re.sub(r"@@([TF]:\w+)@@", lambda m: str(key_num[m.group(1)]), t.text)

leftover = [t.text for t in body.iter(qn("w:t")) if t.text and "@@" in t.text]
assert not leftover, leftover
d.core_properties.title = "5G-Enabled Smart Traffic Lights Network"
d.save(DST)
print("saved", DST)
