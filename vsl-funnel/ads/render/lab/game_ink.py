"""game_ink: a small platform game that plays itself, drawn with the pen."""
import math, os, sys
import numpy as np, cv2
from numba import njit
# ---------------------------------------------------------------- blocks: a small rigid-body solver for boxes (soft contacts, small steps, the way Box2D 3 does it)
@njit(cache=True)
def _touch(xa, za, aa, ha, ka, xb, zb, ab, hb, kb, margin, m):
    """box a against box b. m = nx, nz (from a to b), then for each of two points x, z, gap, name. returns how many points touch"""
    ca, sa, cb, sb = math.cos(aa), math.sin(aa), math.cos(ab), math.sin(ab); dx, dz = xb - xa, zb - za; c, s = abs(ca * cb + sa * sb), abs(sb * ca - cb * sa)
    ax, az = ca * dx + sa * dz, -sa * dx + ca * dz; bx, bz = cb * dx + sb * dz, -sb * dx + cb * dz
    g = (abs(ax) - ha - c * hb - s * kb, abs(az) - ka - s * hb - c * kb, abs(bx) - hb - c * ha - s * ka, abs(bz) - kb - s * ha - c * ka)
    best, ax_ = g[1], 1
    for i in (3, 0, 2):
        if g[i] > best + .004: best, ax_ = g[i], i
    if best > margin: return 0
    if ax_ == 0: q = 1. if ax > 0 else -1.; nx, nz = ca * q, sa * q
    elif ax_ == 1: q = 1. if az > 0 else -1.; nx, nz = -sa * q, ca * q
    elif ax_ == 2: q = 1. if bx > 0 else -1.; nx, nz = cb * q, sb * q
    else: q = 1. if bz > 0 else -1.; nx, nz = -sb * q, cb * q
    if ax_ < 2: rx, rz, rc, rs, rh, rk, ix, iz, ic, is_, ih, ik, fx, fz = xa, za, ca, sa, ha, ka, xb, zb, cb, sb, hb, kb, nx, nz         # reference box, incident box, face normal of the reference
    else: rx, rz, rc, rs, rh, rk, ix, iz, ic, is_, ih, ik, fx, fz = xb, zb, cb, sb, hb, kb, xa, za, ca, sa, ha, ka, -nx, -nz
    side, face = (rk, rh) if ax_ % 2 == 0 else (rh, rk); tx, tz = -fz, fx; u, v = ic * fx + is_ * fz, -is_ * fx + ic * fz      # incident face: the one that looks most against the normal
    if abs(u) > abs(v): e = -1. if u > 0 else 1.; px, pz, qx, qz = e * ih, -ik, e * ih, ik; nm = 0 if e > 0 else 1
    else: e = -1. if v > 0 else 1.; px, pz, qx, qz = -ih, e * ik, ih, e * ik; nm = 2 if e > 0 else 3
    Px, Pz, Qx, Qz = ix + ic * px - is_ * pz - rx, iz + is_ * px + ic * pz - rz, ix + ic * qx - is_ * qz - rx, iz + is_ * qx + ic * qz - rz; a, b = Px * tx + Pz * tz, Qx * tx + Qz * tz; n = 0
    for k in range(2):
        w = a if k == 0 else b; o = b if k == 0 else a; X, Z = (Px, Pz) if k == 0 else (Qx, Qz); O, Y = (Qx, Qz) if k == 0 else (Px, Pz)
        if w < -side: 
            if o <= -side: continue
            f = (-side - w) / (o - w); X, Z = X + (O - X) * f, Z + (Y - Z) * f
        elif w > side:
            if o >= side: continue
            f = (side - w) / (o - w); X, Z = X + (O - X) * f, Z + (Y - Z) * f
        gap = X * fx + Z * fz - face
        if gap <= margin: m[2 + 4 * n], m[3 + 4 * n], m[4 + 4 * n], m[5 + 4 * n] = X + rx - .5 * gap * fx, Z + rz - .5 * gap * fz, gap, ax_ * 8 + nm * 2 + k; n += 1
    m[0], m[1] = nx, nz; return n
