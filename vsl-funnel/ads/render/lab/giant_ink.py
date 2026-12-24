"""GIANT INK: a drawn figure of any size that stands in a real, handheld street. He is behind the real roofs, twigs and signs, he holds on to real edges, and above the picture the street goes on. Notes: giant_ink.md, first reel: ../reels_motion/r_more.py
    import giant_ink as G, giant_ink_parts as P; G.install()
    G.street(1, solids=lambda T: [outline, ...], tones=lambda T: [(outline, BGR, by day, in the storm)], lines=lambda T: [([a, b], width, progress)])      how scene 1 of the solved footage is cut (see street())
    G.LIGHT = lambda T: ...                                                        0 = the day as filmed .. 1 = storm light: dark clean sky, sunlit street
    @shot(..., dim=.02)
    def rise(c, t):
        pos, rot, k = G.facing(c.T, (900, 400), 600., 7.6, 100.)                   his eyes at that source pixel, 600 units away, 100 times as big as the parts
        with G.on(c), G.behind(c): G.ink(c, G.body(P.banker(head=(0, .3, 0)), pos=pos, rot=rot, scale=k), w=G.px(c, 600.))        behind everything real
        G.edges(c)                                                                 the pen takes over where the photo ends
        with G.on(c, 'roof', (900, 400), X): ...                                   in front of it, nailed to a real edge
HOW   1 the camera solve (reels_motion/world.py) gives him true far parallax. 2 a sky key with the spill taken out of every twig is his hold-out; plain walls are excluded by their real outlines. 3 pins (../longform/sims/giant_ink_track.py) measure the thing he touches in the picture itself, so fingers do not swim. 4 the photo dissolves upward into one continuous sky, real walls go on in their own colour, in the storm the pen draws their edges. 5 slow(): time runs with the square root of size.
The figure: ../longform/sims/giant_ink_parts.py (Blender builds the parts once, numpy poses them, the pen of blend_ink draws them on flat paper)."""
import contextlib, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../longform', HERE + '/../longform/sims', HERE + '/../reels_motion']
import numpy as np, cv2
from numba import njit
import motion as M, blend_ink as B, giant_ink_parts as P
from motion import ease, lerp, cl, WH, GRN, RED, CARD
RS = .5                                                                     # his own depth buffer is twice as fine as blend_ink's: flat white linen needs clean edges
# ---------------------------------------------------------------- the pen: blend_ink's lines, flat paper
@njit(cache=True)
def _flat(im, m, b, g, r, a):
    h, w = m.shape
    for y in range(h):
        for x in range(w):
            v = m[y, x]
            if v:
                k = a * v / 255.; im[y, x, 0] = np.uint8(im[y, x, 0] * (1 - k) + b * k + .5); im[y, x, 1] = np.uint8(im[y, x, 1] * (1 - k) + g * k + .5); im[y, x, 2] = np.uint8(im[y, x, 2] * (1 - k) + r * k + .5)
def _join(cap, cc, gap=95.):
    """one confident line: the outline of a round thing sometimes loses a few steps where it starts or turns over an edge. Two ends of the same stroke that point at each other are joined"""
    n = len(cap)
    if n < 2: return cap, cc
    cut = np.flatnonzero(np.r_[True, (cap[1:, 7] != cap[:-1, 7]) | (np.abs(cap[1:, 0] - cap[:-1, 3]) + np.abs(cap[1:, 1] - cap[:-1, 4]) > .5)]); end = np.r_[cut[1:], n] - 1; by = {}; add, col = [], []
    for a, b in zip(cut, end): by.setdefault(round(cap[a, 7], 4), []).append((a, b))
    for L in by.values():
        ends = []
        for a, b in L:
            l = np.hypot(cap[a:b + 1, 3] - cap[a:b + 1, 0], cap[a:b + 1, 4] - cap[a:b + 1, 1]).sum()
            if l < 50: continue
            i, j = min(b, a + 3), max(a, b - 3); d0, d1 = cap[a, :2] - cap[i, 3:5], cap[b, 3:5] - cap[j, :2]; ends += [(cap[a, :2], d0 / (np.hypot(*d0) + 1e-6), a, (a, 0)), (cap[b, 3:5], d1 / (np.hypot(*d1) + 1e-6), b, (a, 1))]
        c = sorted((float(np.hypot(*(p[0] - q[0]))), i, j) for i, p in enumerate(ends) for j, q in enumerate(ends[:i])); used = set()
        for g, i, j in c:
            if g > gap: break
            if g < 3 or i in used or j in used: continue
            (p, dp, a, _), (q, dq, b, _) = ends[i], ends[j]; v = (q - p) / g
            if dp @ v < .72 or dq @ -v < .72: continue
            used |= {i, j}; m = max(2, int(g / 12)); u = np.linspace(0, 1, m + 1)[:, None]; h = g * .9; Q = p * (2 * u ** 3 - 3 * u ** 2 + 1) + dp * h * (u ** 3 - 2 * u ** 2 + u) + q * (3 * u ** 2 - 2 * u ** 3) - dq * h * (u ** 3 - u ** 2); r = max(cap[a, 2], cap[a, 5], cap[b, 2], cap[b, 5])
            for k in range(m): add.append((*Q[k], r, *Q[k + 1], r, cap[a, 6], cap[a, 7])); col.append(cc[a])
    return (np.vstack([cap, np.array(add)]), np.r_[cc, np.array(col, cc.dtype)]) if add else (cap, cc)
