"""paper_flood: paper as physics in the real, moving place, drawn with the pen. How to use it: paper_flood.md

FLIGHT    fly, Flight, take, Rain       true falling paper, thousands of throws a second; land on ground that moves
MASS      Swell, Heap                   a wave and a hill shingled with sheets: they rise because more paper comes up from below
DRAW      sheets, art, art_from         hundreds of sheets in one call, far to near: dark paper, white outline, a dark gap round each, bent sheets with their back side, writing, drawings (also of 3D models)
WORDS     lettered, readable, seen      a few sheets carry his words: the ones that can really be read from here
HIM       page, page_glow, tucked       the page he really holds up becomes a drawing; paper in front of him that never touches his face
LIGHT     confess, shadows              a lamp behind the heap: its shadow on the wall is one clean picture (places from longform/sims/paper_flood_heap.py)
HELP      hush, join, Link              quiet under the caption; several groups in one drawing order; one scene's world carried into the next"""
import math, os, sys
import cv2, numpy as np
from numba import njit
LAB = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (LAB + '/../longform',) if p not in sys.path]
import motion as M; from motion import *
LF = M.LF; A = np.array; M_W, M_H = float(M.W), float(M.H)
# ================================================================ drawing
@njit(cache=True, fastmath=True)
def _cap(im, x0, y0, r0, x1, y1, r1, c0, c1, c2, al):
    """one piece of a marker stroke, straight onto the picture"""
    h, w = im.shape[:2]; r = max(r0, r1) + 1.; u0, u1, v0, v1 = max(0, int(min(x0, x1) - r)), min(w - 1, int(max(x0, x1) + r) + 1), max(0, int(min(y0, y1) - r)), min(h - 1, int(max(y0, y1) + r) + 1); dx, dy = x1 - x0, y1 - y0; q = dx * dx + dy * dy; q = 1 / q if q > 1e-9 else 0.
    for y in range(v0, v1 + 1):
        for x in range(u0, u1 + 1):
            e = ((x - x0) * dx + (y - y0) * dy) * q; e = 0. if e < 0 else 1. if e > 1 else e; ax, ay = x - x0 - dx * e, y - y0 - dy * e; rr = r0 + (r1 - r0) * e; a = rr - math.sqrt(ax * ax + ay * ay) + .5
            if a > 0:
                if rr < .5: a *= rr * 2
                a = (1. if a > 1 else a) * al; b = 1 - a; im[y, x, 0] = np.uint8(im[y, x, 0] * b + c0 * a + .5); im[y, x, 1] = np.uint8(im[y, x, 1] * b + c1 * a + .5); im[y, x, 2] = np.uint8(im[y, x, 2] * b + c2 * a + .5)
@njit(cache=True, fastmath=True)
def _poly(im, X, Y, n, c0, c1, c2, al):
    """flat patch of paper (convex), screen pixels"""
    h, w = im.shape[:2]; y0, y1 = 1e9, -1e9
    for i in range(n): y0 = min(y0, Y[i]); y1 = max(y1, Y[i])
    for y in range(max(0, int(math.ceil(y0))), min(h - 1, int(math.floor(y1))) + 1):
        a, b = 1e9, -1e9
        for i in range(n):
            j = i + 1 if i + 1 < n else 0; p, q = Y[i], Y[j]
            if (p <= y) != (q <= y): x = X[i] + (X[j] - X[i]) * (y - p) / (q - p); a = min(a, x); b = max(b, x)
        for x in range(max(0, int(math.ceil(a - .5))), min(w - 1, int(math.floor(b + .5))) + 1):
            if al >= .999: im[y, x, 0] = np.uint8(c0); im[y, x, 1] = np.uint8(c1); im[y, x, 2] = np.uint8(c2)
            else: b_ = 1 - al; im[y, x, 0] = np.uint8(im[y, x, 0] * b_ + c0 * al + .5); im[y, x, 1] = np.uint8(im[y, x, 1] * b_ + c1 * al + .5); im[y, x, 2] = np.uint8(im[y, x, 2] * b_ + c2 * al + .5)
@njit(cache=True, fastmath=True)
def _on(x, y, k, cf, sf, k2, p, r, F, cx, cy, k1, near):
    """a point of the flat sheet -> rolled about one line (paper bends about one line at a time), with a little twist -> the picture. returns screen x, y, distance, and + if we see its face there"""
    s = x * cf + y * sf; t = -x * sf + y * cf; a = k * s
    if abs(k) > 1e-4: z = (1 - math.cos(a)) / k; s = math.sin(a) / k
    else: z = 0.
    bx, by, bz = s * cf - t * sf, s * sf + t * cf, z + k2 * x * y; X = p[0] + r[0, 0] * bx + r[0, 1] * by + r[0, 2] * bz; Y = p[1] + r[1, 0] * bx + r[1, 1] * by + r[1, 2] * bz; Z = p[2] + r[2, 0] * bx + r[2, 1] * by + r[2, 2] * bz
    if Y < near * .5: return 0., 0., -1., 0.
    nx, ny, nz = -math.sin(a) * cf - k2 * y, -math.sin(a) * sf - k2 * x, math.cos(a); f = -((r[0, 0] * nx + r[0, 1] * ny + r[0, 2] * nz) * X + (r[1, 0] * nx + r[1, 1] * ny + r[1, 2] * nz) * Y + (r[2, 0] * nx + r[2, 1] * ny + r[2, 2] * nz) * Z)
    g = F / Y; g = g * (1 + k1 * min(1.2, (X * X + Z * Z) / (Y * Y))) if k1 != 0 else g; return cx + X * g, cy - Z * g, Y, f
@njit(cache=True, fastmath=True)
def _line(im, X, Y, V, n, w, seed, v, K, c0, c1, c2, al):
    """a pen line through screen points (frame pixels), with the engine's own wobble, swell and tapered ends. V = may be seen"""
    L = 0.
    for i in range(1, n): L += math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1])
    if L < 1.5: return
    ph = seed * 2.399 + v * .7; m = min(1., w / 9, L / 150); s = 0.; px = py = pr = 0.; st = 14. if L > 60 else 6.
    for i in range(n):
        d = math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1]) if i else 0.; k = max(1, int(d / st)) if i else 1
        for j in range(1, k + 1):
            e = j / k if i else 1.; o = i - 1 if i else 0; x, y = X[o] + (X[i] - X[o]) * e, Y[o] + (Y[i] - Y[o]) * e; u = s + d * e; r = w * (1 + .13 * math.sin(u / 66 + ph)) * (1 - .3 * math.exp(-u / 18) - .3 * math.exp(-(L - u) / 28)) / 2 * K; x = (x + m * (2.2 * math.sin(u / 44 + ph) + .9 * math.sin(ph * 5))) * K; y = (y + m * (2.2 * math.cos(u / 56 + ph * 2) + .9 * math.cos(ph * 7))) * K
            if i and V[i]: _cap(im, px, py, pr, x, y, r, c0, c1, c2, al)
            px, py, pr = x, y, r
        s += d
