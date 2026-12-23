"""BLEND INK: real 3D geometry (Blender) drawn by the pen.  Models come from blend_ink_make.py; this file turns them into marker lines, frame by frame, with hidden lines removed and dark paper faces.
    import blend_ink as B
    @shot(3, 9)
    def shop(c, t):
        c.cam((0, -2, 3), yaw=.3 * t, pitch=-.2)
        B.draw(c, [B.item('shop', pos=(0, 6, 0), rot=(0, 0, .4), p=ease(t / 1.5)), B.item('tree', at=many, p=..)], w=14)
HOW   camera transform -> small depth + face-id buffer (numba) -> feature edges (crease, border) in fixed chains + the smooth outline of round things, found new each frame -> visibility along each chain -> marker strokes with the engine's own wobble and taper -> one ink layer.
WHY IT DOES NOT FLICKER   chains are built once on the model, so a stroke is the same stroke in every frame. Lines never pop: they thin to nothing when their neighbours get too close (each line knows the distance to the nearest more important line beside it) or when only a stub of them is visible.
item(...)   name | pos, rot (x, y, z), scale | at = N places (N,3) or full matrices (N,3,4) for instances, with p, dim, scale also per instance | p 0..1 draws it on (parts=, chains follow an order) | parts = {name: 3x4 matrix or (dx,dy,dz) or None to hide} | explode k | t = second in its baked animation | col = one ink colour for all of it | pc = {part name: colour} | verts = your own (nv,3) points for this frame (folding, bending)
draw(...)   w line width | fog (near, far, floor) lines fade with distance | lamps [(pos, radius, colour, strength)] light on the paper faces (use lamp() to light room and paper together) | paper=False see-through | front parts go inside `with c.front():`"""
import math, os, zlib
import numpy as np, cv2
from numba import njit
import motion as M
RS = .25; NEAR = .5                                                         # depth buffer: px per frame px (fixed, so preview and final show the same lines); near plane
_L = {}
# ---------------------------------------------------------------- the model, once
def _chains(V, E, EF, EM, vp, lod, turn=math.radians(38)):
    """feature edges -> long strokes: at every corner the two edges that go on straightest are joined"""
    f = np.flatnonzero(EM > 0); inc = {}
    for e in f:
        for a in E[e]: inc.setdefault(int(a), []).append(int(e))
    nxt = {}; D = lambda e, a: (lambda d: d / (np.linalg.norm(d) + 1e-12))(V[E[e][1] if E[e][0] == a else E[e][0]] - V[a])
    for a, L in inc.items():
        if len(L) < 2: continue
        d = [D(e, a) for e in L]; c = sorted((float(d[i] @ d[j]), i, j) for i in range(len(L)) for j in range(i)); used = set()
        for v, i, j in c:
            if v > -math.cos(turn): break
            if i in used or j in used: continue
            used |= {i, j}; nxt[L[i], a] = L[j]; nxt[L[j], a] = L[i]
    seen = set(); C, S = [], []
    def walk(e, a):                                                         # from edge e leaving through vertex a
        o = []
        while (e, a) in nxt:
            e = nxt[e, a]
            if e in seen: break
            seen.add(e); a = int(E[e][1] if E[e][0] == a else E[e][0]); o.append((e, a))
        return o
    for e in f:
        e = int(e)
        if e in seen: continue
        seen.add(e); a, b = map(int, E[e]); fw = walk(e, b); bw = walk(e, a); vs = [v for _, v in bw[::-1]] + [a, b] + [v for _, v in fw]; es = [x for x, _ in bw[::-1]] + [e] + [x for x, _ in fw]
        p, q = V[vs[0]], V[vs[-1]]
        if vs[0] != vs[-1] and (q[0] - p[0]) * 1. - (q[2] - p[2]) * 1.2 + (q[1] - p[1]) * .1 < 0: vs, es = vs[::-1], es[::-1]          # written left to right, top to bottom
        C.append(vs); S.append(es)
    return C, S
def _beside(V, C, k_=14, far=1.6):
    """for every line: up to 14 lines that run beside it, with the closest pair of points on both. While drawing, a line gives way when a stronger one is too near on screen"""
    from scipy.spatial import cKDTree
    P, D, K, E, U = [], [], [], [], []; n_ = len(C); nb = np.full((n_, k_), -1, np.int32); ip = np.zeros((n_, k_, 4), np.int32); up = np.zeros((n_, k_, 2))
    for i, c in enumerate(C):
        c = np.asarray(c); p = V[c]; e = np.diff(p, axis=0); l = np.linalg.norm(e, axis=1) + 1e-12; L = np.r_[0, np.cumsum(l)]; n = int(min(40, max(3, L[-1] / .1))); u = (np.arange(n) + .5) / n * L[-1]; j = np.clip(np.searchsorted(L, u, 'right') - 1, 0, len(l) - 1); v = (u - L[j]) / l[j]; P.append(p[j] + e[j] * v[:, None]); D.append(e[j] / l[j, None]); K.append(np.full(n, i)); E.append(np.stack([c[j], c[j + 1]], 1)); U.append(v)
    if not C: return nb, ip, up
    P, D, K, E, U = map(np.concatenate, (P, D, K, E, U)); d, j = cKDTree(P).query(P, k=min(90, len(P)), distance_upper_bound=far); best = {}
    for k in range(1, d.shape[1]):
        a = np.flatnonzero(np.isfinite(d[:, k])); b = j[a, k]; o = P[b] - P[a]; perp = np.linalg.norm(o - (o * D[a]).sum(1, keepdims=True) * D[a], axis=1); ok = (K[a] != K[b]) & (np.abs((D[a] * D[b]).sum(1)) > .8) & (perp > .5 * d[a, k]) & (perp > 1e-3)
        for x, y, q in zip(a[ok], b[ok], perp[ok]):
            w = (int(K[x]), int(K[y]))
            if q < best.get(w, (1e9,))[0]: best[w] = (q, x, y)
    per = {}
    for (c, o), (q, x, y) in best.items(): per.setdefault(c, []).append((q, o, x, y))
    for c, L in per.items():
        for k, (q, o, x, y) in enumerate(sorted(L)[:k_]): nb[c, k] = o; ip[c, k] = (*E[x], *E[y]); up[c, k] = (U[x], U[y])
    return nb, ip, up
