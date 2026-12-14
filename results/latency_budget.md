# Latency budget per flow

## F1 vehicle status, PC5 (V2I): 50.5 ms of 100 ms (3GPP requirement)
* Encode CAM + sign (TS 103 097): 5 ms
* Sidelink Mode 2 resource wait: 20 ms
* Air time (1 slot): 0.5 ms
* RSU verify signature: 5 ms
* Junction edge fusion: 20 ms

## F2 SPaT broadcast, PC5 (I2V): 45.5 ms of 100 ms (3GPP requirement)
* Controller state to RSU (Ethernet): 10 ms
* Encode SPATEM + sign: 5 ms
* Sidelink resource wait: 20 ms
* Air time (1 slot): 0.5 ms
* Vehicle verify + HMI: 10 ms

## F3 priority request, Uu (V2N): 164.0 ms of 500 ms (design target)
* Encode SREM + sign: 5 ms
* Wait for UL slot (configured grant, DDDSU = 2.5 ms): 2.5 ms
* Air time + 2 HARQ retransmissions: 7.5 ms
* gNB to edge UPF (local breakout): 2 ms
* AMQP broker to corridor app: 5 ms
* Corridor priority logic: 20 ms
* Corridor edge to junction edge (fibre): 2 ms
* Junction edge to controller (UNE 135401 / vendor): 100 ms
* SSEM status back to the vehicle: 20 ms

## F5 control loop, wired: 150.0 ms of 200 ms (design target)
* Optimiser decision: 30 ms
* Command to controller (UNE 135401 / vendor): 100 ms
* Controller acknowledges: 20 ms

## Ambulance pre-emption timeline
* Request sent 500 m before the junction at 50 km/h: arrives in 36.0 s.
* Network + decision: 0.16 s.
* Worst case the cross street just got green: minimum green 7.0 s, amber 3.0 s, all-red 2.0 s.
* Junction clear for the ambulance after at most 12.2 s, 23.8 s before it arrives.
* The signal timings dominate; the network is 1% of it.
* With the 20 s pedestrian minimum green used in bus_priority_sim.py the junction clears after 25.2 s, still 10.8 s before it arrives.