@njit(cache=True, fastmath=True)
def _sheet(im, K, v, p, r, w, h, k, ph, k2, F, cx, cy, k1, ink, ton, lw, wr, seed, hal, lit, art, AI, AS, AP, near, G, QF, QN, QZ, FC, SH):
    cf, sf = math.cos(ph), math.sin(ph); ext = abs(w * cf) / 2 + abs(h * sf) / 2; g0 = F / p[1]; m = max(w, h) * g0; ns = 1 if abs(k) * ext < .06 and abs(k2) < .02 else max(2, min(9, int(abs(k) * ext * 2 / .30) + 2)); ns = min(ns, max(1, int(ext * 2 * g0 / 26))); lw = max(3.6, lw * min(1.45, max(.12, F / 200. / p[1])))
    ar = 0.
    for q in range(ns):                                                     # the sheet is cut into strips across its bend, every strip is flat
        a, b = -ext + 2 * ext * q / ns, -ext + 2 * ext * (q + 1) / ns; n = 4; s1, t1, f1 = G[0], G[1], G[2]; s2, t2, f2 = G[3], G[4], G[5]
        for c in range(4): x, y = (-w / 2 if c == 0 or c == 3 else w / 2), (h / 2 if c < 2 else -h / 2); s1[c] = x * cf + y * sf; t1[c] = -x * sf + y * cf; f1[c] = 1
        if ns > 1:
            for side in range(2):
                lim, sg = (a - 1e-9, 1.) if side == 0 else (b + 1e-9, -1.); o = 0
                for c in range(n):
                    d = c + 1 if c + 1 < n else 0; i0, i1 = (s1[c] - lim) * sg >= 0, (s1[d] - lim) * sg >= 0
                    if i0: s2[o] = s1[c]; t2[o] = t1[c]; f2[o] = f1[c]; o += 1
                    if i0 != i1: e = (lim - s1[c]) / (s1[d] - s1[c]); s2[o] = lim; t2[o] = t1[c] + (t1[d] - t1[c]) * e; f2[o] = 2 + side if i0 else f1[c]; o += 1      # 1 = real edge of the paper up to the next corner, 2 / 3 = only a cut (lower / upper side)
                n = o
                for c in range(n): s1[c] = s2[c]; t1[c] = t2[c]; f1[c] = f2[c]
        QN[q] = n
        if n < 3: QN[q] = 0; continue
        z = 0.; f = 0.; mx = my = 0.
        for c in range(n):
            x, y = s1[c] * cf - t1[c] * sf, s1[c] * sf + t1[c] * cf; mx += x / n; my += y / n; X, Y, D_, _ = _on(x, y, k, cf, sf, k2, p, r, F, cx, cy, k1, near)
            if D_ < 0: n = 0; break
            G[6 + q, c] = X; G[16 + q, c] = Y; QF[q, c] = int(f1[c]); z += D_
        QN[q] = n
        if n == 0: continue
        QZ[q] = z / n; _, _, _, f = _on(mx, my, k, cf, sf, k2, p, r, F, cx, cy, k1, near); FC[q] = 1. if f > 0 else -1.; a_ = k * (mx * cf + my * sf); nx, ny, nz = -math.sin(a_) * cf - k2 * my, -math.sin(a_) * sf - k2 * mx, math.cos(a_); e = FC[q] * ((r[0, 0] * nx + r[0, 1] * ny + r[0, 2] * nz) * lit[0] + (r[1, 0] * nx + r[1, 1] * ny + r[1, 2] * nz) * lit[1] + (r[2, 0] * nx + r[2, 1] * ny + r[2, 2] * nz) * lit[2]); SH[q] = max(0., e) + .22 * max(0., -e)
        for c in range(n): d = c + 1 if c + 1 < n else 0; ar += (G[6 + q, c] * G[16 + q, d] - G[6 + q, d] * G[16 + q, c]) * (1 if FC[q] > 0 else -1)
    nar = abs(ar) / 2 / (m + 1e-6); th = min(1., max(.0, (nar - 3) / (lw * 6.))); wl = max(3., lw * (.36 + .64 * th)); dimm = .42 + .58 * th; hw = hal * min(1.6, max(.3, lw / 14)) * (.4 + .6 * th)      # a sheet seen edge-on is one thin line, not four thick ones
    if hw > .3:
        for q in range(ns):
            for c in range(QN[q]):
                if QF[q, c] == 1: d = c + 1 if c + 1 < QN[q] else 0; _cap(im, G[6 + q, c] * K, G[16 + q, c] * K, (wl / 2 + hw) * K, G[6 + q, d] * K, G[16 + q, d] * K, (wl / 2 + hw) * K, 9., 7., 6., .82)
    od = np.argsort(-QZ[:ns]) if ns > 1 else np.zeros(1, np.int64); X, Y = G[26], G[27]
    for z_ in range(ns):
        q = od[z_]; n = QN[q]
        if n < 3: continue
        f = ton[3] * SH[q]; bk = 1. if FC[q] > 0 else .74
        for c in range(n): X[c] = G[6 + q, c] * K; Y[c] = G[16 + q, c] * K
        _poly(im, X, Y, n, min(255., (ton[0] + f) * bk), min(255., (ton[1] + f) * bk), min(255., (ton[2] + f) * bk), 1.)
        for c in range(n):
            d = c + 1 if c + 1 < n else 0; fl = QF[q, c]
            if fl != 1:                                                     # where the paper turns away from us, its fold is a line too
                j = q - 1 if fl == 2 else q + 1
                if j < 0 or j >= ns or QN[j] < 3 or FC[j] == FC[q]: continue
            x, y, x_, y_ = X[c], Y[c], X[d], Y[d]; _cap(im, x, y, wl / 2 * K, x_, y_, wl / 2 * K, ink[0] * dimm, ink[1] * dimm, ink[2] * dimm, 1.)
    V = np.ones(40, np.bool_); X, Y = G[26], G[27]
    if wr > .01 and m > 70 and nar > 24:                                      # writing: words, not a grey pattern
        for ln in range(5):
            u = wr * 5 - ln
            if u <= 0: break
            yy = h * (.31 - .15 * ln); e0 = -w * .37; e1 = e0 + (w * (.74 if ln != 4 else .36)) * min(1., u); g = seed * 3.7 + ln * 1.9; wd = 0; x = e0
            while x < e1 - w * .03:
                xe = min(x + w * (.13 + .17 * abs(math.sin(g + wd * 2.3))), e1); n = max(3, min(30, int((xe - x) * g0 / 12))); ok = True
                for j in range(n):
                    q_ = x + (xe - x) * j / (n - 1); X[j], Y[j], D_, f = _on(q_, yy + h * .013 * math.sin(q_ / w * 52 + g) * (1. if g0 * h > 180 else .4), k, cf, sf, k2, p, r, F, cx, cy, k1, near); V[j] = f > 0
                    if D_ < 0: ok = False; break
                if ok: _line(im, X, Y, V, n, wl * .55, g + wd, v, K, ink[0] * .80, ink[1] * .80, ink[2] * .80, 1.)
                x = xe + w * .05; wd += 1
    if art >= 0:
        both = art >= 1000; art = art - 1000 if both else art                      # +1000: printed on both sides, turned over the short edge: upright again after an end-over-end flip
        da = dimm * min(1., max(.12, ink[3])); lk = min(1., (m / 520.) ** .8)                                          # a small page carries thinner lines, and its smallest strokes are left out
        for ss in range((AI[art, 1] - AI[art, 0]) * (2 if both else 1)):
            s = AI[art, 0] + ss % (AI[art, 1] - AI[art, 0]); fc = 1. if ss < AI[art, 1] - AI[art, 0] else -1.
            n = 0; i0, i1 = int(AS[s, 0]), int(AS[s, 1]); ok = True; wa = max(2.4, wl * AS[s, 2] * lk); l_ = 0.
            for i in range(i0 + 1, i1): l_ += math.hypot((AP[i, 0] - AP[i - 1, 0]) * w, (AP[i, 1] - AP[i - 1, 1]) * h) * g0
            if l_ < 2.6 * wa and lk < 1: continue
            for i in range(i0, i1):
                x, y = AP[i, 0] * w, AP[i, 1] * h * fc
                if i > i0:                                                    # long straight lines follow the bend of the paper
                    x_, y_ = AP[i - 1, 0] * w, AP[i - 1, 1] * h * fc; c_ = max(1, min(6, int(math.hypot(x - x_, y - y_) * g0 / 40)))
                else: x_, y_, c_ = x, y, 1
                for j in range(1, c_ + 1):
                    if n >= 39: _line(im, X, Y, V, n, wa, seed + s, v, K, AS[s, 3] * da, AS[s, 4] * da, AS[s, 5] * da, 1.); X[0], Y[0], V[0] = X[n - 1], Y[n - 1], V[n - 1]; n = 1
                    e = j / c_; X[n], Y[n], D_, f = _on(x_ + (x - x_) * e, y_ + (y - y_) * e, k, cf, sf, k2, p, r, F, cx, cy, k1, near); V[n] = f * fc > 0; n += 1
                    if D_ < 0: ok = False
            if ok and n > 1: _line(im, X, Y, V, n, wa, seed + s, v, K, AS[s, 3] * da, AS[s, 4] * da, AS[s, 5] * da, 1.)
@njit(cache=True, fastmath=True)
def _sheets(im, K, v, A_, b_, F, cx, cy, k1, P, R, S, B, INK, TON, WD, WR, SEED, HAL, LIT, ART, AI, AS, AP, near, WW, HH):
    G = np.zeros((28, 40)); QF = np.zeros((10, 12), np.int32); QN = np.zeros(10, np.int32); QZ, FC, SH = np.zeros(10), np.zeros(10), np.zeros(10); r = np.zeros((3, 3)); p = np.zeros(3)
    for i in range(len(P)):
        for a in range(3):
            p[a] = A_[a, 0] * P[i, 0] + A_[a, 1] * P[i, 1] + A_[a, 2] * P[i, 2] + b_[a]
            for b in range(3): r[a, b] = A_[a, 0] * R[i, 0, b] + A_[a, 1] * R[i, 1, b] + A_[a, 2] * R[i, 2, b]
        if p[1] < near: continue
        g = F / p[1]; m = max(S[i, 0], S[i, 1]) * g * .75; x, y = cx + p[0] * g, cy - p[2] * g
        if x < -m or x > WW + m or y < -m or y > HH + m or INK[i, 3] < .02: continue
        _sheet(im, K, v, p, r, S[i, 0], S[i, 1], B[i, 0], B[i, 1], B[i, 2], F, cx, cy, k1, INK[i], TON[i], WD[i], WR[i], SEED[i], HAL[i], LIT, ART[i], AI, AS, AP, near, G, QF, QN, QZ, FC, SH)
ARTS, _AK = [], {}
def art(strokes, name=None):
    """register a drawing that a sheet can carry: list of (points in -.5 .. .5 of the sheet, width, colour) -> its number"""
    name = name or len(ARTS)
    if name in _AK: return _AK[name]
    ARTS.append(strokes); _AK[name] = len(ARTS) - 1; art.pack = None; return _AK[name]
def _pack():
    if getattr(art, 'pack', None) is None:
        I, S, P = [], [], []
        for a in ARTS:
            i = len(S)
            for q, w, col in a: S.append((len(P), len(P) + len(q), w, *col)); P += [tuple(z) for z in q]
            I.append((i, len(S)))
        art.pack = (A(I or [(0, 0)], np.int64).reshape(-1, 2), A(S or [(0, 0, 0, 0, 0, 0)], float).reshape(-1, 6), A(P or [(0, 0)], float).reshape(-1, 2))
    return art.pack
