// Carrer de Balmes on the map: the same bus trip with today's signals and with 5G priority.
// Geometry from OpenStreetMap (data.js), bus and signal logic from model.js (= bus_priority_sim.py).
(function () {
  "use strict";
  const D = window.BALMES, M = D.model, BM = window.BusModel;
  const K = { bg: "#F5F3EE", block: "#E7E2D8", walk: "#F1EEE7", road: "#FFFFFF", ink: "#1C2633",
    navy: "#142231", muted: "#5E6875", rule: "#C4C2BE", blue: "#2F6FB3", gold: "#E9A23B",
    green: "#2F9A5B", amber: "#E9A23B", red: "#C8452C", uu: "#D55E00", pc5: "#1E9BD7",
    mec: "#8E5BA8", car: "#8F99A6", carCross: "#AEB5BF", busLane: "rgba(200,69,44,0.16)" };
  const FONT = '"IBM Plex Sans", system-ui, sans-serif';
  const W = 1920, H = 1080, X0 = 30, X1 = W - 30;
  const S_MIN = 455, S_MAX = 1845;            // corridor shown in the overviews (m of OSM chainage)
  const PRE = 14, TAIL = 8, WARMUP = 90, DT = 0.1;
  const LANES = { bus: 4.8, cars: [1.6, -1.6, -4.8] };   // m to the right of the Balmes centre line
  const v = M.BUS_KMH / 3.6;
  const ZK = 4.2;                              // zoom scale, px per metre

  // ---------------------------------------------------------------- geometry
  const chain = D.balmes.chain, cum = D.balmes.s;
  function pointAt(s) {
    let i = 1;
    while (i < cum.length - 1 && cum[i] < s) i++;
    const a = chain[i - 1], b = chain[i], L = cum[i] - cum[i - 1];
    const t = (s - cum[i - 1]) / L;
    const dx = (b[0] - a[0]) / L, dy = (b[1] - a[1]) / L;
    return { x: a[0] + t * (b[0] - a[0]), y: a[1] + t * (b[1] - a[1]), dx, dy };
  }
  const J = D.junctions;
  const pj0 = pointAt(J[0].s), pjN = pointAt(J[J.length - 1].s);
  const TH = Math.atan2(pjN.y - pj0.y, pjN.x - pj0.x);
  const COS = Math.cos(TH), SIN = Math.sin(TH);
  // A viewport shows the map rotated so that Balmes runs left (Diagonal) to right (Gran Via).
  function setCentre(vp, s) { vp.cs = s; vp.c = pointAt(s); }
  function view(x, y, vp) {
    const dx = x - vp.c.x, dy = y - vp.c.y;
    const u = dx * COS + dy * SIN, w = -dx * SIN + dy * COS;
    return [vp.x0 + vp.w / 2 + u * vp.k, vp.y0 + vp.h / 2 - w * vp.k];
  }
  function onBalmes(s, lat, vp) {      // lat > 0: right of the driving direction
    const p = pointAt(s);
    return view(p.x + p.dy * lat, p.y - p.dx * lat, vp);
  }
  function crossPoint(j, r, sg, lat, vp) {   // r metres along a cross street's travel direction
    const c = pointAt(J[j].s), e = J[j].cross_dir, ex = e[0] * sg, ey = e[1] * sg;
    return view(c.x + ex * r + ey * lat, c.y + ey * r - ex * lat, vp);
  }
  const stopS = J.map((j) => j.s - D.stop_line_setback);
  // the model's 1-D position (params.JUNCTION_GAPS_M) -> OSM chainage, junction by junction
  function modelToS(x) {
    const X = M.JUNCTION_X, n = X.length;
    if (x <= X[0]) return stopS[0] + (x - X[0]);
    if (x >= X[n - 1]) return stopS[n - 1] + (x - X[n - 1]);
    let i = 1;
    while (X[i] < x) i++;
    return stopS[i - 1] + (x - X[i - 1]) / (X[i] - X[i - 1]) * (stopS[i] - stopS[i - 1]);
  }

  // ---------------------------------------------------------------- one scenario
  function busKeyframes(res) {
    const k = [], X = M.JUNCTION_X, back = 20;  // bus stop 20 m before the stop line
    k.push([res.events[0].arrive - PRE - 2, X[0] - v * (PRE + 2)]);
    for (const ev of res.events) {
      if (ev.stop_arrive !== undefined) {
        k.push([ev.stop_arrive - back / v, X[ev.j] - back]);
        k.push([ev.stop_depart - back / v, X[ev.j] - back]);
      }
      k.push([ev.arrive, X[ev.j]]);
      if (ev.wait > 0) k.push([ev.arrive + ev.wait, X[ev.j]]);
    }
    k.push([res.end + 60, X[X.length - 1] + v * 60]);
    return k;
  }
  function interp(k, t) {
    if (t <= k[0][0]) return k[0][1];
    for (let i = 1; i < k.length; i++) if (t <= k[i][0]) {
      const f = (t - k[i - 1][0]) / (k[i][0] - k[i - 1][0] || 1);
      return k[i - 1][1] + f * (k[i][1] - k[i - 1][1]);
    }
    return k[k.length - 1][1];
  }

  // Background traffic (illustration only; the bus model ignores it, as the report does):
  // intelligent-driver-model cars that obey the same signals. Same seed in both scenarios.
  function simulateTraffic(plan, tA, tB, seed) {
    const r = BM.rng(seed);
    const code = (j, t) => plan.plan[j][Math.min(plan.n - 1, Math.max(0, Math.round((t - plan.t0) / plan.dt)))];
    const expo = (rate) => -Math.log(1 - r.u()) / rate;
    const BAL = 700 / 3 / 3600, CRS = 250 / 3600;     // veh/s per Balmes lane, per cross direction
    const cars = [], live = [];
    const lanes = LANES.cars.map((lat) => ({ lat, next: tA + expo(BAL) }));
    const cross = [];
    J.forEach((jn, j) => (jn.cross_oneway ? [1] : [1, -1]).forEach((sg) => cross.push({ j, sg, next: tA + expo(CRS) })));
    const IDM = (c, gap, dv) => {
      const A = 1.6, B = 2.2, s0 = 2.0, T = 1.1;
      const ss = s0 + c.v * T + c.v * dv / (2 * Math.sqrt(A * B));
      return A * (1 - Math.pow(c.v / c.v0, 4) - Math.pow(Math.max(ss, 0) / Math.max(gap, 0.1), 2));
    };
    const n = Math.round((tB - tA) / DT), entryS = S_MIN - 30, exitS = S_MAX + 40;
    const tail = (pred) => live.filter(pred).reduce((m, c) => Math.min(m, c.s), 1e9);
    for (let i = 0; i <= n; i++) {
      const t = tA + i * DT;
      for (const L of lanes) while (L.next <= t) {
        if (tail((c) => c.kind === 0 && c.lat === L.lat) > entryS + 9) {
          const c = { kind: 0, lat: L.lat, s: entryS, v: 7 + 2 * r.u(), v0: (30 + 12 * r.u()) / 3.6, born: i, trace: [] };
          live.push(c); cars.push(c);
        }
        L.next += expo(BAL);
      }
      for (const X of cross) while (X.next <= t) {
        if (tail((q) => q.kind === 1 && q.j === X.j && q.sg === X.sg) > -130 + 9) {
          const c = { kind: 1, j: X.j, sg: X.sg, s: -130, v: 7, v0: (28 + 10 * r.u()) / 3.6, born: i, trace: [] };
          live.push(c); cars.push(c);
        }
        X.next += expo(CRS);
      }
      const groups = new Map();
      for (const c of live) {
        const key = c.kind === 0 ? "b" + c.lat : "x" + c.j + "_" + c.sg;
        if (!groups.has(key)) groups.set(key, []);
        groups.get(key).push(c);
      }
      for (const g of groups.values()) {
        g.sort((a, b) => b.s - a.s);
        for (let q = 0; q < g.length; q++) {
          const c = g[q];
          let acc = q > 0 ? IDM(c, g[q - 1].s - c.s - 4.6, c.v - g[q - 1].v) : IDM(c, 1e4, 0);
          // stop for anything but green; on amber only if there is room to stop at 3 m/s²
          if (c.kind === 0) {
            const j = stopS.findIndex((x) => x > c.s - 0.5);
            const k = j >= 0 ? code(j, t) : 0;
            if (k !== 0 && !(k === 1 && stopS[j] - c.s < c.v * c.v / 6 + 1)) acc = Math.min(acc, IDM(c, stopS[j] - c.s - 1, c.v));
          } else if (c.s < -9.5) {
            const k = code(c.j, t);
            if (k !== 3 && !(k === 4 && -10 - c.s < c.v * c.v / 6 + 1)) acc = Math.min(acc, IDM(c, -10 - c.s - 1, c.v));
          }
          c.v = Math.max(0, c.v + acc * DT);
          c.s += c.v * DT;
        }
      }
      for (let q = live.length - 1; q >= 0; q--) {
        const c = live[q];
        c.trace.push(c.s);
        if ((c.kind === 0 && c.s > exitS) || (c.kind === 1 && c.s > 140)) live.splice(q, 1);
      }
    }
    cars.forEach((c) => { c.trace = Float32Array.from(c.trace); });
    return cars;
  }

  function buildScenario(mode, inp, tA, tB) {
    const res = BM.trip(M, mode, inp.start, inp.dwell);
    const plan = BM.signalPlan(M, res, tA - WARMUP, tB + 5, DT);
    const keys = busKeyframes(res);
    const cars = simulateTraffic(plan, tA - WARMUP, tB, 11);
    const log = [];
    for (const ev of res.events) {
      const nm = J[ev.j].name;
      if (ev.stop_arrive !== undefined) log.push({ t: ev.stop_arrive - 20 / v, text: `Bus stop before ${nm}: ${(ev.stop_depart - ev.stop_arrive).toFixed(0)} s boarding` });
      if (ev.action === "red") log.push({ t: ev.arrive, text: `Red at ${nm}: the bus waits ${ev.wait.toFixed(1)} s` + (mode === "v2x" ? " (asked too late)" : "") });
      if (ev.action === "extend") log.push({ t: ev.request_at, text: `${nm} holds Balmes green ${(ev.phase - M.GREEN + 1).toFixed(0)} s longer for the bus`, msg: ev });
      if (ev.action === "early") log.push({ t: ev.request_at, text: `${nm} ends the cross-street green early: Balmes green ${(ev.normal_wait - ev.wait).toFixed(0)} s sooner`, msg: ev });
      if (ev.action === "early" && ev.wait > 0.05) log.push({ t: ev.arrive, text: `${nm}: the bus waits ${ev.wait.toFixed(1)} s instead of ${ev.normal_wait.toFixed(1)} s` });
    }
    log.push({ t: res.end, text: `Gran Via reached, ${res.delay.toFixed(1)} s spent at red lights` });
    log.sort((a, b) => a.t - b.t);
    return { mode, res, plan, keys, cars, iA: Math.round(WARMUP / DT), log };
  }

  // ---------------------------------------------------------------- state
  let inp = { start: D.featured.start, dwell: D.featured.dwell }, seed = 1, label = "Typical trip";
  let SC, tA, tB, T = 0, playing = true, speed = 5;
  function rebuild() {
    const today = BM.trip(M, "today", inp.start, inp.dwell);
    tA = inp.start - PRE;
    tB = today.end + TAIL;
    SC = { today: buildScenario("today", inp, tA, tB), v2x: buildScenario("v2x", inp, tA, tB) };
    const gain = SC.today.res.end - SC.v2x.res.end, fin = SC.v2x.log[SC.v2x.log.length - 1];
    if (gain > 0.5) fin.text = `Gran Via reached ${gain.toFixed(0)} s sooner than today, ${SC.v2x.res.delay.toFixed(1)} s at red lights`;
    T = tA;
    const info = document.getElementById("tripinfo");
    if (info) info.textContent = `${label}: today ${SC.today.res.delay.toFixed(1)} s at red lights, with 5G ${SC.v2x.res.delay.toFixed(1)} s`;
  }

  // ---------------------------------------------------------------- layout
  const OV_H = 168, OK = (X1 - X0) / (S_MAX - S_MIN);
  const OV = [
    { key: "today", x0: X0, y0: 108, w: X1 - X0, h: OV_H, k: OK, ov: true },
    { key: "v2x", x0: X0, y0: 108 + OV_H + 40, w: X1 - X0, h: OV_H, k: OK, ov: true },
  ];
  const ZY = 108 + 2 * OV_H + 40 + 22, ZH = 912 - ZY, ZW = (X1 - X0 - 20) / 2;
  const ZM = [
    { key: "today", x0: X0, y0: ZY, w: ZW, h: ZH, k: ZK, ov: false,
      title: "TODAY", sub: "Fixed green wave, bus detector at Diagonal only" },
    { key: "v2x", x0: X0 + ZW + 20, y0: ZY, w: ZW, h: ZH, k: ZK, ov: false,
      title: "WITH 5G PRIORITY", sub: "The bus asks for green over 5G, up to 30 s ahead" },
  ];
  OV.forEach((vp) => setCentre(vp, (S_MIN + S_MAX) / 2));

  // ---------------------------------------------------------------- drawing
  const cv = document.getElementById("c"), ctx = cv.getContext("2d");
  const base = document.createElement("canvas");
  base.width = W; base.height = H;

  function wayWidth(w) {
    if (w.n === "Carrer de Balmes") return 14;
    if (w.h === "pedestrian") return 7;
    if (w.h === "living_street") return 8;
    if (w.l) return Math.max(7, w.l * 3.2 + 1);
    return w.h === "primary" ? 14 : 8;
  }
  function drawMap(g, vp) {
    g.save();
    g.beginPath(); g.rect(vp.x0, vp.y0, vp.w, vp.h); g.clip();
    g.fillStyle = K.block; g.fillRect(vp.x0, vp.y0, vp.w, vp.h);
    g.lineCap = "round"; g.lineJoin = "round";
    const mx = 300;
    for (const pass of [0, 1]) for (const w of D.ways) {
      const pts = w.p.map((p) => view(p[0], p[1], vp));
      if (pts.every((q) => q[0] < vp.x0 - mx) || pts.every((q) => q[0] > vp.x0 + vp.w + mx)) continue;
      g.beginPath();
      pts.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])));
      const ww = wayWidth(w);
      g.lineWidth = (pass ? ww : ww + 9) * vp.k;
      g.strokeStyle = pass ? (w.h === "pedestrian" || w.h === "living_street" ? "#F7F4EE" : K.road) : K.walk;
      g.stroke();
    }
    // bus lane (red asphalt, as on Balmes), lane lines in the zoomed views
    g.lineCap = "butt";
    const s0 = Math.max(cum[0], vp.cs - vp.w / 2 / vp.k - 20), s1 = Math.min(cum[cum.length - 1], vp.cs + vp.w / 2 / vp.k + 20);
    const stripe = (lat, width, col, dash) => {
      g.beginPath();
      for (let s = s0; s <= s1; s += 3) { const q = onBalmes(s, lat, vp); s === s0 ? g.moveTo(q[0], q[1]) : g.lineTo(q[0], q[1]); }
      g.lineWidth = width; g.strokeStyle = col; g.setLineDash(dash || []); g.stroke(); g.setLineDash([]);
    };
    stripe(LANES.bus, 3.2 * vp.k, K.busLane);
    if (!vp.ov) {
      stripe(3.2, 1.5, "#D5CFC4");
      stripe(0, 1.2, "#D5CFC4", [12, 14]);
      stripe(-3.2, 1.2, "#D5CFC4", [12, 14]);
    }
    g.restore();
  }
  function drawBase() {
    const b = base.getContext("2d");
    b.fillStyle = K.bg; b.fillRect(0, 0, W, H);
    for (const vp of OV) drawMap(b, vp);
    b.fillStyle = K.ink; b.font = `600 16px ${FONT}`; b.textBaseline = "middle";
    const ym = OV[0].y0 + OV_H + 20;
    J.forEach((jn, j) => {
      const x = onBalmes(jn.s, 0, OV[0])[0];
      b.textAlign = j === 0 ? "right" : j === 1 ? "left" : "center";
      b.fillText(jn.name, x + (j === 0 ? -4 : j === 1 ? 4 : 0), ym);
    });
  }

  const SIG = [K.green, K.amber, K.red, K.red, K.red];   // Balmes head colour per plan code
  const SIGX = [K.red, K.red, K.red, K.green, K.amber];  // cross-street head colour
  function planCode(sc, j, t) {
    const p = sc.plan;
    return p.plan[j][Math.min(p.n - 1, Math.max(0, Math.round((t - p.t0) / p.dt)))];
  }
  function rect(cx, cy, len, wid, ang, fill, stroke) {
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang);
    ctx.fillStyle = fill; ctx.fillRect(-len / 2, -wid / 2, len, wid);
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 1.5; ctx.strokeRect(-len / 2, -wid / 2, len, wid); }
    ctx.restore();
  }
  function angAt(s, vp) { const a = onBalmes(s - 2, 0, vp), b = onBalmes(s + 2, 0, vp); return Math.atan2(b[1] - a[1], b[0] - a[0]); }
  function diamond(x, y, r, col) {
    ctx.fillStyle = col; ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(x, y - r); ctx.lineTo(x + r, y); ctx.lineTo(x, y + r); ctx.lineTo(x - r, y); ctx.closePath(); ctx.fill(); ctx.stroke();
  }
  function tri(x, y, r, col) {
    ctx.fillStyle = col; ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(x, y - r); ctx.lineTo(x + r * 0.9, y + r * 0.7); ctx.lineTo(x - r * 0.9, y + r * 0.7); ctx.closePath(); ctx.fill(); ctx.stroke();
  }
  function badge(x, y, txt, bg, fg, size) {
    ctx.font = `600 ${size || 14}px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    const tw = ctx.measureText(txt).width + 14, h = (size || 14) + 10;
    ctx.fillStyle = bg; ctx.fillRect(x - tw / 2, y - h / 2, tw, h);
    ctx.fillStyle = fg; ctx.fillText(txt, x, y + 0.5);
  }
  function line(a, b, col, w, dash, f) {
    f = f === undefined ? 1 : f;
    ctx.strokeStyle = col; ctx.lineWidth = w; ctx.setLineDash(dash || []);
    ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); ctx.stroke();
    ctx.setLineDash([]);
  }
  const busSAt = (sc, t) => modelToS(interp(sc.keys, t));
  const S_GONE = stopS[stopS.length - 1] + 45;          // bus leaves the picture after Gran Via
  const camS = (sc, t, vp) => Math.min(busSAt(sc, t), S_GONE - 20) + vp.w * 0.12 / vp.k;
  const MEC_S = 1168, MEC_LAT = -48;

  function drawView(vp, sc, t) {
    const z = !vp.ov, k = vp.k;
    const is5g = sc.mode === "v2x";
    const idx = Math.round((t - tA) / DT) + sc.iA;
    const busS = busSAt(sc, t);
    if (z) drawMap(ctx, vp);
    ctx.save();
    ctx.beginPath(); ctx.rect(vp.x0, vp.y0, vp.w, vp.h); ctx.clip();

    // signal heads: across Balmes at the stop line, across each cross-street approach
    J.forEach((jn, j) => {
      const c = planCode(sc, j, t);
      ctx.lineCap = "butt";
      line(onBalmes(stopS[j], -6.6, vp), onBalmes(stopS[j], 6.6, vp), SIG[c], z ? 6 : 4.5);
      for (const sg of (jn.cross_oneway ? [1] : [1, -1])) {
        line(crossPoint(j, -10, sg, 0.3, vp), crossPoint(j, -10, sg, 5.5, vp), SIGX[c], z ? 6 : 3.5);
      }
      if (z) {
        const q = onBalmes(jn.s, 32, vp);
        badge(q[0], q[1], jn.name, "rgba(252,251,248,0.9)", K.muted, 15);
      }
    });
    // bus stops
    M.STOPS_BEFORE.forEach((j) => {
      const q = onBalmes(modelToS(M.JUNCTION_X[j] - 20), 8.8, vp), r = z ? 9 : 5;
      ctx.fillStyle = K.navy; ctx.fillRect(q[0] - r, q[1] - r, 2 * r, 2 * r);
      ctx.fillStyle = "#fff"; ctx.font = `700 ${z ? 13 : 8}px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText("B", q[0], q[1] + 0.5);
    });
    // cars
    const cl = Math.max(4.4 * k, 5), cw = Math.max(1.9 * k, 3);
    for (const c of sc.cars) {
      const li = idx - c.born;
      if (li < 0 || li >= c.trace.length) continue;
      const s = c.trace[li];
      if (c.kind === 0) {
        const q = onBalmes(s, c.lat, vp);
        if (q[0] < vp.x0 - 30 || q[0] > vp.x0 + vp.w + 30) continue;
        rect(q[0], q[1], cl, cw, angAt(s, vp), K.car);
      } else {
        const q = crossPoint(c.j, s, c.sg, 2.2, vp), q2 = crossPoint(c.j, s + 1, c.sg, 2.2, vp);
        if (q[0] < vp.x0 - 30 || q[0] > vp.x0 + vp.w + 30) continue;
        rect(q[0], q[1], cl, cw, Math.atan2(q2[1] - q[1], q2[0] - q[0]), K.carCross);
      }
    }

    const busP = onBalmes(busS - 6, LANES.bus, vp);   // busS is the front of the 12 m bus
    let reqBadge = null;
    if (is5g) {
      const mecP = onBalmes(MEC_S, MEC_LAT, vp);
      if (vp.ov) J.forEach((jn) => line(mecP, onBalmes(jn.s, 0, vp), "rgba(142,91,168,0.18)", 1, [3, 4]));
      // SPaT from every RSU (drawn at 1 Hz; the real rate is 10 Hz)
      const ph = ((t % 1) + 1) % 1;
      J.forEach((jn) => {
        const q = onBalmes(jn.s, 0, vp);
        ctx.strokeStyle = `rgba(30,155,215,${0.4 * (1 - ph)})`; ctx.lineWidth = 1.5;
        ctx.beginPath(); ctx.arc(q[0], q[1], (z ? 10 : 6) + ph * (z ? 120 : 30), 0, 2 * Math.PI); ctx.stroke();
      });
      // PC5: the bus's CAMs to the next RSU
      const jn = J.findIndex((x) => x.s > busS - 5);
      if (jn >= 0 && J[jn].s - busS < 160) line(busP, onBalmes(J[jn].s, 0, vp), K.pc5, z ? 2.5 : 2, [6, 5]);
      // priority request: SREM over Uu → small cell → corridor MEC → junction controller
      for (const e of sc.log) {
        if (!e.msg) continue;
        const ev = e.msg, d = t - ev.request_at;
        const target = onBalmes(J[ev.j].s, 0, vp);
        if (d >= 0 && d < 7) {
          const reqS = busSAt(sc, ev.request_at), reqP = busP;
          let cell = D.small_cells[0];
          for (const c of D.small_cells) if (Math.abs(J[c].s - reqS) < Math.abs(J[cell].s - reqS)) cell = c;
          const cellP = onBalmes(J[cell].s, 11, vp);
          ctx.globalAlpha = d < 5 ? 1 : 1 - (d - 5) / 2;
          line(reqP, cellP, K.uu, z ? 4 : 3, null, Math.min(1, d / 1.2));
          if (d > 1.2) line(cellP, mecP, K.mec, z ? 3 : 2.5, [7, 5], Math.min(1, (d - 1.2) / 1.2));
          if (d > 2.4) line(mecP, target, K.mec, z ? 3 : 2.5, [7, 5], Math.min(1, (d - 2.4) / 1.2));
          ctx.globalAlpha = 1;
          if (d < 5) reqBadge = `priority request → ${J[ev.j].name}`;
        }
        if (d >= 2.4 && t < ev.arrive + ev.wait + 3) {
          ctx.strokeStyle = K.gold; ctx.lineWidth = 3;
          ctx.beginPath(); ctx.arc(target[0], target[1], z ? 46 : 20, 0, 2 * Math.PI); ctx.stroke();
          badge(target[0], target[1] - (z ? 62 : 36), ev.action === "extend" ? "green held" : "early green", "rgba(20,34,49,0.9)", K.gold, z ? 15 : 13);
        }
      }
      J.forEach((jn) => { const q = onBalmes(jn.s, 0, vp); diamond(q[0], q[1], z ? 9 : 6, K.pc5); });
      D.small_cells.forEach((c) => { const q = onBalmes(J[c].s, 11, vp); tri(q[0], q[1], z ? 12 : 8, K.uu); });
      ctx.fillStyle = K.mec; ctx.fillRect(mecP[0] - 50, mecP[1] - 14, 100, 28);
      ctx.fillStyle = "#fff"; ctx.font = `600 13px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText("Corridor MEC", mecP[0], mecP[1] + 1);
    } else {
      // today: the corridor's only bus detector, at Diagonal (Open Data BCN signal inventory)
      const q = onBalmes(stopS[0] - 30, LANES.bus, vp);
      ctx.strokeStyle = K.navy; ctx.lineWidth = 1.5;
      const r = z ? 10 : 5; ctx.strokeRect(q[0] - r * 1.4, q[1] - r, r * 2.8, r * 2);
    }

    // the bus
    if (busS < S_GONE) rect(busP[0], busP[1], Math.max(12 * k, 16), Math.max(2.6 * k, 7), angAt(busS - 6, vp), K.blue, z ? K.navy : "#fff");
    if (z) {
      const red = sc.res.events.find((e) => e.wait > 0 && t >= e.arrive && t < e.arrive + e.wait);
      const dw = sc.res.events.find((e) => e.stop_arrive !== undefined && t >= e.stop_arrive - 20 / v && t < e.stop_depart - 20 / v);
      if (red) badge(busP[0], busP[1] + 34, `waiting at red, ${(red.arrive + red.wait - t).toFixed(0)} s to green`, K.red, "#fff");
      else if (dw) badge(busP[0], busP[1] + 34, "boarding", K.navy, "#fff");
      if (reqBadge) badge(busP[0], busP[1] - 30, reqBadge, K.uu, "#fff");
    }
    ctx.restore();
    if (vp.ov) {   // which part the zoomed view shows
      const zv = ZM.find((x) => x.key === sc.mode);
      const a = view(zv.c.x, zv.c.y, vp)[0], hw = zv.w / 2 / zv.k * vp.k;
      const l = Math.max(vp.x0 + 3, a - hw), r = Math.min(vp.x0 + vp.w - 3, a + hw);
      ctx.strokeStyle = K.navy; ctx.lineWidth = 1.5; if (r > l) ctx.strokeRect(l, vp.y0 + 3, r - l, vp.h - 6);
      badge(vp.x0 + 58, vp.y0 + 20, is5g ? "5G PRIORITY" : "TODAY", is5g ? K.blue : K.navy, "#fff", 13);
    }
    ctx.strokeStyle = K.rule; ctx.lineWidth = 1; ctx.strokeRect(vp.x0 + 0.5, vp.y0 + 0.5, vp.w - 1, vp.h - 1);
  }

  function delaySoFar(sc, t) {
    let d = 0;
    for (const e of sc.res.events) if (e.wait > 0 && t > e.arrive) d += Math.min(e.wait, t - e.arrive);
    return d;
  }
  function fmt(s) { s = Math.max(0, s); return `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`; }

  function drawTags(vp, sc, t) {
    const is5g = sc.mode === "v2x", done = t >= sc.res.end;
    const x = vp.x0 + 12, y = vp.y0 + 12, w = vp.w - 24 - 230;
    ctx.fillStyle = "rgba(252,251,248,0.95)"; ctx.fillRect(x, y, w, 78);
    ctx.strokeStyle = K.rule; ctx.lineWidth = 1; ctx.strokeRect(x + 0.5, y + 0.5, w - 1, 77);
    ctx.textAlign = "left"; ctx.textBaseline = "alphabetic";
    ctx.fillStyle = is5g ? K.blue : K.ink; ctx.font = `700 19px ${FONT}`; ctx.fillText(vp.title, x + 14, y + 26);
    const tw = ctx.measureText(vp.title).width;
    ctx.fillStyle = K.muted; ctx.font = `400 14px ${FONT}`; ctx.fillText(vp.sub, x + 24 + tw, y + 26);
    const last = sc.log.filter((e) => e.t <= t).pop();
    ctx.fillStyle = K.ink; ctx.font = `400 16px ${FONT}`;
    ctx.fillText(last ? last.text : "Bus approaching Diagonal", x + 14, y + 60);
    const cx = vp.x0 + vp.w - 12 - 220;
    ctx.fillStyle = "rgba(252,251,248,0.95)"; ctx.fillRect(cx, y, 220, 78);
    ctx.strokeRect(cx + 0.5, y + 0.5, 219, 77);
    ctx.fillStyle = K.muted; ctx.font = `400 14px ${FONT}`;
    ctx.fillText(done ? `At red lights · trip ${fmt(sc.res.end - inp.start)}` : "At red lights so far", cx + 14, y + 24);
    ctx.fillStyle = is5g ? K.blue : K.red; ctx.font = `700 38px ${FONT}`;
    ctx.fillText(`${delaySoFar(sc, t).toFixed(1)} s`, cx + 14, y + 66);
  }

  function drawChrome(t) {
    ctx.textAlign = "left"; ctx.textBaseline = "alphabetic";
    ctx.fillStyle = K.ink; ctx.font = `700 34px ${FONT}`;
    ctx.fillText("Carrer de Balmes, Diagonal → Gran Via: one bus, two signal systems", X0, 52);
    ctx.fillStyle = K.muted; ctx.font = `400 17px ${FONT}`;
    ctx.fillText(`Same bus, same start, same ${M.STOPS_BEFORE.length} stops. Streets from OpenStreetMap; signals and bus from bus_priority_sim.py (cycle ${M.CYCLE} s, Balmes green ${M.GREEN} s, green wave ${M.WAVE_KMH} km/h, bus ${M.BUS_KMH} km/h).`, X0, 84);
    ctx.textAlign = "right"; ctx.fillStyle = K.muted; ctx.font = `400 14px ${FONT}`;
    ctx.fillText("trip time", X1, 26);
    ctx.fillStyle = K.ink; ctx.font = `700 34px ${FONT}`;
    ctx.fillText(fmt(t - inp.start), X1, 62);

    let x = X0;
    const y = 936;
    const item = (draw, txt) => { draw(x + 10, y); ctx.fillStyle = K.ink; ctx.font = `400 15px ${FONT}`; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillText(txt, x + 28, y); x += 28 + ctx.measureText(txt).width + 24; };
    item((a, b) => rect(a, b, 22, 8, 0, K.blue, K.navy), "Bus (bus lane)");
    item((a, b) => rect(a, b, 11, 6, 0, K.car), "Car");
    item((a, b) => { ctx.fillStyle = K.navy; ctx.fillRect(a - 6, b - 6, 12, 12); }, "Bus stop");
    item((a, b) => { ctx.lineCap = "butt"; line([a - 6, b], [a, b], K.green, 14); line([a + 2, b], [a + 8, b], K.red, 14); }, "Signal (Balmes / cross street)");
    item((a, b) => diamond(a, b, 7, K.pc5), "RSU, PC5 5.9 GHz");
    item((a, b) => tri(a, b, 9, K.uu), "5G small cell, n78");
    item((a, b) => line([a - 11, b], [a + 11, b], K.uu, 3), "Priority request (Uu)");
    item((a, b) => line([a - 11, b], [a + 11, b], K.pc5, 2, [5, 4]), "CAM / SPaT (PC5)");
    item((a, b) => line([a - 11, b], [a + 11, b], K.mec, 2.5, [6, 4]), "Fibre");

    const mc = D.mc, red = Math.round(100 * (1 - mc.v2x.mean / mc.today.mean));
    ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillStyle = K.ink; ctx.font = `600 19px ${FONT}`;
    ctx.fillText(`Over ${M.N_TRIPS.toLocaleString("en")} simulated trips: ${mc.today.mean.toFixed(1)} s at red lights today, ${mc.v2x.mean.toFixed(1)} s with 5G priority (−${red}%, ${(mc.today.mean - mc.v2x.mean).toFixed(1)} s saved per trip).`, X0, 984);
    ctx.fillStyle = K.muted; ctx.font = `400 13px ${FONT}`;
    ctx.fillText("Map data © OpenStreetMap contributors (ODbL). Signal delay only: car queues in front of the bus and the cost to cross streets are not modelled, as in the report; the cars are illustration.", X0, 1024);
    ctx.fillText(`One request takes ${D.latency.f3_ms.toFixed(0)} ms end to end (latency_budget.py); the message lines are slowed down to be visible. One RSU per junction, one small cell every three junctions (report, section 4).`, X0, 1046);
  }

  function render(t) {
    ctx.drawImage(base, 0, 0);
    ZM.forEach((vp) => setCentre(vp, camS(SC[vp.key], t, vp)));
    OV.forEach((vp) => drawView(vp, SC[vp.key], t));
    ZM.forEach((vp) => { drawView(vp, SC[vp.key], t); drawTags(vp, SC[vp.key], t); });
    drawChrome(t);
  }

  // ---------------------------------------------------------------- run
  const isVideo = /[?&]video=1/.test(location.search);
  if (isVideo) document.body.classList.add("video");
  rebuild();
  let isReady = false;
  const fonts = document.fonts ? Promise.all(["400", "600", "700"].map((w) => document.fonts.load(`${w} 20px ${FONT}`))) : Promise.resolve();
  const ready = fonts.then(() => { drawBase(); isReady = true; render(T); });
  window.balmesSim = { ready, renderAt: (dt) => render(tA + dt), duration: () => tB - tA,
    v2xEnd: () => SC.v2x.res.end - tA, todayEnd: () => SC.today.res.end - tA,
    events: () => ({ today: SC.today.log.map((e) => [e.t - tA, e.text]), v2x: SC.v2x.log.map((e) => [e.t - tA, e.text]) }) };
  if (isVideo) return;

  const play = document.getElementById("play"), scrub = document.getElementById("scrub");
  play.onclick = () => { if (T >= tB) T = tA; playing = !playing; play.textContent = playing ? "Pause" : "Play"; };
  document.getElementById("speed").onchange = (e) => { speed = +e.target.value; };
  scrub.oninput = () => { T = tA + (tB - tA) * scrub.value / 1000; };
  const restart = () => { rebuild(); playing = true; play.textContent = "Pause"; };
  document.getElementById("random").onclick = () => { seed += 1; inp = BM.randomTrip(M, seed * 7919); label = `Random trip ${seed - 1}`; restart(); };
  document.getElementById("featured").onclick = () => { inp = { start: D.featured.start, dwell: D.featured.dwell }; label = "Typical trip"; restart(); };
  let last = null;
  function frame(now) {
    if (last !== null && playing) {
      T = Math.min(tB, T + (now - last) / 1000 * speed);
      if (T >= tB) { playing = false; play.textContent = "Replay"; }
      scrub.value = Math.round(1000 * (T - tA) / (tB - tA));
    }
    last = now;
    if (isReady) render(T);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
