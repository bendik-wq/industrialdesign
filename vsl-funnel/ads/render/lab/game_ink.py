"""game_ink: a platform game that plays itself, drawn with the pen. One runner who can act, hundreds of attempts at once, and every block that hits them is a real box that ends up in a real pile.
How to use it, what it costs and what was learned: game_ink.md. The reel that shows everything: ../reels_motion/r_boss_level.py
    v = View(1., w=(3.1, 0.), r=(0., 4.1))              the camera of the game: world (x right, z up) -> frame pixels
    run, info = attempt(8.0, hit=.40)                   one run, played by the game itself: takes off at reel second 8.0, is hit .40 s later
    figure(c, v, run(T), 1.15)                          him: quiff, eyes, brows, mouth. 1.15 = his height in world units
    walk = stroll(x_of_T, 3., 5.4)                      any path in, a walk or a run out, feet never slide. act(), poses(), sit(), step() add the acting
    m = Money('boss_money'); X, fly = m.blocks(t); bricks(c, v, X, m.H, tone, apart=fly); P, j = m.runners(t); crowd(c, v, P, 1.15, .3)      a bake of 500 attempts, t may run backwards"""
import contextlib, math, os, sys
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
def tumble(X0, V0, H, t0, tl, pw, walls, seconds, goal, g=33., rate=96, sub=4, fps=48, mu=.35, e=.12, up=60., damp=5., maxv=16., pull=0., near=.2, stiff=1.):
    """n boxes (half sizes H) that come in at their own time t0 with place X0 (x, z, turn) and speed V0, among fixed boxes walls (x, z, half w, half h). up = how strongly a box wants to lie the right way up. goal (x, z, turn) = where a box would like to end, tl = when. In the air it slows down sideways (pw = how suddenly) and passes the others in depth; from `near` above its goal on it is a heavy box among boxes, drawn there with strength `pull`. -> their track (frames, n, 3) at fps, and the push each one felt"""
    n, m = len(X0), len(walls); N = n + m; X, V, P = np.zeros((N, 3)), np.zeros((N, 3)), np.zeros((N, 4)); on, rest = np.zeros(N, np.uint8), np.zeros(N); im, ii = np.zeros(n), np.zeros(n)
    for i in range(n): P[i, 0], P[i, 1] = H[i, 0], H[i, 1]; M = H[i, 0] * H[i, 1] * 4; im[i] = 1 / M; ii[i] = 3 / (M * (H[i, 0] ** 2 + H[i, 1] ** 2))
    for i in range(m): X[n + i, 0], X[n + i, 1], P[n + i, 0], P[n + i, 1] = walls[i]; on[n + i] = 1
    dt = 1. / rate; h = dt / sub; inv_h = 1 / h; F = int(seconds * fps) + 1; out = np.full((F, n, 3), np.nan, np.float32); hit = np.zeros((F, n), np.float32); cap = 5 * N; C, D = np.zeros((cap, 32)), np.zeros((cap, 32)); nC = 0; old = np.full((N, N), -1, np.int32); q = np.zeros(10); margin = .03
    soft = np.zeros((2, 3))
    for k, hz in enumerate((min(30. * stiff, .25 * rate * sub), min(60. * stiff, .5 * rate * sub))): om = 2 * math.pi * hz; a1 = 20. + h * om; a2 = h * om * a1; a3 = 1 / (1 + a2); soft[k] = (om / a1, a2 * a3, a3)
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
                if pull > 0 and (X[i, 1] > goal[i, 1] + near or (j < n and X[j, 1] > goal[j, 1] + near)): continue          # still in the air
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
                if pull > 0 and X[i, 1] > goal[i, 1] + near: u = max(0., 1 - (t - t0[i]) / (tl[i] - t0[i])); V[i, 0] = -pw[i] * (X0[i, 0] - goal[i, 0]) * u ** (pw[i] - 1) / (tl[i] - t0[i])
                elif pull > 0: V[i, 0] += h * (pull * (goal[i, 0] - X[i, 0]) - 1.5 * math.sqrt(pull) * V[i, 0])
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

def settle(*a, **k):
    """tumble() for a few loose boxes without goals: X0, V0, H, walls, seconds -> (frames, n, 3)"""
    X0, V0, H, walls, sec = a; n = len(X0); T, _ = tumble(np.asarray(X0, float), np.asarray(V0, float), np.asarray(H, float), np.zeros(n), np.ones(n), np.ones(n), np.asarray(walls, float), sec, np.zeros((n, 3)), **{**dict(up=0., damp=.2), **k}); T[0] = np.asarray(X0, np.float32); return T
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
    """the approved lettering as filled shapes: contours centred on (0, 0) in a block one high, and its width. A | starts a new line"""
    if text not in _W:
        import type_ink as ti; o, L = [], text.upper().split('|')
        for r, t in enumerate(L):
            x, k = 0., []
            for ch in t:
                if ch == ' ': x += .34; continue
                a = ti.glyph(ch)[1]; k += [q + (x, 0) for q in ti.outline(ch)]; x += a
            lo, hi = min(q[:, 0].min() for q in k), max(q[:, 0].max() for q in k); o += [q - ((lo + hi) / 2, .5 + 1.30 * (r - (len(L) - 1) / 2) * 1.) for q in k]
        n = 1 + 1.30 * (len(L) - 1); o = [q / n for q in o]; _W[text] = (o, 2 * max(np.abs(q[:, 0]).max() for q in o))
    return _W[text]
class View:
    """the camera of the game: world point (x, z) -> frame pixel. k = size, (wx, wz) is shown at room point (rx, rz)"""
    def __init__(s, k=1., w=(0., 0.), r=(0., 0.)): s.k, s.w, s.r = k, np.asarray(w, float), np.asarray(r, float)
    def px(s, P): P = np.asarray(P, float).reshape(-1, 2); q = (P - s.w) * s.k + s.r; return np.c_[M.W / 2 + q[:, 0] * Z, M.H / 2 - q[:, 1] * Z]
