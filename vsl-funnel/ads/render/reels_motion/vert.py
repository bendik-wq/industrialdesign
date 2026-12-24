"""Vertical reels on the 3D stage. The canvas is 2160x3840 (room units and Canvas API exactly as in ../longform/motion.py: 1 unit = 200 px, frame = 10.8 wide x 19.2 tall, centre (0,0,0)). He stands at the bottom, the set rises above him.
    python3 vert.py plan NAME                      cuts, words with reel times, where his hair leaves the source picture
    python3 vert.py still NAME T,T,T OUT.jpg [cols]     strip NAME T0 T1 N OUT.jpg [cols]     clip NAME T0 T1 OUT.mp4 (540x960, with sound)
    python3 vert.py check NAME                     per shot: speed, how much moves, longest freeze, strokes on his face, ink under the captions or in the phone's own buttons
    python3 vert.py render NAME W/N    then   join NAME OUT.mp4     (1080x1920)
A reel is designed in r_NAME.py: @shot(t0, t1) functions with times from at('his words') / end('his words'), camera keys with cam(). Needs VERT=1 and $LF/env.sh."""
import os, subprocess as sp, sys, time, wave, zlib
os.environ['VERT'] = '1'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../longform', HERE + '/../longform/acts', HERE + '/../lab']
import cv2, json, numpy as np
import motion as M; from motion import ease, lerp, shot
import stories
cv2.setNumThreads(1); LF, F = M.LF, M.F; HEADF = int(os.environ.get('HEADF', 352))     # final.wav frame = clean frame + 352 (the sellers film's intro); 0 for a reel with its own folder (shoot.py)
OWN = json.load(open(LF + '/story.json')) if os.path.exists(LF + '/story.json') else None; import stage; LIVE = stage.KIND == 'live'; M.DRIFT = 0. if LIVE else 1.
if OWN: import matte as _mt; M.HOOKS['him'].append(_mt.clean_edge)
DUSK = [1.]                                                                # 0 in a reel file switches dusk_above off
def dusk_above(bg, ctx):
    """The original picture often cuts off the top of his hair. As soon as the set goes on above it his head would end in a flat line. So in such a stretch the light in the room falls off towards the ceiling: black hair on black, no line. Only on a dimmed set (in daylight stay close or put a drawing there; flat_top.py finds the seconds)"""
    T = ctx['T']; a = _cut_hair()[_i(T)] * min(1., ctx['L'] / .35) * wide(T) * DUSK[0]
    if a < .01: return bg
    h = bg.shape[0]; K = ctx['K']; y0 = view(T)[1, 2] * K; y = np.arange(h, dtype=np.float32); u = np.clip((y - y0) / (620 * K), 0, 1); u = u * u * (3 - 2 * u); g = 1 - a * (1 - (.10 + .90 * u)); n = int(min(h, y0 + 620 * K + 1))
    if n < 2: return bg
    bg[:n] = (bg[:n].astype(np.float32) * g[:n, None, None]).astype(np.uint8); return bg
def _cut_hair():
    """per reel frame 0 or 1: this wide stretch contains cut-off hair (the whole stretch gets the same light)"""
    if 'cuth' not in R or R['cuth'][0] != len(CAM):
        w = np.array([wide(i / F) > .02 for i in range(R['n'])]); o = np.zeros(R['n']); e = np.flatnonzero(np.diff(np.r_[0, w.astype(int), 0]))
        for a, b in zip(e[::2], e[1::2]): o[a:b] = float((R['top'][a:b] < 7).sum() >= 6)
        R['cuth'] = (len(CAM), o)
    return R['cuth'][1]
