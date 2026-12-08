# Link budget results

PC5 message: 300 B + 100 B security, sent in one 0.5 ms slot on 3 subchannels (10.8 MHz): 6.45 Mbit/s while transmitting.
Required range (TS 22.185, 4 s at a 100 km/h closing speed): 111 m.
Edge reliability 90% (shadowing margin = 1.28 sigma).

| Link | Flows | EIRP dBm | BW MHz | Noise dBm | Req. SNR dB | Margins dB | Max PL dB | SNR @150 m | Max range m |
|---|---|---|---|---|---|---|---|---|---|
| V2V, same street (LOS) | CAM, CPM, DENM | 24.5 | 10.8 | -94.7 | -0.0 | 3.8 + 3.0 | 113.9 | 31.5 | >1000 |
| V2V, behind a bus (NLOSv) | CAM, CPM, DENM | 24.5 | 10.8 | -94.7 | -0.0 | 3.8 + 3.0 | 113.9 | 22.5 | >1000 |
| V2V, around a corner (NLOS) | CAM, CPM, DENM | 24.5 | 10.8 | -94.7 | -0.0 | 5.1 + 3.0 | 112.6 | 4.0 | 109 |
| V2I, vehicle to RSU (LOS) | F1 CAM, F3 SREM | 24.5 | 10.8 | -96.7 | -0.0 | 5.1 + 3.0 | 116.6 | 31.1 | 579 |
| V2I, vehicle on cross street to RSU (NLOS) | F1 CAM | 24.5 | 10.8 | -96.7 | -0.0 | 10.0 + 3.0 | 111.7 | 9.0 | 116 |
| I2V, RSU to vehicle (LOS) | F2 SPATEM, MAPEM | 33.0 | 10.8 | -94.7 | -0.0 | 5.1 + 3.0 | 122.6 | 37.1 | 817 |
| V2N uplink, vehicle to small cell (LOS) | F3 SREM, F6 | 21.5 | 7.2 | -100.4 | 0.9 | 5.1 + 3.0 | 117.4 | 37.4 | 802 |
| V2N uplink, vehicle to small cell (NLOS) | F3 SREM, F6 | 21.5 | 7.2 | -100.4 | 0.9 | 10.0 + 3.0 | 112.5 | 15.6 | 167 |
| Junction uplink, 4 raw video streams (LOS) | F4 if sent over radio | 27.5 | 98.28 | -89.1 | 9.8 | 5.1 + 3.0 | 103.2 | 32.1 | 683 |
| Junction uplink, object lists (LOS) | F4 after edge analytics | 27.5 | 7.2 | -100.4 | 0.9 | 5.1 + 3.0 | 123.4 | 43.4 | >1000 |
| V2N downlink, small cell to vehicle (NLOS) | F2 over Uu, F3 SSEM | 41.5 | 98.28 | -85.1 | -7.4 | 10.0 + 3.0 | 119.4 | 14.3 | 263 |

Ranges are capped at 1 km: beyond that the limit is interference and channel load, not noise (see sidelink_load.py).

## Uplink capacity of one n78 small cell (shared by about 3 junctions)

* Whole-carrier uplink at 50 m: SE 6.60 bit/s/Hz -> 130 Mbit/s for the cell.
* Whole-carrier uplink at 150 m: SE 5.80 bit/s/Hz -> 114 Mbit/s for the cell.
* Raw video from 3 junctions x 4 cameras x 10 Mbit/s = 120 Mbit/s: about the whole cell uplink even in these ideal single-user conditions, leaving nothing for vehicles. Object lists (~1 Mbit/s per junction) use a few percent.
