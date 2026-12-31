"""ROOF INK: things drawn by the pen standing on the real, empty rooftop (roof_plate.py), in its own lens.
World in metres: x right, y away from the lens, z up; the lens stands over (0, 0) at height HC and looks level, so uprights stay upright; a picture is a window into it (a shift lens).
    P = plate()                          the empty place, hole filled, at source size
    v = View(q, x, h)                    q output pixels (1080 wide) a source pixel, x = source column in the middle, h = output row of the horizon
    I = back(v, size, light)             place + deck that goes on towards us, light bars of the slats, shadows of the things
    I = pen(I, v, things, n)             chairs (x, y, turn, tip...) and table as ivory paper with dark lines
The deck below the filmed picture is painted board by board in true perspective, in the colour of the filmed strip it continues."""
import functools, math, os, sys
import cv2, numpy as np
from numba import njit
os.environ.setdefault('VERT', '1'); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../longform']
import motion as M, blend_ink as B
LF = os.environ['LF']; cv2.setNumThreads(1)
FOC = 2400.; HOR = 1208.; CX = 1920.; HC = 2.4; FOOT = 1920.; WALL = HC * FOC / (FOOT - HOR); U = 3.     # lens, row of the horizon and of the foot of the wall in the plate; WALL = metres from the lens to the wall
INK = (34, 30, 30); PAPER = (226, 234, 238); SHELL = (186, 194, 200); STEEL = (150, 154, 158); TOP = (40, 40, 44)
B.RS = .5
sm = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
class View:
    def __init__(s, q, x, h): s.q, s.x, s.h = float(q), float(x), float(h)
    def f(s): return FOC * s.q
    def px(s, P):
        """metres -> output pixels"""
        P = np.asarray(P, float); k = s.f() / P[..., 1]; return np.stack([540 + (CX - s.x) * s.q + P[..., 0] * k, s.h + (HC - P[..., 2]) * k], -1)
    def deck(s, res=100., x0=-6., y0=0.):
        """homography: deck picture (res pixels a metre, column 0 = x0, row 0 = y0) -> output"""
        a = np.array([(-1., 3.), (1., 3.), (1., 8.), (-1., 8.)]); d = s.px(np.c_[a, np.zeros(4)]); return cv2.getPerspectiveTransform(np.float32((a - (x0, y0)) * res), np.float32(d))
@functools.lru_cache(1)
def plate():
    p = LF + '/set/clean_plate.png'
    if not os.path.exists(p):
        I = cv2.imread(LF + '/set/plate.png').astype(np.float32); x0, x1, y0 = 1420, 2486, 1520; L, R = I[:, 1396:1420].mean(1), I[:, 2486:2500].mean(1); u = np.linspace(0, 1, x1 - x0)[None, :, None]; g = np.random.default_rng(3)
        F = L[:, None] * (1 - u) + R[:, None] * u; F = cv2.GaussianBlur(F, (0, 0), 1.); F *= 1 + cv2.GaussianBlur(g.normal(0, 1, F.shape[:2]).astype(np.float32), (0, 0), sigmaX=60, sigmaY=5)[..., None] * .9
        # the middle post goes on down to its foot
        c = I[1440:1540, 2020:2110].mean(0); t = np.ones(90, np.float32); t[:8] = np.linspace(0, 1, 8); t[-8:] = np.linspace(1, 0, 8); foot = 1935; k = np.linspace(1., .45, foot - y0)[:, None, None]; F[y0:foot, 2020 - x0:2110 - x0] = F[y0:foot, 2020 - x0:2110 - x0] * (1 - t[None, :, None]) + c[None] * k * t[None, :, None]
        m = np.zeros(I.shape[:2], np.float32); m[y0 + 40:, x0 + 20:x1 - 20] = 1; m = cv2.blur(m, (41, 81))[:, x0:x1, None]; I[:, x0:x1] = I[:, x0:x1] * (1 - m) + F * m; cv2.imwrite(p, I.clip(0, 255).astype(np.uint8))
    return cv2.imread(p)
@functools.lru_cache(1)
def _post():
    """the thick post stands about 2 m from the lens, its foot is below every picture: it goes on downwards and hides what is behind it. rows 1100..3900, columns 2480..2880, with alpha"""
    p = plate(); o = np.zeros((2800, 400, 4), np.float32); r = np.arange(1100, 3900); e = lambda r: 2502 + .0142 * (r - 1100.); g = lambda r: 2826 + .0189 * (r - 1100.); m = np.where(r < 2130, r, 2130 - np.abs((r - 2130 + 600) % 1200 - 600)); c = np.arange(2480, 2880, dtype=np.float32)
    X = np.stack([c - e(a) + e(b) for a, b in zip(r, m)]).astype(np.float32); Y_ = np.repeat(m[:, None], 400, 1).astype(np.float32); o[..., :3] = cv2.remap(p, X, Y_, cv2.INTER_LINEAR); o[..., 3] = (sm(c[None], e(r)[:, None] + 1, e(r)[:, None] + 8) * (1 - sm(c[None], g(r)[:, None] - 8, g(r)[:, None] - 1))); d = (1 - .30 * sm(r.astype(np.float32), 1900., 3000.))[:, None, None]; o[..., :3] *= d; o[..., :3] *= o[..., 3:]; return o
