"""Film style for a whole long video: marker drawings in the real room, behind him, at every key idea. 4K, resumable, untouched stretches are copied losslessly.
    python3 film_long.py plan|still T,T,... OUT.jpg|render WORKER/WORKERS|join OUT.mp4
Work folder $LF needs: words.json [[start,end,word]...], keys.txt (keyframe times of $SRC), ink/ (ink_long.py). Scenes: scenes_*.py ($SCENES)."""
import importlib, json, os, re, subprocess as sp, sys
import cv2, numpy as np
from PIL import Image
cv2.setNumThreads(1); LF, SRC = os.environ['LF'], os.environ['SRC']; F = 24000 / 1001; W, H = 3840, 2160; FL = 'accurate_rnd+full_chroma_int+full_chroma_inp'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
WD = json.load(open(LF + '/words.json')); tok = lambda s: re.sub(r"[^a-z0-9$%']", '', s.lower()); TK = [tok(w[2]) for w in WD]
def find(ph, after=0., end=False, lim=90.):
    q = [tok(x) for x in ph.split()]; i0 = next(i for i, w in enumerate(WD) if w[0] >= after - .05)
    for i in range(i0, len(WD) - len(q) + 1):
        if WD[i][0] > after + lim: break
        if TK[i:i + len(q)] == q: return WD[i + len(q) - 1][1] if end else WD[i][0]
    raise SystemExit(f'not found: "{ph}" after {after:.1f}  ...{" ".join(w[2] for w in WD[i0:i0 + 40])}')
META = json.load(open(LF + '/ink/ink.json')); POS = dict(L=(335, 400), LT=(335, 235), LB=(335, 545), LX=(335, 720), R=(1560, 400), RT=(1560, 235), RB=(1560, 560), RX=(1560, 740)); soft = lambda x: x * x * (3 - 2 * x); cl = lambda x: min(1., max(0., x))
OVER = {'strike5', 'strike6', 'x3', 'x5', 'x10x', 'xtag', 'stripsg', 'well', 'tick'}; SUB = np.load(LF + '/subject.npz') if os.path.exists(LF + '/subject.npz') else None
def free(side, t0, t1, y0, y1):
    """clear width beside him (in 1920 px) while a drawing is up: his typical edge, not the odd raised hand"""
    k = (SUB['t'] >= t0) & (SUB['t'] <= t1); g = SUB['m'][k][:, max(0, int(y0 / 20)):max(1, int(y1 / 20) + 1)] > 110; c = g.any(1)
    if side == 'L': e = [np.argmax(r) if r.any() else 48 for r in c]; return 36, min(900, np.quantile(e, .3) * 20 - 26)
    e = [96 - np.argmax(r[::-1]) if r.any() else 48 for r in c]; return max(1060, np.quantile(e, .7) * 20 + 26), 1886
def fit(sc):
    for side in 'LR':
        base = None; done = []
        for i in [i for i in sc['items'] if i['side'] == side]:
            m = META[i['ink']]
            if i['over'] and base: r = base['k'] / base['k0']; i['x'], i['y'], i['k'] = base['x'] + (i['x'] - base['x0']) * r, base['y'] + (i['y'] - base['y0']) * r, i['k'] * r; continue
            i['x0'], i['y0'], i['k0'] = i['x'], i['y'], i['k']; h = m['h'] * i['k']; a, b = free(side, i['on'], min(i['off'], i['on'] + 14), i['y'] - h / 2, i['y'] + h / 2)
            if b - a < (480 if side == 'L' else 330): a, b = (36, 516) if side == 'L' else (1556, 1886)   # a raised hand passes in front; never shrink to a postage stamp
            i['k'] = min(i['k'], (b - a) / m['w']); w = m['w'] * i['k']; h = m['h'] * i['k']; i['x'] = min(max(i['x'], a + w / 2), b - w / 2)
            for q in done:
                if q['off'] > i['on'] + .3 and i['off'] > q['on']: i['y'] = max(i['y'], q['y'] + META[q['ink']]['h'] * q['k'] / 2 + h / 2 + 14); i['x'] = min(max(q['x'], a + w / 2), b - w / 2)
            done.append(i); base = i
