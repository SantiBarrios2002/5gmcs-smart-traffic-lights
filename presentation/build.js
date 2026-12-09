// Final presentation deck, 5GMCS Team 1: 5G smart traffic lights on Carrer Balmes.
// Design follows the team's first presentation (IBM Plex Sans, navy + warm off-white).
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
// applyTheme writes the palette into the theme part; optional (set PPTX_SKILL to the pptx skill folder)
const applyTheme = process.env.PPTX_SKILL ? require(process.env.PPTX_SKILL + "/scripts/apply_theme.js").applyTheme : async () => {};

// assets: presentation/assets (covers, logo art), else the repo's figures/ and animations/out/
const A = (f) => [path.join(__dirname, "assets", f), path.join(__dirname, "..", "figures", f), path.join(__dirname, "..", "animations", "out", f)]
  .find((p) => fs.existsSync(p)) || (() => { throw new Error("missing asset " + f); })();
const b64 = (f) => "image/png;base64," + fs.readFileSync(A(f)).toString("base64");

// Economics figures: generated from the NPV model by extract_economics.py
const E = JSON.parse(fs.readFileSync(path.join(__dirname, "economics.json"), "utf8"));
const f1 = (v) => v.toFixed(1), f0 = (v) => Math.round(v).toString();
const keur = (v) => `€${Math.round(v / 1000)} k`;
const meur = (v) => `€${(v / 1e6).toFixed(2)} M`;
const smeur = (v) => `${v < 0 ? "−" : "+"}€${Math.abs(v / 1e6).toFixed(2)} M`;
const pct1 = (v) => `${(v * 100).toFixed(1)}%`;
const mWords = (v) => (Math.abs(v) < 1e6 ? Math.abs(v / 1e6).toFixed(2) : (v / 1e6).toFixed(1));
const keurWords = (v) => `${(Math.round(v / 1000) * 1000).toLocaleString("en-US")} euro`;

// Palette taken from the first deck
const K = {
  navy: "142231", ink: "1C2633", muted: "5E6875", bg: "F5F3EE", card: "FCFBF8",
  cardLine: "E2DED5", rule: "C4C2BE", blue: "2F6FB3", amber: "A65F12", gold: "E9A23B",
  green: "2F7D5B", light: "F2EFE8", lightMuted: "C9D1DA", darkCard: "1C2B3D",
  darkLine: "3A4A5C", head: "E9E5DC", red: "B4442E",
};

const THEME = {
  name: "5GMCS Team 1",
  headFontFace: "IBM Plex Sans",
  bodyFontFace: "IBM Plex Sans",
  colors: {
    dk1: K.ink, lt1: "FFFFFF", dk2: K.navy, lt2: K.bg,
    accent1: K.blue, accent2: K.amber, accent3: K.gold, accent4: K.green,
    accent5: K.muted, accent6: K.cardLine, hlink: K.blue, folHlink: K.amber,
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5, same as the first deck
pres.title = "5G Smart Traffic Lights on Carrer Balmes: final presentation";
pres.author = "5GMCS Team 1";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };

const X0 = 0.89, W0 = 11.56; // content left edge and width, as in the first deck

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: K.bg },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: X0, y: 0.72, w: W0, h: 0.7,
      fontSize: 32, bold: true, color: K.ink, margin: 0, valign: "middle", align: "left" }, text: "" } },
  ],
  slideNumber: { x: 12.0, y: 6.82, w: 0.45, h: 0.26, fontSize: 12, color: K.muted, align: "right" },
});
pres.defineSlideMaster({
  title: "DARK",
  background: { color: K.navy },
  objects: [],
});

let n = 0;
function newSlide(master, section) {
  n++;
  return pres.addSlide({ masterName: master, sectionTitle: section });
}
function T(slide, text, o) {
  slide.addText(text, Object.assign({ isTextBox: true, margin: 0, fontSize: 15, color: K.ink, valign: "top" }, o));
}
function foot(slide, text, dark) {
  T(slide, text, { x: X0, y: 6.82, w: 10.8, h: 0.26, fontSize: 11, color: dark ? "A9B3BF" : K.muted, valign: "middle" });
}
function card(slide, x, y, w, h, o = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: o.r ?? 0.08,
    fill: { color: o.fill || K.card }, line: { color: o.line || K.cardLine, width: o.lw || 0.75 },
    objectName: o.name,
  });
}
function video(slide, file, x, y, w, name) {
  const h = w * 9 / 16;
  slide.addMedia({ type: "video", path: A(file + ".mp4"), cover: b64(file + "_cover.png"), x, y, w, h, objectName: name });
  return h;
}
function hline(slide, x, y, w, color) {
  slide.addShape(pres.shapes.LINE, { x, y, w, h: 0, line: { color: color || K.rule, width: 0.75 } });
}
// big number + small label + explanation row, as on slide 10 of the first deck
function statRow(slide, y, big, sub, text, color, o = {}) {
  const bw = o.bw || 2.3, x = o.x || X0, tw = o.tw || 3.9;
  T(slide, big, { x, y, w: bw, h: 0.5, fontSize: o.bigSize || 28, bold: true, color: color || K.blue, valign: "bottom" });
  if (sub) T(slide, sub, { x, y: y + 0.54, w: bw, h: 0.25, fontSize: 10, color: K.muted });
  T(slide, text, { x: x + bw + 0.2, y: y + 0.08, w: tw, h: 0.75, fontSize: o.textSize || 14, color: K.ink });
}

// ---------------------------------------------------------------- 1. Title
pres.addSection({ title: "Opening" });
{
  const s = newSlide("DARK", "Opening");
  T(s, "5GMCS · DESIGN AND TECHNO-ECONOMICS · TEAM 1", { x: X0, y: 0.89, w: 9.5, h: 0.3, fontSize: 14, color: K.gold });
  T(s, "5G Smart Traffic Lights on Carrer Balmes", { x: X0, y: 2.05, w: 9.4, h: 1.9, fontSize: 52, bold: true, color: K.light, valign: "middle" });
  T(s, "Who talks to whom, does the radio close, and does it pay?", { x: X0, y: 4.1, w: 9.4, h: 0.45, fontSize: 20, color: K.lightMuted });
  T(s, "Santiago Pablo Barrios Pérez · Marcos Carmona López · Adrián Escalona Perea · Haizea Vidal Gómez",
    { x: X0, y: 6.02, w: 11.9, h: 0.3, fontSize: 14, color: K.light });
  T(s, "Final presentation · Design and techno-economic assessment · December 2026",
    { x: X0, y: 6.38, w: 11.9, h: 0.26, fontSize: 12, color: "A9B3BF" });
  // traffic light, same artwork as the first deck
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 10.83, y: 1.39, w: 1.17, h: 3.61, rectRadius: 0.5, fill: { color: "0F1A26" }, line: { type: "none" }, objectName: "Traffic light" });
  s.addImage({ path: A("image3.png"), x: 11.07, y: 1.64, w: 0.69, h: 0.69, altText: "Red light" });
  s.addImage({ path: A("image2.png"), x: 11.07, y: 2.85, w: 0.69, h: 0.69, altText: "Amber light" });
  s.addImage({ path: A("image4.png"), x: 11.07, y: 4.06, w: 0.69, h: 0.69, altText: "Green light" });
  s.addNotes("In November we presented the use case and its requirements. Today: the design (who talks to whom and with which protocols, which was the open question last time), whether the radio links close, whether one sidelink channel is enough, and whether the corridor pays back. About 20 seconds.");
}