def front(I, v):
    """the post in front of everything that stands on the deck"""
    H, W = I.shape[:2]; k = W / 1080; s = v.q * k; x0 = (540 + (2480 - v.x) * v.q) * k
    if x0 >= W: return I
    P = cv2.warpAffine(cv2.GaussianBlur(_post(), (0, 0), max(.01, .42 / s)), np.float32([[s, 0, x0], [0, s, (v.h + (1100 - HOR) * v.q) * k]]), (W, H), flags=cv2.INTER_LINEAR); return P[..., :3] + I * (1 - P[..., 3:])
@functools.lru_cache(4)
def _ledge(W, top, soft):
    """the filmed cedar wall with its steel rail once more, close to the lens and out of focus: he stands behind it. rows from `top` (1080 wide) down; -> picture (premultiplied), alpha"""
    k = W / 1080; h = int((1920 - top + 60) * k); p = plate()[1234:1530, 1440:2010].astype(np.float32); p = p[:, 30:-30]; p = np.concatenate([p, p[:, ::-1]], 1); z = 1.55 * k; q = cv2.resize(p, None, fx=z, fy=z * 1.0, interpolation=cv2.INTER_CUBIC)[:, int(60 * k):int(60 * k) + W]; q = np.concatenate([q, np.repeat(q[-1:], max(0, h - len(q)), 0)])[:h]
    y = np.arange(h, dtype=np.float32) / k; q = cv2.GaussianBlur(q, (0, 0), soft * k); q *= (1 - .55 * sm(y, 60., 420.))[:, None, None]; l = q @ np.float32((.114, .587, .299)); q *= (1 - .45 * sm(l, 90., 170.))[..., None]; a = sm(y, 0., 2.2 * soft)[:, None, None]; return q * a, a
def ledge(I, top=1498., soft=5.):
    H, W = I.shape[:2]; P, a = _ledge(W, top, soft); y0 = int((top - soft) * W / 1080); n = H - y0; O = I.copy(); O[y0:] = P[:n] + O[y0:] * (1 - a[:n]); return O
DR = 260.                                                                   # deck picture: pixels a metre
@functools.lru_cache(1)
def boards():
    """x -6..6 m, y 0..WALL + .4: tone round 1"""
    g = np.random.default_rng(11); h, w = int((WALL + .4) * DR), int(12 * DR); pit = .142 * DR; y = np.arange(h, dtype=np.float32); r = (y / pit).astype(int); v = y / pit - r; n = r.max() + 1; T = np.zeros((h, w), np.float32)
    for i in range(n):
        cut = np.sort(g.uniform(0, w, 3)); s = np.searchsorted(cut, np.arange(w)); T[r == i] = (g.normal(1, .075, 4)[s] * np.where(np.min(np.abs(np.arange(w)[:, None] - cut), 1) < 1.2, .7, 1))[None]
    T *= 1 + .9 * cv2.GaussianBlur(g.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=55, sigmaY=1.4) + .5 * cv2.GaussianBlur(g.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=9, sigmaY=.8)
    e = np.minimum(v, 1 - v) * pit; T *= (.42 + .58 * sm(e, .2, 2.0))[:, None] * (1 + .10 * np.exp(-((v * pit - 3.) / 1.4) ** 2))[:, None]; return T
LR = 60.
def bars(shift=0., x=(-6., 6.)):
    """light that falls through the slats onto the deck, 0..1, LR pixels a metre; shift moves it in metres"""
    h, w = int((WALL + .4) * LR), int(12 * LR); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / LR; xx -= 6; u = xx + .42 * (yy - WALL) - shift; p = .62; s = .5 + .5 * np.cos(u / p * 2 * np.pi); s = sm(s, .35, .85); return s