def build():
    out, t = [], 0.
    for sc in importlib.import_module(os.environ.get('SCENES', 'scenes_sellers')).S:
        a = find(sc['at'], sc.get('after', t), lim=sc.get('lim', 200.)); its = []; cur = a
        for it in sc['items']:
            ink, pos, on = it[:3]; o = it[3] if len(it) > 3 else {}; ton = a + on if isinstance(on, (int, float)) else find(on, cur if not o.get('back') else a); cur = max(cur, ton) if not o.get('back') else cur; m = META[ink]; x, y = POS[pos] if isinstance(pos, str) else pos; k = min(o.get('k', 1.), 600 / m['w']) if not o.get('wide') else o.get('k', 1.)
            its.append(dict(ink=ink, x=x + o.get('dx', 0), y=y + o.get('dy', 0), k=k, on=ton + o.get('d', 0) - .06, dur=min(1.5, max(.28, m['len'] * .00042)) * o.get('slow', 1), off=o.get('off'), side='' if o.get('fix') or not isinstance(pos, str) else pos[0], over=ink in OVER))
        e = sc['end']; b = a + e if isinstance(e, (int, float)) else find(e, cur, end=True) + sc.get('hold', .8)
        for i in its: i['off'] = b if i['off'] is None else a + i['off'] if isinstance(i['off'], (int, float)) else find(i['off'], i['on'])
        s0 = min(i['on'] for i in its) - .45
        if 'span' in sc: s0, b = sc['span']; [i.update(off=min(i['off'], b)) if i['off'] != e else 0 for i in its]
        out.append(dict(a=s0, b=b, items=its, name=sc['at'])); t = a + .5
    for p, q in zip(out, out[1:]):
        if p['b'] > q['a'] - .05:
            for i in p['items']: i['off'] = min(i['off'], q['a'] + .1)
            p['b'] = max(q['a'], p['a'] + .5)
    if SUB is not None: [fit(s) for s in out]
    return out
SC = build()
def lit(t):
    v = 0.
    for s in SC:
        if s['a'] - .1 < t < s['b'] + 1.: v = max(v, soft(cl((t - s['a']) / .45)) * (1 - soft(cl((t - s['b']) / .7))))
    for p, q in zip(SC, SC[1:]):
        if q['a'] - p['b'] < 3.2 and p['b'] <= t <= q['a'] + .5: v = 1.
    return v