class Model:
    def __init__(s, name):
        f = f'{M.LF}/sims/bi_{name}.npz'; d = dict(np.load(f)); s.name = name; s.V, s.T, s.TP, s.PP, s.E, s.EF, s.vp = d['V'].astype(np.float64), d['T'].astype(np.int32), d['TP'].astype(np.int32), d['PP'].astype(np.int32), d['E'], d['EF'].astype(np.int32), d['vp'].astype(np.int32); b_ = [str(n).split('.')[0] for n in d['names']]; s.names = [b if b_.count(b) == 1 else str(n) for b, n in zip(b_, d['names'])]; s.np = len(s.names); s.piv = d['piv'].astype(np.float64); s.pcol, s.pk, s.pfill, s.pclosed = d['pcol'], d['pk'].astype(np.float64), d['pfill'], d['pclosed']; s.CN = d['CN'].astype(np.float64) / 127; s.MA = d.get('MA'); s.VA = d.get('VA'); s.cam = d.get('cam'); s.nf = len(s.PP); s.lo, s.hi = s.V.min(0), s.V.max(0)
        s.n = len(s.MA) if s.MA is not None else len(s.VA) if s.VA is not None else 1; s.len = (s.n - 1) / M.F
        c = f'{M.LF}/sims/bi_{name}.ink{int(os.path.getmtime(f))}_b.npz'
        if not os.path.exists(c):
            C, S = _chains(s.V, s.E, s.EF, d['EM'], s.vp, d['plod']); L = np.array([np.linalg.norm(np.diff(s.V[v], axis=0), axis=1).sum() for v in C]) if C else np.zeros(0); part = np.array([s.vp[v[0]] for v in C], np.int32) if C else np.zeros(0, np.int32); rank = np.empty(len(C), int); rank[np.argsort(-L, kind='stable')] = np.arange(len(C)); nb, ip, up = _beside(s.V, C)
            z = np.array([s.V[v][:, 2].mean() for v in C]) if C else L; o = np.argsort(np.argsort((z - s.lo[2]) / (s.hi[2] - s.lo[2] + 1e-6) + .35 * rank / max(1, len(C)), kind='stable')) / max(1, len(C) - 1) if C else L
            tmp = c + f'.{os.getpid()}.npz'; np.savez(tmp, C=np.concatenate(C).astype(np.int32) if C else np.zeros(0, np.int32), S=np.concatenate([np.r_[x, -1] for x in S]).astype(np.int32) if C else np.zeros(0, np.int32), P=np.r_[0, np.cumsum([len(v) for v in C])].astype(np.int32), part=part, L=L, nb=nb, ip=ip, up=up, o=o); os.replace(tmp, c)
        q = np.load(c); s.C, s.Cp, s.cpart, s.clen, s.cord, s.nb, s.ip, s.up = q['C'], q['P'], q['part'], q['L'].astype(np.float64), q['o'].astype(np.float64), q['nb'], q['ip'], q['up'].astype(np.float64); s.clod = d['plod'].astype(np.float64)[s.cpart]; s.Ca = np.where(q['S'][:, None] >= 0, s.EF[np.maximum(q['S'], 0)], -1).astype(np.int32) if len(s.C) else np.zeros((0, 2), np.int32)
        fn = np.zeros((s.nf, 3)); a = np.cross(s.V[s.T[:, 1]] - s.V[s.T[:, 0]], s.V[s.T[:, 2]] - s.V[s.T[:, 0]]); np.add.at(fn, s.TP, a); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; s.fn = fn; sm = ((s.CN * fn[s.TP][:, None]).sum(2) < .9995).any(1)
        # round surfaces: triangles that can carry a smooth outline, with their shared edges numbered
        t = np.flatnonzero(sm); key = np.sort(np.stack([s.T[t][:, [0, 1]], s.T[t][:, [1, 2]], s.T[t][:, [2, 0]]], 1), 2).reshape(-1, 2) if len(t) else np.zeros((0, 2), int); u, inv = np.unique(key, axis=0, return_inverse=True) if len(t) else (key, np.zeros(0, int)); s.ST, s.SE, s.ne = t.astype(np.int32), inv.reshape(-1, 3).astype(np.int32), len(u)
    def verts(s, t=0., verts=None):
        """points and per-part matrices at second t"""
        if verts is not None: return np.asarray(verts, float), None
        f = min(s.n - 1.001, max(0., t * M.F)) if s.n > 1 else 0.; a = int(f); u = f - a
        if s.VA is not None: return s.VA[a].astype(np.float64) * (1 - u) + s.VA[min(a + 1, s.n - 1)].astype(np.float64) * u, None
        if s.MA is None: return s.V, None
        X = s.MA[a] * (1 - u) + s.MA[min(a + 1, s.n - 1)] * u; R = X[:, :, :3]                    # blended turns are straightened out again
        if u > 1e-3:
            for i in np.flatnonzero(np.abs(s.MA[a] - s.MA[min(a + 1, s.n - 1)]).max((1, 2)) > 1e-5): k = np.linalg.norm(s.MA[a][i][:, :3], axis=0).mean(); U, _, W = np.linalg.svd(R[i]); X[i, :, :3] = U @ W * k
        return s.V, X.astype(np.float64)
def model(name):
    if name not in _L: _L[name] = Model(name)
    return _L[name]
# ---------------------------------------------------------------- the frame, numba
@njit(cache=True, fastmath=True)
def _xf(V, vp, PM, IM, A, b, O):
    n = len(V); X = np.empty((n, 3))
    for i in range(n):
        m = PM[vp[i]]; x, y, z = V[i]
        for k in range(3): X[i, k] = m[k, 0] * x + m[k, 1] * y + m[k, 2] * z + m[k, 3]
    for j in range(len(IM)):
        B = np.empty((3, 4)); m = IM[j]
        for r in range(3):
            for q in range(4): B[r, q] = A[r, 0] * m[0, q] + A[r, 1] * m[1, q] + A[r, 2] * m[2, q] + (b[r] if q == 3 else 0.)
        for i in range(n):
            x, y, z = X[i]
            for k in range(3): O[j * n + i, k] = B[k, 0] * x + B[k, 1] * y + B[k, 2] * z + B[k, 3]
@njit(cache=True, fastmath=True)
def _tri(ax, ay, az, bx, by, bz, cx, cy, cz, idn, zb, ib):
    h, w = zb.shape; ar = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if abs(ar) < 1e-9: return
    x0 = max(0, int(math.ceil(min(ax, bx, cx) - .5))); x1 = min(w - 1, int(math.floor(max(ax, bx, cx) - .5))); y0 = max(0, int(math.ceil(min(ay, by, cy) - .5))); y1 = min(h - 1, int(math.floor(max(ay, by, cy) - .5)))
    if x0 > x1 or y0 > y1: return
    q = 1 / ar; e0x, e0y = (by - cy) * q, (cx - bx) * q; e1x, e1y = (cy - ay) * q, (ax - cx) * q; dz = e0x * az + e1x * bz - (e0x + e1x) * cz
    for y in range(y0, y1 + 1):
        py = y + .5; a = e0x * (x0 + .5 - cx) + e0y * (py - cy); b = e1x * (x0 + .5 - cx) + e1y * (py - cy); z = a * az + b * bz + (1 - a - b) * cz
        for x in range(x0, x1 + 1):
            if a >= -1e-7 and b >= -1e-7 and a + b <= 1 + 1e-7 and z > zb[y, x]: zb[y, x] = z; ib[y, x] = idn
            a += e0x; b += e1x; z += dz
@njit(cache=True, fastmath=True)
def _raster(P, T, TP, nv, nf, ni, base, cx, cy, F, s, zb, ib, fc, show):
    """depth (1/z) and face id; fc = how squarely each face looks at the lens (negative = turned away)"""
    h, w = zb.shape; G = np.empty((4, 3))
    for j in range(ni):
        o = j * nv
        if not show[j]: continue
        for t in range(len(T)):
            f = TP[t]
            if fc[j * nf + f] == 9.: continue
            a, b, c = P[o + T[t, 0]], P[o + T[t, 1]], P[o + T[t, 2]]; n = (a[1] < NEAR) + (b[1] < NEAR) + (c[1] < NEAR)
            if n == 3: continue
            idn = base + j * nf + f
            if n == 0:
                ka, kb, kc = F * s / a[1], F * s / b[1], F * s / c[1]; ax, ay, bx, by, dx, dy = cx * s + a[0] * ka, cy * s - a[2] * ka, cx * s + b[0] * kb, cy * s - b[2] * kb, cx * s + c[0] * kc, cy * s - c[2] * kc
                if max(ax, bx, dx) < 0 or min(ax, bx, dx) > w or max(ay, by, dy) < 0 or min(ay, by, dy) > h: continue
                _tri(ax, ay, 1 / a[1], bx, by, 1 / b[1], dx, dy, 1 / c[1], idn, zb, ib); continue
            m = 0; tri = (a, b, c)
            for i in range(3):
                p, q = tri[i], tri[(i + 1) % 3]
                if p[1] >= NEAR: G[m] = p; m += 1
                if (p[1] >= NEAR) != (q[1] >= NEAR): u = (NEAR - p[1]) / (q[1] - p[1]); G[m] = p + (q - p) * u; m += 1
            for i in range(1, m - 1): k0, k1, k2 = F * s / G[0, 1], F * s / G[i, 1], F * s / G[i + 1, 1]; _tri(cx * s + G[0, 0] * k0, cy * s - G[0, 2] * k0, 1 / G[0, 1], cx * s + G[i, 0] * k1, cy * s - G[i, 2] * k1, 1 / G[i, 1], cx * s + G[i + 1, 0] * k2, cy * s - G[i + 1, 2] * k2, 1 / G[i + 1, 1], idn, zb, ib)
