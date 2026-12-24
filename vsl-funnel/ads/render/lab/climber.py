"""CLIMBER: a drawn stuntman who climbs, swings and pulls on the real walls of a real room (first version, notes in climber.md)"""
import contextlib, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE + '/../longform', HERE + '/../longform/sims', HERE + '/../reels_motion', HERE) if p not in sys.path]
import numpy as np, cv2
from numba import njit
import motion as M, blend_ink as B, climber_parts as P
from motion import ease, lerp, cl, WH, GRN, RED, CARD
V3 = P.V3; unit = P.unit; RS = .5                                            # his own depth buffer is twice as fine as blend_ink's
WHITE = (246., 250., 250.); DARK = tuple(float(v) for v in CARD)
@njit(cache=True)
def _flat(im, m, b, g, r, a):
    h, w = m.shape
    for y in range(h):
        for x in range(w):
            v = m[y, x]
            if v: k = a * v / 255.; im[y, x, 0] = np.uint8(im[y, x, 0] * (1 - k) + b * k + .5); im[y, x, 1] = np.uint8(im[y, x, 1] * (1 - k) + g * k + .5); im[y, x, 2] = np.uint8(im[y, x, 2] * (1 - k) + r * k + .5)
def px(c, at_, w=12.):
    """pen width for ink() so that lines come out w canvas px wide on a thing at this place (a world point, or its distance)"""; d = c._p(at_)[1][0] if np.ndim(at_) else at_; return w * d / (M.D * c.cf)
