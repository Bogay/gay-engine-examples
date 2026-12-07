// Measure how evenly Reedloom's steps sound in a browser.
//
//   NODE_PATH=$(npm root -g) node tools/reedloom_timing.mjs out/web [--secs 10] [--bpm 120]
//
// Serves a web export of reedloom, saves a test song in its save slot (a kick
// on every sixteenth, no swing), opens the page in headless Chromium with
// sound on, clicks it (Web Audio starts after a gesture), presses space and
// listens for --secs seconds. Every AudioBufferSourceNode.start is logged
// with the audio clock and the page clock. A kick should sound every
// 60 / bpm / 4 seconds; the script prints how far each one lands from that
// grid, by the audio clock (when start was called, to the 128-frame render
// quantum), by `when` (the time the engine scheduled it for: what the listener
// hears) and by the page clock (when the engine started the sound).
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const opt = (name, def) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : def; };
const dir = args[0];
const secs = Number(opt('--secs', '10'));
const bpm = Number(opt('--bpm', '120'));
const query = opt('--query', '');   // e.g. offscreen: draw off the page (the container's slow compositor)
const port = 8000 + Math.floor(Math.random() * 900);

const row = (s) => s;
const song = {
  title: 'Timing', bpm, swing: 0, root: 'C', scale: 'minor', chain: 'A', 'song-mode': false,
  patterns: { A: [row('xxxxxxxxxxxxxxxx'), '', '', '', '', '', '', ''] },
};

const server = spawn('python3', ['-m', 'http.server', String(port), '--directory', dir], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 800));
const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
try {
  const page = await browser.newPage({ viewport: { width: 960, height: 540 } });
  await page.addInitScript(() => {
    window.__starts = [];
    const start = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (...a) {
      window.__starts.push({ page: performance.now() / 1000, audio: this.context.currentTime,
                             when: a[0] ?? 0, len: this.buffer?.duration ?? 0 });
      return start.apply(this, a);
    };
  });
  // Load once to learn the page's name for the game, save the test song in
  // its slot, and load again.
  await page.goto(`http://localhost:${port}/index.html`);
  await page.waitForFunction(() => window.game?.hasState || window.game?.error, null, { timeout: 120000 });
  await page.evaluate((song) => localStorage.setItem(`gay-engine:${window.game.name}:song`, JSON.stringify(song)), song);
  await page.goto(`http://localhost:${port}/index.html?${query}`);
  await page.waitForFunction(() => window.game?.hasState || window.game?.error, null, { timeout: 120000 });
  await page.focus('#screen');
  // An empty spot of the game (between the grid and the panel), wherever
  // the page put the canvas.
  const box = await page.locator('#screen').boundingBox();
  await page.mouse.click(box.x + box.width / 2, box.y + box.height * (352 / 540));
  await page.waitForTimeout(500);
  await page.evaluate(() => { window.__starts.length = 0; });
  const pressed = await page.evaluate(() => performance.now() / 1000);
  await page.keyboard.down('Space');
  await page.waitForTimeout(80);
  await page.keyboard.up('Space');
  const tick0 = await page.evaluate(() => window.game.tick);
  await page.waitForTimeout(secs * 1000);
  const ticks = (await page.evaluate(() => window.game.tick)) - tick0;
  const rate = await page.evaluate(() => window.game.config['tick-rate']);
  const starts = await page.evaluate(() => window.__starts);
  const playing = await page.evaluate(() => window.game?.state?.playing ?? null);
  const fps = await page.evaluate(() => new Promise((r) => {
    let n = 0; const t0 = performance.now();
    const f = () => { n++; if (performance.now() - t0 < 1000) requestAnimationFrame(f); else r(n); };
    requestAnimationFrame(f);
  }));
  // The test song plays only the kick (made in the app, so its length is whatever the
  // first sound's is).
  const kicks = starts.filter((s) => starts.length && Math.abs(s.len - starts[0].len) < 0.001);
  const step = 60 / bpm / 4;
  const report = (key) => {
    const gaps = kicks.slice(1).map((k, i) => (k[key] - kicks[i][key]) * 1000);
    const mean = gaps.reduce((a, b) => a + b, 0) / gaps.length;
    const sd = Math.sqrt(gaps.reduce((a, b) => a + (b - mean) ** 2, 0) / gaps.length);
    return {
      clock: key, kicks: kicks.length,
      // 1 is the tempo the song asks for; 0.5 plays it at half speed.
      tempo: +(step * 1000 / mean).toFixed(2),
      gap_ms: { want: +(step * 1000).toFixed(2), mean: +mean.toFixed(2), sd: +sd.toFixed(2),
                min: +Math.min(...gaps).toFixed(2), max: +Math.max(...gaps).toFixed(2) },
    };
  };
  const stats = await page.evaluate(() => JSON.stringify(window.game.stats));
  console.log(JSON.stringify({ query, bpm, secs, fps, tick_rate: rate, updates_per_s: +(ticks / secs).toFixed(1), sounds: starts.length, scheduled_ahead: starts.filter((s) => s.when > 0).length,
    first_kick_ms: kicks.length ? +((kicks[0].page - pressed) * 1000).toFixed(1) : null,
    second_kick_ms: kicks.length > 1 ? +((kicks[1].page - pressed) * 1000).toFixed(1) : null, stats: JSON.parse(stats) }));
  if (kicks.length > 2) {
    console.log(JSON.stringify(report('audio')));
    console.log(JSON.stringify(report('when')));
    console.log(JSON.stringify(report('page')));
  } else {
    console.log('no kicks heard: is sound on?', JSON.stringify(starts.slice(0, 5)));
  }
} finally {
  await browser.close();
  server.kill();
}