if OWN: M.HOOKS['room'].append(dusk_above)
S0 = 1.78                                                                  # canvas px per source px when his picture fills the frame
FONT = HERE + '/../../remotion/public/fonts/Inter-700.ttf'; CEN = {'fucking': 'f*cking', 'fuck': 'f*ck', 'fucked': 'f*cked', 'shit': 'sh*t', 'shitty': 'sh*tty'}
R = {}; CAM = []; CAPY = []
def cam(t, s, x=.5, d=.8): """from reel second t the camera moves in d seconds to size s (1.78 = close, 1.35 = half, 1.0 = wide with 8 units of set above him, .84 = far) with his head at x (0..1 across). d=0 cuts"""; CAM.append((t, s, x, d))
def load(name, design=True):
    if OWN and OWN['name'] == name: RW = json.load(open(LF + '/words_exact.json')).get(name) if os.path.exists(LF + '/words_exact.json') else None; w = RW or json.load(open(LF + '/words.json')); st = dict(title=OWN['title'], clips=[c[:2] for c in OWN['clips']])
    else: RW = json.load(open(HERE + '/../lab/retention_words.json')).get(name); w = RW or json.load(open(LF + '/words.json')); st = stories.REELS[name]
    fix = {} if RW else {**stories.FIX, **st.get('fix', {})}; fr, cl, seg, words = [], [], [], []
    for i, (a, b) in enumerate(st['clips']):                               # tighten long breaths inside a clip
        q = [x for x in w if a - .06 <= (x[0] + min(x[1], x[0] + .5)) / 2 <= b]; c = [[a, b]]
        for x, y in zip(q, q[1:]):
            e = min(x[1], x[0] + .09 * len(x[2]) + .25)
            if OWN:
                if y[0] - e > 1.: c[-1][1] = e + .34; c.append([y[0] - .28, b])      # his own pauses stay: they are where the picture acts
            elif y[0] - x[1] > .62: c[-1][1] = x[1] + .16; c.append([y[0] - .12, b])
        for a_, b_ in c:
            fa, fb = round(a_ * F), round(b_ * F); n0 = len(fr); fr += range(fa, fb); cl += [len(seg)] * (fb - fa); seg.append((n0, fa, fb, i))
            words += [((n0 + x[0] * F - fa) / F, (n0 + min(x[1], b_) * F - fa) / F, fix.get(x[2], x[2])) for x in q if a_ - .06 <= (x[0] + min(x[1], x[0] + .5)) / 2 <= b_]
    h = np.load(LF + '/head.npz')['h']; fr = np.array(fr); hx = np.zeros(len(fr)); md = np.zeros(len(fr))
    for n0, fa, fb, i in seg: q = h[fa:fb, 0]; k = np.hanning(49); sm = np.convolve(np.pad(q, 24, 'edge'), k / k.sum(), 'valid'); hx[n0:n0 + fb - fa] = sm; md[n0:n0 + fb - fa] = np.median(q)
    R.update(_h=h, name=name, fr=fr, cl=np.array(cl), seg=seg, words=words, n=len(fr), len=len(fr) / F, hx=hx, md=md, top=h[fr, 1], title=st['title']); CAM.clear(); MUTE.clear(); CAPY.clear(); M.SHOTS.clear(); M.ROOM.clear(); M.PUSH.clear()
    M.SRCF, M.CLIP0, M.VIEW, M.VIEWR, M.WIDE = srcf, lambda T: R['seg'][R['cl'][_i(T)]][1], view, viewr, wide
    if design:
        import importlib
        try: importlib.import_module('r_' + name)
        except ModuleNotFoundError as e:
            if e.name != 'r_' + name: raise
        if not CAM: autocam()
    global caption
    try: import type_ink; caption = type_ink.captions(sys.modules.get('vert') or sys.modules[__name__])     # breaks on sense, words come up as he says them
    except ImportError: pass
    return R
_i = lambda T: int(min(R['n'] - 1, max(0, round(T * F))))
srcf = lambda T: int(R['fr'][_i(T)])
def _find(phrase, nth=0, after=0.):
    import re; n = lambda s: re.sub(r"[^a-z0-9$]", '', s.lower()); p = [n(x) for x in phrase.split()]; w = R['words']; hit = [i for i in range(len(w) - len(p) + 1) if w[i][0] >= after and all(n(w[i + j][2]) == q for j, q in enumerate(p))]
    if len(hit) <= nth: raise ValueError(f"'{phrase}' is not said (nth={nth}); see: vert.py plan {R['name']}")
    return hit[nth], hit[nth] + len(p) - 1
