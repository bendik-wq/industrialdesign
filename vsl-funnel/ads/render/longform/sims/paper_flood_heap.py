"""THE HEAP CONFESSES.  python3 paper_flood_heap.py [seconds] [LOOK.png]   -> $LF/sims/pf_heap.npz
A messy heap of notes stands in the real office. A lamp low in front of it throws its shadow on the wall behind, and the shadow is one clean picture: the clinic with its door open and the light on.
Simulated annealing on the place, depth and turn of every note until the joint shadow covers the drawing. The right half of the roof stays open: that is the last page, which is still in the air.
Office units (world.json). Lamp L, wall y = YB; a point P throws its shadow at L + (P - L) * (YB - L.y) / (P.y - L.y)."""
import math, os, sys, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../../lab', os.path.dirname(os.path.abspath(__file__)) + '/..']
import numpy as np, cv2, paper_flood as PF
LF = os.environ['LF']; YB = 12.52; L = np.array((-5.0, 7.5, -2.3)); XC, BASE, EAVE, RIDGE, HW, OV = .9, 6.2, 9.15, 11.45, 2.95, .38            # wall coordinates: middle, ground line, eaves, ridge, half width, how far the roof hangs over
DOOR, WIN = (XC - .15, XC + 1.05, BASE - .02, BASE + 2.15), (XC - 2.1, XC - .95, BASE + 1.05, BASE + 2.05); Q = 20.; X0, Z0, NX, NZ = XC - 5.2, BASE - 1.7, int(10.4 * Q), int(7.6 * Q)
def px(p): p = np.asarray(p, float); return np.stack([(p[..., 0] - X0) * Q, NZ - (p[..., 1] - Z0) * Q], -1)
def poly(m, P, v=1): cv2.fillPoly(m, [np.round(px(P) * 16).astype(np.int32)], v, cv2.LINE_8, 4); return m
def corners(p, r, s): h = np.array([(-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5)]) * s; return p + h @ r[:, :2].T
def shade(P): P = np.asarray(P, float); t = (YB - L[1]) / np.maximum(P[..., 1] - L[1], .05); return (L[0] + (P[..., 0] - L[0]) * t), (L[2] + (P[..., 2] - L[2]) * t)
def shadow_of(p, r, s): x, z = shade(corners(p, r, s)); return np.stack([x, z], -1)
def at_wall(x, z, y): """the point at depth y whose shadow falls on (x, z)"""; t = (y - L[1]) / (YB - L[1]); return L + (np.array((x, YB, z)) - L) * t
def pose(q):
    """x, z on the wall, depth, turns -> centre, R (columns right, up, face)"""
    x, z, y, a, b, c = q; return at_wall(x, z, y), PF.FACE @ PF.euler(np.array([a]), np.array([b]), np.array([c]))[0]
def target():
    T = np.zeros((NZ, NX), np.uint8); poly(T, [(XC - HW, BASE), (XC + HW, BASE), (XC + HW, EAVE), (XC, RIDGE), (XC - HW, EAVE)]); s = (RIDGE - EAVE) / HW; poly(T, [(XC - HW - OV, EAVE - s * OV), (XC, RIDGE), (XC + HW + OV, EAVE - s * OV), (XC + HW + OV - .2, EAVE - s * OV - .32), (XC, RIDGE - .5), (XC - HW - OV + .2, EAVE - s * OV - .32)]); poly(T, [(XC - 1.95, RIDGE - 1.6), (XC - 1.35, RIDGE - 1.6), (XC - 1.35, RIDGE + .18), (XC - 1.95, RIDGE + .18)])
    for x0, x1, z0, z1 in (DOOR, WIN): poly(T, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0)
    poly(T, [(DOOR[1], DOOR[2]), (DOOR[1], DOOR[3]), (DOOR[1] - .40, DOOR[3] - .22), (DOOR[1] - .40, DOOR[2] + .0)]); return T                                # the leaf of the door stands open
def roof_page(side, y, size):
    """a page whose long edge lies on one slope of the roof"""
    s = math.atan2(RIDGE - EAVE, HW); l = size[1] * (YB - L[1]) / (y - L[1]); w = size[0] * (YB - L[1]) / (y - L[1]); u = np.array((math.cos(s), side * -math.sin(s)) if side > 0 else (math.cos(s), math.sin(s))); top = np.array((XC, RIDGE)); mid = top + (u if side > 0 else -u) * (l / 2 - .06); n = np.array((-u[1], u[0])); n = n if n[1] > 0 else -n; c = mid - n * w / 2; ang = math.atan2(u[1], u[0]) + math.pi / 2; return np.array((c[0], c[1], y, ang if side > 0 else ang, 0., 0.))
