"""CLOTH INK: a piece of clothing that acts without a body. A real shirt (front and back panel, sewn; sleeves, collar, tie) is simulated as cloth round an invisible skeleton of a few points; the pen draws its outline and only the folds that matter.
    G = Shirt()                                                    the garment, once (pattern units: the chest is 2 wide)
    A = Act(G, S=1.2, hook=fn(T) -> world point, face=yaw)         an actor: S = world units per pattern unit
    A.pose(3.2, arm_r=(1.4, -.9, -.6), look=.5, breath=1.1)        key poses. Every channel follows by itself: collar first, then the body, then elbow, then cuff, then the cloth
    A.let_go(24.9)                                                 the skeleton leaves: the air goes out and it drops
    A.bake('ci_name', t0, t1)                                      -> $LF/sims/ci_name.npz (points of every frame, folds followed through the whole take)
    K = take('ci_name'); K.draw(c, T, w=15, over=('r',))           in a shot; `over` = these sleeves pass in front of him
WHY IT READS AS ALIVE      one breath (pressure) for the whole body, a head made of a collar, and nothing at the end of the sleeves: the last hand's breadth of every limb is only cloth, so it always arrives late.
WHY THE LINES HOLD STILL   an outline is drawn where the cloth really ends or where the depth really steps (line weight = depth step). A fold is found once, at its strongest moment, and then followed forwards and backwards on the cloth itself: same fold, same stroke, for its whole life. Never more than `most` at a time."""
import math, os, sys
import numpy as np, cv2
from numba import njit
LF = os.environ.get('LF', '.'); F = 24000 / 1001; HERE = os.path.dirname(os.path.abspath(__file__))
ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def cr(a, b): return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def turn(a, b):
    """smallest rotation that takes direction a to b"""
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); v = np.cross(a, b); c = float(a @ b)
    if c < -.9999: q = unit(np.cross(a, (.3, .9, .1))); return 2 * np.outer(q, q) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def rotv(ax, a): ax = unit(np.asarray(ax, float)); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