@njit(cache=True)
def _round(cap, a, b, sig, corner):
    """one visible run of strokes, capsules a..b (end of one = start of the next): its line gets the soft curve of a hand. Real corners (sharper than `corner` radians within a pen's width) stay; ends stay"""
    n = b - a + 2; X = np.empty(n); Y = np.empty(n); L = np.zeros(n)
    for i in range(n - 1): X[i] = cap[a + i, 0]; Y[i] = cap[a + i, 1]
    X[n - 1] = cap[b, 3]; Y[n - 1] = cap[b, 4]
    for i in range(1, n): L[i] = L[i - 1] + math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1])
    tot = L[-1]; sig = min(sig, tot * .05)
    if sig < 1.2: return
    m = int(tot / 3.) + 2; ds = tot / (m - 1); U = np.empty(m); V = np.empty(m); j = 0
    for k in range(m):
        t = min(tot, k * ds)
        while j < n - 2 and L[j + 1] < t: j += 1
        u = (t - L[j]) / max(1e-9, L[j + 1] - L[j]); u = min(1., max(0., u)); U[k] = X[j] + (X[j + 1] - X[j]) * u; V[k] = Y[j] + (Y[j + 1] - Y[j]) * u
    closed = math.hypot(U[0] - U[-1], V[0] - V[-1]) < 2.5; r = max(1, int(6. / ds)); hard = np.zeros(m, np.uint8)
    for k in range(m):
        i0, i1 = k - r, k + r
        if closed: i0, i1 = i0 % (m - 1), i1 % (m - 1)
        elif i0 < 0 or i1 >= m: continue
        x0, y0, x1, y1 = U[k] - U[i0], V[k] - V[i0], U[i1] - U[k], V[i1] - V[k]; c = (x0 * x1 + y0 * y1) / (math.hypot(x0, y0) * math.hypot(x1, y1) + 1e-9)
        if c < math.cos(corner): hard[k] = 1
    d = np.empty(m); far = 1e9                                                 # distance to the nearest corner or loose end
    for k in range(m): far = 0. if hard[k] or (not closed and k == 0) else far + ds; d[k] = far
    if closed:
        for k in range(m): far = 0. if hard[k] else far + ds; d[k] = min(d[k], far)
    far = 1e9
    for q in range(2 if closed else 1):
        for k in range(m - 1, -1, -1): far = 0. if hard[k] or (not closed and k == m - 1) else far + ds; d[k] = min(d[k], far)
    P = np.empty(m); Q = np.empty(m)
    for k in range(m):
        s = min(sig, d[k] * .45); w = int(2.2 * s / ds)
        if w < 1: P[k] = U[k]; Q[k] = V[k]; continue
        sx = sy = sw = 0.
        for i in range(-w, w + 1):
            j = (k + i) % (m - 1) if closed else k + i; g = math.exp(-.5 * (i * ds / s) ** 2); sx += U[j] * g; sy += V[j] * g; sw += g
        P[k] = sx / sw; Q[k] = sy / sw
    for i in range(n):
        t = L[i] / ds; k = min(m - 2, int(t)); u = t - k; x = P[k] * (1 - u) + P[k + 1] * u; y = Q[k] * (1 - u) + Q[k + 1] * u
        if i < n - 1: cap[a + i, 0] = x; cap[a + i, 1] = y
        if i > 0: cap[a + i - 1, 3] = x; cap[a + i - 1, 4] = y
def _soft(cap, sig=26., corner=.75):
    if len(cap) < 3: return cap
    cap = np.ascontiguousarray(cap, dtype=np.float64).copy(); cut = np.flatnonzero(np.r_[True, (cap[1:, 7] != cap[:-1, 7]) | (np.abs(cap[1:, 0] - cap[:-1, 3]) + np.abs(cap[1:, 1] - cap[:-1, 4]) > .5)]); end = np.r_[cut[1:], len(cap)] - 1
    for a, b in zip(cut, end): b - a >= 2 and _round(cap, int(a), int(b), sig, corner)
    return cap