@njit(cache=True, fastmath=True)
def _face(P, T, TP, nv, nf, ni, N, fc):
    """camera-space normals; fc = cos of the angle to the sight line, + looks at us"""
    N[:] = 0; C = np.zeros((ni * nf, 3))
    for j in range(ni):
        for t in range(len(T)):
            a, b, c = P[j * nv + T[t, 0]], P[j * nv + T[t, 1]], P[j * nv + T[t, 2]]; f = j * nf + TP[t]; u0, u1, u2, v0, v1, v2 = b[0] - a[0], b[1] - a[1], b[2] - a[2], c[0] - a[0], c[1] - a[1], c[2] - a[2]; x, y, z = u1 * v2 - u2 * v1, u2 * v0 - u0 * v2, u0 * v1 - u1 * v0; N[f, 0] += x; N[f, 1] += y; N[f, 2] += z; C[f] = a
    for f in range(ni * nf):
        l = math.sqrt((N[f] ** 2).sum()) + 1e-12; N[f] /= l; d = math.sqrt((C[f] ** 2).sum()) + 1e-9; v = -(N[f] * C[f]).sum() / d; fc[f] = v if fc[f] != 9. else 9.
@njit(cache=True, fastmath=True)
def _emit(X, Y, Z, A, B, n, F, w, wm, way, p, seed, v, fr, ci, zb, ib, s, W_, H_, tol, wmin, wmax, close, smooth, cap, cc, nc):
    """one long stroke through screen points -> its visible runs as tapered, wobbling capsules. returns the new capsule count. fr = fade of this stroke, written per capsule"""
    L = np.empty(n); L[0] = 0.; x0 = y0 = 1e9; x1 = y1 = -1e9
    for i in range(n):
        if i: L[i] = L[i - 1] + math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1])
        x0, x1, y0, y1 = min(x0, X[i]), max(x1, X[i]), min(y0, Y[i]), max(y1, Y[i])
    T = L[n - 1]
    if T < 3 or x1 < -60 or x0 > W_ + 60 or y1 < -60 or y0 > H_ + 60 or p <= 0: return nc
    st = 5. if T > 40 else max(1.5, T / 6); m = int(min(1400, max(3, T * min(1., p) / st + 1))); xs, ys, ws, us, vis = np.empty(m), np.empty(m), np.empty(m), np.empty(m), np.empty(m, np.bool_); h, wd = zb.shape; i = 0; T1 = T * min(1., p); fade = 1.
    for j in range(m):
        u = T1 * j / (m - 1)
        while i < n - 2 and L[i + 1] < u: i += 1
        d = L[i + 1] - L[i]; e = (u - L[i]) / d if d > 1e-9 else 0.; x = X[i] + (X[i + 1] - X[i]) * e; y = Y[i] + (Y[i + 1] - Y[i]) * e; zi = Z[i] + (Z[i + 1] - Z[i]) * e; xs[j], ys[j], us[j] = x, y, u; k = F / 200. * zi; ws[j] = k; z = 1 / zi; q = z - tol * (1 + z * .06); lim = 1 / q if q > 1e-3 else 1e9; ok = False; a, b = A[i], B[i]; px, py = int(math.floor(x * s)), int(math.floor(y * s)); any_ = False; r = 2 if smooth else 1
        for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):
            gx, gy = px + dx, py + dy
            if gx < 0 or gy < 0 or gx >= wd or gy >= h: continue
            any_ = True
            if zb[gy, gx] <= lim or (ib[gy, gx] >= 0 and (ib[gy, gx] == a or ib[gy, gx] == b)): ok = True; break
        vis[j] = ok and any_
    sz = 0.
    for j in range(m): sz += ws[j]
    k = sz / m; full = w * wm * min(max(k, .0), wmax); lw = max(full, wmin); fd = min(1., full / wmin) ** .4 if full < wmin < 6 else 1.; f = 1. if close else (T * 1.1 / lw - 1.) / 1.7                          # a stub no longer than the pen is wide is not a line
    if f <= .02 or way <= .02: return nc
    f = (1. if f >= 1 else f * f * (3 - 2 * f)) * way
    ph = seed * 2.399 + v * .7; mm = min(1., lw / 9, T / 150); j = 0; ext = lw * .4 if not close else 0.
    # tiny holes in the line are closed, tiny crumbs of line thin away
    gapmin = 16.; c = 0; jl = -1
    for j in range(m):
        if vis[j]:
            if jl >= 0 and j - jl > 1 and us[j] - us[jl] < gapmin: vis[jl:j] = True
            jl = j
    j = 0
    while j < m:
        if not vis[j]: j += 1; continue
        a = j
        while j + 1 < m and vis[j + 1]: j += 1
        b = j; j += 1; run = us[b] - us[a]
        if run < 4: continue
        q = 1. if (a == 0 and b == m - 1) or run > 60 else (run / 60) ** 1.3; first = a == 0 and not close; last = b == m - 1 and not close; step = max(1, int(round(12. / (st if T > 40 else 12.)))) if run > 40 else 1; px = py = pr = 0.; fst = True; jj = a
        while True:
            u = us[jj]; x, y = xs[jj], ys[jj]; ww = max(ws[jj] * w * wm, wmin) if ws[jj] < wmax else max(wmax * w * wm, wmin); ww = ww * f * q * (1 + .13 * math.sin(u / 66 + ph))
            if first: ww *= 1 - .3 * math.exp(-(u - us[a]) / 18)
            if last: ww *= 1 - .3 * math.exp(-(us[b] - u) / 28)
            x += mm * (2.2 * math.sin(u / 44 + ph) + .9 * math.sin(ph * 5)); y += mm * (2.2 * math.cos(u / 56 + ph * 2) + .9 * math.cos(ph * 7))
            if fst and first and b > a: d = math.hypot(xs[a + 1] - xs[a], ys[a + 1] - ys[a]) + 1e-6; x -= (xs[a + 1] - xs[a]) / d * ext; y -= (ys[a + 1] - ys[a]) / d * ext
            if jj == b and last and p >= 1 and b > a: d = math.hypot(xs[b] - xs[b - 1], ys[b] - ys[b - 1]) + 1e-6; x += (xs[b] - xs[b - 1]) / d * ext; y += (ys[b] - ys[b - 1]) / d * ext
            if not fst:
                if nc >= len(cap): return nc
                cap[nc, 0], cap[nc, 1], cap[nc, 2], cap[nc, 3], cap[nc, 4], cap[nc, 5], cap[nc, 6], cap[nc, 7] = px, py, pr, x, y, ww / 2, fr * fd, seed; cc[nc] = ci; nc += 1
            px, py, pr, fst = x, y, ww / 2, False
            if jj == b: break
            jj = min(b, jj + step)
    return nc