def sheets(c, P, R, S, bend=None, ink=WH, tone=CARD, shade=30., w=12., write=0., seed=None, halo=5., light=(-.35, .55, .75), arts=None, order=None, dim=1., near=.8):
    """draw N sheets. P (N,3) centres, R (N,3,3) columns right / up / face, S (N,2) or (w, h), bend (N,3) = curvature (1/units), its direction (0 = rolls sideways, pi/2 = top and bottom come up), twist.
    ink one colour or (N,3), dim 0..1 how bright each line is, tone = colour of the paper, shade = how much lighter it gets towards the light, write 0..1 how much is written on it, halo = dark gap round it (frame px), order = drawing order (default far to near)"""
    P = np.asarray(P, float).reshape(-1, 3); n = len(P)
    if not n: return
    up = lambda x, *s: np.ascontiguousarray(np.broadcast_to(np.asarray(x, float), (n,) + s)).copy(); A_ = np.ascontiguousarray(c.cr @ c.oR); b_ = c.cr @ (c.oP - c.oR @ c.oP - c.cp); F = M.Z * M.D * c.cf; cx, cy = M.W / 2 + c.pp[0], M.H / 2 + c.pp[1]; R = np.asarray(R, float).reshape(-1, 3, 3); S = up(S, 2); B = np.zeros((n, 3)) if bend is None else up(bend, 3); col = up(ink, 3) if np.ndim(ink) == 1 else np.asarray(ink, float); d = up(dim); I = np.c_[np.clip(col * d[:, None] + (1 - d)[:, None] * A(CARD, float), 0, 255), d]; T = np.c_[up(tone, 3), up(shade)]; W_ = up(w); wr = up(write); sd = np.arange(n) * 1.37 if seed is None else up(seed); ha = up(halo); AR = np.full(n, -1, np.int64) if arts is None else np.asarray(arts, np.int64); L = np.asarray(light, float) @ A_.T; L = L / np.linalg.norm(L); y = P @ A_[1] + b_[1]; o = np.argsort(-y, kind='stable') if order is None else np.asarray(order); R = np.ascontiguousarray(np.broadcast_to(R, (n, 3, 3))); AI, AS, AP = _pack(); v = float(c.v); k1 = float(c.k1); a = (A_, b_, F, cx, cy, k1, P[o], R[o], S[o], B[o], I[o], T[o], W_[o], wr[o], sd[o], ha[o], L, AR[o], AI, AS, AP, near, M_W, M_H)
    def f(im): _sheets(im, float(c.K), v, *a)
    c._do(f); log = getattr(type(c), 'LOG', None)
    if log is not None:                                                     # lab/flow_meter.py is watching: tell it about every sheet as one stroke
        q, yy = c._p(np.einsum('nij,nj->ni', R[o], np.c_[S[o] / 2 * (-1, 1), np.zeros(n)]) + P[o]); q2, _ = c._p(P[o] * 2 - (np.einsum('nij,nj->ni', R[o], np.c_[S[o] / 2 * (-1, 1), np.zeros(n)]) + P[o])); [log.append(('pen', round(float(s), 3), np.stack([a_, b__]), 0., 1., float(np.clip(w_ * D / z * c.cf, 3, 26)), tuple(i_[:3]), c.q is not None)) for s, a_, b__, z, w_, i_ in zip(sd[o], q, q2, yy, W_[o], I[o]) if z > near and i_[3] > .3]
# ================================================================ flight
@njit(cache=True, fastmath=True)
def _fly(P, V, Q, W_, BN, BV, S, sig, rest, stiff, wind, H, hx, hy, hs, dt, sub, n, T0, OP, OQ, OB, OL, rep, floor, mu):
    """N sheets, free of each other. Kirchhoff's equations of a plate in air (its own inertia plus the air it drags along) with lift, drag and lift by turning. wind (T, 3) or (T, N, 3). H (T or 1, nx, ny) = height of whatever lies below"""
    N = len(P); g = 39.2; h_ = dt / sub; u, w, F_, Tq, a, b = np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3), np.zeros(3); R = np.zeros((3, 3))
    for i in range(N):
        wd, hh = S[i, 0], S[i, 1]; Ar = wd * hh; m = sig[i] * Ar; ch = math.sqrt(Ar); ma = .785 * .62 * Ar * ch; m3 = m + ma; I1, I2, I3 = m * hh * hh / 12 + .0245 * hh ** 4 * wd * .8, m * wd * wd / 12 + .0245 * wd ** 4 * hh * .8, m * (wd * wd + hh * hh) / 12 + .002 * Ar * ch ** 3; land = -1.; still = 0
        for t in range(n):
            OP[t, i] = P[i]; OQ[t, i] = Q[i]; OB[t, i] = BN[i]
            if t < T0[i]: continue
            if still > 10: continue
            tt = min(t, len(wind) - 1); hh_ = H[min(t, len(H) - 1)]
            for _ in range(sub):
                q0, q1, q2, q3 = Q[i]; R[0, 0] = 1 - 2 * (q2 * q2 + q3 * q3); R[0, 1] = 2 * (q1 * q2 - q3 * q0); R[0, 2] = 2 * (q1 * q3 + q2 * q0); R[1, 0] = 2 * (q1 * q2 + q3 * q0); R[1, 1] = 1 - 2 * (q1 * q1 + q3 * q3); R[1, 2] = 2 * (q2 * q3 - q1 * q0); R[2, 0] = 2 * (q1 * q3 - q2 * q0); R[2, 1] = 2 * (q2 * q3 + q1 * q0); R[2, 2] = 1 - 2 * (q1 * q1 + q2 * q2)
                for k in range(3): a[k] = V[i, k] - wind[tt, i if wind.shape[1] > 1 else 0, k]
                for k in range(3): u[k] = R[0, k] * a[0] + R[1, k] * a[1] + R[2, k] * a[2]; w[k] = W_[i, k]
                U = math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2) + 1e-9; sa = abs(u[2]) / U; ut = math.sqrt(u[0] ** 2 + u[1] ** 2) + 1e-9; ca = ut / U
                # height above what lies below: a cushion of air under a flat sheet
                fx, fy = (P[i, 0] - hx) / hs, (P[i, 1] - hy) / hs; ix, iy = min(max(int(fx), 0), hh_.shape[0] - 2), min(max(int(fy), 0), hh_.shape[1] - 2); ex, ey = min(max(fx - ix, 0.), 1.), min(max(fy - iy, 0.), 1.); hz = (hh_[ix, iy] * (1 - ex) + hh_[ix + 1, iy] * ex) * (1 - ey) + (hh_[ix, iy + 1] * (1 - ex) + hh_[ix + 1, iy + 1] * ex) * ey if floor else -1e9; gap = P[i, 2] - hz; cush = 1 + 1.6 * math.exp(-max(gap, 0.) / .30) * abs(R[2, 2])
                cd = .06 + 1.75 * sa * sa * cush; dr = -.5 * Ar * U * cd; li = .5 * Ar * U * U * 2.3 * sa * ca; sg = -1. if u[2] > 0 else 1.                          # lift stands across the motion, on the side the air pushes
                for k in range(3): F_[k] = dr * u[k]
                F_[0] += li * sg * (-(u[2] / U) * u[0] / U); F_[1] += li * sg * (-(u[2] / U) * u[1] / U); F_[2] += li * sg * (1 - (u[2] / U) ** 2)
                kr = .85 * Ar * ch; F_[0] += kr * (w[1] * u[2]); F_[1] += kr * (-w[0] * u[2]); F_[2] += kr * (w[0] * u[1] - w[1] * u[0])                                 # a turning plate climbs like a ball with spin
                for k in range(3): F_[k] += -m * g * R[2, k]
                wi = math.sqrt(w[0] ** 2 + w[1] ** 2); cr = .055 * Ar * ch ** 3 * (.55 * U / ch + 1.1 * wi) + .012 * Ar * ch ** 2; km = .42 * ma                               # the turning moment that makes it swing: air pushes the leading edge up
                Tq[0] = -km * u[1] * u[2] - cr * w[0]; Tq[1] = km * u[0] * u[2] - cr * w[1]; Tq[2] = -.02 * Ar * ch ** 3 * (U + wi) * w[2] - .01 * Ar * w[2]
                if abs(BN[i, 0]) > .02: kd = .10 * Ar * ch * ch * BN[i, 0]; Tq[0] += kd * u[1] * abs(u[2]); Tq[1] += -kd * u[0] * abs(u[2])                                   # a dished sheet rides like a boat
                # corners on the ground
                con = 0.
                if floor and gap < ch * .8:
                    for c in range(8):
                        x = wd / 2 * (-1 if c in (0, 3, 7) else 1 if c in (1, 2, 5) else 0); y = hh / 2 * (1 if c in (0, 1, 4) else -1 if c in (2, 3, 6) else 0); s_ = x * math.cos(BN[i, 1]) + y * math.sin(BN[i, 1]); z = .5 * BN[i, 0] * s_ * s_; X0, X1, X2 = R[0, 0] * x + R[0, 1] * y + R[0, 2] * z, R[1, 0] * x + R[1, 1] * y + R[1, 2] * z, R[2, 0] * x + R[2, 1] * y + R[2, 2] * z; px, py, pz = P[i, 0] + X0, P[i, 1] + X1, P[i, 2] + X2
                        fx, fy = (px - hx) / hs, (py - hy) / hs; ix, iy = min(max(int(fx), 0), hh_.shape[0] - 2), min(max(int(fy), 0), hh_.shape[1] - 2); ex, ey = min(max(fx - ix, 0.), 1.), min(max(fy - iy, 0.), 1.); z00, z10, z01, z11 = hh_[ix, iy], hh_[ix + 1, iy], hh_[ix, iy + 1], hh_[ix + 1, iy + 1]; z0 = (z00 * (1 - ex) + z10 * ex) * (1 - ey) + (z01 * (1 - ex) + z11 * ex) * ey; pe = z0 - pz
                        if pe > 0:
                            gx, gy = ((z10 - z00) * (1 - ey) + (z11 - z01) * ey) / hs, ((z01 - z00) * (1 - ex) + (z11 - z10) * ex) / hs; l = math.sqrt(gx * gx + gy * gy + 1); n0, n1, n2 = -gx / l, -gy / l, 1 / l; W0, W1, W2 = R[0, 0] * w[0] + R[0, 1] * w[1] + R[0, 2] * w[2], R[1, 0] * w[0] + R[1, 1] * w[1] + R[1, 2] * w[2], R[2, 0] * w[0] + R[2, 1] * w[1] + R[2, 2] * w[2]; v0, v1, v2 = V[i, 0] + W1 * X2 - W2 * X1, V[i, 1] + W2 * X0 - W0 * X2, V[i, 2] + W0 * X1 - W1 * X0; vn = v0 * n0 + v1 * n1 + v2 * n2; fn = max(0., m * (900. * min(pe, .25) - 34. * vn)) / 4; tx, ty, tz = v0 - vn * n0, v1 - vn * n1, v2 - vn * n2; vt = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-6; ff = min(mu * fn, m * 30. * vt / 4) / vt; f0, f1, f2 = fn * n0 - ff * tx, fn * n1 - ff * ty, fn * n2 - ff * tz; con += 1
                            for k in range(3): F_[k] += R[0, k] * f0 + R[1, k] * f1 + R[2, k] * f2
                            m0, m1, m2 = X1 * f2 - X2 * f1, X2 * f0 - X0 * f2, X0 * f1 - X1 * f0
                            for k in range(3): Tq[k] += R[0, k] * m0 + R[1, k] * m1 + R[2, k] * m2
                    if con > 0:
                        if land < 0: land = t
                        for k in range(3): Tq[k] -= 5. * (I1 if k == 0 else I2 if k == 1 else I3) * w[k]
                for k in range(3): u[k] = R[0, k] * V[i, 0] + R[1, k] * V[i, 1] + R[2, k] * V[i, 2]                                                                  # body speed (without the wind) carries the momentum
                d0 = (F_[0] + m * u[1] * w[2] - m3 * u[2] * w[1]) / m; d1 = (F_[1] + m3 * u[2] * w[0] - m * u[0] * w[2]) / m; d2 = (F_[2] + m * u[0] * w[1] - m * u[1] * w[0]) / m3
                e0 = (Tq[0] + (I2 - I3) * w[1] * w[2]) / I1; e1 = (Tq[1] + (I3 - I1) * w[2] * w[0]) / I2; e2 = (Tq[2] + (I1 - I2) * w[0] * w[1]) / I3
                u[0] += d0 * h_; u[1] += d1 * h_; u[2] += d2 * h_; sp = math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2)
                if sp > 26: u[0], u[1], u[2] = u[0] * 26 / sp, u[1] * 26 / sp, u[2] * 26 / sp
                w[0] += e0 * h_; w[1] += e1 * h_; w[2] += e2 * h_; sw = math.sqrt(w[0] ** 2 + w[1] ** 2 + w[2] ** 2)
                if sw > 24: w[0], w[1], w[2] = w[0] * 24 / sw, w[1] * 24 / sw, w[2] * 24 / sw
                a0 = sw * h_
                if a0 > 1e-9:
                    s_ = math.sin(a0 / 2) / (sw + 1e-12); r0, r1, r2, r3 = math.cos(a0 / 2), w[0] * s_, w[1] * s_, w[2] * s_; q0, q1, q2, q3 = q0 * r0 - q1 * r1 - q2 * r2 - q3 * r3, q0 * r1 + q1 * r0 + q2 * r3 - q3 * r2, q0 * r2 - q1 * r3 + q2 * r0 + q3 * r1, q0 * r3 + q1 * r2 - q2 * r1 + q3 * r0; l = math.sqrt(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3); Q[i, 0], Q[i, 1], Q[i, 2], Q[i, 3] = q0 / l, q1 / l, q2 / l, q3 / l
                for k in range(3): V[i, k] = R[k, 0] * u[0] + R[k, 1] * u[1] + R[k, 2] * u[2]; W_[i, k] = w[k]
                for k in range(3): P[i, k] += V[i, k] * h_
                # bending: the edges trail behind, a little late, and swing on
                ld = max(-1.6, min(1.6, -u[2] * U / (g * sig[i]) * .55)); tg = rest[i, 0] + ld * stiff[i]; f_ = 21.; BV[i, 0] += (f_ * f_ * (tg - BN[i, 0]) - 2 * .32 * f_ * BV[i, 0]) * h_; BN[i, 0] += BV[i, 0] * h_; BN[i, 1] = rest[i, 1]; BN[i, 2] += (rest[i, 2] + .010 * w[0] * w[1] * .2 - BN[i, 2]) * 6 * h_
            sv = math.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2) + .3 * math.sqrt(W_[i, 0] ** 2 + W_[i, 1] ** 2 + W_[i, 2] ** 2); still = still + 1 if con > 0 and sv < .35 and len(H) == 1 else 0
        OL[i] = land
