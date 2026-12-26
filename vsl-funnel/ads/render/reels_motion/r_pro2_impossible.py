"""Version 2 of the reel "impossible": one contract carries the film, the end runs into the beginning (idea and shot plan: treat/pro2.txt; cut: pro2_cut.py). He stands in the room in depth (../lab/studio_deep.py), the contract, the counter, the shop and the line of money come as finished pictures from $LF/hero/NAME/FFFFF.png; what is not there yet is a grey board with its name.
    python3 r_pro2_impossible.py still OUT.jpg N [N ...]      frames (K=.5 smaller)
    python3 r_pro2_impossible.py strip OUT.jpg N0 N1 COUNT COLS
    python3 r_pro2_impossible.py part W/N ; join OUT.mp4"""
import functools, glob, os, sys, subprocess as sp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab']
import cv2, numpy as np, pro2_cut as P, studio as S, studio_deep as Z, neon as N, studio_cut as C
from scipy.ndimage import gaussian_filter1d
F = P.F; LF = os.environ['LF']; W, H = 1080, 1920; WIDE, MID, CLOSE = .625, .71, .82; lerp = N.lerp
def ez(u): u = min(1., max(0., u)); return u * u * u * (u * (6 * u - 15) + 10)                                 # starts and lands softly
def go(n, a, b): return ez((n - a) / max(1, b - a))
# ---------------------------------------------------------------- pictures: (from, kind, dict)
# him: s = size from -> to, px = his place, tx = metres the camera travels sideways, tilt = looks down (pixels), mood, wave = (frame it starts, mood, origin, pixels a frame), tint = light on him
RED = dict(S.MOOD['red'], lamp=.10, city=.10, sky=.10, warm=.05, glow=3.2, air=.085, airc=(1., .012, .02)); NIGHT = dict(S.MOOD['blue'], lamp=.14, city=1.15, sky=.6, soft=.9); GREEN = dict(S.MOOD['green'], lamp=.10, city=.70, sky=.30, glow=2.0, air=.050, airc=(.02, 1., .30))
CALM = dict(S.MOOD['calm'], city=.60, warm=1.5, lamp=1.8, soft=.35); BLACK = dict(S.MOOD['dim'], city=.035, sky=.02, warm=.01, lamp=.0, glow=0., soft=0.); DIM = dict(S.MOOD['dim'], city=.10, sky=.06)
SHOT = [(0, 'hero', dict(name='contract')),
    (32, 'him', dict(s=(.70, .725), low=1590, mood='wallred')),
    (68, 'him', dict(s=(.735, .765), low=1505, tx=(.02, -.015), mood=RED, wave=(70, NIGHT, (540, -500), 95.), rim=.4, soft=[(96, 0), (106, 5.5), (127, 5.5), (134, 1.)])),
    (135, 'hero', dict(name='counter')),
    (176, 'him', dict(s=(.70, .72), mood=NIGHT, wave=(172, GREEN, (540, 1500), 110.))),
    (205, 'him', dict(s=(.605, .745), tx=(.21, -.17), px=(585, 520), mood=GREEN, travel=(205, 268))),
    (279, 'him', dict(s=(.66, .70), tx=(-.05, .0), mood=GREEN, wave=(276, NIGHT, (-200, 400), 130.), tilt=(0, 420), fall=(290, 306), dark=(294, 304))),
    (303, 'hero', dict(name='contract')),
    (373, 'him', dict(s=(.80, .815), tx=(.03, .015), mood=dict(CALM, city=.8, lamp=.6))),
    (395, 'him', dict(s=(.60, .655), px=(372, 352), tx=(.13, -.05), mood=dict(DIM, city=.05, sky=.03), travel=(395, 470), rim=1.7, gloss=2.2, tint=(.80, .84, .92))),
    (476, 'him', dict(s=(.66, .69), tilt=(250, 280), mood=DIM, tint=(.78, .79, .84), desk=True)),
    (519, 'him', dict(s=(.80, .80), mood=dict(CALM, city=.25, warm=.35, lamp=.3, soft=.1), wave=(545, CALM, (60, 900), 95.), breath=True)),
    (561, 'him', dict(s=(.88, .985), low=1800, tx=(-.045, .055), mood=CALM, travel=(561, 640), tint=(1.03, .99, .95))),
    (638, 'him', dict(s=(.66, .67), mood=dict(CALM, city=.8))),
    (661, 'him', dict(s=(.66, .70), tx=(.05, -.03), mood=NIGHT)),
    (705, 'hero', dict(name='shop')),
    (733, 'him', dict(s=(.73, .75), mood=NIGHT, wave=(731, GREEN, (540, 1500), 120.))),
    (755, 'hero', dict(name='money')),
    (800, 'him', dict(s=(.74, .80), tx=(-.03, .03), mood=GREEN)),
    (830, 'hero', dict(name='contract')), (P.N, 'end', {})]