sst = njit(cache=True)(lambda x: 0. if x <= 0 else 1. if x >= 1 else x * x * (3 - 2 * x))
@njit(cache=True, fastmath=True)
def _chain_strokes(P, nv, nf, ni, base, C, Cp, Ca, cpart, clen, clod, nb, ip, up, cprog, wmul, hide, closed, fc, ccol, idim, iseed, F, cx, cy, w, v, fog, zb, ib, s, W_, H_, tol, wmin, wmax, cull, cap, cc, nc):
    nch = len(Cp) - 1; big = 0; hh, ww_ = zb.shape
    for c in range(nch): big = max(big, Cp[c + 1] - Cp[c])
    X, Y, Z = np.empty(big * 2 + 4), np.empty(big * 2 + 4), np.empty(big * 2 + 4); A, B = np.empty(big * 2 + 4, np.int32), np.empty(big * 2 + 4, np.int32); score, way, dep = np.empty(nch), np.empty(nch), np.empty(nch)
    for j in range(ni):
        if idim[j] <= .01: continue
        o = j * nv
        # first look: how much of each line can be seen, and is it an outer edge (the profile of the thing wins over lines inside it)
        for c in range(nch):
            pt = cpart[c]; pr = cprog[j, c] if cprog.shape[0] > 1 else cprog[0, c]; score[c] = 0.; way[c] = 1.; dep[c] = 1.
            if pr <= 0 or hide[pt]: continue
            a0 = Cp[c]; m = Cp[c + 1] - a0; seen = 0.; tot = 0.; prof = 0.; zz = 0.; run = best = 0.; n = 0; sub = 16 if m == 2 else 3 if m < 6 else 1; sk = max(1, m // 16)
            for i in range(0, m - 1, sk):
                p, q = P[o + C[a0 + i]], P[o + C[a0 + i + 1]]; e0, e1 = Ca[a0 + i, 0], Ca[a0 + i, 1]; f0 = fc[j * nf + e0] if e0 >= 0 else -1.; f1 = fc[j * nf + e1] if e1 >= 0 else -1.; dead = cull and closed[pt] and f0 <= 0 and f1 <= 0; pf = min(1., max(0., .5 - 5 * min(f0, f1))); A_ = base + j * nf + e0 if e0 >= 0 else -9; B_ = base + j * nf + e1 if e1 >= 0 else -9
                for r in range(sub):
                    u = (r + .5) / sub; y = p[1] + (q[1] - p[1]) * u; tot += 1
                    if y < NEAR: continue
                    zz += y; n += 1
                    if dead: continue
                    k = F * s / y; gx, gy = int(math.floor(cx * s + (p[0] + (q[0] - p[0]) * u) * k)), int(math.floor(cy * s - (p[2] + (q[2] - p[2]) * u) * k)); z = y - tol * (1 + y * .06); lim = 1 / z if z > 1e-3 else 1e9
                    ok = False; jump = 0.
                    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                        x_, y_ = gx + dx, gy + dy
                        if 0 <= x_ < ww_ and 0 <= y_ < hh:
                            zq = zb[y_, x_]; ok = ok or zq <= lim or (ib[y_, x_] >= 0 and (ib[y_, x_] == A_ or ib[y_, x_] == B_)); jump = max(jump, (1 / zq if zq > 1e-6 else 1e6) - y)
                    run = run + 1 if ok else 0.; best = max(best, run)      # a line that only shows as dashes is weak: its solid neighbour takes over
                    if ok: seen += 1; prof += pf * (.1 + .9 * sst((jump - .15) / .5))
            if n: dep[c] = zz / n
            if seen > 0: score[c] = clen[c] * best / tot * (1 + 3 * prof / seen) * wmul[c] ** 2 / (1 + clod[c]) * (1 + .55 * ((c * .6180339) % 1.))
        # strongest first; a line thins out when a stronger one runs too close beside it on screen
        for c in np.argsort(-score):
            if score[c] <= 0: break
            lw = max(w * wmul[c] * min(F / 200. / dep[c], wmax), wmin); f = 1.
            for k in range(nb.shape[1]):
                nn = nb[c, k]
                if nn < 0: break
                if score[nn] <= 0: continue
                r = sst((score[nn] / score[c] - .85) / .35) * way[nn]
                if r <= 0: continue
                a, b, a_, b_ = P[o + ip[c, k, 0]], P[o + ip[c, k, 1]], P[o + ip[c, k, 2]], P[o + ip[c, k, 3]]; u, u_ = up[c, k, 0], up[c, k, 1]; ya, yb = a[1] + (b[1] - a[1]) * u, a_[1] + (b_[1] - a_[1]) * u_
                if ya < NEAR or yb < NEAR or a[1] < NEAR or b[1] < NEAR: continue
                x0, z0, x1, z1 = (a[0] + (b[0] - a[0]) * u) * F / ya, (a[2] + (b[2] - a[2]) * u) * F / ya, (a_[0] + (b_[0] - a_[0]) * u_) * F / yb, (a_[2] + (b_[2] - a_[2]) * u_) * F / yb; dx, dz = b[0] * F / b[1] - a[0] * F / a[1], b[2] * F / b[1] - a[2] * F / a[1]; l = math.hypot(dx, dz) + 1e-6; g = abs((x1 - x0) * dz - (z1 - z0) * dx) / l / (1 + clod[c]); f *= 1 - r * (1 - sst((g / lw - 1.7) / 1.6))
            way[c] = f
        for c in range(nch):
            if score[c] <= 0 or way[c] <= .02: continue
            pr = cprog[j, c] if cprog.shape[0] > 1 else cprog[0, c]; pt = cpart[c]; d = dep[c]; fo = (1. if d < fog[0] else max(fog[2], 1 - (d - fog[0]) / (fog[1] - fog[0]))) * idim[j]; n = 0; a0 = Cp[c]; m = Cp[c + 1] - a0; loop = C[a0] == C[a0 + m - 1]; sd = iseed[j] + c * 1.37; cut = False
            for i in range(m):                                              # walk the chain, clip at the near plane, drop edges that only join faces turned away
                dead = i == m - 1
                if not dead:
                    p, q = P[o + C[a0 + i]], P[o + C[a0 + i + 1]]; e0, e1 = Ca[a0 + i, 0], Ca[a0 + i, 1]; f0 = fc[j * nf + e0] if e0 >= 0 else -2.; f1 = fc[j * nf + e1] if e1 >= 0 else -2.; dead = (p[1] < NEAR and q[1] < NEAR) or (cull and closed[pt] and f0 <= 0 and f1 <= 0 and e0 >= 0 and e1 >= 0)
                if dead:
                    if n >= 2: nc = _emit(X, Y, Z, A, B, n, F, w, wmul[c], way[c], pr, sd, v, fo, ccol[c], zb, ib, s, W_, H_, tol, wmin, wmax, loop and n == m, False, cap, cc, nc)
                    n = 0; cut = i < m - 1; continue
                A_ = base + j * nf + e0 if e0 >= 0 else -9; B_ = base + j * nf + e1 if e1 >= 0 else -9
                if n == 0:
                    if p[1] < NEAR: u = (NEAR - p[1]) / (q[1] - p[1]); k = F / NEAR; X[0], Y[0], Z[0] = cx + (p[0] + (q[0] - p[0]) * u) * k, cy - (p[2] + (q[2] - p[2]) * u) * k, 1 / NEAR
                    else: k = F / p[1]; X[0], Y[0], Z[0] = cx + p[0] * k, cy - p[2] * k, 1 / p[1]
                    n = 1
                A[n - 1], B[n - 1] = A_, B_
                if q[1] < NEAR:
                    u = (NEAR - p[1]) / (q[1] - p[1]); k = F / NEAR; X[n], Y[n], Z[n] = cx + (p[0] + (q[0] - p[0]) * u) * k, cy - (p[2] + (q[2] - p[2]) * u) * k, 1 / NEAR; A[n], B[n] = A_, B_; nc = _emit(X, Y, Z, A, B, n + 1, F, w, wmul[c], way[c], pr, sd, v, fo, ccol[c], zb, ib, s, W_, H_, tol, wmin, wmax, False, False, cap, cc, nc); n = 0
                else: k = F / q[1]; X[n], Y[n], Z[n] = cx + q[0] * k, cy - q[2] * k, 1 / q[1]; A[n], B[n] = A_, B_; n += 1
    return nc
@njit(cache=True, fastmath=True)
def _outline_strokes(P, N3, nv, nf, ni, base, T, TP, ST, SE, ne, PP, pprog, wpart, hide, pcol, idim, iseed, F, cx, cy, w, v, fog, zb, ib, s, W_, H_, tol, wmin, wmax, cap, cc, nc):
    """the outline of round things: where the surface turns away from the eye, interpolated inside the triangles so it glides instead of jumping from edge to edge, then linked into long strokes"""
    nt = len(ST); X, Y, Z = np.empty(nt + 4), np.empty(nt + 4), np.empty(nt + 4); A, B = np.empty(nt + 4, np.int32), np.empty(nt + 4, np.int32); ex, ey, ez = np.empty(ne), np.empty(ne), np.empty(ne); e2t = np.empty((ne, 2), np.int32); t2e = np.empty((nt, 2), np.int32); used = np.empty(nt, np.bool_); O = np.empty(nt * 2 + 4, np.int32)
    for j in range(ni):
        if idim[j] <= .01: continue
        e2t[:] = -1; t2e[:] = -1; used[:] = True
        for t in range(nt):
            f = ST[t]
            if hide[PP[TP[f]]]: continue
            g = (0., 0., 0.); a, b, c = P[j * nv + T[f, 0]], P[j * nv + T[f, 1]], P[j * nv + T[f, 2]]
            if a[1] < NEAR or b[1] < NEAR or c[1] < NEAR: continue
            na, nb, nc_ = N3[j * nt + t, 0], N3[j * nt + t, 1], N3[j * nt + t, 2]; g0, g1, g2 = (a * na).sum(), (b * nb).sum(), (c * nc_).sum(); k = 0
            for i in range(3):
                p, q, u0, u1 = (a, b, g0, g1) if i == 0 else (b, c, g1, g2) if i == 1 else (c, a, g2, g0)
                if (u0 > 0) != (u1 > 0) and k < 2:
                    e = SE[t, i]; u = u0 / (u0 - u1); x, y, z = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u; ex[e], ey[e], ez[e] = cx + x * F / y, cy - z * F / y, 1 / y; t2e[t, k] = e; k += 1
                    if e2t[e, 0] < 0: e2t[e, 0] = t
                    elif e2t[e, 1] < 0: e2t[e, 1] = t
            if k == 2: used[t] = False
            else: t2e[t] = -1
        for ps in range(2):                                                 # open ends first, then closed loops
            for t in range(nt):
                if used[t]: continue
                if ps == 0:
                    s0 = -1
                    for k in range(2):
                        e = t2e[t, k]; o = e2t[e, 0] if e2t[e, 0] != t else e2t[e, 1]
                        if o < 0 or t2e[o, 0] < 0: s0 = k
                    if s0 < 0: continue
                    st, sk = t, s0
                else:                                                       # a loop always starts at its own top left, so the hand never jumps
                    cur, k = t, 0; best = 1e18; st, sk = t, 0
                    for _ in range(nt):
                        e = t2e[cur, k]; q = ey[e] * 1.3 + ex[e] * .4
                        if q < best: best = q; st, sk = cur, k
                        e = t2e[cur, 1 - k]; o = e2t[e, 0] if e2t[e, 0] != cur else e2t[e, 1]
                        if o < 0 or o == t: break
                        k = 0 if t2e[o, 0] == e else 1; cur = o
                n = 0; cur, k = st, sk; loop = ps == 1; part = PP[TP[ST[t]]]; gz = 0.
                while True:
                    e = t2e[cur, k]; X[n], Y[n], Z[n] = ex[e], ey[e], ez[e]; A[n] = B[n] = base + j * nf + TP[ST[cur]]; gz += ez[e]; n += 1; used[cur] = True; e = t2e[cur, 1 - k]; o = e2t[e, 0] if e2t[e, 0] != cur else e2t[e, 1]
                    if o < 0 or used[o] or n >= nt: X[n], Y[n], Z[n] = ex[e], ey[e], ez[e]; A[n] = B[n] = A[n - 1]; gz += ez[e]; n += 1; break
                    k = 0 if t2e[o, 0] == e else 1; cur = o
                T_ = 0.
                for i in range(1, n): T_ += math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1])
                if T_ < 14: continue
                m = 0; lx = ly = 1e9                                        # skip points closer than 3 px, then round the corners off once: outlines on a mesh zigzag a little
                for i in range(n):
                    if i == n - 1 or math.hypot(X[i] - lx, Y[i] - ly) > 3.: X[m], Y[m], Z[m], A[m], B[m] = X[i], Y[i], Z[i], A[i], B[i]; lx, ly = X[i], Y[i]; m += 1
                n = m
                for _ in range(2):
                    x_, y_ = X[0], Y[0]
                    for i in range(1, n - 1): a_, b_ = X[i], Y[i]; X[i] = .25 * x_ + .5 * a_ + .25 * X[i + 1]; Y[i] = .25 * y_ + .5 * b_ + .25 * Y[i + 1]; x_, y_ = a_, b_
                d = n / gz if gz > 0 else 1.; d = max(d, .01); fo = 1. if d < fog[0] else max(fog[2], 1 - (d - fog[0]) / (fog[1] - fog[0])); pr = pprog[j, part] if pprog.shape[0] > 1 else pprog[0, part]; nc = _emit(X, Y, Z, A, B, n, F, w, wpart[part], 1., pr, iseed[j] + part * 3.1 + .5, v, fo * idim[j], pcol[part], zb, ib, s, W_, H_, tol, wmin, wmax, loop, True, cap, cc, nc)
    return nc