def q_of(R):
    """turns (N,3,3) -> quaternions (N,4) w x y z"""
    from scipy.spatial.transform import Rotation as Q; q = Q.from_matrix(np.asarray(R).reshape(-1, 3, 3)).as_quat(); return q[:, [3, 0, 1, 2]]
def r_of(q):
    q = np.asarray(q, float); q = q / (np.linalg.norm(q, axis=-1, keepdims=True) + 1e-12); w, x, y, z = np.moveaxis(q, -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
FLAT = A([[1., 0, 0], [0, 1, 0], [0, 0, 1]])                               # face up, its top away from us
FACE = A([[1., 0, 0], [0, 0, -1], [0, 1, 0]])                              # stands upright, looks at the lens
class Flight:
    """the baked paths of N sheets: at(t) -> P (N,3), R (N,3,3), bend (N,3), alive (N) bool. t0 = when each is let go, land = seconds at which it first touched something (nan = never)"""
    def __init__(s, P, Q, B, S, t0, land, seed): s.P, s.Q, s.B, s.S, s.t0, s.land, s.seed = P, Q, B, S, t0, land, seed; s.n = P.shape[1]; s.len = (len(P) - 1) / F
    def at(s, t):
        f = min(len(s.P) - 1.001, max(0., t * F)); a = int(f); u = f - a; q0, q1 = s.Q[a], s.Q[a + 1]; q1 = np.where((q0 * q1).sum(1, keepdims=True) < 0, -q1, q1); return s.P[a] * (1 - u) + s.P[a + 1] * u, r_of(q0 * (1 - u) + q1 * u), s.B[a] * (1 - u) + s.B[a + 1] * u, t >= s.t0
    def pick(s, i): return Flight(s.P[:, i], s.Q[:, i], s.B[:, i], s.S[i], s.t0[i], s.land[i], s.seed[i])
    def save(s, name): os.makedirs(LF + '/sims', exist_ok=True); np.savez_compressed(f'{LF}/sims/{name}.npz', P=s.P.astype(np.float32), Q=s.Q.astype(np.float32), B=s.B.astype(np.float32), S=s.S, t0=s.t0, land=s.land, seed=s.seed); return s
_FL = {}
def take(name):
    if name not in _FL: d = np.load(f'{LF}/sims/{name}.npz'); _FL[name] = Flight(*(d[k].astype(float) for k in ('P', 'Q', 'B', 'S', 't0', 'land', 'seed')))
    return _FL[name]
def fly(P, V=(0, 0, 0), R=None, W=(0, 0, 0), size=(1.0, 1.4), secs=4., t0=0., wind=(0, 0, 0), ground=None, sig=.267, rest=None, soft=.45, mu=.55, seed=0, sub=20):
    """N sheets let go at P with speed V, turned by R (default: any way), spinning with W (about their own axes). secs = how long. wind = (3,) or (frames, 3) or (frames, N, 3), units a second. ground = height z, or (heights (nx, ny) or (frames, nx, ny), x0, y0, step).
    sig = weight of the paper against air (.267 = office paper at 25 cm a unit; heavier falls faster and swings wider)"""
    g = np.random.default_rng(seed); P = np.asarray(P, float).reshape(-1, 3).copy(); n = len(P); up = lambda x, *s: np.ascontiguousarray(np.broadcast_to(np.asarray(x, float), (n,) + s)).copy(); S = up(size, 2); T = int(secs * F) + 1; w = np.asarray(wind, float); w = w.reshape(1, 1, 3) if w.ndim == 1 else w[:, None] if w.ndim == 2 else w
    if R is None: from scipy.spatial.transform import Rotation as Q_; R = Q_.random(n, random_state=g).as_matrix()
    R = np.broadcast_to(np.asarray(R, float), (n, 3, 3)); rs = np.c_[g.uniform(.06, .30, n) * np.where(g.random(n) < .8, 1, -1), g.choice([0., math.pi / 2, math.pi / 4, -math.pi / 4], n, p=[.25, .45, .15, .15]) + g.normal(0, .12, n), g.normal(0, .05, n)] if rest is None else up(rest, 3)
    if ground is None: H, hx, hy, hs, fl = np.zeros((1, 2, 2)), 0., 0., 1., False
    elif np.ndim(ground) == 0: H, hx, hy, hs, fl = np.full((1, 2, 2), float(ground)), -500., -500., 1000., True
    else: H, hx, hy, hs = ground; H = np.asarray(H, float); H = H[None] if H.ndim == 2 else H; fl = True
    OP, OQ, OB, OL = np.zeros((T, n, 3)), np.zeros((T, n, 4)), np.zeros((T, n, 3)), np.zeros(n); T0 = np.round(up(t0) * F).astype(np.int64)
    _fly(P, up(V, 3), q_of(R), up(W, 3), rs.copy(), np.zeros((n, 3)), S, up(sig), rs, up(soft), np.ascontiguousarray(w), np.ascontiguousarray(H), float(hx), float(hy), float(hs), 1 / F, sub, T, T0, OP, OQ, OB, OL, 0, fl, mu); return Flight(OP, OQ, OB, S, T0 / F, np.where(OL >= 0, OL / F, np.nan), g.uniform(0, 60, n))
# ================================================================ the real page in his hand (baked by longform/sims/paper_flood_page.py)
_PG = {}
QUAD = {366: [(386, 112), (615, -78), (904, 179), (675, 369)], 420: [(398, -12), (684, 39), (585, 425), (332, 393)], 444: [(341, 145), (680, 205), (660, 492), (285, 404)]}       # the page in the picture where its writing is laid out (960 px): tl tr br bl
def _page():
    if not _PG: d = np.load(LF + '/sims/pf_page.npz'); _PG.update(f0=int(d['f'][0]), n=len(d['f']), m=d['m'], C=d['C'].astype(float), FL=d['FL'], Cp=d['Cp'], H=d['H'], PASS=d['PASS'])
    return _PG
def words_on(seed, lines=7, x0=.13, x1=.87, y0=.15, dy=.105, last=.5):
    """writing nobody can read: lines of words in a unit square -> list of (n,2)"""
    g = np.random.default_rng(seed); O = []
    for i in range(lines):
        x = x0; e = x1 if i < lines - 1 else x0 + (x1 - x0) * last
        while x < e - .02: l = min(g.uniform(.09, .24), e - x); u = np.linspace(x, x + l, max(4, int(l * 60))); O.append(np.c_[u, y0 + dy * i + .010 * np.sin(u * 95 + g.uniform(0, 6))]); x += l + .035
    return O
FOLDED = {444}                                                              # this one has a folded corner: its outline comes from the cut-out, not from four straight edges
def _above(P, i, r):
    """how far the page goes on above the photo (source pixels), also in frames where nothing holds on to its writing: the nearest frame that knows is asked"""
    if r not in QUAD: return 340.
    z = next((z for d in range(0, 7) for z in (i - d, i + d) if 0 <= z < P['n'] and P['H'][z].any()), None)
    if z is None: return 340.
    q = np.float64(QUAD[r]) * 4; q = np.c_[q, np.ones(4)] @ P['H'][z].T; return float(np.clip(-(q[:, 1] / q[:, 2]).min(), 0, 340))
def page(c, w=17., col=WH, tone=(30, 25, 21), wr=1.):
    """the page he really holds up is a drawing: dark paper exactly where the real paper is (his fingers stay in front), white outline on its real edge, writing that moves with it. True if there is a page in this frame"""
    P = _page(); f = M.SRCF(c.T); i = f - P['f0']
    if not 0 <= i < P['n'] or P['Cp'][i + 1] == P['Cp'][i]: return False
    v = M.VIEW(c.T); m = P['m'][i]; can = lambda q: np.asarray(q, float) * (v[0, 0], v[1, 1]) + v[:2, 2]; a, b = P['Cp'][i], P['Cp'][i + 1]; C, fl = P['C'][a:b], P['FL'][a:b]; r = next((r for x, y, r in P['PASS'] if x <= f < y), None); W_ = []
    if r in QUAD and P['H'][i].any() and wr > 0:
        Q = cv2.getPerspectiveTransform(np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]), np.float32(QUAD[r]) * 4); X = P['H'][i] @ Q; g = (X[2, 0] * .5 + X[2, 1] * .5 + X[2, 2])
        if abs(g) > 1e-6: W_ = [can((lambda z: z[:, :2] / z[:, 2:])(np.c_[l, np.ones(len(l))] @ X.T)) for l in words_on(r)]
    try: import vert; cy_ = vert.capy(c.T)
    except Exception: cy_ = -9999.
    def ink_(l): m_ = l.mean(0); q_ = np.clip((230 - abs(m_[1] - cy_ + 15)) / 90, 0, 1) * np.clip((900 - abs(m_[0] - M_W / 2)) / 120, 0, 1); return tuple(t_ + (x * .86 - t_) * (1 - .75 * q_) for x, t_ in zip(col, tone))                      # what passes behind his caption goes quiet
    def f_(im):
        K = c.K; A_ = np.diag([K, K, 1.]) @ v @ np.diag([4., 4., 1.]); s = A_[0, 0]; mm = cv2.warpAffine(m, np.float32(A_[:2]), (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR if s > .5 else cv2.INTER_AREA).astype(np.float32) / 255; ys, xs = np.nonzero(mm > .01)
        if not len(ys): return
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; k = np.clip((mm[y0:y1, x0:x1] - .25) / .5, 0, 1)[..., None]; R = im[y0:y1, x0:x1]; q = np.empty_like(R); q[:] = tone; cc = M.Canvas(q, c.T, K, c.v)
        for j, l in enumerate(W_): cc.pen((l - (x0 / K, y0 / K)), ink_(l), w * .55, 1, seed=j)
        R[:] = (R * (1 - k) + q * k + .5).astype(np.uint8)
    c._do(f_); top = v[1, 2]; up_ = _above(P, i, r); real = can(C[fl & (C[:, 1] > 20)]) if fl.any() else np.zeros((0, 2))
    def clip_(q):
        """the part of a shape above the photo"""
        o = []; m_ = len(q)
        for a_ in range(m_):
            p0, p1 = q[a_], q[(a_ + 1) % m_]; i0, i1 = p0[1] < top + 3, p1[1] < top + 3
            if i0: o.append(p0)
            if i0 != i1: o.append(p0 + (p1 - p0) * (top + 3 - p0[1]) / (p1[1] - p0[1]))
        return np.array(o)
    if W_ and r not in FOLDED:                                               # the page is tracked and flat: its four straight edges come from the track in every frame, so nothing flickers. They break off only where his fingers are
        q4 = can((lambda z: z[:, :2] / z[:, 2:])(np.array([(0, 0, 1.), (1, 0, 1), (1, 1, 1), (0, 1, 1)]) @ X.T)); L_ = []
        for j in range(4):                                                  # laid exactly onto the edges of the real page
            a_, b_ = q4[j], q4[(j + 1) % 4]; l_ = np.hypot(*(b_ - a_)) + 1e-6; d_ = (b_ - a_) / l_; n_ = np.array((-d_[1], d_[0])); e_ = 0.
            if len(real): h_ = (real - a_) @ n_; u_ = (real - a_) @ d_; k_ = (np.abs(h_) < 90) & (u_ > .06 * l_) & (u_ < .94 * l_); e_ = float(np.median(h_[k_])) if k_.sum() > 10 else 0.
            L_.append((a_ + n_ * e_, d_))
        for j in range(4):
            (p0, d0), (p1, d1) = L_[j - 1], L_[j]; x_ = d0[0] * d1[1] - d0[1] * d1[0]
            if abs(x_) > .2: q4[j] = p0 + d0 * (((p1 - p0)[0] * d1[1] - (p1 - p0)[1] * d1[0]) / x_)
        pl = clip_(q4) if top > 4 else []
        if len(pl) > 2: c.fill(pl, tone); [c.pen(l[l[:, 1] < top + 6], ink_(l), w * .55, 1, seed=j) for j, l in enumerate(W_) if (l[:, 1] < top + 6).sum() > 1]
        md = cv2.dilate(m, np.ones((15, 15), np.uint8)); Cc = can(C); D_ = np.full(len(Cc), 1e9)
        for j in range(4):
            a_, b_ = q4[j], q4[(j + 1) % 4]; l_ = np.hypot(*(b_ - a_)) + 1e-6; u_ = np.clip((Cc - a_) @ (b_ - a_) / l_ ** 2, 0, 1); D_ = np.minimum(D_, np.hypot(*(Cc - a_ - u_[:, None] * (b_ - a_)).T)); E_ = a_ + np.linspace(0, 1, 81)[:, None] * (b_ - a_); z_ = np.int32((E_ - v[:2, 2]) / (v[0, 0], v[1, 1]) / 4); in_ = (z_[:, 0] >= 0) & (z_[:, 0] < m.shape[1]) & (z_[:, 1] >= 0) & (z_[:, 1] < m.shape[0]); ok = (E_[:, 1] < top + 8) & (top > 4); ok[in_] |= md[z_[in_, 1], z_[in_, 0]] > 110; e_ = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
            for x0_, x1_ in zip(e_[::2], e_[1::2]): x1_ - x0_ > 4 and c.pen(E_[x0_:x1_], col, w, 1, seed=80 + j, wob=.5)
        fl = fl & (D_ > 44) & (Cc[:, 1] > top + 460 if top > 4 else True)    # only what is not a straight edge (a folded corner) still comes from the cut-out
    elif top > 4 and (C[:, 1] < 14).sum() > 6 and up_ > 40:                    # no hold on the page (it is turning) and the photo ends in the middle of it: its two edges simply go on, as far as the nearest tracked frame says
        u = C[C[:, 1] < 14]; xa, xb = u[:, 0].min(), u[:, 0].max(); sl = lambda x0: (lambda q: float(np.median(np.diff(q[np.argsort(q[:, 1])][::6, 0]) / np.maximum(1, np.diff(q[np.argsort(q[:, 1])][::6, 1])))) if len(q) > 20 else 0.)(C[(np.abs(C[:, 0] - x0) < 260) & (C[:, 1] > 14) & (C[:, 1] < 260)]); h_ = max(60., up_); q4 = can([(xa - np.clip(sl(xa), -2, 2) * h_, -h_), (xb - np.clip(sl(xb), -2, 2) * h_, -h_), (xb, 12), (xa, 12)]); c.fill(clip_(q4), tone); c.pen(q4[[3, 0, 1, 2]], col, w, 1, seed=80, wob=.5)
    n = len(C); st = np.flatnonzero(~fl); o = int(st[0]) if len(st) else 0; C, fl = np.roll(C, -o, 0), np.roll(fl, -o); j = 0; s_ = 0
    while j < n:
        if not fl[j]: j += 1; continue
        k = j
        while k + 1 < n and fl[k + 1]: k += 1
        if k - j > 8: c.pen(can(C[j:k + 1]), col, w, 1, seed=90 + s_, wob=.5); s_ += 1
        j = k + 1
    return True
# ================================================================ masses: a surface shingled with sheets
def curl(turn=1.3, lean=.96, pw=1.7, n=240):
    """profile of a swell, foot first: how far forward, how high, which way the surface runs, along its own length 0..1. turn = how far it bends over (.35 a hill, .8 a wall, 1.35 a breaker that curls in on itself). Height = 1"""
    s = np.linspace(0, 1, n); ph = math.pi * lean - math.pi * turn * s ** pw; d = np.r_[0, np.cumsum((np.cos(ph[1:]) + np.cos(ph[:-1])) / 2)] / (n - 1); z = np.r_[0, np.cumsum((np.sin(ph[1:]) + np.sin(ph[:-1])) / 2)] / (n - 1); k = z.max(); return s, d / k, z / k, ph, 1 / k
class Swell:
    """a wave made of paper. Every sheet has a place on it: a = across (-1 .. 1), m = how much paper lies between it and the lip. The wave grows by letting more paper up from below, so the sheets keep their size.
    at(H, foot, beta, turn, flow, ...) -> P, R, S, bend, s (0 foot .. 1 lip), alive"""
    def __init__(s, wid=9., length=24., da=.62, dm=.52, size=(1., 1.4), seed=5, jit=.30):
        g = np.random.default_rng(seed); na, nm = int(wid / da), int(length / dm); a, m = np.meshgrid((np.arange(na) + .5) / na * 2 - 1, (np.arange(nm) + .5) * dm, indexing='ij'); s.a = (a + g.uniform(-.6, .6, a.shape) / na * 1.6).ravel(); s.m = (m + g.uniform(-.5, .5, a.shape) * dm * .9 + (np.arange(na)[:, None] % 2) * dm * .5).ravel(); s.n = n = len(s.a); s.wid = wid; s.S = np.asarray(size, float) * g.uniform(.92, 1.1, (n, 1)); s.seed = g.uniform(0, 60, n); s.r = g.normal(0, 1, (n, 3)); s.u = g.random((n, 4)); s.jit = jit; s.B0 = np.c_[g.normal(.12, .15, n), np.full(n, math.pi / 2) + g.normal(0, .35, n), g.normal(0, .04, n)]
    def at(s, H=9., foot=(-1.5, 8., -5.), beta=-.72, turn=1.32, lean=.96, flow=0., env=None, trem=0., t=0., flare=1.):
        u, d, z, ph, L = curl(turn, lean); h = H * (env(s.a) if env else 1 - .30 * s.a ** 2 + .05 * np.sin(s.a * 5 + 1) + .03 * np.sin(s.a * 11)); L_ = L * h; q = 1 - (s.m - flow) / np.maximum(L_, 1e-3); ok = (q > 0) & (q <= 1); q_ = np.clip(q, 0, 1); D_, Z_, F_ = np.interp(q_, u, d) * h, np.interp(q_, u, z) * h, np.interp(q_, u, ph)
        dr, e = A((math.cos(beta), math.sin(beta), 0)), A((-math.sin(beta), math.cos(beta), 0)); P = A(foot, float) + e * (s.a * s.wid / 2)[:, None] + dr * (D_ - .10 * h * s.a ** 2)[:, None]; P[:, 2] += Z_; T = np.cos(F_)[:, None] * dr + np.sin(F_)[:, None] * A((0, 0, 1.)); N = np.cross(e, T); X = np.cross(T, N); R = np.stack([X, T, N], -1); lip = np.clip((q_ - .72) / .28, 0, 1); w = s.u[:, 0] * 6.28 + t * (5 + 5 * s.u[:, 1])
        r1, r2, r3 = s.r[:, 0] * s.jit * (.55 + .8 * lip), .10 + s.r[:, 1] * .10 - .50 * lip * s.u[:, 2] * flare, s.r[:, 2] * .10; r2 = r2 + trem * .10 * np.sin(w) * (.4 + lip); r3 = r3 + trem * .07 * np.cos(w * 1.1); R = np.einsum('nij,njk->nik', R, euler(r1, r2, r3)); P = P + N * (s.u[:, 3] * .32 - .10 + .25 * lip * s.u[:, 2] * flare)[:, None]; B = s.B0.copy(); B[:, 0] += .30 * lip * (.2 + s.u[:, 1]) * flare; return P, R, s.S, B, q_, ok
    def under(s, k=1.7):
        """the paper below the paper: a coarser layer without lines that closes the gaps"""
        o = Swell(s.wid, 40., .95, .95, (k, k), seed=77, jit=.05); o.S = np.full((o.n, 2), k); return o
def euler(rz, rx, ry):
    """many small turns at once: about the face, then about the width, then about the length of the sheet"""
    cz, sz, cx, sx, cy, sy = np.cos(rz), np.sin(rz), np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry); o, z = np.ones_like(cz), np.zeros_like(cz); Z = np.stack([np.stack([cz, -sz, z], -1), np.stack([sz, cz, z], -1), np.stack([z, z, o], -1)], -2); X = np.stack([np.stack([o, z, z], -1), np.stack([z, cx, -sx], -1), np.stack([z, sx, cx], -1)], -2); Y = np.stack([np.stack([cy, z, sy], -1), np.stack([z, o, z], -1), np.stack([-sy, z, cy], -1)], -2); return Z @ X @ Y