# ---------------------------------------------------------------- the garment: a flat pattern, cut twice and sewn
class Shirt:
    """parts of a triangle: 0 front, 1 back, 2 left sleeve upper, 3 left fore, 4 right upper, 5 right fore (left / right as seen by the viewer), 6 tie"""
    def __init__(s, h=.088, length=2.55, sleeve=2.0, ang=50, wide=.80, cuff=.52, tie=1.45):
        from scipy.spatial import Delaunay
        a = math.radians(ang); d = np.array((math.cos(a), -math.sin(a))); n = np.array((math.sin(a), math.cos(a))); N0, S_ = np.array((.30, .03)), np.array((.97, -.20)); C1 = S_ + d * sleeve + n * .02; C2 = C1 - n * cuff; U = np.array((.97, -.20 - wide)); HM = np.array((1.03, -length + .30)); s.h = h; s.nrm = n; s.S0, s.d0, s.sleeve, s.length = S_, d, sleeve, length
        cur = lambda p, q, bow, k: [tuple((1 - u) * p + u * q + bow * 4 * u * (1 - u)) for u in np.linspace(0, 1, k)[:-1]]
        half = []                                                           # (points, sewn?) from the middle of the neck to the middle of the hem, right side
        half += [(cur(np.array((0., -.02)), N0, np.array((0, -.02)), 5), 0), (cur(N0, S_, n * .015, 9), 1), (cur(S_, C1, n * .02, 24), 1), (cur(C1, C2, d * .0, 7), 0), (cur(C2, U, np.array((0, .03)), 22), 1), (cur(U, HM, np.array((-.05, 0)), 18), 1), (cur(HM, np.array((0., -length)), np.array((.10, -.10)), 13), 0)]
        P, sew = [], []
        for q, k in half: P += q; sew += [k] * len(q)
        P = np.array(P + [(0., -length)]); sew = np.array(sew + [0]); Lp = P[1:-1][::-1] * (-1, 1); outl = np.r_[P, Lp]; n_seg = sew.copy(); own = np.r_[sew, n_seg[1:-1][::-1]]
        # a point is sewn when both its neighbours' edges are seams, or it closes one (corners belong to the seam)
        m = len(outl); seam = np.zeros(m, bool); e_sew = np.r_[sew[:-1], sew[:-1][::-1]]        # one flag per outline edge
        for i in range(m): seam[i] = e_sew[i % m] or e_sew[(i - 1) % m]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[outl, outl[:1]], axis=0), axis=1))]; B, Bs = [], []
        for i in range(m):                                                  # evenly along every outline edge
            p, q = outl[i], outl[(i + 1) % m]; k = max(1, round(np.linalg.norm(q - p) / h)); B += [p + (q - p) * j / k for j in range(k)]; Bs += [seam[i]] + [bool(e_sew[i % m])] * (k - 1)
        keep = [0]
        for i in range(1, len(B)):
            if np.linalg.norm(B[i] - B[keep[-1]]) > .55 * h or (Bs[i] != Bs[keep[-1]]): keep.append(i)
        B, Bs = np.array(B)[keep], np.array(Bs)[keep]; poly = np.float32(outl); s.outl = poly
        g = [(x * h + (h / 2 if r % 2 else 0), -r * h * .866 + .02) for r in range(0, int((length + .4) / h / .866)) for x in range(-36, 37)]; g = [p for p in g if cv2.pointPolygonTest(poly, p, True) > .52 * h]; Q = np.r_[B, np.array(g)]; nb = len(B)
        for it in range(12):                                                # even the triangles out
            T = Delaunay(Q).simplices; T = T[[cv2.pointPolygonTest(poly, tuple(map(float, c)), True) > -1e-4 for c in Q[T].mean(1)]]
            if it == 11: break
            A = np.zeros((len(Q), 3)); [np.add.at(A, T[:, i], np.c_[Q[T[:, j]], np.ones(len(T))]) for i in range(3) for j in range(3) if i != j]; Q[nb:] += .5 * (A[nb:, :2] / A[nb:, 2:] - Q[nb:])
        a_ = cr(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); T = T[np.abs(a_) > 1e-6]; a_ = a_[np.abs(a_) > 1e-6]; T[a_ < 0] = T[a_ < 0][:, ::-1]
        nq = len(Q); weld = np.zeros(nq, bool); weld[:nb] = Bs; iB = np.arange(nq); iB[~weld] = nq + np.arange((~weld).sum()); s.nf = nq
        s.uv = np.r_[Q, Q[~weld]]; s.layer = np.r_[np.zeros(nq, int), np.ones((~weld).sum(), int)]; s.layer[:nq][weld] = 2; s.weld = weld
        cz = Q[T].mean(1); neckf = lambda c: (np.abs(c[:, 0]) < .30) & (c[:, 1] > -.20 - .0 * c[:, 0] + .75 * c[:, 0] ** 2 * 2.5); Tf = T[~neckf(cz)]; Tb = T[:, ::-1]; s.T2 = T
        side = lambda c: np.sign(c[:, 0]); st = lambda c: (np.c_[np.abs(c[:, 0]), c[:, 1]] - S_) @ d; sn = lambda c: (np.c_[np.abs(c[:, 0]), c[:, 1]] - S_); arm = lambda c: (np.abs(c[:, 0]) > .955 - .10 * np.sin(np.clip((-.2 - c[:, 1]) / wide, 0, 1) * math.pi)) & (st(c) > .0) & (cr(C2 - U, np.c_[np.abs(c[:, 0]), c[:, 1]] - U) > -.02)
        s.st, s.isarm = st, arm
        def part(c, back): k = arm(c); q = st(c); return np.where(k, 2 + 2 * (c[:, 0] > 0) + (q > sleeve * .5), 1 if back else 0)
        s.T = np.r_[Tf, iB[Tb]].astype(np.int32); s.part = np.r_[part(Q[Tf].mean(1), 0), part(Q[Tb].mean(1), 1)].astype(np.int32); s.TB = iB[Tb].astype(np.int32); s.Tf = Tf.astype(np.int32); s.iB = iB
        s.pair = np.array([(i, iB[i]) for i in range(nq) if iB[i] != i], np.int32)               # the same place on front and back: they keep apart
        s.n0 = len(s.uv); V = np.c_[s.uv[:, 0], np.where(s.layer == 0, -.04, np.where(s.layer == 1, .04, 0.)), s.uv[:, 1]]
        # the tie: a strip three points wide, pointed at the end
        k = 15; z = np.linspace(-.20, -.20 - tie, k); wd = np.interp(np.linspace(0, 1, k), (0, .06, .12, .86, 1), (.115, .10, .095, .185, .012)); tv = np.array([(x * w_, -.12, z_) for z_, w_ in zip(z, wd) for x in (-1, 0, 1)]); s.tie = s.n0 + np.arange(3 * k).reshape(k, 3); tt = [(s.tie[i, j], s.tie[i + 1, j], s.tie[i + 1, j + 1]) for i in range(k - 1) for j in (0, 1)] + [(s.tie[i, j], s.tie[i + 1, j + 1], s.tie[i, j + 1]) for i in range(k - 1) for j in (0, 1)]
        lost = [i for i in range(nq) if iB[i] != i and i not in set(Tf.ravel())]; s.V = np.r_[V, tv]; s.uv = np.r_[s.uv, tv[:, [0, 2]]]; s.T = np.r_[s.T, np.array(tt, np.int32)]; s.part = np.r_[s.part, np.full(len(tt), 6, np.int32)]; s.layer = np.r_[s.layer, np.full(3 * k, 3)]; s.n = len(s.V); s.wd = wd
        s.sleeve_of = np.where(s.layer == 3, 3, np.where(arm(s.uv), np.where(s.uv[:, 0] < 0, 1, 2), 0)).astype(np.int32); s.along = np.where((s.sleeve_of == 1) | (s.sleeve_of == 2), st(s.uv), 0.)
        # what holds it together: every edge keeps its length (softer across the bias, as woven cloth is), opposite corners keep it from folding too sharply
        E = {}
        for t, (a, b, c) in enumerate(s.T):
            for i, j, k_ in ((a, b, c), (b, c, a), (c, a, b)): E.setdefault((min(i, j), max(i, j)), []).append((k_, s.part[t]))
        uv3 = lambda i, j: s.uv[i] - s.uv[j]; s.E = np.array(list(E) + [(i, iB[i]) for i in lost], np.int32); s.dE = uv3(s.E[:, 0], s.E[:, 1]); BD = [(v[0][0], v[1][0]) for (i, j), v in E.items() if len(v) == 2 and not ((v[0][1] == 1) != (v[1][1] == 1) or (i < nq and j < nq and weld[i] and weld[j]))]; s.B = np.array(BD, np.int32); s.dB = uv3(s.B[:, 0], s.B[:, 1])
        gr = np.where((s.sleeve_of[s.E[:, 0]] == 1) | (s.sleeve_of[s.E[:, 0]] == 2), a, 0.); th = np.arctan2(s.dE[:, 1], np.abs(s.dE[:, 0])) + gr; s.kE = np.where(s.layer[s.E[:, 0]] == 3, 1., 1 - .62 * np.sin(2 * th) ** 2); s.kB = np.where(s.layer[s.B[:, 0]] == 3, .30, np.where((s.along[s.B[:, 0]] > sleeve - .34), .5, .055))
        # places with a name
        F2 = np.arange(nq); on = lambda p, q, tol=.03: [i for i in range(nb) if abs(cr(q - p, Q[i] - p)) / np.linalg.norm(q - p) < tol and -.02 < (Q[i] - p) @ (q - p) / ((q - p) @ (q - p)) < 1.02]
        s.shoulder = {g: np.array(on(N0 * (g, 1), S_ * (g, 1))) for g in (-1, 1)}; s.cuff = {}
        for g in (-1, 1):
            i = np.array([k for k in on(C1 * (g, 1), C2 * (g, 1))]); u = (Q[i] - C1 * (g, 1)) @ ((C2 - C1) * (g, 1)) / cuff ** 2; o = np.argsort(u); i, u = i[o], u[o]; s.cuff[g] = np.r_[i, iB[i[1:-1]][::-1]]; s.cuff[g, 'u'] = np.r_[u * math.pi, 2 * math.pi - u[1:-1][::-1] * math.pi]     # ring: over the front from top to bottom, back up behind
        i = np.array([k for k in range(nb) if abs(Q[k][0]) <= .301 and Q[k][1] > -.1]); i = i[np.argsort(Q[i][:, 0])]; s.neckb = iB[i]; s.neckf = np.array(sorted({v for t in Tf for v in t if abs(Q[v][0]) < .33 and -.36 < Q[v][1] < .05 and v not in set(i)}, key=lambda v: Q[v][0])); s.necks = i[[0, -1]]
        s.hem = np.array([k for k in range(nb) if Q[k][1] < -length + .31 and not Bs[k]] ); s.hem = s.hem[np.argsort(Q[s.hem][:, 0])]; s.hemb = iB[s.hem]
        # longest way over the cloth from the shoulders and the neck: nothing may ever be further away than that
        from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra
        l = np.linalg.norm(s.dE, axis=1); W = csr_matrix((l, (s.E[:, 0], s.E[:, 1])), (s.n, s.n)); anc = [s.shoulder[-1][np.argmax(np.abs(Q[s.shoulder[-1]][:, 0]))], s.shoulder[1][np.argmax(np.abs(Q[s.shoulder[1]][:, 0]))], s.neckb[len(s.neckb) // 2]]; D = dijkstra(W, False, anc); s.anc = np.array(anc); s.geo = D
        s.bary = None
    def grid(s, pitch=.045):
        """the front as a picture: which triangle and corners lie under each point of the pattern (for finding folds and for drawing on the cloth)"""
        x0, x1, z0, z1 = -2.42, 2.42, -s.length - .05, .10; w, h = int((x1 - x0) / pitch) + 1, int((z1 - z0) / pitch) + 1; return x0, z1, pitch, w, h
    def table(s, pitch=.022):
        """pattern -> triangle, as a picture, so that thousands of points can be put on the cloth at once"""
        if getattr(s, 'tab', None) is None:
            x0, z1 = -2.45, .12; w, h = int(4.9 / pitch) + 1, int((s.length + .22) / pitch) + 1; m = np.full((h, w), -1, np.int32); q = np.int32(np.round((s.uv[s.Tf] - (x0, z1)) * (1, -1) / pitch * 16)); [cv2.fillPoly(m, [k], int(i), 8, 4) for i, k in enumerate(q)]; miss = np.uint8(m < 0); _, lab = cv2.distanceTransformWithLabels(miss, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); t = np.zeros(lab.max() + 1, np.int32); t[lab[m >= 0]] = m[m >= 0]; s.tab = (x0, z1, pitch, t[lab], np.uint8(m >= 0))
        return s.tab
    def quick(s, P):
        """like locate() for the front, for many points"""
        x0, z1, pi, t, _ = s.table(); P = np.asarray(P, float); i, j = np.clip(((P[..., 0] - x0) / pi).round().astype(int), 0, t.shape[1] - 1), np.clip(((z1 - P[..., 1]) / pi).round().astype(int), 0, t.shape[0] - 1); T = s.Tf[t[j, i]]; q = s.uv[T]; a, b, c = q[..., 0, :], q[..., 1, :], q[..., 2, :]; d = cr(b - a, c - a); u, v = cr(b - P, c - P) / d, cr(c - P, a - P) / d; return T, np.clip(np.stack([u, v, 1 - u - v], -1), -.6, 1.6)
    def locate(s, P, layer=0):
        """pattern points (x, z) -> (vertex ids (n,3), weights (n,3)) on the front (layer 0) or back (1)"""
        T = s.Tf if layer == 0 else s.TB; q = s.uv[T]; P = np.atleast_2d(np.asarray(P, float)); a, b, c = q[:, 0], q[:, 1], q[:, 2]; d = cr(b - a, c - a); I, W = [], []
        for p in P: u = cr(b - p, c - p) / d; v = cr(c - p, a - p) / d; m = np.minimum(np.minimum(u, v), 1 - u - v); k = int(np.argmax(m)); w = np.clip((u[k], v[k], 1 - u[k] - v[k]), 0, 1); I.append(T[k]); W.append(w / w.sum())
        return np.array(I), np.array(W)
# ---------------------------------------------------------------- the solver (XPBD, many small steps)
@njit(cache=True, fastmath=True)
def _step(x, v, w, sub, dt, g, drag, calm, E, l0, l1, kE, B, b0, b1, kB, N, nd, Pr, gap, Pi, P0, P1, k0, k1, C0, C1, own, along, X0, X1, T, part, pr0, pr1, W0, W1, gust, cd, tm, tief, floor, tclip):
    """one film frame. C = capsules (ax ay az bx by bz ra rb owner), X = torso (origin 3, axes 9, z-top, z-bottom, half width, half depth, live), W = wind"""
    n = len(x); h = dt / sub; p = np.empty_like(x); f = np.empty_like(x); nc = len(C0); O = np.empty(3); R = np.empty((3, 3)); q = np.empty(3)
    for it in range(sub):
        u = (it + 1.) / sub; t_ = tm + it * h; f[:] = 0.; wx, wy, wz = W0[0] + (W1[0] - W0[0]) * u, W0[1] + (W1[1] - W0[1]) * u, W0[2] + (W1[2] - W0[2]) * u
        for t in range(len(T)):
            a, b, c = T[t, 0], T[t, 1], T[t, 2]; ux, uy, uz = x[b, 0] - x[a, 0], x[b, 1] - x[a, 1], x[b, 2] - x[a, 2]; ox, oy, oz = x[c, 0] - x[a, 0], x[c, 1] - x[a, 1], x[c, 2] - x[a, 2]; nx, ny, nz = uy * oz - uz * oy, uz * ox - ux * oz, ux * oy - uy * ox; ar = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12; gu = 1.
            if gust > 0: gu = 1 + gust * math.sin(2.1 * x[a, 0] + 1.3 * x[a, 2] - 7.3 * t_) * math.sin(3.3 * x[a, 0] - 2.2 * x[a, 1] - 4.1 * t_ + 1.) + .5 * gust * math.sin(5.1 * x[a, 0] + 2.7 * x[a, 2] - 13.7 * t_)
            vx, vy, vz = (v[a, 0] + v[b, 0] + v[c, 0]) / 3 - wx * gu, (v[a, 1] + v[b, 1] + v[c, 1]) / 3 - wy * gu, (v[a, 2] + v[b, 2] + v[c, 2]) / 3 - wz * gu; vn = (vx * nx + vy * ny + vz * nz) / ar; pr = pr0[part[t]] + (pr1[part[t]] - pr0[part[t]]) * u; s = (-cd * (vn * abs(vn) if part[t] != 6 else .03 * vn * abs(vn)) + pr) * ar * .5 / 3 / ar
            lim = .33 * abs(vn) / h / 3 + abs(pr) * ar; s_ = s * ar
            if s_ > lim: s = lim / ar
            if s_ < -lim: s = -lim / ar
            for k in (a, b, c): f[k, 0] += s * nx; f[k, 1] += s * ny; f[k, 2] += s * nz
        for i in range(n):
            if w[i] == 0: p[i] = x[i]; continue
            for k in range(3): v[i, k] = (v[i, k] + (g[k] + f[i, k] * w[i]) * h) * (1 - drag * h)
            m = math.sqrt(v[i, 0] ** 2 + v[i, 1] ** 2 + v[i, 2] ** 2)
            if m > 45.: v[i] *= 45. / m
            for k in range(3): p[i, k] = x[i, k] + v[i, k] * h
        for k in range(len(Pi)):                                            # the skeleton holds these points (stiffness per step)
            i = Pi[k]; s = k0[k] + (k1[k] - k0[k]) * u
            if s > 0:
                for z in range(3): p[i, z] += (P0[k, z] + (P1[k, z] - P0[k, z]) * u - p[i, z]) * s
        for e in range(len(B)):
            i, j = B[e, 0], B[e, 1]; dx, dy, dz = p[j, 0] - p[i, 0], p[j, 1] - p[i, 1], p[j, 2] - p[i, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; r = b0[e] + (b1[e] - b0[e]) * u; s = (d - r) / d * .5 * kB[e]; p[i, 0] += s * dx; p[i, 1] += s * dy; p[i, 2] += s * dz; p[j, 0] -= s * dx; p[j, 1] -= s * dy; p[j, 2] -= s * dz
        for rep in range(2):
            for e in range(len(E)):
                i, j = (E[e, 0], E[e, 1]) if (it + rep) % 2 == 0 else (E[len(E) - 1 - e, 0], E[len(E) - 1 - e, 1]); e_ = e if (it + rep) % 2 == 0 else len(E) - 1 - e; dx, dy, dz = p[j, 0] - p[i, 0], p[j, 1] - p[i, 1], p[j, 2] - p[i, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; r = l0[e_] + (l1[e_] - l0[e_]) * u; W = w[i] + w[j]
                if W == 0: continue
                s = (d - r) / d / W * (kE[e_] if d < r else min(1., kE[e_] * 1.5)); a = s * w[i]; b = s * w[j]; p[i, 0] += a * dx; p[i, 1] += a * dy; p[i, 2] += a * dz; p[j, 0] -= b * dx; p[j, 1] -= b * dy; p[j, 2] -= b * dz
        for c in range(N.shape[0]):                                         # never further from shoulder or neck than the cloth is long
            a = N[c, 0]; i = N[c, 1]; dx, dy, dz = p[i, 0] - p[a, 0], p[i, 1] - p[a, 1], p[i, 2] - p[a, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            if d > nd[c]: s = (d - nd[c]) / d; p[i, 0] -= .94 * s * dx; p[i, 1] -= .94 * s * dy; p[i, 2] -= .94 * s * dz; p[a, 0] += .06 * s * dx; p[a, 1] += .06 * s * dy; p[a, 2] += .06 * s * dz
        for c in range(len(Pr)):
            i, j = Pr[c, 0], Pr[c, 1]; dx, dy, dz = p[j, 0] - p[i, 0], p[j, 1] - p[i, 1], p[j, 2] - p[i, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            if d < gap: s = (d - gap) / d * .5; p[i, 0] += s * dx; p[i, 1] += s * dy; p[i, 2] += s * dz; p[j, 0] -= s * dx; p[j, 1] -= s * dy; p[j, 2] -= s * dz
        # the invisible body
        live = X0[16] + (X1[16] - X0[16]) * u
        if live > .02:
            for k in range(3):
                O[k] = X0[k] + (X1[k] - X0[k]) * u
                for z in range(3): R[k, z] = X0[3 + 3 * k + z] + (X1[3 + 3 * k + z] - X0[3 + 3 * k + z]) * u
            zt, zb, hw, hd = X0[12] + (X1[12] - X0[12]) * u, X0[13] + (X1[13] - X0[13]) * u, X0[14] + (X1[14] - X0[14]) * u, (X0[15] + (X1[15] - X0[15]) * u) * live
            for i in range(n):
                a, b, c = p[i, 0] - O[0], p[i, 1] - O[1], p[i, 2] - O[2]; qx, qy, qz = R[0, 0] * a + R[1, 0] * b + R[2, 0] * c, R[0, 1] * a + R[1, 1] * b + R[2, 1] * c, R[0, 2] * a + R[1, 2] * b + R[2, 2] * c
                if qz > zt or qz < zb: continue
                m = (qz - zb) / (zt - zb); r = math.sqrt(max(0., 1 - (2 * m - 1) ** 6)); r = .55 + .45 * r; e = (qx / (hw * r)) ** 2 + (qy / (hd * r)) ** 2
                if e < 1:
                    e = math.sqrt(e) + 1e-6; s = min(1 / e - 1, .06 / (math.hypot(qx, qy) + 1e-6)); qx *= s; qy *= s
                    p[i, 0] += R[0, 0] * qx + R[0, 1] * qy; p[i, 1] += R[1, 0] * qx + R[1, 1] * qy; p[i, 2] += R[2, 0] * qx + R[2, 1] * qy
                    for k in range(3): p[i, k] -= .25 * (p[i, k] - x[i, k] - (X1[k] - X0[k]) / sub)
        for c in range(nc):
            r0, r1 = C0[c, 6] + (C1[c, 6] - C0[c, 6]) * u, C0[c, 7] + (C1[c, 7] - C0[c, 7]) * u
            if r0 < .01 and r1 < .01: continue
            ax, ay, az = C0[c, 0] + (C1[c, 0] - C0[c, 0]) * u, C0[c, 1] + (C1[c, 1] - C0[c, 1]) * u, C0[c, 2] + (C1[c, 2] - C0[c, 2]) * u; bx, by, bz = C0[c, 3] + (C1[c, 3] - C0[c, 3]) * u - ax, C0[c, 4] + (C1[c, 4] - C0[c, 4]) * u - ay, C0[c, 5] + (C1[c, 5] - C0[c, 5]) * u - az; bb = bx * bx + by * by + bz * bz + 1e-12; ow = int(C0[c, 8]); rm = max(r0, r1) + .12
            for i in range(n):
                if own[i] == 3: continue                                    # the tie lies under folded arms
                a, b, d = p[i, 0] - ax, p[i, 1] - ay, p[i, 2] - az; m = (a * bx + b * by + d * bz) / bb; m = 0. if m < 0 else 1. if m > 1 else m; a -= m * bx; b -= m * by; d -= m * bz; q2 = a * a + b * b + d * d
                if q2 > rm * rm: continue
                r = r0 + (r1 - r0) * m + (0. if own[i] == ow or own[i] == 0 and m < .35 and ow < 9 else .055)
                if q2 < r * r and q2 > 1e-12:
                    l = math.sqrt(q2); s = min(r - l, .06) / l; p[i, 0] += a * s; p[i, 1] += b * s; p[i, 2] += d * s; mu = .30
                    p[i, 0] -= mu * (p[i, 0] - x[i, 0] - ((1 - m) * (C1[c, 0] - C0[c, 0]) + m * (C1[c, 3] - C0[c, 3])) / sub); p[i, 1] -= mu * (p[i, 1] - x[i, 1] - ((1 - m) * (C1[c, 1] - C0[c, 1]) + m * (C1[c, 4] - C0[c, 4])) / sub); p[i, 2] -= mu * (p[i, 2] - x[i, 2] - ((1 - m) * (C1[c, 2] - C0[c, 2]) + m * (C1[c, 5] - C0[c, 5])) / sub)
        for k in range(len(tief)):                                          # the tie lies on the shirt, it never sinks in
            i, a, b, c = tief[k, 0], tief[k, 1], tief[k, 2], tief[k, 3]; ux, uy, uz = p[b, 0] - p[a, 0], p[b, 1] - p[a, 1], p[b, 2] - p[a, 2]; ox, oy, oz = p[c, 0] - p[a, 0], p[c, 1] - p[a, 1], p[c, 2] - p[a, 2]; nx, ny, nz = uy * oz - uz * oy, uz * ox - ux * oz, ux * oy - uy * ox; ar = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12; dx, dy, dz = p[i, 0] - (p[a, 0] + p[b, 0] + p[c, 0]) / 3, p[i, 1] - (p[a, 1] + p[b, 1] + p[c, 1]) / 3, p[i, 2] - (p[a, 2] + p[b, 2] + p[c, 2]) / 3; d = (dx * nx + dy * ny + dz * nz) / ar
            if d < .05 and dx * dx + dy * dy + dz * dz < .5: s = min(.05 - d, .05) / ar; p[i, 0] += s * nx; p[i, 1] += s * ny; p[i, 2] += s * nz
            s = .014 * tclip; p[i, 0] -= s * dx; p[i, 1] -= s * dy                    # a tie clip: sideways, and never up over the collar
            if dz > .04: p[i, 2] -= .10 * tclip * (dz - .04)
        for i in range(n):
            if p[i, 2] < floor: p[i, 2] = floor; p[i, 0] = x[i, 0] + .3 * (p[i, 0] - x[i, 0]); p[i, 1] = x[i, 1] + .3 * (p[i, 1] - x[i, 1])
            for k in range(3): v[i, k] = (p[i, k] - x[i, k]) / h; x[i, k] = p[i, k]
        for e in range(len(E)):                                             # neighbours share their speed: no trembling
            i, j = E[e, 0], E[e, 1]
            for k in range(3): s = calm * (v[j, k] - v[i, k]); v[i, k] += s * w[i]; v[j, k] -= s * w[j]

# ---------------------------------------------------------------- the skeleton: channels, key poses, follow-through
#            Hz    damping  answer (below 0 = it gathers itself first, above 1 = it snaps)  lag in seconds: the look goes first, then the body, elbow, cuff
FEEL = dict(look=(3.2, .62, .2, 0.), tilt=(2.6, .55, .1, .02), chin=(2.8, .6, .1, 0.), open=(3.6, .6, .6, 0.), perk=(3.4, .5, .6, .02), yaw=(1.7, .62, -.2, .05), lean=(1.8, .55, -.35, .05), nod=(1.8, .55, -.35, .05), shrug_l=(2.9, .55, .0, .04), shrug_r=(2.9, .55, .0, .04), breath=(2.1, .55, .0, .02),
            arm_l=(2.5, .62, -.25, .07), arm_r=(2.5, .62, -.25, .07), pole_l=(2.4, .75, 0., .05), pole_r=(2.4, .75, 0., .05), wrist_l=(2.6, .5, 0., .13), wrist_r=(2.6, .5, 0., .13), finger_l=(3., .7, 0., .10), finger_r=(3., .7, 0., .10), to_l=(3., .8, 0., .05), to_r=(3., .8, 0., .05), knot=(3., .55, .2, .02), hem_l=(4.5, .7, .3, .05), hem_r=(4.5, .7, .3, .05))
REST = dict(look=0., tilt=0., chin=0., open=0., perk=0., yaw=0., lean=0., nod=0., shrug_l=0., shrug_r=0., breath=.85, arm_l=(-1.26, -.06, -2.0), arm_r=(1.26, -.06, -2.0), pole_l=(-.7, .25, -.5), pole_r=(.7, .25, -.5), wrist_l=0., wrist_r=0., finger_l=0., finger_r=0., to_l=0., to_r=0., knot=0., hem_l=0., hem_r=0.)
#            cuffs from the middle of the neck, in pattern units (x to the viewer's right, y away from the lens, z up)
POSE = dict(hang={}, hips=dict(arm_l=(-.74, -.34, -1.40), arm_r=(.74, -.34, -1.40), pole_l=(-1., .05, .30), pole_r=(1., .05, .30), wrist_l=.35, wrist_r=.35, breath=1.12, shrug_l=.05, shrug_r=.05),
            fold=dict(arm_l=(.50, -.62, -1.02), arm_r=(-.50, -.50, -1.20), pole_l=(-.7, -.2, -.7), pole_r=(.7, -.2, -.7), breath=1.05, shrug_l=.05, shrug_r=.05),
            shrug=dict(arm_l=(-1.42, -.50, -.92), arm_r=(1.42, -.50, -.92), pole_l=(-.3, .2, -1.), pole_r=(.3, .2, -1.), wrist_l=-.7, wrist_r=-.7, shrug_l=.24, shrug_r=.24, perk=.6),
            up=dict(arm_l=(-1.30, -.25, 1.25), arm_r=(1.30, -.25, 1.25), pole_l=(-1., .3, -.2), pole_r=(1., .3, -.2), shrug_l=.14, shrug_r=.14))
class Follow:
    """second-order follow-through (frequency, damping, first answer): what game animators use instead of hand-made overshoot"""
    def __init__(s, x0, f, z, r): w = 2 * math.pi * f; s.k1, s.k2, s.k3 = 2 * z / w, 1 / w ** 2, r * 2 * z / w; s.x = s.y = np.asarray(x0, float).copy(); s.v = s.y * 0.
    def __call__(s, x, dt): x = np.asarray(x, float); dx = (x - s.x) / dt; s.x = x; s.y = s.y + dt * s.v; s.v = s.v + dt * (x + s.k3 * dx - s.y - s.k1 * s.v) / max(s.k2, dt * dt * .6 + dt * s.k1 * .5); return s.y
def walk_hands(root, reach, t0, t1, slack=.34, step=.24, dt=.02):
    """two cuffs that hold on to a bar while the body travels: each stays exactly where it is until it is too far behind, then takes one quick step ahead. root(T) = place along the bar, reach = how far apart from the middle -> fn(T, side) -> (place along the bar, lift 0..1)"""
    S = {-1: [], 1: []}; at = {g: root(t0) + g * reach for g in (-1, 1)}; busy = {-1: t0 - 1, 1: t0 - 1}; st = dict(at)
    for T in np.arange(t0, t1, dt):
        for g in sorted((-1, 1), key=lambda g: -abs(root(T) + g * reach - at[g])):
            d = root(T) + g * reach - at[g]
            if abs(d) > slack * reach and T > busy[g] and T > busy[-g] - step * .35: to = root(T + step * 1.6) + g * reach + np.sign(d) * .12 * reach; S[g].append((T, at[g], to)); at[g] = to; busy[g] = T + step
    def f(T, g):
        x = st[g]; l = 0.
        for t, a, b in S[g]:
            if T >= t: u = min(1., (T - t) / step); x = a + (b - a) * float(ss(u)); l = math.sin(math.pi * u)
        return x, l
    f.steps = S; return f
class Act:
    """one performance. Times are reel seconds everywhere"""
    def __init__(s, G=None, S=1.2, hook=(0, 0, 0), stem=.62, g=22., feel=None, sub=36, at0=None):
        """S = world units per pattern unit (the solver itself always runs at 1.2, so a giant moves like a man, only bigger). hook = fn(T): world point of the top of the hook"""
        G = G or garment(); hk = hook if callable(hook) else (lambda T, h=np.array(hook, float): h); s.k = S / 1.2; s.o = None if at0 is None else np.asarray(at0, float); s.G, s.S, s.W, s.hookw, s.stem, s.g, s.sub = G, 1.2, S, hk, stem, g, sub; s.rods = []; s.stands = None; s.fall = None; s.face = lambda T: 0.; s.roll = lambda T: 0.; s.sway = 1.; s.swivel = None; s.keys = {k: [] for k in REST}; s.feel = {**FEEL, **(feel or {})}; s.gone = {}; s.aim = {}; s.pins = []; s.wind = lambda T: (0., 0., 0.); s.gust = 0.; s.press = lambda T: 0.; s.thick = lambda T: 0.; s.air = lambda T: .55; s.grow = lambda T: (1., 1.); s.loose = lambda T: 0.; s.drag = .9; s.floor = -1e9; s.damp = .15; s.taps = []; s.kick = []
    def hook(s, T): return s.inn(s.hookw(T))
    def inn(s, P): """world -> solver"""; return (np.asarray(P, float) - s.o) / s.k
    def stand(s, fn, drop=1e9, catch=None):
        """it holds itself up: fn(T) -> (world point its belly leans on, how high the neck is above that in pattern units). At `drop` it falls straight down and the hook catches the world point `catch`"""
        s.stands, s.fall = fn, (drop, catch); return s
    def rod(s, a, b, r, until=1e9): """a real bar in the place (world points): the cloth lies over it and against it, until T = until"""; s.rods.append((np.asarray(a, float), np.asarray(b, float), r, until)); return s
    def pose(s, T, name=None, d=.24, **ch):
        """from T on: a pose from POSE and / or single channels"""
        for k, v in {**({**{c: REST[c] for c in ('arm_l', 'arm_r', 'pole_l', 'pole_r', 'wrist_l', 'wrist_r', 'shrug_l', 'shrug_r', 'perk')}, **POSE[name]} if name else {}), **ch}.items(): s.keys[k].append((T, np.asarray(v, float), d))
        return s
    def let_go(s, T, **parts):
        """the skeleton leaves. parts: seconds after T for 'arm_l', 'arm_r', 'sh_l', 'sh_r', 'neck', 'body'"""
        s.gone = {k: T + v for k, v in {**dict(body=0., arm_l=.05, arm_r=.12, sh_l=.35, sh_r=.62, neck=.55), **parts}.items()}; return s
    def canopy(s, hands, op, wide=1.72, rise=1.95, hem=.16):
        """it flies: op(T) 0 = a rag that streams in the wind, 1 = wide open like a parachute, the sleeves are the lines and both cuffs are held at hands(T) (one world point, or two). The hook point of the actor is now the top of the canopy"""
        G = s.G; s.gone = {k: -1e9 for k in ('arm_l', 'arm_r', 'sh_l', 'sh_r', 'body')}; s.sway = 0.; W = s.W; top = lambda T: np.asarray(s.hookw(T), float); s.can = lambda T: rotv((0, 1, 0), -s.roll(T)); s.grow = lambda T: (1 + .62 * op(T), 1 - .40 * op(T)); s.press = lambda T: (lambda p: (p, p, p * .1, p * .1, p * .1, p * .1, 0.))(4 + 26 * max(0., op(T)))
        def dome(q, y0):
            q = np.asarray(q, float)
            def f(T):
                o = op(T); x = np.sign(q[:, 0]) * (np.minimum(np.abs(q[:, 0]), .30) * (.8 + .3 * o) + np.maximum(np.abs(q[:, 0]) - .30, 0) / .67 * ((.34 + (wide - .33 - .34) * o))); z = q[:, 1] * (1 - o) - o * (.02 + .42 * (np.abs(x) / wide) ** 2.2); return top(T) + (np.c_[x, np.full(len(q), y0), z - s.stem] * W) @ s.can(T).T
            return f
        def rim(q, side):
            q = np.asarray(q, float); u = q[:, 0] / 1.03
            def f(T): o = op(T); return top(T) + (np.c_[u * 1.30, np.full(len(q), side * .42) * np.sqrt(np.maximum(0, 1 - u ** 2)), -1.30 + (.42 if side < 0 else .16) * (1 - u ** 2) - s.stem] * W) @ s.can(T).T
            return f
        for g in (-1, 1):
            s.pins.append((G.shoulder[g], dome(G.uv[G.shoulder[g]], 0.), lambda T: .22 + .20 * op(T))); i = G.cuff[g]; a = np.linspace(0, 2 * math.pi, len(i), endpoint=False)
            def hold(T, g=g, a=a): h = np.asarray(hands(T), float); h = h if h.ndim == 1 else h[(g + 1) // 2]; return h + np.c_[.07 * np.cos(a), .07 * np.sin(a), 0 * a] * W
            s.pins.append((i, hold, .55))
        s.pins += [(G.hem, rim(G.uv[G.hem], -1), lambda T: hem * max(0., op(T))), (G.hemb, rim(G.uv[G.hem], 1), lambda T: hem * max(0., op(T)))]; return s
    def raw(s, k, T):
        v = np.asarray(REST[k], float)
        for t, q, d in sorted(s.keys[k], key=lambda z: z[0]):
            if T >= t: v = v + (q - v) * float(ss((T - t) / d))
        return v
    def there(s, k, T, d=.10): """1 while a part of the skeleton is still in the shirt"""; return 1. if k not in s.gone else 1 - float(ss((T - s.gone[k]) / d))
    def rig(s, t0, t1, pre=1.4, n=10):
        """every film frame: the whole skeleton in world units"""
        G, S = s.G, s.S; dt = 1 / F / n; fr = {k: Follow(s.raw(k, t0 - pre - s.feel[k][3]), *s.feel[k][:3]) for k in REST}; vh = np.zeros(3); th = np.array((float(s.raw('lean', t0 - pre)), float(s.raw('nod', t0 - pre)))); om = np.zeros(2); w2 = s.g / (1.55 * S); out = []; N = int(round((t1 - t0 + pre) * F)) + 1; R = np.eye(3); H0 = None; fell = None; s.caught = None
        for i in range(N):
            for j in range(n):
                T = t0 - pre + (i - 1 + (j + 1) / n) / F; c = {k: fr[k](s.raw(k, T - s.feel[k][3]), dt) for k in REST}; own = s.stands is not None and T < s.fall[0]
                if own: q, h = s.stands(T); H = s.inn(q) + R @ np.array((0, 0, (s.stem + h) * S))
                elif s.stands is None: H = s.hook(T)
                else:                                                       # it drops; the hook catches the bar with one small hop
                    if fell is None: fell = [H0.copy(), vh * .3, T]
                    to = s.inn(s.fall[1]); fell[1][2] -= s.g * dt; P = fell[0]; P[2] += fell[1][2] * dt; u = float(ss((T - fell[2]) / .28)); P[:2] += (to[:2] - P[:2]) * min(1., u * .25 + (.05 if u > .9 else 0))
                    if P[2] < to[2]:
                        if s.caught is None: s.caught = T
                        P[2] = to[2]; fell[1][2] = -fell[1][2] * .22 if fell[1][2] < -1.2 else 0.
                    H = P.copy()
                H0 = H if H0 is None else H0; v1 = (H - H0) / dt; a = np.clip((v1 - vh) / dt, -220, 220) * (0. if own else s.sway); vh, H0 = v1, H; R0 = rotv((0, 0, 1), float(c['yaw']) + s.face(T)); al = R0.T @ a; ln, nd = float(c['lean']), float(c['nod']); z = .62 if own else s.damp if s.fall or s.loose(T) > .5 else .42; stiff = 3.2 if own else 1.6 if not s.fall else 1.
                for kt, kv in s.kick:
                    if kt <= T < kt + dt * 1.01: om += np.asarray(kv, float)
                om[0] += dt * (-w2 * stiff * (th[0] - ln) - 2 * z * math.sqrt(w2 * stiff) * om[0] - al[0] / (1.55 * S) * .8); om[1] += dt * (-w2 * stiff * (th[1] - nd) - 2 * z * math.sqrt(w2 * stiff) * om[1] + al[1] / (1.55 * S) * .8); th = th + dt * om; R = R0 @ rotv((0, 1, 0), -th[0] - s.roll(T)) @ rotv((1, 0, 0), th[1])
            O = H + R @ np.array((0, 0, -s.stem * S)); Rh = R @ rotv((0, 0, 1), float(c['look'])) @ rotv((0, 1, 0), -float(c['tilt'])) @ rotv((1, 0, 0), float(c['chin'])); f = dict(T=T, H=H, O=O, R=R, Rh=Rh, c={k: (float(v) if np.ndim(v) == 0 else v.copy()) for k, v in c.items()}); arms = {}
            for g, n_ in ((-1, 'l'), (1, 'r')):
                sh = np.array((g * .92, 0., -.28 + float(c['shrug_' + n_]))); W = np.array(c['arm_' + n_], float); k = float(np.clip(c['to_' + n_], 0, 1.2)); inside = float(ss((T - t0 + pre - .10) / .80))
                if n_ in s.aim and k > 1e-3: Wd = R.T @ (s.inn(s.aim[n_](T)) - O) / S; W = W + (Wd - W) * k
                flat = np.array((g * (G.S0[0] + G.d0[0] * 1.9), 0., G.S0[1] + G.d0[1] * 1.9)); W = flat + (W - flat) * inside      # the arm starts inside the flat sleeve, then takes its pose
                v = W - sh; l = np.linalg.norm(v); La, Lb = .98, .94; l2 = min(l, (La + Lb) * .995); W = sh + v / l * l2; m = (l2 * l2 + La * La - Lb * Lb) / (2 * l2); r = math.sqrt(max(0., La * La - m * m)); e = v / l; po = np.asarray(c['pole_' + n_], float) * inside + np.array((g * .7, .25, -.5)) * (1 - inside); po = unit(po - e * (po @ e)); El = sh + e * m + po * r; d1, d2 = unit(El - sh), unit(W - El); d0 = np.array((g * G.d0[0], 0., G.d0[1])); R1 = turn(d0, d1); R2 = turn(d1, d2) @ R1; wr = float(c['wrist_' + n_]); ax = unit(np.cross(d2, (0, -1., 0)) + 1e-9); R3 = rotv(ax, wr * g) @ R2; arms[g] = dict(sh=O + S * R @ sh, el=O + S * R @ El, wr=O + S * R @ W, R=R @ R3, d=R @ (R3 @ d0))
            f['arms'] = arms; out.append(f)
        return out
    def bake(s, name, t0, t1, pre=1.4, folds=True, save=True, verbose=True, view=None):
        import time; t_ = time.time(); G, S = s.G, s.S; s.o = np.asarray(s.hookw(t0), float) if s.o is None else s.o; fr = s.rig(t0, t1, pre); n = G.n; w = np.ones(n); w[G.tie.ravel()] = .45; x = (G.V * S) @ fr[0]['R'].T + fr[0]['O']; v = np.zeros_like(x); f0 = fr[0]; X = []; nq = G.n0; uv = G.uv; nb = uv[G.neckb]; nf = uv[G.neckf]
        ring = lambda q, sy: np.c_[q[:, 0] * 1.04, sy * .25 * np.sqrt(np.maximum(0, 1 - (q[:, 0] / .36) ** 2)), q[:, 1]]; NB, NF = ring(nb, 1.), ring(nf, -1.); shp = {g: np.c_[uv[G.shoulder[g]][:, 0], np.zeros(len(G.shoulder[g])), uv[G.shoulder[g]][:, 1]] for g in (-1, 1)}; cu = {g: G.cuff[g, 'u'] for g in (-1, 1)}; TI = G.tie[0]; TI2 = G.tie[1]; tp = np.c_[uv[np.r_[TI, TI2]][:, 0], np.full(6, -.33), uv[np.r_[TI, TI2]][:, 1] - .03]; hc = {-1: G.hem[:4], 1: G.hem[-4:]}
        def pins(f):
            T, R, O, Rh, c = f['T'], f['R'], f['O'], f['Rh'], f['c']; I, P, K = [], [], []; add = lambda i, p, k: (I.append(np.asarray(i)), P.append(p), K.append(np.full(len(i), k)))
            nk = s.there('neck', T); op = c['open']; q = np.r_[NB, NF] * (1 + .22 * op, 1 + .3 * op, 1); add(np.r_[G.neckb, G.neckf], O + S * (q @ Rh.T), .35 * nk)
            for g, n_ in ((-1, 'l'), (1, 'r')):
                q = shp[g].copy(); q[:, 2] += c['shrug_' + n_] * np.clip((np.abs(q[:, 0]) - .28) / .68, 0, 1); add(G.shoulder[g], O + S * (q @ R.T), .45 * s.there('sh_' + n_, T)); a = f['arms'][g]; fi = c['finger_' + n_]; ua = cu[g]; w_ = .52 * S; al = s.there('arm_' + n_, T); rx, ry = w_ * .30 * (1 - .35 * fi), w_ * .24 * (1 - .55 * fi); e1 = a['R'] @ np.array((g * math.sin(math.acos(G.d0[0])), 0, G.d0[0])); e2 = a['R'] @ np.array((0, -1., 0)); add(G.cuff[g], a['wr'] + np.outer(np.cos(ua) * rx, e1) + np.outer(np.sin(ua) * ry, e2) + np.outer(.17 * S * fi * np.cos(ua) + .04 * S, a['d']), .30 * al)
                h_ = c['hem_' + n_]; add(hc[g], O + S * ((np.c_[uv[hc[g]][:, 0], np.full(4, -.10), uv[hc[g]][:, 1]] + (g * .10 * h_, -.30 * h_, .30 * h_)) @ R.T), .10 * min(1., abs(h_) * 1.5) * s.there('body', T))
            add(np.r_[TI, TI2], O + S * ((tp + (0, 0, -.10 * op - .12 * c['knot'])) @ Rh.T), .6 * nk)
            for i, fn, k in s.pins: add(i, s.inn(np.asarray(fn(T), float).reshape(-1, 3)), k(T) if callable(k) else k)
            return np.concatenate(I).astype(np.int32), np.concatenate(P), np.concatenate(K).astype(float)
        def caps(f):
            o = []; c = f['c']; br = .75 + .25 * min(1.2, c['breath'])
            for g, n_ in ((-1, 'l'), (1, 'r')): a = f['arms'][g]; k = s.there('arm_' + n_, f['T']) * min(1., .5 + (f['T'] - t0 + pre) * 5) * br * S; o += [(*a['sh'], *a['el'], .175 * k, .135 * k, 1. if g < 0 else 2.), (*a['el'], *(a['wr'] - .20 * S * a['d']), .135 * k, .10 * k, 1. if g < 0 else 2.)]
            return np.array(o + [(*s.inn(a), *s.inn(b), *(2 * [r / s.k * (f['T'] < u)]), 9.) for a, b, r, u in s.rods])
        def body(f): b = f['c']['breath']; k = s.there('body', f['T'], .55) * min(1., (f['T'] - t0 + pre) * 2.5); return np.r_[f['O'], f['R'].ravel(), -.30 * S, -1.95 * S, (.58 + .10 * b) * S, .29 * b * S, k]
        def rest(T): gx, gz = s.grow(T); m = np.where(G.sleeve_of[G.E[:, 0]] == 0, 1., 0.)[:, None]; k = np.where(m > 0, (gx, gz), 1.); mb = np.where(G.sleeve_of[G.B[:, 0]] == 0, 1., 0.)[:, None]; kb = np.where(mb > 0, (gx, gz), 1.); return S * np.linalg.norm(G.dE * k, axis=1), S * np.linalg.norm(G.dB * kb, axis=1)
        prs = lambda T: (lambda p: np.array((p, p, p * .5, p * .5, p * .5, p * .5, 0.)) if np.ndim(p) == 0 else np.array(p, float))(s.press(T))
        far = [(a, i, G.geo[k, i]) for k, a in enumerate(G.anc) for i in range(nq) if .3 < G.geo[k, i] < 1e6]; N = np.array([(a, i) for a, i, _ in far], np.int32); nd = np.array([d for *_, d in far]) * S * 1.015; T2 = G.Tf[(np.abs(uv[G.Tf].mean(1)[:, 0]) < .5)]; tc = uv[T2].mean(1); tief = np.array([(i, *T2[np.argmin(((tc - uv[i]) ** 2).sum(1))]) for i in G.tie.ravel()], np.int32); s.clip = tief[len(tief) // 2 - 4:len(tief) // 2 + 5]; own = G.sleeve_of.astype(np.int32); P0, C0, B0 = pins(f0), caps(f0), body(f0); l0, b0 = rest(f0['T']); p0 = prs(f0['T'])
        for i, f in enumerate(fr):
            P1, C1, B1 = pins(f), caps(f), body(f); l1, b1 = rest(f['T']); p1 = prs(f['T'])
            _step(x, v, w, s.sub, 1 / F, np.array((0., 0., -s.g)), s.drag + s.thick(f['T']), .022, G.E, l0, l1, G.kE, G.B, b0, b1, G.kB, N, nd * max(1., *s.grow(f['T'])), G.pair, .045 * S, P1[0], P0[1], P1[1], P0[2], P1[2], C0, C1, own, G.along, B0, B1, G.T, G.part, p0, p1, np.array(s.wind(f0['T']), float), np.array(s.wind(f['T']), float), float(s.gust), float(s.air(f['T'])), f0['T'], tief, float(s.floor), s.there('neck', f['T'], .3)); X.append(x.copy()); P0, C0, B0, l0, b0, p0, f0 = P1, C1, B1, l1, b1, p1, f
            if not np.isfinite(x).all(): raise FloatingPointError(f'{name}: the cloth blew up at {f["T"]:.2f}')
        k = int(round(pre * F)); X = np.array(X[k:]); fr = fr[k:]; out = lambda P: np.asarray(P) * s.k + s.o; m = X.reshape(-1, 3).min(0); qz = 60000 / float(np.ptp(X.reshape(-1, 3), axis=0).max() + 1e-6); d = dict(X=np.round((X - m) * qz).astype(np.uint16), m=out(m), q=s.k / qz, t0=t0, S=s.W, H=out([f['H'] for f in fr]), O=out([f['O'] for f in fr]), R=np.array([f['R'] for f in fr]), Rh=np.array([f['Rh'] for f in fr]), ch=np.array([[f['c'][q] for q in ('open', 'perk', 'knot', 'breath', 'shrug_l', 'shrug_r')] for f in fr]), nk=np.array([s.there('neck', f['T']) for f in fr]), wr=out([[f['arms'][g]['wr'] for g in (-1, 1)] for f in fr]), stem=s.stem, sw=np.array([(0. if s.fall is None or f['T'] < s.fall[0] else float(ss((f['T'] - s.fall[0]) / .22))) if s.swivel is None else float(s.swivel(f['T'])) for f in fr]))
        if folds: d['fold'], d['foldw'] = find_folds(G, X, S)
        verbose and print(name, len(X), 'frames', round(time.time() - t_, 1), 's', flush=True); s.X, s.fr, s.d = X, fr, d
        if save: os.makedirs(LF + '/sims', exist_ok=True); tmp = f'{LF}/sims/{name}.{os.getpid()}.npz'; np.savez_compressed(tmp, **d); os.replace(tmp, f'{LF}/sims/{name}.npz')
        return s

# ---------------------------------------------------------------- the ink
import contextlib
import motion as M; from motion import WH, GRN, RED, CARD; from type_ink import stroke
RS = .25                                                                    # the drawing is worked out on a small picture of fixed size, so preview and final show the same lines
@njit(cache=True, fastmath=True)
def _buf(q, iy, T, patch, sh, h, w):
    """depth (1/distance), patch and tone of everything; tone is negative where we look at the inside"""
    zb = np.zeros((h, w), np.float32); ib = np.full((h, w), -1, np.int8); sb = np.zeros((h, w), np.float32)
    for t in range(len(T)):
        a, b, c = T[t, 0], T[t, 1], T[t, 2]; ax, ay, bx, by, cx, cy = q[a, 0], q[a, 1], q[b, 0], q[b, 1], q[c, 0], q[c, 1]; ar = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(ar) < 1e-7: continue
        x0, x1, y0, y1 = max(0, int(math.ceil(min(ax, bx, cx) - .5))), min(w - 1, int(math.floor(max(ax, bx, cx) - .5))), max(0, int(math.ceil(min(ay, by, cy) - .5))), min(h - 1, int(math.floor(max(ay, by, cy) - .5))); r = 1 / ar; sg = 1. if ar < 0 else -1.
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((bx - x - .5) * (cy - y - .5) - (by - y - .5) * (cx - x - .5)) * r; v = ((cx - x - .5) * (ay - y - .5) - (cy - y - .5) * (ax - x - .5)) * r; g = 1 - u - v
                if u < -1e-6 or v < -1e-6 or g < -1e-6: continue
                z = u * iy[a] + v * iy[b] + g * iy[c]
                if z > zb[y, x]: zb[y, x] = z; ib[y, x] = patch[t]; sb[y, x] = max(1e-3, sg * (u * sh[a] + v * sh[b] + g * sh[c])) * sg
    return zb, ib, sb
@njit(cache=True, fastmath=True)
def _mask(q, T, sel, h, w):
    m = np.zeros((h, w), np.uint8)
    for t in sel:
        a, b, c = T[t, 0], T[t, 1], T[t, 2]; ax, ay, bx, by, cx, cy = q[a, 0], q[a, 1], q[b, 0], q[b, 1], q[c, 0], q[c, 1]; ar = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(ar) < 1e-7: continue
        x0, x1, y0, y1 = max(0, int(math.ceil(min(ax, bx, cx) - .5))), min(w - 1, int(math.floor(max(ax, bx, cx) - .5))), max(0, int(math.ceil(min(ay, by, cy) - .5))), min(h - 1, int(math.floor(max(ay, by, cy) - .5))); r = 1 / ar
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((bx - x - .5) * (cy - y - .5) - (by - y - .5) * (cx - x - .5)) * r; v = ((cx - x - .5) * (ay - y - .5) - (cy - y - .5) * (ax - x - .5)) * r
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: m[y, x] = 255
    return m
def bil(a, p):
    """picture values at points p (x, y), smooth between pixels"""
    h, w = a.shape; x, y = np.clip(p[:, 0] - .5, 0, w - 1.001), np.clip(p[:, 1] - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v
def _ring(q, k):
    """smooth a closed line"""
    n = len(q); r = max(1, min(n // 3, int(3 * k + 1))); g = np.exp(-.5 * (np.arange(-r, r + 1) / k) ** 2); g /= g.sum(); e = np.r_[q[-r:], q, q[:r]]; return np.stack([np.convolve(e[:, i], g, 'valid') for i in range(q.shape[1])], 1)
def even(q, d, closed=False): e = np.r_[q, q[:1]] if closed else q; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]; n = max(2, int(L[-1] / d) + 1); u = np.linspace(0, L[-1], n + 1)[:-1] if closed else np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, e[:, i]) for i in range(q.shape[1])], 1)
def outlines(m, soft=1.2, d=2.2, least=50):
    """closed outlines of a mask, exact to a fraction of a pixel"""
    o = []; g = cv2.GaussianBlur(m, (0, 0), soft).astype(np.float32) / 255; gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0, scale=.125), cv2.Sobel(g, cv2.CV_32F, 0, 1, scale=.125)
    for k in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        if len(k) < 12 or cv2.contourArea(k) < least: continue
        q = even(_ring(k[:, 0].astype(float) + .5, 1.3), d, True)
        for _ in range(2): a, b, c = bil(g, q), bil(gx, q), bil(gy, q); st = (a - .5) / (b * b + c * c + 2e-3); q = q - np.c_[st * b, st * c].clip(-1.2, 1.2)
        n = len(q); a = np.roll(q, -5, 0) - q; b = q - np.roll(q, 5, 0); t = np.abs(np.arctan2(cr(b, a), (a * b).sum(1))); k_ = ss((np.max([np.roll(t, i) for i in range(-3, 4)], 0) - .55) / .45)[:, None]; o.append(_ring(q, 3.4) * (1 - k_) + _ring(q, .9) * k_)
    return o
def curve(P, n=8): P = np.asarray(P, float); return np.array([.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3) for a, b, c, d in zip(np.r_[P[:1], P[:-2]], P[:-1], P[1:], np.r_[P[2:], P[-1:]]) for u in np.linspace(0, 1, n, endpoint=False)] + [P[-1]])
_G = {}
def garment(**k):
    q = tuple(sorted(k.items()))
    if q not in _G: _G[q] = Shirt(**k)
    return _G[q]
PATCH = np.array([0, 0, 1, 2, 3, 4, 5], np.int8)                           # body, left upper / fore, right upper / fore, tie
LIMB = ((0,), (1, 2), (3, 4))
dark = lambda k, a=0.: tuple(v * k + a for v in CARD)
class Take:
    def __init__(s, src):
        d = src.d if isinstance(src, Act) else np.load(f'{LF}/sims/{src}.npz'); s.d = {k: d[k] for k in (d if isinstance(d, dict) else d.files)}; s.X = s.d['X'].astype(np.float32) * np.float32(s.d['q']) + s.d['m'].astype(np.float32); s.t0 = float(s.d['t0']); s.S = float(s.d['S']); s.n = len(s.X); s.t1 = s.t0 + (s.n - 1) / F; G = s.G = garment(); s.stem = float(s.d['stem']); s.rod = .13 * s.S
        s.nk = np.r_[G.neckb, G.neckf]; q = G.uv[s.nk]; k = np.r_[np.ones(len(G.neckb)), -np.ones(len(G.neckf))]; s.nr = np.c_[q[:, 0] * 1.04, k * .25 * np.sqrt(np.maximum(0, 1 - (q[:, 0] / .36) ** 2)), q[:, 1]] * s.S; s.pt = PATCH[G.part]; s.sel = [np.flatnonzero(s.pt == i) for i in range(6)]; s.dec = {}
        el = lambda g: int(np.argmin(np.abs(G.along - G.sleeve * .5) + 9. * (G.sleeve_of != (1 if g < 0 else 2)) + G.uv[:, 1] * -.2)); s.anchor = (int(G.shoulder[-1][0]), int(G.shoulder[-1][-1]), el(-1), int(G.shoulder[1][-1]), el(1)); s.fold = s.d.get('fold')
    def _u(s, T): f = min(s.n - 1.001, max(0., (T - s.t0) * F)); return int(f), f - int(f)
    def at(s, T): a, u = s._u(T); return (s.X[a] * (1 - u) + s.X[a + 1] * u).astype(np.float64)
    def ch(s, k, T): a, u = s._u(T); v = s.d[k]; return v[a] * (1 - u) + v[a + 1] * u
    def neck(s, X):
        """where the collar sits: the best rigid fit to the neck of the cloth -> (origin, axes)"""
        P = X[s.nk]; a, b = s.nr.mean(0), P.mean(0); U, _, V = np.linalg.svd((s.nr - a).T @ (P - b)); D = np.diag([1, 1, np.sign(np.linalg.det(V.T @ U.T))]); R = V.T @ D @ U.T; return b - R @ a, R
    def on(s, X, P, layer=0):
        """points of the pattern -> the same points on the moving cloth"""
        P = np.asarray(P, float); k = (P.tobytes(), layer)
        if k not in s.dec: s.dec[k] = s.G.locate(P, layer)
        i, w = s.dec[k]; return (X[i] * w[..., None]).sum(1)
    def draw(s, c, T=None, w=15., col=WH, tie=RED, over=(), tag='MANAGER', move=(0, 0, 0), wire=True, folds=True, tone=1., paper=CARD, collar=True, buttons=True, real=None, dress=None, tag_at=(.60, -.76), tag_w=.54):
        """over = sleeves ('l', 'r') that pass in front of him; everything else stays behind him. wire = the hanger it hangs from. real = fn(im) -> mask at the size of im: a real thing (the pipe) that stands in front of the body, but behind tie and sleeves. dress = fn(line, on, X, lw): your own lines on the cloth (lapels, a pocket)"""
        T = c.T if T is None else T; G, S = s.G, s.S; X = s.at(T) + np.asarray(move, float); q, y = c._p(X); iy = 1 / y; W_, H_ = int(M.W * RS), int(M.H * RS); lo = np.maximum(np.floor(q.min(0) * RS).astype(int) - 8, (-60, -60)); hi = np.minimum(np.ceil(q.max(0) * RS).astype(int) + 8, (W_ + 60, H_ + 60)); w_, h_ = hi - lo
        if w_ < 12 or h_ < 12: return None
        O_, Rn = s.neck(X); op, perk, knot = s.ch('ch', T)[:3]; Q = q * RS - lo; tr = G.T; nn = np.cross(X[tr[:, 1]] - X[tr[:, 0]], X[tr[:, 2]] - X[tr[:, 0]]); N = np.zeros_like(X); [np.add.at(N, tr[:, i], nn) for i in range(3)]; N = unit(N); Lg = c.oR.T @ c.cr.T @ unit(np.array((-.50, -.62, .60))); zb, ib, sb = _buf(Q, iy, tr, s.pt, N @ Lg, int(h_), int(w_)); lw = w * float(np.clip(np.median(M.Z * M.D * c.cf * iy) * S / 260., .40, 1.5)); cv = lambda p: (p + lo) / RS
        dist = np.where(zb > 0, 1 / np.maximum(zb, 1e-4), 0).astype(np.float32); near_ = cv2.blur(dist, (3, 3)) / np.maximum(cv2.blur((zb > 0).astype(np.float32), (3, 3)), .11); MK = [_mask(Q, tr, s.sel[i], int(h_), int(w_)) for i in range(5)]
        def trace(m, own_, anc, inner=None):
            """outlines with their line weight = how far the depth steps back behind the edge. inner: only where it lies over these patches"""
            o = []
            for k in outlines(m):
                k = np.roll(k, -int(np.argmin(((k - Q[anc]) ** 2).sum(1))), 0); t = np.roll(k, -1, 0) - np.roll(k, 1, 0); n = unit(np.c_[t[:, 1], -t[:, 0]]); n = n if cr(k, np.roll(k, -1, 0)).sum() > 0 else -n; A, B = (np.clip((k + n * e).astype(int), 0, (w_ - 1, h_ - 1)) for e in (-2.4, 2.4)); a, b = (A[:, 1], A[:, 0]), (B[:, 1], B[:, 0]); free = zb[b] <= 0; gap = np.where(free, 9., near_[b] - near_[a]); wt = np.where(np.isin(ib[a], own_), ss((gap / S - .07) / .16), 0.)
                if inner: wt = wt * np.isin(ib[b], inner) * ~free
                g = np.hanning(11)[1:-1]; g /= g.sum(); wt = np.convolve(np.r_[wt[-4:], wt, wt[:4]], g, 'valid'); o.append((k, wt))
            return o
        LM = [np.maximum.reduce([MK[i] for i in l]) for l in LIMB]; OUT = [trace(LM[j], LIMB[j], s.anchor[(0, 1, 3)[j]]) for j in range(3)]; INN = [[]] + [trace(MK[f], (f,), s.anchor[u], (u,)) + trace(MK[u], (u,), s.anchor[u], (f,)) for u, f in LIMB[1:]]
        ov = [(int(((LM[0] > 0) & np.isin(ib, l)).sum()), int(((LM[j + 1] > 0) & (ib == 0)).sum())) for j, l in enumerate(LIMB[1:])]; late = {j + 1 for j, (a, b) in enumerate(ov) if a > 1.2 * b}; far = np.full((h_, w_), 255, np.uint8)
        for o in OUT:
            for k, wt in o: v = np.flatnonzero((wt > .3) & (np.roll(wt, -1) > .3)); k2 = np.roll(k, -1, 0); cv2.polylines(far, [np.int32(np.round(np.stack([k[j], k2[j]]))) for j in v], False, 0, 1) if len(v) else None
        far = cv2.distanceTransform(far, cv2.DIST_L2, 3) / RS; cv = lambda p: (p + lo) / RS
        def runs(k, wt, wd, sd, closed, col=col, least=70):
            """the visible stretches of a line, each a stroke of its own that starts and ends like a hand would"""
            v = wt > .06; n = len(k); j = 0
            if v.all() and closed: stroke(c, cv(np.r_[k, k[:1]]), wd * np.r_[wt, wt[:1]] ** .6, col, seed=sd); return
            if closed and v[0] and v[-1]: st = int(np.flatnonzero(~v)[-1]) + 1; k, wt, v = np.roll(k, -st, 0), np.roll(wt, -st), np.roll(v, -st)
            while j < n:
                if not v[j]: j += 1; continue
                a = j
                while j < n and v[j]: j += 1
                if j - a < 3: continue
                L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k[a:j], axis=0), axis=1))] / RS
                if L[-1] > least: stroke(c, cv(k[a:j]), wd * wt[a:j] ** .6 * (1 - .5 * np.exp(-L / 26) - .5 * np.exp(-(L[-1] - L) / 30)), col, seed=sd + a * .01)
        def line(P3, wd, sd, prof=1., near=(14, 34), face=True, tol=.05, patch=None, col=col, least=20):
            """a line that lies on the cloth: hidden where the cloth hides it, silent where it would run along an outline"""
            z, yy = c._p(P3); k = z * RS - lo; i = np.clip(k.astype(int), 0, (w_ - 1, h_ - 1)); a = (i[:, 1], i[:, 0]); ok = (yy < dist[a] + tol * S) & (zb[a] > 0)
            if face is not None: ok &= (sb[a] > 0) == face
            if patch is not None: ok &= np.isin(ib[a], patch)
            wt = ok * (ss((far[a] - near[0]) / (near[1] - near[0])) if near else 1.); g = np.hanning(7)[1:-1]; wt = np.convolve(np.pad(wt.astype(float), 2, 'edge'), g / g.sum(), 'valid') if len(wt) > 5 else wt; runs(k, wt * prof, wd, sd, False, col, least)
        def paint(idx):
            """dark paper with a little of the light that falls on the cloth"""
            pol = [cv(k) for i in idx for k, _ in OUT[i]]
            if not pol: return
            lum = np.where(sb < 0, .42, .55 + 2.1 * tone * np.clip(sb, 0, 1) ** 1.8).astype(np.float32); k_ = (zb > 0).astype(np.float32); den = cv2.GaussianBlur(k_, (0, 0), 1.6); lum = np.where(den > .02, cv2.GaussianBlur(lum * k_, (0, 0), 1.6) / np.maximum(den, .02), 1.).astype(np.float32)
            def f(im):
                K = c.K; a0, a1 = lo / RS * K, hi / RS * K; X0, Y0, X1, Y1 = max(0, int(a0[0])), max(0, int(a0[1])), min(im.shape[1], int(a1[0]) + 1), min(im.shape[0], int(a1[1]) + 1)
                if X1 <= X0 or Y1 <= Y0: return
                m = np.zeros((Y1 - Y0, X1 - X0), np.uint8); [cv2.fillPoly(m, [np.int32(np.round((p * K - (X0, Y0)) * 16))], 255, cv2.LINE_AA, 4) for p in pol]; L = cv2.warpAffine(lum, np.float32([[K / RS, 0, a0[0] - X0], [0, K / RS, a0[1] - Y0]]), (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); a = m[..., None].astype(np.float32) / 255; r = im[Y0:Y1, X0:X1]; r[:] = (r * (1 - a) + (np.float32(paper) * L[..., None]).clip(0, 255) * a + .5).astype(np.uint8)
            c._do(f)
        def edge(j): [runs(k, wt, lw * (1. if j else 1.05), 10 + j * 7 + e, True, least=90) for e, (k, wt) in enumerate(OUT[j])]; [runs(k, wt, lw * .9, 40 + j * 7 + e, True, least=60) for e, (k, wt) in enumerate(INN[j])]
        def cuff(i):
            """the open end (we look into it) and the seam of the cuff"""
            g = -1 if i == 2 else 1; r = G.cuff[g]; line(curve(X[np.r_[r, r[:1]]], 4), lw * .85, 60 + i, near=(8, 22), face=None, tol=.03); v = np.linspace(-.04, .64, 18); P = (G.S0 + G.d0 * (G.sleeve - .30) - np.outer(v, G.nrm)) * (g, 1); P = P[[cv2.pointPolygonTest(G.outl, tuple(map(float, p)), True) > .008 for p in P]]; [line(s.on(X, P, k), lw * .62, 64 + i + 2 * k, near=None, patch=[i]) for k in (0, 1)]
        def limb(js, all_=False):
            """paint and draw sleeves (1, 2) or the body (0)"""
            paint(js); [edge(j) for j in js]; idx = [i for j in js for i in LIMB[j]]; folds and s.fold is not None and s.folds(X, T, line, lw * .66, idx); [cuff(LIMB[j][1]) for j in js if j]
        front = {j for j, n_ in ((1, 'l'), (2, 'r')) if n_ in over}; cp = lambda P: c.px(O_ + (np.asarray(P, float) * S) @ Rn.T); early = [j for j in (1, 2) if j not in front and j not in late]; kept = {}; real and c._do(lambda im: kept.__setitem__(0, im.copy())); early and limb(early); paint([0])
        if collar:                                                              # the inside of the neck: nobody there, only the size label and the wire
            bk = curve([(-.40, .02, .13), (-.30, .20, .20), (0, .27, .225), (.30, .20, .20), (.40, .02, .13)], 6); c.fill(np.r_[cp(bk), cp([(.33, -.12, .06), (.16, -.25, -.06), (-.16, -.25, -.06), (-.33, -.12, .06)])], dark(.35)); z = cp([(-.09, .255, .15), (.09, .255, .15), (.09, .25, .03), (-.09, .25, .03)]); c.fill(z, dark(1.6, 8)); stroke(c, np.r_[z, z[:1]], np.full(5, lw * .45), col, seed=71, boil=.4); stroke(c, cp(bk), np.full(len(bk), lw * .92), col, seed=70)
        wire and s.wire(c, T, lw, col, move); edge(0); folds and s.fold is not None and s.folds(X, T, line, lw * .66, [0])
        if buttons: line(s.on(X, [(.10, z) for z in np.linspace(-.42, -G.length + .06, 40)]), lw * .60, 90, near=None, patch=[0]); a = np.linspace(0, 2 * math.pi, 9); [line(s.on(X, np.c_[.035 * np.cos(a), z + .035 * np.sin(a)]), lw * .55, 92 + j, near=None, patch=[0]) for j, z in enumerate((-1.86, -2.18))]
        if tag:
            tx, tz = tag_at; tw = tag_w / 2; z = c.px(s.on(X, [(tx - tw, tz + .37 * tw), (tx + tw, tz + .37 * tw), (tx + tw, tz - .37 * tw), (tx - tw, tz - .37 * tw)])); e_ = [float(np.hypot(*(z[i] - z[i - 1]))) for i in range(4)]
            if sum(z[i - 1][0] * z[i][1] - z[i][0] * z[i - 1][1] for i in range(4)) > 0 and min(e_) > .10 * max(e_): c.fill(z, col); m = z.mean(0); c.words(tag, m + (z - m) * (.90, .74), 1, CARD, fit=True)
        dress and dress(line, lambda P, l=0: s.on(X, P, l), X, lw)
        if real:
            def hold(im): m = real(im); m is not None and im.__setitem__(slice(None), cv2.blendLinear(kept[0], im, m, 1 - m))
            c._do(hold)
        if tie is not None:
            A, B = c.px(curve(X[G.tie[:, 0]], 3)), c.px(curve(X[G.tie[:, 2]], 3)); [c.fill([A[i], B[i], B[i + 1], A[i + 1]], tie) for i in range(len(A) - 1)]; z = np.r_[A, B[::-1]]; stroke(c, np.r_[z, z[:1]], np.full(len(z) + 1, lw * .80), col, seed=80)
        late_ = [j for j in sorted(late) if j not in front]; late_ and limb(sorted(late_, key=lambda j: -float(np.median(y[s.G.cuff[-1 if j == 1 else 1]]))))
        if collar: s.collar(c, cp, lw, col, min(1.3, op), perk, knot, tie)
        if front:
            with c.front(): limb(sorted(front))
        return dict(neck=O_, axes=Rn, lw=lw, px=q)
    def folds(s, X, T, line, wd, idx):
        a, u = s._u(T); U, V = s.d['fold'], s.d['foldw']
        for k in range(len(U)):
            v = (V[k, a] * (1. - u) + V[k, a + 1] * u) / 255.
            if v.max() < .08: continue
            q = U[k, a].astype(float) * (1 - u) + U[k, a + 1].astype(float) * u; q = curve(q, 3); t, w = s.G.quick(q); line((X[t] * w[..., None]).sum(1), wd, 110 + k * 3, prof=np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(v)), v), near=(18, 46), patch=idx, least=46)
    def wire(s, c, T, lw, col, move=(0, 0, 0)):
        """the hanger's hook: seen from the front it is a question mark; when it hangs on a bar it has turned and goes over it"""
        H, O = s.ch('H', T) + move, s.ch('O', T) + move; R = s.ch('R', T); sw = float(s.ch('sw', T)); S = s.S; rb = max(.14 * S, 1.15 * s.rod * sw) if sw > .5 else .14 * S * (1 - sw) + 1.15 * s.rod * sw; b = np.linspace(-2.05, 1.55, 16); ax = R @ rotv((0, 0, 1), sw * math.pi / 2) @ np.array((1., 0, 0)); up = R @ np.array((0, 0, 1.)); C = H + up * (-rb * (1 - sw)); arc = [C + ax * (rb * math.sin(q)) + up * (rb * math.cos(q)) for q in b]; P = curve(np.r_[arc, [C + up * (-rb * 1.45) + ax * rb * .25, C - up * rb * 2.0, O + up * (.18 * S), O - up * (.12 * S)]], 3); stroke(c, c.px(P), np.full(len(P), lw * .85), col, seed=75)
    def collar(s, c, cp, lw, col, op, perk, knot, tie):
        """the head: two stiff leaves. op = it speaks, perk = the points go up"""
        if tie is not None: k = knot * .12 + op * .10; z = cp([(-.125, -.30, .02 - k), (.125, -.30, .02 - k), (.085, -.36, -.17 - k), (-.085, -.36, -.17 - k)]); c.fill(z, tie); stroke(c, np.r_[z, z[:1]], np.full(5, lw * .8), col, seed=81)
        for g in (-1, 1):
            A, B, C, D, E, N_ = (np.array((g * x, y, z)) for x, y, z in ((.035 + .20 * op, -.285 - .04 * op, .035 + .02 * op), (.33 + .26 * op, -.37 - .05 * op, -.37 + .16 * op + .34 * perk), (.50 + .05 * op, -.13, -.115 + .06 * perk), (.47, .06, -.01), (.405, .02, .135), (.27 + .09 * op, -.20, .075))); L = [curve([E, N_, A], 7), curve([A, A * .55 + B * .45 + (-g * .012, 0, .01), B], 5), curve([B, B * .5 + C * .5 + (g * .02, 0, -.03), C, D, E], 6)]; c.fill(cp(np.r_[L[0], L[1][1:], L[2][1:]]), dark(1.35)); [stroke(c, cp(l), np.full(len(l), lw * k), col, seed=72 + 2 * j + (g > 0)) for j, (l, k) in enumerate(zip(L, (.9, 1., 1.)))]