// ---------------------------------------------------------------- 2. Recap: Balmes
pres.addSection({ title: "Use case" });
{
  const s = newSlide("CONTENT", "Use case");
  s.addText("Balmes: 11 junctions, one direction, four bus lines", { placeholder: "title" });
  const rows = [
    ["11", "1.28 km, Diagonal to Gran Via", "signalised junctions, one-way southbound, three general lanes plus a bus lane", K.blue],
    ["24,400", "Open Data BCN 2025 [11]", "vehicles per day southbound, our average of counters 4051 and 4099", K.blue],
    ["284", "TMB GTFS [13]", "bus trips per weekday over the whole corridor on lines 7, V15, 63 and 67", K.blue],
    ["5", "Diputació to Mallorca [7]", "controllers already connected to a cloud platform by the DGT 3.0 pilot (2019)", K.amber],
  ];
  rows.forEach((r, i) => {
    const y = 1.75 + i * 1.12;
    statRow(s, y, r[0], r[1], r[2], r[3], { tw: 3.95 });
    if (i < rows.length - 1) hline(s, X0, y + 0.98, 6.45);
  });
  card(s, 7.75, 1.75, 4.7, 4.25, { fill: K.navy, line: K.navy, name: "What is new" });
  T(s, "WHAT IS NEW", { x: 8.08, y: 2.05, w: 4.1, h: 0.26, fontSize: 12, color: K.gold });
  T(s, "We reverse the flow of DGT 3.0", { x: 8.08, y: 2.42, w: 4.1, h: 0.4, fontSize: 20, bold: true, color: K.light });
  T(s, [
    { text: "DGT 3.0: ", options: { bold: true } },
    { text: "the signal tells the driver what the light will be. One-way, ~300 ms, over a public cloud [5].", options: { breakLine: true } },
    { text: " ", options: { fontSize: 8, breakLine: true } },
    { text: "Our use case: ", options: { bold: true } },
    { text: "road users tell the signal what is arriving, so the junction retimes every cycle and gives buses and ambulances priority." },
  ], { x: 8.08, y: 3.0, w: 4.1, h: 2.7, fontSize: 15, color: K.light, paraSpaceAfter: 4 });
  foot(s, "[5] SEAT/DGT pilot, 2019 · [7] Ajuntament, DGT 3.0, 2021 · [11] Open Data BCN aforaments · [13] TMB GTFS");
  s.addNotes("One slide to recall the case. Balmes between Diagonal and Gran Via is one-way southbound, 11 signalised junctions in 1.28 km. About 24,400 vehicles a day and 284 bus trips a weekday, both our own calculation on official open data. Five of these controllers were already connected in the DGT 3.0 pilot. The difference: DGT 3.0 sends the light state to the driver. We add the opposite direction, from road users to the signal, which is what lets the signal react and give priority. About 1 minute.");
}

// ---------------------------------------------------------------- 3. Architecture
pres.addSection({ title: "Design" });
{
  const s = newSlide("CONTENT", "Design");
  s.addText("Three tiers, and the local controller keeps the last word", { placeholder: "title" });
  const iw = 7.35, ih = iw * 1292 / 2040;
  s.addImage({ path: A("arch.png"), x: X0, y: 1.7, w: iw, h: ih, altText: "Three-tier architecture: road users, junction tier, corridor tier and city tier" });
  const tx = 8.55, tw = 3.9;
  const tiers = [
    ["JUNCTION · 100 ms – 1 s", "RSU + edge box fuse V2X, cameras and loops and adjust phase splits within limits.", K.amber],
    ["CORRIDOR · 1 – 10 s", "MEC node with a local UPF: green waves and bus and ambulance priority along Balmes.", K.green],
    ["CITY · minutes", "Policy, monitoring, PKI and anonymised data export to the traffic centre.", K.blue],
  ];
  tiers.forEach((t, i) => {
    const y = 1.7 + i * 1.12;
    T(s, t[0], { x: tx, y, w: tw, h: 0.26, fontSize: 12, bold: true, color: t[2] });
    T(s, t[1], { x: tx, y: y + 0.3, w: tw, h: 0.75, fontSize: 14 });
  });
  card(s, tx, 5.12, tw, 1.24, { fill: K.navy, line: K.navy, name: "Fail-safe" });
  T(s, [
    { text: "Fail-safe: ", options: { bold: true } },
    { text: "the controller's conflict monitor stays. Lose the corridor, run local adaptive; lose the edge, run the loop plan." },
  ], { x: tx + 0.22, y: 5.25, w: tw - 0.44, h: 1.0, fontSize: 13, color: K.light, valign: "middle" });
  foot(s, "Own design, based on the 5G V2X architecture of TS 23.287 [24] and ETSI MEC [20]");
  s.addNotes("Three tiers, each with its own time scale. The junction tier works in 100 ms to 1 s and can run alone. The corridor tier is a MEC node at an operator aggregation site, with a local UPF so traffic breaks out at the edge; it coordinates green waves and handles priority. The city tier sets policy. Safety never moves to the network: the existing controller keeps its hardware conflict monitor, so a network failure can only make the system less smart, never unsafe. About 1 minute.");
}