class Heap:
    """a hill of paper: sheets lie where they lie (x, y), the height under them is a function h(x, y) -> z that may change. at(h) -> P, R, S, bend"""
    def __init__(s, x=(-7., 7.), y=(1.2, 12.), step=.70, size=(1., 1.4), seed=8, tilt=.16, yaw=3.2):
        g = np.random.default_rng(seed); nx, ny = int((x[1] - x[0]) / step), int((y[1] - y[0]) / (step * .8)); X, Y = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny, indexing='ij'); X = X + (np.arange(ny)[None] % 2) * .5 / nx; s.x = (x[0] + (x[1] - x[0]) * X + g.uniform(-.45, .45, X.shape) * step).ravel(); s.y = (y[0] + (y[1] - y[0]) * Y + g.uniform(-.45, .45, X.shape) * step).ravel(); s.n = n = len(s.x); s.S = np.asarray(size, float) * g.uniform(.9, 1.1, (n, 1)); s.seed = g.uniform(0, 60, n); s.yaw = g.uniform(-yaw / 2, yaw / 2, n); s.t = g.normal(0, tilt, (n, 2)); s.dz = g.uniform(0, .22, n); s.B = np.c_[g.normal(.10, .16, n), g.uniform(0, math.pi, n), g.normal(0, .05, n)]; s.u = g.random((n, 3))
    def at(s, h, t=0., trem=0., x=None, y=None):
        X, Y = s.x if x is None else x, s.y if y is None else y; e = .22; z = h(X, Y); gx, gy = (h(X + e, Y) - h(X - e, Y)) / (2 * e), (h(X, Y + e) - h(X, Y - e)) / (2 * e); gx, gy = np.clip(gx, -2.5, 2.5), np.clip(gy, -2.5, 2.5); N = np.stack([-gx, -gy, np.ones_like(gx)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); U = A((0, 1., 0)) - N * N[:, 1:2]; U /= np.linalg.norm(U, axis=1, keepdims=True); R = np.stack([np.cross(U, N), U, N], -1); w = s.u[:, 0] * 6.28 + t * (4 + 5 * s.u[:, 1]); R = np.einsum('nij,njk->nik', R, euler(s.yaw, s.t[:, 0] + trem * .10 * np.sin(w), s.t[:, 1] + trem * .10 * np.cos(w * 1.2))); P = np.stack([X, Y, z + s.dz], 1); return P, R, s.S, s.B
# ================================================================ putting them together
def euler_to(R0, R1, u):
    """turns from R0 to R1 (N,3,3), u (N,) 0..1, short way"""
    q0, q1 = q_of(R0), q_of(R1); q1 = np.where((q0 * q1).sum(1, keepdims=True) < 0, -q1, q1); u = np.asarray(u, float)[:, None]; return r_of(q0 * (1 - u) + q1 * u)
class Rain:
    """baked flights that land on whatever is under them, also when it moves: h(x, y, T) -> z. From then on a sheet lies there and goes where the ground goes"""
    def __init__(s, k, T0, h, lie=.10, span=None):
        s.k, s.T0, s.h = k, T0, h; n = len(k.P); s.tl = np.full(k.n, np.inf); s.pl = np.zeros((k.n, 3))
        for f in range(0, n):
            T = T0 + f / F; on = np.isinf(s.tl) & (f / F > k.t0 + .1)
            if on.any(): p = k.P[f]; lo = p[:, 2] - lie < h(p[:, 0], p[:, 1], T); j = np.flatnonzero(on & lo); s.tl[j] = T; s.pl[j] = p[j]
        s.lie = lie; s.v = np.array([(k.P[min(n - 1, int((t - T0) * F))][i] - k.P[max(0, int((t - T0) * F) - 3)][i]) * F / 3 if np.isfinite(t) else np.zeros(3) for i, t in enumerate(s.tl)]).reshape(-1, 3)
    def at(s, T):
        P, R, Bn, on = s.k.at(T - s.T0); a = T - s.tl; j = np.flatnonzero(a > 0)
        if len(j):
            e = 1 - np.exp(-a[j] * 7.); xy = s.pl[j, :2] + s.v[j, :2] * (e / 7. * 1.0)[:, None]; g = .25; z = s.h(xy[:, 0], xy[:, 1], T); gx, gy = (s.h(xy[:, 0] + g, xy[:, 1], T) - z) / g, (s.h(xy[:, 0], xy[:, 1] + g, T) - z) / g; N = np.stack([-gx, -gy, np.ones_like(gx)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); R0 = s.k.at(0)[1][j] * 0; P0, R0, B0, _ = _at_each(s.k, s.tl[j] - s.T0, j); N = np.where((R0[:, :, 2] * N).sum(1, keepdims=True) < 0, -N, N); U = R0[:, :, 1] - N * (R0[:, :, 1] * N).sum(1, keepdims=True); U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9; R1 = np.stack([np.cross(U, N), U, N], -1); R = R.copy(); R[j] = euler_to(R0, R1, e); P = P.copy(); P[j] = np.c_[xy, z + s.lie + .28 * np.exp(-a[j] * 5) * np.abs(np.cos(a[j] * 9)) * (1 - e)]; Bn = Bn.copy(); Bn[j, 0] = B0[:, 0] * (1 - .6 * e)
        return P, R, s.k.S, Bn, on, a
def _at_each(k, t, j):
    f = np.clip(t * F, 0, len(k.P) - 1).astype(int); return k.P[f, j], r_of(k.Q[f, j]), k.B[f, j], None
def join(*L):
    """several groups of sheets into one, so they hide each other correctly. each = dict(P=, R=, S=, bend=, ink=, dim=, write=, seed=, halo=, w=, tone=, shade=, arts=), numbers are spread"""
    L = [l for l in L if l is not None and len(l['P'])]; n = [len(l['P']) for l in L]; o = {}; D_ = dict(ink=(WH, 3), dim=(1., 0), write=(0., 0), seed=(0., 0), halo=(5., 0), w=(13., 0), tone=(CARD, 3), shade=(34., 0), arts=(-1, 0))
    for k in ('P', 'R', 'S', 'bend'): o[k] = np.concatenate([np.broadcast_to(np.asarray(l[k], float), (m,) + np.shape(l[k])[-(2 if k == 'R' else 1):]) for l, m in zip(L, n)]) if L else np.zeros((0, 3))
    for k, (d, w) in D_.items(): o[k] = np.concatenate([np.broadcast_to(np.asarray(l.get(k, d), float), (m, w) if w else (m,)) for l, m in zip(L, n)]) if L else np.zeros(0)
    o['arts'] = o['arts'].astype(np.int64); return o
def hush(c, P, dim, y=None, half=4.2, up=150, down=120, k=.75):
    """whatever passes behind his caption goes quiet while it is there"""
    import vert; q, d = c._p(P); y = vert.capy(c.T) if y is None else y; m = np.clip((q[:, 1] - (y - up - 90)) / 90, 0, 1) * np.clip(((y + down + 90) - q[:, 1]) / 90, 0, 1) * np.clip((half * 200 + 120 - np.abs(q[:, 0] - M.W / 2)) / 120, 0, 1); return dim * (1 - k * m)
def art_from(c, items, plane, size, name, w=15., centre=None, **kw):
    """a solid thing drawn by blend_ink becomes a drawing on a flat sheet that looks exactly the same from here: every visible stroke is thrown onto the sheet along the line of sight.
    plane = (centre (3,), R (3,3) right / up / face), size = (w, h) of the sheet. Call it inside the camera the thing is seen with. Returns the number for arts="""
    import blend_ink as B
    if name in _AK: return _AK[name]
    S = B.solve(c, items, w, **kw); cap, cc, tab = S['cap'], S['cc'], S['tab']; o, R = np.asarray(plane[0], float), np.asarray(plane[1], float); F_ = S['F']; cx, cy = M.W / 2 + c.pp[0], M.H / 2 + c.pp[1]; eye = -np.linalg.solve(S['A'], S['b']) if False else np.linalg.solve(S['A'], -S['b']); n = R[:, 2]
    def back(q): d = np.stack([(q[:, 0] - cx) / F_, np.ones(len(q)), -(q[:, 1] - cy) / F_], 1) @ S['A']; s = ((o - eye) @ n) / (d @ n); X = eye + d * s[:, None] - o; return np.c_[X @ R[:, 0] / size[0], X @ R[:, 1] / size[1]]
    y = float((S['A'] @ o + S['b'])[1]); lw = max(3.6, w * min(1.45, max(.12, F_ / 200. / y))); cut = np.flatnonzero(np.r_[True, (cap[1:, 7] != cap[:-1, 7]) | (np.hypot(cap[1:, 0] - cap[:-1, 3], cap[1:, 1] - cap[:-1, 4]) > .5)]); e = np.r_[cut[1:], len(cap)]; L = []
    for a, b in zip(cut, e):
        q = np.r_[cap[a:b, :2], cap[b - 1:b, 3:5]]; l = np.hypot(*np.diff(q, axis=0).T).sum(); r = float(cap[a:b, [2, 5]].mean()) * 2
        if l < 26 or r < 2: continue
        k = max(1, int(22 / (l / max(1, len(q) - 1)))); q = np.r_[q[:-1:k], q[-1:]]; L.append((back(q), r / lw, tuple(np.asarray(tab[cc[a]]) * cap[a, 6])))
    return art(L, name)
def lettered(lines, name=None, size=(1.3, 1.8), top=.40, col=WH, rest=3, fill=.86):
    """a sheet with a few real words on it, large, and then lines nobody can read: art number for arts="""
    import type_ink as ti; name = name or 'txt_' + '_'.join(lines); L = []; w, h = size; z = h * top
    if name in _AK: return _AK[name]
    for t in lines:
        T = ti.Text(t, 1.); k = min(w * fill / T.w, h * .22); z -= k
        for l in T.L:
            for P, wd in l['S']: L.append((np.c_[(P[:, 0] - T.w / 2) * k / w, (P[:, 1] * k + z) / h], float(np.mean(wd)) * k * 200 / 13. * 1.0, tuple(col)))
        z -= k * .42
    g = np.random.default_rng(len(name)); y = z / h - .02
    for i in range(rest):
        if y < -.42: break
        x = -.38; e = .38 if i < rest - 1 else .05
        while x < e - .03: l = min(g.uniform(.12, .28), e - x); u = np.linspace(x, x + l, max(4, int(l * 44))); L.append((np.c_[u, y + .010 * np.sin(u * 80 + i)], .5, tuple(.80 * v for v in col))); x += l + .05
        y -= .115
    return art(L, name)
def shadows(c, P, R, S, z, a=.55, light=(0, 0, 1.), T=None):
    """what the sheets keep from the floor (height z): soft when they are high, tight when they lie. Draw it before the sheets"""
    P = np.asarray(P, float); R = np.asarray(R, float); S = np.broadcast_to(np.asarray(S, float), (len(P), 2)); l = np.asarray(light, float); J = []
    for p, r, s in zip(P, R, S):
        g = p[2] - z
        if g > 7 or g < -.6: continue
        Q = p + (np.array([(-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5)]) * s) @ r[:, :2].T; Q = Q - l * ((Q[:, 2:] - z) / l[2]); q, y = c._p(Q); J.append((q, y.mean(), max(g, 0.)))
    def f(im):
        h, w = im.shape[:2]; k = .25 if h > 1000 else .5; m = np.zeros((int(h * k), int(w * k)), np.float32)
        for q, y, g in J:
            t = np.zeros_like(m); cv2.fillPoly(t, [np.int32(q * c.K * k * 16)], 1., cv2.LINE_AA, 4); u = 200 * M.D / y * c.cf * c.K * k; t = cv2.GaussianBlur(t, (0, 0), max(.8, u * (.06 + .16 * g))); m = 1 - (1 - m) * (1 - t * a / (1 + .55 * g))
        if m.max() > .01: im[:] = (im * (1 - cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)[..., None])).astype(np.uint8)
    J and c._do(f)
def confess(c, P, R, S, L, yw, disc, a=1., col=(214, 228, 236), ground=(), tint=(), soft=(.42, .04), fade=.42):
    """THE HEAP CONFESSES: a lamp at L throws the shadow of all these sheets on the wall y = yw (longform/sims/paper_flood_heap.py finds places for them where that shadow is one clean picture).
    disc = (x, z, r) the pool of light on the wall, a = how bright, ground = polygons (n,2) on the wall that stay dark (whatever the lamp stands behind), tint = [((x0, x1, z0, z1), colour, 0..1)] places where the light has another colour, soft = width of the edges (pool, shadow) in units, fade = how much darker the pool is at its edge. Draw it before the sheets"""
    if a < .01: return
    P = np.asarray(P, float).reshape(-1, 3); R = np.asarray(R, float).reshape(-1, 3, 3); S = np.broadcast_to(np.asarray(S, float), (len(P), 2)); L = np.asarray(L, float); wall = lambda q: c.px(np.c_[q[:, 0], np.full(len(q), yw), q[:, 1]]); X = P[:, None] + np.einsum('nij,nkj->nki', R[:, :, :2], np.array([(-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5)])[None] * S[:, None]); J = []
    for q in X:
        if q[:, 1].max() < L[1] + .06 or q[:, 1].min() > yw: continue
        n = np.linspace(0, 1, 5)[:-1, None]; q = np.concatenate([q[i] * (1 - n) + q[(i + 1) % 4] * n for i in range(4)]) if q[:, 1].min() < L[1] + .3 else q; d = np.maximum(q[:, 1:2] - L[1], .06); J.append(wall((L + (q - L) * (yw - L[1]) / d)[:, [0, 2]]))      # (a sheet that passes the lamp itself throws a huge shadow: its far corners are held)
    J += [wall(np.asarray(g, float)) for g in ground]; u = np.linspace(0, 2 * math.pi, 73)[:-1]; ring = wall(np.c_[disc[0] + disc[2] * np.cos(u), disc[1] + disc[2] * np.sin(u)]); mid = ring.mean(0); un = float(np.hypot(*(ring - mid).T).mean() / disc[2]); T_ = [(wall(np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])), cc, k) for (x0, x1, z0, z1), cc, k in tint if k > .01]
    def f(im):
        K = c.K; h, w = im.shape[:2]; k = .5 if h > 1000 else 1.; m0, m1 = ring.min(0) - un * soft[0] * 2, ring.max(0) + un * soft[0] * 2; x0, y0, x1, y1 = int(max(0, m0[0] * K)), int(max(0, m0[1] * K)), int(min(w, m1[0] * K)), int(min(h, m1[1] * K))
        if x1 - x0 < 4 or y1 - y0 < 4: return
        W_, H_ = max(2, int((x1 - x0) * k)), max(2, int((y1 - y0) * k)); g = lambda q: np.int32(np.clip((np.asarray(q) * K - (x0, y0)) * k, -4000, 8000) * 16); m = np.zeros((H_, W_), np.uint8); cv2.fillPoly(m, [g(ring)], 255, cv2.LINE_AA, 4); m = cv2.GaussianBlur(m, (0, 0), max(.6, un * soft[0] * K * k)); s = np.full((H_, W_), 255, np.uint8); [cv2.fillPoly(s, [g(q)], 0, cv2.LINE_AA, 4) for q in J]; s = cv2.GaussianBlur(s, (0, 0), max(.5, un * soft[1] * K * k)); yy, xx = np.ogrid[:H_, :W_]; rr = ((xx / k + x0) / K - mid[0]) ** 2 + ((yy / k + y0) / K - mid[1]) ** 2; m = m.astype(np.float32) * s * (a / 65025.) * (1 - fade * np.minimum(1., rr / (disc[2] * un) ** 2)).astype(np.float32); C = np.empty((H_, W_, 3), np.float32); C[:] = col
        for q, cc, v in T_: t = np.zeros((H_, W_), np.float32); cv2.fillPoly(t, [g(q)], float(v), cv2.LINE_AA, 4); C += (np.float32(cc) - C) * t[..., None]
        m, C = cv2.resize(m, (x1 - x0, y1 - y0)), (cv2.resize(C, (x1 - x0, y1 - y0)) if T_ else np.float32(col)); r = im[y0:y1, x0:x1]; r[:] = (r + (C - r) * m[..., None] + .5).astype(np.uint8)
    c._do(f)