def bricks(c, v, X, H, tone, text='NO', w=7., inset=.012, seed=0, dark=CARD, apart=None, col=RED, mortar=False, full=1.18):
    """many blocks in one go. X = (n, 3) x, z, turn; H = half sizes; tone 0..1 = how bright each one is (0 = not drawn). apart = True where a block may overlap others (flying ones): those are drawn one by one"""
    ok = np.isfinite(X[:, 0]) & (tone > .02); q0 = v.px(X[:, :2]); m = 200 * v.k; ok &= (q0[:, 1] > -m) & (q0[:, 1] < M.H + m) & (q0[:, 0] > -m) & (q0[:, 0] < M.W + m); i = np.flatnonzero(ok)
    if not len(i): return
    n = len(i); co, si = np.cos(X[i, 2]), np.sin(X[i, 2]); hx, hz = H[i, 0] - inset, H[i, 1] - inset; g = _DU2[(i * 7 + seed + c.v * 131) % len(_DU2)] * .010; C_ = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float); L = np.stack([C_[None, :, 0] * hx[:, None], C_[None, :, 1] * hz[:, None]], -1) + g
    def turn(L): x, z = L[..., 0], L[..., 1]; return np.stack([q0[i, 0][:, None] + (co[:, None] * x - si[:, None] * z) * m, q0[i, 1][:, None] - (si[:, None] * x + co[:, None] * z) * m], -1)
    B = turn(L); G_, wd = word(text); s = np.minimum(hz * full, hx * (1.62 if full < 1.3 else 1.8) / wd); T_ = [turn(np.repeat(a[None], n, 0) * s[:, None, None]) for a in G_]; big = s * m > 9; lv = np.clip(np.round(tone[i] * 12), 1, 12).astype(int); free = np.zeros(n, bool) if apart is None else apart[i]
    M_ = turn(np.stack([C_[None, :, 0] * (H[i, 0] + .05)[:, None], C_[None, :, 1] * (H[i, 1] + .05)[:, None]], -1)) if mortar else None
    def f(im):
        K = c.K * 16; I = lambda a: np.ascontiguousarray(np.round(a * K).astype(np.int32)); th = max(1, int(round(w * min(2.2, v.k ** .6) * c.K))); B_ = I(B); T2 = [I(a) for a in T_]
        if mortar: M2 = I(M_); [cv2.fillPoly(im, [M2[k]], mix(dark, col, .045), cv2.LINE_AA, 4) for k in np.flatnonzero(~free)]
        def put(j, l):
            a = l / 12.; j = list(j); cv2.fillPoly(im, [B_[k] for k in j], mix(dark, col, .13 * a), cv2.LINE_AA, 4); cv2.polylines(im, [B_[k] for k in j], True, mix(dark, col, .62 * a), th, cv2.LINE_AA, 4); j = [k for k in j if big[k]]
            if j: cv2.fillPoly(im, [t[k] for k in j for t in T2], mix(dark, col, a), cv2.LINE_AA, 4)
        for l in np.unique(lv[~free]): put(np.flatnonzero((lv == l) & ~free), l)
        for k in np.flatnonzero(free): put([k], lv[k])
    c._do(f)
def bed(c, v, X, H, lies, x0, x1, floor=-16., dark=CARD, col=RED):
    """call before bricks(): dark mortar behind every block that lies, from the floor up to the surface of the heap (x0..x1 = the pit). Without it the room shines through the gap between two crooked blocks as a pale corner"""
    i = np.flatnonzero(lies & np.isfinite(X[:, 0]))
    if len(i) < 3: return
    u = np.linspace(x0, x1, 90); a = np.abs(X[i, 2] - np.pi * np.round(X[i, 2] / np.pi)); hx, hz = H[i, 0] * np.cos(a) + H[i, 1] * np.sin(a), H[i, 0] * np.sin(a) + H[i, 1] * np.cos(a); on = np.abs(u[:, None] - X[i, 0]) < hx
    top = np.where(on, X[i, 1] + hz * np.where(a > .12, .35, 1.), -99.).max(1); top = np.where(top < -90, X[i, 1].min(), top) - .03; c.fill(v.px(np.r_[[(x0, floor)], np.c_[u, top], [(x1, floor)]]), mix(dark, col, .045))
_DU2 = np.random.default_rng(12).normal(0, 1, (997, 4, 2)).clip(-2, 2)
# ---------------------------------------------------------------- the runner: one row of numbers per moment, everything in body heights (1 = from sole to crown)
PX, PZ, HIP, LEAN, TILT, FLX, FLZ, FRX, FRZ, AL, BL, AR, BR, SPIN, SQ, HX, HZ, DIR, TL, TR, EYX, EYZ, LID, BROW, MOUTH, ALPHA = range(26); NP = 26
LEG, ARM, TORSO, RH = .205, .165, .27, .172
def stand(x=0., z=0., d=1, **k):
    """a figure at rest. k: any of the names above in small letters"""
    p = np.zeros(NP); p[[PX, PZ, HIP, SQ, DIR, FLX, FLZ, FRX, FRZ, AL, BL, AR, BR, ALPHA]] = x, z, .395, 1, d, x - .07 * d, z, x + .07 * d, z, .12, .25, -.10, .25, 1
    for n, q in k.items(): p[globals()[n.upper()]] = q
    return p
def _bend(a, b, L, side):
    """middle joint of two bones L from a to b, bent to one side (n, 2)"""
    v = b - a; d = np.maximum(np.hypot(v[:, 0], v[:, 1]), 1e-6); h = np.sqrt(np.maximum(0, L * L - np.minimum(d, 2 * L * .999) ** 2 / 4)); return (a + b) / 2 + np.c_[-v[:, 1], v[:, 0]] / d[:, None] * (h * side)[:, None]
