# Sidelink channel load (one 20 MHz PC5 channel)

Vehicles within 300 m at full jam, 100% equipped: 2020

| MCS | PRB per msg | Subchannels per msg | Msgs per slot | Capacity (msg/s) | Useful Mbit/s | Vehicles at 10 Hz | Vehicles at 1 Hz |
|---|---|---|---|---|---|---|---|
| QPSK 1/2 | 30 | 3 | 1 | 2000 | 6.4 | 130 | 1300 |
| 16QAM 1/2 | 15 | 2 | 2 | 4000 | 12.8 | 260 | 2600 |

Vehicles columns: how many fit at CBR 0.65.

| Scenario | Vehicles in range | CBR at 10 Hz (QPSK) | DCC rate (QPSK) | CBR at 10 Hz (16QAM) | DCC rate (16QAM) |
|---|---|---|---|---|---|
| Free flow, 30% equipped | 91 | 0.45 | 10.0 Hz | 0.23 | 10.0 Hz |
| Peak, 30% equipped | 303 | 1.51 | 4.3 Hz | 0.76 | 8.6 Hz |
| Jam, 30% equipped | 606 | 3.03 | 2.1 Hz | 1.51 | 4.3 Hz |
| Peak, 100% equipped | 1010 | 5.05 | 1.3 Hz | 2.52 | 2.6 Hz |
| Jam, 100% equipped | 2020 | 10.10 | overload (0.64 Hz needed) | 5.05 | 1.3 Hz |

Reading: CBR above 1 means more messages are offered than the channel can carry. Jam share = share of the full-jam density present (0.15 free flow, 0.5 peak, 1 jam).