@njit(cache=True)
def _solve(C, nC, S, X, V, P, inv_h, press, mu):
    """one pass over all contacts. press = True also pushes overlaps apart, softly"""
    for k in range(nC):
        i, j = int(C[k, 0]), int(C[k, 1]); nx, nz = C[k, 2], C[k, 3]; tx, tz = -nz, nx; mi, qi, mj, qj = P[i, 2], P[i, 3], P[j, 2], P[j, 3]; rate, ms, si = (C[k, 5], C[k, 6], C[k, 7])
        ux, uz, da, db = (X[j, 0] - S[j, 0]) - (X[i, 0] - S[i, 0]), (X[j, 1] - S[j, 1]) - (X[i, 1] - S[i, 1]), X[i, 2] - S[i, 2], X[j, 2] - S[j, 2]
        for f in range(int(C[k, 4])):
            o = 8 + 12 * f; ax, az, bx, bz, adj, mn, mt = C[k, o], C[k, o + 1], C[k, o + 2], C[k, o + 3], C[k, o + 4], C[k, o + 5], C[k, o + 6]
            gap = (ux + (bx - db * bz) - (ax - da * az)) * nx + (uz + (bz + db * bx) - (az + da * ax)) * nz + adj
            vx, vz = V[j, 0] - V[j, 2] * bz - V[i, 0] + V[i, 2] * az, V[j, 1] + V[j, 2] * bx - V[i, 1] - V[i, 2] * ax; vn = vx * nx + vz * nz; a, b, c = 1., 0., 0.
            if gap > 0: c = gap * inv_h
            elif press: a, b, c = ms, si, max(rate * gap, -5.)
            old = C[k, o + 7]; new = max(0., old - mn * a * (vn + c) - b * old); q = new - old; C[k, o + 7] = new; C[k, o + 9] = max(C[k, o + 9], new)
            V[i, 0] -= mi * q * nx; V[i, 1] -= mi * q * nz; V[i, 2] -= qi * q * (ax * nz - az * nx); V[j, 0] += mj * q * nx; V[j, 1] += mj * q * nz; V[j, 2] += qj * q * (bx * nz - bz * nx)
            vx, vz = V[j, 0] - V[j, 2] * bz - V[i, 0] + V[i, 2] * az, V[j, 1] + V[j, 2] * bx - V[i, 1] - V[i, 2] * ax; vt = vx * tx + vz * tz; old = C[k, o + 8]; new = min(mu * C[k, o + 7], max(-mu * C[k, o + 7], old - mt * vt)); q = new - old; C[k, o + 8] = new
            V[i, 0] -= mi * q * tx; V[i, 1] -= mi * q * tz; V[i, 2] -= qi * q * (ax * tz - az * tx); V[j, 0] += mj * q * tx; V[j, 1] += mj * q * tz; V[j, 2] += qj * q * (bx * tz - bz * tx)