def body(P):
    """rows of numbers (n, NP) -> the joints of n figures: dict of (n, 2) points in world units of one body height"""
    P = np.atleast_2d(P); d, sp = P[:, DIR], P[:, SPIN]; hip = np.c_[P[:, PX], P[:, PZ] + P[:, HIP]]; ang = P[:, LEAN] * d; up = np.c_[np.sin(ang - sp), np.cos(ang - sp)]; sq = P[:, SQ][:, None]; ne = hip + up * TORSO * sq; a2 = ang + P[:, TILT] * d; u2 = np.c_[np.sin(a2 - sp), np.cos(a2 - sp)]; hd = ne + u2 * (RH * sq + .012)
    fl, fr = P[:, [FLX, FLZ]], P[:, [FRX, FRZ]]; sh = ne - up * .035
    def arm(a, b): t = a * d - sp; e = sh + np.c_[np.sin(t), -np.cos(t)] * ARM; t2 = (a + b) * d - sp; return e, e + np.c_[np.sin(t2), -np.cos(t2)] * ARM
    el, hl = arm(P[:, AL] + 0, P[:, BL]); er, hr = arm(P[:, AR] + 0, P[:, BR]); toe = lambda f, a: f + np.c_[np.cos(a - sp * d) * d, np.sin(a - sp * d) * 1.] * .085; lim = lambda f: hip + (f - hip) * np.minimum(1, 2 * LEG * .998 / np.maximum(np.hypot(*(f - hip).T), 1e-6))[:, None]; fl, fr = lim(fl), lim(fr)
    return dict(hip=hip, neck=ne, head=hd, sh=sh, kl=_bend(hip, fl, LEG, d), fl=fl, tl=toe(fl, P[:, TL]), kr=_bend(hip, fr, LEG, d), fr=fr, tr=toe(fr, P[:, TR]), el=el, hl=hl, er=er, hr=hr, a2=a2 - sp, sq=P[:, SQ], hair=P[:, [HX, HZ]], d=d, look=P[:, [EYX, EYZ]], lid=P[:, LID], brow=P[:, BROW], mouth=P[:, MOUTH], alpha=P[:, ALPHA])
def _soft(a, k, b, n=9): u = np.linspace(0, 1, n)[:, None]; q = 2 * k - (a + b) / 2; return (1 - u) ** 2 * a + 2 * u * (1 - u) * (q * .8 + k * .2) + u * u * b
HAIR = np.array([(.80, .56), (.98, .74), (1.16, 1.02), (1.02, 1.30), (.62, 1.36), (.10, 1.26), (-.45, 1.06), (-.88, .62), (-1.05, .10), (-.86, .30), (-.55, .62), (-.05, .78), (.40, .72)])      # his quiff, in head radii, looking right
HAIRS = {1: None, 2: np.array([(.86, .42), (.90, .80), (.45, 1.10), (-.20, 1.12), (-.80, .78), (-1.06, .20), (-.80, .40), (-.30, .72), (.40, .70)]), 3: np.array([(.62, .72), (.72, 1.34), (.42, 1.12), (.22, 1.50), (-.04, 1.16), (-.34, 1.46), (-.46, 1.02), (-.80, 1.12), (-.74, .66), (-.30, .84), (.20, .88)])}
@contextlib.contextmanager
def melt(c, al, box):
    """everything drawn inside fades as one picture into what is behind it (ink, fill and all). box = x0, y0, x1, y1 in frame pixels"""
    keep, c.q = c.q, []; yield; todo, c.q = c.q, keep
    def f(im):
        x0, y0, x1, y1 = (int(max(0, min(a, b))) for a, b in zip(np.asarray(box, float) * c.K, (im.shape[1], im.shape[0]) * 2))
        if x1 - x0 < 2 or y1 - y0 < 2: return
        r = im[y0:y1, x0:x1]; old = r.copy(); [g(im, *k) for g, k in todo]; cv2.addWeighted(r, al, old, 1 - al, 0, r)
    c._do(f)
def figure(c, v, P, size=1., col=WH, w=None, at=(0., 0.), paper=CARD, face=True, seed=0, hair=0, hold=None):
    """one runner drawn with the pen. P = one row (stand, a run ...), size = body height in world units, `at` = where its own (0, 0) sits in the world"""
    J = body(P); k = size * v.k; m = 200 * k; w = (10.5 * (m / 124) ** .58 if w is None else w); q = {n: v.px(np.asarray(J[n]) * size + np.asarray(at, float))[0] for n in ('hip', 'neck', 'head', 'sh', 'kl', 'fl', 'tl', 'kr', 'fr', 'tr', 'el', 'hl', 'er', 'hr')}; d, sq, al = J['d'][0], J['sq'][0], J['alpha'][0]
    if al <= .02: return q
    if al < .99: Q = np.array(P, float); Q[ALPHA] = 1.; B = np.array(list(q.values())); lo, hi = B.min(0) - .55 * m, B.max(0) + .55 * m
    if al < .99:
        with melt(c, al, (*lo, *hi)): figure(c, v, Q, size, col, w, at, paper, face, seed, hair, hold)
        return q
    cc = col; L = lambda *z, k_=1., s=0: c.pen(np.asarray(z, float), cc, w * k_, seed=seed + s, wob=.45)
    if hold is not None:                                                        # both hands where something has to be carried: (left, right) world points
        for n, e, h in (('hl', 'el', hold[0]), ('hr', 'er', hold[1])): q[n] = v.px(h)[0]; q[e] = (q['sh'] + q[n]) / 2 + (0, .02 * m)
    L(*_soft(q['sh'], q['el'], q['hl']), k_=.92, s=1); L(*_soft(q['hip'], q['kl'], q['fl']), q['tl'], s=2); L(q['hip'], q['neck'], k_=1.12, s=3); L(*_soft(q['hip'], q['kr'], q['fr']), q['tr'], s=4)
    a = J['a2'][0]; ux, uz = np.array((math.cos(a) * d, math.sin(a) * d)), np.array((math.sin(a), -math.cos(a))); r = RH * m; X = lambda p: q['head'] + np.asarray(p, float).reshape(-1, 2)[:, :1] * ux * r / math.sqrt(sq) + np.asarray(p, float).reshape(-1, 2)[:, 1:] * uz * r * sq      # head frame: x to the face, y up
    t = np.linspace(0, 2 * math.pi, 25); ring = X(np.c_[np.cos(t), np.sin(t)]); c.fill(ring, paper); c.pen(ring, cc, w, seed=seed + 5, wob=.4)
    lag = J['hair'][0] * (d, 1); shape = HAIR if hair == 0 else HAIRS[hair]
    if shape is not None: g = np.clip((shape[:, 1] - .55) / .8, 0, 1)[:, None]; h = shape + g * lag; h = np.r_[h, h[:1]]; c.fill(X(_chaikin(h, 2 if hair != 3 else 1)), cc)
    if face and r > 24:
        lk = J['look'][0]; o = max(.08, 1 - J['lid'][0]); ew, eh = .115, .21 * o
        for s in (-1, 1):
            e = np.array((.36 + s * .27 + lk[0] * .16, -.10 + lk[1] * .16))
            if o > .15: c.fill(X(np.c_[e[0] + ew * np.cos(t), e[1] + eh * np.sin(t)]), cc)
            else: c.pen(X([e + (-.15, 0), e + (0, -.05), e + (.15, 0)]), cc, w * .62, seed=seed + 7, wob=.3)
            b = J['brow'][0]
            if abs(b) > .05 and r > 40: y = e + (0, .37 + .05 * (b < 0)); c.pen(X([y + (-.12, .085 * b * s), y + (.12, -.085 * b * s)]), cc, w * .42, seed=seed + 8 + s, wob=.3)
        u = J['mouth'][0]
        if abs(u) > .05 and r > 62: y = np.array((.36 + lk[0] * .14, -.56)); c.pen(X([y + (-.17, .09 * u), y + (0, -.06 * u), y + (.17, .09 * u)]), cc, w * .62, seed=seed + 11, wob=.3)
    L(*_soft(q['sh'], q['er'], q['hr']), k_=.92, s=6); return q