if __name__ == '__main__':
    secs = float(sys.argv[1]) if len(sys.argv) > 1 else 40.; g = np.random.default_rng(11); T = target(); BIG = np.array((.90, 1.27)); care = np.ones_like(T, np.float32); care[int(NZ - (BASE - .05 - Z0) * Q):] = 0
    last = roof_page(1, 9.15, BIG); left = roof_page(-1, 9.35, BIG); m_last = poly(np.zeros_like(T), shadow_of(*pose(last), BIG)); done = poly(np.zeros_like(T), shadow_of(*pose(left), BIG)); print('roof pages: spill', int((m_last & (1 - T) & (care > 0)).sum()), int((done & (1 - T) & (care > 0)).sum()), 'of', int(T.sum()))
    need = np.where((T > 0) & (m_last == 0), 1, 0); roofR = (m_last > 0) & (T > 0); W_ = np.where(T > 0, 0, 1.) * care; hole = np.zeros_like(T)
    for x0, x1, z0, z1 in (DOOR, WIN): poly(hole, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    W_ = W_ * (3.2 + 4. * (hole & (1 - T))); W_[(m_last > 0) & (px(np.array([(0, EAVE)]))[0, 1] > np.arange(NZ))[:, None].repeat(NX, 1) & (T > 0)] = 1.6      # nothing else may lie where the last page will complete the roof
    n = 30; size = np.stack([np.r_[np.linspace(.86, .40, n)], np.r_[np.linspace(1.18, .52, n)]], 1) * g.uniform(.9, 1.1, (n, 1)); cnt = done.astype(np.int16); area = max(1, int(need.sum()))
    def mask(q, s): m = np.zeros_like(T); return poly(m, shadow_of(*pose(q), s))
    ys, xs = np.nonzero(need)
    def rnd(i): j = g.integers(len(ys)); x, z = xs[j] / Q + X0, (NZ - ys[j]) / Q + Z0; return np.array((x, z, g.uniform(8.9, 10.3), g.choice([0, math.pi / 2]) + g.normal(0, .35), g.uniform(-.55, .55), g.uniform(-.55, .55)))
    def gain(m, sgn):
        w = cnt; b = m > 0
        if sgn > 0: new = b & (w == 0); r = need[new].sum() - W_[new].sum()
        else: gone = b & (w == 1); r = -(need[gone].sum() - W_[gone].sum())
        cnt[b] += sgn; return float(r)
    st, ms, sc = [], [], 0.
    for i in range(n): q = rnd(i); m = mask(q, size[i]); st.append(q); ms.append(m); sc += gain(m, 1)
    t0 = time.time(); it = 0
    while time.time() - t0 < secs:
        u = (time.time() - t0) / secs; Tm = max(.6, 90 * math.exp(-6.5 * u)); it += 1; i = int(g.integers(n)); q = st[i].copy(); k = max(.12, 1 - u)
        if g.random() < .85: q += g.normal(0, 1, 6) * (.45, .45, .25, .30, .15, .15) * k; q[2] = np.clip(q[2], 8.85, 10.4); q[4:] = np.clip(q[4:], -.7, .7)
        else: q = rnd(i)
        m = mask(q, size[i]); d = gain(ms[i], -1); e = gain(m, 1)
        if d + e >= 0 or g.random() < math.exp((d + e) / Tm): st[i], ms[i] = q, m; sc += d + e
        else: gain(m, -1); gain(ms[i], 1)
    U = (cnt > 0); full = U | (m_last > 0); print(f'{it} tries: without the last page {100 * (U & (need > 0)).sum() / area:.1f}% covered; with it {100 * (full & (T > 0)).sum() / T.sum():.1f}% covered, {100 * (full & (T == 0) & (care > 0)).sum() / T.sum():.1f}% spilled')
    A_ = [pose(q) for q in [left] + st]; np.savez(LF + '/sims/pf_heap.npz', P=np.array([a for a, _ in A_]), R=np.array([b for _, b in A_]), S=np.r_[BIG[None], size], last_P=pose(last)[0], last_R=pose(last)[1], last_S=BIG, L=L, YB=YB, house=np.array((XC, BASE, EAVE, RIDGE, HW, OV)), door=np.array(DOOR), win=np.array(WIN))
    if len(sys.argv) > 2: a = np.where(U, 30, 170).astype(np.uint8); b = np.where(full, 30, 170).astype(np.uint8); c = np.where(T > 0, 30, 170).astype(np.uint8); cv2.imwrite(sys.argv[2], cv2.resize(np.hstack([a, b, c]), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
