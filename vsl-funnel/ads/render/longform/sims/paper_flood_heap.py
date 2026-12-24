"""THE HEAP CONFESSES.  python3 paper_flood_heap.py [seconds] [LOOK.png]   -> $LF/sims/pf_heap.npz (the sheets), pf_last.npz (the last page and its flight)
A messy heap of notes stands in the real office. A lamp low in front of it throws its shadow on the wall behind, and the shadow is one clean picture: the clinic with its door open and the light on.
Simulated annealing on the place, depth and turn of every note until the joint shadow covers the drawing. The right half of the roof stays open: that is the last page, which is still in the air.
Office units (world.json). Lamp L, wall y = YB; a point P throws its shadow at L + (P - L) * (YB - L.y) / (P.y - L.y)."""
import math, os, sys, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../../lab', os.path.dirname(os.path.abspath(__file__)) + '/..']
import numpy as np, cv2, paper_flood as PF
LF = os.environ['LF']; YB = 12.52; L = np.array((-3.8, 7.49, -2.5)); XC, BASE, EAVE, RIDGE, HW, OV = 1.95, 8.85, 12.95, 16.15, 3.72, .47            # wall coordinates: middle, ground line, eaves, ridge, half width, how far the roof hangs over
DOOR, WIN = (XC - .15, XC + 1.35, BASE - .02, BASE + 2.75), (XC - 2.50, XC - 1.10, BASE + 1.0, BASE + 2.35); Q = 16.; X0, Z0, NX, NZ = XC - 6.2, BASE - 2., int(12.4 * Q), int(10.4 * Q)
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
    T = np.zeros((NZ, NX), np.uint8); poly(T, [(XC - HW, BASE), (XC + HW, BASE), (XC + HW, EAVE), (XC, RIDGE), (XC - HW, EAVE)]); s = (RIDGE - EAVE) / HW; poly(T, [(XC - HW - OV, EAVE - s * OV), (XC, RIDGE), (XC + HW + OV, EAVE - s * OV), (XC + HW + OV - .22, EAVE - s * OV - .36), (XC, RIDGE - .6), (XC - HW - OV + .22, EAVE - s * OV - .36)]); poly(T, [(XC - 2.45, RIDGE - 2.4), (XC - 1.70, RIDGE - 2.4), (XC - 1.70, RIDGE + .15), (XC - 2.45, RIDGE + .15)])
    for x0, x1, z0, z1 in (DOOR, WIN): poly(T, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0)
    poly(T, [(DOOR[1] + .02, DOOR[2]), (DOOR[1] + .02, DOOR[3]), (DOOR[1] - .34, DOOR[3] - .24), (DOOR[1] - .34, DOOR[2])]); return T                                # the leaf of the door stands open
def roof_page(side, y, size, deep=2.35, inner=.25, front=.72):
    """a real page whose shadow is one slope of the roof: two of its corners on the slope, the others `deep` inside. It leans, so its shadow is narrower than the page"""
    from scipy.optimize import least_squares
    s = (RIDGE - EAVE) / HW; top = np.array((XC - side * .10, RIDGE + .09)); low = np.array((XC + side * (HW + OV), EAVE - s * OV)); u = (low - top) / np.linalg.norm(low - top); n = np.array((u[1], -u[0])) * side; n = n if n[1] < 0 else -n; want = np.array([top, low, low + n * deep, top + n * deep]); best = None
    for order in ((0, 1, 2, 3), (1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0)):                                                                                       # which corner of the page is which
        for a in (.6, -.6, 2.2, -2.2, 0., 1.5):
            for b in (-.8, 0., .8):
                f = lambda q: np.r_[(shadow_of(*pose(np.r_[q[:2], y + .25 * np.tanh(q[5]), q[2:5]]), size)[list(order)] - want).ravel() * (1, 1, 1, 1, inner, inner, inner, inner), .30 * max(0., front - pose(np.r_[q[:2], y, q[2:5]])[1][1, 2] * -1), .05 * q[5]]; r = least_squares(f, np.r_[want.mean(0), a, b, 0., 0.], max_nfev=60); q = np.r_[r.x[:2], y + .25 * np.tanh(r.x[5]), r.x[2:5]]
                if best is None or r.cost < best[0]: best = (r.cost, q, order)
    print('roof page', side, 'error', round(best[0], 3), 'corner order', best[2], 'faces us', round(-pose(best[1])[1][1, 2], 2), 'its top points up', round(pose(best[1])[1][2, 1], 2)); return best[1]