_MEM = {}
def ink(c, items, w=12., key=None, wmin=None, wmax=60., tol=.03, fog=(1e6, 2e6, 1.), lines=True, fill=True):
    """draw blend_ink items in one shared depth with flat paper (item paper = its colour, False = see-through). w = line width in canvas px at the distance of the things (see px())"""
    items = [i for i in items if i is not None]
    if not items: return
    k = (c.T, c.v, key, tuple(c.cp), c.cf, len(items)) if key is not None else None; S = _MEM.get(k) if k else None
    if S is None:
        keep, B.RS = B.RS, RS
        try: S = B.solve(c, items, w, fog=fog, wmin=wmin if wmin else 3.6, wmax=wmax, tol=tol)
        finally: B.RS = keep
        ib = S['ib']; y, x = np.nonzero(ib.max(1) >= 0)[0], np.nonzero(ib.max(0) >= 0)[0]; S['fill'] = []
        if len(y):
            y0, y1, x0, x1 = y[0], y[-1] + 1, x[0], x[-1] + 1; q = ib[y0:y1, x0:x1]; pa = S['pa']; al = np.round(pa[:, 3] * 20) / 20; u, inv = np.unique(np.c_[pa[:, :3], al], axis=0, return_inverse=True); lut = np.r_[inv.ravel(), -1]; ids = lut[q]
            for j, (b, g, r, a) in enumerate(u):
                if a > .02: m = np.uint8(ids == j) * 255; m.any() and S['fill'].append(((x0, y0), m, (b, g, r), a))
        S['cap'], S['cc'] = _join(_soft(S['cap']), S['cc'])
        if k:
            _MEM[k] = S
            while len(_MEM) > 8: _MEM.pop(next(iter(_MEM)))
    def f(im):
        h, wd = im.shape[:2]; z = c.K / RS
        for (x0, y0), m, col, a in S['fill'] if fill else ():
            if abs(z - 1) > 1e-3 or x0 or y0 or m.shape != (h, wd):
                X0, Y0 = max(0, int(x0 * z) - 2), max(0, int(y0 * z) - 2); X1, Y1 = min(wd, int(math.ceil((x0 + m.shape[1]) * z)) + 2), min(h, int(math.ceil((y0 + m.shape[0]) * z)) + 2); m = cv2.warpAffine(m, np.float32([[z, 0, x0 * z - X0 + (z - 1) / 2], [0, z, y0 * z - Y0 + (z - 1) / 2]]), (X1 - X0, Y1 - Y0), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR)
            else: X0 = Y0 = 0; X1, Y1 = wd, h
            m = cv2.GaussianBlur(m, (0, 0), .7); _flat(im[Y0:Y1, X0:X1], m, *(float(min(255., v)) for v in col), float(a))
        lines and B._ink(im, S['cap'], S['cc'], len(S['cap']), S['tab'], np.array(CARD, float), c.K)
    c._do(f); log = getattr(type(c), 'LOG', None)
    if log is not None and len(S['cap'][S['cap'][:, 7] >= 0]):              # flow_meter.py is watching: tell it about every stroke
        q = S['cap'][S['cap'][:, 7] >= 0]; cc = S['cc'][S['cap'][:, 7] >= 0]; cut = np.flatnonzero(np.r_[True, (q[1:, 7] != q[:-1, 7]) | (np.abs(q[1:, 0] - q[:-1, 3]) > .5)]); e = np.r_[cut[1:], len(q)]
        for a, b in zip(cut, e): (l := np.median(q[a:b, 2]) * 2) > 1.5 and log.append(('pen', round(float(q[a, 7]), 3), np.r_[q[a:b, :2], q[b - 1:b, 3:5]], 0., 1., float(l), tuple(S['tab'][cc[a]] * q[a, 6]), c.q is not None))
    return S
def px(c, at_, w=12.):
    """pen width for ink() so that lines come out w canvas px wide on a thing at this place (a world point, or its distance)"""; d = c._p(at_)[1][0] if np.ndim(at_) else at_; return w * d / (M.D * c.cf)
# ---------------------------------------------------------------- him
WHITE = (246., 250., 250.)
def model(name):
    m = B.model(name)
    if name == 'gi_line' and not hasattr(m, 'free'): m.nb[[i for i, p in enumerate(m.cpart) if m.names[p].split('_')[0] in ('shut', 'brow', 'lidline', 'mline')]] = -1; m.free = True      # the strokes of a face never give way to each other
    return m
