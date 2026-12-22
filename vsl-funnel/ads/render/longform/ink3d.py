"""Marker drawings that move in depth: the same pen as everything else (white line, green hatch, hand wobble, quarter-second boil), but the paper is the room.
draw(bg, shot, t) paints onto the 4K room; he is composited over it afterwards.  Shots: tag (cut into ten, paid), sum (15 blocks, ten leave), field (23,000 clinics, 150 light up).
1 unit = 100 px of the 1920 frame at depth 0, +y goes back into the room."""
import math, os, random
import cv2, numpy as np
from PIL import Image
W, H, D, Z = 3840, 2160, 14., 200.; WH, GRN, RED, CARD = (248, 252, 252), (128, 226, 70), (62, 74, 255), (19, 15, 12)
cl = lambda x: min(1., max(0., x)); ease = lambda x: cl(x) ** 3 * (cl(x) * (6 * cl(x) - 15) + 10); at = lambda sx, sy, y: np.array((sx * (D + y) / D, y, sy * (D + y) / D)); mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
def spring(x, z=.7, w=9.): return 0. if x <= 0 else 1 - math.exp(-z * w * x) * (math.cos(w * math.sqrt(1 - z * z) * x) + z / math.sqrt(1 - z * z) * math.sin(w * math.sqrt(1 - z * z) * x))
def pj(p): p = np.asarray(p, float).reshape(-1, 3); k = D / (D + p[:, 1]); return np.stack([W / 2 + p[:, 0] * Z * k, H / 2 - p[:, 2] * Z * k], 1)
fp = lambda q: np.ascontiguousarray(np.round(np.asarray(q) * 16).astype(np.int32))
def fill(bg, q, c=CARD): cv2.fillPoly(bg, [fp(q)], c, cv2.LINE_AA, 4)
def pen(bg, q, col, w, seed, v, p=1.):
    """one marker stroke through the 4K points q: uneven pressure, tapered ends, drawn up to p"""
    if p <= 0: return
    q = np.asarray(q, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; T = L[-1]
    if T < 2: return
    n = max(3, int(T * p / 12)); u = np.linspace(0, T * p, n); x, y = np.interp(u, L, q[:, 0]), np.interp(u, L, q[:, 1]); ph = seed * 2.399 + v * .7; x = x + 2.2 * np.sin(u / 44 + ph) + .9 * math.sin(ph * 5); y = y + 2.2 * np.cos(u / 56 + ph * 2) + .9 * math.cos(ph * 7)
    ww = w * (1 + .13 * np.sin(u / 66 + ph)) * (1 - .3 * np.exp(-u / 18) - .3 * np.exp(-(T * p - u) / 28)); dx, dy = np.gradient(x), np.gradient(y); m = np.hypot(dx, dy) + 1e-6; nx, ny = -dy / m * ww / 2, dx / m * ww / 2
    cv2.fillPoly(bg, [fp(np.r_[np.c_[x + nx, y + ny], np.c_[x - nx, y - ny][::-1]])], col, cv2.LINE_AA, 4); [cv2.circle(bg, tuple(int(k * 16) for k in (x[i], y[i])), int(ww[i] * 8), col, -1, cv2.LINE_AA, 4) for i in (0, -1)]
def outline(bg, q, col, w, seed, v, p=1.):
    """each side its own stroke, a hair past the corner, the way a hand draws a box"""
    n = len(q); q = np.asarray(q, float)
    for i in range(n):
        a, b = q[i], q[(i + 1) % n]; d = (b - a) / (np.hypot(*(b - a)) + 1e-6) * w * .4; pen(bg, [a - d, b + d], col, w, seed + i, v, cl(p * n - i))
INK = os.environ.get('LF', '.') + '/ink/'; TX = {}
def word(bg, name, quad, p, col=None):
    """a written word (ink_long item) laid on a surface: quad = its four 4K corners, tl tr br bl; p = how much is written"""
    if p <= 0: return
    if name not in TX: im = np.asarray(Image.open(INK + name + '.webp').convert('RGBA'), np.float32) / 255; TX[name] = (im[..., 3], np.asarray(Image.open(INK + name + '_o.png'), np.float32) / 255, im[..., 2::-1] * 255)
    a, o, c = TX[name]; h, w = a.shape; al = a * np.clip((p * 1.02 - o) / .012 + .5, 0, 1); q = np.float32(quad); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, (W, H))
    if x1 - x0 < 3 or y1 - y0 < 3: return
    sc = min(1., (x1 - x0) / w * 1.3); al, c2 = (cv2.resize(z, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) for z in (al, c)); h, w = al.shape; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q - np.float32([x0, y0])); s = (int(x1 - x0), int(y1 - y0)); al = cv2.warpPerspective(al, M, s, flags=cv2.INTER_LINEAR)[..., None]; c2 = np.float32(col) if col is not None else cv2.warpPerspective(c2, M, s, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    r = bg[y0:y1, x0:x1]; r[:] = (r * (1 - al) + c2 * al + .5).astype(np.uint8)
def hatch(bg, poly, frame, col, w, seed, v, p, gap=.15):
    """diagonal pen hatching across a flat convex face given in its own units; frame maps (u, z) to the room"""
    P = np.asarray(poly, float); a = np.radians(28); d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); s = P @ n; ks = np.arange(s.min() + gap * .5, s.max(), gap)[::-1]
    for i, k in enumerate(ks):
        X = []
        for A, B in zip(P, np.roll(P, -1, 0)):
            sa, sb = A @ n - k, B @ n - k
            if sa * sb < 0: X.append(A + (B - A) * sa / (sa - sb))
        if len(X) == 2: X.sort(key=lambda z: z @ d); pen(bg, pj([frame(*z) for z in X]), col, w, seed + i * 3, v, cl(p * len(ks) - i))