def _chaikin(P, n=2):
    for _ in range(n): a, b = P[:-1], P[1:]; q = np.empty((2 * len(a), 2)); q[0::2], q[1::2] = .75 * a + .25 * b, .25 * a + .75 * b; P = np.r_[q, q[:1]]
    return P
# ---------------------------------------------------------------- the game: a tiny platformer. Numbers are body heights and seconds; the proportions come from the great hard platformers (fast run, held jump, half gravity at the top, a moment of grace after the edge)
VRUN, ACC, JUMP, GUP, GDN, GRACE = 6.2, 30., 10.4, 30., 58., .085
@njit(cache=True)
def _foot(st, ph0, ph1, fr, x, v, f, reach, S, z, lift, dt):
    """one foot. st = (x, z, planted 0/1, x where it left the ground relative to the body); a planted foot stays exactly where it was put down"""
    a, b = ph0 - math.floor(ph0), ph1 - math.floor(ph1)
    if b < fr:                                                                   # on the ground
        if st[2] == 0: st[0], st[2] = x + reach, 1.
        st[1] = z
    else:
        if st[2] == 1: st[2], st[3] = 0., st[0] - x
        u = (b - fr) / (1 - fr); e = u * u * (3 - 2 * u); st[0] = x + st[3] + (reach - st[3]) * e; k = min(1., u / .42) if u < .42 else max(0., (1 - u) / .58); st[1] = z + lift * k * k * (3 - 2 * k)