@njit(cache=True, fastmath=True)
def _turn(CN, vpT, PM, IM, A, O):
    """corner normals into camera space"""
    nt = len(CN)
    for j in range(len(IM)):
        last = -1; G = np.ascontiguousarray(A) @ np.ascontiguousarray(IM[j, :, :3]); R = G
        for t in range(nt):
            if vpT[t] != last: last = vpT[t]; R = np.ascontiguousarray(G) @ np.ascontiguousarray(PM[last, :, :3])
            for k in range(3):
                n = CN[t, k]; x = R[0, 0] * n[0] + R[0, 1] * n[1] + R[0, 2] * n[2]; y = R[1, 0] * n[0] + R[1, 1] * n[1] + R[1, 2] * n[2]; z = R[2, 0] * n[0] + R[2, 1] * n[1] + R[2, 2] * n[2]; O[j * nt + t, k, 0] = x; O[j * nt + t, k, 1] = y; O[j * nt + t, k, 2] = z
@njit(cache=True, fastmath=True)
def _vnormals(V, T, vpar, CN, ST):
    N = np.zeros_like(V)
    for t in range(len(T)):
        a, b, c = V[T[t, 0]], V[T[t, 1]], V[T[t, 2]]; n = np.cross(b - a, c - a)
        for i in range(3): N[T[t, i]] += n
    O = np.empty((len(ST), 3, 3))
    for i in range(len(ST)):
        for k in range(3): n = N[T[ST[i], k]]; O[i, k] = n / (math.sqrt((n * n).sum()) + 1e-12)
    return O
@njit(cache=True, fastmath=True)
def _ink(im, cap, cc, nc, tab, bg, K):
    """all strokes into one layer (an ink pixel belongs to the stroke that covers it most), then onto the picture"""
    h, w = im.shape[:2]; A = np.zeros((h, w), np.float32); C = np.zeros((h, w), np.int32); y_0, y_1 = h, 0
    for i in range(nc):
        x0, y0, r0, x1, y1, r1 = cap[i, 0] * K - .5, cap[i, 1] * K - .5, cap[i, 2] * K, cap[i, 3] * K - .5, cap[i, 4] * K - .5, cap[i, 5] * K; r = max(r0, r1) + 1; u0, u1, v0, v1 = max(0, int(min(x0, x1) - r)), min(w - 1, int(max(x0, x1) + r) + 1), max(0, int(min(y0, y1) - r)), min(h - 1, int(max(y0, y1) + r) + 1); dx, dy = x1 - x0, y1 - y0; q = dx * dx + dy * dy; q = 1 / q if q > 1e-9 else 0.; y_0, y_1 = min(y_0, v0), max(y_1, v1)
        for y in range(v0, v1 + 1):
            for x in range(u0, u1 + 1):
                e = ((x - x0) * dx + (y - y0) * dy) * q; e = 0. if e < 0 else 1. if e > 1 else e; ax, ay = x - x0 - dx * e, y - y0 - dy * e; rr = r0 + (r1 - r0) * e; a = rr - math.sqrt(ax * ax + ay * ay) + .5
                if a > 0:
                    if rr < .5: a *= rr * 2
                    a = 1. if a > 1 else a; a *= 1.
                    if a > A[y, x]: A[y, x] = a; C[y, x] = i
    for y in range(y_0, y_1 + 1):
        for x in range(w):
            a = A[y, x]
            if a > 0:
                i = C[y, x]; f = cap[i, 6]; c = tab[cc[i]]
                for k in range(3): v = c[k] * f + bg[k] * (1 - f); im[y, x, k] = np.uint8(im[y, x, k] * (1 - a) + v * a + .5)