TW, TH, N = 5.4, 2.7, 10; top = lambda x: TH / 2 if x > -TW / 2 + .9 else TH / 2 - .62 * (1 - (x + TW / 2) / .9)
SX, DY = [-8.5, -7.1, -5.8, -4.65, -3.65, 3.65, 4.65, 5.8, 7.1, 8.5], [0, 1.6, 3.4, 5.4, 7.6]
def tag(bg, t, v):
    CUT, PAY = 3.6, 7.4; base = np.array((-6.1, 0, .95)); pt = lambda x, z: base + (x, 0, z); w0 = 15
    full = [(-TW / 2, 0 - top(-TW / 2)), (-TW / 2, top(-TW / 2)), (-TW / 2 + .9, TH / 2), (TW / 2, TH / 2), (TW / 2, -TH / 2), (-TW / 2 + .9, -TH / 2)]
    if t < CUT + .5:
        q = pj([pt(*c) for c in full]); fade = 1 - cl((t - CUT - .3) / .2)
        if t > .8: fill(bg, q)
        pen(bg, np.r_[q, q[:1]], WH, w0, 1, v, cl(t / .95)); h = pj([pt(-TW / 2 + .5 + .17 * math.cos(a), .17 * math.sin(a)) for a in np.linspace(0, 6.4, 18)]); pen(bg, h, WH, 11, 7, v, cl((t - .85) / .2)); st = pj([pt(-TW / 2 + .5 - .1 * k * (2 - k), .17 + 4.5 * k) for k in np.linspace(0, 1.2, 14)]); up = ease((t - CUT) / .4); pen(bg, st[::-1], WH, 8, 9, v, cl(t / .4) * (1 - up))
        zx = 2.0; c = np.array((.42, 0)); word(bg, 'h10m', pj([pt(c[0] + a * zx, b * zx * .42) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]), cl((t - .6) / .8) * fade)
        for i in range(1, N): x = -TW / 2 + TW * i / N; pen(bg, pj([pt(x, top(x) + .12), pt(x, -top(x) - .12)]), RED, 11, 20 + i, v, cl((t - CUT + .05 - .035 * i) / .16))
        return
    B = []
    for i in range(N):
        a, b = -TW / 2 + TW * i / N, -TW / 2 + TW * (i + 1) / N; xs = [a, b] if b <= -TW / 2 + .9 or a >= -TW / 2 + .9 else [a, -TW / 2 + .9, b]; c = (a + b) / 2; face = [(x - c, -top(x)) for x in xs] + [(x - c, top(x)) for x in xs[::-1]]; u = ease((t - CUT - .55 - .11 * (9 - i)) / 1.5); gap = ease((t - CUT - .4) / .4)
        p0 = pt(c + (i - 4.5) * .075 * gap, 0); p1 = at(SX[i], .75, DY[min(i, 9 - i)]); pm = np.array(((p0[0] + p1[0]) / 2, max(p0[1], p1[1]) + 5.5, 1.6)); o = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * pm + u * u * p1; pay = t - PAY - .3 * i; o = o + (0, 0, math.sin(cl(pay / .45) * math.pi) * .28); r = (.42 if i < 5 else -.42) * u; kx, kz = 1 + .55 * u, 1 + .06 * u; B.append((o[1], i, o, r, kx, kz, face, pay, u))
    for _, i, o, r, kx, kz, face, pay, u in sorted(B, key=lambda z: -z[0]):
        fr = lambda x, z, d=-.17: o + (x * kx * math.cos(r) - d * math.sin(r), x * kx * math.sin(r) + d * math.cos(r), z * kz); s = D / (D + o[1]); f = pj([fr(*c) for c in face]); k = pj([fr(*c, .17) for c in face]); w = max(6, w0 * .9 * s); e = [min(face, key=lambda c: (-c[0], sg * c[1])) for sg in (-1, 1)]; side = max if o[0] < 0 else min; xe = side(c[0] for c in face); e = [(xe, side_z) for side_z in (max(c[1] for c in face if abs(c[0] - xe) < 1e-6), min(c[1] for c in face if abs(c[0] - xe) < 1e-6))]
        if u > .02: sd = np.r_[pj([fr(*c) for c in e]), pj([fr(*c, .17) for c in e])[::-1]]; fill(bg, sd); pen(bg, [sd[0], sd[3], sd[2], sd[1]], WH, w * .7, i * 11 + 5, v)
        fill(bg, f); hatch(bg, face, fr, GRN, w * .95, i * 40, v, cl(pay / .4)); outline(bg, f, WH, w, i * 11, v)
        zt = max(c[1] for c in face); word(bg, f'y{i + 1:02d}', pj([fr(a * .3 / kx, zt + .42 + b * .3) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]), cl((pay - .15) / .25))
