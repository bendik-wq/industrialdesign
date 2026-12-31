"""WATER GLASS: a tumbler of water on his desk, traced in C++ (water_glass.cpp) over the finished picture: it bends what is really behind it (him, the desk, the room), its surface carries rings, the lamp stands in the water, and the light it gathers falls on the wood. No Blender, no noise, 1 to 4 s a picture with two threads. How-to: water_glass.md
    cam = camera(f, C, px, py, pitch)          a lens; level (pitch 0) and shifted (py) keeps his uprights upright
    P   = put(P, cam, h=rings(t, ...), ...)     P linear BGR, layout or output size
    python3 water_glass.py test OUT.jpg"""
import ctypes as ct, functools, math, os, subprocess as sp, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); THR = int(os.environ.get('THR', 2)); D = ct.c_double
class Light(ct.Structure): _fields_ = [('c', D * 3), ('u', D * 3), ('v', D * 3), ('col', D * 3), ('kind', D), ('soft', D)]
class Scene(ct.Structure): _fields_ = [('n', ct.c_int), ('P', ct.c_void_p), ('inner', ct.c_int), ('nh', ct.c_int), ('H', ct.c_void_p), ('L', D), ('R', D), ('slosh', D * 2), ('full', ct.c_bool), ('g', D * 2), ('C', D * 3), ('B', D * 9), ('f', D), ('px', D), ('py', D), ('w', ct.c_int), ('h', ct.c_int), ('I', ct.c_void_p), ('desk', D * 4), ('bill', D * 5), ('nl', ct.c_int), ('Li', ct.c_void_p), ('air', D * 3), ('zmax', D), ('rmax', D)]
@functools.lru_cache(1)
def lib():
    src = HERE + '/water_glass.cpp'; d = os.environ.get('LF', '/tmp') + '/tmp'; os.makedirs(d, exist_ok=True); so = f'{d}/water_glass_{int(os.path.getmtime(src))}.so'
    if not os.path.exists(so): sp.run(['g++', '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-fopenmp', '-shared', '-fPIC', src, '-o', so + '.t'], check=True); os.replace(so + '.t', so)
    return ct.CDLL(so)
# ---------------------------------------------------------------- the glass: heavy foot, thin wall, everything rounded
HT, RO, RB, WALL, FOOT, LEVEL = .088, .0400, .0368, .0021, .0110, .0700      # height, radius above and below, wall, thickness of the foot, level of the water
def fillet(P, n=9):
    """corner points (r, z, radius of the corner) -> points with normals that turn evenly; the solid lies on the left of the way"""
    P = np.asarray(P, float); O = []
    nrm = lambda a, b: np.array((b[1] - a[1], -(b[0] - a[0]))) / np.hypot(*(b - a)[:2])
    for i, p in enumerate(P):
        if i in (0, len(P) - 1): q = P[i + 1] if i == 0 else P[i - 1]; m = nrm(p, q) if i == 0 else nrm(q, p); O.append((p[0], p[1], *m)); continue
        a, b = P[i - 1], P[i + 1]; n0, n1 = nrm(a, p), nrm(p, b); d0, d1 = (a - p)[:2] / np.hypot(*(a - p)[:2]), (b - p)[:2] / np.hypot(*(b - p)[:2]); half = math.acos(np.clip(d0 @ d1, -1, 1)) / 2; r = p[2]; l = r / math.tan(half); c = p[:2] + (d0 + d1) / np.hypot(*(d0 + d1)) * r / math.sin(half); s = 1. if (n0[0] * d1[0] + n0[1] * d1[1]) < 0 else -1.; A = p[:2] + d0 * l - c; B = p[:2] + d1 * l - c; w = math.atan2(A[0] * B[1] - A[1] * B[0], A @ B)
        for t in np.linspace(0, 1, n): q = np.array((A[0] * math.cos(w * t) - A[1] * math.sin(w * t), A[0] * math.sin(w * t) + A[1] * math.cos(w * t))); O.append((*(c + q), *(q / r * s)))
    return np.array(O)
@functools.lru_cache(4)
def profile():
    ri = lambda z: RB + (RO - RB) * z / HT - WALL; o = fillet([(0, .0010, 0), (RB - .0060, .0010, .0010), (RB - .0050, 0., .0008), (RB, 0., .0030), (RO, HT, .00099), (RO - WALL, HT, .00099), (ri(FOOT), FOOT, .0050), (0, FOOT + .0006, 0)]); inner = next(i for i in range(len(o)) if i > 10 and o[i, 2] < -.9); return o, inner, ri