@functools.lru_cache(3)
def _base(q, x, h, size):
    """place and deck for a camera at rest, a little larger than the frame: -> picture, how much each pixel takes of the light bars"""
    v = View(q, x, h); W, H = size; k = W / 1080; A = np.float32([[v.q * k, 0, (540 - v.x * v.q) * k], [0, v.q * k, (v.h - HOR * v.q) * k]]); p = plate(); s = v.q * k; p = p if s > .7 else cv2.GaussianBlur(p, (0, 0), max(.01, .42 / s)); I = cv2.warpAffine(p, A, (W, H), flags=cv2.INTER_CUBIC if s > .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    G = np.diag([k, k, 1.]) @ v.deck(DR); T = np.nan_to_num(cv2.warpPerspective(boards(), G, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), nan=1., posinf=1., neginf=1.); T[:max(0, int((v.h + 40) * k))] = 1; yy = np.arange(H, dtype=np.float32) / k; d = HC * v.f() / np.maximum(yy - v.h, 1.)     # metres to the deck in this row
    far = sm(d, 3.2, 6.6); bl = cv2.GaussianBlur(T, (0, 0), 4.4 * k); T = T * (1 - far[:, None]) + (bl * .4 + .6) * far[:, None]                                   # far boards are thinner than a pixel and the filmed ground is soft: the pattern gives way to its mean
    base = np.float32((62, 57, 57)); g = (.80 + .62 * sm(-d, -7., -2.2))[:, None, None]; D = base * g * T[..., None]; fade = sm(d, 1.6, 3.) * (1 - sm(d, 6.4, 7.8)); m = sm(yy, v.h + (2030 - HOR) * v.q, v.h + (2150 - HOR) * v.q); return I * (1 - m[:, None, None]) + D * m[:, None, None], (fade * m)[:, None]
def warp(M_, v, size): W, H = size; k = W / 1080; X = np.nan_to_num(cv2.warpPerspective(M_, np.diag([k, k, 1.]) @ v.deck(LR), (W, H), flags=cv2.INTER_LINEAR)); y0 = v.h + (FOOT - HOR) * v.q; return X * sm(np.arange(H, dtype=np.float32) / k, y0 - 6, y0 + 6)[:, None]
def back(v, size=(1080, 1920), light=.5, shift=0.):
    """place, deck and light bars (shadows: multiply with 1 - warp(shade(things)))"""
    I, t = _base(v.q, v.x, v.h, size); return I * (1 + (warp(bars(shift), v, size) * t * light)[..., None] * np.float32((.55, 1.05, 1.55)))
def shade(things):
    """what stands on the deck takes its light away: a wide soft pool and a tight one under each chair"""
    h, w = int((WALL + .4) * LR), int(12 * LR); a, b, t = (np.zeros((h, w), np.float32) for _ in range(3)); P = lambda x, y: (int((x + 6) * LR * 16), int(y * LR * 16))
    for q in things:
        if q['kind'] == 'chair' and q.get('tip', (0,))[0] > .5: u = min(1., q['tip'][0] - .5); X, Y_ = (q['x'] + math.cos(q['tip'][1]) * (.3 + .5 * u), q['y'] + math.sin(q['tip'][1]) * (.3 + .5 * u)); cv2.ellipse(a, P(X, Y_), (int(.62 * LR * 16), int(.30 * LR * 16)), math.degrees(q['tip'][1]), 0, 360, 1., -1, cv2.LINE_AA, 4)
        elif q['kind'] == 'chair' and q.get('z', 0) < .5: cv2.circle(a, P(q['x'] + .05, q['y'] + .10), int(.33 * LR * 16), 1. - q.get('z', 0) * 2, -1, cv2.LINE_AA, 4); cv2.circle(b, P(q['x'], q['y']), int(.23 * LR * 16), 1. - q.get('z', 0) * 2, -1, cv2.LINE_AA, 4)
        elif q['kind'] == 'table': cv2.rectangle(t, tuple(int(i / 16) for i in P(q['x'] - .55, q['y'] - q['L'] / 2)), tuple(int(i / 16) for i in P(q['x'] + .6, q['y'] + q['L'] / 2 + .1)), 1., -1)
    him = np.zeros((h, w), np.float32)
    for q in things:
        if q['kind'] == 'him':                                              # his own shadow, back along the light: legs and shoulders, then the head, softer the farther it falls
            for r, (d, wd) in enumerate(((0., .20), (.45, .24), (.9, .27), (1.25, .24), (1.65, .13), (1.8, .13))): cv2.circle(him, P(q['x'] - .42 * d, q['y'] + d), int(wd * LR * 16), 1., -1, cv2.LINE_AA, 4)
    him = cv2.GaussianBlur(him, (0, 0), .09 * LR)
    a, b, t = cv2.GaussianBlur(a, (0, 0), .13 * LR), cv2.GaussianBlur(b, (0, 0), .06 * LR), cv2.GaussianBlur(t, (0, 0), .16 * LR); return 1 - (1 - .50 * him) * (1 - .62 * a) * (1 - .38 * b) * (1 - .72 * t)
@njit(cache=True, fastmath=True)
def _paper(im, ib, zb, N, pa, K, s, F, cx, cy, eye, lit, lx0, lr):
    """ivory paper under the open sky of this roof: brightest where it looks up, softer to the sides, darker close to the deck, warm where a bar of light stands"""
    h, w = im.shape[:2]; rh, rw = ib.shape; q = s / K; lh, lw = lit.shape
    for y in range(h):
        ry = min(rh - 1, int((y + .5) * q))
        for x in range(w):
            rx = min(rw - 1, int((x + .5) * q)); i = ib[ry, rx]
            if i < 0 or pa[i, 3] <= 0: continue
            n0, n1, n2 = N[i]; z = 1 / zb[ry, rx]; X = ((x + .5) / K - cx) / F * z; Z = (cy - (y + .5) / K) / F * z
            if n0 * X + n1 * z + n2 * Z > 0: n0, n1, n2 = -n0, -n1, -n2
            up = max(0., n2); e = .70 + .30 * up - .10 * n1 - .07 * n0 - .10 * max(0., -n2); hz = (Z + eye) / 3.; e *= .74 + .26 * min(1., max(0., hz) / .75)
            gx, gy = (X / 3. + lx0) * lr - .5, z / 3. * lr - .5; lx, ly = int(gx), int(gy); u, v = gx - lx, gy - ly; b = (lit[ly, lx] * (1 - u) + lit[ly, lx + 1] * u) * (1 - v) + (lit[ly + 1, lx] * (1 - u) + lit[ly + 1, lx + 1] * u) * v if 0 <= lx < lw - 1 and 0 <= ly < lh - 1 else 0.
            for k in range(3): im[y, x, k] = min(255., pa[i, k] * e * (1 + b * (.10 + .05 * k)))
class _C:
    def __init__(s, v, n, K): s.cp = np.array((0, 0, HC * U)); s.cr = s.oR = np.eye(3); s.oP = np.zeros(3); s.cf = v.f() * 2 / (M.Z * M.D); s.pp = (2 * (CX - v.x) * v.q, 2 * v.h - M.H / 2); s.v = n; s.K = K; s.T = 0
def chair(x, y, turn=0., **k): return dict(kind='chair', x=x, y=y, turn=turn, **k)
def table(x, y, L=4., **k): return dict(kind='table', x=x, y=y, L=L, **k)
def mats(q):
    """tip = (angle, direction it falls to, in the ground), z = height above the deck"""
    c, s = math.cos(q['turn']), math.sin(q['turn']); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); o = np.array((q['x'], q['y'], q.get('z', 0.)))
    if q.get('tip'):
        a, d = q['tip']; e = np.array((math.cos(d), math.sin(d), 0)); ax = np.array((-e[1], e[0], 0)); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); T = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K; p = e * .33; o = o + p - T @ p; R = T @ R
    return np.c_[R * U, o * U]