class Item:
    C = {}
    def __init__(s, it):
        s.it = it; m = META[it['ink']]; k = it['k'] * 2; s.w, s.h = round(m['w'] * k), round(m['h'] * k); im = np.asarray(Image.open(f"{LF}/ink/{it['ink']}.webp").convert('RGBA'), np.float32) / 255; o = np.asarray(Image.open(f"{LF}/ink/{it['ink']}_o.png"), np.float32) / 255; a = im[..., 3:]; ip = cv2.INTER_AREA if k < 3 else cv2.INTER_LINEAR; z = lambda q: cv2.resize(q, (s.w, s.h), interpolation=ip)
        al = z(a[..., 0]); col = z(im[..., :3] * a) / np.maximum(al, 1e-3)[..., None]; s.v = []; od = z(o); r = np.random.default_rng(s.w); gx, gy = np.meshgrid(np.arange(s.w, dtype=np.float32), np.arange(s.h, dtype=np.float32))
        for _ in range(3): f = lambda: cv2.resize(r.uniform(-1, 1, (max(2, s.h // 120), max(2, s.w // 120))).astype(np.float32), (s.w, s.h), interpolation=cv2.INTER_CUBIC) * 2.2; mx, my = gx + f(), gy + f(); s.v.append([cv2.remap(q, mx, my, cv2.INTER_LINEAR) for q in (al, od, col[..., ::-1])])
        s.x, s.y = round(it['x'] * 2 - s.w / 2), round(it['y'] * 2 - s.h / 2)
    @classmethod
    def get(c, it): key = (it['ink'], it['x'], it['y'], it['on']); c.C = {k: v for k, v in c.C.items() if len(c.C) < 14 or k == key}; return c.C.setdefault(key, None) or c.C.update({key: c(it)}) or c.C[key]
    def draw(s, bg, t, L):
        it = s.it; p = cl((t - it['on']) / it['dur']); p = 1 - (1 - p) ** 1.35; e = soft(cl((t - it['off']) / .4))
        if p <= 0 or e >= 1: return
        a, o, col = s.v[int(t * 4) % 3]; al = a * np.clip((p * 1.02 - o) / .012 + .5, 0, 1) * L
        if e > 0: al = al * np.clip((o - e) / .012 + .5, 0, 1)
        x0, y0, x1, y1 = max(0, s.x), max(0, s.y), min(W, s.x + s.w), min(H, s.y + s.h); al = al[y0 - s.y:y1 - s.y, x0 - s.x:x1 - s.x]; c = col[y0 - s.y:y1 - s.y, x0 - s.x:x1 - s.x]; roi = bg[y0:y1, x0:x1].astype(np.float32); q = al[::4, ::4]; sh = cv2.resize(cv2.GaussianBlur(q, (0, 0), 3.5), (al.shape[1], al.shape[0]))[..., None] * .5; roi = roi * (1 - sh); al = al[..., None]; bg[y0:y1, x0:x1] = (roi * (1 - al) + c * 255 * al + .5).astype(np.uint8)
import ink3d; HERO = {k: z[:2] for k, z in ink3d.SHOTS.items()}
M = np.array([[.046 + .4, .236, .12], [.0427, .236 + .4 * .97, .116], [.0414, .222, .113 + .4 * .94]], np.float32); g = np.arange(256) / 255.; CURVE = np.clip((g * g * .34 + g * .055) * 255 + .5, 0, 255).astype(np.uint8)
class Matte:
    def __init__(s):
        import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = 1; o.inter_op_num_threads = 1; s.s = ort.InferenceSession(os.environ['RVM'], o, providers=['CPUExecutionProvider']); s.reset()
    def reset(s): s.r = [np.zeros((1, 1, 1, 1), np.float32)] * 4; s.warm = 0
    def __call__(s, im):
        x = cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32).transpose(2, 0, 1)[None] / 255
        for _ in range(1 if s.warm else 4): _, a, *s.r = s.s.run([], {'src': x, 'r1i': s.r[0], 'r2i': s.r[1], 'r3i': s.r[2], 'r4i': s.r[3], 'downsample_ratio': np.array([.3], np.float32)})
        s.warm = 1; return cv2.resize(np.clip((a[0, 0] - .04) / .92, 0, 1), (W, H), interpolation=cv2.INTER_LINEAR)
def skin(im):
    """a hand thrown at the lens is blurred past what the cut-out model knows, but this office has no skin colour in it: big warm shapes are always him"""
    y = cv2.cvtColor(cv2.GaussianBlur(cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA), (0, 0), 1), cv2.COLOR_BGR2YCrCb).astype(np.int16); m = ((y[..., 1] > 141) & (y[..., 2] < 121) & (y[..., 0] > 45)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, lb, st, _ = cv2.connectedComponentsWithStats(m); keep = np.zeros_like(m)
    for k in range(1, n):
        if st[k, 4] > 900: keep |= (lb == k).astype(np.uint8)
    return cv2.morphologyEx(keep, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
def frame(im, t, mt):
    L = lit(t)
    if L < .004: mt.reset(); return im
    m = mt(im); sk = skin(im); miss = (sk > 0) & (cv2.resize(m, (480, 270), interpolation=cv2.INTER_AREA) < .6)
    if cv2.morphologyEx(miss.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).sum() > 250: q = cv2.GaussianBlur(cv2.dilate(sk, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.6); m = np.maximum(m, cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1))
    sm = cv2.GaussianBlur(cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA), (0, 0), 1.3); dk = cv2.resize(cv2.LUT(cv2.transform(sm, M), CURVE), (W, H), interpolation=cv2.INTER_CUBIC); bg = dk if L > .996 else cv2.addWeighted(dk, L, im, 1 - L, 0)
    ink3d.draw(bg, t)
    for s in SC:
        if s['a'] - .2 < t < s['b'] + .6:
            for it in s['items']:
                if it['on'] < t < it['off'] + .42: Item.get(it).draw(bg, t, 1.)
    return cv2.blendLinear(im, bg, m, 1 - m)
def reader(a, n): return sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, a / F - .004):.4f}', '-threads', '2', '-i', SRC, '-frames:v', str(n), '-vf', f'scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags={FL},format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE, bufsize=W * H * 3)
TOT = int(os.environ['TOTAL']); K = [round(float(x) * F) for x in open(LF + '/keys.txt').read().split()] + [TOT]; START = int(os.environ.get('START', 0))
CH = [(i, a, b, any(s['a'] - .2 < b / F and s['b'] + .9 > a / F for s in SC) or any(q['a'] - p['b'] < 3.2 and p['b'] < b / F and q['a'] > a / F for p, q in zip(SC, SC[1:]))) for i, (a, b) in enumerate(zip(K, K[1:])) if b > START]
mode = sys.argv[1]
if mode == 'when': print(','.join(f"{min(s['b'] - .15, max(i['on'] + i['dur'] for i in s['items']) + .5):.1f}" for s in SC)); sys.exit()
if mode == 'plan':
    for s in SC: print(f"{s['a'] / 60:5.2f}m {s['b'] - s['a']:5.1f}s  {s['name'][:38]:38s}", ' '.join(f"{i['ink']}@{i['on'] - s['a']:.1f}[{i['x']:.0f},{i['y']:.0f} x{i['k']:.2f}]" for i in s['items']))
    d = sum(c[2] - c[1] for c in CH if c[3]); print('scenes', len(SC), 'drawn', round(sum(s['b'] - s['a'] for s in SC) / 60, 1), 'min; chunks to render', sum(c[3] for c in CH), 'of', len(CH), 'frames', d)
