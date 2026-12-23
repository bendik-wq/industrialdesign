"""The finishing layer: speed ramps, bullet time, shock ripples, light rays, ink that breaks up and re-forms, ink that follows his fingers. It wraps finished shots, so the acts stay untouched."""
import math, zlib
import numpy as np, cv2
import motion as M
from motion import *
DONE = False
def pchip(T, K):
    """shot time as a smooth, never backwards, function of real time: K = [(real, shot), ...]"""
    if T <= K[0][0]: return K[0][1] + (T - K[0][0])
    if T >= K[-1][0]: return K[-1][1] + (T - K[-1][0])
    x, y = np.array(K, float).T; h = np.diff(x); d = np.diff(y) / h; m = np.r_[1., [0 if d[i] * d[i + 1] <= 0 else 3 * (h[i] + h[i + 1]) / ((2 * h[i + 1] + h[i]) / d[i] + (h[i + 1] + 2 * h[i]) / d[i + 1]) for i in range(len(d) - 1)], 1.]; i = int(np.searchsorted(x, T, 'right')) - 1; u = (T - x[i]) / h[i]
    return (1 + 2 * u) * (1 - u) ** 2 * y[i] + u * (1 - u) ** 2 * h[i] * m[i] + u * u * (3 - 2 * u) * y[i + 1] + u * u * (u - 1) * h[i] * m[i + 1]
def S(name): return next((s for s in M.SHOTS if s['name'] == name), None)
def remix(name, ramp=None, orbit=None, void=None, shocks=(), rays=(), t1=None):
    """times are real timeline seconds. orbit(T) -> yaw or (yaw, pitch). void(T) -> 0..1. shocks (T, pos, amp, ink colour or None), rays (on, off, pos, strength)"""
    s = S(name)
    if s is None: print('fx: no shot', name); return
    f, t0 = s['fn'], s['t0']; s['t1'] = t1 or s['t1']
    def g(c, t):
        T = t0 + t; U = pchip(T, ramp) if ramp else T
        if orbit: o = orbit(T); c.orbit(*(o if isinstance(o, tuple) else (o,)))
        f(c, U - t0)
        for i, (a, pos, amp, col) in enumerate(shocks):
            k = U - a
            if 0 <= k < 1.4: p = pos(a) if callable(pos) else pos; c.shock(p, k, amp, col or WH); col and c.splat(p, k, col, int(8 + 9 * amp), .55 + .45 * amp, seed=i * 31 + zlib.crc32(name.encode()) % 997)
        for a, b, pos, k in rays: c.rays(pos(T) if callable(pos) else pos, k * ease((T - a) / .5) * (1 - ease((T - b) / .6)))
        if void: c.void(void(T))
    s['fn'] = g
hump = lambda T, a, b, k=1.: k * ease((T - a) / ((b - a) * .5)) * (1 - ease((T - (a + b) / 2) / ((b - a) * .5)))
swing = lambda T, a, b, k: k * math.sin(math.pi * 2 * ease((T - a) / (b - a)))          # out to one side, through, to the other, home
hold = lambda T, a, b, i=.8, o=.6: ease((T - a) / i) * (1 - ease((T - b) / o))
def hits(name, off=0., rate=1., gap=.12, dv=.09, keep=9, flt=None):
    """impact moments of a Blender bake: where falling things suddenly stop -> [(time, position, strength)]"""
    B = M.sim(name); v = np.diff(B.loc, axis=0); a = np.linalg.norm(np.diff(v, axis=0), axis=2); H = []
    for f, i in sorted(np.argwhere(a > dv).tolist(), key=lambda z: -a[z[0], z[1]]):
        if v[f, i, 2] < -.05 and all(abs(f - g) > gap * M.F for g, _ in H) and (flt is None or flt(B.loc[f + 1, i])): H.append((f, i))
        if len(H) >= keep: break
    return sorted((off + (f + 1) / M.F / rate, tuple(B.loc[f + 1, i] - (0, 0, .4)), float(min(1.3, .35 + a[f, i] * 1.6))) for f, i in H)
# ---- ink that breaks into flecks and re-forms as the next drawing
_CL = {}
def cloud(s, T, n=620):
    """points of ink a shot shows at real time T: frame pixels and colours"""
    k = (s['name'], round(T, 2))
    if k not in _CL:
        im = np.zeros((M.LH, M.LW, 3), np.uint8); c = Canvas(im, T, .125); s['fn'](c, T - s['t0']); m = im.max(2) > 90; q = np.argwhere(m); g = np.random.default_rng(5)
        if len(q) < 90: _CL[k] = None
        else: q = q[g.permutation(len(q))[:n]] if len(q) >= n else q[g.integers(0, len(q), n)]; _CL[k] = ((q[:, ::-1] + g.uniform(0, 1, (n, 2))) * 8., im[q[:, 0], q[:, 1]].astype(float))
    return _CL[k]
def morph(A, B, ta, tb, tag):
    """A's ink lets go at ta, streams behind him and settles as B by tb"""
    t0, d = ta, tb - ta; g = np.random.default_rng(zlib.crc32(tag.encode()) % 9999); r = g.random((620, 6))
    def f(c, t):
        P, Q = cloud(A, ta), cloud(B, tb + .15)
        if P is None or Q is None: return
        (p, pc), (q, qc) = P, Q; o = np.argsort(p[:, 0] + r[:, 5] * 500); p, pc = p[o], pc[o]; o = np.argsort(q[:, 0] + r[:, 4] * 500); q, qc = q[o], qc[o]
        def at_(t): u = np.clip((t / d - r[:, 0] * .34) / .66, 0, 1); e = u ** 3 * (u * (6 * u - 15) + 10); w = np.sin(math.pi * e); mid = np.c_[(p[:, 0] + q[:, 0]) / 2, np.minimum(p[:, 1], q[:, 1]) - 260 - 420 * r[:, 1]]; x = ((1 - e) ** 2)[:, None] * p + (2 * e * (1 - e))[:, None] * mid + (e * e)[:, None] * q; a = r[:, 2] * 6.28 + t * (3 + 4 * r[:, 3]); return x + np.c_[np.cos(a), np.sin(a * 1.3)] * (w * (60 + 170 * r[:, 1]))[:, None], u
        x, u = at_(t); y, _ = at_(t - .035); al = np.minimum(1, np.minimum(u * 9 + .0, (1 - u) * 7)); K = c.K
        for i in np.nonzero(al > .06)[0]: col = mix(pc[i], qc[i], u[i]); v = x[i] - y[i]; l = np.hypot(*v) + 1e-6; b = x[i] - v / l * max(10, min(190, l * 1.6)); wd = (5 + 9 * r[i, 3]) * al[i]; cv2.line(c.im, tuple(int(z * K * 16) for z in b), tuple(int(z * K * 16) for z in x[i]), tuple(z * (.35 + .65 * al[i]) for z in col), max(1, round(wd * K)), cv2.LINE_AA, 4)
    f.__name__ = 'morph_' + tag; M.SHOTS.append(dict(t0=t0, t1=tb, fn=f, blur=False, dim=1., name=f.__name__, mod='fx_layer'))
def apply():
    global DONE
    if DONE: return
    DONE = True; L = sorted(M.SHOTS, key=lambda s: s['t0']); import moves
    moves.go()
    for a, b in zip(L, L[1:]):
        gap = b['t0'] - a['t1']
        if gap < 1.35 and (a['name'], b['name']) not in moves.NO_MORPH: morph(a, b, a['t1'] - moves.LEAVE.get(a['name'], .5), b['t0'] + moves.LAND.get(b['name'], .75), a['name'] + '_' + b['name'])