// ---------------------------------------------------------------- 4. The professor's question (dark)
{
  const s = newSlide("DARK", "Design");
  T(s, "YOUR QUESTION FROM THE FIRST PRESENTATION", { x: X0, y: 1.0, w: 11.5, h: 0.4, fontSize: 14, color: K.gold });
  T(s, "Which links exist, what do cars exchange, and with which protocols?", { x: X0, y: 1.45, w: 10.9, h: 1.7, fontSize: 44, bold: true, color: K.light, valign: "middle" });
  T(s, "Twelve links in three families. The same ETSI C-ITS messages travel over both radio paths; only the transport changes.",
    { x: X0, y: 3.4, w: 10.4, h: 0.75, fontSize: 18, color: K.lightMuted });
  const cards = [
    ["PC5 SIDELINK · 5.9 GHz", "Broadcast at the junction", "V2V, V2I, I2V. No IP, no network: ETSI ITS stack over LTE-V2X or NR sidelink.", false],
    ["UU · n78 V2X SLICE", "Same messages, further away", "V2N and phones to the corridor MEC over AMQP 1.0 / TLS / IP, SST 4 slice.", true],
    ["WIRED + CONTROL PLANE", "Inside the junction and the core", "Cameras, controller (UNE 135401), DATEX II, PKI (TS 102 941), PCF over N1/N2.", false],
  ];
  cards.forEach((c, i) => {
    const x = X0 + i * 4.06, w = 3.78;
    card(s, x, 4.55, w, 1.75, { fill: K.darkCard, line: c[3] ? K.gold : K.darkLine, name: c[0] });
    T(s, c[0], { x: x + 0.22, y: 4.72, w: w - 0.44, h: 0.24, fontSize: 11, color: c[3] ? K.gold : K.lightMuted });
    T(s, c[1], { x: x + 0.22, y: 5.0, w: w - 0.44, h: 0.3, fontSize: 15, bold: true, color: K.light });
    T(s, c[2], { x: x + 0.22, y: 5.38, w: w - 0.44, h: 0.82, fontSize: 12, color: K.lightMuted });
  });
  s.addNotes("This was the open question from the first presentation, so it gets the next four slides. Short answer: twelve links, three families. Over the air at the junction it's PC5 sidelink, pure broadcast with no IP. Further away it's the operator's n78 network in a V2X slice, carrying the very same messages over IP. And the rest is wired or control plane: cameras, the signal controller, the city, certificates and policy. About 40 seconds.");
}

// ---------------------------------------------------------------- 5. What cars exchange (video left)
{
  const s = newSlide("CONTENT", "Design");
  s.addText("What vehicles say: six messages, all broadcast", { placeholder: "title" });
  const vw = 6.55;
  const vh = video(s, "ProtocolStacks", X0, 1.7, vw, "Video: protocol stacks");
  T(s, "Vehicles never address each other: on PC5 every message is a broadcast that any receiver in range may use.",
    { x: X0, y: 1.7 + vh + 0.15, w: vw, h: 0.6, fontSize: 13, color: K.muted });
  const mx = 7.75, mw = 4.7;
  const msgs = [
    ["CAM", "vehicle → all · 1–10 Hz", "Position, speed, heading, vehicle type [16]", K.blue],
    ["DENM", "vehicle → all · on event", "Hard braking, approaching ambulance [36]", K.blue],
    ["CPM", "vehicle or RSU → all", "Objects its sensors see, incl. non-V2X cars [37]", K.blue],
    ["SPATEM + MAPEM", "RSU → vehicles · 10 Hz", "Light state, time to change, lane geometry [17]", K.amber],
    ["SREM → SSEM", "bus, ambulance ↔ junction", "Priority request and the junction's answer [17]", K.amber],
    ["VAM", "phone → network", "Pedestrian or cyclist awareness [38]", K.green],
  ];
  msgs.forEach((m, i) => {
    const y = 1.7 + i * 0.76;
    T(s, m[0], { x: mx, y, w: 2.0, h: 0.3, fontSize: 15, bold: true, color: m[3] });
    T(s, m[1], { x: mx + 2.05, y: y + 0.03, w: mw - 2.05, h: 0.28, fontSize: 11, color: K.muted, align: "right" });
    T(s, m[2], { x: mx, y: y + 0.32, w: mw, h: 0.3, fontSize: 13 });
    if (i < msgs.length - 1) hline(s, mx, y + 0.69, mw);
  });
  foot(s, "ETSI C-ITS message set: [16] EN 302 637-2 · [17] TS 103 301 · [36] EN 302 637-3 · [37] TS 103 324 · [38] TS 103 300-3");
  s.addNotes("Click the video to play it (31 s). What cars exchange: the CAM is the heartbeat, position, speed and heading up to 10 times a second. DENM is an event, like hard braking or an approaching ambulance. CPM is what a vehicle's or RSU's sensors see, which is how cars without V2X get counted. The junction broadcasts SPATEM and MAPEM: light state, time to change and lane geometry. A bus or ambulance sends a SREM and gets an SSEM back. Phones send VAMs. The key point: on PC5 nobody addresses anybody, everything is broadcast. About 1.5 minutes.");
}

