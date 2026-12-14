# Bus priority on Carrer Balmes (signal delay per southbound trip)

| Mode | Mean delay (s) | 90th pct (s) | Reduction vs today |
|---|---|---|---|
| No priority anywhere | 78.9 | 118.3 | -3% |
| Today: priority only at Diagonal | 76.9 | 115.4 | 0% |
| Loop detector priority | 26.4 | 45.7 | 66% |
| V2X priority | 21.3 | 39.6 | 72% |

Assumptions: cycle 90 s, Balmes green 50 s, green wave 30 km/h, bus 20 km/h, 4 stops with 25±10 s dwell, extension ≤10 s, early green ≤10 s, loop warning 6 s, V2X warning up to 30 s.
The NPV model uses the savings against today from the rows above (signal delay only, no queues).

## Sensitivity of the V2X gain over loop priority

| Case | Loop priority (s) | V2X priority (s) | V2X gain (s) |
|---|---|---|---|
| Loop warning 4 s | 32.6 | 23.0 | 9.5 |
| Loop warning 6 s (base) | 26.4 | 21.3 | 5.1 |
| Loop warning 10 s | 19.4 | 19.4 | 0.0 |
| Loop warning 15 s | 19.4 | 19.4 | 0.0 |
| Loop warning 6 s, extension and early green up to 15 s | 26.4 | 17.3 | 9.0 |