class Link:
    """one stretch of footage may lie in two solved scenes. Where they meet the lens is in the same place, so one world can be carried over into the other. base = the scene in which things are placed.
    to_base(f, P): points of frame f's scene -> base;  here(T, P, R): placed things -> the scene that is on screen at T"""
    def __init__(s, W, base): s.W, s.base, s.L = W, base, {}
    def rigid(s, r):
        W = s.W
        if r == s.base: return np.eye(3), np.zeros(3)
        if r not in s.L:
            q = W.runs; b = np.flatnonzero((q[1:] == s.base) & (q[:-1] == r) | (q[1:] == r) & (q[:-1] == s.base))
            if not len(b): raise ValueError(f'scene {r} and scene {s.base} do not touch')
            b = int(b[0]); fr, fb = (b, b + 1) if q[b] == r else (b + 1, b); Qr, qr, _ = W.cam(fr); Qb, qb, _ = W.cam(fb); s.L[r] = (Qb.T @ Qr, Qb.T @ (qr - qb))
        return s.L[r]
    def to_base(s, f, P): R, t = s.rigid(int(s.W.runs[f])); return np.asarray(P) @ R.T + t
    def here(s, T, P, R=None): f = M.SRCF(T); A_, t = s.rigid(int(s.W.runs[f])); P = (np.asarray(P) - t) @ A_; return P if R is None else (P, np.einsum('ji,njk->nik', A_, np.asarray(R)))