// ---------------------------------------------------------------- 6. Two transports
{
  const s = newSlide("CONTENT", "Design");
  s.addText("One message set, two transports", { placeholder: "title" });
  const colW = 4.6, gx = 2.36;
  const lx = X0, rx = X0 + colW + gx;
  T(s, "PC5 SIDELINK · AT THE JUNCTION", { x: lx, y: 1.6, w: colW, h: 0.26, fontSize: 12, bold: true, color: K.blue });
  T(s, "Uu · V2X SLICE TO THE CORRIDOR MEC", { x: rx, y: 1.6, w: colW, h: 0.26, fontSize: 12, bold: true, color: K.green });
  const left = [
    ["Facilities", "CAM · DENM · CPM · SPATEM · MAPEM · SREM · SSEM", true],
    ["Security", "TS 103 097 signature, pseudonym certificate", true],
    ["Networking & transport", "BTP over GeoNetworking (EN 302 636)", false],
    ["Access", "LTE-V2X (EN 303 613) or NR-V2X sidelink, 5.9 GHz", false],
  ];
  const right = [
    ["Facilities", "Same ASN.1 messages, same signature", true],
    ["Session", "AMQP 1.0 over TLS, geographic topics (C-Roads)", false],
    ["Transport & network", "TCP / IP, PDU session in the V2X slice (SST 4)", false],
    ["Access + core", "NR user plane on n78 → N3 GTP-U → edge UPF → N6", false],
  ];
  const rowH = 0.78, y0 = 2.0;
  const drawStack = (rows, x, accent) => rows.forEach((r, i) => {
    const y = y0 + i * (rowH + 0.12);
    card(s, x, y, colW, rowH, { fill: r[2] ? "FBF1E3" : K.card, line: r[2] ? K.amber : K.cardLine, r: 0.06, name: r[0] });
    T(s, r[0], { x: x + 0.2, y: y + 0.1, w: colW - 0.4, h: 0.28, fontSize: 14, bold: true });
    T(s, r[1], { x: x + 0.2, y: y + 0.4, w: colW - 0.4, h: 0.3, fontSize: 12, color: K.muted });
  });
  drawStack(left, lx, K.blue);
  drawStack(right, rx, K.green);
  // centre: what is shared
  const cx = lx + colW + 0.2, cw = gx - 0.4;
  T(s, "shared", { x: cx, y: y0 + 0.55, w: cw, h: 0.3, fontSize: 13, bold: true, color: K.amber, align: "center" });
  s.addShape(pres.shapes.LINE, { x: cx + 0.05, y: y0 + rowH / 2 + 0.45, w: cw - 0.1, h: 0, line: { color: K.amber, width: 1.25, beginArrowType: "triangle", endArrowType: "triangle" } });
  T(s, "different", { x: cx, y: y0 + 2.45, w: cw, h: 0.3, fontSize: 13, bold: true, color: K.muted, align: "center" });
  const yb = y0 + 4 * (rowH + 0.12) + 0.08;
  T(s, [{ text: "No IP and no network: ", options: { bold: true } }, { text: "works with zero coverage, within ~300 m." }],
    { x: lx, y: yb, w: colW, h: 0.55, fontSize: 13 });
  T(s, [{ text: "Out of PC5 range: ", options: { bold: true } }, { text: "an ambulance 500 m away reaches the corridor in ~0.16 s." }],
    { x: rx, y: yb, w: colW, h: 0.55, fontSize: 13 });
  foot(s, "[24] TS 23.287 (V1, N1, N2, N3, N6) · [31]–[34] ETSI ITS GeoNetworking, BTP, LTE-V2X access, security · [39] C-Roads IP-based interface");
  s.addNotes("The design choice that keeps this simple: one message set, two transports. On PC5 the ETSI ITS stack: facilities, security header, BTP over GeoNetworking, and the LTE-V2X or NR sidelink access layer. No IP and no network, which is why it works at the junction even without coverage. Over Uu the same signed ASN.1 message goes inside an IP PDU session in the V2X slice, AMQP 1.0 over TLS as in the C-Roads IP interface, through the gNB, N3 to the edge UPF and N6 to the corridor MEC. That second path is what lets an ambulance half a kilometre away reach the corridor before it is in sidelink range. About 1.5 minutes.");
}

// ---------------------------------------------------------------- 7. Every link table
{
  const s = newSlide("CONTENT", "Design");
  s.addText("Every link, its interface and its protocol", { placeholder: "title" });
  const H = (t) => ({ text: t, options: { bold: true, fill: { color: K.head }, color: K.ink } });
  const L = (t, c) => ({ text: t, options: { bold: true, color: c } });
  const rows = [
    [H("Link"), H("Between"), H("Interface"), H("Messages"), H("Protocol stack (top to bottom)")],
    [L("V2V", K.blue), "Vehicle ↔ vehicle", "PC5 broadcast, 5.9 GHz", "CAM, DENM, CPM", "Facilities / TS 103 097 / BTP + GN / LTE-V2X or NR SL"],
    [L("V2I", K.blue), "Vehicle, bus → RSU", "PC5 broadcast", "CAM, CPM, SREM", "As V2V"],
    [L("I2V", K.blue), "RSU → vehicles", "PC5 broadcast", "SPATEM, MAPEM, SSEM, DENM", "As V2V"],
    [L("V2N", K.green), "Vehicle, bus, ambulance ↔ MEC", "Uu n78 → N3 → N6, V2X slice", "SREM, SSEM, CAM, SPATEM", "Message / AMQP 1.0 / TLS / TCP / IP / NR"],
    [L("P2N", K.green), "Phone ↔ corridor MEC", "Uu n78", "VAM, crossing request, warning", "App over HTTPS or AMQP / IP / NR"],
    [L("Sensors", K.ink), "Camera, radar → junction edge", "Ethernet or fibre", "Video, object lists", "RTSP/RTP, ONVIF"],
    [L("Control", K.ink), "Junction edge ↔ controller", "Ethernet in the cabinet", "Phase commands, signal state", "UNE 135401-4/-5 or vendor"],
    [L("Corridor", K.ink), "Junction edge ↔ corridor MEC", "Fibre (Uu as backup)", "Object lists, queues, offsets", "AMQP 1.0 / TLS / IP"],
    [L("City", K.ink), "Corridor MEC ↔ traffic centre", "IP backhaul", "Policies, plans, traffic data", "DATEX II, HTTPS"],
    [L("Policy", K.amber), "PCF → vehicle, gNB", "N1, N2 (control plane)", "V2X policy, PC5 QoS", "NAS, NGAP"],
    [L("Security", K.amber), "PKI ↔ vehicles, RSUs", "Uu or fixed IP", "Certificates, revocation lists", "ETSI TS 102 941 over HTTPS"],
    [L("Time", K.amber), "GNSS, PTP → RSUs, controllers", "Satellite, fibre", "Time reference", "GNSS, IEEE 1588 PTP"],
  ];
  s.addTable(rows, {
    x: X0, y: 1.6, w: W0, colW: [0.95, 2.6, 2.35, 2.5, 3.16],
    fontSize: 11, fontFace: "IBM Plex Sans", color: K.ink, rowH: 0.36, valign: "middle",
    border: { type: "solid", pt: 0.75, color: K.rule }, fill: { color: K.bg }, margin: [0, 0.06, 0, 0.06],
  });
  T(s, [
    { text: "Blue", options: { bold: true, color: K.blue } }, { text: " PC5 sidelink   " },
    { text: "Green", options: { bold: true, color: K.green } }, { text: " 5G network (Uu)   " },
    { text: "Dark", options: { bold: true } }, { text: " wired   " },
    { text: "Amber", options: { bold: true, color: K.amber } }, { text: " control plane, security and time" },
  ], { x: X0, y: 6.42, w: W0, h: 0.28, fontSize: 12, color: K.muted });
  foot(s, "Report Table 8 · [17] TS 103 301 · [24] TS 23.287 · [35] TS 102 941 · [39] C-Roads · [40] UNE 135401 · [41] DATEX II · [45] IEEE 1588");
  s.addNotes("The full answer in one table, for reference; I won't read it. Three things to point out. First, the three PC5 links share one stack. Second, the controller link is the one we cannot choose: Spanish controllers speak UNE 135401 type M or type V, or a vendor protocol, so an adapter on the edge box translates. Third, the easy-to-forget links: the PCF pushes PC5 policy over N1 and N2, the PKI issues certificates over HTTPS per ETSI TS 102 941, and every cabinet shares a time base so green-wave offsets line up. About 1 minute.");
}