# ---------------------------------------------------------------- one depth buffer for him and for the real things that hide him
def view(c): """camera of this canvas: d = P @ A.T + b (x right, y away, z up), F pixels, middle"""; return np.ascontiguousarray(c.cr @ c.oR), c.cr @ (c.oP - c.oR @ c.oP - c.cp), M.Z * M.D * c.cf, M.W / 2 + c.pp[0], M.H / 2 + c.pp[1]
def solve(c, items, w=12., solid=(), wmin=3.4, wmax=60., tol=.03):
    """blend_ink's solve, with real things in the depth buffer: solid = [(points, triangles)] in world units. They hide the ink and are never seen"""
    A, b, F, cx, cy = view(c); h, wd = int(round(M.H * RS)), int(round(M.W * RS)); zb = np.zeros((h, wd), np.float64); ib = np.full((h, wd), -1, np.int32); base = 0; J = []
    for V, T in solid: X = np.ascontiguousarray(np.asarray(V, float) @ A.T + b); B._raster(X, np.ascontiguousarray(T, np.int32), np.zeros(len(T), np.int32), len(X), 1, 1, -1, cx, cy, F, RS, zb, ib, np.zeros(1), np.ones(1, np.bool_))
    z0 = zb.copy() if solid else None
    for it in items:
        m = B.model(it['name']); V, PM = m.verts(it['t'], it['verts']); PM = np.tile(np.eye(3, 4), (m.np, 1, 1)) if PM is None else PM.copy(); IM = np.ascontiguousarray(it['M'], np.float64); ni = len(IM); hide = np.zeros(m.np, np.bool_)
        for i, n in enumerate(m.names):
            k = it['parts'].get(n, 0) if it['parts'] else 0
            if k is None or n in it['hide']: hide[i] = True
            elif np.ndim(k) == 1: PM[i, :, 3] += k
            elif np.ndim(k) == 2: PM[i] = (np.vstack([k, [0, 0, 0, 1]]) @ np.vstack([PM[i], [0, 0, 0, 1]]))[:3]
        X = np.empty((ni * len(V), 3)); B._xf(np.ascontiguousarray(V), m.vp, PM, IM, A, b, X); N = np.empty((ni * m.nf, 3)); fc = np.zeros(ni * m.nf); hf = hide[m.PP]
        if hf.any(): fc.reshape(ni, m.nf)[:, hf] = 9.
        dim = np.broadcast_to(np.asarray(it['dim'], float), ni).copy(); pi = np.broadcast_to(np.asarray(it['p'], float), ni); dim[pi <= 0] = 0; B._face(X, m.T, m.TP, len(V), m.nf, ni, N, fc); B._raster(X, m.T, m.TP, len(V), m.nf, ni, base, cx, cy, F, RS, zb, ib, fc, dim > .01); J.append((it, m, V, PM, IM, ni, hide, X, N, fc, dim, pi, base)); base += ni * m.nf
    cap = np.empty((60000, 8), np.float64); cc = np.empty(60000, np.int32); nc = 0; tab = []; pa = np.zeros((base + 1, 4)); fog = np.array((1e6, 2e6, 1.)); W_, H_ = float(M.W), float(M.H)
    for it, m, V, PM, IM, ni, hide, X, N, fc, dim, pi, ba in J:
        c0 = len(tab); own = [it['pc'].get(n, it['col'] if it['col'] is not None else (M.WH, M.GRN, M.RED, M.WH)[m.pcol[i]]) for i, n in enumerate(m.names)]; tab += own; pcol = c0 + np.arange(m.np, dtype=np.int32); ppr = np.array([it['pp'].get(n, 1.) for n in m.names], float); S = it['wave']; nch = len(m.cpart); o = m.cord; q = (pi[:, None] * (1 + S) - o[None] * S * (1 if nch > 1 else 0)) if nch else np.zeros((ni, 0)); cp = np.clip(q, 0, 1)
        if nch: k = ppr[m.cpart]; cp = np.minimum(cp, np.clip(k * (1 + S) - o * S, 0, 1)[None]) if (k < 1).any() else cp; cp = 1 - (1 - cp) ** 2
        pp = np.minimum(pi[:, None], ppr[None]); iseed = float(it['seed'] or 0) + np.arange(ni) * 7.3; lw = w * it['w']; pk = m.pk * 1.
        if nch: nc = B._chain_strokes(X, len(V), m.nf, ni, ba, m.C, m.Cp, m.Ca, m.cpart, m.clen, m.clod, m.nb, m.ip, m.up, cp, pk[m.cpart], hide, m.pclosed, fc, pcol[m.cpart], dim, iseed, F, cx, cy, lw, c.v, fog, zb, ib, RS, W_, H_, tol, wmin, wmax, True, cap, cc, nc)
        if len(m.ST): CN = m.CN[m.ST] if it['verts'] is None else B._vnormals(np.ascontiguousarray(V), m.T, m.vp, m.CN, m.ST); O = np.empty((ni * len(m.ST), 3, 3)); B._turn(np.ascontiguousarray(CN), m.vp[m.T[m.ST, 0]], PM, IM, A, O); nc = B._outline_strokes(X, O, len(V), m.nf, ni, ba, m.T, m.TP, m.ST, m.SE, m.ne, m.PP, pp, pk * 1.05, hide, pcol, dim, iseed, F, cx, cy, lw, c.v, fog, zb, ib, RS, W_, H_, tol * 1.8, wmin, wmax, cap, cc, nc)
        L = np.tile(np.r_[np.array(M.CARD if it['paper'] is None or it['paper'] is False else it['paper'], float), 1.], (m.nf, 1)); L[m.pfill[m.PP] <= 0, 3] = 0
        if it['paper'] is False: L[:, 3] = 0
        Y = np.repeat(L[None], ni, 0); Y[..., 3] *= np.clip(pp[:, m.PP] * 3 - .6, 0, 1) * np.clip(dim[:, None], 0, 1); pa[ba:ba + ni * m.nf] = Y.reshape(-1, 4)
    return dict(zb=zb, ib=ib, z0=z0, cap=cap[:nc], cc=cc[:nc], tab=np.array(tab, float) if tab else np.zeros((1, 3)), pa=pa)
