// Render the map simulation to an MP4 for the slides (1920x1080, 30 fps, H.264).
// Needs Node, Playwright with Chromium, and ffmpeg.
//   node map_sim/render_video.js [speed=8] [out=map_sim/out/BalmesMapSim.mp4]
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");

const SPEED = +(process.argv[2] || 8);
const OUT = path.resolve(process.argv[3] || path.join(__dirname, "out", "BalmesMapSim.mp4"));
const FPS = 30, HOLD_START = 1.5, HOLD_END = 5;

(async () => {
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on("pageerror", (e) => { console.error(e); process.exit(1); });
  await page.goto("file://" + path.join(__dirname, "web", "index.html") + "?video=1");
  await page.evaluate(() => window.balmesSim.ready);
  const dur = await page.evaluate(() => window.balmesSim.duration());
  const times = [];
  for (let i = 0; i < HOLD_START * FPS; i++) times.push(0);
  for (let t = 0; t < dur; t += SPEED / FPS) times.push(t);
  for (let i = 0; i < HOLD_END * FPS; i++) times.push(dur);
  const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS),
    "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow",
    "-movflags", "+faststart", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  for (let i = 0; i < times.length; i++) {
    const b64 = await page.evaluate((t) => { window.balmesSim.renderAt(t);
      return document.getElementById("c").toDataURL("image/png").split(",")[1]; }, times[i]);
    if (!ff.stdin.write(Buffer.from(b64, "base64"))) await new Promise((r) => ff.stdin.once("drain", r));
    if (i % 300 === 0) process.stdout.write(`frame ${i}/${times.length}\n`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on("close", r));
  // cover frame for the deck: the end state, both trips finished
  await page.evaluate((t) => window.balmesSim.renderAt(t), dur);
  await page.locator("#c").screenshot({ path: OUT.replace(/\.mp4$/, "_cover.png") });
  await browser.close();
  console.log(`wrote ${OUT} (${(times.length / FPS).toFixed(1)} s at ${SPEED}x)`);
})();