@njit(cache=True)
def tumble(X0, V0, H, t0, walls, seconds, goal, g=33., rate=96, sub=4, fps=48, mu=.35, e=.12, up=60., damp=5., maxv=16., pull=0., reach=1.5, near=.55):
    """n boxes (half sizes H) that come in at their own time t0 with place X0 (x, z, turn) and speed V0, among fixed boxes walls (x, z, half w, half h). up = how strongly a box wants to lie the right way up. goal (x, z, turn) = where a box would like to end; within `reach` above it, it is drawn there with strength `pull` and the pile does the rest. -> their track (frames, n, 3) at fps, and the push each one felt"""
    n, m = len(X0), len(walls); N = n + m; X, V, P = np.zeros((N, 3)), np.zeros((N, 3)), np.zeros((N, 4)); on, rest = np.zeros(N, np.uint8), np.zeros(N); im, ii = np.zeros(n), np.zeros(n)
    for i in range(n): P[i, 0], P[i, 1] = H[i, 0], H[i, 1]; M = H[i, 0] * H[i, 1] * 4; im[i] = 1 / M; ii[i] = 3 / (M * (H[i, 0] ** 2 + H[i, 1] ** 2))
    for i in range(m): X[n + i, 0], X[n + i, 1], P[n + i, 0], P[n + i, 1] = walls[i]; on[n + i] = 1
    dt = 1. / rate; h = dt / sub; inv_h = 1 / h; F = int(seconds * fps) + 1; out = np.full((F, n, 3), np.nan, np.float32); hit = np.zeros((F, n), np.float32); cap = 5 * N; C, D = np.zeros((cap, 32)), np.zeros((cap, 32)); nC = 0; old = np.full((N, N), -1, np.int32); q = np.zeros(10); margin = .03
    soft = np.zeros((2, 3))
    for k, hz in enumerate((min(30., .25 * rate * sub), min(60., .5 * rate * sub))): om = 2 * math.pi * hz; a1 = 20. + h * om; a2 = h * om * a1; a3 = 1 / (1 + a2); soft[k] = (om / a1, a2 * a3, a3)
    steps = int(seconds * rate) + 1; every = rate // fps; vn0 = np.zeros((cap, 2))
    for s in range(steps):
        t = s * dt
        if s % every == 0 and s // every < F:
            f = s // every
            for i in range(n):
                if on[i]: out[f, i, 0], out[f, i, 1], out[f, i, 2] = X[i]
        for i in range(n):
            if not on[i] and t >= t0[i]: on[i] = 1; X[i] = X0[i]; V[i] = V0[i]; rest[i] = 0
        for k in range(nC): old[int(C[k, 0]), int(C[k, 1])] = -1
        C, D = D, C; nD = nC; nC = 0
        for k in range(nD): old[int(D[k, 0]), int(D[k, 1])] = k
        for i in range(n):                                                      # who touches whom
            if not on[i]: continue
            ri = math.sqrt(P[i, 0] ** 2 + P[i, 1] ** 2)
            for j in range(i + 1, N):
                if not on[j] or (rest[i] > .4 and (j >= n or rest[j] > .4)): continue
                if pull > 0 and j < n and (X[i, 1] > goal[i, 1] + near or X[j, 1] > goal[j, 1] + near): continue          # still in the air: they pass each other in depth
                if j < n:
                    r = ri + math.sqrt(P[j, 0] ** 2 + P[j, 1] ** 2) + margin
                    if abs(X[i, 0] - X[j, 0]) > r or abs(X[i, 1] - X[j, 1]) > r: continue
                elif abs(X[i, 0] - X[j, 0]) > ri + P[j, 0] + margin or abs(X[i, 1] - X[j, 1]) > ri + P[j, 1] + margin: continue
                k = _touch(X[i, 0], X[i, 1], X[i, 2], P[i, 0], P[i, 1], X[j, 0], X[j, 1], X[j, 2], P[j, 0], P[j, 1], margin, q)
                if k == 0 or nC >= cap: continue
                c = C[nC]; c[:] = 0; c[0], c[1], c[2], c[3], c[4] = i, j, q[0], q[1], k; o = old[i, j]
                if j < n:                                                       # somebody at rest wakes up when he is really hit
                    vr = abs((V[i, 0] - V[j, 0]) * q[0] + (V[i, 1] - V[j, 1]) * q[1])
                    if vr > .9: rest[i] = 0 if rest[i] > .4 else rest[i]; rest[j] = 0 if rest[j] > .4 else rest[j]
                for f in range(k):
                    b = 8 + 12 * f; c[b], c[b + 1], c[b + 2], c[b + 3] = q[2 + 4 * f] - X[i, 0], q[3 + 4 * f] - X[i, 1], q[2 + 4 * f] - X[j, 0], q[3 + 4 * f] - X[j, 1]; c[b + 4] = q[4 + 4 * f] - (c[b + 2] - c[b]) * q[0] - (c[b + 3] - c[b + 1]) * q[1]; c[b + 10] = q[5 + 4 * f]
                    if o >= 0:
                        for w in range(int(D[o, 4])):
                            if D[o, 8 + 12 * w + 10] == c[b + 10]: c[b + 7], c[b + 8] = D[o, 8 + 12 * w + 7], D[o, 8 + 12 * w + 8]
                nC += 1
        for i in range(n): awake = on[i] and rest[i] <= .4; P[i, 2], P[i, 3] = (im[i], ii[i]) if awake else (0., 0.)
        for k in range(nC):
            c = C[k]; i, j = int(c[0]), int(c[1]); c[5:8] = soft[1 if P[j, 2] == 0 or P[i, 2] == 0 else 0]
            for f in range(int(c[4])):
                b = 8 + 12 * f; a_, b_ = c[b] * c[3] - c[b + 1] * c[2], c[b + 2] * c[3] - c[b + 3] * c[2]; w = P[i, 2] + P[j, 2] + P[i, 3] * a_ * a_ + P[j, 3] * b_ * b_; c[b + 5] = 1 / w if w > 0 else 0.; a_, b_ = c[b] * c[2] + c[b + 1] * c[3], c[b + 2] * c[2] + c[b + 3] * c[3]; w = P[i, 2] + P[j, 2] + P[i, 3] * a_ * a_ + P[j, 3] * b_ * b_; c[b + 6] = 1 / w if w > 0 else 0.
                vn0[k, f] = (V[j, 0] - V[j, 2] * c[b + 3] - V[i, 0] + V[i, 2] * c[b + 1]) * c[2] + (V[j, 1] + V[j, 2] * c[b + 2] - V[i, 1] - V[i, 2] * c[b]) * c[3]
        S = X.copy()
        for _ in range(sub):
            for i in range(n):
                if P[i, 2] == 0: continue
                a = X[i, 2] - goal[i, 2]; a -= 2 * math.pi * round(a / (2 * math.pi)); V[i, 1] -= g * h
                if pull > 0 and X[i, 1] < goal[i, 1] + reach: V[i, 0] += h * (pull * (goal[i, 0] - X[i, 0]) - 1.5 * math.sqrt(pull) * V[i, 0])
                V[i, 2] += h * (-up * a - damp * V[i, 2]); v = math.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2)
                if v > maxv: V[i, 0] *= maxv / v; V[i, 1] *= maxv / v
            for k in range(nC):                                                 # start from what held last time
                c = C[k]; i, j = int(c[0]), int(c[1])
                for f in range(int(c[4])):
                    b = 8 + 12 * f; px, pz = c[b + 7] * c[2] - c[b + 8] * c[3], c[b + 7] * c[3] + c[b + 8] * c[2]; V[i, 0] -= P[i, 2] * px; V[i, 1] -= P[i, 2] * pz; V[i, 2] -= P[i, 3] * (c[b] * pz - c[b + 1] * px); V[j, 0] += P[j, 2] * px; V[j, 1] += P[j, 2] * pz; V[j, 2] += P[j, 3] * (c[b + 2] * pz - c[b + 3] * px)
            _solve(C, nC, S, X, V, P, inv_h, True, mu)
            for i in range(n):
                if P[i, 2] > 0: X[i, 0] += h * V[i, 0]; X[i, 1] += h * V[i, 1]; X[i, 2] += h * V[i, 2]
            _solve(C, nC, S, X, V, P, inv_h, False, mu)
        f_ = min(F - 1, s // every)
        for k in range(nC):                                                     # bounce, and note how hard it was
            c = C[k]; i, j = int(c[0]), int(c[1])
            for f in range(int(c[4])):
                b = 8 + 12 * f
                if vn0[k, f] < -1.5 and c[b + 9] > 0:
                    if i < n: hit[f_, i] = max(hit[f_, i], -vn0[k, f])
                    if j < n: hit[f_, j] = max(hit[f_, j], -vn0[k, f])
                    vn = (V[j, 0] - V[j, 2] * c[b + 3] - V[i, 0] + V[i, 2] * c[b + 1]) * c[2] + (V[j, 1] + V[j, 2] * c[b + 2] - V[i, 1] - V[i, 2] * c[b]) * c[3]; p = max(0., -c[b + 5] * (vn + e * vn0[k, f])); px, pz = p * c[2], p * c[3]
                    V[i, 0] -= P[i, 2] * px; V[i, 1] -= P[i, 2] * pz; V[i, 2] -= P[i, 3] * (c[b] * pz - c[b + 1] * px); V[j, 0] += P[j, 2] * px; V[j, 1] += P[j, 2] * pz; V[j, 2] += P[j, 3] * (c[b + 2] * pz - c[b + 3] * px)
        for i in range(n):
            if not on[i]: continue
            if rest[i] > .4: V[i] = 0.; rest[i] = 1.; continue
            r = P[i, 0]; rest[i] = rest[i] + dt if V[i, 0] ** 2 + V[i, 1] ** 2 + (V[i, 2] * r) ** 2 < .05 else 0.
    return out, hit

def courses(n, W, rows, h, seed=0, gap=.014, wild=.12):
    """a wall of n boxes in even courses: k and k + 1 to a course by turns, no two alike. -> goal (n, 3) and half sizes, from the bottom up"""
    g = np.random.default_rng(seed); k = [(n * (r + 1)) // rows - (n * r) // rows for r in range(rows)]; G_, H = [], []
    for r, m in enumerate(k):
        w = g.uniform(1 - wild, 1 + wild, m); w = w / w.sum() * (W - gap * (m + 1)); x = np.cumsum(w + gap) - w / 2; G_ += [(a, (r + .5) * h, g.normal(0, .012)) for a in x]; H += [(b / 2, h / 2 - .003) for b in w]
    return np.array(G_), np.array(H)
# ---------------------------------------------------------------- drawing the blocks
LAB = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (LAB + '/../longform',) if p not in sys.path]
import motion as M; from motion import *
_W = {}
def word(text):
    """the approved lettering as filled shapes: contours with cap height 1, centred on (0, 0), and the width"""
    if text not in _W:
        import type_ink as ti; x, o = 0., []
        for ch in text.upper():
            if ch == ' ': x += .34; continue
            a = ti.glyph(ch)[1]; o += [q + (x, 0) for q in ti.outline(ch)]; x += a
        lo, hi = min(q[:, 0].min() for q in o), max(q[:, 0].max() for q in o); _W[text] = ([q - ((lo + hi) / 2, .5) for q in o], hi - lo)
    return _W[text]
class View:
    """the camera of the game: world point (x, z) -> frame pixel. k = size, (wx, wz) is shown at room point (rx, rz)"""
    def __init__(s, k=1., w=(0., 0.), r=(0., 0.)): s.k, s.w, s.r = k, np.asarray(w, float), np.asarray(r, float)
    def px(s, P): P = np.asarray(P, float).reshape(-1, 2); q = (P - s.w) * s.k + s.r; return np.c_[M.W / 2 + q[:, 0] * Z, M.H / 2 - q[:, 1] * Z]
def bricks(c, v, X, H, tone, text='NO', w=7., inset=.012, seed=0, dark=CARD, apart=None):
    """many blocks in one go. X = (n, 3) x, z, turn; H = half sizes; tone 0..1 = how bright each one is (0 = not drawn). apart = True where a block may overlap others (flying ones): those are drawn one by one"""
    ok = np.isfinite(X[:, 0]) & (tone > .02); q0 = v.px(X[:, :2]); m = 200 * v.k; ok &= (q0[:, 1] > -m) & (q0[:, 1] < M.H + m) & (q0[:, 0] > -m) & (q0[:, 0] < M.W + m); i = np.flatnonzero(ok)
    if not len(i): return
    n = len(i); co, si = np.cos(X[i, 2]), np.sin(X[i, 2]); hx, hz = H[i, 0] - inset, H[i, 1] - inset; g = _DU2[(i * 7 + seed + c.v * 131) % len(_DU2)] * .010; C_ = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float); L = np.stack([C_[None, :, 0] * hx[:, None], C_[None, :, 1] * hz[:, None]], -1) + g
    def turn(L): x, z = L[..., 0], L[..., 1]; return np.stack([q0[i, 0][:, None] + (co[:, None] * x - si[:, None] * z) * m, q0[i, 1][:, None] - (si[:, None] * x + co[:, None] * z) * m], -1)
    B = turn(L); G_, wd = word(text); s = np.minimum(hz * 1.18, hx * 1.62 / wd); T_ = [turn(np.repeat(a[None], n, 0) * s[:, None, None]) for a in G_]; big = s * m > 9; lv = np.clip(np.round(tone[i] * 12), 1, 12).astype(int); free = np.zeros(n, bool) if apart is None else apart[i]
    def f(im):
        K = c.K * 16; I = lambda a: np.ascontiguousarray(np.round(a * K).astype(np.int32)); th = max(1, int(round(w * min(2.2, v.k ** .6) * c.K))); B_ = I(B); T2 = [I(a) for a in T_]
        def put(j, l):
            a = l / 12.; j = list(j); cv2.fillPoly(im, [B_[k] for k in j], mix(dark, RED, .13 * a), cv2.LINE_AA, 4); cv2.polylines(im, [B_[k] for k in j], True, mix(dark, RED, .62 * a), th, cv2.LINE_AA, 4); j = [k for k in j if big[k]]
            if j: cv2.fillPoly(im, [t[k] for k in j for t in T2], mix(dark, RED, a), cv2.LINE_AA, 4)
        for l in np.unique(lv[~free]): put(np.flatnonzero((lv == l) & ~free), l)
        for k in np.flatnonzero(free): put([k], lv[k])
    c._do(f)
_DU2 = np.random.default_rng(12).normal(0, 1, (997, 4, 2)).clip(-2, 2)