def shot(n): i = max(k for k, x in enumerate(SHOT) if n >= x[0]); return i, SHOT[i][0], SHOT[i + 1][0], SHOT[i][1], SHOT[i][2]
_fc = np.load(LF + '/face.npz')['p']; PX = np.nanmean(_fc[P.SRC][:, C.OVAL, 0], 1)
for a, b in zip(P.START, P.START[1:]): q = PX[a:b]; q[~np.isfinite(q)] = np.nanmedian(q); PX[a:b] = gaussian_filter1d(q, 16, mode='nearest')
DROP = float(2160 - np.nanmedian(np.nanmax(_fc[P.SRC][:, C.OVAL, 1], 1)))
def pair(v): return v if isinstance(v, tuple) else (v, v)
def camera(n):
    i, a, b, _, o = shot(n); u = (n - a) / max(1, b - a); tr = o.get('travel'); e = go(n, *tr) if tr else u; s0, s1 = pair(o['s']); s = lerp(s0, s1, e) * (1 if tr else 1 - .022 * np.exp(-(n - a) / 3.2)); px = lerp(*pair(o.get('px', 540)), e); tx = lerp(*pair(o.get('tx', 0.)), e if tr else u); f = o.get('fall'); tilt = lerp(*pair(o.get('tilt', 0.)), go(n, *f) if f else u)
    base = o.get('low', 868 + (s0 - WIDE) * 330 + DROP * s0); fy = base - (DROP + 400) * s0; table = fy + (base - fy) * s / s0 - tilt; tz = Z.HE * (1 - WIDE / s); return dict(s=s, px=px, tx=tx, tz=tz, tilt=tilt, table=table, face=(px, fy - tilt), dx=px - 540, dy=-tilt)
# ---------------------------------------------------------------- words, graphics
def quiet(n, a, b, text, **k): return [N.quiet((n - a) / F, (b - a) / F, text, **{**dict(cap=54, cy=1060, power=.55, nin=5), **k})] if a <= n < b else []
def big(n, a, b, fn, *v, **k): return [fn((n - a) / F, (b - a) / F, *v, **k)] if a <= n < b else []
def stand(l, y, k=.34, fade=150.):
    """puts a piece down on the line y, whatever its height"""
    a = np.nonzero((l['rgba'][..., 3] > .75).sum(1) > 12)[0]
    if len(a) and abs(int(y) - a[-1] - 1) > 0:
        d = int(y) - int(a[-1]) - 1; l['rgba'], l['glow'] = (np.roll(l[q], d, 0) for q in ('rgba', 'glow')); l['light'] = np.roll(l['light'], round(d / 8), 0)
    """what stands on the table shows in the table: the piece upside down under its foot line y, weaker and softer with the way down"""
    r = l['rgba']; y = int(round(y)); h = min(H - y, y, 420); m = r[y - h:y][::-1].copy(); t = np.arange(h, dtype=np.float32)[:, None, None]; a, b = Z.disc(m, 2.), Z.disc(m, 9.); q = np.clip(t / 110, 0, 1); m = (a * (1 - q) + b * q) * k * np.exp(-t / fade); r[y:y + h] = m * (1 - r[y:y + h, :, 3:]) + r[y:y + h]; l['box'] = (0, 0, W, H); return l
def rack(l, r):
    """a piece that is not in focus yet: the true disc of the lens"""
    if r > .6: a = Z.disc(l['rgba'], r); g = np.where(l['rgba'][..., 3:] > .5, l['rgba'][..., :3] * .55, l['glow']); l['glow'] = Z.disc(g, r) * (1 - a[..., 3:]); l['rgba'] = a; l['box'] = (0, 0, W, H)
    return l