@njit(cache=True, fastmath=True)
def _paper(im, ib, zb, N, pa, base, lampP, lampC, K, s, F, W_, H_):
    """dark paper on every visible face, a little lighter where it faces up and left, plus the light of the lamps"""
    h, w = im.shape[:2]; rh, rw = ib.shape; q = s / K
    for y in range(h):
        ry = min(rh - 1, int((y + .5) * q))
        for x in range(w):
            rx = min(rw - 1, int((x + .5) * q)); i = ib[ry, rx]
            if i < 0: continue
            a = pa[i, 3]
            if a <= 0: continue
            n0, n1, n2 = N[i]; z = 1 / zb[ry, rx]; X = ((x + .5) / K - W_ / 2) / F * z; Z = (H_ / 2 - (y + .5) / K) / F * z
            if n0 * X + n1 * z + n2 * Z > 0: n0, n1, n2 = -n0, -n1, -n2     # we look at the inside of a shell
            e = .82 + .3 * n2 - .1 * n0; b, g, r = pa[i, 0] * e, pa[i, 1] * e, pa[i, 2] * e
            for l in range(len(lampP)):
                dx, dy, dz = lampP[l, 0] - X, lampP[l, 1] - z, lampP[l, 2] - Z; d2 = dx * dx + dy * dy + dz * dz; c = (n0 * dx + n1 * dy + n2 * dz) / math.sqrt(d2 + 1e-4); c = (.12 + .88 * c if c > 0 else .12 * (1 + c)) * lampC[l, 3] / (1 + d2 / (lampP[l, 3] * lampP[l, 3])) ** 1.3; b += lampC[l, 0] * c; g += lampC[l, 1] * c; r += lampC[l, 2] * c
            v = (b, g, r)
            for k in range(3): im[y, x, k] = np.uint8(min(255., im[y, x, k] * (1 - a) + v[k] * a + .5))
@njit(cache=True, fastmath=True)
def _marks(P, r, a, wd, ci, F, cx, cy, zb, s, W_, H_, tol, cap, cc, nc):
    """far things: a small plus each, hidden when something stands in front"""
    h, w = zb.shape
    for i in range(len(P)):
        y = P[i, 1]
        if y < NEAR or a[i] < .02: continue
        k = F / y; X, Y = cx + P[i, 0] * k, cy - P[i, 2] * k
        if X < -20 or X > W_ + 20 or Y < -20 or Y > H_ + 20: continue
        gx, gy = int(X * s), int(Y * s)
        if 0 <= gx < w and 0 <= gy < h and zb[gy, gx] > 1 / max(.1, y - tol * (1 + y * .06) - .5): continue
        q = r[i] * k; t = max(wd * k / 200, 4.2); f = a[i]
        if nc + 2 > len(cap): return nc
        for v in range(2): dx, dy = (q, 0.) if v == 0 else (0., q); cap[nc, 0], cap[nc, 1], cap[nc, 2], cap[nc, 3], cap[nc, 4], cap[nc, 5], cap[nc, 6], cap[nc, 7] = X - dx, Y - dy, t / 2, X + dx, Y + dy, t / 2, f, -1.; cc[nc] = ci; nc += 1
    return nc
# ---------------------------------------------------------------- API
def rot3(x=0., y=0., z=0.):
    """turn about the room axes, z first (Blender's order)"""; a, b, c, d, e, f = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z); return np.array([[e, -f, 0], [f, e, 0], [0, 0, 1]]) @ np.array([[c, 0, d], [0, 1, 0], [-d, 0, c]]) @ np.array([[1, 0, 0], [0, a, -b], [0, b, a]])
def mat(pos=(0, 0, 0), rot=(0, 0, 0), scale=1., piv=(0, 0, 0)):
    """3x4: turn and scale about piv, then move"""; R = (np.asarray(rot, float) if np.ndim(rot) == 2 else rot3(*rot)) * (np.asarray(scale, float) if np.ndim(scale) else scale); piv = np.asarray(piv, float); return np.c_[R, np.asarray(pos, float) + piv - R @ piv]
def places(P, yaw=0., scale=1.):
    """N instances standing at P, each turned by yaw and scaled -> (N,3,4)"""; P = np.asarray(P, float); n = len(P); y = np.broadcast_to(yaw, n); s = np.broadcast_to(scale, n); O = np.zeros((n, 3, 4)); O[:, 0, 0] = O[:, 1, 1] = np.cos(y) * s; O[:, 1, 0] = np.sin(y) * s; O[:, 0, 1] = -O[:, 1, 0]; O[:, 2, 2] = s; O[:, :, 3] = P; return O
def item(name, pos=(0, 0, 0), rot=(0, 0, 0), scale=1., at=None, p=1., parts=None, pp=None, explode=0., t=0., col=None, pc=None, dim=1., verts=None, paper=None, w=1., seed=None, order=None, hide=(), wave=.55, tint=0.):
    return dict(name=name, M=mat(pos, rot, scale)[None] if at is None else at if np.ndim(at) == 3 else places(at, 0., scale), p=p, parts=parts or {}, pp=pp or {}, explode=explode, t=t, col=col, pc=pc or {}, dim=dim, verts=verts, paper=paper, w=w, seed=seed, order=order, hide=hide, wave=wave, tint=tint)
