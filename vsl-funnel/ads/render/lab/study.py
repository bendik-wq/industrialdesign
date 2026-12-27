"""The study at night: one desk, one lamp, two walnut panels that part and shut, shelves with a hidden light, a cold city behind glass; him in front of it, letters that are things in the room. Everything in linear light; captions are the only layer on top. How-to: study.md
    R = room(st, cam)            what stands behind him, linear, output size. st = state of the light (see STATE), cam = dict(tx, tz, dx)
    P = stage(R, him, cam, ...)  him and the desk in front of it, still linear
    O = develop(P, n, captions)  tone curve, captions, grain, 8 bit
Places in pixels of the 1080 x 1920 layout with the camera at rest (camera 1.05 m high, 2787 pixels a metre at one metre); OUT=2 draws the same at 2160 x 3840. Layers of the 3D bench ($CLUB/NAME.exr, club_room.py) are used where they are there; what is missing is painted here."""
import functools, os
import cv2, numpy as np, skia
import studio as S, studio_deep as Z, neon as N
Q = S.Q; W, H = 1080, 1920; OW, OH = W * Q, H * Q; PXM = 1742 * 1.6; HE = 1.6; LF = os.environ['LF']; CLUB = os.environ.get('CLUB', LF + '/tmp/club'); lerp = N.lerp; LUM = S.LUM; G = S.G
D = dict(back=600., shelf=3.0, post=2.95, panel=2.60, lamp=2.30); JOINT = 540.; LAMP = (-.363, 1.332, 2.30); DESK = (1.45, .817)          # metres: lamp (side, up, away), desk (far edge, height)
CX0, CY0, CW0, CH0 = -405., -120., 1890., 2160.                        # what a layer of the bench covers
def hx(s): return S.lin(np.float32([int(s[i:i + 2], 16) for i in (5, 3, 1)]) / 255)
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
IVORY = np.float32((224, 234, 238)) / 255                              # BGR, display
@functools.lru_cache(1)
def bench():
    """the room of the 3D bench (club_room.py), if its layers are there"""
    if os.environ.get('PAINTED') or not all(os.path.exists(f'{CLUB}/{n}') for n in ('shelf_strip.exr', 'shelf_lamp.exr', 'shelf_soft.exr', 'lamp_on.exr', 'lamp_soft.exr', 'panel_lamp.exr', 'panel_gloss.exr', 'city.npy', 'windows.npy', 'veneer0_col.npy', 'veneer0_rel.npy')): return None
    import club_room; return club_room