def at(phrase, nth=0, after=0.): """reel second at which he starts saying this"""; return R['words'][_find(phrase, nth, after)[0]][0]
def end(phrase, nth=0, after=0.): """reel second at which he has said it"""; return R['words'][_find(phrase, nth, after)[1]][1]
def autocam():
    S = sorted(M.SHOTS, key=lambda s: s['t0']); cam(0, S0 if not S or S[0]['t0'] > .4 else 1., d=0)
    for a, b in zip([None] + S, S + [None]):
        if b is not None and (a is None or b['t0'] - a['t1'] > 1.5): b['t0'] > .4 and cam(b['t0'] - .25, 1., d=.9)
        if a is not None and (b is None or b['t0'] - a['t1'] > 1.5): cam(a['t1'] - .1, S0, d=.8)
def camera(T):
    s, x = S0, .5; Tf = round(T * F) / F + 1e-6                            # a cut belongs to whole frames: the open shutter of the first new frame may not still see the old camera
    for t, s1, x1, d in sorted(CAM):
        if (T if d > 0 else Tf) >= t: e = ease((T - t) / d) if d > 0 else 1.; s, x = s * (s1 / s) ** e, lerp(x, x1, e)
    return s, x
def wide(T): return ease((3840 / 2160 - camera(T)[0]) / .12)     # the moment his picture no longer reaches the top of the frame, the room takes over
def view(T):
    s, x = camera(T); i = _i(T); w = wide(T); n0, fa, fb, _ = R['seg'][R['cl'][i]]; z = 1 + (1 - w) * (.07 * (R['cl'][i] % 2) + .0035 * (i - n0) / F); s *= z; hx = R['md'][i] + (R['hx'][i] - R['md'][i]) * .8 * (1 - w)
    y0 = 3840 - 2160 * s; return np.array([[s, 0, x * 2160 - hx * s], [0, s, y0 + (z - 1) * 900 * (1 - w)], [0, 0, 1.]])
def viewr(T):
    v = view(T); s = v[0, 0]
    if s >= S0 or LIVE: return v
    x = camera(T)[1]; i = _i(T); hx = (x * 2160 - v[0, 2]) / s; r = S0 * (s / S0) ** .55; hz = v[1, 2] + 760 * s; return np.array([[r, 0, x * 2160 - hx * r], [0, r, hz - 760 * r], [0, 0, 1.]])
