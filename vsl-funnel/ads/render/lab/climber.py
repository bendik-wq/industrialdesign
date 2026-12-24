"""CLIMBER: a drawn stuntman who climbs, swings and pulls on the real walls of a real room, with real things in front of him and heavy things on his rope. How to: climber.md.
    BACK = K.Face(K.plane(point, normal), corners)   PIPE = K.Pipe(a, b, r)                    the real place, measured once in the solved footage
    a = Act('C1', 4.4, 3.4); a.hold('hr', 0, .9, hand_round(PIPE, 7.5, side, S)) ...           longform/sims/climber_move.py: what he holds and when; then a.carry(...), a.finish(look=...), a.save(...)
    with W.on(c): t = K.take('C1'); R = t.man(sec); K.scene(c, [(R, t.S, 'me')], [K.rope(t.get('rope', sec))], faces=[BACK], lamps=TUBE, solid=[PIPE.solid()], w=14)
Every picture is a pure function of time: a single frame works without the ones before it."""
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
    cap = np.empty((60000, 8), np.float64); cc = np.empty(60000, np.int32); nc = 0; tab = []; top = []; pa = np.zeros((base + 1, 4)); fog = np.array((1e6, 2e6, 1.)); W_, H_ = float(M.W), float(M.H)
    for it, m, V, PM, IM, ni, hide, X, N, fc, dim, pi, ba in J:
        n0 = nc; c0 = len(tab); own = [it['pc'].get(n, it['col'] if it['col'] is not None else (M.WH, M.GRN, M.RED, M.WH)[m.pcol[i]]) for i, n in enumerate(m.names)]; tab += own; pcol = c0 + np.arange(m.np, dtype=np.int32); ppr = np.array([it['pp'].get(n, 1.) for n in m.names], float); S = it['wave']; nch = len(m.cpart); o = m.cord; q = (pi[:, None] * (1 + S) - o[None] * S * (1 if nch > 1 else 0)) if nch else np.zeros((ni, 0)); cp = np.clip(q, 0, 1)
        if nch: k = ppr[m.cpart]; cp = np.minimum(cp, np.clip(k * (1 + S) - o * S, 0, 1)[None]) if (k < 1).any() else cp; cp = 1 - (1 - cp) ** 2
        pp = np.minimum(pi[:, None], ppr[None]); iseed = float(it['seed'] or 0) + np.arange(ni) * 7.3; lw = w * it['w']; pk = m.pk * 1.
        if nch: nc = B._chain_strokes(X, len(V), m.nf, ni, ba, m.C, m.Cp, m.Ca, m.cpart, m.clen, m.clod, m.nb, m.ip, m.up, cp, pk[m.cpart], hide, m.pclosed, fc, pcol[m.cpart], dim, iseed, F, cx, cy, lw, c.v, fog, zb, ib, RS, W_, H_, tol, wmin, wmax, True, cap, cc, nc)
        if len(m.ST): CN = m.CN[m.ST] if it['verts'] is None else B._vnormals(np.ascontiguousarray(V), m.T, m.vp, m.CN, m.ST); O = np.empty((ni * len(m.ST), 3, 3)); B._turn(np.ascontiguousarray(CN), m.vp[m.T[m.ST, 0]], PM, IM, A, O); nc = B._outline_strokes(X, O, len(V), m.nf, ni, ba, m.T, m.TP, m.ST, m.SE, m.ne, m.PP, pp, pk * 1.05, hide, pcol, dim, iseed, F, cx, cy, lw, c.v, fog, zb, ib, RS, W_, H_, tol * 1.8, wmin, wmax, cap, cc, nc)
        if it.get('case'): top.append((n0, nc, it['case']))
        L = np.tile(np.r_[np.array(M.CARD if it['paper'] is None or it['paper'] is False else it['paper'], float), 1.], (m.nf, 1))
        if it.get('shade') is not None: L[:, :3] += (m.PP == m.names.index('body'))[:, None] * np.round(np.clip(m.fn @ np.asarray(it['shade'], float), 0, 1) * 2)[:, None] / 2 * np.array((34., 30., 27.)); L[m.pfill[m.PP] <= 0, 3] = 0
        if it['paper'] is False: L[:, 3] = 0
        L[:, 3] *= it.get('pa', 1.)
        Y = np.repeat(L[None], ni, 0); Y[..., 3] *= np.clip(pp[:, m.PP] * 3 - .6, 0, 1) * np.clip(dim[:, None], 0, 1); pa[ba:ba + ni * m.nf] = Y.reshape(-1, 4)
    return dict(zb=zb, ib=ib, z0=z0, cap=cap[:nc], cc=cc[:nc], tab=np.array(tab, float) if tab else np.zeros((1, 3)), pa=pa, top=top)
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
        k = np.ones(len(S['cap']), bool); card = np.array(CARD, float)
        for i, j, _ in S['top']: k[i:j] = False
        lines and B._ink(im, S['cap'][k], S['cc'][k], int(k.sum()), S['tab'], card, c.K)
        for i, j, w_ in S['top']:                                          # a rope: first its dark edge, then the white line
            q = S['cap'][i:j].copy()
            if lines and len(q): q[:, [2, 5]] = q[:, [2, 5]] * w_ + 1.; B._ink(im, q, np.zeros(len(q), np.int32), len(q), card[None], card, c.K); B._ink(im, S['cap'][i:j], S['cc'][i:j], j - i, S['tab'], card, c.K)
        if a < 1: cv2.addWeighted(im, a, keep, 1 - a, 0, im)
    c._do(f); log = getattr(type(c), 'LOG', None)
    if log is not None and len(S['cap'][S['cap'][:, 7] >= 0]):              # flow_meter.py is watching: tell it about every stroke
        q = S['cap'][S['cap'][:, 7] >= 0]; cc = S['cc'][S['cap'][:, 7] >= 0]; cut = np.flatnonzero(np.r_[True, (q[1:, 7] != q[:-1, 7]) | (np.abs(q[1:, 0] - q[:-1, 3]) > .5)]); e = np.r_[cut[1:], len(q)]
        for i, j in zip(cut, e): (l := np.median(q[i:j, 2]) * 2) > 1.5 and log.append(('pen', round(float(q[i, 7]), 3), np.r_[q[i:j, :2], q[j - 1:j, 3:5]], 0., 1., float(l), tuple(S['tab'][cc[i]] * q[i, 6]), c.q is not None))
    return S