def ink(c, items, w=12., solid=(), fill=True, lines=True, a=1., **kw):
    """blend_ink things in one shared depth, on flat paper, behind the real things in `solid`. a = how much of it is there (it fades as a whole)"""
    items = [i for i in items if i is not None]
    if not items or a <= .01: return
    S = solve(c, items, w, solid, **kw); ib = S['ib']; y, x = np.nonzero(ib.max(1) >= 0)[0], np.nonzero(ib.max(0) >= 0)[0]; S['fill'] = []
    if len(y):
        y0, y1, x0, x1 = y[0], y[-1] + 1, x[0], x[-1] + 1; q = ib[y0:y1, x0:x1]; pa = S['pa'][:-1]; al = np.round(pa[:, 3] * 20) / 20; u, inv = np.unique(np.c_[pa[:, :3], al], axis=0, return_inverse=True); ids = np.r_[inv.ravel(), -1][q]
        for j, (b, g, r, k) in enumerate(u):
            if k > .02: m = np.uint8(ids == j) * 255; m.any() and S['fill'].append(((x0, y0), m, (b, g, r), k))
    def f(im):
        keep = im.copy() if a < 1 else None; h, wd = im.shape[:2]; z = c.K / RS
        for (x0, y0), m, col, k in S['fill'] if fill else ():
            if abs(z - 1) > 1e-3 or x0 or y0 or m.shape != (h, wd):
                X0, Y0 = max(0, int(x0 * z) - 2), max(0, int(y0 * z) - 2); X1, Y1 = min(wd, int(math.ceil((x0 + m.shape[1]) * z)) + 2), min(h, int(math.ceil((y0 + m.shape[0]) * z)) + 2); m = cv2.warpAffine(m, np.float32([[z, 0, x0 * z - X0 + (z - 1) / 2], [0, z, y0 * z - Y0 + (z - 1) / 2]]), (X1 - X0, Y1 - Y0), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR)
            else: X0 = Y0 = 0; X1, Y1 = wd, h
            m = cv2.GaussianBlur(m, (0, 0), .7); _flat(im[Y0:Y1, X0:X1], m, *(float(min(255., v)) for v in col), float(k))
        lines and B._ink(im, S['cap'], S['cc'], len(S['cap']), S['tab'], np.array(CARD, float), c.K)
        if a < 1: cv2.addWeighted(im, a, keep, 1 - a, 0, im)
    c._do(f); log = getattr(type(c), 'LOG', None)
    if log is not None and len(S['cap'][S['cap'][:, 7] >= 0]):              # flow_meter.py is watching: tell it about every stroke
        q = S['cap'][S['cap'][:, 7] >= 0]; cc = S['cc'][S['cap'][:, 7] >= 0]; cut = np.flatnonzero(np.r_[True, (q[1:, 7] != q[:-1, 7]) | (np.abs(q[1:, 0] - q[:-1, 3]) > .5)]); e = np.r_[cut[1:], len(q)]
        for i, j in zip(cut, e): (l := np.median(q[i:j, 2]) * 2) > 1.5 and log.append(('pen', round(float(q[i, 7]), 3), np.r_[q[i:j, :2], q[j - 1:j, 3:5]], 0., 1., float(l), tuple(S['tab'][cc[i]] * q[i, 6]), c.q is not None))
    return S
def model(name):
    m = B.model(name)
    if name in ('cl_line',) and not hasattr(m, 'free'): m.nb[:] = -1; m.free = True      # the strokes of a face never give way to each other
    return m
def verts(name, parts): m = model(name); d = dict(parts); return np.concatenate([d[n] for n in m.names])
def body(R, pos=(0, 0, 0), rot=None, scale=1., seed=3, dim=1., p=1., hide=(), skin=WHITE, cloth=DARK):
    """his three layers for one ink() call. R = what climber_parts.man() returned; pos / rot / scale carry his own space into the world (leave them out if the pose is already in world units / scale)"""
    q = R['q']; hide = set(hide); lid = q['lid'] > .85
    for n in 'rl': hide |= {f'eye_{n}'} if lid else {f'shut_{n}'}
    hide |= {'ohh'} if q['mouth'] < .12 else {'mouth'}
    hide |= {'teeth'} if q['grit'] < .5 else {'mouth', 'ohh'}
    A = np.eye(3) if rot is None else np.asarray(rot, float); kw = dict(pos=pos, rot=A, scale=scale, dim=dim, p=p, seed=seed); I = []
    I.append(B.item('cl_dark', verts=verts('cl_dark', R['dark']), hide=hide, paper=cloth, col=WHITE, pc={k: DARK for k in ('eye_l', 'eye_r', 'ohh')}, **kw))
    I.append(B.item('cl_white', verts=verts('cl_white', R['white']), hide=hide, paper=skin, col=DARK, **kw))
    I.append(B.item('cl_line', verts=verts('cl_line', R['line']), hide=hide, col=DARK, pc={k: WHITE for k in ('strand', 'belt')}, **kw)); return I
