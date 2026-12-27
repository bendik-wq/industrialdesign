"""THE YEAR WHEEL AS A THING: walnut rims, turned spokes, hub and axle of blackened steel, twenty prints on curved paper, one lamp, in a dark room. Lens and light are real (wheel_room.c, traced: true shadows, thin lens, open shutter). How-to: wheel.md, section "The machine".
    R = Room(); L = R.render(size=(1080, 1920), cam=look(...), panels={j: [picture, half, quarter ...]}, phi=, k=, phir=, kr=, light=dict(...), spp=16) -> linear BGR float32
Panels turn from below to above; panel j stands in front when phi = j. phi moves pictures and spokes, phir the rims: at one panel a frame pictures and spokes seem to stand (the stroboscope), the wood runs to streaks."""
import ctypes as C, functools, math, os, subprocess as sp, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); N = 20; STEP = 2 * math.pi / N; SLOTS = 21; R0 = 1 / (2 * math.tan(STEP / 2))
FL = lambda n: C.c_float * n
GEO = dict(C=1.30, R0=R0, bulge=.026, gap=.019, border=.013, rimw=.15, Ri=R0 - .30, Ro=R0 + .115, spr=.040, hubr=.36, axr=.105, floor=-(R0 + .62), wall=-7.5)      # C = width of the paper; the rims stand .115 proud of it
GEO.update(rimx=GEO['C'] / 2 + .001 + GEO['rimw'] / 2); GEO.update(spx=GEO['rimx'], axl=GEO['rimx'] + .62)
# the hanging shade can be shown (lampon = 6), but do not: seen from behind, small and dark on its cord, it reads as a noose
LIGHT = dict(lamp=(1.55, 2.2, R0 + 2.3), aim=(0., .02, R0), lpow=1., lsig=.36, lrad=.16, amb=.012, wallg=.05, bounce=.010, lampon=0., dusk=0., sheen=.05)
class P(C.Structure):
    _fields_ = [('pos', FL(3)), ('ex', FL(3)), ('ey', FL(3)), ('ez', FL(3))] + [(k, C.c_float) for k in ('f', 'cx', 'cy', 'ap', 'fd', 'phi', 'k', 'phir', 'kr')] + [('lamp', FL(3)), ('aim', FL(3))] + [(k, C.c_float) for k in ('lpow', 'lsig', 'lrad', 'amb', 'wallg', 'bounce', 'C', 'R0', 'bulge', 'gap', 'border', 'rimx', 'rimw', 'Ri', 'Ro', 'spx', 'spr', 'hubr', 'axr', 'axl', 'floor', 'wall', 'lampon', 'dusk', 'sheen')] + [('gain', FL(SLOTS))] + [(k, C.c_int) for k in ('W', 'H', 'spp', 'seed', 'j0', 'levels', 'spp0')] + [('tol', C.c_float)] + [('tw', C.c_int * 4), ('th', C.c_int * 4), ('tex', (C.c_void_p * 4) * SLOTS), ('wood', C.c_void_p), ('ww', C.c_int), ('wh', C.c_int), ('wal', C.c_void_p), ('pw', C.c_int), ('ph', C.c_int), ('flo', C.c_void_p), ('y0', C.c_int), ('y1', C.c_int)]
def lib():
    """compiled once into the work folder"""
    d = os.environ.get('LF', '/tmp') + '/tmp'; os.makedirs(d, exist_ok=True); src = HERE + '/wheel_room.c'; so = f'{d}/wheel_room_{int(os.path.getmtime(src))}.so'
    if not os.path.exists(so): sp.run(['gcc', '-O3', '-march=native', '-ffast-math', '-funroll-loops', '-shared', '-fPIC', '-o', so + f'.{os.getpid()}', src, '-lm'], check=True); os.replace(so + f'.{os.getpid()}', so)
    l = C.CDLL(so); l.render.argtypes = [C.POINTER(P), C.c_void_p]; return l