# ---------------------------------------------------------------- noise, wood
def rnd(seed): return np.random.default_rng(seed)
def field(h, w, sy, sx, seed):
    """soft noise, mean 0, deviation 1; sy, sx = size of its spots in pixels"""
    ky, kx = max(1, int(sy / 2.5)), max(1, int(sx / 2.5)); a = rnd(seed).standard_normal((h // ky + 8, w // kx + 8)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), sigmaX=max(.3, sx / kx), sigmaY=max(.3, sy / ky)); a = cv2.resize(a, ((w // kx + 8) * kx, (h // ky + 8) * ky), interpolation=cv2.INTER_CUBIC)[:h, :w]; return (a - a.mean()) / a.std()
def line_noise(n, step, seed): return np.interp(np.arange(n), np.arange(0, n + 2 * step, step), rnd(seed).standard_normal(len(np.arange(0, n + 2 * step, step)))).astype(np.float32)
@functools.lru_cache(8)
def leaf(wm, hm, ppm, seed, arch=1.):
    """one leaf of crown cut walnut, wm x hm metres: year rings that run up into an arch, darker late wood, pores, the silk of the fibres -> factor on the mean colour, linear, BGR"""
    w, h = int(round(wm * ppm)), int(round(hm * ppm)); z = np.arange(h, dtype=np.float32)[:, None] / ppm; x = np.arange(w, dtype=np.float32)[None] / ppm; sz = int(.16 * ppm)
    a = cv2.GaussianBlur(line_noise(h, sz, seed)[:, None], (1, 0) if False else (0, 0), sz / 3.); b = cv2.GaussianBlur(line_noise(h, sz, seed + 1)[:, None], (0, 0), sz / 3.)
    R = np.hypot(x - wm + .016 * a, .035 + .060 * z * arch + .012 * b) / .0052 + .55 * field(h, w, .10 * ppm, .018 * ppm, seed + 2) + .12 * field(h, w, .05 * ppm, .0016 * ppm, seed + 3)
    i = np.floor(R).astype(int); f = (R - i).astype(np.float32); st = (.45 + .75 * rnd(seed + 4).random(4096)).astype(np.float32)[np.clip(i, 0, 4095)]; late = np.exp(-(1 - f) / .16) + .35 * f - .30; o = 1 - .36 * st * late
    o *= 1 + .055 * field(h, w, .030 * ppm, .0006 * ppm + .3, seed + 5) + .060 * field(h, w, .012 * ppm, .050 * ppm, seed + 6) * .8 + .05 * field(h, w, .35 * ppm, .06 * ppm, seed + 7)      # fibre, silk across the grain, cloudy
    p = (rnd(seed + 8).random((h, w)) > 1 - 2.2e6 / ppm ** 2 * .55).astype(np.float32); p = cv2.GaussianBlur(p, (0, 0), sigmaX=max(.32, .00016 * ppm), sigmaY=.0032 * ppm); p = np.clip(p / (p.max() * .55 + 1e-6), 0, 1); o *= 1 - .42 * p * (.6 + .4 * np.clip(late, 0, 1))
    o = np.clip(o, .25, 1.7)[..., None]; return (o ** np.float32((1.28, 1.10, .92))).astype(np.float32)
WALNUT = hx('#3A2417')
@functools.lru_cache(2)
def panel_tex(side):
    """one panel, .90 x 1.80 m, as it hangs (left panel: joint at the right end) -> (light it gives back, linear BGR, pixels a metre). The veneer of the bench (club_room.py) if it is there, else three painted leaves, each the mirror of its neighbour"""
    f = f'{CLUB}/veneer{int(side > 0)}_col.npy'
    if os.path.exists(f):
        a = np.load(f).astype(np.float32); a = cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) if Q == 1 else a; return a * (WALNUT @ LUM / (a[::8, ::8].mean((0, 1)) @ LUM)), 2500. / (2 if Q == 1 else 1)
    ppm = 1250 * Q; l = leaf(.30, 1.80, ppm, 21); t = np.concatenate([l[:, ::-1], l, l[:, ::-1]], 1) if side < 0 else np.concatenate([l[:, ::-1], l, l[:, ::-1]], 1) * .965
    if side > 0: t = np.roll(t, int(.003 * ppm), 0)
    t = (t * WALNUT).astype(np.float32); return (t if side > 0 else t[:, ::-1]), float(ppm)
@functools.lru_cache(1)
def desk_tex():
    """the desk top, 1.8 m wide, 1.0 m deep, grain from side to side, polished nearly black walnut"""
    if bench(): ppm = 1250. * Q; l = np.load(f'{CLUB}/veneer1_col.npy').astype(np.float32); l = cv2.resize(l, None, fx=ppm / 2500, fy=ppm / 2500, interpolation=cv2.INTER_AREA) if ppm < 2500 else l; return (l / l[::8, ::8].mean((0, 1))).transpose(1, 0, 2), ppm       # .9 m deep, the grain runs from side to side
    ppm = 1500 * Q; l = leaf(.50, 1.80, ppm, 57, .35).transpose(1, 0, 2); return np.concatenate([l, l[::-1]], 0) * (1 + .05 * field(2 * l.shape[0], l.shape[1], .1 * ppm, .5 * ppm, 5))[..., None], ppm
# ---------------------------------------------------------------- letters
def mask(text, face, cap, x, base, track=0., align='c', grow=0):
    """letters as a picture of 0..1 at output size: -> (alpha, y0, x0). x = middle, left or right end of the ink, base = foot of the capitals (layout pixels)"""
    p, w = N.word(text, face, float(cap), float(track)); x0 = x - (w / 2 if align == 'c' else w if align == 'r' else 0); b = p.computeTightBounds(); s = N.Sheet((x0 - 40 - grow, base + b.top() - 40 - grow, x0 + w + 40 + grow, base + b.bottom() + 40 + grow)); s.cv.save(); s.cv.translate(x0, base); s.cv.drawPath(p, N.paint((255, 255, 255), 1.)); s.cv.restore(); return s.pix()[..., 3], s.y0 * Q, s.x0 * Q
def width(text, face, cap, track=0.): return N.word(text, face, float(cap), float(track))[1]
def full(m):
    """a letter picture on the whole frame"""
    a, y, x = m; o = np.zeros((OH, OW), np.float32); N._paste(o, a, x, y); return o
def soaked(m, p, seed=3):
    """ink that arrives from left to right and by the fibre, p 0..1 (1 = all there)"""
    a, y, x = m
    if p >= 1: return m
    ys, xs = np.nonzero(a > .02)
    if p <= 0 or not len(xs): return a * 0, y, x
    h, w = a.shape; u = np.clip((np.arange(w, dtype=np.float32) - xs.min()) / max(1, xs.max() - xs.min()), 0, 1)[None]; ht = max(1., np.ptp(ys)); f_ = min(1., ht / (70. * Q)); t = (.95 - .20 * f_) * u + .20 * f_ * np.clip(.5 + .25 * field(h, w, 9 * Q, 9 * Q, seed), 0, 1) + .05 * np.clip(.5 + .25 * field(h, w, 2 * Q, 7 * Q, seed + 1), 0, 1); return a * sm((p * 1.12 - t) / .06), y, x
# ---------------------------------------------------------------- geometry
def seat(d, cam):
    """depth d -> (k, sx, sy): frame = 540 + (x - 540) k + sx, 760 + (y - 760) k + sy"""
    tz, tx = float(cam.get('tz', 0.)), float(cam.get('tx', 0.)); return d / (d - tz), tx * PXM * (1 / (HE - tz) - 1 / (d - tz)) + float(cam.get('dx', 0.)), float(cam.get('dy', 0.))
def px(X, d): return 540 + PXM * X / d
def py(z, d): return 960 - PXM * (z - 1.05) / d
def lay(P, d, cam, sc, x0=CX0, y0=CY0, off=0., border=cv2.BORDER_REPLICATE):
    """a layer picture (sc of its pixels a layout pixel, corner x0, y0) at its depth in the frame"""
    k, sx, sy = seat(d, cam); M = S.place_(k / sc, 540 + (x0 - 540) * k + sx + off, 760 + (y0 - 760) * k + sy); return cv2.warpAffine(P, M, (OW, OH), flags=cv2.INTER_LINEAR if k / sc * Q <= 1.01 else cv2.INTER_CUBIC, borderMode=border)
def grid(q=4):
    """middle of every q-th output pixel in layout pixels"""
    return np.mgrid[0:H // q, 0:W // q].astype(np.float32) * q + (q - 1) / 2
def up(a): return cv2.resize(a, (OW, OH), interpolation=cv2.INTER_CUBIC)
def disc(P, r): return Z.disc(P, r)
# ---------------------------------------------------------------- layers: from the bench, or painted
_L = {}
def exr(name):
    p = f'{CLUB}/{name}.exr'
    if not os.path.exists(p): return None
    import OpenEXR; c = OpenEXR.File(p).channels(); k = 'RGBA' if 'RGBA' in c else 'RGB'; a = c[k].pixels.astype(np.float32); return np.dstack([a[..., 2::-1], a[..., 3:]]) if k == 'RGBA' else a[..., 2::-1]
def layer(name):
    """-> (light BGR, alpha or None, pixels a layout pixel, is it real)"""
    if name not in _L:
        a = exr(name); _L[name] = (a[..., :3].copy(), a[..., 3].copy() if a.shape[2] == 4 else None, a.shape[1] / CW0, True) if a is not None else (*PAINT[name](), False)
    return _L[name]
def _shelves():
    """board after board of cloth spines, nearly black; the light sits hidden under the front of each board and falls down the spines. -> per light a picture, one alpha"""
    if 'sh' in _L: return _L['sh']
    r = rnd(77); w, h = int(CW0), int(CH0); alb = np.zeros((h, w, 3), np.float32) + hx('#0B0705'); dep = np.zeros((h, w), np.float32); strip = np.zeros((h, w), np.float32); Yb = [-40 + 190 * i for i in range(12)]; cl = [hx(c) for c in ('#241C1A', '#2A1614', '#1A1E28', '#221F1C', '#1C1512', '#2B2320', '#171A1F')]
    for yb in Yb:                                                       # yb = under side of the board (room pixels); books stand 190 below on the next one
        y0 = int(yb - CY0); y1 = y0 + 190 - 17; x = 0
        while x < w:
            bw = int(r.uniform(14, 33)); hh = int(r.uniform(146, 170)); q = slice(max(0, y1 - hh), max(0, y1)), slice(x, min(w, x + bw)); x += bw
            if r.random() < .10 or y1 <= 0: continue
            n = q[1].stop - q[1].start; u = (np.arange(n) + .5) / n * 2 - 1; c = cl[r.integers(0, len(cl))] * r.uniform(.6, 1.5); alb[q] = c * (np.sqrt(np.clip(1 - u ** 2 * .82, .05, 1)) * r.uniform(.8, 1.1))[None, :, None].astype(np.float32); dep[q] = r.uniform(.55, 1.)
            if r.random() < .55: yy = q[0].start + int(hh * r.uniform(.12, .22)); alb[max(0, yy):max(0, yy + 2), q[1]] *= 1.7                       # a raised band
            if r.random() < .4: yy = q[0].start + int(hh * r.uniform(.74, .86)); alb[max(0, yy):max(0, yy + 2), q[1]] *= .5
        yy = np.arange(h, dtype=np.float32)[:, None] - y0; s = np.where((yy >= 0) & (yy < 173), np.exp(-yy / 24.) * .9 + .16 * np.exp(-yy / 90.), 0.); strip = np.maximum(strip, s * (1 + .10 * np.sin(np.arange(w) / 170. + yb))[None]); b0 = slice(max(0, y0 - 17), max(0, y0)); alb[b0] = hx('#1E120B') * .8; strip[b0] = .012
    strip = strip * (.25 + .75 * dep + .15); warm = hx('#FFC98A'); e = strip[..., None] * warm * (alb / .02); X = np.arange(w, dtype=np.float32) + CX0; Yr = np.arange(h, dtype=np.float32)[:, None] + CY0
    lamp = np.exp(-(np.hypot((X[None] - 60) * 1., (Yr - 760) * .9) / 420) ** 1.3)[..., None] * hx('#FFC28A') * alb * 6; soft = alb * .5 * np.float32((1.2, 1., .85)); A = np.float32((X < 590))[None].repeat(h, 0); m = (X >= 500) & (X < 590); post = leaf(.12, 2.4, 900, 91)[:h, :90]
    for P_, g in ((e, .10), (lamp, 3.), (soft, .7)): P_[:, m] = post * hx('#22140C') * g * (.35 + .65 * np.linspace(1, .2, 90))[None, :, None] * (np.exp(-((Yr - 700) / 620) ** 2)[..., None] if g == 3. else 1.) * (.10 if g != .7 else 1.)
    d = lambda P_: disc(P_ * A[..., None], 9.); _L['sh'] = {k: v.astype(np.float32) for k, v in dict(strip=d(e), lamp=d(lamp), soft=d(soft), a=disc(A, 9.)).items()}; return _L['sh']
def _city():
    """night glass: deep blue, four towers, thirty lit rooms out of focus, far lights low down"""
    r = rnd(12); w, h = int(CW0), int(CH0); y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; P = (hx('#0B1220') * (1 - y) + hx('#17305A') * y ** 1.4 * 1.05).repeat(w, 1); pt = np.zeros((h, w, 3), np.float32); c = lambda x, y: (int(x - CX0), int(y - CY0)); wm, cd = hx('#F2B47A'), hx('#C4D2EA')
    for (x0, x1, t) in ((430, 560, 610), (610, 722, 430), (735, 852, 300), (865, 962, 540), (970, 1100, 380), (1110, 1260, 470), (1275, 1420, 330)):
        a, b = c(x0, t); x2 = int(x1 - CX0); P[b:, a:x2] = hx('#0A101B') * r.uniform(.8, 1.25); P[b:b + 3, a:x2] *= 2.2; cw, ch = 27, 34; nx = (x1 - x0 - 12) // cw
        for i in range((1500 - t) // ch):
            P[b + i * ch:b + i * ch + 4, a:x2] *= 1.35
            for j in range(nx):
                u, v = a + 9 + j * cw, b + 14 + i * ch; P[v:v + 22, u:u + 18] = hx('#0E1828') * r.uniform(.5, 1.6)
                if r.random() < .17 and i < 24: col = (wm if r.random() < .76 else cd) * r.uniform(.16, .62); g = np.linspace(1.15, .55, 22)[:, None, None]; P[v:v + 22, u:u + 18] = col * g; r.random() < .5 and cv2.circle(pt, (u + int(r.uniform(4, 14)), v + int(r.uniform(3, 10))), 2, tuple(float(q) for q in col * r.uniform(9, 22)), -1)
    for _ in range(260): u = r.integers(300, 1889); v = int(1170 + abs(r.normal(0, 150))); v < h and cv2.circle(pt, (int(u), v), 1, tuple(float(q) for q in (wm if r.random() < .7 else cd) * r.lognormal(1.2, .7)), -1)
    return disc(P, 8.) + disc(pt, 10.), None, 1.
def _lamp(lit):
    """black shade, its ivory inside seen a little from below, a thin stem"""
    k = 2; w, h = int(CW0 * k), int(CH0 * k); x, y, r1, r0, hh = 100., 640., 103., 54., 79.; s = skia.Surface.MakeRaster(skia.ImageInfo.MakeA8(w, h)); f = lambda: np.asarray(s.toarray(colorType=skia.kAlpha_8_ColorType)).reshape(h, w).astype(np.float32) / 255
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32) / k + CX0, np.arange(h, dtype=np.float32) / k + CY0); t = np.clip((Y - (y - hh)) / hh, 0, 1); half = r0 + (r1 - r0) * t; sh = ((Y >= y - hh) & (Y <= y) & (np.abs(X - x) <= half)) | (((X - x) / r1) ** 2 + ((Y - y) / 12.5) ** 2 <= 1); inn = (((X - x) / (r1 - 3)) ** 2 + ((Y - y) / 11.) ** 2 <= 1); stem = (np.abs(X - x) < 5.5) & (Y > y) & (Y < 1700); foot = (((X - x) / 95) ** 2 + ((Y - 1700) / 16) ** 2 <= 1)
    A = (sh | stem | foot).astype(np.float32); P = np.zeros((h, w, 3), np.float32); u = np.clip((X - x) / np.maximum(half, 1), -1, 1); body = (.0022 + .010 * np.exp(-((u + .55) / .22) ** 2))[..., None] * np.float32((1.1, 1., .95)); P[sh] = body[sh]; P[stem] = (.003 + .05 * np.exp(-((Y - y) / 160) ** 1.) * (X < x + 2))[..., None].repeat(3, 2)[stem] * hx('#FFD2A0')
    if lit: q = (.30 + .95 * np.exp(-((X - x) / 46) ** 2))[..., None] * hx('#FFDFB4'); P[inn] = q[inn]; rim = sh & (Y > y - 4) & ~inn; P[rim] = .10 * hx('#FFD2A0')
    else: P[inn] = hx('#1a1613')
    return disc(P * A[..., None], 6.5 * k), disc(A, 6.5 * k), float(k)
PAINT = dict(shelf_strip=lambda: (_shelves()['strip'], _shelves()['a'], 1.), shelf_lamp=lambda: (_shelves()['lamp'], _shelves()['a'], 1.), shelf_soft=lambda: (_shelves()['soft'], _shelves()['a'], 1.), back=_city, lamp_on=lambda: _lamp(True), lamp_soft=lambda: _lamp(False))
# ---------------------------------------------------------------- light
def lamplight(X, Zz, d):
    """light of the lamp on a wall that stands d metres away, at (side, up); 1 = straight below the shade. The shade cuts it to an upper and a lower fan with soft edges"""
    dx, dz, dy = X - LAMP[0], Zz - LAMP[1], d - LAMP[2]; rho = np.sqrt(dx ** 2 + dy ** 2); r = np.sqrt(rho ** 2 + dz ** 2); low = sm((-dz / rho - .30) / .34 + .5); high = sm((dz / rho - .82) / .5 + .5) * .55; return dy / r ** 3 * dy ** 2 * (low + high)
WALL_LAMP = 9.
def wall_light(st, cam):
    """what falls on the closed or opening panels, in frame pixels (lamp and red pool stay in the room): factor on the wood, small"""
    pl = layer('panel_lamp') if os.path.exists(f'{CLUB}/panel_lamp.exr') else None; y, x = grid(4); k, sx, sy = seat(D['panel'], cam); xr, yr = 540 + (x - 540 - sx) / k, 760 + (y - 760 - sy) / k; X, Zz = (xr - 540) / PXM * D['panel'], 1.05 - (yr - 960) / PXM * D['panel']; q = np.zeros(x.shape + (3,), np.float32); l = st.get('lamp', 0.) * st.get('wall', 1.)
    if l > 0 and pl: q += l * WALL_LAMP * np.maximum(cv2.resize(lay(pl[0], D['panel'], cam, pl[2]), (W // 4, H // 4), interpolation=cv2.INTER_AREA), 0) / .8 + l * .10 * np.float32((.62, .84, 1.06))
    elif l > 0: q += (l * (5.0 * lamplight(X, Zz, D['panel']) + .42 / (1 + (np.hypot(X - LAMP[0], (Zz - 1.05) * .8) / .52) ** 2)))[..., None] * np.float32((.62, .84, 1.06))
    q += st.get('wall', 1.) * st.get('fill', .10) * np.float32((1.05, 1., .95))
    if st.get('red', 0.) > 0: g = np.exp(-(((xr - 540) / 400) ** 2 + ((yr - 430) / 330) ** 2)) + .10 * np.exp(-(((xr - 540) / 900) ** 2 + ((yr - 600) / 800) ** 2)); q += (st['red'] * g)[..., None] * (np.float32((.005, .006, .050)) / WALNUT)
    return q
def panels(P, st, cam):
    """the panels of the bench with their own light; the joint may slide (off) while the light stays in the room; DONE set into the wood, SCAM. thrown on it"""
    B = bench()
    if B is None: return panels_painted(P, st, cam)
    X = st.get('X', .003); k, sx, sy = seat(D['panel'], cam); pm = PXM / D['panel'] * k; j = JOINT + sx + st.get('off', 0.); w = st.get('wall', 1.); bs = {**B.STATE, 'X': X, 'lamp': st.get('lamp', 0.) * w, 'soft': st.get('soft', 1.) * w, 'red': st.get('red', 0.)}; c2 = {**cam, 'dx': cam.get('dx', 0.) + st.get('off', 0.)}; blur = abs(st.get('dX', 0.)) * pm * .5; n = int(min(18, blur) * Q) | 1; EG = B.light(bs, cam); keep = B.light; B.light = lambda *a: EG
    try: C, A = B.panels_at(bs, c2, blur)
    finally: B.light = keep
    P = P * (1 - A) + C; xs = (np.arange(OW, dtype=np.float32) + .5) / Q; ye = ((np.arange(OH, dtype=np.float32) + .5) / Q)[:, None]; done, scam = st.get('done', 0.), st.get('scam', 0.)
    if done > 0:                                                        # enamel, flush in the wood: its own colour under the same lamp, a dark joint round it, the grain still to be felt, darker under the upper edge
        cap, base = 128., 460.; word = full(mask('DONE', 'claim', cap, j - 21, base)); m = np.zeros_like(word)
        for side in (-1, 1): cut = (xs < j) if side < 0 else (xs >= j); m = np.maximum(m, cv2.warpAffine(np.where(cut[None], word, 0.).astype(np.float32), np.float32([[1, 0, side * X * pm * Q], [0, 1, 0]]), (OW, OH), flags=cv2.INTER_LINEAR))
        g = B.grain(X, c2); sh = lambda dx, dy, a: cv2.warpAffine(a, np.float32([[1, 0, dx * Q], [0, 1, dy * Q]]), (OW, OH)); lo = np.clip(sh(0, 2.8, m) - m, 0, 1); joint = np.clip(cv2.GaussianBlur(m, (0, 0), 1.1 * Q) * 2.2, 0, 1) * (1 - m); under = np.clip(m - cv2.GaussianBlur(sh(1.5, 4, m), (0, 0), 2.2 * Q), 0, 1); hi = np.clip(m - sh(0, 1.2, m), 0, 1)
        if n > 1: m, lo, joint, under, hi, g = (cv2.blur(v, (n, 1)) for v in (m, lo, joint, under, hi, g))
        fall = lerp(1.12, .77, np.clip((xs - 200) / 640, 0, 1))[None, :, None] ** 1.6; body = GREEN * fall * (1 + .36 * (np.clip(g, .4, 1.6) - 1))[..., None] * (1 - .50 * under[..., None]) * (1 + .08 * np.exp(-((ye - (base - cap * .80)) / (cap * .20)) ** 2))[..., None]; P = P * (1 - .90 * np.maximum(lo, joint * .75)[..., None]); P = P * (1 - m[..., None]) + m[..., None] * body * done + (hi * .05 * done)[..., None] * fall
    if scam > 0:                                                        # the accusation: a heavy word of clean red light, the wood round it stays lit: that is what makes it light
        cp, bs_ = st['scam_at']; m = full(mask('SCAM.', 'claimh', cp, 540, bs_)); y8, x8 = grid(8); w8 = width('SCAM.', 'claimh', cp) / 2; dim = np.exp(-(np.maximum(np.abs(y8 - (bs_ - cp / 2)) - cp * .5, 0) / 80) ** 2 - (np.maximum(np.abs(x8 - 540) - w8, 0) / 80) ** 2); P = P * (1 - .12 * scam * up(dim.astype(np.float32)))[..., None]; P = P * (1 - A) + A * B.project(P, m * scam, (1., .024, .033), bs, c2, power=.74, spill=.075)      # only where there is wood: the gap swallows it
    return P
def panels_painted(P, st, cam):
    """the two panels over P, their inner edges, SCAM. (light, stays in the room), DONE (set in the wood, moves with it)"""
    B = bench(); X = st.get('X', .003); k, sx, sy = seat(D['panel'], cam); pm = PXM / D['panel'] * k; j = JOINT + sx + st.get('off', 0.); mot = min(18., abs(st.get('dX', 0.)) * pm * .5) * Q; b0 = 760 + (py(2.25, D['panel']) - 760) * k + sy; xs = (np.arange(OW, dtype=np.float32) + .5) / Q; n = int(mot) | 1; done = st.get('done', 0.); wall = st.get('wall', 1.)
    if B: E, Gl = B.light({**B.STATE, 'lamp': st.get('lamp', 0.) * wall, 'soft': st.get('soft', 1.) * wall, 'red': st.get('red', 0.)}, cam); E = np.maximum(E, 0) * np.float32((1.16, 1.02, .90))
    else: E, Gl = up(wall_light(st, cam)), 0.
    cap = 128.; base = 460.; x_ = j - 21; ye = ((np.arange(OH, dtype=np.float32) + .5) / Q)[:, None]; scam = st.get('scam', 0.); wood = np.zeros((OH, OW, 3), np.float32) if scam > 0 else None
    for side in (-1, 1):
        e = j + side * X * pm; wpx = .90 * pm; x0 = e if side > 0 else e - wpx
        if x0 > W + 40 or x0 + wpx < -40: continue
        if B: c, g = B.wood_tex(int(side > 0)); ppm = c.shape[1] / .90; rel = cv2.warpAffine(g, S.place_(pm / ppm, x0, b0), (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        else: c, ppm = panel_tex(side); rel = None
        I = cv2.warpAffine(c, S.place_(pm / ppm, x0, b0), (OW, OH), flags=cv2.INTER_CUBIC if pm / ppm * Q > .9 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); a = np.clip((xs - e) * side * Q + .5, 0, 1)[None]; C = I * E; m = None
        if rel is not None: dirx = np.tanh((LAMP[0] - (xs - 540 - sx) / pm) / .22)[None, :, None] * (st.get('lamp', 0.) > 0); inner = (xs - e) * side; arris = np.exp(-((inner - 1.6) / 1.) ** 2)[None, :, None]; C = C * (1 + .30 * rel[..., 1:] * dirx + .10 * rel[..., 1:]) + Gl * np.clip(1 + .9 * rel[..., :1] + .30 * rel[..., 1:], .1, 2) + E * arris * .035
        if done > 0:                                                    # enamel, flush in the wood: its own colour under the same lamp, a dark joint below, a hair of light on the upper edge
            word = full(mask('DONE', 'claim', cap, x_, base)); cut = (xs < j) if side < 0 else (xs >= j); m = np.where(cut[None], word, 0.).astype(np.float32); m = cv2.warpAffine(m, np.float32([[1, 0, side * X * pm * Q], [0, 1, 0]]), (OW, OH), flags=cv2.INTER_LINEAR); lo = np.clip(cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, 2.6 * Q]]), (OW, OH)) - m, 0, 1); hi = np.clip(m - cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, 1.2 * Q]]), (OW, OH)), 0, 1)
            fall = lerp(1.12, .77, np.clip((xs - 200) / 640, 0, 1))[None, :, None]; gl = 1 + .09 * np.exp(-((ye - (base - cap * .80)) / (cap * .20)) ** 2)[..., None] - .07 * np.clip((ye - (base - cap * .3)) / (cap * .3), 0, 1)[..., None]; halo = cv2.GaussianBlur(cv2.resize(m, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 6); halo = up(halo)[..., None] * .008 * done; joint = np.clip(cv2.GaussianBlur(m, (0, 0), 1.1 * Q) * 2.2, 0, 1) * (1 - m); under = np.clip(m - cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, 1.5 * Q], [0, 1, 4 * Q]]), (OW, OH)), (0, 0), 2.2 * Q), 0, 1); gr = np.clip((I @ LUM) / (WALNUT @ LUM * .95), .45, 1.5)[..., None]; body = GREEN * fall ** 1.6 * gl * (1 + .34 * (gr - 1)) * (1 - .50 * under[..., None]); C = C * (1 - .90 * np.maximum(lo, joint * .75)[..., None]) + halo * GREEN / GREEN.max(); C = C * (1 - m[..., None]) + m[..., None] * body * done + (hi * .05 * done)[..., None] * fall
        if scam > 0: wood += I * a[..., None]
        if mot > 1: C = cv2.blur(C * a[..., None], (n, 1)); a = cv2.blur(np.repeat(a, 3, 0), (n, 1))[1:2]
        else: C = C * a[..., None]
        # the thick inner edge, 40 mm deep, and the shadow the panel throws on the shelves
        k2, sx2, _ = seat(D['panel'] + .04, cam); e2 = JOINT + sx2 + st.get('off', 0.) + side * X * PXM / (D['panel'] + .04) * k2; ed = np.clip((e - xs) * side * Q + .5, 0, 1) * np.clip((xs - e2) * side * Q + .5, 0, 1); sh = 1 - .55 * np.exp(-np.maximum((e2 - xs) * side, 0) / 26)
        if X > .01: P = P * np.where((xs - e) * side < 0, sh, 1.)[None, :, None].astype(np.float32); P = P * (1 - ed[None, :, None]) + (hx('#0C0705') * .7 * ed[:, None])[None]
        P = P * (1 - a[..., None]) + C
    if X <= .01: g = np.exp(-(np.maximum(np.abs(xs - j) - X * pm, 0) / 1.2) ** 2); P = P * (1 - .95 * g[None, :, None]).astype(np.float32)      # 6 mm of shadow between the two
    if scam > 0:                                                        # light on wood: the wood is in it, the panels move under it, the gap swallows it
        cp, bs = st['scam_at']; m = full(mask('SCAM.', 'claimh', cp, 540, bs)); g = np.clip((bs - ye) / cp, 0, 1)[..., None]; col = 1.42 * (hx('#E22430') * g + hx('#BE1A25') * (1 - g)); m = cv2.GaussianBlur(m, (0, 0), 1.0 * Q); q4 = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA); spill = up(cv2.GaussianBlur(q4, (0, 0), 6) * .026 + cv2.GaussianBlur(q4, (0, 0), 24) * .016); wm = cv2.GaussianBlur(cv2.resize(wood, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 6); rel_ = np.clip(((wood @ LUM) / (up(wm @ LUM) + 1e-4))[..., None], .35, 1.6) ** .62
        if mot > 1: rel_ = cv2.blur(rel_, (n, 1))[..., None]
        on = 1 - np.clip((X * pm - np.abs(xs - j)) * Q + .5, 0, 1)[None, :, None]; on = cv2.blur(np.repeat(on, 3, 0)[..., 0], (n, 1))[1:2, :, None] if mot > 1 else on; y8, x8 = grid(8); w8 = width('SCAM.', 'claimh', cp) / 2; dim = np.exp(-(np.maximum(np.abs(y8 - (bs - cp / 2)) - cp * .55, 0) / 90) ** 2 - (np.maximum(np.abs(x8 - 540) - w8, 0) / 90) ** 2); P = P * (1 - .50 * scam * up(dim.astype(np.float32)))[..., None]; P = P * (1 - .7 * (m[..., None] * on * scam)) + rel_ * on * (col * (m[..., None] * scam) + hx('#C2303A') * (spill[..., None] * scam))
    return P
GREEN = hx('#1E9E5E')
def room(st, cam, tower=None):
    """everything behind him"""
    B = bench(); X = st.get('X', .003); P = np.zeros((OH, OW, 3), np.float32); shown = st.get('show_lamp', 1.) > 0
    if B:                                                               # the order and the numbers of club_room.room(), with the tower of forty windows between city and shelves
        G_ = B.GAIN; q = lambda c, a, d: B.sheet(np.concatenate([c, a], -1), cam, d); smo = B.smooth
        if X > .01:
            w_ = B.paint_('city') * G_['city'] + B.paint_('windows') * (st.get('win', 1.) * G_['win']); l = w_ @ LUM; P = B.sheet(w_ * (st.get('city', 1.) * np.where(l > .14, (.14 + .18 * (1 - np.exp(-np.maximum(l - .14, 0) / .20))) / np.maximum(l, 1e-4), 1.))[..., None], cam, B.D['city'])
            if tower is not None: P = P * (1 - tower[1][..., None]) + tower[0]
            a = np.maximum(B.layer('shelf_strip')[..., 3:], B.layer('shelf_soft')[..., 3:]); v = q(B.layer('shelf_strip')[..., :3] * S.bgr(1., .90, .98) * (st.get('strip', 1.) * G_['strip']) + B.layer('shelf_lamp')[..., :3] * (st.get('lamp', 1.) * G_['shelf_lamp']) + B.layer('shelf_soft')[..., :3] * (st.get('soft', 1.) * G_['shelf_soft']), a, B.D['shelf']); P = P * (1 - np.clip(v[..., 3:], 0, 1)) + np.maximum(v[..., :3], 0)
            k, ax, ay = B.at(cam, B.D['panel']); xx = ((np.arange(OW, dtype=np.float32) + .5) / Q - .5 - ax - st.get('off', 0.)) / k; e2 = PXM / (D['panel'] + .04) * X; rr = np.abs(xx - 540); th = np.clip((rr - e2) * Q + .5, 0, 1)[None, :, None]; P = P * (1 - .5 * smo((rr - (e2 - 30)) / 30))[None, :, None]; P = P * (1 - th) + hx('#0C0705') * .5 * th
        if X < .56 + abs(cam.get('tx', 0.)): P = panels(P, st, cam)
        if shown and (st.get('lamp', 0.) > 0 or X > .01):
            g = st.get('lamp', 0.); v = q(B.layer('lamp_on')[..., :3] * S.bgr(1., 1.02, 1.75) * (g * G_['lamp']) + B.layer('lamp_soft')[..., :3] * (G_['lamp_soft'] * st.get('soft', 1.)), B.layer('lamp_soft')[..., 3:], B.D['lamp']); a = cv2.resize(np.maximum(v[..., :3], 0), (270, 480), interpolation=cv2.INTER_AREA) * S.bgr(1., .74, .62); a = up(cv2.GaussianBlur(a, (0, 0), 5) * .10 + cv2.GaussianBlur(a, (0, 0), 26) * .16); P = (P + .75 * a) * (1 - np.clip(v[..., 3:], 0, 1)) + np.maximum(v[..., :3], 0) + .25 * a
        return np.maximum(P, 0)
    if X > .01:
        b, _, sc, _ = layer('back'); P = lay(b, D['back'], cam, sc) * st.get('city', 1.)
        if tower is not None: P = P * (1 - tower[1][..., None]) + tower[0]
        al = None; q = None
        for k, g in (('shelf_strip', st.get('strip', 1.)), ('shelf_lamp', st.get('lamp', 1.)), ('shelf_soft', st.get('soft', 1.))): l, a, sc, _ = layer(k); al = a if al is None else al; q = l * g if q is None else q + l * g
        P = P * (1 - np.clip(lay(al, D['shelf'], cam, sc), 0, 1))[..., None] + np.maximum(lay(q, D['shelf'], cam, sc), 0)
    if X * PXM / D['panel'] < 760: P = panels(P, st, cam)
    g = st.get('lamp', 0.)
    if shown:
        l1, a, sc, _ = layer('lamp_on'); l0, *_ = layer('lamp_soft'); P = P * (1 - np.clip(lay(a, D['lamp'], cam, sc, border=cv2.BORDER_CONSTANT), 0, 1))[..., None] + np.maximum(lay(l1 * g + l0 * (1 - g) * .3, D['lamp'], cam, sc, border=cv2.BORDER_CONSTANT), 0)
        if g > .02: y, x = grid(8); k, sx, sy = seat(D['lamp'], cam); r = np.hypot(x - (540 + (100 - 540) * k + sx), y - (760 + (644 - 760) * k + sy)); P = P + up(np.float32(.020 * np.exp(-r / 70.) + .0042 * np.exp(-r / 260.))[..., None] * g * hx('#FFC48A'))
    return np.maximum(P, 0)
# ---------------------------------------------------------------- him, desk
def desk(Pbg, X, A, te, cam, st):
    """the desk from its far edge te down: polished walnut under the lamp, it gives back him (from the edge) and the room (deeper, softer), its own grain, the lamp as a long soft streak"""
    tb = int(round(te * Q)); h = OH - tb
    if h <= 0: return np.zeros((0, OW, 3), np.float32), tb
    tz, tx, dx = float(cam.get('tz', 0.)), float(cam.get('tx', 0.)), float(cam.get('dx', 0.)); y = (np.arange(tb, OH, dtype=np.float32) + .5) / Q; dy = np.maximum(y - te, 0); d = tz + (DESK[0] - tz) * (te - 960) / np.maximum(y - 960, 1); d = d[:, None]; x = ((np.arange(OW, dtype=np.float32) + .5) / Q)[None]; u = (x - 540 - dx) * (d - tz) / PXM - tx * 0
    T, ppm = desk_tex(); g = cv2.remap(T, np.float32((u + .9) * ppm), np.repeat(np.float32((DESK[0] - d) * ppm), OW, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    r2 = (u - LAMP[0]) ** 2 + (d - LAMP[2]) ** 2; hz = LAMP[1] - DESK[1]; E = hz / (r2 + hz ** 2) ** 1.5; lamp = st.get('lamp', 0.); body = hx('#3C2618') * np.clip(g, .2, 2.) ** 1.35; P = body * (lamp * .46 * E[..., None] * np.float32((.60, .82, 1.05)) + st.get('fill', .10) * .10 + .010 * st.get('city', 0.) * np.clip((x - 420) / 660, 0, 1)[..., None] * np.float32((2.4, 1.3, .7)))
    P = P + hx('#0A0706') * np.clip(g, .1, 2.2) * (.85 * (1 - .4 * np.clip(dy / 500, 0, 1)))[:, None, None]                                          # never quite black: the grain of the dark wood
    # mirror: him about the edge, the room about a deeper line
    w4 = W // 4; q4 = 4 * Q; h4 = max(2, h // q4)
    def flip(I, about, n):
        i = np.clip(np.round(2 * about * Q / q4 - (tb / q4 + np.arange(n)) - 1).astype(int), 0, I.shape[0] - 1); return I[i]
    Xs = cv2.resize(X, (w4, H // 4), interpolation=cv2.INTER_AREA); As = cv2.resize(A, (w4, H // 4), interpolation=cv2.INTER_AREA); Bs = cv2.resize(Pbg, (w4, H // 4), interpolation=cv2.INTER_AREA); hm, ha = flip(Xs, te, h4), flip(As, te, h4); rm = flip(Bs, (te + 945) / 2 + (te - 945) * .0 + (te - 945) / 2 * .55, h4); mir = rm * (1 - ha[..., None]) + hm
    t = (np.arange(h4) * 4 + 2.)[:, None, None]; bl = [cv2.GaussianBlur(mir, (0, 0), sigmaX=a, sigmaY=b) for a, b in ((.8, 1.), (1.6, 5.5), (3., 12.))]; w1 = np.clip(t / 40, 0, 1); w2 = np.clip((t - 40) / 160, 0, 1); mir = (bl[0] * (1 - w1) + bl[1] * w1) * (1 - w2) + bl[2] * w2; mir *= .31 * (1 - sm(t / 290)) * st.get('mirror', 1.); mir = cv2.resize(mir.astype(np.float32), (OW, h), interpolation=cv2.INTER_CUBIC); P = P + np.maximum(mir, 0) * (.55 + .45 * np.clip(g, .4, 1.5))
    if lamp > 0:                                                        # the lamp itself in the polish: a long streak, broken by the grain
        k, sx, sy = seat(LAMP[2], cam); xl = 540 + (100 - 540) * k + sx; yl = 960 + PXM * (1.05 - (2 * DESK[1] - LAMP[1])) / (LAMP[2] - tz); s = np.exp(-((x - xl) / 58) ** 2 - np.maximum(yl - y[:, None], 0) / 175.) + .30 * np.exp(-((x - xl) / 150) ** 2 - np.maximum(yl - y[:, None], 0) / 260.); P = P + (lamp * .085 * s * (1 - .80 * np.clip(cv2.resize(cv2.GaussianBlur(ha, (0, 0), sigmaX=16, sigmaY=26), (OW, h), interpolation=cv2.INTER_CUBIC), 0, 1)))[..., None] * hx('#FFCB9C') * (.35 + .65 * np.clip(g, .3, 1.6) ** 1.5)
    # the far edge catches the lamp, not where his arms lie on it
    free = 1 - cv2.resize(cv2.GaussianBlur(As[max(0, int(te / 4) - 6):int(te / 4)].mean(0, keepdims=True), (0, 0), sigmaX=3, sigmaY=.01), (OW, 1)); ex = np.exp(-np.abs(x - 100) / 620); P += (np.exp(-((dy - 1.4) / 1.5) ** 2)[:, None] * free * (.05 + .95 * lamp * ex))[..., None] * hx('#6B4630') * .55 * st.get('streak', 1.)
    return P, tb
def stage(R, him, cam, te, x, foot, s, cs, st, face, exposure=1., contact=.42, wrap=.38, letters=None):
    """R = room; him = (F uint8, alpha, (fx, fy)): pixel of the cut-out that lands on (x, foot); s = layout pixels a pixel of the 4K take; exposure = his light; letters = function(P, te, tb) for things that stand on the desk. -> linear picture"""
    yy = ((np.arange(OH, dtype=np.float32) + .5) / Q - .5)[:, None]; xx = ((np.arange(OW, dtype=np.float32) + .5) / Q - .5)[None]; F_, a, (fx, fy) = him; k = s / cs; g = S.grade(F_) * a[..., None]; kq = k * Q; X0, Y0 = (x - fx * k) * Q, (foot - fy * k) * Q; fl = cv2.INTER_LINEAR if Q == 1 else cv2.INTER_CUBIC
    ry = (np.arange(len(F_), dtype=np.float32)[:, None] * k + foot - fy * k - face[1]) / (s / .62); lm = cv2.resize(cv2.resize(F_, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA).astype(np.float32).max(2), F_.shape[1::-1]); c = (np.clip(1 - 1.6 * S.skin(F_), 0, 1) * np.clip((86 - lm) / 34, 0, 1) * np.clip((ry - 60) / 190, 0, 1))[..., None]; g = g + ((g @ LUM)[..., None] * S.bgr(1.02, .98, 1.06) - g) * (.55 * c); g *= 1 + (S.GRADE['cloth'] - 1) * c
    X = S.put(g, kq, X0, Y0, flags=fl); A = S.put(a, kq, X0, Y0, flags=fl)
    if Q > 1: X = np.maximum(X, 0); A = np.clip(A, 0, 1); X = S.crisp(X, A, kq)
    d = np.hypot((xx - face[0]) / 620, (yy - face[1]) / 900); X *= ((1 - .50 * np.clip((d - .30) / .85, 0, 1) ** 1.2) * exposure)[..., None]
    q = cv2.resize(A, (135, 240), interpolation=cv2.INTER_AREA); sh = up(G(cv2.warpAffine(q, np.float32([[1, 0, 0], [0, 1, 2]]), q.shape[::-1], borderMode=cv2.BORDER_REPLICATE), 6)); R = R * (1 - contact * np.clip(sh, 0, 1))[..., None]
    wr = np.clip(G(1 - A, 2.2 * Q) * 1.1, 0, 1) * A; Rb = up(G(cv2.resize(R, (270, 480), interpolation=cv2.INTER_AREA), 5)); X = X + np.maximum(Rb, 0) * (wrap * wr)[..., None]; P = R * (1 - A[..., None]) + X; X_ = X * (yy < te)[..., None]; T, tb = desk(R, X_, A * (yy < te), te, cam, st)
    if len(T): P[tb:] = T; P[tb - 1:tb] = P[tb - 1:tb] * .5 + T[:1] * .5
    if letters is not None: P = letters(P, te, tb)
    return P
def block(P, text, face, cap, x, base, light, track=0., side=3., shadow=.55, reflect=.12):
    """solid ivory letters that stand on the desk: a lit front, a darker right side, the shadow they throw behind them, their picture in the polish. light 0..1"""
    if light <= .004: return P
    m = full(mask(text, face, cap, x, base, track)); shadow = shadow * min(1., light / .3); sh = cv2.warpAffine(m, np.float32([[1, 0, 10 * Q], [0, 1, -3 * Q]]), (OW, OH)); y0, y1 = int((base - cap - 60) * Q), int(min(H, base + 280) * Q); s = slice(max(0, y0), y1); b = cv2.GaussianBlur(sh[s], (0, 0), 9 * Q); b2 = cv2.GaussianBlur(sh[s], (0, 0), 3 * Q); P[s] *= (1 - shadow * np.clip(b * .75 + b2 * .45, 0, 1))[..., None]
    # the polish gives them back
    bq = int(round(base * Q)); n = min(OH - bq, int(250 * Q)); src = m[max(0, bq - n):bq][::-1]; src = src[:n]
    if len(src): t = (np.arange(len(src), dtype=np.float32) / Q)[:, None]; a_, b_ = cv2.GaussianBlur(src, (0, 0), sigmaX=1.5 * Q, sigmaY=3 * Q), cv2.GaussianBlur(src, (0, 0), sigmaX=5 * Q, sigmaY=16 * Q); w = np.clip(t / 60, 0, 1); rf = (a_ * (1 - w) + b_ * w) * np.clip(1 - t / 250, 0, 1) ** 1.5; P[bq:bq + len(src)] += (rf * reflect * light * .75)[..., None] * hx('#EEEAE0')
    ds = side * Q; sd = m * 0
    for i in range(1, int(ds) + 1): sd = np.maximum(sd, cv2.warpAffine(m, np.float32([[1, 0, i], [0, 1, -i * .33]]), (OW, OH)))
    y = ((np.arange(OH, dtype=np.float32) + .5) / Q)[:, None]; g = lerp(.92, 1., np.clip((base - y) / cap, 0, 1)); xs = ((np.arange(OW, dtype=np.float32) + .5) / Q)[None]; g = g * lerp(1.03, .90, np.clip((xs - x + 260) / 520, 0, 1)); iv = hx('#F2EEE6') * 1.06; top = np.clip(m - cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, 1.3 * Q]]), (OW, OH)), 0, 1); L_ = np.maximum(light, .035)
    va = float(np.clip(light / .30, 0, 1)); m, sd = m * va, sd * va; P = P * (1 - sd[..., None]) + (sd * L_ * .13)[..., None] * iv * np.float32((.8, .92, 1.1)); P = P * (1 - m[..., None]) + (m * g * L_)[..., None] * iv; return P + (top * .10 * light)[..., None] * iv
# ---------------------------------------------------------------- the last step
def caption(O, m, a=1., col=IVORY):
    """flat letters over the finished picture (display); bright ground behind them sinks by up to a fifth"""
    if a <= .003: return O
    A, y, x = m; y0, x0, y1, x1 = max(0, y), max(0, x), min(OH, y + A.shape[0]), min(OW, x + A.shape[1]); s = (slice(y0, y1), slice(x0, x1)); q = A[y0 - y:y1 - y, x0 - x:x1 - x]; g = cv2.GaussianBlur(q, (0, 0), 14 * Q); l = S.lin(np.clip(O[s], 0, 1)) @ LUM; l = cv2.GaussianBlur(l, (0, 0), 12 * Q); dk = 1 - .22 * a * np.clip(g * 2.2, 0, 1) * np.clip((l - .02) / .07, 0, 1); O[s] = O[s] * dk[..., None] * (1 - (q * a)[..., None]) + (q * a)[..., None] * col; return O
def tone(P):
    """vignette, shoulder, display"""
    yy = ((np.arange(OH, dtype=np.float32) + .5) / Q)[:, None]; xx = ((np.arange(OW, dtype=np.float32) + .5) / Q)[None]; v = 1 - .26 * np.clip(np.hypot((xx - 540) / 700, (yy - 900) / 1250) - .58, 0, 1) ** 1.5; P = np.maximum(P, 0) * v[..., None]; P = P / (1 + np.maximum(P - .75, 0)); return S.enc(P)
