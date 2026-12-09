// Bus priority model: a line-by-line port of trip() in src/bus_priority_sim.py, extended to
// record what happens at each junction so the map can draw it. check_model.py runs this file
// under Node against the Python original.
(function (root) {
  "use strict";

  function pyMod(a, n) { return ((a % n) + n) % n; }   // Python % for floats

  // mode: "today" | "v2x" | "none" | "loop". start: arrival at junction 0 (s). dwell: one per stop.
  function trip(M, mode, start, dwell) {
    const pos = M.JUNCTION_X;
    const offsets = pos.map((x) => x / (M.WAVE_KMH / 3.6));
    const v = M.BUS_KMH / 3.6;
    const stops = new Set(M.STOPS_BEFORE), today = new Set(M.PRIORITY_TODAY);
    let t = start, delay = 0, lastX = 0, k = 0, lastDeparture = start;
    const events = [];
    for (let j = 0; j < pos.length; j++) {
      const x = pos[j];
      const ev = { j, depart_prev: t };
      t += (x - lastX) / v;
      if (stops.has(j)) {
        ev.stop_arrive = t;
        t += dwell[k]; k += 1;
        lastDeparture = t;
        ev.stop_depart = t;
      }
      lastX = x;
      ev.arrive = t;
      const phase = pyMod(t - offsets[j], M.CYCLE);
      ev.phase = phase;
      ev.cycle_start = t - phase;            // start of this cycle's Balmes green
      if (phase < M.GREEN) {
        ev.action = "green"; ev.wait = 0; events.push(ev); continue;
      }
      const jmode = (mode === "today" && today.has(j)) ? "loop" : (mode === "today" ? "none" : mode);
      ev.jmode = jmode;
      const lead = { none: 0, loop: M.LOOP_LEAD,
                     v2x: Math.min(M.V2X_LEAD, t - lastDeparture + M.LOOP_LEAD) }[jmode];
      ev.lead = lead;
      let wait;
      if (jmode === "none") {
        wait = M.CYCLE - phase; ev.action = "red";
      } else {
        const late = phase - M.GREEN;
        if (late <= Math.min(M.MAX_EXT, lead)) {
          wait = 0; ev.action = "extend";
        } else {
          const normalWait = M.CYCLE - phase;
          const earliest = M.INTERGREEN + M.MIN_CROSS_GREEN + M.INTERGREEN;
          const cut = Math.min(M.MAX_EARLY, (M.CYCLE - M.GREEN) - earliest);
          let newWait = Math.max(normalWait - cut, 0);
          const knownAt = -lead;
          if (knownAt > newWait - M.DECISION_LEAD) newWait = Math.min(normalWait, knownAt + M.DECISION_LEAD);
          wait = Math.max(newWait, 0);
          ev.normal_wait = normalWait;
          ev.action = wait < normalWait - 1e-9 ? "early" : "red";
        }
      }
      ev.wait = wait;
      ev.request_at = t - lead;               // when the controller learns about the bus
      delay += wait;
      t += wait;
      events.push(ev);
    }
    return { delay, end: t, events };
  }

  // Signal state of every junction over time, with the priority actions of one trip painted in.
  // Codes: 0 Balmes green, 1 Balmes amber, 2 all red, 3 cross green, 4 cross amber.
  function signalPlan(M, res, t0, t1, dt) {
    const n = Math.ceil((t1 - t0) / dt) + 1;
    const offsets = M.JUNCTION_X.map((x) => x / (M.WAVE_KMH / 3.6));
    const A = M.AMBER, AR = M.ALL_RED, C = M.CYCLE, G = M.GREEN;
    const plan = offsets.map((off) => {
      const a = new Uint8Array(n);
      for (let i = 0; i < n; i++) {
        const ph = pyMod(t0 + i * dt - off, C);
        a[i] = ph < G ? 0 : ph < G + A ? 1 : ph < G + A + AR ? 2 : ph < C - A - AR ? 3 : ph < C - AR ? 4 : 2;
      }
      return a;
    });
    const paint = (a, from, to, code) => {
      const i0 = Math.max(0, Math.round((from - t0) / dt)), i1 = Math.min(n, Math.round((to - t0) / dt));
      for (let i = i0; i < i1; i++) a[i] = code;
    };
    for (const ev of res.events) {
      const a = plan[ev.j];
      if (ev.action === "extend") {
        // Balmes green held until the bus is through, then the normal change to the cross street.
        const end = ev.arrive + 1.0;
        paint(a, ev.cycle_start + G, end, 0);
        paint(a, end, end + A, 1);
        paint(a, end + A, end + A + AR, 2);
      } else if (ev.action === "early") {
        // Cross street cut short: its amber and all-red end when the new Balmes green starts.
        const g = ev.arrive + ev.wait, normal = ev.arrive + ev.normal_wait;
        paint(a, g - A - AR, g - AR, 4);
        paint(a, g - AR, g, 2);
        paint(a, g, normal, 0);
      }
    }
    return { t0, dt, n, plan };
  }

  function rng(seed) {   // mulberry32 + Box-Muller, for "new random trip" in the page
    let s = seed >>> 0;
    const u = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const normal = () => { let a = 0; while (a === 0) a = u(); return Math.sqrt(-2 * Math.log(a)) * Math.cos(2 * Math.PI * u()); };
    return { u, normal };
  }

  function randomTrip(M, seed) {
    const r = rng(seed);
    const start = r.u() * M.CYCLE;
    const dwell = M.STOPS_BEFORE.map(() => Math.max(5, M.DWELL_MEAN + M.DWELL_SD * r.normal()));
    return { start, dwell };
  }

  const api = { trip, signalPlan, randomTrip, rng };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.BusModel = api;
})(this);