@functools.lru_cache(2)
def tunnel(n):
    """forty thin frames of light, one behind the other, 2.3 to 22 metres behind the lens; they come on one after another, his 30 and his 40 on time"""
    c = camera(n); xv = 806 + c['tx'] * Z.PXM * .30; yv, yc = 585., 800.; lit = np.interp(n, (398, 408, 421, 427, 433), (0., 10., 30., 30.9, 40.)); z = c['tz']; A = N.Sheet((0, 0, W, H)); G_ = N.Sheet((0, 0, W, H)); run = (n - 440) * 1.25
    for i in range(39, -1, -1):
        d = 2.25 * 1.0605 ** i - z * .9; on = N.ease((lit - i) / 1.6); q = Z.HE / d; x, y = xv + (c['px'] - xv) * q, yv + (yc - yv) * q; w, h = 1.02 * Z.PXM / d, 1.86 * Z.PXM / d; haze = np.exp(-d / 34.); wave = np.exp(-((i - run) / 2.2) ** 2) if n >= 440 else 0.
        new = np.exp(-max(0., lit - i - 1) / 2.4) if on > 0 else 0.; b = (.075 + .925 * on * (.62 + .38 * new + .38 * wave)) * haze; lw = max(1.5, .0056 * Z.PXM / d); col = (222, 234, 255) if i not in (29, 39) else (255, 255, 255); b *= 1.35 if i in (29, 39) and on > 0 else 1
        R = N.rrect(x - w / 2, y - h / 2, w, h, .03 * Z.PXM / d); A.cv.drawRRect(R, N.paint((5, 8, 14), .040 * haze)); A.cv.drawRRect(R, N.paint(col, min(1., b * 1.4), stroke=lw)); on > .02 and G_.cv.drawRRect(R, N.paint((150, 190, 255), min(1., b), stroke=lw * 2.6))
    k = int(lit); k > 0 and lit < 39.9 and N.txt(A.cv, str(k), xv + (c['px'] - xv) * .07, 604, 38, 'ui', (235, 242, 255), .85, 'c')
    r = A.pix(); g = G_.pix(); E = N.lin(np.clip(g[..., :3], 0, 1)); gl, li = N.shine(E, 0, 0, 2.3, 1.5, 3.2); return dict(rgba=r, glow=gl, light=li, z='back', box=(0, 0, W, H))