def page_glow(bg, ctx):
    """finishing pass for the room: above the photo the engine continues the colours of its top edge, and a white page there would hang as a pale curtain. Take the page out of that"""
    T = ctx['T']; P = _page(); i = M.SRCF(T) - P['f0']
    if not 0 <= i < P['n'] or P['Cp'][i + 1] == P['Cp'][i]: return bg
    v = M.VIEW(T); K = ctx['K']; top = int(v[1, 2] * K); x = np.flatnonzero(P['m'][i][:6].max(0) > 60)
    if top < 4 or not len(x): return bg
    h, w = bg.shape[:2]; m = int(.17 * w); a, b = int((x.min() * 4 * v[0, 0] + v[0, 2]) * K) - m, int((x.max() * 4 * v[0, 0] + v[0, 2]) * K) + m; a, b = max(a, -1), min(b, w); R = bg[:top + 2].astype(np.float32); la = R[:, a:a + 1] if a > 0 else None; lb = R[:, b - 1:b] if b < w - 1 else None; la = lb if la is None else la; lb = la if lb is None else lb
    if la is None: return bg
    a, b = max(a, 0), min(b, bg.shape[1])
    if b - a < 2: return bg                                                # his page has left the picture
    u = np.linspace(0, 1, b - a, dtype=np.float32)[None, :, None]; bg = bg.copy(); bg[:top + 2, a:b] = (la * (1 - u) + lb * u).astype(np.uint8); return bg