def _star(a):
    """the five legs turn under the seat"""
    if not a: return None
    m = B.mat(rot=(0, 0, a)); return {**{f'leg{i}': m for i in range(5)}, **{f'wheel{i}': m for i in range(5)}}
def pen(I, v, things, n, light=.5, shift=0., width=9., boil=True):
    """draws on I (float BGR) and gives it back; n = frame (the hand redraws eight times a second)"""
    H, W = I.shape[:2]; c = _C(v, (n // 3) % 4 if boil else 0, W / 2160); C = [q for q in things if q['kind'] == 'chair']; it = []
    for i, q in enumerate(C): it.append(dict(B.item('nb_chair', at=mats(q)[None], parts=_star(q.get('star')), paper=PAPER, col=INK, seed=np.array([q.get('id', i) * 7.3]), dim=1.)))
    for q in things:
        if q['kind'] == 'table': A = np.c_[np.diag((U, U * q['L'] / 4., U)), np.array((q['x'], q['y'], 0)) * U]; it.append(B.item('nb_table', at=A[None], paper=q.get('paper', PAPER), col=q.get('ink', INK), seed=np.array([50.])))
    if not it: return I
    S = B.solve(c, it, width, wmin=3.6, wmax=1.5); O = I.clip(0, 255).astype(np.uint8); _paper(O, S['ib'], S['zb'], S['N'], S['pa'], c.K, B.RS, S['F'], M.W / 2 + c.pp[0], M.H / 2 + c.pp[1], HC * U, (bars(shift) * light * 2).astype(np.float32), 6., LR); B._ink(O, S['cap'], S['cc'], len(S['cap']), S['tab'], np.array(PAPER, float), c.K); return O.astype(np.float32)