def paper_stub(n, c):
    """stands in for the contract on the table until the 3D picture is there: a white sheet in true perspective, out of focus towards us"""
    import skia; y0 = c['table'] + 70; A = N.Sheet((0, 0, W, H)); p = skia.Path(); [p.moveTo(*v) if i == 0 else p.lineTo(*v) for i, v in enumerate(((330, y0), (790, y0), (960, y0 + 560), (150, y0 + 560)))]; p.close(); A.cv.drawPath(p, N.paint(a=1, shader=N.grad((0, y0), (0, y0 + 560), [(0, (205, 204, 200), 1), (1, (120, 120, 122), 1)]))); r = Z.disc(A.pix(), 7.); m = np.zeros((H // 8, W // 8, 3), np.float32); m[int(y0 / 8) - 6:, 30:105] = .9; return dict(rgba=r, light=cv2.GaussianBlur(m, (0, 0), 16) * .9, z='front', box=(0, 0, W, H))
def words(n, c):
    L = []; dep = lambda d: 540 + c['dx'] + c['tx'] * Z.PXM * (1 / (Z.HE - c['tz']) - 1 / (d - c['tz']))                  # where something stands that is d metres away
    # 2  the word stands behind his head, in the red room
    L += big(n, 49, 68, N.caption, 'SCAM.', tone='hot', key='SCAM.', face='black', cap=286, width=1010, cx=536, cy=432, inn='press', nin=4, out='cut', z='back', power=1.2, spill=1.5, lead=0); L += quiet(n, 34, 68, 'what most people|who teach this say', cap=44, cy=1330, out='cut')
    # 3  but: my first ever deal
    L += quiet(n, 72, 97, 'my first ever deal', cap=62, cy=1130)
    if 97 <= n < 135: L += [stand(N.title((n - 97) / F, 38 / F, '100%', 'VENDOR FINANCE', tone='green', hot=0, width=800, caps=(250, 112), gap=18, cy=1352, inn='mosaic', nin=5, out='cut', shadow=.45), c['table'] + 52)]
    L += quiet(n, 180, 205, 'for myself', cap=62, cy=1110)
    # 5  the word has its place in the room: 2.6 m away, the camera travels past it
    L += quiet(n, 212, 250, "as someone who's literally", cap=50, cy=1120)
    if 252 <= n < 279: L += [N.caption((n - 252) / F, 27 / F, 'DONE', tone='green', key='DONE', face='black', cap=250, width=930, cx=540 + dep(2.6) - 540 - (camera(270)['tx'] * Z.PXM * (1 / (Z.HE - camera(270)['tz']) - 1 / (2.6 - camera(270)['tz'])) + camera(270)['dx']), cy=330, inn='fade', nin=4, z='back', power=1.1, spill=1.5)]; rack(L[-1], 26 * (1 - go(n, 250, 262))); L += quiet(n, 260, 279, 'the deals', cap=62, cy=1120)
    L += quiet(n, 283, 303, 'most acquirers', cap=62, cy=1100 - c['tilt'])
    if 306 <= n < 341: L += [N.caption((n - 306) / F, 35 / F, 'WHO SIGNS|THIS?', cap=92, cy=560, inn='drift', nin=9, out='fade', power=.7)]
    L += quiet(n, 374, 395, 'my billionaire mentor', key='billionaire', tone='blue', cap=60, cy=1130)
    # 8  forty years
    if 395 <= n < 476:
        L += [tunnel(n)]
        for a, b, s in ((422, 431, '30'), (431, 476, '40')):
            if a <= n < b: L += [stand(N.caption((n - a) / F, (b - a) / F, s, tone='white', cap=250, width=700, face='black', cx=752, cy=1322 + (c['table'] - 1385) * .5, inn='mosaic' if s == '30' else 'press', nin=3 if s == '30' else 4, out='cut' if s == '30' else 'fade', power=.9), 1449 + (c['table'] - 1385) * .5, .2)]
        L += quiet(n, 441, 476, 'years in|corporate finance', cap=42, cx=752, cy=1545, lead=.4)
    if 476 <= n < 519: L += [paper_stub(n, c)]
    L += quiet(n, 488, 517, 'check out the deal', cap=60, cy=c['table'] - 440)
    L += quiet(n, 546, 561, 'amazing.', cap=84, cy=1150, face='hand', inn='letters', nin=8)
    L += quiet(n, 577, 612, "never seen someone", cap=56, cy=1265); L += quiet(n, 613, 638, 'pull off a deal like you.', cap=56, cy=1265)
    L += quiet(n, 670, 686, 'people who are', cap=60, cy=1090, out='cut'); L += quiet(n, 686, 705, 'people who are|motivated to sell', key='motivated to sell', tone='green', cap=60, cy=1090)
    L += quiet(n, 746, 755, 'happy to accept', cap=60, cy=1110)
    L += quiet(n, 806, 830, 'only these types|of people will accept', cap=56, cy=1120)
    # small and quiet over the 3D pictures, for everybody who watches without sound
    L += quiet(n, 159, 176, 'cash, straight away', cap=46, cy=1540); L += quiet(n, 642, 661, 'that says something.', cap=56, cy=1110); L += quiet(n, 706, 733, 'outside of financial gain', cap=46, cy=1540); L += quiet(n, 764, 800, 'money over time', cap=50, cy=1540); L += quiet(n, 844, 866, 'no money down', cap=50, cy=1540)
    return L
# ---------------------------------------------------------------- frames
def hero(n, name):
    p = f'{LF}/hero/{name}/{n:05d}.png'
    if os.path.exists(p): a = cv2.imread(p, -1); a = a.astype(np.float32) / (65535. if a.dtype == np.uint16 else 255.); return cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC) if a.shape[:2] != (H, W) else a
    y = np.linspace(.20, .10, H, dtype=np.float32)[:, None, None]; o = np.repeat(np.repeat(y, W, 1), 3, 2); q = (o * 255).astype(np.uint8).copy(); cv2.rectangle(q, (60, 60), (W - 60, H - 60), (90, 90, 90), 3); [cv2.putText(q, s, (110, 1080 + 90 * i), cv2.FONT_HERSHEY_SIMPLEX, 1.9 - .7 * (i > 0), (190, 190, 190), 4 - 2 * (i > 0), cv2.LINE_AA) for i, s in enumerate((name.upper() + '  (3D)', f'frame {n}', {0: 'stamp falls: IMPOSSIBLE', 135: 'six drums lock', 303: 'glide to the empty line' if n < 340 else 'contract slides to us', 705: 'the shop, lights on', 755: 'one light a beat', 830: 'the pen signs, shadow grows'}.get(shot(n)[1], '')))]; return q.astype(np.float32) / 255
def him(n):
    f = P.SRC[n]
    if not os.path.exists(C.files(f)[1]): assert os.environ.get('LOOSE'), f'no cut-out for frame {f}'; f = min((int(os.path.basename(x)[:5]) for x in glob.glob(os.path.dirname(C.files(0)[1]) + '/?????.png')), key=lambda q: abs(q - f)); return nape(C.read(f), f), float(np.nanmean(_fc[f][C.OVAL, 0]))
    return nape(C.read(f), f), float(PX[n])
from r_pro_impossible import nape
def frame(n, w=True):
    n = int(n); i, a, b, kind, o = shot(n); c = camera(n) if kind == 'him' else dict(dx=0, tx=0, tz=0, tilt=0, table=1400); L = [l for l in (words(n, c) if w else []) if l]
    if kind == 'hero':
        O = hero(n, o['name']).copy(); [S.over(O, l) for l in L]; return S.finish(O, n)
    m = S.MOOD[o['mood']] if isinstance(o['mood'], str) else o['mood']; wv = o.get('wave'); wave = None
    if wv: wave = dict(to=wv[1], r=(n - wv[0]) * wv[3], o=wv[2], w=460., deep=1.3)
    if wv and wave['r'] < -300: wave = None
    tint = np.float32(o.get('tint', (1., 1., 1.)))
    if wv and i == 2: q = go(n, 70, 84); tint = tint * (np.float32((1.0, .86, .84)) * (1 - q) + q)
    dark = 1.
    if o.get('breath'): dark = lerp(.62, .075, go(n, 527, 535)) if n < 544 else lerp(.075, 1., go(n, 543, 552)); m = {k: (v * dark if k in ('city', 'sky', 'warm', 'lamp', 'soft', 'glow') else v) for k, v in m.items()}; tint = tint * dark * (np.float32((.86, .94, 1.06)) if n < 544 else np.float32((1.04, .98, .92)))
    if o.get('dark'): q = 1 - .85 * go(n, *o['dark']); tint = tint * q; m = dict(m, ex=m.get('ex', 1.) * q); wave = dict(wave, to=dict(wave['to'], ex=wave['to'].get('ex', 1.) * q)) if wave else None
    R = Z.room(m, c, wave); (Fg, al, of), px = him(n)
    return S.frame((Fg, al, (px * C.S - of[0], 2160 * C.S - of[1])), L, mood=m, s=c['s'], x=c['px'], y=c['table'] + 6, table=c['table'], n=n, face=c['face'], roompic=R, rim=o.get('rim', .9), soft=float(np.interp(n, *zip(*o['soft']))) if 'soft' in o else 0., gloss=o.get('gloss', 1.), tint=tuple(float(v) for v in tint))
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'still': k = float(os.environ.get('K', 1)); I = [frame(int(x)) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack([cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else i for i in I]), [cv2.IMWRITE_JPEG_QUALITY, 95])
    elif m == 'strip':
        a, b, c, w = map(int, sys.argv[3:7]); O = []
        for x in np.linspace(a, b, c).round().astype(int): i = cv2.resize(frame(x), (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(i, str(x), (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); O.append(i)
        O += [O[0] * 0] * (-len(O) % w); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + w]) for i in range(0, len(O), w)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    elif m == 'part':
        W_, k = map(int, sys.argv[2].split('/')); d = LF + '/pro2'; os.makedirs(d, exist_ok=True)
        for a in list(range(0, P.N, 48))[W_::k]:
            p = f'{d}/{a:05d}.mp4'
            if os.path.exists(p): continue
            e = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '24000/1001', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-threads', '1', '-g', '48', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', p + '.t.mp4'], stdin=sp.PIPE)
            for i in range(a, min(P.N, a + 48)): e.stdin.write(frame(i).tobytes())
            e.stdin.close(); assert e.wait() == 0; os.replace(p + '.t.mp4', p); print(a, flush=True)
    elif m == 'join':
        import json; d = LF + '/pro2'; l = d + '/l.txt'; open(l, 'w').write(''.join(f"file '{d}/{a:05d}.mp4'\n" for a in range(0, P.N, 48))); P.voice(d + '/v.wav'); r = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', d + '/v.wav', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i'])
        sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', d + '/v.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{P.N / F:.5f}', sys.argv[2]], check=True)