def cube(bg, o, r, s, col, tc, w, seed, v, p):
    c, n = math.cos(r), math.sin(r); h = s / 2; V = np.array([o + (x * c - y * n, x * n + y * c, z) for x in (-h, h) for y in (-h, h) for z in (-h, h)]); q = pj(V); F = [((1, 5, 4, 0), 1), ((7, 3, 2, 6), 0), ((3, 1, 0, 2), 0), ((5, 7, 6, 4), 0), ((3, 7, 5, 1), 0), ((0, 4, 6, 2), 0)]; seen = set(); vis = []
    for f, front in F:
        a, b, d = q[f[0]], q[f[1]], q[f[2]]
        if (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) > 0: vis.append((f, front)); p > .5 and fill(bg, q[list(f)])
    for f, front in vis:
        for i in range(4):
            e = tuple(sorted((f[i], f[(i + 1) % 4])))
            if e in seen: continue
            seen.add(e); pen(bg, [q[f[i]], q[f[(i + 1) % 4]]], col, w * (1 if front else .6), seed + e[0] * 9 + e[1], v, cl(p * 1.6 - .04 * len(seen)))
        if front: a, b, d, g = (q[i] for i in f); m = (a + b + d + g) / 4; word(bg, 'h100k', [m + (z - m) * .92 for z in (a, b, d, g)], cl(p * 2.2 - 1.1), tc)
def total(bg, t, v):
    OUT = 4.3; s, q = .94, 1.1; B = []
    for i in range(15):
        r, c = divmod(i, 5); a = np.array((-8.2 + c * q, 0, -1. + (2 - r) * q)); o, rot, g = a, 0., 0.
        if r < 2: u = ease((t - OUT - .13 * (4 - c) - .5 * r) / 1.7); b = np.array((3.85 + c * q, 0, -1. + r * q)); o = (1 - u) ** 2 * a + 2 * u * (1 - u) * np.array((0, 9., 2.2)) + u * u * b; rot = u * math.pi * 2; g = ease((t - OUT - 1.2 - .13 * (4 - c) - .5 * r) / .5)
        B.append((o[1], -o[0] ** 2, i, o, rot, g, cl((t - .1 - .05 * (c + (2 - r) * 5)) / .55)))
    for y, _, i, o, rot, g, p in sorted(B, key=lambda z: (-z[0], z[1])):
        if p > 0: k = D / (D + y); cube(bg, o, rot, s, mix(WH, GRN, g), mix(WH, GRN, g), max(5, 11.5 * k), i * 70, v, p)
