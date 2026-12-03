// Renders the title graphics (index.html) to transparent PNG frames for nissa/compose.py.
//   node nissa/gfx/render.js [--draft] [--bg IMAGE] [--out DIR] [T0 T1 | T T T ...with --stills]
// Only frames that actually contain graphics are written (f_%05d.png, frame = round(t * 30)).
const path = require("path");
const fs = require("fs");
const { chromium } = require("playwright");

const args = process.argv.slice(2);
const flag = n => args.includes(n);
const opt = n => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : null; };
const nums = args.filter((a, i) => /^[0-9.]+$/.test(a) && !["--out", "--bg", "--workers"].includes(args[i - 1])).map(Number);
const DRAFT = flag("--draft"), STILLS = flag("--stills"), FPS = 30, TOTAL = 152;
const ROOT = path.resolve(__dirname, "../..");
const OUT = opt("--out") || path.join(ROOT, "work/nissa", DRAFT ? "gfx_draft" : "gfx_full");
const WORKERS = Number(opt("--workers") || 3);
const trackFile = path.join(ROOT, "work/nissa/track.json");

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: DRAFT ? 0.5 : 1 });
  if (fs.existsSync(trackFile)) await ctx.addInitScript(`window.TRACK = ${fs.readFileSync(trackFile, "utf8")};`);
  const open = async () => {
    const p = await ctx.newPage();
    p.on("pageerror", e => { console.error("PAGE ERROR", e.message); process.exitCode = 1; });
    p.on("console", m => { if (m.type() === "error") console.error("console:", m.text()); });
    await p.goto("file://" + path.join(__dirname, "index.html"));
    await p.evaluate(() => window.ready);
    return p;
  };
  let frames;
  if (STILLS) frames = nums.map(t => Math.round(t * FPS));
  else {
    const [t0, t1] = nums.length >= 2 ? nums : [0, TOTAL];
    frames = [];
    for (let f = Math.round(t0 * FPS); f < Math.round(t1 * FPS); f++) frames.push(f);
    if (nums.length < 2) for (const f of fs.readdirSync(OUT)) if (/^f_\d+\.png$/.test(f)) fs.unlinkSync(path.join(OUT, f));
  }
  let done = 0, wrote = 0;
  const bg = opt("--bg");
  await Promise.all([...Array(Math.min(WORKERS, frames.length))].map(async (_, w) => {
    const page = await open();
    if (bg) await page.addStyleTag({ content: `body{background:#333 url("file://${path.resolve(bg)}") 0 0/1080px 1920px no-repeat !important}` });
    for (let i = w; i < frames.length; i += WORKERS) {
      const f = frames[i];
      const has = await page.evaluate(t => window.seek(t), f / FPS);
      const file = path.join(OUT, `f_${String(f).padStart(5, "0")}.png`);
      if (has || STILLS) {
        await page.screenshot({ path: file, omitBackground: !bg, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
        wrote++;
      } else if (fs.existsSync(file)) fs.unlinkSync(file);
      if (++done % 300 === 0) console.log(`  ${done}/${frames.length}`);
    }
  }));
  await browser.close();
  console.log(`graphics: ${wrote} frames written to ${OUT}`);
})();