// ---------------------------------------------------------------- 8. Latency + ambulance (video right)
{
  const s = newSlide("CONTENT", "Design");
  s.addText("Ambulance: 0.16 s of network, 12 s of signal timing", { placeholder: "title" });
  const vw = 6.55, vx = X0 + W0 - vw;
  const vh = video(s, "AmbulancePreemption", vx, 1.7, vw, "Video: ambulance pre-emption");
  T(s, "Request sent 500 m out over n78; every junction downstream clears in sequence.",
    { x: vx, y: 1.7 + vh + 0.15, w: vw, h: 0.55, fontSize: 13, color: K.muted });
  const rows = [
    ["0.16 s", "of the 0.5 s target", "for the priority request over Uu, from vehicle to signal decision", K.green],
    ["≈50 ms", "F1 and F2 on PC5", "of the 100 ms that TS 22.185 allows for V2I and I2V", K.blue],
    ["24 s", "500 m at 50 km/h = 36 s", "to spare after the worst case: min green 7 s, amber 3 s, all-red 2 s", K.amber],
  ];
  rows.forEach((r, i) => {
    const y = 1.75 + i * 1.32;
    T(s, r[0], { x: X0, y, w: 4.5, h: 0.5, fontSize: 28, bold: true, color: r[3], valign: "bottom" });
    T(s, r[1], { x: X0, y: y + 0.54, w: 4.5, h: 0.25, fontSize: 10, color: K.muted });
    T(s, r[2], { x: X0, y: y + 0.8, w: 4.5, h: 0.45, fontSize: 13 });
  });
  T(s, [{ text: "Largest single term: ", options: { bold: true } }, { text: "the last hop to the controller (~100 ms), not the radio." }],
    { x: X0, y: 5.75, w: 4.5, h: 0.6, fontSize: 13 });
  foot(s, "latency_budget.py; component values are typical figures and our assumptions · [2] TS 22.185 R-5.2.1-003/-004");
  s.addNotes("Click to play (40 s). The ambulance asks for priority 500 m before Balmes over the 5G network, because it is out of sidelink range. The request reaches the corridor and the decision reaches the controller in about 0.16 s, a third of our 0.5 s target, and the biggest term is the last wired hop to the controller, not the radio. The PC5 flows use about half of their 100 ms. Then the signal timings take over: in the worst case the cross street just got green and needs 7 s minimum green, 3 s amber and 2 s all-red. That is 12 s, and the ambulance is still 24 s away. So the network is about 1% of the time; what matters is sending the request early. About 1.5 minutes.");
}

// ---------------------------------------------------------------- 9. Link budget (video left)
pres.addSection({ title: "Radio" });
{
  const s = newSlide("CONTENT", "Radio");
  s.addText("Range is not the limit in line of sight; corners are", { placeholder: "title" });
  const vw = 6.55;
  const vh = video(s, "LinkBudget", X0, 1.7, vw, "Video: link budget vehicle to RSU");
  T(s, "TR 38.901 UMi street canyon, 90% edge reliability, 3 dB interference margin. Required range: 111 m (4 s at 100 km/h closing).",
    { x: X0, y: 1.7 + vh + 0.15, w: vw, h: 0.6, fontSize: 13, color: K.muted });
  const mx = 7.75, mw = 4.7;
  const rows = [
    ["580 m", "vehicle → RSU, PC5, LOS", "Five times the 111 m required. A bus in the way costs ~9 dB and still closes.", K.blue],
    ["115 m", "cross street → RSU, NLOS", "So the RSU sits in the middle of the junction, seeing all four approaches.", K.amber],
    ["170 m", "vehicle → n78 small cell, NLOS", "Uplink is the weak side: one small cell every three junctions, with LOS along Balmes.", K.green],
    ["120 Mbit/s", "4 cameras × 3 junctions", "About the whole uplink of a 100 MHz DDDSU carrier: video is analysed at the junction.", K.amber],
  ];
  rows.forEach((r, i) => {
    const y = 1.7 + i * 1.15;
    T(s, r[0], { x: mx, y, w: 2.0, h: 0.45, fontSize: 24, bold: true, color: r[3], valign: "bottom" });
    T(s, r[1], { x: mx + 2.0, y: y + 0.12, w: mw - 2.0, h: 0.3, fontSize: 11, color: K.muted, align: "right" });
    T(s, r[2], { x: mx, y: y + 0.5, w: mw, h: 0.5, fontSize: 13 });
    if (i < rows.length - 1) hline(s, mx, y + 1.06, mw);
  });
  foot(s, "link_budget.py · [23] TR 38.901 · [42] TR 37.885 (V2V) · [43] attenuated Shannon 0.6·log2(1+SNR) · powers, gains and heights are our assumptions");
  s.addNotes("Click to play (26 s): a vehicle drives away from the RSU and the received power drops to the requirement line. We computed the budget for every radio link: path loss from TR 38.901 street canyon, noise floor plus noise figure, required SNR from the bit rate through the attenuated Shannon bound, and margins for interference and 90% edge reliability. Results: in line of sight every PC5 link closes far beyond the 111 m required, about 580 m to the RSU. Corners are the limit, about 115 m, which fixes where the RSU goes. On n78 the uplink is the weak direction, which sets the small cell spacing. And raw video is a capacity problem, not a range one, which is why only object lists leave the junction. About 1.5 minutes.");
}