def verts(name, parts, k=1.): m = model(name); d = dict(parts); return np.concatenate([d[n] for n in m.names]) * k
def body(R, pos=(0, 0, 0), yaw=0., scale=1., rot=None, paper=CARD, white=WHITE, dim=1., p=1., hide=(), only=None, seed=3):
    """his three layers for one ink() call: dark cloth and skin, white (eyes, moustache, linen), loose pen lines. scale = number or (x, y, z). only = fn(part name) -> draw it?"""
    q = R['q']; lid = q['lid']; hide = set(hide)
    for j, n in enumerate('rl'): hide |= {f'{k}_{n}' for k in ('eye', 'pupil', 'lid', 'lidline')} if lid[j] > .9 else {f'shut_{n}'} | ({f'lid_{n}', f'lidline_{n}'} if lid[j] < .03 else set())
    kw = dict(pos=pos, rot=rot if rot is not None else (0, 0, yaw), dim=dim, p=p, seed=seed); paper = tuple(float(v) for v in paper); out = []
    for g, k in (('dark', dict(paper=paper, pc={k: paper for k in ('tie', 'knot', 'pupil_l', 'pupil_r')})), ('white', dict(paper=white, pc={k: tuple(int(v) for v in white) for k in ('must_l', 'must_r', 'eye_l', 'eye_r', 'cuff_l', 'cuff_r', 'collar_l', 'collar_r', 'hanky')})), ('line', dict(pc=dict(mline_l=paper, mline_r=paper)))):
        n = 'gi_' + g; h = hide if only is None else hide | {q for q in B.model(n).names if not only(q)}; out.append(B.item(n, verts=verts(n, R[g], scale), hide=h, **k, **kw))
    return out
def slow(size): """how much slower a thing `size` times as big as us moves"""; return math.sqrt(size)
# ---------------------------------------------------------------- the real street: what is sky, what is solid, what goes on above the picture
SETS = {}; LIGHT = lambda T: 0.; FADE = 420.                                 # FADE: canvas px over which the top of the photo dissolves
def street(run, b0=78., b1=238., solids=None, notsky=None, lines=None, fade=None, floor=30., tones=None):
    """how one scene of the solved footage is cut. b0, b1: the sky key on the blue channel (a clear or cloudy sky is 250 and more, wood, leaves and brick are under 90, so in between is the true share of sky in a twig). Nothing below the horizon + floor (source px) is sky.
    notsky(T) = outlines (source px 3840x2160) of pale walls and glass the key would take for sky; solids(T) = outlines that also hide him above the picture (let them run far up);
    lines(T) = [(points in source px from inside the picture upward, width, progress 0..1)]: real edges the pen carries on; tones(T) = [(outline, BGR, share by day, share in the storm)], far things first: above the picture a wall goes on as that wall, in its own colour and in the light of the sky beside it (nothing given = a shade darker than the sky)"""; SETS[run] = dict(b0=b0, b1=b1, solids=solids, notsky=notsky, lines=lines, fade=fade, floor=floor, tones=tones)
