// Check a web export in headless Chromium on WebGL2 and on WebGPU:
//
//   NODE_PATH=$(npm root -g) node tools/web_check.mjs out/web --press v --ticks 1200 --out out/web-check [--wait MS] [--settle N]
//
// For each renderer it serves the export, opens it offscreen (?offscreen: the
// container's Chromium loses the WebGPU device on the first frame shown on a
// canvas), waits for the game, starts it paused with seed 1, presses the
// keys given with --press on the second update, runs --ticks updates as fast
// as it can (timing them) and reads the last frame back from the GPU into
// <out>/<renderer>.png. It prints the load time, the time per update and
// any errors the page logged. --settle draws the first N updates and waits
// 100 ms after each, for a game that asks for its files (pick-preload) and
// starts once they are there.
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const opt = (name, def) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : def; };
const dir = args[0];
const press = (opt('--press', '') || '').split(',').filter(Boolean);
const ticks = Number(opt('--ticks', '600'));
const out = opt('--out', 'out/web-check');
const wait = Number(opt('--wait', '1500'));   // ms for meshes and images to arrive (a big model needs more)
const settle = Number(opt('--settle', '0'));   // updates drawn and waited for before the timed ones
const port = 8000 + Math.floor(Math.random() * 900);
mkdirSync(out, { recursive: true });

const server = spawn('python3', ['-m', 'http.server', String(port), '--directory', dir], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 800));
const browser = await chromium.launch({ args: ['--enable-unsafe-webgpu'] });

async function check(renderer) {
  const page = await browser.newPage({ viewport: { width: 960, height: 540 } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 300)); });
  page.on('pageerror', (e) => errors.push(String(e).slice(0, 300)));
  const t0 = Date.now();
  await page.goto(`http://localhost:${port}/index.html?renderer=${renderer}&res=game&mute&offscreen`);
  await page.waitForFunction(() => window.game?.hasState || window.game?.error, null, { timeout: 120000 });
  const load = (Date.now() - t0) / 1000;
  const got = await page.evaluate(async ({ press, ticks, wait, settle }) => {
    const g = window.game;
    g.paused = true;
    await g.start(1);
    const dt = 1 / (g.config['tick-rate'] || 60);
    let t = performance.now();
    for (let i = 0; i < ticks; i++) {
      // The keys go down on the second update and up on the third.
      if (i === 1) for (const k of press) { g.held[k] = true; g.pressed[k] = true; }
      if (i === 2) for (const k of press) { delete g.held[k]; g.released[k] = true; }
      await g.exclusive(() => g.update(dt));
      if (i < settle) {
        g.render();
        await new Promise((r) => setTimeout(r, 100));
        t = performance.now();
      }
    }
    const per = (performance.now() - t) / (ticks - settle);
    g.render();   // asks for the meshes and images it meets; they arrive during the wait
    await new Promise((r) => setTimeout(r, wait));
    const r0 = performance.now();
    g.render();
    const renderMs = performance.now() - r0;
    // A software GPU may still be busy with the frames before: ask again.
    let px;
    for (let tries = 0; !px && tries < 5; tries++) {
      g.renderer.capture();
      g.render();
      px = await g.renderer.takePixels().catch((e) => { if (tries === 4) throw e; });
    }
    return { backend: g.renderer.backend, error: g.error ?? null, per, renderMs, width: px?.width, height: px?.height,
             data: px ? Array.from(px.data) : null, scene: g.state?.scene ?? null };
  }, { press, ticks, wait, settle });
  if (got.data) {
    const url = await page.evaluate(({ width, height, data }) => {
      const c = document.createElement('canvas');
      c.width = width; c.height = height;
      c.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(data), width, height), 0, 0);
      return c.toDataURL('image/png');
    }, got);
    writeFileSync(`${out}/${renderer}.png`, Buffer.from(url.split(',')[1], 'base64'));
  }
  console.log(JSON.stringify({ renderer, backend: got.backend, load_s: load, ms_per_update: +got.per.toFixed(2),
                               render_ms: +got.renderMs.toFixed(1), error: got.error, errors }));
  await page.close();
}

try {
  for (const r of ['webgl', 'webgpu']) await check(r);
} finally {
  await browser.close();
  server.kill();
}
