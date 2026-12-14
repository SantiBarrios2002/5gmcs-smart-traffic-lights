"""v2 -> v3: business-as-usual counterfactual (EU CBA guide) with loop-based priority analysed as an
alternative option, residual value at year 10, and the break-even car delay saving."""
import sys
from copy import copy
import openpyxl

src, dst = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src)
I, M, S, R = (wb[n] for n in ("Inputs", "Model", "Scenarios", "README"))

def style_like(ws, dst_row, src_row, ncol=5):
    for col in range(1, ncol + 1):
        s, d = ws.cell(src_row, col), ws.cell(dst_row, col)
        d.font, d.fill, d.border, d.alignment, d.number_format = (copy(s.font), copy(s.fill),
            copy(s.border), copy(s.alignment), s.number_format)

I["A53"] = ("Counterfactual for buses (1 = business as usual: no priority on Balmes today, as the EU CBA guide "
            "requires; 2 = loop-based priority assumed already in place)")
I["B53"] = 1
I["E53"] = ("1 is the standard CBA counterfactual (Balmes has no signal priority today; the Sept 2026 pilot is "
            "physical measures only). Loop-based priority is evaluated as an alternative option in Model rows 56-62.")
rows = [
    (56, "Alternative option: loop-based transit signal priority (no 5G)", None, None, None, None),
    (57, "Loop TSP roadside equipment per junction (detector, phase selector, software, installation)", 8000,
     "EUR/junction", "Sourced + inflated",
     "US DOT ITS JPO cost database, roadside signal priority: 5-6 kUSD per intersection (2005); ~8 kEUR in 2026 prices."),
    (58, "Loop TSP operation and maintenance per junction", 500, "EUR/junction/yr", "Sourced + inflated",
     "Same source: 0.2-1.0 kUSD per intersection per year."),
    (59, "Economic life of small cells, civil works and integration", 15, "years", "Assumption",
     "Used for the residual value at year 10 (EU Guide to CBA: include residual value of assets)."),
    (60, "Economic life of electronics (RSU hardware, edge boxes, OBUs)", 6, "years", "Assumption",
     "Same as the renewal year in B55."),
]
for r, a, b, c, d, e in rows:
    style_like(I, r, 52 if b is None else 49)
    I.cell(r, 1, a)
    if b is not None:
        I.cell(r, 2, b).number_format = "#,##0"; I.cell(r, 3, c); I.cell(r, 4, d); I.cell(r, 5, e)
        I.cell(r, 2).fill = copy(I["B49"].fill)

nf = M["B48"].number_format
M["A53"] = "Residual value at year 10"
M["B53"] = ("=($B$21+Inputs!$B$5*Inputs!$B$29+$B$20)*MAX(0,1-10/Inputs!$B$59)"
            "+$B$26*MAX(0,1-(10-Inputs!$B$55)/Inputs!$B$60)")
M["B53"].number_format = nf
for col in "BCDEFGHIJKL":
    M[f"{col}39"] = (f"=IF({col}$35=0,$B$24,0)+IF({col}$35=Inputs!$B$55,$B$26,0)"
                     f"-IF({col}$35=10,$B$53,0)")
M["A39"] = "CAPEX (incl. renewal, minus residual value in year 10)"
M["A52"] = "PV of CAPEX incl. renewal, net of residual value"

block = [
    (55, "Option analysis: loop-based transit signal priority (no 5G), against business as usual", None),
    (56, "Loop TSP CAPEX (junction equipment + bus emitters)", "=Inputs!$B$5*Inputs!$B$57+Inputs!$B$41*Inputs!$B$40"),
    (57, "Loop TSP OPEX per year (O&M + 8% maintenance)", "=Inputs!$B$5*Inputs!$B$58+Inputs!$B$45*Inputs!$B$5*Inputs!$B$57"),
    (58, "Loop TSP annual benefit (bus passengers)",
         "=Inputs!$B$13*Inputs!$B$9*Inputs!$B$16/3600*Inputs!$B$14*Inputs!$B$21"),
    (59, "NPV of the loop TSP option (10 years)",
         "=-$B$56+$B$58*SUMPRODUCT($B$36:$L$36,$B$37:$L$37)-$B$57*SUMPRODUCT($C$37:$L$37)"),
    (60, "5G option minus loop TSP option (only meaningful with Inputs B53 = 1)", "=$B$48-$B$59"),
]
for r, a, f in block:
    M.cell(r, 1, a)
    if f:
        M.cell(r, 2, f).number_format = nf
M["A55"].font = copy(M["A47"].font)

S["A20"] = "NPV of the loop TSP option (EUR, same in all scenarios)"
S["A21"] = "5G option minus loop TSP option (EUR)"
S["A22"] = "Break-even car delay saving for 5G to beat loop TSP"
for c in "BCD":
    S[f"{c}20"] = "=Model!$B$59"
    S[f"{c}21"] = f"={c}6-{c}20"
    for r in (20, 21):
        S[f"{c}{r}"].number_format = nf
S["B22"] = "=B2+(B20-B6)*(D2-B2)/(D6-B6)"
S["B22"].number_format = "0.0%"
for r in (20, 21, 22):
    S.cell(r, 1).font = copy(S["A6"].font)

R["A14"] = ("v3 (9 Dec 2026): the counterfactual is business as usual (no bus priority today), as the EU Guide to "
            "CBA requires; loop-based transit signal priority is analysed as an alternative option (Model rows 55-60, "
            "Scenarios rows 20-22) with US DOT unit costs; residual value of assets is included at year 10.")
wb.save(dst)
print("saved")