def lamp(c, pos, r=3., col=M.GRN, a=.35, room=True): """light for the real room and for the drawn paper at once: put the result in draw(lamps=[...])"""; room and c.glow(pos, r, col, a); return (pos, r, col, a)
_MEM = {}
def _pal(cols): return np.array(cols, np.float64)
def solve(c, items, w=14., fog=(1e3, 2e3, 1.), wmin=3.6, wmax=2.2, tol=.03, cull=True):
    """geometry -> buffers + capsules for this camera. Everything that does not depend on the picture size, so it is kept for the next pass of the same frame"""
    A = np.ascontiguousarray(c.cr @ c.oR); b = c.cr @ (c.oP - c.oR @ c.oP - c.cp); F = M.Z * M.D * c.cf; cx, cy = M.W / 2 + c.pp[0], M.H / 2 + c.pp[1]; h, wd = int(round(M.H * RS)), int(round(M.W * RS)); zb = np.zeros((h, wd), np.float64); ib = np.full((h, wd), -1, np.int32); base = 0; J = []; mk = [i for i in items if 'marks' in i]
    for it in items:
        if 'marks' in it: continue
        m = model(it['name']); V, PM = m.verts(it['t'], it['verts']); PM = np.tile(np.eye(3, 4), (m.np, 1, 1)) if PM is None else PM.copy(); IM = np.ascontiguousarray(it['M'], np.float64); ni = len(IM); hide = np.zeros(m.np, np.bool_)
        if it['explode']: mid = np.array([m.V[m.vp == i].mean(0) for i in range(m.np)]) if not hasattr(m, 'mid') else m.mid; m.mid = mid; PM[:, :, 3] += (mid - mid.mean(0)) * it['explode']
        for i, n in enumerate(m.names):
            k = next((it['parts'][q] for q in (n, n.split('.')[0], n.rstrip('0123456789')) if q in it['parts']), 0) if it['parts'] else 0
            if k is None or n in it['hide'] or n.split('.')[0] in it['hide']: hide[i] = True
            elif not (np.ndim(k) == 0 and np.isscalar(k)):
                k = np.asarray(k, float)
                if k.ndim == 1: PM[i, :, 3] += k
                else: X = np.vstack([PM[i], [0, 0, 0, 1]]); PM[i] = (np.vstack([k, [0, 0, 0, 1]]) @ X)[:3]
        P = np.empty((ni * len(V), 3)); _xf(V, m.vp, PM, IM, A, b, P); N = np.empty((ni * m.nf, 3)); fc = np.zeros(ni * m.nf); hf = hide[m.PP]
        if hf.any(): fc.reshape(ni, m.nf)[:, hf] = 9.
        dim = np.broadcast_to(np.asarray(it['dim'], float), ni).copy(); pi = np.broadcast_to(np.asarray(it['p'], float), ni); dim[pi <= 0] = 0; _face(P, m.T, m.TP, len(V), m.nf, ni, N, fc); _raster(P, m.T, m.TP, len(V), m.nf, ni, base, cx, cy, F, RS, zb, ib, fc, dim > .01); J.append((it, m, V, PM, IM, ni, hide, P, N, fc, dim, pi, base)); base += ni * m.nf
    cap = np.empty((120000, 8), np.float64); cc = np.empty(120000, np.int32); nc = 0; tab = []; NN = np.concatenate([j[8] for j in J] or [np.zeros((1, 3))]); pa = np.zeros((base, 4)); W_, H_ = float(M.W), float(M.H); fog = np.array(fog, float)
    for m in mk: nc = _marks(m['marks'] @ A.T + b, m['r'], m['a'], m['w'], len(tab), F, cx, cy, zb, RS, W_, H_, tol, cap, cc, nc); tab.append(m['col'])
    for it, m, V, PM, IM, ni, hide, P, N, fc, dim, pi, ba in J:
        c0 = len(tab); cols = [M.WH, M.GRN, M.RED, M.WH]; own = []
        for i, n in enumerate(m.names): q = it['pc'].get(n, it['pc'].get(n.split('.')[0], it['pc'].get(n.rstrip('0123456789')))); own.append(q if q is not None else it['col'] if it['col'] is not None else cols[m.pcol[i]])
        tab += own; pcol = c0 + np.arange(m.np, dtype=np.int32); ppr = np.array([it['pp'].get(n, it['pp'].get(n.split('.')[0], it['pp'].get(n.rstrip('0123456789'), 1.))) for n in m.names], float); S = it['wave']; nch = len(m.cpart); o = m.cord if it['order'] is None else np.asarray(it['order'](m), float); q = (pi[:, None] * (1 + S) - o[None] * S * (1 if nch > 1 else 0)) if nch else np.zeros((ni, 0)); cp = np.clip(q, 0, 1)
        if nch: k = ppr[m.cpart]; cp = np.minimum(cp, np.clip(k * (1 + S) - o * S, 0, 1)[None]) if (k < 1).any() else cp; cp = 1 - (1 - cp) ** 2
        cp = cp[:1] if ni == 1 or (pi == pi[0]).all() else cp; pp = np.minimum(pi[:, None], ppr[None]) if ni == 1 or not (pi == pi[0]).all() else np.minimum(pi[:1, None], ppr[None]); sd = it['seed']; sd = zlib.crc32(it['name'].encode()) % 97 if sd is None else sd; iseed = np.asarray(sd, float).copy() if np.ndim(sd) else sd + np.arange(ni) * 7.3; lw = w * it['w']; pk = m.pk * 1.
        if nch: nc = _chain_strokes(P, len(V), m.nf, ni, ba, m.C, m.Cp, m.Ca, m.cpart, m.clen, m.clod, m.nb, m.ip, m.up, cp, pk[m.cpart], hide, m.pclosed, fc, pcol[m.cpart], dim, iseed, F, cx, cy, lw, c.v, fog, zb, ib, RS, W_, H_, tol, wmin, wmax, cull, cap, cc, nc)
        if len(m.ST):
            CN = m.CN[m.ST] if (m.VA is None and it['verts'] is None) else _vnormals(V, m.T, m.vp, m.CN, m.ST); O = np.empty((ni * len(m.ST), 3, 3)); _turn(np.ascontiguousarray(CN), m.vp[m.T[m.ST, 0]], PM, IM, A, O); nc = _outline_strokes(P, O, len(V), m.nf, ni, ba, m.T, m.TP, m.ST, m.SE, m.ne, m.PP, pp, pk * 1.05, hide, pcol, dim, iseed, F, cx, cy, lw, c.v, fog, zb, ib, RS, W_, H_, tol * 1.8, wmin, wmax, cap, cc, nc)
        fi = m.pfill[m.PP] > 0; bk = np.array([M.CARD, M.GRN, M.RED, M.CARD], float); base_c = np.array(M.CARD if it['paper'] is None or it['paper'] is False else it['paper'], float); L = np.tile(np.r_[base_c, 1.], (m.nf, 1)); L[~fi, 3] = 0
        if it['tint']: L[:, :3] += (np.array(own, float)[m.PP] - L[:, :3]) * it['tint'] * .35
        if it['paper'] is False: L[:, 3] = 0
        pr = pp[:, m.PP] if pp.shape[0] > 1 else np.repeat(pp[:, m.PP], ni, 0); X = np.repeat(L[None], ni, 0); X[..., 3] *= np.clip(pr * 3 - .6, 0, 1); pa[ba:ba + ni * m.nf] = X.reshape(-1, 4)
    return dict(zb=zb, ib=ib, cap=cap[:nc], cc=cc[:nc], tab=_pal(tab) if tab else np.zeros((1, 3)), N=NN, pa=pa, A=A, b=b, F=F)
def draw(c, items, w=14., paper=True, lamps=(), key=None, bg=None, **kw):
    """draw everything in one shared depth, so parts hide each other correctly. key: any hashable that names this call if a shot calls draw more than once with the same camera"""
    items = [i for i in items if i is not None]
    if not items: return None
    k = (c.T, c.v, c.oy, c.op_, tuple(c.cp), c.cr.tobytes(), c.cf, len(items), tuple(i['name'] for i in items), w, key, sum(float(np.sum(i['p'])) + float(np.sum(i['M'][:, :, 3])) + float(np.sum(i.get('t', 0.))) for i in items))
    S = _MEM.get(k)
    if S is None:
        S = solve(c, items, w, **kw); _MEM[k] = S
        while len(_MEM) > 3: _MEM.pop(next(iter(_MEM)))
    lp = np.zeros((len(lamps), 4)); lc = np.zeros((len(lamps), 4))
    for i, (pos, r, col, a) in enumerate(lamps): lp[i, :3] = S['A'] @ np.asarray(pos, float) + S['b']; lp[i, 3] = r; lc[i] = (*(np.array(col, float) * .55), a)
    def f(im):
        if paper: _paper(im, S['ib'], S['zb'], S['N'], S['pa'], 0, lp, lc, c.K, RS, S['F'], float(M.W), float(M.H))
        _ink(im, S['cap'], S['cc'], len(S['cap']), S['tab'], np.array(M.CARD if bg is None else bg, float), c.K)
    c._do(f); log = getattr(type(c), 'LOG', None)
    if log is not None and len(S['cap'][S['cap'][:, 7] >= 0]):                                   # lab/flow_meter.py is watching: tell it about every stroke
        k = S['cap'][:, 7] >= 0; q = S['cap'][k]; cc = S['cc'][k]; cut = np.flatnonzero(np.r_[True, (q[1:, 7] != q[:-1, 7]) | (np.abs(q[1:, 0] - q[:-1, 3]) > .5)]); e = np.r_[cut[1:], len(q)]
        for a, b in zip(cut, e): (l := np.median(q[a:b, 2]) * 2) > 1.5 and log.append(('pen', round(float(q[a, 7]), 3), np.r_[q[a:b, :2], q[b - 1:b, 3:5]], 0., 1., float(l), tuple(S['tab'][cc[a]] * q[a, 6]), c.q is not None))
    return S
def frame_cam(c, cam, i):
    """use a camera animated in Blender (export(camera=True)); i = frame"""
    i = min(len(cam) - 1.001, max(0, i)); a = int(i); q = cam[a] * (1 - i + a) + cam[a + 1] * (i - a); d = q[3:6] / np.linalg.norm(q[3:6]); c.cam((q[0], q[1] + M.D, q[2]), yaw=-math.atan2(d[0], d[1]), pitch=math.asin(d[2]), fov=float(q[6]) / 36 * M.W / M.Z / M.D)
