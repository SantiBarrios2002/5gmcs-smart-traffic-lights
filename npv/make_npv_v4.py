"""NPV v4: sourced passengers per bus, EU shadow cost of carbon, existing bus detector at Diagonal."""
import sys
import openpyxl
from openpyxl.styles import PatternFill

SRC, DST = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(SRC)
I, S, R = wb["Inputs"], wb["Sensitivity"], wb["README"]
green = PatternFill("solid", fgColor="E2EFDA")

def setrow(row, value, status, note, fill=True):
    I[f"B{row}"] = value
    I[f"D{row}"] = status
    I[f"E{row}"] = note
    if fill:
        for c in "ABCDE":
            I[f"{c}{row}"].fill = green

setrow(14, 20, "Sourced + adjusted",
       "TMB Dades basiques 2026 (2025 data): 220.45 M bus trips x 2.60 km / 40.65 M vehicle-km = 14.1 passengers on "
       "board on average over the network. Line 7 (the only Balmes line among TMB's ten busiest): 6.4 M validations in "
       "2024 (TMB press release 2025) over ~0.93 M vehicle-km/yr (own calc. on TMB GTFS, scaled to TMB's network "
       "total) = 1.32x the network boardings per vehicle-km, i.e. ~19 on board along its route. 20 used for the "
       "central Balmes stretch. Sensitivity 14.1-30 in sheet Sensitivity rows 18-23.")

setrow(15, 55.6, "Own simulation + inventory",
       "bus_priority_sim.py (repo), 20,000 trips: 76.9 s today -> 21.3 s with V2X. Today already includes loop-type priority "
       "at Balmes/Diagonal (bus tag detector in the Open Data BCN signal inventory, 2014); with no priority anywhere the "
       "baseline would be 78.9 s.")
setrow(16, 50.5, "Own simulation + inventory", "Same simulation, loop priority at all 11 junctions: 76.9 s -> 26.4 s.")
setrow(21, 12, "Sourced",
       "HEATCO D5, Spain, bus short-distance trips (commute 6.12, other 5.13 EUR2002/h, factor prices) uplifted for "
       "inflation, real income (elasticity 0.7) and market prices: about 11-13 EUR/h in 2025. Junta de Andalucia (Malaga "
       "metropolitan plan CBA) uses 12.7 EUR2020/h.")
setrow(26, 182, "Sourced",
       "EU Economic Appraisal Vademecum 2021-2027, Table 4, p. 23: EIB shadow cost of carbon, 182 EUR/tCO2e for 2026 "
       "(EUR2016), 250 in 2030. Held constant (conservative).")

S["A18"] = "NPV (EUR, 10 years) in the Base scenario: passengers per bus (rows) against value of time (columns, EUR/person-h)"
S["A19"] = "Passengers per bus \\ Value of time"
for col, vot in zip("BCDE", [8, 12, 16, 20]):
    S[f"{col}19"] = vot
for r, pax in zip(range(20, 24), [14.1, 20, 25, 30]):
    S[f"A{r}"] = pax
    for col in "BCDE":
        S[f"{col}{r}"] = (f"=-Model!$B$52+(Inputs!$B$7*Inputs!$B$9*Model!$B$5*Inputs!$B$19/60*(Inputs!$B$8*{col}$19"
                          f"+Inputs!$B$22*Inputs!$B$23*(Inputs!$B$24+Inputs!$B$25/1000*Inputs!$B$26))"
                          f"+Inputs!$B$13*Inputs!$B$9*Model!$B$15/3600*$A{r}*{col}$19)"
                          f"*SUMPRODUCT(Model!$B$36:$L$36,Model!$B$37:$L$37)-SUMPRODUCT(Model!$B$40:$L$40,Model!$B$37:$L$37)")
        S[f"{col}{r}"].number_format = "#,##0"
S["A13"] = "Car delay saving \\ Bus delay saved per trip (s)"
S["A12"] = ("NPV (EUR, 10 years): car delay saving (rows) against bus signal delay saved per trip (columns, s): 0 = no bus "
            "benefit; 5.1 = V2X over loop-based priority; 24 = v1 assumption; 55.6 = V2X over today.")

R["A1"] = "5G-enabled traffic lights on Carrer Balmes: techno-economic model (v4)"
R["A15"] = ("v4 (9 Dec 2026): passengers per bus from TMB data (20, sensitivity 14-30 in sheet Sensitivity rows 18-23); "
            "value of time sourced (HEATCO, 12 EUR/h); CO2 at the EU shadow cost of carbon (182 EUR/t); the bus baseline "
            "credits the existing bus detector at Balmes/Diagonal (55.6 s saved instead of 57.6 s).")
wb.save(DST)
print("ok")
