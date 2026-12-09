# Report v4: TBD fact-check and assumption sources (9 Dec 2026)

Status key: VERIFIED, CORRECTED, NOT FOUND, ASSUMPTION (sourced where possible).

## A. Fact checks

| # | Where | Finding | Proposed fix |
|---|---|---|---|
| 1 | §2.1 EC figures (11% of time in congestion, CO₂ −7–12%) | NOT FOUND in the readable part of the EC study (pp. 1–50). The study's own method (via Tech4i2's 2019 Swiss replication, p. 25 fn 114) takes a 10% congestion cut from IoT traffic data (after A.T. Kearney) and attributes half to 5G. | Replace with TomTom 2025 (Barcelona journeys 41.1% longer than free flow, 109 h lost per rush-hour driver; VERIFIED) and the EC 10% / 5G-half method that the NPV already uses. |
| 14 | Table: CO₂ price 32 €/t "EC study" | NOT FOUND in the study. | Use EU Economic Appraisal Vademecum 2021–2027, Table 4, p. 23 (EIB shadow cost of carbon, EUR2016): 182 €/t for 2026, 250 € in 2030. Effect on NPV is tiny (CO₂ benefit goes from ~0.3 k€/yr to ~1.9 k€/yr). |
| 4 | Table F2 SPaT/MAP size | CORRECTED. TS 103 301 gives no size or rate. | "SPATEM ≈ 100–350 B, MAPEM ≈ 0.5–1.4 kB (UPER, 4-arm junction; fragmented above ~1.4 kB), plus ≈100 B (digest) to ≈260 B (certificate) TS 103 097 security; SPaT 10 Hz, MAP ≈1 Hz". Sources: Mobilidata SPATEM example (345 B), C2C-CC RS_2077 (10 Hz), FHWA-JPO-20-812 (MAP 1 Hz), arXiv 2608.05087 (security overhead). |
| 5 | §3.6 5QI 85/86 | VERIFIED. TS 23.501 Table 5.7.4-1: 5QI 85 (5 ms, PER 1e-5, remote driving), 86 (5 ms, PER 1e-4, collision avoidance / high-LoA platooning); 83 = 10 ms; 75 (GBR) and 79 (non-GBR) = 50 ms "V2X messages". Unchanged Rel-16 to Rel-18. | Keep sentence, add table ref and fix the release to Rel-17 (TS 23.501 V17.x). |
| 7, 18 | §4.3 / §5.5 CNAF and ITS-G5 | CORRECTED. Decision (EU) 2026/1800 of 24 Jul 2026 VERIFIED. Only the 20 MHz channel in 5905–5925 MHz is I2V-only; 5915–5925 MHz road use stays I2V-only, coordinated with urban rail. New CNAF: Orden TDF/732/2026 (BOE 17 Jul 2026), predates the 20 MHz option (ITS note was UN-144 in the 2021 CNAF). No agreed co-channel coexistence method (ETSI TR 103 766; CEPT rejects a regulatory split; 5GAA proposes an industry split: 5G-V2X 5875–5895, ITS-G5 5895–5915). | Rewrite the sentence; pick our channel at 5875–5895 MHz (2×10 MHz), consistent with the 5GAA split. |
| 19 | §5.5 NIS2 | CORRECTED (outdated). Commission referred Spain to the CJEU on 8 Jul 2026 (IP/26/1499). The draft Ley de Coordinación y Gobernanza de la Ciberseguridad never reached the Cortes and lapsed with the dissolution for the 29 Nov 2026 election (RD 806/2026). NIS1 rules (RDL 12/2018, RD 43/2021) still apply. Annex I Transport (d) Road covers road authorities doing traffic management and ITS operators: VERIFIED. | New sentence with these facts. |
| 16 | §5.3 EU co-funding | PRTR/NextGen ZBE programme is closed. Best fits: CEF Transport smart and interoperable mobility (Barcelona is a TEN-T urban node; 2026 call closed 6 Oct 2026), ERDF/FEDER 2021–27 sustainable urban development, Horizon Europe CCAM for the pilot evaluation. | One sentence naming these. |

## B. Explicit assumptions (no Ajuntament contact)