def readable(k, T0, link, times, words, taken=(), y=(300, 2300)):
    """which of these flights show their face to us, the right way up, somewhere in the picture? The best ones get the words. -> art number for every sheet (-1 = none)"""
    n = k.n; sc = np.zeros(n)
    for T in times:
        P, R, B_, on = k.at(T - T0); P, R = link.here(T, P, R); q, d = link.W.canvas(T, P); e = link.W.ray(T, (1920, 1080))[0]; u = P - e; u /= np.linalg.norm(u, axis=1, keepdims=True); f = -(R[:, :, 2] * u).sum(1); up = R[:, 2, 1]; ok = on & (q[:, 0] > 200) & (q[:, 0] < 1960) & (q[:, 1] > y[0]) & (q[:, 1] < y[1]) & (d > 2.5); sc += ok * np.clip(f, 0, 1) ** 2 * np.clip(up, 0, 1) ** 2
    sc[list(taken)] = 0; o = np.full(n, -1); used = []
    for i in np.argsort(-sc):
        if len(used) >= len(words) or sc[i] <= 0: break
        o[i] = words[len(used)]; used.append(i)
    return o
def seen(project, P, R, S, words, both=False, apart=420., least=9000., keep=(0, 0, 2160, 3300), avoid=None, clear=.55):
    """which of these lying sheets can really be read from here: large in the picture, not covered by others, upright, face to us? The best ones get the words. project(points) -> canvas pixels, distance. avoid = (x0, y0, x1, y1) where he stands in front, clear = how much of a sheet must be free. both = they are printed on both sides (art + 1000). -> art number for every sheet (-1 = none)"""
    P, R = np.asarray(P, float), np.asarray(R, float); S = np.broadcast_to(np.asarray(S, float), (len(P), 2)); n = len(P); X = P[:, None] + np.einsum('nij,nkj->nki', R[:, :, :2], np.array([(-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5)])[None] * S[:, None]); q, d = project(X.reshape(-1, 3)); q = q.reshape(n, 4, 2); d = d.reshape(n, 4); m = project(P)[1]; ok = d.min(1) > .8; b = np.full((480, 270), -1, np.int32); [cv2.fillPoly(b, [np.int32(np.clip(q[i] / 8, -2000, 4000))], int(i)) for i in np.argsort(-m) if ok[i]]
    vis = np.bincount(b[b >= 0], minlength=n) * 64.; e = q[:, 1] - q[:, 0]; f = q[:, 3] - q[:, 0]; ar = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; u = (q[:, 0] + q[:, 1] - q[:, 2] - q[:, 3]) / 2; u = -u[:, 1] / (np.hypot(*u.T) + 1e-6); u = np.where(ar > 0, u, -u if both else 0.); c_ = q.mean(1); sc = np.where(ok & (vis > least) & (u > .72) & (vis > clear * np.abs(ar)) & (c_[:, 0] > keep[0]) & (c_[:, 0] < keep[2]) & (c_[:, 1] > keep[1]) & (c_[:, 1] < keep[3]), vis * u ** 3, 0.) * (1 if avoid is None else ~((c_[:, 0] > avoid[0]) & (c_[:, 0] < avoid[2]) & (c_[:, 1] > avoid[1]) & (c_[:, 1] < avoid[3]))); o = np.full(n, -1); at_ = []
    for i in np.argsort(-sc):
        if len(at_) >= len(words) or sc[i] <= 0: break
        if all(np.hypot(*(c_[i] - z)) > apart for z in at_): o[i] = words[len(at_)] + (1000 if both else 0); at_.append(c_[i])
    return o
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
_FC = {}
def face(T, smooth=0):
    """the outline of his face (36 points) in frame pixels at T; smooth = frames of calm (for things that lean on him)"""
    if 'p' not in _FC: _FC['p'] = np.load(LF + '/face.npz')['p'][:, OVAL].astype(float)
    P = _FC['p']; f = M.SRCF(T); v = M.VIEW(T)
    if smooth: a = M.CLIP0(T); k = np.arange(max(a, f - smooth), min(len(P), f + smooth + 1)); w = np.exp(-((k - f) / (smooth * .5)) ** 2) * np.isfinite(P[k, 18, 1]); q = (np.nan_to_num(P[k]) * w[:, None, None]).sum(0) / max(w.sum(), 1e-6)
    else: q = P[f]
    return q * (v[0, 0], v[1, 1]) + v[:2, 2]
import contextlib
@contextlib.contextmanager
def tucked(c, grow=6., soft=7.):
    """in front of him, but never over his face: whatever is drawn inside slips behind his jaw and cheeks"""
    keep, q = c.q, []; c.q = q; yield; c.q = keep; H_ = face(c.T); m0 = H_.mean(0); H_ = m0 + (H_ - m0) * (1 + grow / 400.)
    def f(im):
        b = im.copy(); [g(b, *a) for g, a in q]; m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.round(H_ * c.K * 16))], 255, cv2.LINE_AA, 4); m = cv2.GaussianBlur(m, (0, 0), max(.5, soft * c.K)).astype(np.float32) / 255; im[:] = cv2.blendLinear(im, b, m, 1 - m)
    c._do(f)