def _world(): import world; return world.get()
def _set(T): return SETS.get(int(_world().runs[M.SRCF(T)]), {})
def horizon(T): W = _world(); f = M.SRCF(T); e = -W.cam(f)[0].T @ W.cam(f)[1]; d = W.cam(f)[0].T @ np.array((0, 1., 0)); d[2] = 0; return float(W.src(T, e + d / np.linalg.norm(d) * 5000)[0][0, 1])
_K = {}
def _src(T):
    """share of sky, the place without the sky's light in its edges, and the sky alone, for this frame at the size of the footage"""
    O = M.office(); im = getattr(O, 'im', None)
    if im is None: return None
    k = (M.SRCF(T), im.shape[1], float(im[::97, ::89].sum()))
    if _K.get('k') == k: return _K['v']
    s = _set(T); h, w = im.shape[:2]; z = w / 3840; x = im.astype(np.float32); a = np.clip((x[..., 0] - s.get('b0', 78.)) / (s.get('b1', 238.) - s.get('b0', 78.)), 0, 1); m = np.zeros((h, w), np.uint8); hy = (horizon(T) - s.get('floor', 30.)) * z
    for p in [p for f in (s.get('notsky'), s.get('solids')) if f for p in f(T)]: cv2.fillPoly(m, [np.round(np.clip(np.float32(p), -9000, 9000) * z * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    a = a * (1 - cv2.GaussianBlur(m, (0, 0), 5. * z * 2).astype(np.float32) / 255) * np.clip((hy - np.arange(h, dtype=np.float32)) / (70 * z) + 1, 0, 1)[:, None]
    q = (max(8, w // 16), max(8, h // 16)); hard = np.clip((a - .93) / .07, 0, 1); n = cv2.GaussianBlur(cv2.resize(hard, q, interpolation=cv2.INTER_AREA), (0, 0), 2.) + 1e-4; S = cv2.GaussianBlur(cv2.resize(x * hard[..., None], q, interpolation=cv2.INTER_AREA), (0, 0), 2.) / n[..., None]; wide = cv2.GaussianBlur(n, (0, 0), 9.) + 1e-4; S2 = cv2.GaussianBlur(S * n[..., None], (0, 0), 9.) / wide[..., None]; t = np.clip(n * 8, 0, 1)[..., None]; far_ = np.clip(wide * 40, 0, 1)[..., None]; mean = (S * n[..., None]).sum((0, 1)) / n.sum() if n.max() > .01 else np.float32((250, 215, 175)); S2 = S2 * far_ + mean * (1 - far_); S = cv2.resize(S * t + S2 * (1 - t), (w, h), interpolation=cv2.INTER_CUBIC)      # where there is no sky far and wide: the average of what there is
    P0 = np.clip((x - a[..., None] * S) / np.maximum(1 - a, .1)[..., None], 0, 255); t = np.clip((a - .7) / .25, 0, 1)[..., None]; P0 = P0 * (1 - t) + np.float32((58, 68, 84)) * t; _K['k'], _K['v'] = k, (a, P0, S, im); _C.clear(); return _K['v']
_C = {}
def _up(T, K, size):
    """canvas maps of this moment: far = where something far away may be seen, place = how much of the photo's solid things is there, y0 = top of the photo"""
    k = (round(T, 5), K)
    if k in _C: return _C[k]
    w, h = size; v = M.VIEW(T); s = _set(T); y0 = v[1, 2] * K; r = _src(T); yy = np.arange(h, dtype=np.float32); F = np.clip((yy - y0) / ((s.get('fade') or FADE) * K), 0, 1); F = (F * F * (3 - 2 * F))[:, None]; sol = np.zeros((h, w), np.uint8)
    if s.get('solids'):
        for p in s['solids'](T): q = (np.float32(p) * v[0, 0] + np.float32(v[:2, 2])) * K; cv2.fillPoly(sol, [np.round(np.clip(q, -9000, 9000) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    sol = cv2.GaussianBlur(sol, (0, 0), max(.4, 3.2 * K)).astype(np.float32) / 255
    lay = None
    if s.get('tones') and y0 > -300 * K:
        H_ = int(min(h, max(1, y0 + ((s.get('fade') or FADE) + 40) * K))); lay = np.zeros((H_, w, 3), np.uint8); sh = np.zeros((H_, w, 3), np.uint8)
        for p, col, a, b in s['tones'](T): q = [np.round(np.clip((np.float32(p) * v[0, 0] + np.float32(v[:2, 2])) * K, -9000, 9000) * 16).astype(np.int32)]; cv2.fillPoly(lay, q, tuple(float(x) for x in col), cv2.LINE_AA, 4); cv2.fillPoly(sh, q, (a * 255, b * 255, 0), cv2.LINE_AA, 4)
        sg = max(.4, 2.6 * K); lay, sh = cv2.GaussianBlur(lay, (0, 0), sg), cv2.GaussianBlur(sh, (0, 0), sg)
    if r is None: a = np.ones((h, w), np.float32); A = None
    else: q = 3840 / r[0].shape[1]; A = np.diag([K, K, 1.]) @ v @ np.diag([q, q, 1.]); a = cv2.warpAffine(r[0], np.float32(A[:2]), (w, h), flags=cv2.INTER_AREA if A[0, 0] < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=1.)
    place = (1 - a) * F; far = np.clip(1 - np.maximum(place, sol), 0, 1); _C[k] = dict(far=far.astype(np.float32), place=place.astype(np.float32), sol=sol, y0=y0, A=A, F=F, lay=None if lay is None else (lay, sh)); return _C[k]
DUSK = [(-20, (150, 178, 205)), (0, (150, 172, 200)), (6, (158, 152, 156)), (14, (140, 112, 92)), (26, (104, 74, 48)), (42, (66, 43, 26)), (62, (36, 23, 14)), (90, (24, 15, 9))]     # the storm sky by height above the horizon (degrees), BGR
def dusk(el): e = [a for a, _ in DUSK]; return np.stack([np.interp(el, e, [c[k] for _, c in DUSK]) for k in range(3)], -1).astype(np.float32)
def height(T, K, h):
    """degrees above the horizon for every canvas row (middle column)"""
    W = _world(); v = M.VIEW(T); r = np.arange(0, h + 16, 16); y = (r / K - v[1, 2]) / v[1, 1]; f, cy = W.K[W.runs[M.SRCF(T)]][0] * 4, 1080.; e = []
    for q in y: d = W.ray(T, (1920, float(np.clip(q, -1500, 3500))))[1]; e.append(math.degrees(math.asin(d[2] / np.linalg.norm(d))))
    return np.interp(np.arange(h), r, e)
def set_(img, ctx):
    """the finishing pass (HOOKS['room']): the real street under one clean sky, dissolving upward"""
    T, K, (w, h) = ctx['T'], ctx['K'], ctx['size']; r = _src(T)
    if r is None or M.WIDE(T) <= 0 and LIGHT(T) <= .003: return img
    d = float(LIGHT(T)); u = _up(T, K, (w, h)); a0, P0, S, im = r; A = np.float32(u['A'][:2]); fl = cv2.INTER_AREA if A[0, 0] < 1 else cv2.INTER_CUBIC; y0 = u['y0']
    pre = cv2.warpAffine(P0 * (1 - a0[..., None]), A, (w, h), flags=cv2.INTER_AREA if A[0, 0] < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); al = np.maximum(cv2.warpAffine(1 - a0, A, (w, h), flags=cv2.INTER_AREA if A[0, 0] < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 1e-3)[..., None]; pl = np.clip(pre / al, 0, 255)
    if d > 0: g = pl / 255.; pl = pl * (1 - .8 * d) + (g * g * .34 + g * .055) * 510. * .8 * d
    X = np.zeros((h, w, 3), np.float32)
    if d < 1:                                                               # the day: the filmed sky, and above it the same blue going deeper
        day = cv2.warpAffine(im.astype(np.float32) * a0[..., None] + S * (1 - a0[..., None]), A, (w, h), flags=cv2.INTER_AREA if A[0, 0] < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if y0 > 0: n = int(min(h, y0 + 2)); row = S[:max(2, S.shape[0] // 40)].mean(0)[None]; row = cv2.warpAffine(np.repeat(row, 2, 0), np.float32([[A[0, 0], 0, A[0, 2]], [0, 1, 0]]), (w, 1), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); row = cv2.GaussianBlur(row, (0, 0), w * .12); t = np.clip((y0 - np.arange(n + int(90 * K))) / (1900 * K), 0, 1)[:, None, None].astype(np.float32); top = row * (1 - t * np.float32((.34, .46, .62))); m = np.clip((np.arange(len(top)) - y0 + 20 * K) / (110 * K), 0, 1)[:, None, None].astype(np.float32); e = min(h, len(top)); day[:e] = top[:e] * (1 - m[:e]) + day[:e] * m[:e]
        X += day * (1 - d)
    if d > 0: X += dusk(height(T, K, h))[:, None] * d
    if u['sol'].any(): X = X * (1 - u['sol'][..., None] * (1 - u['F'][..., None]) * (.10 + .26 * d))        # the drawn part of the building is a shade darker than the sky behind it
    if u['lay'] is not None:                                                # and has its own colour as long as there is light
        lay, sh = u['lay']; n = len(lay); t = np.clip((y0 - np.arange(n, dtype=np.float32)) / (1900 * K), 0, 1)[:, None, None]; q = (sh[..., :1] * (1 - d) ** 1.3 + sh[..., 1:2] * d) * (1 / 255.); g = lay / 255.; E = lay * (1 - .8 * d) + (g * g * .34 + g * .055) * 510. * .8 * d; X[:n] = X[:n] * (1 - q) + E * (1 - t * np.float32((.30, .38, .46))) * q
    m = u['place'][..., None]; o = X * (1 - m) + pl * m; o += np.random.default_rng(M.SRCF(T)).normal(0, 1.25, (h, w, 1)).astype(np.float32) * (1 - .8 * m); return o.clip(0, 255).astype(np.uint8)
def install():
    if set_ not in M.HOOKS['room']: M.HOOKS['room'].append(set_)
@contextlib.contextmanager
def behind(c, soft=1.):
    """drawn far away: real roofs, twigs, signs and walls hold the ink out. soft < 1 lets some of the thin twigs go (a face stays readable)"""
    keep, q = c.q, []; c.q = q; yield; c.q = keep; T = c.T
    def f(im):
        b = im.copy(); [g(b, *a) for g, a in q]; u = _up(T, im.shape[1] / M.W, (im.shape[1], im.shape[0])); m = u['far']
        if soft < 1: m = np.maximum(m, (1 - soft) * (1 - u['sol']) * (u['place'] < 2))
        im[:] = cv2.blendLinear(b, im, m, 1 - m)
    c._do(f)
def edges(c):
    """the pen takes over where the photo ends"""
    s = _set(c.T); v = M.VIEW(c.T)
    if s.get('lines') and v[1, 2] > 0:
        for i, (q, w, p) in enumerate(s['lines'](c.T)): q = np.float64(q) * v[0, 0] + v[:2, 2]; p > 0 and c.pen(q, WH, w, p, seed=70 + i)
# ---------------------------------------------------------------- pins: contact
_P = {}
class Pin:
    """a real thing followed to the pixel (giant_ink_track.py). at(T, points of the reference frame) -> source px now"""
    def __init__(s, name): d = np.load(f'{M.LF}/sims/gi_pin_{name}.npz'); s.f0, s.H, s.cc, s.ref = int(d['f0']), d['H'], d['cc'], int(d['ref'])
    def h(s, T, f=None): f = M.SRCF(T) if f is None else f; return s.H[int(np.clip(f - s.f0, 0, len(s.H) - 1))]
    def at(s, T, p, f=None): q = np.c_[np.asarray(p, float).reshape(-1, 2), np.ones(np.size(p) // 2)] @ s.h(T, f).T; return q[:, :2] / q[:, 2:]
def pin(name):
    if name not in _P: _P[name] = Pin(name)
    return _P[name]
@contextlib.contextmanager
def on(c, name=None, p=None, X=None):
    """draw in world units (world.py). With a pin: X = the 3D point that belongs to pixel p of the pin's reference frame; whatever is drawn near it sticks to the real thing"""
    W = _world()
    with W.on(c):
        if name: q = pin(name).at(c.T, p)[0] - W.src(c.T, X)[0][0]; s = M.VIEW(c.T)[0, 0]; c.pp = (c.pp[0] + q[0] * s, c.pp[1] + q[1] * s)
        yield W
def away(T, p, D):
    """a world point D units off along the line of sight through source pixel p at second T, and the turn that makes a figure there face the lens"""
    e, d = _world().ray(T, p); d = d / np.linalg.norm(d); return e + d * D, -math.atan2(d[0], d[1])
def facing(T, p, D, z, sc, tip=0., turn=0., roll=0.):
    """(place, turn, scale) for a figure bent over us: its point (0, 0, z) appears at source pixel p of second T, D units off, square to the line of sight. High above the picture a wide lens would stretch him like taffy: the scale takes that out.
    tip > 0 leans him toward us, turn / roll twist him"""
    W = _world(); e, d = W.ray(T, p); d = d / np.linalg.norm(d); r = np.cross(d, (0, 0, 1.)); r /= np.linalg.norm(r); u = np.cross(r, d); a = W.cam(M.SRCF(T))[0].T @ np.array((0, 1., 0)); q = float(np.clip(d @ a, .3, 1.)); R = np.stack([r, d, u], 1) @ P.rz(turn) @ P.rx(tip) @ P.ry(roll); k = np.array((q, q, q * q)) * sc; return e + d * D - R @ (np.array((0, 0, z)) * k), R, k
def between(A, C, u):
    """from one facing() to another: he walks or leans from here to there in the world and is nailed down again when he arrives"""
    if u <= 0: return A
    if u >= 1: return C
    U, _, Vt = np.linalg.svd(A[1] * (1 - u) + C[1] * u); return A[0] * (1 - u) + C[0] * u, U @ Vt, A[2] * (1 - u) + C[2] * u
def reach(T, at_, x, y, yb):
    """the point of his body space, yb in front of him (-2 = two head widths / 2 toward us), that shows at canvas (x, y) now: where to put a hand"""
    pos, R, k = at_; W = _world(); v = M.VIEW(max(0., T)); e, d = W.ray(T, ((x - v[0, 2]) / v[0, 0], (y - v[1, 2]) / v[1, 1])); e, d = (e - pos) @ R / k, d @ R / k; return e + d * ((yb - e[1]) / d[1])
def space(at_, P_): pos, R, k = at_; return pos + (np.asarray(P_, float) * k) @ R.T      # body space -> world
# ---------------------------------------------------------------- the small customer: the bench's own stick figure, drawn flat to the lens in world units
G0 = dict(head=(0, .87), neck=(0, .74), hip=(0, .42), el=(.13, .60), hl=(.17, .46), er=(-.13, .60), hr=(-.17, .46), kl=(.06, .21), fl=(.08, 0), kr=(-.06, .21), fr=(-.08, 0), look=(0, 0), mouth=.0, smile=.3, brow=0., tie=1.)
def guy(c, o, k, J=None, w=11, col=WH, R=None, p=1., paper=CARD, seed=31, ax=None):
    """a little man k units tall at world point o. J = joints (x right, z up, 1 = his height) that differ from G0; ax = (right, up) unit vectors if he does not stand square to the lens. returns fn((x, z)) -> world point"""
    q = {**G0, **(J or {})}; W = _world(); a, u = ax if ax is not None else (W.cam(M.SRCF(c.T))[0].T @ np.array((1., 0, 0)), W.cam(M.SRCF(c.T))[0].T @ np.array((0, 0, 1.))); f = lambda z, y=0.: np.asarray(o, float) + np.asarray(z, float).reshape(-1, 2) @ np.stack([a, u]) * k; s = lambda P_, n=14: f(P.curve(np.array(P_, float), n)); L = lambda P_, ww=1., pp=p, cc=col, sd=0: c.pen(c.px(P_), cc, w * ww, pp, seed + sd)
    n, h = np.array(q['neck'], float), np.array(q['hip'], float); d = (h - n) / (np.linalg.norm(h - n) + 1e-9); x = np.array((-d[1], d[0]))
    for i, j in ((q['kl'], q['fl']), (q['kr'], q['fr'])): L(s([h, i, j]), sd=1 + (i is q['kr']))
    b = s([n - x * .035, n + d * .05 - x * .085, n * .4 + h * .6 - x * .085, h - x * .075, h + x * .075, n * .4 + h * .6 + x * .085, n + d * .05 + x * .085, n + x * .035], 26)
    if p > .4: c.fill(c.px(b), paper)
    L(np.vstack([b, b[:1]]), sd=3)
    if q['tie']: L(f([n + d * .03, n + d * .2]), .8, sd=4)
    for i, j in ((q['el'], q['hl']), (q['er'], q['hr'])): L(s([n + d * .035, i, j]), sd=5 + (i is q['er']))
    H = np.array(q['head'], float); t = np.linspace(0, 2 * math.pi, 25); r = .125; ring = f(np.stack([H[0] + r * np.cos(t + 2), H[1] + r * 1.06 * np.sin(t + 2)], 1)); p > .4 and c.fill(c.px(ring), paper); L(ring, sd=7); up = (H - n) / (np.linalg.norm(H - n) + 1e-9); rt = np.array((up[1], -up[0])); lk = np.array(q['look'], float) * .045; E = H + rt * lk[0] + up * (lk[1] + .015); dot = c.scale(f(H)[0]) * 200 * k
    if p >= 1:
        for g in (-1, 1): m = E + rt * g * .042; c.fill(c.px(f(np.stack([m[0] + .016 * np.cos(t), m[1] + .021 * np.sin(t)], 1))), col); q['brow'] and L(f([E + rt * g * .025 + up * (.055 + .02 * q['brow']), E + rt * g * .075 + up * (.055 - .015 * q['brow'])]), .55, sd=8 + g)
        m = E - up * .062; o_ = q['mouth']
        if o_ > .05: L(f(np.stack([m + rt * .034 * math.cos(a_) * (1 - .3 * o_) + up * .040 * o_ * math.sin(a_) for a_ in t])), .6, sd=11)
        else: L(f(np.stack([m + rt * v * .038 + up * q['smile'] * .022 * (v * v - .5) for v in np.linspace(-1, 1, 7)])), .6, sd=11)
    return f
def sheet(c, f, at_, size, tilt=0., w=9, fill=WHITE, lines=3, col=CARD, seed=55):
    """a letter in his hand: f = what guy() returned"""
    x, z = at_; a, b = size; r = np.array([[math.cos(tilt), -math.sin(tilt)], [math.sin(tilt), math.cos(tilt)]]); q = f(np.array([(-a, -b), (a, -b), (a, b), (-a, b)]) / 2 @ r.T + (x, z)); s = c.px(q); c.fill(s, fill)
    for i in range(lines): u = .24 + .52 * i / max(1, lines - 1); c.pen([s[3] * (1 - u) * .84 + s[0] * u * .84 + (s[2] * (1 - u) + s[1] * u) * .16, (s[3] * (1 - u) + s[0] * u) * (.16 if i < lines - 1 else .5) + (s[2] * (1 - u) + s[1] * u) * (.84 if i < lines - 1 else .5)], col, w * .6, 1, seed + i)
    c.outline(s, WH, w * .5, 1., seed)