| # | Topic | Source found | Proposed wording |
|---|---|---|---|
| 2, 17 | DGT 3.0 status | DGT 3.0 operating nationally in 2026 (DGT, 28 Apr and 9 Jul 2026) with no traffic-light service listed. | Assume the 2019–21 Balmes feed is not in operational use; DGT 3.0 cannot be relied on for SPaT. Budget keeps all 11 junctions. |
| 3 | Bus lane hours, cross streets | No public source for hours. Ara 18 Sep 2026: right-turning cars turn from the middle lane and yield to buses; red bus lane across junctions. | Assume the bus lane is reserved all day (the stricter case for the signal design). Cross-street directions as on OpenStreetMap (to check by hand). |
| 6 | Pole fibre | IMI TIC spec: traffic-signal ducts join the municipal fibre network, cabinets can host a telecom module, up to 2 telco devices per signal pole. UAB thesis 2023: controllers linked by fibre, copper, GPRS or 4G; not all streets have fibre. | Assume fibre at the Balmes cabinets; budget keeps per-junction connectivity cost as fallback. |
| 9, 10 | Controller protocol | No public source names it. Controllers maintained by Grupo Etra and Kapsch (2026 contract, ~3,200 controllers to renew; Merca2 30 Jul 2026, TED 546898-2025). Central system SDCTU at the CGMU over TCP/IP. | Assume the supplier's IP central protocol; the edge box talks through a gateway. UNE 135401-4/-5 kept as the Spanish reference. |
| 12 | Existing detection | UAB thesis 2023: loops, cameras, infrared, normally one detector per lane. Nothing Balmes-specific. | Keep "new sensors at 50% of junctions" as explicit assumption, citing this. |

## C. Design choice
| 8 | n78 operator | Generic operator (Santi's call): carrier "80–110 MHz depending on the operator", drop the TBD. |

## D. Parameters

| # | Parameter | Finding | Recommendation |
|---|---|---|---|
| 13 | Passengers per bus (30) | TMB 2025: 220.45 M trips × 2.60 km / 40.65 M vehicle-km = 14.1 on board network-wide (16.3% of capacity). Line 7 = 6.4 M validations (7th line). | 20 central, sensitivity 14–30 (decision card). |
| 15 | Value of time (12 €/h) | HEATCO Spain bus short-distance (commute 6.12, other 5.13 EUR2002) uplifted ≈ 11–13 €/h; Junta de Andalucía Málaga plan uses 12.7 €2020/h. | Keep 12 €/h, now sourced. |
| 11 | Phase-2 gate | TCRP Synthesis 83 via US DOT: TSP cuts bus travel time 2–18%, typically 8–12%; signal delay −15–80%. Our sim gives ≈13–14% of corridor time. | ≥10% mean peak bus travel time (~40 s) and ≥35% signal delay per bus. |

## Files to check by hand (blocked from my environment)
- EC 5G study PDF: https://www.congreso.es/docu/docum/ddocum/dosieres/sleg/legislatura_14/spl_32/pdfs/43b.pdf (search for "11%", "12%", "tonne")
- Barcelona traffic-light inventory CSV (controllers/detectors on Balmes): https://datos.gob.es/es/catalogo/l01080193-inventario-de-los-elementos-de-la-regulacion-semaforica-de-la-red-de-infraestructuras-de-la-ciudad-de-barcelona
- TMB monthly bus passengers 2025: https://transparencia.tmb.cat/ca/serveis-publics/cartes-i-cataleg-serveis/cataleg-serveis-prestats/dades-basiques-i-demanda

## Update: traffic-light inventory and OpenStreetMap (9 Dec 2026)

Cross streets at Balmes (OpenStreetMap, read 9 Dec 2026): Gran Via two-way; Diputació one-way to Llobregat (2 lanes); Consell de Cent living street (eix verd) one-way to Besòs, partly pedestrian; Aragó to Llobregat (5 lanes); València to Besòs (3–4); Mallorca to Llobregat (3); Provença to Llobregat (2); Rosselló to Besòs (2–3); Còrsega to Llobregat (2); París to Besòs (2); Diagonal two-way. Balmes: one-way, 4 lanes, 50 km/h.

Inventory (Open Data BCN, Infraestructures_Inventari_Semafors), elements within ~60 m of each Balmes junction:
- Controllers (Regulador) at all 11 junctions; most installed 2009–2011, Consell de Cent replaced 2023.
- Loop detectors at Diputació (6), Mallorca (3), Provença (2), Rosselló (7), París (4); vision detector at València (2022); bus tag detector plus bus signal at Diagonal (2014). No detectors found at Gran Via, Consell de Cent, Aragó, Còrsega (4 of 11).
- Bus signal heads at Aragó (2020), Gran Via and Diagonal; red-light cameras at Aragó and Diagonal; UPS at most cabinets.