// ---------------------------------------------------------------- 10. Sidelink capacity (video right)
{
  const s = newSlide("CONTENT", "Radio");
  s.addText("One sidelink channel saturates before range runs out", { placeholder: "title" });
  const vw = 6.55, vx = X0 + W0 - vw;
  const vh = video(s, "SidelinkCongestion", vx, 1.7, vw, "Video: sidelink congestion");
  T(s, "One 400 B message: 30 PRB at QPSK (1 per slot) or 15 PRB at 16QAM (2 per slot) on a 20 MHz channel.",
    { x: vx, y: 1.7 + vh + 0.15, w: vw, h: 0.6, fontSize: 13, color: K.muted });
  const H = (t) => ({ text: t, options: { bold: true, fill: { color: K.head } } });
  const R = (t, bad) => ({ text: t, options: bad ? { bold: true, color: K.red } : {} });
  const rows = [
    [H("Within 300 m of the RSU"), H("Cars"), H("CBR, QPSK at 10 Hz"), H("DCC rate, 16QAM")],
    ["Free flow · 30% V2X", "91", "0.45", "10 Hz"],
    ["Peak · 30% V2X", "303", R("1.51", true), "8.6 Hz"],
    ["Jam · 30% V2X", "606", R("3.03", true), "4.3 Hz"],
    ["Jam · 100% V2X", "2,020", R("10.1", true), "1.3 Hz"],
  ];
  s.addTable(rows, {
    x: X0, y: 1.7, w: 4.6, colW: [1.85, 0.6, 1.0, 1.15], fontSize: 11, fontFace: "IBM Plex Sans", color: K.ink,
    rowH: 0.42, valign: "middle", border: { type: "solid", pt: 0.75, color: K.rule }, fill: { color: K.bg }, margin: [0, 0.06, 0, 0.06],
  });
  card(s, X0, 4.25, 4.6, 2.2, { fill: K.navy, line: K.navy, name: "Sidelink design" });
  T(s, "THEREFORE", { x: X0 + 0.25, y: 4.42, w: 4.1, h: 0.24, fontSize: 12, color: K.gold });
  T(s, [
    { text: "Congestion control (DCC) is mandatory, ", options: { bold: true } },
    { text: "holding the channel busy ratio at 0.65 [44].", options: { breakLine: true } },
    { text: "16QAM near the junction ", options: { bold: true } },
    { text: "doubles capacity; QPSK cannot carry even 1 Hz in a full jam.", options: { breakLine: true } },
    { text: "Collective perception: ", options: { bold: true } },
    { text: "one CPM reports many objects." },
  ], { x: X0 + 0.25, y: 4.75, w: 4.1, h: 1.6, fontSize: 12.5, color: K.light, paraSpaceAfter: 5 });
  foot(s, "sidelink_load.py; CBR = channel busy ratio, >1 means collisions · [2] TS 22.185 (10 Hz max) · [44] ETSI TS 103 574");
  s.addNotes("Click to play (23 s). In the Eixample grid a 300 m circle around the RSU holds about 2,000 cars in a full jam. One 400 B message takes 30 resource blocks at QPSK, so one message per slot. Already at peak hour with 30% of cars equipped the channel busy ratio is 1.5 at 10 Hz: congestion control kicks in. With everyone equipped in a jam, QPSK cannot carry even the 1 Hz minimum. So the design uses 16QAM near the junction, which fits two messages per slot and still closes over hundreds of metres, plus collective perception so not every car has to shout at 10 Hz. About 1.5 minutes.");
}

// ---------------------------------------------------------------- 11. Bus priority
// Slides 11-14 take every number from economics.json (written by extract_economics.py from the NPV model).
pres.addSection({ title: "Economics" });
{
  const s = newSlide("CONTENT", "Economics");
  s.addText("Loop detectors already give buses most of the gain", { placeholder: "title" });
  const iw = 6.55, ih = iw * 740 / 1380;
  s.addImage({ path: A("bus_priority_delay.png"), x: X0, y: 1.7, w: iw, h: ih, altText: "Histogram of signal delay per bus trip: today (detector at Diagonal), loop priority, V2X priority" });
  T(s, "Southbound bus through 11 signals, 20,000 simulated trips: 90 s cycle, 50 s green, 20 km/h, four stops, up to 10 s extension or early green.",
    { x: X0, y: 1.7 + ih + 0.15, w: iw, h: 0.6, fontSize: 13, color: K.muted });
  const mx = 7.75, b = E.bus_sim;
  const rows = [
    [`${f1(b.today.mean_s)} s`, "today", "detector at Diagonal only; mean signal delay per trip", K.muted],
    [`${f1(b.loop.mean_s)} s`, `loop detector priority · −${b.loop.reduction_pct}%`, "possible today, without 5G", K.amber],
    [`${f1(b.v2x.mean_s)} s`, `V2X priority · −${b.v2x.reduction_pct}%`, "earlier request, every approach", K.green],
  ];
  rows.forEach((r, i) => {
    const y = 1.7 + i * 1.0;
    T(s, r[0], { x: mx, y, w: 1.8, h: 0.5, fontSize: 28, bold: true, color: r[3], valign: "bottom" });
    T(s, r[1], { x: mx + 1.95, y: y + 0.05, w: 2.75, h: 0.26, fontSize: 13, bold: true });
    T(s, r[2], { x: mx + 1.95, y: y + 0.32, w: 2.75, h: 0.5, fontSize: 13, color: K.muted });
    if (i < rows.length - 1) hline(s, mx, y + 0.86, 4.7);
  });
  card(s, mx, 4.85, 4.7, 1.55, { fill: K.navy, line: K.navy, name: "Bus credit" });
  T(s, [
    { text: "So loop priority is the benchmark 5G has to beat: ", options: { bold: true } },
    { text: `it captures ${f1(E.bus_saving_loop_s)} of the ${f1(E.bus_saving_v2x_s)} s for about ${keur(E.loop_capex)}. V2X adds schedule-aware priority, no road cutting and ambulances.` },
  ], { x: mx + 0.25, y: 4.97, w: 4.2, h: 1.3, fontSize: 13, color: K.light, valign: "middle" });
  foot(s, "bus_priority_sim.py · signal delay only, no queues · results/bus_priority.md");
  s.addNotes(`Before the money: we simulated a bus through the 11 signals. Today, with a bus detector only at Diagonal, it loses about ${f0(b.today.mean_s)} s per trip at red lights. Priority triggered by loop detectors at every junction, which the city could install without 5G, cuts that by ${b.loop.reduction_pct}%. V2X reaches ${b.v2x.reduction_pct}%, about 5 s more per trip, thanks to its earlier warning. So the business case compares against business as usual, as EU guidance asks, and also prices loop-based priority as the alternative that 5G has to beat. About 1 minute.`);
}