def frame(im, m, T, K):
    """im, m = the source picture and his cut-out at any size (16:9)"""
    if LIVE: M.office().live(im, m, T)
    v = view(T); k = 3840 / im.shape[1]; A = np.diag([K, K, 1.]) @ v @ np.diag([k, k, 1.]); sz = (int(2160 * K), int(3840 * K)); s = A[0, 0]
    if s < .7: im = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); m = None if m is None else cv2.resize(m, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); A = A @ np.diag([2., 2., 1.])      # small in this shot: half the size holds everything he can show, and all work on his edge is four times quicker
    if m is not None: m = alone(m, srcf(T), im)
    raw = im
    if m is not None and OWN and (g := drawn(T)) > 0: im, m = _mt.hair_gaps(im, m, srcf(T), g, M.lit(T))
    if m is not None and wide(T) > 0:                                      # where his hair or a raised hand leaves the top of the picture it melts into the dark instead of ending in a line
        h = m.shape[0]; col = cv2.GaussianBlur(cv2.dilate(m[:max(2, h // 300)].max(0)[None], np.ones((1, m.shape[1] // 14 | 1), np.uint8)), (0, 0), m.shape[1] / 160)[0] * wide(T)
        if col.max() > .02:
            hd = np.load(LF + '/head.npz')['h'][srcf(T)] * m.shape[1] / 3840 if '_h' not in R else R['_h'][srcf(T)] * m.shape[1] / 3840; m = m.copy(); x = np.arange(m.shape[1]); his = np.clip((x - hd[2]) / 20 + 1, 0, 1) * np.clip((hd[3] - x) / 20 + 1, 0, 1); y = np.arange(int(h * .17), dtype=np.float32)[:, None]     # a short fade in his hair, a long one along an arm
            g = np.clip(y / (h * ((.055 - .038 * _cut_hair()[_i(T)] * min(1., M.lit(T) / .35) * DUSK[0]) * his + .165 * (1 - his)))[None], 0, 1); g = g * g * (3 - 2 * g); m[:len(y)] *= (1 - col[None] * (1 - g)).astype(np.float32)
    raw = None if raw is im or M.lit(T) > .996 else raw      # (his hair was worked on: in daylight the untouched picture stays behind him)
    im = cv2.warpAffine(im, np.float32(A[:2]), sz, flags=cv2.INTER_CUBIC if s > .9 else cv2.INTER_LINEAR); raw = None if raw is None else cv2.warpAffine(raw, np.float32(A[:2]), sz, flags=cv2.INTER_CUBIC if s > .9 else cv2.INTER_LINEAR); busy = needs(T); m = cv2.warpAffine(m, np.float32(A[:2]), sz, flags=cv2.INTER_LINEAR) if busy else None
    im = M.compose(im, m, T, K, raw); return im if any(a <= T < b for a, b in MUTE) else caption(im, T, K)
def drawn(T):
    """0..1: how far into (or before the end of) a drawn stretch we are, over 8 frames, so that cut-out work never pops"""
    if 'need' not in R or R['need'][0] != len(M.SHOTS): q = np.array([needs(i / F) for i in range(R['n'])]); z = np.nonzero(~q)[0]; i = np.arange(R['n']); R['need'] = (len(M.SHOTS), np.ones(R['n']) if not len(z) else np.clip(np.abs(i - z[np.clip(np.searchsorted(z, i), 0, len(z) - 1)]).clip(0, 99), 0, 8) / 8 if len(z) == 1 else np.clip(np.minimum(np.abs(i - z[np.clip(np.searchsorted(z, i), 0, len(z) - 1)]), np.abs(i - z[np.clip(np.searchsorted(z, i) - 1, 0, len(z) - 1)])), 0, 8) / 8)
    return float(R['need'][1][_i(T)])
def needs(T): return wide(T) > 0 or M.lit(T) > .004 or any(s['t0'] <= T <= s['t1'] + .45 for s in M.SHOTS)
GUESTS = [] if OWN else [(22054, 22079)]                                                   # source frames in which somebody walks through the office behind him: the cut-out may only hold his own outline, taken from the clean frames before and after
_GU = {}
def alone(m, f, im):
    if OWN: import matte; return matte.only_him(m, f)
    for a, b in GUESTS:
        if a < f < b:
            import pv
            if a not in _GU: _GU[a] = [next(iter(pv.frames(q / F, 1)))[2].copy() for q in (a, b)]; _GU['h'] = np.load(LF + '/head.npz')['h']
            h = _GU['h']; k = np.zeros((540, 960), np.float32)
            for q, r in zip((a, b), _GU[a]):
                d = (h[f] - h[q]) / 4
                for g in (0., 1.): k = np.maximum(k, cv2.warpAffine(r, np.float32([[1, 0, d[0] * g], [0, 1, d[1] * g]]), (960, 540)))
            k[:, :300] = 1; k = cv2.GaussianBlur(cv2.dilate(k, np.ones((5, 5), np.uint8)), (0, 0), 1.2); m = m * cv2.resize(k, m.shape[::-1], interpolation=cv2.INTER_LINEAR)     # (his hand on the left moves freely)
            # to the right of his ear, jaw and neck there is only black hair and his navy shirt: skin and brown hair there are somebody else's
            q = im.shape[1] / 3840; x0, y0, y1 = int(2150 * q), int(950 * q), im.shape[0]; c = cv2.GaussianBlur(im[y0:y1, x0:], (0, 0), max(.6, 2.5 * q)).astype(np.float32); ok = np.clip((c[..., 0] - c[..., 2] + 9) / 8, 0, 1) * np.clip((105 - c.max(2)) / 25, 0, 1); ok = np.maximum(ok, np.clip((c[..., 0] - c[..., 2] - 12) / 8, 0, 1) * np.clip((175 - c.max(2)) / 30, 0, 1)); ok = cv2.GaussianBlur(cv2.erode(ok, np.ones((max(1, int(5 * q)),) * 2, np.uint8)), (0, 0), max(.6, 2.5 * q))
            y = np.arange(y0, y1) / q; xb = np.interp(y, (950, 1040, 1052, 1160, 1200), (2410, 2332, 2304, 2240, 2234)) + h[f, 0] - h[22058, 0]; side = np.clip((np.arange(x0, im.shape[1])[None] / q - xb[:, None]) / 6 + .5, 0, 1).astype(np.float32); m[y0:y1, x0:] *= 1 - side * (1 - ok)
            return m
    return m
MUTE = []                                                                  # (from, to): no caption, the drawing already says it word for word
# ---- captions: two to four words at a time, like Instagram's own; on his shirt when he is close, just above his hair when the set is open
def groups():
    import re; o = []; g = []
    for a, b, w in R['words']:
        w = w.strip()
        if w[0] in ',-%' and g: g[-1] = (g[-1][0], b, g[-1][2] + w); continue
        if g and (len(g) == 4 or len(' '.join(x[2] for x in g) + ' ' + w) > 20 or a - g[-1][1] > .45 or re.search(r'[.,?!]$', g[-1][2])): o.append(g); g = []
        g.append((a, b, w))
    if g: o.append(g)
    c = []
    for i, g in enumerate(o):
        n = o[i + 1][0][0] if i + 1 < len(o) else R['len']; t = ' '.join(re.sub(r"[A-Za-z']+", lambda k: CEN.get(k[0].lower(), k[0]), x[2]) for x in g).rstrip('.,'); a = max(0, g[0][0] - .05); a = 0. if a < .3 else a; c.append((a, max(a + .3, min(g[-1][1] + .35, n - .05)), t))
    return c
_C = {}
def capy(T):
    v = view(T); s = v[0, 0]
    for a, b, y in CAPY:
        if a <= T < b: return y
    return 2960. if s > 1.45 else v[1, 2] + max(20., R['md'][_i(T)] * 0 + np.percentile(R['top'][max(0, _i(T) - 20):_i(T) + 40], 20)) * s - 105.
def caption(im, T, K):
    if 'g' not in _C or _C.get('n') != R['name']: _C.clear(); _C.update(g=groups(), n=R['name'])
    for a, b, t in _C['g']:
        if a <= T < b:
            if (t, K) not in _C:
                from PIL import Image, ImageDraw, ImageFont, ImageFilter
                w, h = int(2160 * K), int(280 * K); q = Image.new('L', (w, h)); ImageDraw.Draw(q).text((w / 2, h / 2), t, font=ImageFont.truetype(FONT, round(116 * K)), fill=255, anchor='mm'); _C[t, K] = (np.asarray(q, np.float32)[..., None] / 255, np.clip(np.asarray(q.filter(ImageFilter.GaussianBlur(18 * K)), np.float32)[..., None] / 255 * 1.4, 0, .65))
            x, s = _C[t, K]; y = int(np.clip(capy(T) * K - x.shape[0] / 2, 0, im.shape[0] - x.shape[0])); r = im[y:y + x.shape[0]].astype(np.float32) * (1 - s); im = im.copy(); im[y:y + x.shape[0]] = (r * (1 - x) + 255 * x + .5).astype(np.uint8); break
    return im
def sound(a=0, b=None):
    """his voice for reel frames a..b, cut to the sample, 6 ms fades at the joins -> int16 (n, ch), rate"""
    w = wave.open(LF + '/final.wav'); sr, ch = w.getframerate(), w.getnchannels(); assert w.getsampwidth() == 2; o = []; pos = lambda f: round((f + HEADF) / F * sr); t0 = 0
    for n0, fa, fb, _ in R['seg']:
        n = round((n0 + fb - fa) / F * sr) - round(n0 / F * sr)
        if OWN: k = int(.016 * sr); p0 = pos(fa); w.setpos(max(0, p0 - k)); q = np.frombuffer(w.readframes(n + 2 * k), np.int16).reshape(-1, ch).astype(np.float32); q = np.pad(q, ((max(0, k - p0), 0), (0, 0)))[:n + 2 * k]; q = np.pad(q, ((0, n + 2 * k - len(q)), (0, 0))); r = np.sin(np.linspace(0, np.pi / 2, 2 * k))[:, None]; q = q.copy(); q[:2 * k] *= r; q[-2 * k:] *= r[::-1]; o.append((q, k)); continue
        w.setpos(pos(fa)); q = np.frombuffer(w.readframes(n), np.int16).reshape(-1, ch).astype(np.float32); k = int(.006 * sr); r = np.linspace(0, 1, k)[:, None]; q = q.copy(); q[:k] *= r; q[-k:] *= r[::-1]; o.append(q)
    if OWN:
        z = np.zeros((sum(len(q) - 2 * k for q, k in o) + 2 * o[0][1], ch), np.float32); p = 0
        for q, k in o: z[p:p + len(q)] += q; p += len(q) - 2 * k
        o = [z[o[0][1]:-o[0][1]]]
    o = np.concatenate(o); b = R['n'] if b is None else b; return o[round(a / F * sr):round(b / F * sr)].clip(-32768, 32767).astype(np.int16), sr
def wav(path, a=0, b=None): q, sr = sound(a, b); w = wave.open(path, 'wb'); w.setnchannels(q.shape[1]); w.setsampwidth(2); w.setframerate(sr); w.writeframes(q.tobytes()); w.close()
def proxies(a, n):
    """small footage + cut-out for reel frames a..a+n, across cuts"""
    import pv
    while n > 0:
        n0, fa, fb, _ = R['seg'][R['cl'][a]]; k = min(n, n0 + fb - fa - a)
        for j, (f, im, m) in enumerate(pv.frames(R['fr'][a] / F, k)): yield a + j, im, m
        a += k; n -= k
ENC = lambda o, w, h, crf, au=None: ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-framerate', M.FPS, '-i', '-'] + (['-i', au] if au else []) + ['-vf', 'scale=out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-threads', '2', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', M.FPS.split('/')[0]] + (['-c:a', 'aac', '-b:a', '192k', '-shortest'] if au else []) + [o]
def sheet(I, out, cols, w=360): I = [cv2.resize(i, (w, w * 16 // 9), interpolation=cv2.INTER_AREA) for i in I]; I += [I[0] * 0] * (-len(I) % cols); cv2.imwrite(out, np.vstack([np.hstack(I[k:k + cols]) for k in range(0, len(I), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
if __name__ == '__main__':
    sys.modules['vert'] = sys.modules['__main__']; mode, name = sys.argv[1:3]; a = sys.argv[3:]; load(name)
    if mode == 'plan':
        print(name, '|', R['title'], '|', round(R['len'], 1), 's')
        for n0, fa, fb, i in R['seg']: t = R['top'][n0:n0 + fb - fa]; print(f"{n0 / F:6.2f}-{(n0 + fb - fa) / F:6.2f}  hair {t.min():4.0f}..{t.max():4.0f} px from the source's top{'  <-- cut off: stay close here' if np.percentile(t, 20) < 8 else ''}\n        " + ' '.join(f'{x[2]}@{x[0]:.2f}' for x in R['words'] if n0 / F - .02 <= x[0] < (n0 + fb - fa) / F))
        print('shots', [(s['name'], round(s['t0'], 2), round(s['t1'], 2)) for s in sorted(M.SHOTS, key=lambda s: s['t0'])])
    elif mode in ('still', 'strip'):
        if mode == 'still': T, o, c = [float(x) for x in a[0].split(',')], a[1], a[2:]
        else: T, o, c = list(np.linspace(float(a[0]), float(a[1]), int(a[2]))), a[3], a[4:]
        I = []
        for t in T:
            for i, im, m in proxies(_i(t), 1): q = frame(im, m, i / F, .25).copy(); cv2.putText(q, f'{i / F:.2f}', (8, 950), 0, .6, (0, 220, 255), 2, cv2.LINE_AA); I.append(q)
        sheet(I, o, int(c[0]) if c else 6)
    elif mode == 'clip':
        f0, f1 = _i(float(a[0])), _i(float(a[1])); wav(a[2] + '.wav', f0, f1); e = sp.Popen(ENC(a[2], 540, 960, 21, a[2] + '.wav'), stdin=sp.PIPE)
        for i, im, m in proxies(f0, f1 - f0): e.stdin.write(frame(im, m, i / F, .25).tobytes())
        e.stdin.close(); e.wait(); os.remove(a[2] + '.wav')
    elif mode == 'check':
        K = .125; last = 0.
        for s in sorted(M.SHOTS, key=lambda s: s['t0']):
            n = max(3, int((s['t1'] - s['t0']) * 6)); prev = None; mv = []; ms = []; face = cap = ui = 0.; warn = []
            for j in range(n):
                T = s['t0'] + (s['t1'] - s['t0']) * (j + .5) / n; bg = np.zeros((480, 270, 3), np.uint8); t = time.time()
                try: later = M.draw(bg, T, K)
                except Exception as e: warn.append(f'ERROR at {T:.2f}: {e!r}'); break
                fr = np.zeros_like(bg); M.over(fr, later); ms.append((time.time() - t) * 1e3); hd = M.head(T); x0, x1, y0 = (int(max(0, v * K)) for v in (hd['left'], hd['right'], hd['top'])); y1 = int(y0 + (x1 - x0) * 1.35); face = max(face, float((fr[y0:y1, x0:x1].max(2) > 40).mean()) if x1 > x0 and y1 > y0 else 0); al = np.maximum(bg, fr).max(2); y = int(capy(T) * K); cap = max(cap, float((al[max(0, y - 11):y + 11, 45:225] > 90).mean())); ui = max(ui, float((al[:26] > 90).mean()))
                g = cv2.GaussianBlur(al, (0, 0), 1.2)
                if prev is not None: mv.append(float((cv2.absdiff(g, prev) > 14).mean()))
                prev = g
            still = run = 0
            for v in mv: run = run + 1 if v < .0008 else 0; still = max(still, run)
            if face > .02: warn.append(f'STROKES ON HIS FACE {face:.0%}')
            if cap > .05: warn.append(f'ink under the caption {cap:.0%}')
            if ui > .02: warn.append("ink in the phone's top bar")
            if ms and np.mean(ms) > 60: warn.append('slow')
            print(f"{s['t0']:6.1f}-{s['t1']:6.1f} {s['name'][:24]:24s} {np.mean(ms) if ms else 0:4.0f} ms  moving {np.mean([v > .0008 for v in mv]) if mv else 0:4.0%}  longest freeze {still / 6:.1f}s  gap before {s['t0'] - last:.1f}s", *warn); last = s['t1']
    elif mode in ('render', 'hq'):
        """hq NAME T,T OUT.jpg = full-size stills; render NAME W/N = every cut a piece, resumable"""
        if OWN: import matte as L; mt = L.Matte()
        else: keep = sys.argv; sys.argv = ['film_long', 'none']; import film_long as L; sys.argv = keep; mt = L.Matte()
        SW, SH = L.W, L.H
        def matte(im):
            m = mt(im)
            if OWN: return m
            sk = L.skin(im); miss = (sk > 0) & (cv2.resize(m, (480, 270), interpolation=cv2.INTER_AREA) < .6)
            if cv2.morphologyEx(miss.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).sum() > 250: q = cv2.GaussianBlur(cv2.dilate(sk, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.6); m = np.maximum(m, cv2.resize(q, (SW, SH), interpolation=cv2.INTER_CUBIC).clip(0, 1))
            return m
        def run(n0, f0, n, warm=0):
            rd = L.reader(f0 - warm, n + warm); mt.reset()
            for j in range(-warm, n):
                q = np.frombuffer(rd.stdout.read(SW * SH * 3), np.uint8).reshape(SH, SW, 3); T = (n0 + max(j, 0)) / F; m = matte(q) if needs(T) or any(needs(T + d) for d in (.2, .4)) else mt.reset()
                if j >= 0: yield n0 + j, frame(q, m, T, .5)
            rd.wait()
        if mode == 'hq':
            I = []
            for t in a[0].split(','): i = _i(float(t)); n0, fa, fb, _ = R['seg'][R['cl'][i]]; k = min(4, i - n0); I += [im for _, im in run(i, R['fr'][i], 1, k)]
            cv2.imwrite(a[1], np.hstack(I), [cv2.IMWRITE_JPEG_QUALITY, 93]); sys.exit()
        w, n = map(int, a[0].split('/')); D = f'{LF}/rv/{name}'; os.makedirs(D, exist_ok=True); P = []
        for n0, fa, fb, _ in R['seg']:                                      # pieces of at most 5 s, so four workers finish together
            k = max(1, round((fb - fa) / 120)); c = [fa + (fb - fa) * j // k for j in range(k + 1)]; P += [(n0 + x - fa, x, y - x, x > fa) for x, y in zip(c, c[1:])]
        for j, (i0, f0, k, mid) in sorted(enumerate(P), key=lambda z: (z[0] % n != w, z[0])):
            o = f'{D}/{i0:05d}.mp4'
            if os.path.exists(o) or os.path.exists(o + '.lock'): continue
            open(o + '.lock', 'w').close(); e = sp.Popen(ENC(o + '.tmp.mp4', 1080, 1920, 15), stdin=sp.PIPE); c = 0; t = time.time()
            for i, im in run(i0, f0, k, 6 if mid else 0): e.stdin.write(im.tobytes()); c += 1
            e.stdin.close(); assert e.wait() == 0 and c == k; os.rename(o + '.tmp.mp4', o); os.remove(o + '.lock'); print(name, i0, k, round((time.time() - t) / k, 2), 's/frame', flush=True)
    elif mode == 'join':
        import glob; D = f'{LF}/rv/{name}'; P = sorted(glob.glob(D + '/[0-9]*[0-9].mp4')); open(D + '/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in P)); wav(D + '/a.wav'); import re; lv = float(re.findall(r'I: +(-?[\d.]+) LUFS', sp.run(['ffmpeg', '-hide_banner', '-i', D + '/a.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1]); up = -14. - lv; print(f'sound was {lv} LUFS, now -14'); sp.run([sys.executable, HERE + '/../longform/stitch.py', D + '/list.txt', D + '/v.mp4'], check=True)
        sp.run(['ffmpeg', '-y', '-v', 'error', '-i', D + '/v.mp4', '-i', D + '/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={up:.2f}dB' + (',alimiter=limit=.84:level=0:attack=2:release=60' if up > 0 else ''), '-c:a', 'aac', '-b:a', '256k', '-ac', '2', '-ar', '48000', '-movflags', '+faststart', a[0]], check=True); n = int(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', a[0]], capture_output=True, text=True).stdout); print(a[0], n, 'frames, wanted', R['n']); assert n == R['n']
