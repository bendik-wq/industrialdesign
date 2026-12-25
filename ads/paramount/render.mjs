// Renders the ad creatives and the stickman animation.
//   node render.mjs stills        -> out/<creative>/<frame>.png (1080x1350)
//   node render.mjs stills v3     -> out/v3/<creative>/<frame>.png (any src/creatives-vN.html)
//   node render.mjs stills cond1  -> out/cond1/... from src/creatives-cond1.html (condition series)
//   node render.mjs anim          -> out/animation/paramount-stickman.mp4 (1080x1920, 30 fps)
//   node render.mjs anim --preview -> a handful of preview PNGs only
// Photo slots come from slots.json ({ key: "assets/scraped/xxx.jpg" }), paths relative to this folder.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const { chromium } = createRequire(import.meta.url)(process.env.PW ?? 'playwright');
const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = join(HERE, 'out');
const mode = process.argv[2] || 'stills';
const preview = process.argv.includes('--preview');

const slotsFile = join(HERE, 'slots.json');
const slots = existsSync(slotsFile) ? JSON.parse(readFileSync(slotsFile, 'utf8')) : {};
for (const k of Object.keys(slots)) if (!k.includes(':')) slots[k] = pathToFileURL(resolve(HERE, slots[k])).href;

const browser = await chromium.launch();
const page = await browser.newPage({ deviceScaleFactor: 1, viewport: { width: 1200, height: 1500 } });
const revFile = join(HERE, 'reviews.json');
const reviews = existsSync(revFile) ? JSON.parse(readFileSync(revFile, 'utf8')) : null;
await page.addInitScript(([s, r]) => { window.SLOTS = s; window.REVIEWS = r; }, [slots, reviews]);

if (mode === 'stills') {
  const v = /^(v|cond|tpl|sul|call)\d+$/.test(process.argv[3] || '') ? process.argv[3] : '';
  await page.goto(pathToFileURL(join(HERE, 'src', v ? `creatives-${v}.html` : 'creatives.html')).href);
  await page.waitForSelector('body[data-ready="1"]');
  await page.evaluate(() => document.fonts.ready);
  const ids = await page.$$eval('section.frame', (els) => els.map((e) => e.id));
  for (const id of ids) {
    const group = id.replace(/-\d+$/, '');
    const dir = join(OUT, v, group);
    mkdirSync(dir, { recursive: true });
    const file = join(dir, `${id}.png`);
    await page.locator(`#${id}`).screenshot({ path: file });
    console.log('  ', file.replace(HERE + '/', ''));
  }
} else if (mode === 'anim') {
  await page.setViewportSize({ width: 1080, height: 1920 });
  await page.goto(pathToFileURL(join(HERE, 'src', 'anim.html')).href);
  await page.waitForSelector('body[data-ready="1"]');
  await page.evaluate(() => document.fonts.ready);
  const { duration, fps } = await page.evaluate(() => ({ duration: window.DURATION, fps: 30 }));
  const dir = join(OUT, 'animation');
  mkdirSync(dir, { recursive: true });
  if (preview) {
    const times = process.argv.filter((a) => /^\d+(\.\d+)?$/.test(a)).map(Number);
    for (const t of (times.length ? times : [1.5, 5, 9.5, 13.5, 17, 20, 22.5, 26, 30])) {
      await page.evaluate((t) => window.renderAt(t), t);
      await page.screenshot({ path: join(dir, `preview-${String(t).padStart(5, '0')}.png`) });
    }
    console.log('previews ->', dir);
  } else {
    const file = join(dir, 'paramount-stickman.mp4');
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', file], { stdio: ['pipe', 'inherit', 'inherit'] });
    const n = Math.round(duration * fps);
    for (let i = 0; i < n; i++) {
      await page.evaluate((t) => window.renderAt(t), i / fps);
      const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
      if (i % 150 === 0) console.log(`  frame ${i}/${n}`);
    }
    ff.stdin.end();
    await new Promise((r, j) => ff.on('close', (c) => (c === 0 ? r() : j(new Error('ffmpeg exit ' + c)))));
    console.log('  ', file.replace(HERE + '/', ''));
  }
}
await browser.close();