# ---------------------------------------------------------------- the water
def rings(t, amp=.00032, wave=.0098, speed=.0235, beat=.80, still=0., back=None, tremble=.35, n=400):
    """height of the water over the radius at t seconds: every beat a ring starts in the middle and runs to the wall, under it a finer trembling that never stops. amp metres, wave = from crest to crest, speed metres a second, still 0..1 takes all of it away, back = time runs backwards from here. -> (height, slope)"""
    _, _, ri = profile(); R = ri(LEVEL); r = np.linspace(0, R, n); k = 2 * math.pi / wave; h = np.zeros(n); t = t if back is None else 2 * back - t
    for j in range(int(math.floor(t / beat)) + 1, int(math.floor(t / beat)) - 5, -1):
        a = t - j * beat
        if a <= 0: continue
        f = a * speed; e = np.exp(-((r - f) / (wave * 1.05)) ** 2) + .55 * np.exp(-((r - f + wave * 1.1) / (wave * 1.3)) ** 2); h += e * np.cos(k * (r - f)) * math.exp(-a / 1.6) * min(1., a / .10) / np.sqrt(1 + 2.2 * r / wave)
    h += tremble * np.cos(k * 1.35 * r) * math.cos(2 * math.pi * 2.6 * t) * (1 - (r / R) ** 2 * .3) / np.sqrt(1 + 2.6 * r / wave)
    h *= amp * (1 - still); h += .0011 * np.exp(-(R - r) / .0014); return np.stack([h, np.gradient(h, r)], 1)
# ---------------------------------------------------------------- lens, lights
def camera(f, C, px, py, pitch=0., yaw=0.):
    a, b = math.radians(pitch), math.radians(yaw); fw = np.array((math.sin(b) * math.cos(a), math.cos(b) * math.cos(a), -math.sin(a))); rt = np.array((math.cos(b), -math.sin(b), 0.)); return dict(f=f, C=np.array(C, float), px=px, py=py, B=np.stack([rt, fw, np.cross(rt, fw)]))
def project(cam, p): q = cam['B'] @ (np.asarray(p, float) - cam['C']); return cam['px'] + cam['f'] * q[0] / q[1], cam['py'] - cam['f'] * q[2] / q[1], cam['f'] / q[1]
def disc(c, r, col, soft=.12, look=(0, 0, 0)): n = np.array(look, float) - np.array(c, float); n /= np.linalg.norm(n); u = np.cross(n, (0, 0, 1.)); u /= np.linalg.norm(u); return (c, u * r, np.cross(n, u) * r, col, 1., soft)
def rect(c, w, h, col, soft=.12, look=(0, 0, 0)): n = np.array(look, float) - np.array(c, float); n /= np.linalg.norm(n); u = np.cross(n, (0, 0, 1.)); u /= np.linalg.norm(u); return (c, u * w / 2, np.cross(n, u) * h / 2, col, 0., soft)
def scene(P, cam, h, at=(0., 0.), Q=1, lights=(), desk=(-2., 2., -2., 1.2), bill=(1.0, 1700., 540., 900., 1.), full=True, slosh=(0., 0.), air=(.0016, .0011, .0008)):
    p, inner, ri = profile(); s = Scene(); keep = [np.ascontiguousarray(p, np.float64), np.ascontiguousarray(h, np.float64), np.ascontiguousarray(P, np.float32)]; s.n = len(p); s.P = keep[0].ctypes.data; s.inner = inner; s.nh = len(h); s.H = keep[1].ctypes.data; s.L = LEVEL; s.R = ri(LEVEL); s.full = full
    s.slosh[:] = slosh; s.g[:] = at; s.C[:] = cam['C']; s.B[:] = cam['B'].ravel(); s.f, s.px, s.py = cam['f'] * Q, cam['px'] * Q, cam['py'] * Q; s.h, s.w = P.shape[:2]; s.I = keep[2].ctypes.data; s.desk[:] = desk; b = list(bill); s.bill[:] = [b[0], b[1] * Q, b[2] * Q, b[3] * Q, b[4]]; L = (Light * max(1, len(lights)))()
    for l, (c, u, v, col, kind, soft) in zip(L, lights): l.c[:] = c; l.u[:] = u; l.v[:] = v; l.col[:] = [float(q) for q in col]; l.kind = kind; l.soft = soft
    s.nl = len(lights); s.Li = ct.addressof(L); s.air[:] = air; s.zmax = HT + 1e-4; s.rmax = RO + 1e-4; s.keep = keep + [L]; return s