// ---------------------------------------------------------------- 12. Costs
{
  const s = newSlide("CONTENT", "Economics");
  s.addText(`${meur(E.capex)} to equip the 11 junctions`, { placeholder: "title" });
  const labels = ["Corridor MEC node + software", "Controller integration", "Small cells (4, counted in full)", "RSUs (hardware + install)", "Junction edge boxes", "Cameras / radar (half the junctions)", "OBUs (60 buses, 20 emergency)"];
  const vals = [140, 106, 100, 88, 88, 55, 48];
  s.addChart(pres.charts.BAR, [{ name: "CAPEX (k€)", labels: labels.slice().reverse(), values: vals.slice().reverse() }], {
    x: X0, y: 1.6, w: 7.1, h: 4.9, barDir: "bar", chartColors: [K.blue],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0\" k€\"", dataLabelColor: K.ink, dataLabelFontSize: 12, dataLabelFontFace: "+mn-lt",
    catAxisLabelColor: K.ink, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", catAxisLineShow: false,
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, valAxisMaxVal: 170,
    showLegend: false, barGapWidthPct: 45,
    showTitle: true, title: "CAPEX by block, thousand euro", titleFontSize: 13, titleColor: K.muted, titleFontFace: "+mn-lt",
  });
  const mx = 8.4;
  const rows = [
    [keur(E.capex_per_junction), "per junction", "CAPEX, social cost view: every cost counted, whoever pays it", K.blue],
    [keur(E.opex), "per year", "OPEX: V2X slice and edge hosting, maintenance, PKI, connectivity", K.blue],
    [meur(E.renewal), "in year 6", `to renew RSUs, edge boxes and OBUs (5–7 year life); ${meur(E.residual)} residual value credited in year 10`, K.amber],
  ];
  rows.forEach((r, i) => {
    const y = 1.75 + i * 1.35;
    T(s, r[0], { x: mx, y, w: 4.05, h: 0.5, fontSize: 28, bold: true, color: r[3], valign: "bottom" });
    T(s, r[1], { x: mx, y: y + 0.54, w: 4.05, h: 0.25, fontSize: 10, color: K.muted });
    T(s, r[2], { x: mx, y: y + 0.8, w: 4.05, h: 0.45, fontSize: 13 });
  });
  foot(s, `Only the RSU price has a public source (USDOT, 3–5 k USD per unit [26]); every other unit cost is our assumption · ${E.model_file}`);
  s.addNotes(`Costs are counted in full, including the operator's share of the small cells, because the benefits we count are those of all travellers. About ${keurWords(E.capex)} of CAPEX, ${keurWords(E.capex_per_junction)} per junction; the biggest items are the corridor MEC and the controller integration. Plus about ${keurWords(E.opex)} a year of OPEX and a renewal of the electronics in year 6; following EU appraisal guidance, the residual value of the assets at year 10, about ${keurWords(E.residual)}, is credited back. Only the RSU price is sourced; the rest are our assumptions, to be replaced with supplier quotes. About 1 minute.`);
}

// ---------------------------------------------------------------- 13. NPV
{
  const s = newSlide("CONTENT", "Economics");
  const be = pct1(E.breakeven);
  s.addText(`5G beats loop priority once car delay falls ${be}`, { placeholder: "title" });
  const cats = E.scenarios.map((n, i) => `${n} · ${Math.round(E.delay_saving[i] * 100)}%`);
  s.addChart(pres.charts.BAR, [
    { name: "5G design", labels: cats, values: E.npv.map((v) => +(v / 1e6).toFixed(2)) },
    { name: "Loop-based priority (no 5G)", labels: cats, values: cats.map(() => +(E.loop_npv / 1e6).toFixed(2)) },
  ], {
    x: X0, y: 1.6, w: 5.6, h: 4.3, barDir: "col", chartColors: [K.blue, K.amber],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelColor: K.ink, dataLabelFontSize: 12, dataLabelFontFace: "+mn-lt", dataLabelFontBold: true,
    catAxisLabelColor: K.ink, catAxisLabelFontSize: 13, catAxisLabelFontFace: "+mn-lt",
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, valAxisMinVal: 0, valAxisMaxVal: Math.ceil(Math.max(...E.npv) / 1e6 * 1.15),
    showLegend: true, legendPos: "b", legendFontSize: 12, legendFontFace: "+mn-lt", legendColor: K.ink, barGapWidthPct: 50,
    showTitle: true, title: `10-year NPV against business as usual, M€ (${Math.round(E.discount_rate * 100)}%)`, titleFontSize: 13, titleColor: K.muted, titleFontFace: "+mn-lt",
  });
  T(s, "Scenarios differ only in the car delay saving: 5% = the EC's 5G share, 10% = EC traffic-data effect [1], 25% = Surtrac, Pittsburgh [4].",
    { x: X0, y: 6.0, w: 5.6, h: 0.65, fontSize: 12, color: K.muted });
  const H = (t) => ({ text: t, options: { bold: true, fill: { color: K.head } } });
  const B = (t) => ({ text: t, options: { bold: true } });
  const rows = [
    [H("5G design"), ...E.scenarios.map(H)],
    [B("5G minus loops"), ...E.delta_vs_loop.map((d) => ({ text: smeur(d), options: { bold: true, color: d < 0 ? K.red : K.green } }))],
    [B("Benefit-cost ratio"), ...E.bcr.map((v) => v.toFixed(1))],
    [B("IRR"), ...E.irr.map((v) => `${Math.round(v * 100)}%`)],
    [B("Payback"), ...E.payback.map((v) => `year ${v}`)],
  ];
  s.addTable(rows, {
    x: 6.95, y: 1.75, w: 5.5, colW: [1.9, 1.2, 1.2, 1.2], fontSize: 13, fontFace: "IBM Plex Sans", color: K.ink,
    rowH: 0.42, valign: "middle", align: "left", border: { type: "solid", pt: 0.75, color: K.rule }, fill: { color: K.bg }, margin: [0, 0.08, 0, 0.08],
  });
  const bb = E.base_benefits, bi = 1;
  card(s, 6.95, 4.15, 5.5, 2.25, { fill: K.navy, line: K.navy, name: "NPV reading" });
  T(s, "READING IT", { x: 7.2, y: 4.32, w: 5.0, h: 0.24, fontSize: 12, color: K.gold });
  T(s, [
    { text: `Break-even at ${be} less car delay: `, options: { bold: true } },
    { text: "just above the EC's 5% share for 5G, below the 10% base and the 25.8% measured in Pittsburgh.", options: { breakLine: true } },
    { text: `Base benefits ${keur(E.benefits[bi])}/yr: ${keur(bb.bus)} bus time (${E.passengers_per_bus} per bus; TMB network mean 14.1, line 7 ≈19), ${keur(bb.car)} car time, ${keur(bb.fuel + bb.co2)} fuel and CO₂.` },
  ], { x: 7.2, y: 4.65, w: 5.0, h: 1.65, fontSize: 13, color: K.light, paraSpaceAfter: 6 });
  foot(s, `${E.model_file} · residual value credited · CO₂ at ${E.co2_price} €/t · loop option ${keur(E.loop_capex)} [47] · at 3%: ${E.npv_3pct.map((v) => (v / 1e6).toFixed(1)).join(" / ")} M€ [28]`);
  const [lo, ba, hi] = E.npv.map(mWords);
  s.addNotes(`The business case. Following EU appraisal guidance we compare against business as usual: today Balmes has a bus detector only at Diagonal. Against that, the 5G design has a 10-year NPV of ${lo}, ${ba} and ${hi} million euro in the three scenarios, pays back in year ${E.payback[1]} in the base case and has a benefit-cost ratio of ${E.bcr[0].toFixed(1)} to ${E.bcr[2].toFixed(1)}. The biggest item is bus passengers' time, with ${E.passengers_per_bus} passengers per bus. Source if asked: TMB 2025 network mean 14.1 on board; line 7 about 19 (6.4 M validations / 0.93 M veh-km, 1.32 times the network rate); ${E.passengers_per_bus} used for central Balmes, sensitivity 14.1 to 30. But loops could deliver most of the bus gain without 5G, for a fifth of the cost, with an NPV of ${mWords(E.loop_npv)} million. So the real question is 5G versus loops: 5G is ${mWords(E.delta_vs_loop[1])} million better in the base case and ${mWords(E.delta_vs_loop[2])} million in the high one, and ${mWords(-E.delta_vs_loop[0])} million worse in the low one. The break-even is a ${be} cut in car delay, which the literature values support. About 1.5 minutes.`);
}