def enc(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-12) ** (1 / 2.4) - .055).astype(np.float32)
def u8(x): return (enc(x) * 255 + .5).astype(np.uint8)
@functools.lru_cache(1)
def woods():
    """rim (twenty felloes of old walnut, a joint between each two), wall (dark panelling), boards: sRGB pictures"""
    import study as Y
    c = np.float32((.050, .086, .158)); m = 512; ppm = 1700; r = np.random.default_rng(8); l = [Y.leaf(.16, 1.3, ppm, s, .5) for s in (3, 14, 25)]; T = []
    for i in range(N):
        a = l[i % 3]; y = r.integers(0, a.shape[0] - m); a = a[y:y + m, 4:260].transpose(1, 0, 2); a = a[:, ::-1] if r.random() < .5 else a; a = a * r.uniform(.80, 1.16); e = np.minimum(np.arange(m), np.arange(m)[::-1])[None, :, None]; T.append(a * (1 - .85 * np.exp(-(e / 1.6) ** 2)) * (1 - .18 * np.exp(-e / 14)))
    rim = np.concatenate(T, 1); g = cv2.GaussianBlur(r.standard_normal(rim.shape[:2]).astype(np.float32), (0, 0), 26); rim = rim * (1 + .55 * g / g.std() * .30)[..., None] * c * (1 + .30 * np.interp(np.arange(rim.shape[0]), np.arange(0, 257, 8), r.standard_normal(33)))[:, None, None].astype(np.float32); h = 1024
    lf = Y.leaf(.62, 1.75, 600, 41); w = 1536; wall = np.zeros((h, w, 3), np.float32); k = w // 4
    for i in range(4): a = cv2.resize(lf, (k, h), interpolation=cv2.INTER_AREA); wall[:, i * k:(i + 1) * k] = a[:, ::-1] if i % 2 else a
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x = x % k; f = np.ones((h, w), np.float32)
    for y0, y1 in ((60, 640), (700, 960)):                       # two rows of raised panels: light on the upper edge, shade under the lower one
        d = np.minimum(np.minimum(x - 46, k - 46 - x), np.minimum(y - y0, y1 - y)); up = np.minimum(np.abs(y - y0), 40) < np.minimum(np.abs(y - y1), 40); f *= 1 - .55 * np.exp(-((d - 0) / 5) ** 2) + np.where(y < (y0 + y1) / 2, -.25, .45) * np.exp(-((d - 12) / 6) ** 2)
    wall = wall * f[..., None] * c * .62
    b = Y.leaf(.5, 1.75, 600, 77); flo = np.zeros((h, w, 3), np.float32); n = 8
    for i in range(n): q = h // n; a = cv2.resize(b[:, i * 30:i * 30 + 90], (q, w), interpolation=cv2.INTER_AREA).transpose(1, 0, 2); a = np.roll(a, int(r.integers(w)), 1) * r.uniform(.7, 1.15); a[:2] *= .25; flo[i * q:(i + 1) * q] = a
    return [np.ascontiguousarray(u8(q)) for q in (rim, wall, flo * c * .62)]
def look(yaw=0., pitch=0., dist=2.4, f=1276., at=(0., 0., R0), cx=540., cy=960., ap=.02, focus=None, size=(1080, 1920)):
    """lens on a circle round `at`: yaw, pitch in degrees, dist in panels, f, cx, cy in pixels of a 1080 wide picture"""
    a, b = math.radians(yaw), math.radians(pitch); d = np.float64((math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b))); at = np.float64(at); p = at + d * dist; z = -d; x = np.cross(z, (0, 1, 0)); x /= np.linalg.norm(x); y = np.cross(x, z); s = size[0] / 1080
    fd = dist if focus is None else float((np.float64(focus) - p) @ z); return dict(pos=p, ex=x, ey=y, ez=z, f=f * s, cx=cx * s, cy=cy * s, ap=ap, fd=fd)
def spot(cam, X): """where a place in the room lies in the picture"""; d = np.float64(X) - cam['pos']; z = d @ cam['ez']; return cam['cx'] + cam['f'] * (d @ cam['ex']) / z, cam['cy'] - cam['f'] * (d @ cam['ey']) / z
class Room:
    def __init__(s): s.l = lib(); s.w = woods()
    def render(s, size, cam, panels, phi, k=0., phir=None, kr=None, light={}, gain={}, spp=16, spp0=6, tol=.035, seed=0, rows=None, geo={}):
        """panels: strip number -> list of the same picture in falling sizes (uint8 sRGB BGR, upright); all lists alike, sizes a panel does not need may be None, the smallest must be there"""
        p = P(); G = {**GEO, **geo, **LIGHT, **light}
        for q, v in {**cam, **G}.items(): setattr(p, q, FL(3)(*map(float, v)) if q in ('pos', 'ex', 'ey', 'ez', 'lamp', 'aim') else float(v))
        p.phi, p.k, p.phir, p.kr = 0., k, 0., (k if kr is None else kr); b = round(phi); p.phi = phi - b; p.phir = (phi if phir is None else phir) % N; p.j0 = -(SLOTS // 2)                 # small numbers for the sake of the floats
        W, H = size; p.W, p.H, p.spp, p.seed, p.spp0, p.tol = W, H, spp, seed, spp0, tol; keep = []; L = max((len(v) for v in panels.values()), default=1); p.levels = L
        for lv in range(L): a = next((v[lv] for v in panels.values() if v[lv] is not None), None); p.tw[lv], p.th[lv] = (a.shape[1], a.shape[0]) if a is not None else (0, 0)
        for i in range(SLOTS):
            v = panels.get(b + i + p.j0); p.gain[i] = float(gain.get(b + i + p.j0, 1.)) if isinstance(gain, dict) else float(gain(b + i + p.j0 - phi))
            if v is None: continue
            for lv in range(L):
                a = v[lv]
                if a is None: continue
                a = np.ascontiguousarray(a); keep.append(a); p.tex[i][lv] = a.ctypes.data
        r, w, f = s.w; p.wood, p.ww, p.wh = r.ctypes.data, r.shape[1], r.shape[0]; p.wal, p.pw, p.ph = w.ctypes.data, w.shape[1], w.shape[0]; p.flo = f.ctypes.data; p.y0, p.y1 = rows or (0, H); o = np.zeros((p.y1 - p.y0, W, 3), np.float32); s.l.render(C.byref(p), o.ctypes.data); return o