def box(cam, at, Q, w, h, mirror=False):
    """the part of the picture in which the glass (and its picture in the polish) lies"""
    q = np.array([project(cam, (at[0] + RO * 1.02 * math.cos(a), at[1] + RO * 1.02 * math.sin(a), z)) for a in np.linspace(0, 2 * math.pi, 24) for z in ((-HT if mirror else 0.), 0., HT)])[:, :2] * Q; x0, y0 = np.floor(q.min(0)).astype(int) - 2; x1, y1 = np.ceil(q.max(0)).astype(int) + 2; return tuple(int(v) for v in (max(0, x0), max(0, y0), min(w, x1), min(h, y1)))
def gathered(s, lamp, rad=.02, half=.24, n=384, q=4):
    E = np.zeros((n, n), np.float32); lib().gather(ct.byref(s), (D * 3)(*lamp), D(rad), D(half), n, q, E.ctypes.data_as(ct.c_void_p), THR); return cv2.GaussianBlur(E, (0, 0), .8)
def on_desk(E, half, cam, at, Q, w, h, y0=0):
    """a picture that lies on the desk round the glass, seen by the lens; 1 outside"""
    y, x = np.mgrid[y0:h, 0:w].astype(np.float32); a, e = (x + .5 - cam['px'] * Q) / (cam['f'] * Q), (cam['py'] * Q - y - .5) / (cam['f'] * Q); B = cam['B'].astype(np.float32); d = [B[0, i] * a + B[1, i] + B[2, i] * e for i in range(3)]; t = -cam['C'][2] / np.minimum(d[2], -1e-5); X, Y = cam['C'][0] + t * d[0] - at[0], cam['C'][1] + t * d[1] - at[1]; n = len(E); u, v = ((X / half + 1) * .5 * n - .5).astype(np.float32), ((Y / half + 1) * .5 * n - .5).astype(np.float32); edge = np.clip((1 - np.maximum(np.abs(X), np.abs(Y)) / half) / .12, 0, 1); o = cv2.remap(E, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=1.); return (1 + (o - 1) * edge) * (d[2] < 0) + (d[2] >= 0), X, Y
def glass(P, cam, h, mirror=True, **k):
    """-> the glass (BGR times cover, cover), its picture in the polish, the corner they start at"""
    Q = k.get('Q', 1); s = scene(P, cam, h, **k); x0, y0, x1, y1 = box(cam, k.get('at', (0., 0.)), Q, P.shape[1], P.shape[0], mirror)
    if x1 - x0 < 2 or y1 - y0 < 2: return None
    O = np.zeros((y1 - y0, x1 - x0, 4), np.float32); M = np.zeros_like(O) if mirror else None; lib().draw(ct.byref(s), x0, y0, x1, y1, O.ctypes.data_as(ct.c_void_p), M.ctypes.data_as(ct.c_void_p) if mirror else None, THR); return O, M, (x0, y0)
if __name__ == '__main__':
    import time; h, w = 1920, 1080; cam = camera(3000., (0., -.46, .335), 540, -1000.); P = np.full((h, w, 3), .02, np.float32); P[::40] = .2; P[:, ::40] = .2; L = [disc((-.05, .9, .62), .17, (2.6, 4.2, 6.)), rect((.55, .7, .7), .12, .5, (3., 2., 1.2))]
    t = time.time(); r = rings(1.0); s = scene(P, cam, r, lights=L); E = gathered(s, (-.35, .35, .6)); t1 = time.time(); e, _, _ = on_desk(E, .24, cam, (0, 0), 1, w, h); P = P * e[..., None]; O, M, (x, y) = glass(P, cam, r, lights=L); print('light', round(t1 - t, 1), 'glass', round(time.time() - t1, 1), O.shape); P[y:y + len(O), x:x + O.shape[1]] = P[y:y + len(O), x:x + O.shape[1]] * (1 - O[..., 3:]) + O[..., :3]; cv2.imwrite(sys.argv[2], np.clip(P, 0, 1) ** (1 / 2.2) * 255)