R = random.Random(7); NX, NY = 230, 100; HP = np.array([[((i - 114.5) * .5 + R.uniform(-.05, .05), -5.5 + j * .62 + R.uniform(-.05, .05)) for i in range(NX)] for j in range(NY)]); FC = {}
_v = [(j, i) for j in range(NY) for i in range(NX) if 0 < HP[j, i, 1] < 30 and (HP[j, i, 1] + 11) * .17 < abs(HP[j, i, 0]) < (HP[j, i, 1] + 11) * .62]; PICK = {}
for k in R.sample(_v, len(_v)):                      # 150 of them, never on top of each other
    if len(PICK) < 150 and all(abs(HP[k][0] - HP[m][0]) > .75 or abs(HP[k][1] - HP[m][1]) > 1.6 for m in PICK): PICK[k] = R.uniform(0, 1.6)
_c, _t = np.array((0, -11, 5.4)), np.array((0, 14, 1.9)); _f = (_t - _c) / np.linalg.norm(_t - _c); _r = np.cross(_f, (0, 0, 1.)); _r /= np.linalg.norm(_r); _u = np.cross(_r, _f)
def pf(p): d = p - _c; z = np.maximum(d @ _f, .3); return np.stack([W / 2 + d @ _r / z * Z * D, H / 2 - d @ _u / z * Z * D], -1), z
def stand(j, ii, pts, s, zs): """flat upright shapes (x, z) standing on the floor at clinic (row j, columns ii)"""; P = np.zeros((len(ii), len(pts), 3)); P[..., :2] = HP[j, ii][:, None]; P[..., 0] += np.array(pts)[None, :, 0] * s; P[..., 2] = np.array(pts)[None, :, 1] * zs; q, z = pf(P); return q, z[:, 0]
def base(t):
    """the whole field: 23,000 small plus signs, one per clinic, quiet, no boil; kept once it has settled"""
    if t > 4.9 and 0 in FC: return FC[0]
    a = np.zeros((H, W), np.uint8)
    for j in range(NY - 1, -1, -1):
        y = -5.5 + j * .62; g = ease((t - .3 - (y + 5.5) * .04) / .5); ii = np.nonzero(np.abs(HP[j, :, 0]) < (y + 13) * .72 + 1)[0]
        if g <= .01 or not len(ii): continue
        d = y + 11; k = .62 * cl(1.15 - d / 60) ** 1.4; w = 72 / d; th = max(1, round(w)); k *= min(1., w); q, _ = stand(j, ii, [(-1, 1), (1, 1), (0, 2), (0, 0)], .085 * g, .085 * g); q = fp(q); cv2.polylines(a, [*q[:, :2], *q[:, 2:]], False, int(255 * k), th, cv2.LINE_AA, 4)
    if t > 4.9: FC[0] = a
    return a
SHOP = [(-.5, 0), (-.5, .62), (0, 1.02), (.5, .62), (.5, 0)]; PLUS = [(-.17, .42), (.17, .42), (0, .59), (0, .25)]
def field(bg, t, v):
    a = base(t)[..., None].astype(np.uint16); bg[:] = ((bg * (255 - a) + np.uint16(WH) * a + 127) // 255).astype(np.uint8)
    for (j, i), late in sorted(PICK.items(), key=lambda z: -z[0][0]):
        e = t - 10.2 - late
        if e <= 0: continue
        g = max(.05, spring(e, .6, 8)); sc = .62 * g; q, z = stand(j, np.array([i]), SHOP, sc, sc); p, _ = stand(j, np.array([i]), PLUS, sc, sc); q, p = q[0], p[0]; w = max(4, min(12, 130 / z[0])); s = j * 7 + i; fill(bg, q); outline(bg, q, GRN, w, s, v); pen(bg, p[:2], GRN, w * .8, s + 6, v); pen(bg, p[2:], GRN, w * .8, s + 7, v)
SHOTS = dict(tag=(1381.6, 13., tag), sum=(1491.4, 14., total), field=(1575.3, 17.6, field))
def draw(bg, t):
    for t0, d, fn in SHOTS.values():
        if 0 <= t - t0 <= d:
            e = cl((d - (t - t0)) / .45); keep = bg.copy() if e < 1 else None; fn(bg, t - t0, int(t * 4) % 3)
            if keep is not None: cv2.addWeighted(bg, e, keep, 1 - e, 0, bg)