def last_flight(Tland=63.93, n=16000):
    """the last page: true falling paper, thousands of throws, the one is kept that comes in at the top of the picture, swings, shows its drawing, and is slow and nearly lying right when it arrives. The last half second leads it exactly into its gap"""
    import paper_flood_falls as FL; d = np.load(LF + '/sims/pf_heap.npz'); FL.eyes(0, 1); V, W = FL._E['V'], FL._E['W']; import motion as M; V.CAM.clear(); V.cam(-9., .84, .5, d=0); F = PF.F; to, Rt, S = d['last_P'], d['last_R'], d['last_S']; g = np.random.default_rng(3); T1 = Tland - 3.1; v = M.VIEW(T1)
    def top(y): a, b = W.ray(T1, ((1300 - v[0, 2]) / v[0, 0], (-330 - v[1, 2]) / v[1, 1])); return a + b * (y - a[1]) / b[1]
    P0 = np.array([top(y) for y in g.uniform(4.8, 7.6, n)]); R0 = np.array([PF.rot(yaw=y, pitch=p_, roll=r) @ PF.FACE for y, p_, r in zip(g.uniform(-.9, .9, n), g.uniform(-1.5, .6, n), g.uniform(-.9, .9, n))]); E = np.arange(int(2.5 * F), int(3.9 * F), 5); k = PF.fly(P0, V=np.c_[g.uniform(-3, 3, n), g.uniform(-1, 1, n), g.uniform(-3, -.5, n)], R=R0, W=g.normal(0, 1., (n, 3)), size=S, secs=E[-1] / F + .1, wind=np.c_[g.uniform(-1., 0, n), (to[1] - P0[:, 1]) / 3.1, np.zeros(n)][None], seed=7, sig=g.uniform(.10, .30, n)); C = []
    SIDES = np.array([(1, 1, 1.), (-1, 1, -1), (-1, -1, 1), (1, -1, -1)])                                                                              # the same flight can carry its drawing four ways: front or back, this end up or that one
    RF = np.array([PF.r_of(k.Q[f]) for f in range(0, E[-1], 6)]); fup = np.array([np.clip(RF[:, :, 2, 1] * s_[1], 0, .8) * np.clip(np.abs(RF[:, :, 1, 2]), 0, .8) for s_ in SIDES]).cumsum(1) / .64      # how much of the time we can see it the right way up (the marker has bled through: from behind it is there too)
    for e in E:
        Re = PF.r_of(k.Q[e]); ve = np.linalg.norm(k.P[e] - k.P[e - 6], axis=1) * F / 6; q0, dd = W.canvas(T1, k.P[0] + to - k.P[e]); base = 2. * np.maximum(0, q0[:, 1] + 220) / 300 + np.maximum(0, -1500 - q0[:, 1]) / 700 + np.maximum(0, np.abs(q0[:, 0] - 1200) - 450) / 250 + 2. * np.maximum(0, dd - 6.) + 2.5 * np.maximum(0, 4.4 - dd) + .42 * ve
        C.append([base + 2.1 * np.arccos(np.clip((np.einsum('nji,ji->n', Re * s_, Rt) - 1) / 2, -1, 1)) - 8. * fup[v_, min(fup.shape[1] - 1, e // 6)] / (e // 6 + 1) for v_, s_ in enumerate(SIDES)])
    C = np.array(C); best = None
    for w in np.argsort(C.ravel())[:1200]:
        j, v_, i = np.unravel_index(w, C.shape); e = E[j]; pt = np.array([W.canvas(T1, (k.P[f, i] + to - k.P[e, i])[None])[0][0] for f in range(0, e, 10)]); x, y = pt[:, 0], pt[:, 1]; c = C[j, v_, i] - 1.2 * min(np.abs(np.diff(x)).sum() - abs(x[-1] - x[0]), 1300) / 900 + 3 * (x[y > 0].max(initial=0) > 1950) + 3 * (x[y > 0].min(initial=999) < 140) + 1.5 * max(0., np.diff(y).max() / 330 - 1) + .6 * float(((x > 620) & (x < 1450) & (y > 2350)).sum())
        if best is None or c < best[0]: best = (c, i, e, pt, v_)
    c, i, e, pt, v_ = best; e = int(e); s_ = SIDES[v_]; fb = lambda b: np.array((b[0] * s_[2], (math.pi - b[1]) if v_ == 1 else -b[1] if v_ == 3 else b[1], b[2])); print('last page: throw', i, 'side', v_, 'cost', round(c, 2), 'flies', round(e / F, 2), 's, turn to go', round(math.degrees(np.arccos(np.clip((np.trace((PF.r_of(k.Q[e, i:i + 1])[0] * s_).T @ Rt) - 1) / 2, -1, 1)))), 'deg, speed', round(float(np.linalg.norm(k.P[e, i] - k.P[e - 6, i])) * F / 6, 1), 'legible', round(float(fup[v_, min(fup.shape[1] - 1, e // 6), i]) / (e // 6 + 1), 2), 'path', pt[::4].round().astype(int).tolist()); sh = to - k.P[e, i]; N = e + int(2.2 * F); P, Q, B = np.zeros((N, 1, 3)), np.zeros((N, 1, 4)), np.zeros((N, 1, 3)); h = int(.62 * F)
    for f in range(N):
        a_ = min(f, e); R = PF.r_of(k.Q[a_, i:i + 1]) * s_; bn = fb(k.B[a_, i]); u = np.clip((f - (e - h)) / h, 0, 1); u = u * u * (3 - 2 * u); x = max(0., (f - e) / F); rk = .16 * math.exp(-5.5 * x) * math.sin(17 * x) if f > e else 0.; Rg = Rt @ PF.rot(pitch=rk) if rk else Rt; P[f, 0] = k.P[a_, i] + sh; Q[f] = PF.q_of(PF.euler_to(R, Rg[None], np.array([u]))); B[f, 0] = bn * (1 - u) + np.array((.10 * math.exp(-4 * x) * math.cos(15 * x), bn[1], 0)) * u
    PF.Flight(P, Q, B, S[None], np.zeros(1), np.array([e / F]), np.array([5.])).save('pf_last')
if __name__ == '__main__':
    if sys.argv[1:] == ['last']: last_flight(); sys.exit()
    secs = float(sys.argv[1]) if len(sys.argv) > 1 else 40.; g = np.random.default_rng(11); T = target(); BIG, BIG2 = np.array((1.04, 1.47)), np.array((1.12, 1.58)); care = np.ones_like(T, np.float32); care[int(NZ - (BASE - .05 - Z0) * Q):] = 0
    last = roof_page(1, 8.72, BIG); left = roof_page(-1, 8.98, BIG2, 2.2, .7, .5); m_last = poly(np.zeros_like(T), shadow_of(*pose(last), BIG)); done = poly(np.zeros_like(T), shadow_of(*pose(left), BIG2)); print('roof pages: spill', int((m_last & (1 - T) & (care > 0)).sum()), int((done & (1 - T) & (care > 0)).sum()), 'of', int(T.sum()))
    need = np.where((T > 0) & (m_last == 0), 1, 0); roofR = (m_last > 0) & (T > 0); W_ = np.where(T > 0, 0, 1.) * care; hole = np.zeros_like(T)
    for x0, x1, z0, z1 in (DOOR, WIN): poly(hole, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    W_ = W_ * (3.2 + 9. * (hole & (1 - T))); W_[(m_last > 0) & (px(np.array([(0, EAVE)]))[0, 1] > np.arange(NZ))[:, None].repeat(NX, 1) & (T > 0)] = 1.6      # nothing else may lie where the last page will complete the roof
    n = 36; size = np.stack([np.r_[np.linspace(1.0, .40, n)], np.r_[np.linspace(1.40, .55, n)]], 1) * g.uniform(.9, 1.1, (n, 1)); cnt = done.astype(np.int16); area = max(1, int(need.sum()))
    def mask(q, s): m = np.zeros_like(T); return poly(m, shadow_of(*pose(q), s))
    ys, xs = np.nonzero(need)
    def rnd(i): j = g.integers(len(ys)); x, z = xs[j] / Q + X0, (NZ - ys[j]) / Q + Z0; return np.array((x, z, g.uniform(8.85, 9.6), g.choice([0, math.pi / 2]) + g.normal(0, .35), g.uniform(-.55, .55), g.uniform(-.55, .55)))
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
        if g.random() < .85: q += g.normal(0, 1, 6) * (.45, .45, .25, .30, .15, .15) * k; q[2] = np.clip(q[2], 8.8, 9.65); q[4:] = np.clip(q[4:], -.7, .7)
        else: q = rnd(i)
        m = mask(q, size[i]); d = gain(ms[i], -1); e = gain(m, 1)
        if d + e >= 0 or g.random() < math.exp((d + e) / Tm): st[i], ms[i] = q, m; sc += d + e
        else: gain(m, -1); gain(ms[i], 1)
    U = (cnt > 0); full = U | (m_last > 0); print(f'{it} tries: without the last page {100 * (U & (need > 0)).sum() / area:.1f}% covered; with it {100 * (full & (T > 0)).sum() / T.sum():.1f}% covered, {100 * (full & (T == 0) & (care > 0)).sum() / T.sum():.1f}% spilled')
    A_ = [pose(q) for q in [left] + st]; np.savez(LF + '/sims/pf_heap.npz', P=np.array([a for a, _ in A_]), R=np.array([b for _, b in A_]), S=np.r_[BIG2[None], size], last_P=pose(last)[0], last_R=pose(last)[1], last_S=BIG, L=L, YB=YB, house=np.array((XC, BASE, EAVE, RIDGE, HW, OV)), door=np.array(DOOR), win=np.array(WIN))
    last_flight()
    if len(sys.argv) > 2: a = np.where(U, 30, 170).astype(np.uint8); b = np.where(full, 30, 170).astype(np.uint8); c = np.where(T > 0, 30, 170).astype(np.uint8); cv2.imwrite(sys.argv[2], cv2.resize(np.hstack([a, b, c]), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