// ---------------------------------------------------------------- 14. Conclusions (dark)
pres.addSection({ title: "Close" });
{
  const s = newSlide("DARK", "Close");
  T(s, "CONCLUSIONS AND NEXT STEPS", { x: X0, y: 0.89, w: 11.5, h: 0.3, fontSize: 14, color: K.gold });
  T(s, "Modest radio, real coordination, and a case that pays back", { x: X0, y: 1.3, w: 11.2, h: 1.5, fontSize: 36, bold: true, color: K.light, valign: "middle" });
  const npvRange = `€${(Math.min(...E.npv) / 1e6).toFixed(1)}–${(Math.max(...E.npv) / 1e6).toFixed(1)} M`;
  const items = [
    ["Protocols: ", "one ETSI C-ITS message set over PC5 at the junction and over a SST 4 slice to the corridor MEC."],
    ["Radio: ", "every link closes in line of sight; corners set RSU placement, and DCC + 16QAM + CPM keep the sidelink usable."],
    ["Economics: ", `${meur(E.capex)} CAPEX; NPV ${npvRange} against business as usual, ${smeur(E.delta_vs_loop[1])} over loop priority in the base case.`],
    ["Next steps: ", "TMB data and supplier quotes for the assumed inputs, 5.9 GHz national assignment, n78 operator; start with 5 junctions, Diputació to Mallorca."],
  ];
  items.forEach((it, i) => {
    const x = X0 + (i % 2) * 5.95, y = 3.15 + Math.floor(i / 2) * 1.35, w = 5.55;
    hline(s, x, y, w, K.darkLine);
    T(s, [{ text: it[0], options: { bold: true } }, { text: it[1] }], { x, y: y + 0.15, w, h: 1.05, fontSize: 15, color: K.light });
  });
  T(s, "Questions?", { x: X0, y: 6.0, w: 4, h: 0.45, fontSize: 22, bold: true, color: K.gold });
  T(s, "Scripts, figures and animations: github.com/SantiBarrios2002/5gmcs-smart-traffic-lights", { x: X0, y: 6.6, w: 11.5, h: 0.3, fontSize: 12, color: "A9B3BF" });
  s.addNotes(`To close. The requirements are modest, so the work is in coordination: one message set over two transports, a slice, and an edge. The radio closes, with the RSU placement and sidelink congestion control as the real design constraints. The money works: an NPV of ${mWords(Math.min(...E.npv))} to ${mWords(Math.max(...E.npv))} million euro against business as usual, and ${mWords(E.delta_vs_loop[1])} million more than loop-based priority in the base case, with a break-even at ${pct1(E.breakeven)} less car delay. Deployment would start with the five junctions where DGT 3.0 already integrated the controllers. Open points: TMB data for passengers per bus, supplier quotes, the 5.9 GHz national assignment and the n78 operator. Thank you; questions. About 1 minute.`);
}

// ---------------------------------------------------------------- 15. References (backup)
{
  const s = newSlide("CONTENT", "Close");
  s.addText("References", { placeholder: "title" });
  const refs = [
    "[1] European Commission, 5G socio-economic study, 2017",
    "[2] 3GPP TS 22.185, Service requirements for V2X services",
    "[4] USDOT ITS JPO, Surtrac adaptive signals, Pittsburgh",
    "[5] SEAT / DGT connected traffic lights pilot, 2019",
    "[7] Ajuntament de Barcelona, DGT 3.0, 2021",
    "[11] Open Data BCN, traffic counts 2025",
    "[13] TMB GTFS static feed, 2026–2027",
    "[16] ETSI EN 302 637-2, CAM",
    "[17] ETSI TS 103 301, SPATEM, MAPEM, SREM, SSEM",
    "[20] ETSI White Paper 28, MEC in 5G networks",
    "[23] 3GPP TR 38.901, channel model",
    "[24] 3GPP TS 23.287, 5GS architecture for V2X",
    "[26] USDOT ITS JPO, CV infrastructure cost estimates",
    "[28] EC / JASPERS, Economic Appraisal Vademecum 2021–2027",
    "[31]–[34] ETSI GeoNetworking, BTP, LTE-V2X access, security",
    "[35] ETSI TS 102 941, trust and privacy management",
    "[36] ETSI EN 302 637-3, DENM",
    "[37] ETSI TS 103 324, Collective Perception",
    "[38] ETSI TS 103 300-3, VRU awareness (VAM)",
    "[39] C-Roads, C-ITS IP-based interface profile",
    "[40] UNE 135401-4/-5, traffic controller protocols",
    "[41] CEN EN 16157, DATEX II",
    "[42] 3GPP TR 37.885, V2X evaluation methodology",
    "[43] Mogensen et al., LTE capacity vs Shannon, VTC 2007",
    "[44] ETSI TS 103 574, C-V2X PC5 congestion control",
    "[45] IEEE 1588-2019, Precision Time Protocol",
    "[47] USDOT ITS JPO, roadside signal priority costs",
  ];
  const half = Math.ceil(refs.length / 2);
  [refs.slice(0, half), refs.slice(half)].forEach((col, c) => {
    T(s, col.map((r, i) => ({ text: r, options: { breakLine: i < col.length - 1 } })),
      { x: X0 + c * 5.9, y: 1.6, w: 5.6, h: 4.9, fontSize: 12, color: K.ink, paraSpaceAfter: 3.5 });
  });
  foot(s, "Numbering follows the report (Report_5GMCS_Team1_v6); full list with links there");
  s.addNotes("Backup: references as numbered in the report.");
}

(async () => {
  const out = path.join(__dirname, "deck_raw.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out, n, "slides");
})();