elif mode == 'still':
    ts = [float(x) for x in sys.argv[2].split(',')]; I = []; mt = Matte()
    for t in ts: f = round(t * F); r = reader(f, 1); im = np.frombuffer(r.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3); mt.reset(); I.append(cv2.resize(frame(im, f / F, mt), (640, 360), interpolation=cv2.INTER_AREA))
    while len(I) % 4: I.append(I[0] * 0)
    cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + 4]) for k in range(0, len(I), 4)]))
elif mode == 'render':
    w, n = map(int, sys.argv[2].split('/')); os.makedirs(LF + '/ch', exist_ok=True); mt = Matte()
    for j, (i, a, b, r) in enumerate([c for c in CH if c[3]]):
        o = f'{LF}/ch/{i:03d}.mp4'
        if j % n != w or os.path.exists(o): continue
        s0 = max(a, START); rd = reader(s0, b - s0); e = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-framerate', '24000/1001', '-i', '-', '-vf', f'scale=out_range=tv:out_color_matrix=bt709:flags={FL},format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-threads', '2', '-x264-params', 'zones=0,99999,b=1.5:chromaloc=0', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '24000', o + '.tmp.mp4'], stdin=sp.PIPE); mt.reset(); c = 0
        for f in range(s0, b):
            q = rd.stdout.read(W * H * 3)
            if len(q) < W * H * 3: break
            e.stdin.write(frame(np.frombuffer(q, np.uint8).reshape(H, W, 3), f / F, mt).tobytes()); c += 1
        e.stdin.close(); e.wait(); rd.wait()
        if c == b - s0 or b == TOT: os.rename(o + '.tmp.mp4', o)
        print(i, c, flush=True)
elif mode == 'join':
    P = []; run = []
    def flush():
        if run: a, b = run[0][1], run[-1][2]; o = f'{LF}/ch/copy_{run[0][0]:03d}.mp4'; sp.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{a / F + .004:.4f}', '-i', SRC, '-map', '0:v:0', '-c', 'copy', '-frames:v', str(b - a), '-video_track_timescale', '24000', '-avoid_negative_ts', 'make_zero', o], check=True); P.append((o, b - a)); run.clear()
    for c in CH:
        if c[3]: flush(); P.append((f'{LF}/ch/{c[0]:03d}.mp4', c[2] - max(c[1], START)))
        else: run.append(c)
    flush(); P = ([(os.environ['HEAD'], int(os.environ['HEADN']))] if 'HEAD' in os.environ else []) + P; open(LF + '/list.txt', 'w').write(''.join(f"file '{p}'\nduration {n * 1001 / 24000:.9f}\n" for p, n in P)); sp.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', LF + '/list.txt', '-c', 'copy', '-video_track_timescale', '24000', sys.argv[2]], check=True); print(len(P), 'pieces')
