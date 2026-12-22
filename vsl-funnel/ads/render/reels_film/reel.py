"""Film-style vertical reels from real talking-head footage. python3 reel.py NAME WORK OUT.mp4 [--still t,t,...] [--from f --to f]
Layers: his real room (or street) > marker drawings > him > captions. Locked camera. The room only darkens when the story does. Voice and room tone only."""
import json, os, re, subprocess as sp, sys, wave
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import stories
cv2.setNumThreads(1); W, H, F = 1080, 1920, 24000 / 1001; HERE = os.path.dirname(os.path.abspath(__file__)); FONT = HERE + '/../../remotion/public/fonts/Inter-700.ttf'
name, WK, OUT = sys.argv[1:4]; arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
ST = stories.build(name); clamp = lambda x: min(1., max(0., x)); soft = lambda x: x * x * (3 - 2 * x); CEN = {'fucking': 'f*cking', 'fuck': 'f*ck', 'shitty': 'sh*tty', 'shit': 'sh*t', 'ass': 'a*s'}
D0 = np.array([15, 12, 11], np.float32) / 255
C = ST['clips']; n0 = 0
for c in C: c['n'] = round((c['b'] - c['a']) * F); c['f0'] = n0; n0 += c['n']
N = n0 + ST.get('tail', 0); at = lambda i, t: C[i]['f0'] / F + (t - C[i]['a'])
class Item:
    def __init__(s, it):
        m = META[it['ink']]; s.it = it; k = it.get('k', 1.); s.w, s.h = round(m['w'] * k), round(m['h'] * k); im = np.asarray(Image.open(f"{WK}/ink/{it['ink']}.webp").convert('RGBA'), np.float32) / 255; o = np.asarray(Image.open(f"{WK}/ink/{it['ink']}_o.png"), np.float32) / 255
        a = im[..., 3:]; rz = lambda x: cv2.resize(x, (s.w, s.h), interpolation=cv2.INTER_AREA); al = rz(a[..., 0]); col = rz(im[..., :3] * a) / np.maximum(al, 1e-3)[..., None]; s.o = rz(o); s.a = al; s.light = col[..., ::-1]
        lum = col.min(-1, keepdims=True); d = np.where(lum > .8, np.array([.10, .105, .12]), np.where(col[..., :1] > .85, np.where(col[..., 1:2] > .7, col, col * [.86, .62, .6]), np.array([.07, .60, .30]))); s.dark = d.astype(np.float32)[..., ::-1]; s.seed = {}
        s.x, s.y = it['x'] - s.w / 2, it['y'] - s.h / 2
    def warp(s, k):
        if k not in s.seed:
            r = np.random.default_rng(k * 7 + s.w); f = lambda: cv2.resize(r.uniform(-1, 1, (max(2, s.h // 60), max(2, s.w // 60))).astype(np.float32), (s.w, s.h), interpolation=cv2.INTER_CUBIC) * 1.3
            gx, gy = np.meshgrid(np.arange(s.w, dtype=np.float32), np.arange(s.h, dtype=np.float32)); mx, my = gx + f(), gy + f(); s.seed[k] = [cv2.remap(q, mx, my, cv2.INTER_LINEAR) for q in (s.a, s.o, s.light, s.dark)]
        return s.seed[k]
    def draw(s, can, t, lit, mask):
        it = s.it; p = clamp((t - it['on'][0]) / max(.01, it['on'][1] - it['on'][0])); p = 1 - (1 - p) ** 1.35; off = it.get('off'); e = soft(clamp((t - off[0]) / max(.01, off[1] - off[0]))) if off else 0
        if p <= 0 or e >= 1: return
        a, o, L, K = s.warp(int(t * 5) % 4); al = a * np.clip((p * 1.02 - o) / .012 + .5, 0, 1) * (np.clip((o - e) / .012 + .5, 0, 1) if e > 0 else 1); dx, dy, sc, op = it['mv'](t) if 'mv' in it else (0, 0, 1, 1)
        x, y, w, h = s.x + dx, s.y + dy, s.w, s.h; col = L * lit + K * (1 - lit)
        if sc != 1: w2, h2 = max(2, round(w * sc)), max(2, round(h * sc)); al, col = cv2.resize(al, (w2, h2), interpolation=cv2.INTER_AREA), cv2.resize(col, (w2, h2), interpolation=cv2.INTER_AREA); x += (w - w2) / 2; y += (h - h2) / 2; w, h = w2, h2
        x, y = round(x), round(y); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0: return
        al = al[y0 - y:y1 - y, x0 - x:x1 - x, None] * op; col = col[y0 - y:y1 - y, x0 - x:x1 - x]; m = 1 - mask[y0:y1, x0:x1] if not it.get('front') else 1
        if lit > .3: sh = cv2.GaussianBlur(al[..., 0], (0, 0), 7)[..., None] * .55 * lit * m; can[y0:y1, x0:x1] *= 1 - sh
        k = al * m; can[y0:y1, x0:x1] = can[y0:y1, x0:x1] * (1 - k) + col * k
META = json.load(open(WK + '/ink/ink.json')); ITEMS = [Item(i) for i in ST['items'](at)]; dark = ST['dark'](at)
grade = lambda b: (lambda l: (lambda g: g * g * .30 + g * .045)((b * .4 + l * .6) * np.array([1., .97, .94], np.float32)))(b @ np.array([.11, .59, .3], np.float32)[:, None])
for c in C:
    if ST['kind'] == 'street': r = json.load(open(f"{WK}/{name}/{c['d']}/face.json")); x = np.array([q['x'] if q else np.nan for q in r]); i = np.arange(len(x)); ok = ~np.isnan(x); x = np.interp(i, i[ok], x[ok]); p = np.pad(x, 30, 'edge'); g = np.exp(-(np.arange(-30, 31) / 14.) ** 2 / 2); c['fx'] = np.convolve(p, g / g.sum(), 'valid')
def base(c, j, t):
    d = f"{WK}/{name}/{c['d']}"; j = min(j + round((c['a'] - c.get('d0', c['a'])) * F), len([1 for _ in ()]) or 10 ** 6)
    for q in range(4):
        im, a = cv2.imread(f'{d}/rgb_{j - q:04d}.jpg'), cv2.imread(f'{d}/a_{j - q:04d}.png', 0)
        if im is not None and a is not None: break
    z = c.get('z', 1.); im = im.astype(np.float32) / 255; a = a.astype(np.float32) / 255; lit = dark(t)
    if ST['kind'] == 'wall':
        top = H - 1500; can = np.zeros((H, W, 3), np.float32); can[top:] = im; e = cv2.GaussianBlur(im[:24].mean(0, keepdims=True), (0, 0), 150, borderType=cv2.BORDER_REPLICATE); can[:top] = e; can[:top] += GR[:top, :, None]; r = soft_np(np.linspace(0, 1, 200))[:, None, None]; q = 1 - (1 - r) * (1 - np.clip(a[:200, :, None] * 2, 0, 1)); can[top:top + 200] = e * (1 - q) + can[top:top + 200] * q; m = np.zeros((H, W), np.float32); m[top:] = a
        if z != 1: M = np.float32([[z, 0, (1 - z) * c.get('cx', 590)], [0, z, (1 - z) * c.get('cy', 1120)]]); can = cv2.warpAffine(can, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); m = cv2.warpAffine(m, M, (W, H))
        m3 = m[..., None]; bg = can
        if lit > .001: bg = can * (1 - lit) + grade(can) * lit
        return bg, can * (1 - .1 * lit), m3, lit
    s = .9 * z; w = W / s; x0 = min(max(0, c['fx'][min(j, len(c['fx']) - 1)] * 1920 - w / 2), 1920 - w); h = 1080 * s; y0 = H - h; M = np.float32([[s, 0, -x0 * s], [0, s, y0]]); fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); m = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_CONSTANT)
    yy = np.arange(H, dtype=np.float32); k = soft_np(np.clip((yy - y0 + 10) / 430, 0, 1))[:, None, None]; sm = cv2.resize(cv2.GaussianBlur(cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 1.6), (W, H), interpolation=cv2.INTER_LINEAR); bg = grade(sm) * 1.25 * k + D0 * (1 - k); m *= np.clip((yy - y0) / 14, 0, 1)[:, None]
    return bg, fr, m[..., None], 1.
soft_np = lambda x: x * x * (3 - 2 * x); GR = np.random.default_rng(3).normal(0, .006, (H, W)).astype(np.float32); FT = ImageFont.truetype(FONT, 60)
# ---- captions: two to four words at a time, like Instagram's own
def words():
    o = []
    for i, c in enumerate(C):
        for a, b, w in json.load(open(f"{WK}/a/w_{c.get('w', name)}.json")):
            m = (a + min(b, a + .6)) / 2
            if c['a'] - .05 <= m <= c['b']: o.append([at(i, a), at(i, b), w, i])
    for a, b in ST.get('fix', []):
        a, b = a.split(), b.split(); k = 0
        while k <= len(o) - len(a):
            if [re.sub(r"[^\w$']", '', q[2]).lower() for q in o[k:k + len(a)]] == [q.lower() for q in a]: t0, t1, ci = o[k][0], o[k + len(a) - 1][1], o[k][3]; o[k:k + len(a)] = [[t0 + (t1 - t0) * u / len(b), t0 + (t1 - t0) * (u + 1) / len(b), w, ci] for u, w in enumerate(b)]; k += len(b)
            else: k += 1
    g = []
    for q in o:
        txt = ' '.join(x[2] for x in g[-1]) if g else ''
        if g and g[-1][0][3] == q[3] and len(g[-1]) < 4 and len(txt) + len(q[2]) < 20 and q[0] - g[-1][-1][1] < .5 and not re.search(r'[.,?!]$', g[-1][-1][2]): g[-1].append(q)
        else: g.append([q])
    out = []
    for k, q in enumerate(g):
        s = ' '.join(CEN.get(re.sub(r'\W', '', x[2]).lower(), x[2]) for x in q).rstrip('.,'); nx = g[k + 1][0][0] if k + 1 < len(g) else 1e9; out.append([0 if q[0][0] < .3 else q[0][0] - .04, min(q[-1][1] + .45, nx - .04), s])
    return out
def capimg(s):
    im = Image.new('L', (W, 150)); d = ImageDraw.Draw(im); d.text((W / 2, 75), s, font=FT, fill=255, anchor='mm'); a = np.asarray(im, np.float32) / 255; sh = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255; return a[..., None], np.clip(sh * 1.5, 0, .7)[..., None]
CAP = [(a, b, *capimg(s), s) for a, b, s in words()]; CY = ST.get('capy', 1420)
def frame(f):
    t = f / F; i = max(k for k, c in enumerate(C) if c['f0'] <= f); c = C[i]; bg, fg, m, lit = base(c, min(f - c['f0'], c['n'] - 1), t); bg = bg.copy()
    for it in ITEMS: it.draw(bg, t, lit, m)
    can = bg * (1 - m) + fg * m
    for it in ITEMS:
        if it.it.get('front'): it.draw(can, t, lit, m * 0)
    for a, b, x, sh, s in CAP:
        if a <= t < b: y = CY - 75; r = can[y:y + 150]; r *= 1 - sh; can[y:y + 150] = r * (1 - x) + x; break
    return (np.clip(can, 0, 1) * 255 + .5).astype(np.uint8)
def voice(path):
    from scipy.signal import butter, sosfilt
    SR = 48000; w = wave.open(f"{WK}/a/{ST['src']}_48.wav"); hp = butter(2, 80, 'high', fs=SR, output='sos'); o = np.zeros(int(N / F * SR) + SR); X = int(.02 * SR)
    def get(a, n): w.setpos(max(0, int(a * SR))); return sosfilt(hp, np.frombuffer(w.readframes(n), '<i2').astype(float) / 32768)
    for i, c in enumerate(C):
        s0 = int(c['f0'] / F * SR); n = int(c['n'] / F * SR) + X; last = i == len(C) - 1
        if last: n += int(ST.get('tail', 0) / F * SR)
        x = get(c['a'] - .1, n + int(.1 * SR))[int(.1 * SR):]; e = np.ones(len(x)); e[:X] = np.sin(np.linspace(0, np.pi / 2, X)); e[-X:] = np.cos(np.linspace(0, np.pi / 2, X)); o[s0:s0 + len(x)] += x * e
    o = o[:int(N / F * SR)]; o *= .8 / np.abs(o).max(); q = wave.open(path, 'wb'); q.setnchannels(1); q.setsampwidth(2); q.setframerate(SR); q.writeframes((o * 32767).astype('<i2').tobytes()); q.close()
if '--still' in sys.argv:
    ts = [float(x) for x in arg('--still').split(',')]; ims = [cv2.resize(frame(min(N - 1, round(t * F))), (360, 640), interpolation=cv2.INTER_AREA) for t in ts]; rows = [np.hstack(ims[k:k + 8] + [np.zeros_like(ims[0])] * (8 - len(ims[k:k + 8]))) for k in range(0, len(ims), 8)]; cv2.imwrite(OUT, np.vstack(rows)); print('len', round(N / F, 2), [round(c['f0'] / F, 2) for c in C]); print(' | '.join(f'{c[0]:.1f} {c[4]}' for c in CAP))
elif '--from' in sys.argv:
    a, b = int(arg('--from')), min(N, int(arg('--to'))); p = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-framerate', '24000/1001', '-i', '-', '-vf', 'noise=alls=2:allf=t+u,scale=out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-threads', '1', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', OUT], stdin=sp.PIPE)
    for f in range(a, b): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait()
else:
    K = 4; q = -(-N // K); T = f'{WK}/_{name}'; os.makedirs(T, exist_ok=True); ps = [sp.Popen([sys.executable, __file__, name, WK, f'{T}/{k}.mp4', '--from', str(k * q), '--to', str((k + 1) * q)]) for k in range(K)]
    assert not any(p.wait() for p in ps); voice(f'{T}/v.wav'); open(f'{T}/l.txt', 'w').write(''.join(f"file '{T}/{k}.mp4'\n" for k in range(K)))
    sp.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{T}/l.txt', '-i', f'{T}/v.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-ac', '2', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(name, N, 'frames', round(N / F, 1), 's')