def model(name):
    m = B.model(name)
    if not hasattr(m, 'free'):
        if name == 'cl_line': m.nb[:] = -1                                  # the strokes of a face never give way to each other
        if name == 'cl_wash': m.nb[np.asarray(m.cpart) == m.names.index('knob')] = -1      # nor does the dial
        m.free = True
    return m
def verts(name, parts): m = model(name); d = dict(parts); return np.concatenate([d[n] for n in m.names])
# ---------------------------------------------------------------- real surfaces: walls, floors, tops (flat) and pipes (round). They catch his shadow, stop his hands and hide him
def plane(o, n):
    """a real flat surface through o, n out of it: x level to the right as we look at it, up upward (world.Plane alone comes out upside down); its origin at height 0"""
    import world; n = unit(n); x = np.cross(-n, (0, 0, 1.)) if abs(n[2]) < .9 else V3(1, 0, 0); p = world.Plane(o, n, x=x); return p if abs(p.up[2]) < .5 else world.Plane(p.o - p.up * (p.o[2] / p.up[2]), n, x=x)
def meet(a, b, z): """where two walls meet at height z"""; return np.linalg.solve(np.array((a.n, b.n, (0, 0, 1.))), np.array((a.d, b.d, z)))
class Face:
    """a real flat surface with an outline: pts = its corners in the world"""
    def __init__(s, pl, pts): s.pl, s.o, s.n, s.x, s.up = pl, pl.o, pl.n, pl.x, pl.up; s.poly = np.array([s.uv(q)[:2] for q in pts], float); s.c = np.float32(s.poly * 64)
    def at(s, u, v, off=0.): return s.pl.at(u, v, off)
    def uv(s, X): d = np.asarray(X, float) - s.o; return d @ s.x, d @ s.up, d @ s.n
    def inside(s, u, v): return np.array([cv2.pointPolygonTest(s.c, (float(a * 64), float(b * 64)), False) >= 0 for a, b in zip(np.atleast_1d(u), np.atleast_1d(v))])
    def solid(s): V = np.array([s.at(u, v) for u, v in s.poly]); n = len(V); return V, np.array([(0, i, i + 1) for i in range(1, n - 1)], np.int32)