# ---------------------------------------------------------------- real surfaces: walls, floors, tops (flat) and pipes (round). They catch his shadow, stop his hands and hide him
class Face:
    """a real flat surface: pl = world.Plane, poly = its outline in the plane's own (u, v)"""
    def __init__(s, pl, poly): s.pl, s.poly = pl, np.asarray(poly, float); s.o, s.n, s.x, s.up = pl.o, pl.n, pl.x, pl.up; s.c = np.float32(s.poly * 64)
    def at(s, u, v, off=0.): return s.pl.at(u, v, off)
    def uv(s, X): d = np.asarray(X, float) - s.o; return d @ s.x, d @ s.up, d @ s.n
    def inside(s, u, v): return np.array([cv2.pointPolygonTest(s.c, (float(a * 64), float(b * 64)), False) >= 0 for a, b in zip(np.atleast_1d(u), np.atleast_1d(v))])
    def solid(s): V = np.array([s.at(u, v) for u, v in s.poly]); n = len(V); return V, np.array([(0, i, i + 1) for i in range(1, n - 1)], np.int32)
class Pipe:
    """a real round pipe from a to b, radius r"""
    def __init__(s, a, b, r): s.a, s.b, s.r = np.asarray(a, float), np.asarray(b, float), float(r); s.d = unit(s.b - s.a)
    def solid(s, m=18):
        x = unit(np.cross(s.d, (0.3, 1, .2))); y = np.cross(s.d, x); t = np.arange(m) * 2 * math.pi / m; R = s.r * (np.cos(t)[:, None] * x + np.sin(t)[:, None] * y); V = np.concatenate([s.a + R, s.b + R]); return V, np.array([(i, (i + 1) % m, m + i) for i in range(m)] + [((i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], np.int32)
def box_solid(P8):
    """8 corners in the order x, y, z of (0, 1)^3 -> an occluder"""
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; return np.asarray(P8, float), np.array([t for a, b, c, d in F for t in ((a, b, c), (a, c, d))], np.int32)
# ---------------------------------------------------------------- the shadow that glues him on
BONES = [('hip_l', 'kne_l', .046, .036), ('kne_l', 'ank_l', .036, .028), ('hip_r', 'kne_r', .046, .036), ('kne_r', 'ank_r', .036, .028), ('sho_l', 'elb_l', .034, .027), ('elb_l', 'wri_l', .026, .020), ('sho_r', 'elb_r', .034, .027), ('elb_r', 'wri_r', .026, .020), ('pel', 'neck', .066, .076), ('neck', 'head', .030, .105)]
def shape(J, scale=1.):
    """his body as fat sticks (points, radii) for shadows, world units if J is"""
    X, R = [], []
    for a, b, r0, r1 in BONES: n = 7; u = np.linspace(0, 1, n)[:, None]; X.append(J[a] * (1 - u) + J[b] * u); R.append((r0 + (r1 - r0) * u[:, 0]) * scale)
    for n in 'lr': H = J['H' + n]; X.append(J['wri_' + n] + np.outer((.3, .8), H[:, 2]) * P.HAND * scale); R.append(np.array((.034, .030)) * scale); Fo = J['F' + n]; X.append(J['ank_' + n] + (np.array([(0, .02, -.03), (0, -.03, -.035), (0, -.08, -.04)]) @ Fo.T) * scale); R.append(np.array((.030, .034, .030)) * scale)
    return np.concatenate(X), np.concatenate(R)
def cast(X, R, face, L):
    """shadow of fat points on a face from a lamp at L -> (points on the face, radii, height above it)"""
    d = (X - face.o) @ face.n; l = float((np.asarray(L, float) - face.o) @ face.n); ok = (d > -R * 1.2) & (d < l * .97); d = np.maximum(d, 0); t = l / np.maximum(l - d, 1e-3); S = L + (X - L) * t[:, None]; u, v, _ = face.uv(S); ok &= face.inside(u, v); return S[ok], (R * t)[ok], d[ok]
Q_ = 4                                                                      # shadows are soft: worked out at a quarter of the frame
def shadow(c, things, faces, L, a=.55, lamp=.6, solid=(), ao=.5, tint=(1., .97, .94)):
    """things = [(points, radii)] in world units, faces = the real surfaces they fall on, L = the real lamp (world point), lamp = its size (soft edges), a = how dark. ao = the tight dark line where skin touches brick.
    Real things in `solid` that stand in front of the wall stay clean"""
    lev = {}
    for X, R in things:
        for f in faces:
            S, r, d = cast(np.asarray(X, float), np.asarray(R, float), f, np.asarray(L, float))
            if len(S): q, y = c._p(S); k = M.Z * M.D * c.cf / y; ld = np.linalg.norm(S - L, axis=1); soft = np.clip(lamp * d / np.maximum(ld - d, .5), .02, 3.) * k; [lev.setdefault(int(np.clip(round(math.log2(max(1., s_ / 6.))), 0, 5)), []).append((*p, max(2., rr))) for p, rr, s_ in zip(q, r * k * .92, soft)]
            u, v, h = f.uv(X); near = (h < R * 1.9) & (h > -R * 2) & f.inside(u, v)
            if ao and near.any(): Y = f.at(u[near], v[near]); q, y = c._p(Y); k = M.Z * M.D * c.cf / y; g = 1 - np.clip(h[near] / (R[near] * 1.9), 0, 1); lev.setdefault('ao', []).extend((*p, max(2., rr * 1.10 * e)) for p, rr, e in zip(q, R[near] * k, .55 + .45 * g))
    if not lev: return
    zs = None
    if solid:
        A, b, F, cx, cy = view(c); h, w = M.H // 8, M.W // 8; zs = np.zeros((h, w)); ib = np.full((h, w), -1, np.int32)
        for V, T in solid: X = np.ascontiguousarray(np.asarray(V, float) @ A.T + b); B._raster(X, np.ascontiguousarray(T, np.int32), np.zeros(len(T), np.int32), len(X), 1, 1, 7, cx, cy, F, 1 / 8, zs, ib, np.zeros(1), np.ones(1, np.bool_))
        zs = np.float32(ib < 0)
    def f_(im):
        h, w = im.shape[:2]; hh, ww = M.H // Q_, M.W // Q_; m = np.ones((hh, ww), np.float32)
        for l, P_ in lev.items():
            q = np.zeros((hh, ww), np.uint8); s = (6. * 2 ** l if l != 'ao' else 9.) / Q_
            for x, y, r in P_:
                if -r < x < M.W + r and -r < y < M.H + r: cv2.circle(q, (int(x / Q_ * 16), int(y / Q_ * 16)), max(1, int(r / Q_ * 16)), 255, -1, cv2.LINE_AA, 4)
            q = cv2.GaussianBlur(q, (0, 0), max(1.2, s * .8)).astype(np.float32) / 255; m *= 1 - q * (a * (1 - .09 * l) if l != 'ao' else ao)
        if zs is not None: g = cv2.GaussianBlur(cv2.resize(zs, (ww, hh), interpolation=cv2.INTER_LINEAR), (0, 0), 1.); m = 1 - (1 - m) * g
        m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]; y = np.nonzero(m.min((1, 2)) < .995)[0]
        if len(y): y0, y1 = y[0], y[-1] + 1; r = im[y0:y1]; k = m[y0:y1]; r[:] = (r * (k ** np.float32((1 / tint[2], 1 / tint[1], 1 / tint[0]))) + .5).astype(np.uint8)
    c._do(f_)