def find_folds(G, X, S, most=6, light=(-.50, -.62, .60), pitch=.05, m=12, verbose=True):
    """the few lines an illustrator would keep. The tone of the cloth, laid out flat on the pattern; its dark valleys are the shadow sides of folds. Strongest first, each one followed through time in both directions, then nothing else may live beside it"""
    from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf
    x0, x1, z0, z1 = -2.40, 2.40, -G.length, .06; w, h = int((x1 - x0) / pitch) + 1, int((z1 - z0) / pitch) + 1; gx, gz = np.meshgrid(x0 + pitch * np.arange(w), z1 - pitch * np.arange(h)); T, W = G.quick(np.stack([gx, gz], -1)); tx0, tz1, pi, _, okt = G.table(); ok = okt[np.clip(((tz1 - gz) / pi).round().astype(int), 0, okt.shape[0] - 1), np.clip(((gx - tx0) / pi).round().astype(int), 0, okt.shape[1] - 1)] > 0; L = unit(np.array(light, float)); n = len(X); R = np.zeros((n, h, w), np.float32); TX = np.zeros((n, h, w, 2), np.float32); k0 = np.maximum(gf(ok.astype(np.float32), 1.25), .05); inn = cv2.erode(np.uint8(ok), np.ones((3, 3), np.uint8)) > 0
    for f in range(n):
        x = X[f]; tr = G.Tf; nn = np.cross(x[tr[:, 1]] - x[tr[:, 0]], x[tr[:, 2]] - x[tr[:, 0]]); N = np.zeros((G.n, 3)); [np.add.at(N, tr[:, i], nn) for i in range(3)]; N = unit(N); q = unit((N[T] * W[..., None]).sum(2)); s = np.where(ok, q @ L, 0); fc = np.clip((-q[..., 1] - .12) / .3, 0, 1); a = gf(s.astype(np.float32), 1.25) / k0; ax = np.gradient(a, axis=1); az = np.gradient(a, axis=0); xx, zz, xz = np.gradient(ax, axis=1), np.gradient(az, axis=0), np.gradient(ax, axis=0); d = np.sqrt((xx - zz) ** 2 / 4 + xz ** 2); l = (xx + zz) / 2 + d; th = .5 * np.arctan2(2 * xz, xx - zz); R[f] = np.maximum(l, 0) * inn * fc; TX[f] = np.stack([-np.sin(th), np.cos(th)], -1)      # tangent of the valley (x, row)
    R = g1(R, 1.1, axis=0); val = lambda f, p: cv2.remap(R[f], np.float32(p[:, :1]), np.float32(p[:, 1:]), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)[:, 0]; hi, lo_ = .040, .012; free = np.ones((n, h, w), bool); out = []
    for it in range(60):
        k = int(np.argmax(np.where(free, R, 0))); f0, j, i = np.unravel_index(k, R.shape); pk = R[f0, j, i]
        if pk < hi: break
        P = [np.array((i, j), float)]
        for sgn in (1, -1):
            p = P[-1 if sgn > 0 else 0].copy(); t = TX[f0, j, i] * sgn
            for _ in range(26):
                p = p + t * .8; nr = np.array((-t[1], t[0])); c_ = p + nr * np.linspace(-1, 1, 9)[:, None]; v = val(f0, c_) * (1 - .15 * np.linspace(-1, 1, 9) ** 2); p = c_[int(np.argmax(v))]
                if v.max() < max(lo_, .28 * pk): break
                a, b = int(round(p[1])), int(round(p[0]))
                if not (0 <= a < h and 0 <= b < w) or not free[f0, a, b]: break
                q = TX[f0, a, b]; q = q if q @ t > 0 else -q
                if q @ t < .72: break
                t = q; P = P + [p.copy()] if sgn > 0 else [p.copy()] + P
        P = np.array(P); ln = np.linalg.norm(np.diff(P, axis=0), axis=1).sum() if len(P) > 1 else 0.; yy, xx = np.mgrid[0:h, 0:w]
        if ln < 4.5: free[max(0, f0 - 2):f0 + 3, max(0, j - 2):j + 3, max(0, i - 2):i + 3] = False; continue
        P = even(P, ln / (m - 1) * .999)[:m]; P = np.r_[P, np.repeat(P[-1:], m - len(P), 0)]; tr_ = {f0: (P, val(f0, P))}
        for rg in (range(f0 + 1, n), range(f0 - 1, -1, -1)):                # follow it: every point looks a little to both sides for the valley, neighbours agree on the way
            p = P.copy(); weak = 0
            for f in rg:
                t = unit(np.gradient(p, axis=0)); nr = np.c_[-t[:, 1], t[:, 0]]; o = np.linspace(-1.5, 1.5, 13); v = np.stack([val(f, p + nr * e) for e in o], 1) * (1 - .10 * o ** 2) + 1e-6; sft = (v ** 4 * o).sum(1) / (v ** 4).sum(1); sft = np.convolve(np.pad(sft, 2, 'edge'), (.1, .2, .4, .2, .1), 'valid'); p = p + nr * sft[:, None] * .8; p[1:-1] = .84 * p[1:-1] + .08 * (p[:-2] + p[2:]); g = val(f, p); weak = weak + 1 if np.sort(g)[-6:].mean() < lo_ * 1.4 else 0
                if weak > 3: break
                tr_[f] = (p.copy(), g)
        fs = sorted(tr_); fs = [f for f in range(min(fs), max(fs) + 1)]; A = np.array([tr_[f][0] for f in fs]); B = np.array([tr_[f][1] for f in fs])
        for f, p in zip(fs, A): z = np.zeros((h, w), np.uint8); cv2.polylines(z, [np.int32(np.round(p))], False, 1, 7); free[f] &= z == 0
        if len(fs) < 7: continue
        A, B = g1(A, 1.6, axis=0, mode='nearest'), g1(B, 2.2, axis=0, mode='nearest'); out.append((fs[0], A, B))
    K = len(out); U = np.zeros((K, n, m, 2), np.float32); V = np.zeros((K, n, m), np.float32)
    for k, (a, A, B) in enumerate(out): b = a + len(A); U[k, a:b] = np.stack([x0 + A[..., 0] * pitch, z1 - A[..., 1] * pitch], -1); U[k, :a], U[k, b:] = U[k, a], U[k, b - 1]; r = np.minimum(np.arange(len(A)) + (3 if a == 0 else 0), np.arange(len(A))[::-1] + (3 if b == n else 0)) / 4.; V[k, a:b] = ss((B - lo_) / (hi * 1.1 - lo_)) * ss(r)[:, None]
    sc = V.mean(2); rk = np.argsort(np.argsort(-sc, 0, kind='stable'), 0) if K else sc; keep = g1((rk < most).astype(np.float32), 2.4, axis=1, mode='nearest') if K else sc; V *= ss(keep * 1.4 - .2)[..., None]; e = np.linspace(0, 1, m); V *= np.minimum(1, np.minimum(e, 1 - e) * 5 + .25)[None, None]; good = np.flatnonzero(V.max((1, 2)) > .15) if K else []; verbose and print('folds', K, 'found,', len(good), 'kept; at once', round(float((V.max(2) > .15).sum(0).mean()), 1)); return U[good].astype(np.float16), (V[good] * 255).astype(np.uint8)
_K = {}
def take(name):
    if name not in _K: _K[name] = Take(name)
    return _K[name]
