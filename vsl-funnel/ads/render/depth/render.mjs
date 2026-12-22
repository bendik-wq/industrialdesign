// node render.mjs SCENE.js WORKDIR OUTDIR FROM TO [--scale 1] [--blur 6] [--step 1] : renders frames to PNG-quality JPEGs via headless Chromium
import http from 'http'; import fs from 'fs'; import path from 'path'; import {spawn} from 'child_process'; import {createRequire} from 'module';
const require = createRequire(import.meta.url), {chromium} = require('playwright');
const [scene, work, out, a, b, ...o] = process.argv.slice(2), opt = (k, d) => { const i = o.indexOf('--' + k); return i < 0 ? d : +o[i + 1]; };
const scale = opt('scale', 1), blur = opt('blur', 6), step = opt('step', 1), HERE = path.dirname(new URL(import.meta.url).pathname), V = o.includes('--vertical') || !!process.env.VERTICAL, W = (V ? 1080 : 1920) * scale, H = (V ? 1920 : 1080) * scale;
fs.mkdirSync(out, {recursive: true}); const mime = {js: 'text/javascript', html: 'text/html', webp: 'image/webp', jpg: 'image/jpeg', ttf: 'font/ttf'};
const FONT = path.join(HERE, '../../remotion/public/fonts/'), MOD = process.env.DEPTH_MODULES || HERE;
const srv = http.createServer((q, r) => {
  const u = new URL(q.url, 'http://x');
  if (u.pathname === '/out') { const f = `${out}/f_${u.searchParams.get('i').padStart(5, '0')}.jpg`; const p = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-i', '-', '-vf', 'vflip', '-frames:v', '1', '-q:v', '1', '-qmin', '1', '-pix_fmt', 'yuvj444p', f]); q.pipe(p.stdin); p.on('close', () => r.end('ok')); return; }
  const n = u.pathname, f = n.startsWith('/work/') ? path.join(work, n.slice(6)) : n.endsWith('.ttf') ? FONT + path.basename(n) : n.startsWith('/node_modules/') ? path.join(MOD, n) : path.join(HERE, n);
  fs.readFile(f, (e, d) => { if (e) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', mime[f.split('.').pop()] || 'application/octet-stream'); r.end(d); });
}).listen(0, async () => {
  const br = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox']}), pg = await br.newPage({viewport: {width: 1280, height: 720}});
  pg.on('console', m => m.type() === 'error' && !m.text().includes('404') && console.log('console:', m.text())); pg.on('pageerror', e => { console.log('pageerror:', e.message); process.exit(1); });
  await pg.goto(`http://127.0.0.1:${srv.address().port}/page.html?scene=${scene}&base=/work&scale=${scale}${o.includes('--draft') ? '&draft' : ''}${V ? '&v' : ''}`); await pg.waitForFunction('window.ready', null, {timeout: 120000});
  const t0 = Date.now(); let n = 0; const at = o.includes('--at') ? o[o.indexOf('--at') + 1].split(',').map(t => Math.round(t * 24000 / 1001)) : null, L = at || Array.from({length: Math.ceil((b - a) / step)}, (_, k) => +a + k * step);
  for (const i of L) { if (fs.existsSync(`${out}/f_${String(i).padStart(5, '0')}.jpg`) && o.includes('--resume')) continue; await pg.evaluate(([i, n]) => window.frame(i, n), [i, blur]); n++; }
  console.log(`${n} frames, ${((Date.now() - t0) / 1000 / Math.max(1, n)).toFixed(2)} s/frame`); await br.close(); srv.close();
});