@njit(cache=True)
def play(x0, wait, vk, press, hold, edge, far, deep, th, seconds, fps=48, seed=0, skid=0.):
    """one attempt, from input to pixels. He waits, runs (vk = his top speed, 1 = normal), presses jump at x = press (may be a little past the edge: grace), holds it for `hold` seconds, is hit at second th (< 0: never). skid > 0: brakes at the edge for so long first. Ground: x < edge and x > far at z = 0. -> rows (frames, NP), [time of jump, x, z, vx, vz at the hit]"""
    H = 240; dt = 1. / H; n = int(seconds * fps) + 1; out = np.zeros((n, 26)); info = np.zeros(8); info[0] = -1; np.random.seed(seed); wob = np.random.random(8)
    x, z, vx, vz, ph, crouch, sq, vsq, lean, air, jt, held, spin, om = x0, 0., 0., 0., .22 + .5 * (seed % 2), 0., 1., 0., 0., 0, -1., 0., 0., 0.; hx = hz = vhx = vhz = 0.; ovx, ovz = 0., 0.; L, R = np.array([x0 - .07, 0., 1., 0.]), np.array([x0 + .07, 0., 1., 0.]); al, ar, bl, br = .12, -.10, .25, .25; ready = -1.; grace = 0.; k_ = 0; hit = False; fl, fr_ = np.zeros(2), np.zeros(2); til = 0.; bl_ = 0.
    for s in range(n * H // fps):
        t = s * dt
        if s % (H // fps) == 0 and k_ < n:
            o = out[k_]; k_ += 1; r = min(1., abs(vx) / VRUN); bob = .028 * math.cos(4 * math.pi * ph) * r if air == 0 else 0.; o[0], o[1] = x, z; o[2] = .395 - .045 * r - crouch - bob if air == 0 else .37; o[3], o[4] = lean, til; o[5], o[6], o[7], o[8] = L[0], L[1], R[0], R[1]; o[9], o[10], o[11], o[12] = al, bl, ar, br; o[13], o[14], o[15], o[16], o[17] = spin, sq, hx, hz, 1.; o[25] = 1.; o[18] = -math.asin(min(.75, max(0., L[1]) * 9)) if air == 0 else -.45; o[19] = -math.asin(min(.75, max(0., R[1]) * 9)) if air == 0 else -.45; o[20] = .5
            if hit:
                o[22] = 1.; o[25] = max(0., 1 - max(0., t - th - .28) / .42)
        if not hit and th >= 0 and t >= th:                                      # the NO
            hit = True; info[1], info[2], info[3], info[4], info[5] = t, x, z, vx, vz; vx, vz = -3.2 - 1.5 * wob[0], 3.4 + 1.6 * wob[1]; om = 4.5 + 5. * wob[2]; air = 2; vsq = -9.
        if hit:
            q = t - th; vz -= GDN * .62 * dt; vz = max(vz, -17.); x += vx * dt; z += vz * dt; spin += om * dt; om *= 1 - .5 * dt
            if z < -.3 and x < edge + .46 and x0 < edge: x = edge + .46; vx = abs(vx) * .2; om *= -.4
            f = 1 - math.exp(-q / .05); g_ = 1 - math.exp(-max(0., q - .09) / .11); w1, w2 = math.sin(q * 23 + wob[3] * 6), math.sin(q * 19 + wob[4] * 6)
            lean = lean + (.75 * (1 - g_) - .35 * g_ - lean) * min(1., dt * 40); til = .5 * (1 - g_) - .5 * g_; al += (1.5 * (1 - g_) + (2.5 + .4 * w1) * g_ - al) * min(1., dt * 30); ar += (1.3 * (1 - g_) + (2.0 + .4 * w2) * g_ - ar) * min(1., dt * 30); bl, br = .2 + .5 * g_, .1 + .5 * g_
            a, b = .95 * (1 - g_) + (1.35 + .25 * w2) * g_, .75 * (1 - g_) + (.8 + .25 * w1) * g_; r1, r2 = .39 - .06 * g_, .39 - .1 * g_; fl[0] += (r1 * math.sin(a) - fl[0]) * min(1., dt * 35); fl[1] += (-r1 * math.cos(a) - fl[1]) * min(1., dt * 35); fr_[0] += (r2 * math.sin(b) - fr_[0]) * min(1., dt * 35); fr_[1] += (-r2 * math.cos(b) - fr_[1]) * min(1., dt * 35)
            c, w = math.cos(spin), math.sin(spin); hzp = z + .37; L[0], L[1] = x + c * fl[0] + w * fl[1], hzp - w * fl[0] + c * fl[1]; R[0], R[1] = x + c * fr_[0] + w * fr_[1], hzp - w * fr_[0] + c * fr_[1]; L[2] = R[2] = 0.
        elif air == 0:
            go = t >= wait; want = VRUN * vk if go else 0.; brake = skid > 0 and x > edge - 1.15 and ready < 0
            if brake: want = 0.; bl_ += dt; go = False
            if brake and bl_ > skid: ready = t; brake = False
            if ready >= 0 and skid > 0: want = VRUN * vk
            dv = want - vx; a = max(-46., min(ACC, dv * H)); vx += a * dt; ox = x; x += vx * dt; v = abs(vx); r = min(1., v / VRUN); S = .62 + 1.12 * r; ph1 = ph + (x - ox) / S; f = .62 - .27 * r
            if v > .02: _foot(L, ph, ph1, f, x, v, 0, .5 * f * S * (.92 - .08 * r), S, 0., .06 + .27 * r, dt); _foot(R, ph + .5, ph1 + .5, f, x, v, 0, .5 * f * S * (.92 - .08 * r), S, 0., .06 + .27 * r, dt)
            ph = ph1; lt = .10 * r + .26 * a / ACC * (1 if a > 0 else .9) + .03 * math.sin(2 * math.pi * ph * 2); lean += (lt - lean) * min(1., dt * 16); til = -.55 * lean; A = .25 + .78 * r; sw = math.sin(2 * math.pi * ph + .35); k = min(1., v / 1.2); al += ((-A * sw * k + .12 * (1 - k)) - al) * min(1., dt * 40); ar += ((A * sw * k - .10 * (1 - k)) - ar) * min(1., dt * 40); bl = .25 + 1.25 * r; br = bl
            if brake: al += (1.9 + .9 * math.sin(t * 17) - al) * min(1., dt * 18); ar += (1.9 + .9 * math.cos(t * 17) - ar) * min(1., dt * 18); lean += (-.42 - lean) * min(1., dt * 14)
            pre = press - vx * .062                                              # he gathers himself two or three frames before he leaves the ground
            if go and x >= pre and press < 90 and jt < 0 and (x < edge + .02 or grace > 0): crouch += (.115 - crouch) * min(1., dt * 55); sq += (.86 - sq) * min(1., dt * 40)
            if x > edge: grace += dt
            if go and jt < 0 and x >= press and press < 90 and grace <= GRACE: vz = JUMP; jt = t; air = 1; held = 0.; info[0] = t; vsq = 7.5; info[6] = x; fl[0], fl[1], fr_[0], fr_[1] = L[0] - x, L[1] - z - .395 + crouch, R[0] - x, R[1] - z - .395 + crouch
            elif grace > GRACE: air = 1; jt = t; held = 9.; vz = 0.; info[0] = t; info[6] = x; fl[0], fl[1], fr_[0], fr_[1] = L[0] - x, L[1] - z - .395, R[0] - x, R[1] - z - .395
        elif air == 1:
            held += dt; g = GUP if held < hold and vz > 0 else GDN
            if abs(vz) < 2.7 and held < hold + .2: g *= .5
            vz = max(-15.5, vz - g * dt); vx += (VRUN * vk * 1.04 - vx) * min(1., 3. * dt); x += vx * dt; z += vz * dt; crouch *= 1 - min(1., 30 * dt); u = max(-1., min(1., vz / JUMP)); up, dn = max(0., u), max(0., -u * 1.6); dn = min(1., dn); mid = 1 - max(up, dn)
            tx, tz = .17 * up + .20 * mid + .24 * dn, -.17 * up - .19 * mid - .33 * dn; sx, sz = -.27 * up - .06 * mid + .03 * dn, -.30 * up - .20 * mid - .36 * dn; k = min(1., dt * 26); fl[0] += (tx - fl[0]) * k; fl[1] += (tz - fl[1]) * k; fr_[0] += (sx - fr_[0]) * k; fr_[1] += (sz - fr_[1]) * k; L[0], L[1], R[0], R[1] = x + fl[0], z + .37 + fl[1], x + fr_[0], z + .37 + fr_[1]; L[2] = R[2] = 0.
            al += ((2.75 * up + 2.1 * mid + 2.5 * dn + .25 * dn * math.sin(t * 30)) - al) * min(1., dt * 22); ar += ((-1.0 * up - 1.3 * mid - 2.1 * dn) - ar) * min(1., dt * 22); bl += (.25 - bl) * min(1., dt * 20); br += (.5 - br) * min(1., dt * 20); lean += ((.16 * up + .10 * mid - .10 * dn) - lean) * min(1., dt * 14); til = -.25 * up + .25 * dn
        vsq += ((1 - sq) * 620 - vsq * 26) * dt if not (air == 0 and crouch > .02) else 0.; sq += vsq * dt; sq = max(.62, min(1.32, sq))
        ax, az = (vx - ovx) * H, (vz - ovz) * H; ovx, ovz = vx, vz; vhx += (-190 * (hx + .075 * vx) - 17 * vhx) * dt; vhz += (-190 * (hz + .034 * vz) - 17 * vhz) * dt; hx += vhx * dt; hz += vhz * dt; hx, hz = max(-1.1, min(1.1, hx)), max(-.75, min(.95, hz))
    return out, info
def crowd(c, v, P, size=1., tone=.4, w=None, at=(0., 0.), col=WH, hair=True):
    """hundreds of runners in one call, thin and quiet. P = (n, NP) rows, tone one number or one per runner. About 25 microseconds each"""
    n = len(P)
    if not n: return
    J = body(P); m = 200 * size * v.k; w = 5.2 * (m / 124) ** .58 if w is None else w; at = np.asarray(at, float); q = {k: (v.px(J[k] * size + at)) for k in ('hip', 'neck', 'head', 'sh', 'kl', 'fl', 'tl', 'kr', 'fr', 'tr', 'el', 'hl', 'er', 'hr')}; tn = np.broadcast_to(tone, n) * J['alpha']; lv = np.clip(np.round(tn * 16), 0, 16).astype(int)
    a, d, sq = J['a2'], J['d'], J['sq'][:, None]; ux, uz = np.c_[np.cos(a) * d, np.sin(a) * d], np.c_[np.sin(a), -np.cos(a)]; r = RH * m; t = np.linspace(0, 2 * math.pi, 13); R = np.c_[np.cos(t), np.sin(t)]; head = q['head'][:, None] + (R[None, :, :1] * ux[:, None] / np.sqrt(sq)[:, None] + R[None, :, 1:] * uz[:, None] * sq[:, None]) * r; lag = J['hair'] * np.c_[d, np.ones(n)]; g = np.clip((HAIR[:, 1] - .55) / .8, 0, 1)[None, :, None]; h = HAIR[None] + g * lag[:, None]; hr = q['head'][:, None] + (h[..., :1] * ux[:, None] + h[..., 1:] * uz[:, None]) * r
    S = [np.stack([q['sh'], q['el'], q['hl']], 1), np.stack([q['hip'], q['kl'], q['fl'], q['tl']], 1), np.stack([q['hip'], q['neck']], 1), np.stack([q['hip'], q['kr'], q['fr'], q['tr']], 1), np.stack([q['sh'], q['er'], q['hr']], 1), head]
    lo, hi = head.min(1).min(0) - 1.3 * m, head.max(1).max(0) + 1.3 * m
    def f(im):
        K = c.K * 16; I = [np.round(s * K).astype(np.int32) for s in S]; hh = np.round(hr * K).astype(np.int32); th = max(1, int(round(w * c.K))); x0, y0 = np.maximum(np.floor(lo * c.K).astype(int), 0); x1, y1 = np.minimum(np.ceil(hi * c.K).astype(int), (im.shape[1], im.shape[0]))
        if x1 - x0 < 2 or y1 - y0 < 2: return
        L = np.zeros((y1 - y0, x1 - x0, 3), np.uint8); o = np.int32((x0, y0)) * 16
        for k in np.argsort(lv, kind='stable'):                                  # dim ones first; heads hide who is behind them, so a crowd is people and not a scribble
            l = lv[k]
            if l < 1: continue
            cc = tuple(v_ * l / 16. for v_ in col); cv2.polylines(L, [s[k] - o for s in I[:5]], False, cc, th, cv2.LINE_AA, 4); l > 2 and cv2.fillPoly(L, [I[5][k] - o], (0, 0, 0), cv2.LINE_AA, 4); cv2.polylines(L, [I[5][k] - o], False, cc, th, cv2.LINE_AA, 4)
            if hair and r * c.K > 3: cv2.fillPoly(L, [hh[k] - o], cc, cv2.LINE_AA, 4)
        r_ = im[y0:y1, x0:x1]; cv2.add(r_, L, r_)                                # laid over the room as light: who fades out never turns dark
    c._do(f)
# ---------------------------------------------------------------- acting: a path becomes steps, poses become moves
@njit(cache=True)
def _stroll(xs, gs, face, H=240, fps=48, heavy=1.):
    n = len(xs); F = n * fps // H; out = np.zeros((F + 1, 26)); dt = 1. / H; L, R = np.array([xs[0] - .07, gs[0], 1., 0.]), np.array([xs[0] + .07, gs[0], 1., 0.]); ph = .12; lean = 0.; al, ar, bl, br = .12, -.10, .25, .25; hx = hz = vhx = vhz = 0.; ov = 0.; k_ = 0; d = face[0]; sq, vsq = 1., 0.; dirn = d; bob = 0.; gsm = gs[0]; v = 0.; still = 1.
    for s in range(n):
        x = xs[s]; g = gs[s]; nv = (xs[min(n - 1, s + 1)] - xs[max(0, s - 1)]) * H * .5; v += (nv - v) * .12; d = face[s]; go = v * d; a = abs(v); r = min(1., a / 7.6)
        if d != dirn:                                                           # turned round: the feet stay, the numbers change side
            dirn = d; vsq -= 1.6
        S = .50 + 1.24 * min(1., a / 6.5) if go >= 0 else -(.42 + .5 * min(1., a / 3.)); f = .62 - .27 * r; dx = (x - xs[max(0, s - 1)]); ph1 = ph + dx * d / S
        if a > .12:
            still = max(0., still - 8 * dt); q = np.zeros(4)
            for w in (0, 1):
                st = L if w == 0 else R; o = .5 * w; q[0], q[1], q[2], q[3] = st[0] * d, st[1], st[2], st[3]; _foot(q, ph + o, ph1 + o, f, x * d, a, 0, .5 * f * abs(S) * (.94 - .06 * r) * (1 if go >= 0 else -1), S, g, (.055 + .28 * r) * heavy, dt); st[0], st[1], st[2], st[3] = q[0] * d, q[1], q[2], q[3]
        else:
            still = min(1., still + 5 * dt)
            for w in (0, 1):
                st = L if w == 0 else R; tx = x + (-.07 if w == 0 else .07) * d
                if st[2] == 0 or abs(st[0] - tx) > .2:
                    e = min(1., 11 * dt); st[0] += (tx - st[0]) * e; st[1] += (g - st[1]) * e; st[2] = 1. if abs(st[0] - tx) < .012 else 0.
                else: st[1] = g
        ph = ph1; acc = (v - ov) * H * d; ov = v; lt = .10 * r + max(-.3, min(.3, .010 * acc)); lean += (lt - lean) * min(1., dt * 10); A = (.34 + .70 * r) * min(1., a / .8); sw = math.sin(2 * math.pi * ph + .35); al += (-A * sw + .12 * still - al) * min(1., dt * 26); ar += (A * sw - .10 * still - ar) * min(1., dt * 26); bl += (.25 + 1.2 * r - bl) * min(1., dt * 14); br = bl; vsq += ((1 - sq) * 420 - vsq * 24) * dt; sq += vsq * dt
        gsm += (g - gsm) * min(1., dt * 20); vhx += (-190 * (hx + .075 * go) - 17 * vhx) * dt; hx += vhx * dt; bob = (.012 + .02 * r) * math.cos(4 * math.pi * ph) * min(1., a / .6)
        if s % (H // fps) == 0 and k_ <= F:
            o_ = out[k_]; k_ += 1; o_[0], o_[1], o_[2], o_[3], o_[4] = x, gsm, .395 - .012 * min(1., a) - .03 * r - bob, lean, -.5 * lean; o_[5], o_[6], o_[7], o_[8] = L[0], L[1], R[0], R[1]; o_[9], o_[10], o_[11], o_[12] = al, bl, ar, br; o_[14], o_[15], o_[17], o_[25] = sq, max(-1.1, min(1.1, hx)), d, 1.; o_[18] = -math.asin(min(.75, max(0., L[1] - g) * 8)); o_[19] = -math.asin(min(.75, max(0., R[1] - g) * 8)); o_[20] = .5
    return out[:k_]
class Clip:
    """rows in time: clip(t) -> one row, t in seconds from its own start"""
    def __init__(s, rows, t0=0.): s.rows, s.t0, s.len = np.asarray(rows, float), t0, (len(rows) - 1) / 48.
    def __call__(s, T): f = min(max((T - s.t0) * 48, 0), len(s.rows) - 1.001); a = int(f); u = f - a; o = s.rows[a] * (1 - u) + s.rows[a + 1] * u; o[DIR] = s.rows[a][DIR]; return o
def stroll(x, t0, t1, ground=None, face=None, heavy=1.):
    """walk or run along x(T) (reel seconds, body heights): the feet find their own steps and never slide. ground(x) -> height; face(T) -> 1 / -1 (default: the way he goes)"""
    T = np.arange(t0, t1, 1 / 240.); xs = np.array([x(t) for t in T]); v = np.gradient(xs) * 240; d = np.ones(len(T)); k = 1.
    for i in range(len(T)):
        if face is not None: d[i] = face(T[i]); continue
        if abs(v[i]) > .25: k = 1. if v[i] > 0 else -1.
        d[i] = k
    if face is None and np.any(np.abs(v) > .25): d[:np.argmax(np.abs(v) > .25)] = np.sign(v[np.argmax(np.abs(v) > .25)])
    return Clip(_stroll(xs, np.array([ground(a) for a in xs]) if ground else np.zeros(len(T)), d, heavy=heavy), t0)
def attempt(T0, press=-.14, hold=.30, hit=None, x0=-5.4, vk=1., seed=3, secs=2.6, skid=0., edge=0., wait=0.):
    """one run of the game as a clip that takes off at reel second T0. hit = seconds after take-off at which the NO gets him. -> clip, dict(jump=, hit=(T, x, z))"""
    P, i = play(x0, wait, vk, press, hold, edge, 1e3, 0, -1., 3., 48, seed, skid); tj = i[0]; P, i = play(x0, wait, vk, press, hold, edge, 1e3, 0, -1. if hit is None else tj + hit, secs + tj, 48, seed, skid); return Clip(P, T0 - tj), dict(jump=T0, hit=(T0 + hit, i[2], i[3]) if hit is not None else None)
def act(row, T, **tracks):
    """acting on top of a clip: act(row, T, tilt=((t, value), ...), lid=..., ...) eases every named number through its keys; 'add_' + name adds to what the clip does"""
    for n, k in tracks.items():
        add = n.startswith('add_'); i = globals()[(n[4:] if add else n).upper()]; q = keys(T, *k); row[i] = row[i] + q if add else q
    return row
def blend(P, Q, u):
    """between two poses, u 0..1"""
    u = cl(u); o = np.asarray(P, float) * (1 - u) + np.asarray(Q, float) * u; o[DIR] = P[DIR] if u < .5 else Q[DIR]; return o
def sit(x, z, d=1, **k): """on his bottom, legs out in front"""; return stand(x, z, d, **{**dict(hip=.10, lean=-.12, flx=x + .36 * d, flz=z, frx=x + .29 * d, frz=z, al=.55, bl=.3, ar=-.55, br=-.25), **k})
def poses(T, *k):
    """through whole poses: (second, pose[, how long the way into it takes])"""
    o = np.array(k[0][1], float)
    for q in k[1:]:
        t, P = q[:2]; w = q[2] if len(q) > 2 else .3
        if T > t - w: o = blend(o, P, ease((T - t + w) / w))
    return o
def step(T, x, z, *moves):
    """one foot by hand: it stands at (x, z) and is picked up and put down again: moves = (from, to, x, z[, how high])"""
    for m in moves:
        t0, t1, x1, z1 = m[:4]; h = m[4] if len(m) > 4 else .12
        if T < t0: break
        if T < t1: u = (T - t0) / (t1 - t0); e = ease(u); return x + (x1 - x) * e, z + (z1 - z) * e + h * math.sin(math.pi * u ** .8)
        x, z = x1, z1
    return x, z
# ---------------------------------------------------------------- the level
def line(c, q, col=WH, w=14, tone=1., seed=0, p=1., light=False):
    """a drawn line whose brightness may change along the way: q = frame pixels, tone = one number or a function of the distance (0..1). light = it only brightens what is there"""
    q = np.asarray(q, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(4, int(L[-1] / (8 if light else 26))); u = np.unique(np.r_[np.linspace(0, L[-1] * p, n), L[L < L[-1] * p]]); x, y = np.interp(u, L, q[:, 0]), np.interp(u, L, q[:, 1]); ph = seed * 2.399 + c.v * .7; x = x + 1.8 * np.sin(u / 61 + ph) * min(1, w / 9); y = y + 1.8 * np.cos(u / 73 + ph * 2) * min(1, w / 9); ww = w * (1 + .10 * np.sin(u / 97 + ph)); tn = np.array([tone(a / L[-1]) for a in u]) if callable(tone) else np.full(len(u), float(tone))
    dx, dy = np.gradient(x), np.gradient(y); g = np.hypot(dx, dy) + 1e-6; nx, ny = -dy / g * ww / 2, dx / g * ww / 2; A, B = np.c_[x + nx, y + ny], np.c_[x - nx, y - ny]
    def f(im_):
        im = np.zeros_like(im_) if light else im_; paper = (0, 0, 0) if light else CARD
        k = c.K * 16; a, b = np.round(A * k).astype(np.int32), np.round(B * k).astype(np.int32); v = np.round(tn * 60).astype(int); i = 0
        while i < len(v) - 1:
            j = i + 1
            while j < len(v) - 1 and v[j] == v[i] and j - i < 40: j += 1
            if v[i] > 0: cv2.fillPoly(im, [np.ascontiguousarray(np.r_[a[i:j + 1], b[i:j + 1][::-1]])], mix(paper, col, v[i] / 60.), cv2.LINE_AA, 4)
            i = j
        for i in (0, -1): v[i] > 0 and cv2.circle(im, (int(x[i] * k), int(y[i] * k)), max(1, int(ww[i] / 2 * k)), mix(paper, col, v[i] / 60.), -1, cv2.LINE_AA, 4)
        if light: cv2.max(im_, im, im_)
    c._do(f)
class Money:
    """a bake of many attempts (sims/game_ink_boss.py): what every block and every runner is doing at any moment, forwards or backwards"""
    def __init__(s, name):
        s.__dict__.update({k: v for k, v in np.load(f'{M.LF}/sims/{name}.npz').items()}); s.Z0 = float(s.zero); s.off = float(s.off); s.n = len(s.H); s.at_ = s.hit[s.num]; tops = s.T[-1][:, 1] + s.H[:, 1]; s.up = -float(np.median(np.sort(tops)[-9:])); s.slot = s.X0[s.kind == 1][0, :2]; d = np.hypot(*(s.slot - s.at_[:, 1:]).T); s.tf = d / 12.5
    def blocks(s, t):
        """(n, 3) places at second t (0 = the last block has landed), and whether each is still flying"""
        f = min(max((t - s.Z0) * 48, 0), len(s.T) - 1.001); a = int(f); u = f - a; X = s.T[a] * (1 - u) + s.T[a + 1] * u; X[np.isnan(s.T[a][:, 0])] = np.nan; X[:, 1] += s.up; i = np.flatnonzero((s.kind == 0) & (t < s.at_[:, 0]) & (t > s.at_[:, 0] - s.tf)); q = ((t - s.at_[i, 0]) / s.tf[i] + 1)[:, None]; g = s.at_[i, 1:] + (s.off, 0); X[i, :2] = s.slot + (g - s.slot) * q + np.c_[0 * q, .9 * q * (1 - q)]; X[i, 2] = .10 * np.sin(i * 3 + 6 * q[:, 0]) * (1 - q[:, 0]); late = (s.kind == 0) & (t >= s.at_[:, 0]) & np.isnan(X[:, 0]); X[late, 0], X[late, 1], X[late, 2] = s.at_[late, 1] + s.off, s.at_[late, 2], 0; return X, t < s.land
    def size(s, t, big=1.3): """how large each block is drawn: bigger while it flies, its real size when it lies"""; u = np.clip((t - s.t0) / (s.land - s.t0), 0, 1); return 1 + (big - 1) * (1 - u * u * (3 - 2 * u))
    def runners(s, t):
        """rows of everybody who is on the way at second t, and which attempt each one is"""
        u = t - s.start; j = np.flatnonzero((u > 0) & (u < (s.rows.shape[1] - 1.01) / 48.)); f = u[j] * 48; a = f.astype(int); w = (f - a)[:, None]; P = s.rows[j, a] * (1 - w) + s.rows[j, a + 1] * w if len(j) else np.zeros((0, NP)); k = P[:, ALPHA] > .03; return P[k], j[k]