def look(c, eye, at, fov=1., roll=0.):
    """camera standing at `eye` (room units, where the lens really is) looking at a point"""
    e, a = np.asarray(eye, float), np.asarray(at, float); d = a - e; c.cam((e[0], e[1] + M.D, e[2]), yaw=-math.atan2(d[0], d[1]), pitch=math.atan2(d[2], math.hypot(d[0], d[1])), fov=fov)
# ---------------------------------------------------------------- thousands of things
def crowd(c, P, names, yaw=0., scale=1., p=1., dim=1., near=(26., 70., 230.), size=4., mark=.2, seed=None, col=None, fog=(60., 420., .4), mats=None, wmark=5, **kw):
    """one world of N copies, only the near ones detailed: names = models from rich to simple, near = distances at which the next simpler one takes over; past the last one each is a small plus.
    returns (items for draw(), number on screen)"""
    P = np.asarray(P, float); n = len(P); A = c.cr @ c.oR; b = c.cr @ (c.oP - c.oR @ c.oP - c.cp); d = P @ A.T + b; sc = np.broadcast_to(np.asarray(scale, float), n); pp = np.broadcast_to(np.asarray(p, float), n); dm = np.broadcast_to(np.asarray(dim, float), n); F = M.Z * M.D * c.cf; y = np.maximum(d[:, 1], .1); x_, z_ = d[:, 0] / y * F + c.pp[0], d[:, 2] / y * F - c.pp[1]; m = size * sc / y * F * 1.3; on = (d[:, 1] > -size) & (np.abs(x_) < M.W / 2 + m) & (np.abs(z_) < M.H / 2 + m) & (pp > 0) | (d[:, 1] > -size) & (d[:, 1] < size * 2) & (pp > 0); e = d[:, 1] / sc / c.cf; I = []; lo = -1e9; sd = zlib.crc32(names[0].encode()) % 97 if seed is None else seed; ya = np.broadcast_to(yaw, n)
    for nm, hi in zip(names, near):
        k = np.flatnonzero(on & (e >= lo) & (e < hi)); lo = hi
        if len(k): T = places(P[k], ya[k], sc[k]) if mats is None else mats[k]; it = item(nm, at=T, p=pp[k], dim=dm[k], col=col, **kw); it['seed'] = sd + k * 7.3; I.append(it)
    k = np.flatnonzero(on & (e >= lo))
    if len(k): f = np.clip(1 - (d[k, 1] - fog[0]) / (fog[1] - fog[0]), fog[2], 1); I.append(dict(marks=P[k] + (0, 0, size * .4) if mats is None else mats[k][:, :, 3], r=mark * size * sc[k] * np.minimum(1, pp[k] * 1.5) * .5 * 2, a=.95 * f * dm[k] * np.clip(pp[k] * 2, 0, 1), col=col or M.WH, w=wmark * 1.6, name='+', p=1., M=np.zeros((1, 3, 4))))
    return I, int(on.sum())
# ---------------------------------------------------------------- moves
def aim(c, sub, dist, up=0., yaw=0., z=0., x=0., fov=1.):
    """camera at `dist` from the point `sub`, `up` radians above it and `yaw` round it, tilted so that the point sits (x, z) units from the middle of the frame (z = 4.5 is above his head)"""
    s = np.asarray(sub, float); d = np.array((math.sin(yaw) * math.cos(up), math.cos(yaw) * math.cos(up), -math.sin(up))); e = s - d * dist; c.cam((e[0], e[1] + M.D, e[2]), yaw=-yaw + math.atan(x / M.D / fov), pitch=-up - math.atan(z / M.D / fov), fov=fov)
def swap(A, C, u, k, lag=.35, yaw=0., calm=('left', 'right', 'back', 'floor', 'roof_a', 'roof_b'), roll={}):
    """one thing becomes another: both are built from the same named parts. The parts hang apart; those that carry the meaning (front, door, window, sign) turn like a revolving door and come round as the other thing's part; the `calm` ones only change size (and tilt by roll[name]).
    u 0..1 the change, k how far the parts hang apart, yaw = how the whole thing is turned on stage -> two parts= dictionaries (A, C)"""
    a, b = model(A), model(C); out = []
    for m in (a, b):
        if not hasattr(m, 'ext'): m.mid = np.array([(m.V[m.vp == i].min(0) + m.V[m.vp == i].max(0)) / 2 for i in range(m.np)]); m.ext = np.array([np.ptp(m.V[m.vp == i], axis=0) for i in range(m.np)])
    names = sorted(set(a.names) | set(b.names)); n = len(names); o = {nm: i / max(1, n - 1) for i, nm in enumerate(names)}; half = math.pi / 2 - yaw; ca, cb = a.mid.mean(0), b.mid.mean(0)
    for m, w, side, cen in ((a, b, 0, ca), (b, a, 1, cb)):
        q = {}
        for i, nm in enumerate(m.names):
            v = min(1., max(0., (u * (1 + lag) - o[nm] * lag))); v = v * v * (3 - 2 * v)
            if not (v < .5 if side == 0 else v >= .5): q[nm] = None; continue
            off = (m.mid[i] - cen) * k
            if nm in calm and nm in w.names:
                j = w.names.index(nm); e = v if side == 0 else 1 - v; to = (w.mid[j] - (cb if side == 0 else ca)) * k + w.mid[j] - m.mid[i]; r = roll.get(nm, 0.); sc = np.ones(3) if r else 1 + (w.ext[j] / m.ext[i] - 1) * e; q[nm] = mat(pos=off * (1 - e) + to * e, rot=rot3(0, r * (v if side == 0 else v - 1), 0) @ np.diag(sc), piv=m.mid[i])
            else: q[nm] = mat(pos=off, rot=(0, 0, v * 2 * half if side == 0 else (v - 1) * 2 * (math.pi - half)), piv=m.mid[i])
        out.append(q)
    return out
def along(name, C, r, n=260, m=10):
    """points of the `strand` model laid along the curve C (any number of points): ropes, knots, pipes, handwriting in space. r = radius or one per ring"""
    C = np.asarray(C, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = np.linspace(0, L[-1], n); P = np.stack([np.interp(u, L, C[:, k]) for k in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.zeros_like(P); v = np.array((0., 0, 1.)) if abs(T[0, 2]) < .9 else np.array((1., 0, 0))
    for i in range(n): v = v - T[i] * (v @ T[i]); v /= np.linalg.norm(v) + 1e-9; N[i] = v                                                       # carried along without twisting
    B_ = np.cross(T, N); a = np.arange(m) * 2 * math.pi / m; R = np.broadcast_to(r, n)[:, None, None]; return (P[:, None] + R * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B_[:, None])).reshape(-1, 3)
import contextlib
@contextlib.contextmanager
def window(c, quad):
    """everything drawn inside is seen through this frame-pixel polygon only (a picture that is a place)"""
    q = []; keep, c.q = c.q, q; yield; c.q = keep; poly = np.asarray(quad, float)
    def f(im):
        k = im.copy(); [g(k, *a) for g, a in q]; m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(np.round(poly * c.K * 16))], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; im[:] = cv2.blendLinear(k, im, m, 1 - m)
    c._do(f)
def pools(c, P, r, col=M.GRN, a=.5):
    """light on the ground round many small lamps: P (N,3), r radius in units; painted before the houses"""
    q, y = c._p(P); k = np.broadcast_to(r, len(q)) * 200 * M.D / y * c.cf / 8; al = np.broadcast_to(a, len(q))
    def f(im):
        L = np.zeros((M.LH, M.LW), np.float32)
        for (x, z), s, v in zip(q / 8, k, al):
            if v > .01 and -s < x < M.LW + s and -s < z < M.LH + s and s > .3: cv2.ellipse(L, (int(x * 16), int(z * 16)), (int(s * 16), int(s * 7)), 0, 0, 360, float(v), -1, cv2.LINE_AA, 4)
        L = cv2.GaussianBlur(L, (0, 0), 2.2 + float(np.median(k)) * .35); L = L / (1 + L); L = cv2.resize(L, (im.shape[1], im.shape[0]))[..., None]; im[:] = np.minimum(255, im + L * np.float32(col) * .55).astype(np.uint8)
    c._do(f)