class Pipe:
    """a real round pipe from a to b, radius r"""
    def __init__(s, a, b, r): s.a, s.b, s.r = np.asarray(a, float), np.asarray(b, float), float(r); s.d = unit(s.b - s.a)
    def at(s, z): return s.a + s.d * ((z - s.a[2]) / s.d[2])
    def solid(s, m=18):
        x = unit(np.cross(s.d, (0.3, 1, .2))); y = np.cross(s.d, x); t = np.arange(m) * 2 * math.pi / m; R = s.r * (np.cos(t)[:, None] * x + np.sin(t)[:, None] * y); V = np.concatenate([s.a + R, s.b + R]); return V, np.array([(i, (i + 1) % m, m + i) for i in range(m)] + [((i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], np.int32)
def boxed(P8):
    """8 corners in the order x, y, z of (0, 1)^3 -> something solid that hides ink"""
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; return np.asarray(P8, float), np.array([t for a, b, c, d in F for t in ((a, b, c), (a, c, d))], np.int32)
# ---------------------------------------------------------------- the shadow that glues him on
BONES = [('hip_l', 'kne_l', .046, .036), ('kne_l', 'ank_l', .036, .028), ('hip_r', 'kne_r', .046, .036), ('kne_r', 'ank_r', .036, .028), ('sho_l', 'elb_l', .034, .027), ('elb_l', 'wri_l', .026, .020), ('sho_r', 'elb_r', .034, .027), ('elb_r', 'wri_r', .026, .020), ('pel', 'neck', .066, .076), ('neck', 'head', .030, .105)]
def sticks(J, S=1.):
    """his body as fat sticks [(points, radii)] in world units, J = joints in body heights"""
    o = []
    for a, b, r0, r1 in BONES: u = np.linspace(0, 1, 6)[:, None]; o.append(((J[a] * (1 - u) + J[b] * u) * S, (r0 + (r1 - r0) * u[:, 0]) * S))
    for n in 'lr': H = J['H' + n]; o.append(((J['wri_' + n] + np.outer((.1, .5, .95), H[:, 2]) * P.HAND) * S, np.array((.020, .036, .030)) * S)); o.append(((J['ank_' + n] + np.array([(0, .035, -.03), (0, -.02, -.035), (0, -.09, -.04)]) @ J['F' + n].T * P.SHOE) * S, np.array((.028, .032, .030)) * S))
    return o
Q_ = 4                                                                      # shadows are soft: worked out at a quarter of the frame
def shadow(c, things, faces, lamps, a=.5, size=1.2, solid=(), ao=.5):
    """things = [(points, radii)] in world units, faces = the real surfaces they fall on, lamps = [(world point, share)] the real lamps, size = how big they are (soft edges), a = how dark. ao = the tight dark line where skin touches brick.
    Real things in `solid` that stand in front stay clean"""
    lev = {}; F = M.Z * M.D * c.cf
    def put(key, S, r, on):
        q, y = c._p(S); k = F / y
        for i in range(len(S) - 1):
            if on[i] and on[i + 1]: lev.setdefault(key, []).append((q[i], q[i + 1], r[i] * k[i] + r[i + 1] * k[i + 1]))
    for X, R in things:
        X, R = np.asarray(X, float), np.asarray(R, float)
        for f in faces:
            u, v, h = f.uv(X); on = (h > -R * 2) & f.inside(u, v)
            if ao and (on & (h < R * 1.8)).any(): put('ao', f.at(u, v), R * np.clip(1.25 - .55 * np.clip(h / R, 0, 2), .1, 1.25), on & (h < R * 1.8))
            for j, (L, g) in enumerate(lamps):
                L = np.asarray(L, float); l = float((L - f.o) @ f.n); d = np.clip(h, 0, l * .97); t = l / np.maximum(l - d, 1e-3); S = L + (X - L) * t[:, None]; u, v, _ = f.uv(S); on = (h > -R * 1.5) & (h < l * .95) & f.inside(u, v)
                if on.any(): s_ = float(np.median(np.clip(size * d[on] / np.maximum(np.linalg.norm(S - L, axis=1)[on] - d[on], .5), .02, 3.))) * F / float(c._p(S.mean(0))[1][0]); put((j, int(np.clip(round(math.log2(max(1., s_ / 6.))), 0, 5))), S, R * t * .92, on)
    if not lev: return
    zs = None
    if solid:
        A, b, F_, cx, cy = view(c); h, w = M.H // 8, M.W // 8; zs = np.zeros((h, w)); ib = np.full((h, w), -1, np.int32)
        for V, T in solid: X = np.ascontiguousarray(np.asarray(V, float) @ A.T + b); B._raster(X, np.ascontiguousarray(T, np.int32), np.zeros(len(T), np.int32), len(X), 1, 1, 7, cx, cy, F_, 1 / 8, zs, ib, np.zeros(1), np.ones(1, np.bool_))
        zs = np.float32(ib < 0)
    def f_(im):
        h, w = im.shape[:2]; hh, ww = M.H // Q_, M.W // Q_; m = np.ones((hh, ww), np.float32)
        for k, P_ in lev.items():
            q = np.zeros((hh, ww), np.uint8); s = 9. if k == 'ao' else 6. * 2 ** k[1]
            for p0, p1, w_ in P_:
                if max(abs(p0[0]), abs(p1[0]), abs(p0[1]), abs(p1[1])) < 9000: cv2.line(q, tuple(int(e / Q_ * 16) for e in p0), tuple(int(e / Q_ * 16) for e in p1), 255, max(1, int(w_ / Q_)), cv2.LINE_AA, 4)
            sg = max(1.1, s / Q_ * .8); r = 4 if sg > 5 else 2 if sg > 2.4 else 1                                                              # the softer the shadow, the smaller the picture it is worked out in
            if r > 1: q = cv2.resize(cv2.GaussianBlur(cv2.resize(q.astype(np.float32), (ww // r, hh // r), interpolation=cv2.INTER_AREA), (0, 0), sg / r), (ww, hh), interpolation=cv2.INTER_LINEAR) / 255
            else: q = cv2.GaussianBlur(q, (0, 0), sg).astype(np.float32) / 255
            m *= 1 - q * (ao if k == 'ao' else a * lamps[k[0]][1] * (1 - .08 * k[1]))
        if zs is not None: m = 1 - (1 - m) * cv2.GaussianBlur(cv2.resize(zs, (ww, hh), interpolation=cv2.INTER_LINEAR), (0, 0), 1.)
        m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR); y = np.nonzero(m.min(1) < .995)[0]
        if len(y): y0, y1 = y[0], y[-1] + 1; r = im[y0:y1]; k = m[y0:y1, :, None]; r[:] = (r * np.concatenate([k ** .96, k, k ** 1.03], 2) + .5).astype(np.uint8)
    c._do(f_)
# ---------------------------------------------------------------- him and what he holds
LOOK = dict(me=dict(hair='drop'), mate=dict(hair='crew', shirt=WHITE), new=dict(hair='crew', cap=True))
def body(R, S=1., pos=(0, 0, 0), seed=3, look='me', dim=1., p=1., hide=(), cap=None):
    """his layers for one ink() call. R = what climber_parts.man() returned (body heights), S = his height in the world. look: me = the black drop, mate = white shirt, short hair, new = a cap. cap = (turn, place) in the world when it is not on his head, False = put away"""
    q = R['q']; hide = set(hide); lk = LOOK[look]; lid = q['lid'] > .85
    for n in 'rl': hide |= {f'eye_{n}'} if lid else {f'shut_{n}'}
    hide |= {'ohh'} if q['mouth'] < .12 else {'mouth'}; hide |= {'teeth'} if q['grit'] < .5 else {'mouth', 'ohh'}
    if lk['hair'] != 'drop': hide |= {'lock', 'strand'}
    kw = dict(pos=pos, scale=S, dim=dim, p=p, seed=seed); I = []; V = verts('cl_dark', R['dark']); eyes = {k: DARK for k in ('eye_l', 'eye_r', 'ohh')}; tops = {'shirt', 'sleeve_l', 'sleeve_r'}
    if lk.get('shirt'): I += [B.item('cl_dark', verts=V, hide=hide | tops, paper=DARK, col=WHITE, pc=eyes, **kw), B.item('cl_dark', verts=V, hide={n for n in B.model('cl_dark').names if n not in tops}, paper=lk['shirt'], col=DARK, **kw)]
    else: I.append(B.item('cl_dark', verts=V, hide=hide, paper=DARK, col=WHITE, pc=eyes, **kw))
    I.append(B.item('cl_white', verts=verts('cl_white', R['white']), hide=hide, paper=WHITE, col=DARK, **kw)); I.append(B.item('cl_line', verts=verts('cl_line', R['line']), hide=hide, col=DARK, pc={k: WHITE for k in ('strand', 'belt')}, **kw))
    if lk.get('cap') and cap is not False: Rc, pc = (R['J']['Rh'], R['J']['head'] * S + np.asarray(pos, float)) if cap is None else cap; I.append(B.item('cl_cap', pos=pc, rot=Rc, scale=S, paper=WHITE, col=DARK, dim=dim, p=p, seed=seed + 5, w=1.15))
    return I
ROPE_N = 90
def rope(pts, w=1.1, case=1.75, seed=60, col=WHITE):
    """a rope through these world points: one white line with a dark edge, hidden by whatever is in front of it"""
    X = np.asarray(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; u = np.linspace(0, L[-1], ROPE_N); i = B.item('cl_rope', verts=np.stack([np.interp(u, L, X[:, k]) for k in range(3)], 1), w=w, col=col, seed=seed); i['case'] = case; return i
def washer(X, seed=20, paper=DARK, p=1., dim=1.): """the washing machine; X = 3x4: its own width is 1, it stands on z = 0, its door looks along -y"""; model('cl_wash'); i = B.item('cl_wash', paper=paper, seed=seed, p=p, dim=dim); X = np.asarray(X, float); i['M'] = X[None]; i['shade'] = X[:, :3].T @ V3(0, 0, 1.) / np.linalg.norm(X[:, 0]); return i
def boxsticks(X):
    """a box-like load as fat sticks for its shadow"""
    X = np.asarray(X, float); o = []
    for x in (-.32, 0, .32): P_ = np.array([(x, y, z) for y in (-.2, .2) for z in (.18, .7, 1.24)]) @ X[:, :3].T + X[:, 3]; r = .20 * np.linalg.norm(X[:, 0]); o += [(P_[:3], np.full(3, r)), (P_[3:], np.full(3, r))]
    return o
# ---------------------------------------------------------------- reading a bake
_T = {}
VEC = ('pel', 'hl', 'hr', 'fl', 'fr', 'el', 'er', 'kl', 'kr', 'gaze', 'hair', 'cl', 'cr', 'lid', 'brow', 'angry', 'mouth', 'smile', 'grit', 'sl', 'sr'); MAT = ('Rp', 'Rc', 'Rh', 'Hl', 'Hr', 'Fl', 'Fr')
class Take:
    """one baked act: pose(t) -> what climber_parts.man() wants, get(name, t) -> anything else that was saved with it"""
    def __init__(s, name): d = np.load(f'{M.LF}/sims/cl_{name}.npz'); s.d = {k: d[k] for k in d.files}; s.S, s.fps = float(d['S']), float(d['fps']); s.n = len(s.d['pel'] if 'pel' in s.d else s.d['M']); s.len = (s.n - 1) / s.fps
    def get(s, k, t, mat=None):
        x = s.d[k]; f = min(len(x) - 1.001, max(0., t * s.fps)); a = int(f); u = f - a; q = x[a] * (1 - u) + x[a + 1] * u
        if k in MAT or mat: U, _, W = np.linalg.svd(q.astype(float)); q = U @ W
        return q.astype(float) if np.ndim(q) else float(q)
    def pose(s, t, pre=''): return {k: s.get(pre + k, t, k in MAT) / (s.S if k in ('pel', 'hl', 'hr', 'fl', 'fr') else 1.) for k in VEC + MAT if pre + k in s.d}
    def man(s, t, cut='drop', **kw): return P.man(cut=cut, **{**s.pose(t), **kw})
def has(name): return os.path.exists(f'{M.LF}/sims/cl_{name}.npz')
def take(name):
    if name not in _T: _T[name] = Take(name)
    return _T[name]
def scene(c, men, items=(), faces=(), lamps=(), solid=(), w=13., at=None, a=.5, ao=.5, more=(), size=1.2, fat=None):
    """everything of one moment in one depth: men = [(what man() returned, his height, look)] , items = ropes and loads, more = extra shadow sticks"""
    st = [q for R, S, lk in men for q in sticks(R['J'], S)] + list(more); I = [i for k, (R, S, lk) in enumerate(men) for i in body(R, S, seed=3 + 40 * k, look=lk)] + list(items); at = at if at is not None else men[0][0]['J']['pel'] * men[0][1]
    if faces: shadow(c, st, faces, lamps, a, size, solid, ao)
    w = px(c, at, w); return ink(c, I, w, solid=list(solid) + [f.solid() for f in faces], **(dict(wmax=fat * M.D * c.cf / c._p(at)[1][0]) if fat else {}))      # fat = things close to the lens get at most this much thicker lines
