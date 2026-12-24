"""living_wall: the real lines of a real wall come alive and become the drawing.
Marble veins, brick joints, cracks, wood grain, floor tiles: whatever light lines the place already has. living_wall_bake.py finds them once and lays the wall flat. From then on light runs through the photographed stone itself,
pen lines lie on it to the pixel, and a line can let go of the stone, throw a shadow on it, be mirrored in its polish and swing into another drawing.
    W = lw.Wall('fish')                                   the baked wall (longform/sims/living_wall_fish.py)
    W.cam = lambda T: dict(at=(u, v), to=(x, y), k=156)   its own camera: wall point (u, v) stands at canvas pixel (x, y), 1 unit is k pixels. on=0..1 comes from the wall as filmed to the wall square behind him (he stays as he is: dolly zoom)
    W.light = lambda T: dict(day=, amb=, runs=[...], pools=[...], sat=.35, focus=f(u, v))   what the stone does at reel second T (sat = how much of its own colour it keeps, focus = how bright which place is); None = the footage is left alone
    A = W.spread((u, v))                                  how far every spot is from (u, v) for somebody who may only walk on the lines. runs=[dict(A=A, x=reach, ...)] lights the stone, W.roads(c, A, reach) lays the pen on it, W.route(a, b) is the way from a to b
    with W.relief(c) as R: R.line(P, w, col); R.fill(P)   things that stand on the wall, P = (n, 3) points (u, v, h)
COORDINATES  u right along the wall, v up the wall, h off the wall toward the lens. 1 unit = 100 pixels of the 4K picture. All functions of time are pure: any frame can be drawn alone."""
import contextlib, hashlib, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE + '/../longform',) if p not in sys.path]
import cv2, numpy as np
from numba import njit
import motion as M
from motion import WH, GRN, RED, CARD, cl, ease, lerp, mix
CHALK = (247, 243, 238)                                                     # what a line of the stone turns into when it is lit: the white of the marker, a touch cooler. Never the tan of the stone
LF = M.LF; PPU = 100; REF, PAD = 576, (400, 200)                           # reference frame of the baked wall and how far it was continued (living_wall_bake.gather)
@njit(cache=True, fastmath=True)
def _caps(A, C, n, K):
    """round-ended pieces of line (x0, y0, r0, x1, y1, r1, strength, softness) into a coverage picture; where lines meet the stronger one counts, so nothing doubles"""
    h, w = A.shape
    for i in range(n):
        x0, y0, r0, x1, y1, r1, a, s = C[i, 0] * K - .5, C[i, 1] * K - .5, C[i, 2] * K, C[i, 3] * K - .5, C[i, 4] * K - .5, C[i, 5] * K, C[i, 6], max(1., C[i, 7] * K); r = max(r0, r1) + s; u0, u1, v0, v1 = max(0, int(min(x0, x1) - r)), min(w - 1, int(max(x0, x1) + r) + 1), max(0, int(min(y0, y1) - r)), min(h - 1, int(max(y0, y1) + r) + 1); dx, dy = x1 - x0, y1 - y0; q = dx * dx + dy * dy; q = 1 / q if q > 1e-9 else 0.
        for y in range(v0, v1 + 1):
            for x in range(u0, u1 + 1):
                e = ((x - x0) * dx + (y - y0) * dy) * q; e = 0. if e < 0 else 1. if e > 1 else e; ax, ay = x - x0 - dx * e, y - y0 - dy * e; rr = r0 + (r1 - r0) * e; t = (rr - math.sqrt(ax * ax + ay * ay)) / s + .5
                if t > 0:
                    if rr < .5: t *= rr * 2
                    t = (1. if t > 1 else t) * a
                    if t > A[y, x]: A[y, x] = t
def caps(q, r, a, soft=0., brk=None):
    """a run of points -> pieces of line. brk = True where a new line starts"""
    n = len(q); ok = np.ones(n - 1, bool) if brk is None else ~brk[1:]; a = np.broadcast_to(a, n); r = np.broadcast_to(r, n); s = np.broadcast_to(soft, n); ok = ok & (np.minimum(a[1:], a[:-1]) > .01) & (np.maximum(r[1:], r[:-1]) > .05); i = np.nonzero(ok)[0]; return np.c_[q[i], r[i], q[i + 1], r[i + 1], (a[i] + a[i + 1]) / 2, (s[i] + s[i + 1]) / 2]
def paint(im, C, K, col=WH, amount=1.):
    """pieces of line onto a picture, one colour"""
    if len(C) == 0: return
    A = np.zeros(im.shape[:2], np.float32); _caps(A, np.ascontiguousarray(C, np.float64), len(C), K); y = np.nonzero(A.max(1) > .004)[0]
    if len(y): y0, y1 = y[0], y[-1] + 1; m = (A[y0:y1] * amount)[..., None]; im[y0:y1] = (im[y0:y1] * (1 - m) + np.float32(col) * m + .5).astype(np.uint8)
smooth = lambda x: (lambda x: x * x * (3 - 2 * x))(np.clip(x, 0, 1))
def _tone(sat, cool): L = np.float32((.114, .587, .299)); return np.float32(np.diag((1 + cool, 1., 1 - cool)) @ ((1 - sat) * np.tile(L, (3, 1)) + sat * np.eye(3)))
class Wall:
    def __init__(s, name):
        d = np.load(f'{LF}/sims/lw_{name}.npz'); s.name = name; s.d = {k: d[k] for k in d.files}; s.u0, s.v0, s.u1, s.v1 = s.d['win']; s.mips = {}; s.cam = s.light = None; s.under = []; s._a = {}; st = s.d['start']; s.pts, s.width = s.d['pts'], s.d['width']; s.power = np.repeat(s.d['power'], np.diff(st)); s.brk = np.zeros(len(s.pts), bool); s.brk[st[:-1]] = True; s.id = np.repeat(np.arange(len(st) - 1), np.diff(st)); s.len = np.array([np.hypot(*np.diff(s.pts[a:b], axis=0).T).sum() for a, b in zip(st, st[1:])]); s.tag = str(int(os.path.getmtime(f'{LF}/sims/lw_{name}.npz')))
        if s._room not in M.HOOKS['room']: M.HOOKS['room'].append(s._room)
    # ------------------------------------------------------------ the wall's own camera
    def P(s, T):
        """(u, v, h, 1) -> canvas pixels, 3x4"""
        k_ = round(T * 48000)
        if s._a.get('k') == k_: return s._a['P']
        c = s.cam(T); (u, v), (x, y), k = c['at'], c['to'], c['k']; e = c.get('on', 1.); D = c.get('dist', 21.); ex, ey = c.get('eye', (1080., 2900.)); cu, cv = u - (x - ex) / k, v + (y - ey) / k
        if e >= 1: P = np.array([[k * D, 0, ex], [0, k * D, ey], [0, 0, 1.]]) @ np.array([[1, 0, 0, -cu], [0, -1, 0, cv], [0, 0, -1, D]])
        else:                                                              # on the way: turn, size and place of the anchor each go their own even way
            f = M.SRCF(T); R4 = lambda j: (lambda X: np.array([[X[0, 0], X[0, 1], 4 * X[0, 2]], [X[1, 0], X[1, 1], 4 * X[1, 2]], [0, 0, 1.]]))(M.office().M[int(j)]); S = M.VIEW(T) @ np.linalg.inv(R4(f)) @ R4(REF) @ np.array([[1, 0, -PAD[0]], [0, 1, -PAD[1]], [0, 0, 1.]]); d = s.d; F0 = d['foc'] * S[0, 0]; p0 = (S @ np.array((*d['c'], 1.)))[:2]; R0 = np.c_[d['U'], d['V'], d['N']]; X = np.array((u, v, 0.)); z = R0 @ X + d['A']; q0 = p0 + F0 * z[:2] / z[2]; k0 = F0 / z[2]
            R1 = np.diag([1., -1., -1.]); r, _ = cv2.Rodrigues(R1 @ R0.T); R = cv2.Rodrigues(r * e)[0] @ R0; kk = k0 * (k / k0) ** e; zz = z[2] * (D / z[2]) ** e; q = lerp(q0, np.array((x, y), float), e); pp = lerp(p0, np.array((ex, ey), float), e); Fz = kk * zz; t = zz * np.array((*((q - pp) / Fz), 1.)) - R @ X; P = np.array([[Fz, 0, pp[0]], [0, Fz, pp[1]], [0, 0, 1.]]) @ np.c_[R, t]
        s._a.update(k=k_, P=P); return P
    def px(s, c, X):
        """wall points (u, v) or (u, v, h) -> canvas pixels and pixels per unit there"""
        X = np.asarray(X, float).reshape(len(X), -1); P = s.P(c.T if hasattr(c, 'T') else c); X = np.c_[X, np.zeros(len(X))] if X.shape[1] == 2 else X; q = X @ P[:, :3].T + P[:, 3]; z = np.maximum(q[:, 2], 1e-3); return q[:, :2] / z[:, None], np.linalg.norm(P[0, :3] - P[2, :3] * (P[0, 3] / max(P[2, 3], 1e-9)) * 0) / z
    # ------------------------------------------------------------ light in the stone
    def _tex(s, m):
        if m not in s.mips: q = 1 / m; z = lambda a: a if m == 1 else cv2.resize(a, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); s.mips[m] = tuple(z(s.d[k]) for k in ('day', 'night', 'vein'))
        return s.mips[m]
    def _H(s, T, K, m): P = s.P(T); return np.diag([K, K, 1.]) @ P[:, [0, 1, 3]] @ np.array([[m / PPU, 0, s.u0 + .5 * m / PPU], [0, -m / PPU, s.v1 - .5 * m / PPU], [0, 0, 1.]])
    def _gone(s):
        if 'gone' not in s._a: v = cv2.dilate(cv2.max(s.d['vein'], np.uint8(np.clip((s.d['night'].max(2).astype(np.int16) - 46) * 3, 0, 255))), np.ones((9, 9), np.uint8)); v = cv2.resize(cv2.GaussianBlur(v, (0, 0), 3), s._tex(4)[2].shape[::-1], interpolation=cv2.INTER_AREA); s._a['gone'] = np.uint8(np.clip(v.astype(np.float32) * 1.25, 0, 255) * .86)
        return s._a['gone']
    def _plate(s, T, K):
        """the rebuilt room, carried by the same camera as the wall"""
        import stage; d = s.d; R4 = lambda j: (lambda X: np.array([[X[0, 0], X[0, 1], 4 * X[0, 2]], [X[1, 0], X[1, 1], 4 * X[1, 2]], [0, 0, 1.]]))(M.office().M[int(j)]); Sh = lambda a, b: np.array([[1, 0, a], [0, 1, b], [0, 0, 1.]]); P = s.P(T); G = np.diag([K, K, 1.]) @ P[:, [0, 1, 3]] @ np.linalg.inv(np.array([[d['foc'], 0, d['c'][0]], [0, d['foc'], d['c'][1]], [0, 0, 1.]]) @ np.c_[d['U'], d['V'], d['A']]) @ Sh(*PAD) @ np.linalg.inv(R4(REF)) @ Sh(-stage.ST['ox'], -stage.ST['oy'])
        if 'plate' not in s._a: s._a['plate'] = cv2.resize(cv2.imread(LF + '/room/plate.png'), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        return G @ np.diag([2., 2., 1.])
    def _room(s, bg, x):
        q = s.light(x['T']) if s.light else None
        if q is None: return bg
        T, K = x['T'], x['K']; c = s.cam(T); on = c.get('on', 1.)
        if on <= 0: return bg
        h, w = bg.shape[:2]; k = s.px(T, [c['at']])[1][0] * K / PPU; m = 1 if k > .75 else 2 if k > .375 else 4; day_, night_, vein_ = s._tex(m); H = s._H(T, K, m); warp = lambda im, H=H, bm=cv2.BORDER_REPLICATE: cv2.warpPerspective(im, H, (w, h), flags=cv2.INTER_LINEAR, borderMode=bm); day = q.get('day', 0.); amb = q.get('amb', .5); half = s._tex(2)[2]
        im = warp(night_).astype(np.float32) * amb if day < 1 or q.get('front') else 0.
        if day > 0:
            dy = warp(day_).astype(np.float32) * q.get('sun', 1.)
            if q.get('front'): A, z = q['front']; t = 1 - smooth((z - np.arange(256) / 255. * A['top']) / 1.6); m_ = warp(cv2.LUT(A['near'], np.uint8(t * 255)), s._H(T, K, 4)).astype(np.float32)[..., None] * (day / 255); im = im * (1 - m_) + dy * m_
            else: im = im * (1 - day) + dy * day
        for r in q.get('bare', ()):                                        # where the lines have left the wall the stone is plain
            b = warp(s._gone() if r.get('mask') is None else cv2.multiply(s._gone(), r['mask'][::2, ::2], scale=1 / 255.), s._H(T, K, 4)).astype(np.float32) * (r['a'] / 255.); im = im * (1 - b)[..., None]
        L = np.full((h // 8, w // 8), 1. - q.get('dark', 0.), np.float32); yy, xx = np.mgrid[0:h // 8, 0:w // 8].astype(np.float32) * (8 / K)
        for u, v, r, a in q.get('pools', ()): (a_, b_), kk = (lambda z: (z[0][0], z[1][0]))(s.px(T, [(u, v)])); L += a * np.exp(-((xx - a_) ** 2 + (yy - b_) ** 2) / (2 * (r * kk) ** 2))
        if q.get('fall'): y0, y1, to = q['fall']; L *= 1 - (1 - to) * smooth((yy - y0) / (y1 - y0))
        F_ = 1.
        if q.get('focus'):                                                 # one place to look at: focus(u, v) = how bright the wall is there
            G = np.linalg.inv(np.diag([K, K, 1.]) @ s.P(T)[:, [0, 1, 3]]); X = np.stack([xx * K, yy * K, np.ones_like(xx)], -1) @ G.T; F_ = np.float32(q['focus'](X[..., 0] / X[..., 2], X[..., 1] / X[..., 2])); L = L * F_; F_ = cv2.resize(F_, (w, h), interpolation=cv2.INTER_LINEAR)
        im = im * cv2.resize(np.float32(L), (w, h), interpolation=cv2.INTER_LINEAR)[..., None]; e = float(smooth(on)); im = cv2.transform(np.float32(im), _tone(lerp(1., q.get('sat', .35), e), .03 * e))       # the stone keeps only a breath of its own colour
        for r in q.get('runs', ()):                                        # the light itself: a bright head, a long tail, what stays
            A8, top = r['A']['map'], r['A']['top']; d = np.arange(256) / 255. * top; z = r['x'] - d; head, tail, keep = r.get('head', 1.), r.get('tail', 2.2), r.get('keep', .3); t = np.where(z > 0, smooth(z / .35) * (keep + (head - keep) * np.exp(-np.maximum(z, 0) / tail)), 0.) * r.get('a', 1.); t[-1] = 0
            if r.get('band'): t = np.exp(-(z / r['band']) ** 2) * r.get('a', 1.); t[-1] = 0       # one wave of light at distance x, going either way
            if r.get('till') is not None: t = t * (1 - smooth((r['till'] - d) / 1.2))
            if t.max() < .01: continue
            g = cv2.multiply(cv2.LUT(A8, np.uint8(np.clip(t, 0, 1) * 255)), half, scale=1 / 255.); g = g if r.get('mask') is None else cv2.multiply(g, r['mask'], scale=1 / 255.); g = cv2.warpPerspective(g, s._H(T, K, 2), (w, h), flags=cv2.INTER_LINEAR).astype(np.float32) / 255 * F_; bloom = cv2.resize(cv2.GaussianBlur(cv2.resize(g, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), 16 * K), (w, h), interpolation=cv2.INTER_LINEAR); im = im * (1 - np.minimum(1, g * 1.1))[..., None] + (g * 1.02 + bloom * r.get('bloom', .55))[..., None] * np.float32(r.get('col', CHALK))
        if on < 1:                                                         # beside the stone there is the rest of the room; it goes out while the wall comes up
            e = float(smooth(on)); r = warp(s._a.get('plate') if 'plate' in s._a else (s._plate(T, K), s._a['plate'])[1], s._plate(T, K)).astype(np.float32) * (day + (1 - day) * .10); m_ = np.zeros((s.d['day'].shape[0] // 8, s.d['day'].shape[1] // 8), np.float32); X = lambda u: int((u - s.u0) * PPU / 8); Y = lambda v: int((s.v1 - v) * PPU / 8); m_[Y(10.9):, :] = e; m_[Y(10.9):Y(-3.4), :X(14.9)] = 1; m_ = warp(cv2.GaussianBlur(m_, (0, 0), 1.2), s._H(T, K, 8), cv2.BORDER_REPLICATE)[..., None]; im = r * (1 - m_) + im * m_; a = float(smooth(on / .12)); im = bg * (1 - a) + im * a if a < 1 else im
        return (im.clip(0, 255) + .5).astype(np.uint8)
    # ------------------------------------------------------------ the lines as roads
    def spread(s, o, slow=.045, reach=60.):
        """how far every spot of the wall is from the wall point(s) o when light runs fast in the lines and hardly at all beside them (kept on disk). at(uv) reads it anywhere"""
        o = [o] if np.ndim(o[0]) == 0 else list(o); key = 'sp' + hashlib.md5(repr((s.tag, [tuple(round(float(z), 3) for z in p) for p in o], slow)).encode()).hexdigest()[:10]
        if key not in s._a:
            f = f'{LF}/sims/lw_{s.name}_{key}.npy'; z = 3
            if not os.path.exists(f):
                from skimage.graph import MCP_Geometric; v = cv2.resize(s.d['vein'], None, fx=1 / z, fy=1 / z, interpolation=cv2.INTER_AREA).astype(np.float32) / 255; cost = 1 / (slow + np.clip(v * 1.6, 0, 1)); m = MCP_Geometric(cost, fully_connected=True); g = lambda p: (int((s.v1 - p[1]) * PPU / z), int((p[0] - s.u0) * PPU / z)); D, _ = m.find_costs([g(p) for p in o]); t = f + f'.{os.getpid()}.npy'; np.save(t, np.float32(np.minimum(D * z / PPU, 1e3))); os.replace(t, f)
            D = np.load(f); v = s._tex(2)[2]; top = float(min(reach, np.percentile(D, 99.5))); up = cv2.resize(D, (v.shape[1], v.shape[0]), interpolation=cv2.INTER_LINEAR); s._a[key] = dict(map=np.uint8(np.clip(up / top * 255, 0, 255)), top=top, D=D, z=z); s._a[key]['pts'] = s.at(s._a[key], s.pts); s._a[key]['near'] = s._near(s._a[key]['pts'], top)
        return s._a[key]
    def _near(s, d, top):
        """for the light on the stone between the lines: when the line next to it is reached (quarter size)"""
        from scipy.ndimage import distance_transform_edt; h, w = s._tex(4)[2].shape; ok = s.power > .2; q = s.pts[ok]; m = np.full((h, w), np.inf); x, y = np.clip(((q[:, 0] - s.u0) * PPU / 4).astype(int), 0, w - 1), np.clip(((s.v1 - q[:, 1]) * PPU / 4).astype(int), 0, h - 1); np.minimum.at(m, (y, x), d[ok]); i = distance_transform_edt(~np.isfinite(m), return_distances=False, return_indices=True); return np.uint8(np.clip(cv2.GaussianBlur(np.float32(np.minimum(m[i[0], i[1]], top)), (0, 0), 7) / top * 255, 0, 255))
    def at(s, A, uv): uv = np.asarray(uv, float); n = len(uv); m = -(-n // 1000) * 1000; X = np.pad(np.float32((uv[:, 0] - s.u0) * PPU / A['z'] - .5), (0, m - n)).reshape(-1, 1000); Y = np.pad(np.float32((s.v1 - uv[:, 1]) * PPU / A['z'] - .5), (0, m - n)).reshape(-1, 1000); return cv2.remap(A['D'], X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).ravel()[:n]
    def route(s, a, b, slow=.02, box=None, via=()):
        """the way from a to b on the lines that are really there: (n, 2) points, smoothed like a hand would draw them"""
        key = 'rt' + hashlib.md5(repr((s.tag, a, b, slow, box, via)).encode()).hexdigest()[:10]; f = f'{LF}/sims/lw_{s.name}_{key}.npy'
        if key not in s._a:
            if not os.path.exists(f):
                from skimage.graph import route_through_array; z = 3; v = cv2.resize(s.d['vein'], None, fx=1 / z, fy=1 / z, interpolation=cv2.INTER_AREA).astype(np.float32) / 255; cost = 1 / (slow + np.clip(v * 1.6, 0, 1) ** 1.5); g = lambda p: (int((s.v1 - p[1]) * PPU / z), int((p[0] - s.u0) * PPU / z)); h, w = cost.shape
                if box: k = np.full((h, w), 1e4, np.float32); (y1, x0), (y0, x1) = g(box[:2]), g(box[2:]); k[max(0, y0):y1, max(0, x0):x1] = cost[max(0, y0):y1, max(0, x0):x1]; cost = k
                W_ = [a, *via, b]; p = [q for i, j in zip(W_, W_[1:]) for q in route_through_array(cost, g(i), g(j), fully_connected=True, geometric=True)[0]]; q = np.array(p, float)[:, ::-1] * z / PPU; q = np.c_[s.u0 + q[:, 0] + .5 * z / PPU, s.v1 - q[:, 1] - .5 * z / PPU]; q[0], q[-1] = a, b; n = max(8, int(np.hypot(*np.diff(q, axis=0).T).sum() / .06)); e = np.pad(q, ((8, 8), (0, 0)), 'edge'); g_ = np.hanning(15); g_ /= g_.sum(); q = np.stack([np.convolve(e[:, i], g_, 'same')[8:-8] for i in range(2)], 1); q[0], q[-1] = a, b; L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, L[-1], n); t = f + f'.{os.getpid()}.npy'; np.save(t, np.c_[np.interp(u, L, q[:, 0]), np.interp(u, L, q[:, 1])]); os.replace(t, f)      # (several renderers may start at once)
            s._a[key] = np.load(f)
        return s._a[key]
    def pick(s, lo=.2, least=.3, join=1.3, alone=1.8, inside=None):
        """which branches are worth a pen line: strong and long enough, the weaker pieces that join them, and no crumbs (a group shorter than `alone`). inside(uv) -> bool"""
        p, L, e = s.d['power'], s.len, s.d['ends']; n = len(s.d['nodes']); m = (p > lo) & (L > least)
        for _ in range(3): on = np.zeros(n, bool); on[e[m].ravel()] = True; m = m | (on[e[:, 0]] & on[e[:, 1]] & (L < join) & (p > lo * .55))
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; _, g = connected_components(coo_matrix((np.ones(m.sum()), (e[m, 0], e[m, 1])), shape=(n, n)), directed=False); T = np.bincount(g[e[m, 0]], L[m], minlength=n); m = m & (T[g[e[:, 0]]] > alone); m = m[s.id]; return m if inside is None else m & inside(s.pts)
    def roads(s, c, A, x, sel, a=1., w=(7., 17.), col=CHALK, till=None, late=.5, fade=None):
        """the pen on the veins: everything of sel (from pick) that lies nearer than x. w = thinnest and widest line in canvas pixels, a = how bright (number or one value per point)"""
        d = A['pts']; vis = smooth((x - late - d) / .7) * sel
        if till is not None: vis = vis * (1 - smooth((till - d) / .9))
        i = vis > .02
        if not i.any(): return
        q, k = s.px(c, s.pts); r = np.clip(s.width * k * .95, *w) * (.35 + .65 * vis) / 2; lv = np.clip(.45 + s.power * 1.35, 0, 1) * np.broadcast_to(a, len(q)) * vis; ok = i & (q[:, 0] > -60) & (q[:, 0] < M.W + 60) & (q[:, 1] > -60) & (q[:, 1] < M.H + 60); C = caps(q, r, lv * ok, 0., s.brk); c._do(lambda im: paint(im, C, c.K, col))
    # ------------------------------------------------------------ things that stand on the wall
    lamp = (-2.5, 17., 9.)                                                 # where the light comes from that throws the shadows: high up, a little to the left, like the lamps of the room
    @contextlib.contextmanager
    def relief(s, c, dark=.6, polish=.13, soft=.20, ink=True):
        """collects lines and faces with a height; on leaving, first their shadow falls on the stone, then their mirror image lies in the polish, then they are drawn (ink=False: only shadow and mirror image)"""
        R = Relief(s, c); yield R; R.done(dark, polish, soft, ink)
class Relief:
    def __init__(s, W, c): s.W, s.c, s.L = W, c, []
    def line(s, P, w=14., col=WH, p=1., p0=0., seed=0, cast=True, wob=1.): P = np.asarray(P, float); s.L.append(('l', P if P.shape[1] == 3 else np.c_[P, np.zeros(len(P))], w, col, p, p0, seed, cast, wob))
    def fill(s, P, col=CARD, a=1., cast=True): P = np.asarray(P, float); s.L.append(('f', P if P.shape[1] == 3 else np.c_[P, np.zeros(len(P))], 0, col, a, 0, 0, cast, 0))
    def done(s, dark, polish, soft, ink=True):
        W, c = s.W, s.c; lu, lv, lh = W.lamp; Q, F = [], []
        for t, P, w, col, p, p0, seed, cast, wob in s.L:
            if not cast or P[:, 2].max() < .02: continue
            if t == 'l' and p > p0: n = len(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.linspace(L[-1] * p0, L[-1] * min(1, p), max(3, min(80, int(L[-1] * (p - p0) * 6) + 2))); P = np.stack([np.interp(g, L, P[:, i]) for i in range(3)], 1)
            h = np.clip(P[:, 2:], 0, lh * .8); X = P[:, :2] + (P[:, :2] - (lu, lv)) * h / (lh - h); q, k = W.px(c, X); h = h[:, 0]
            if t == 'l' and p > p0: Q.append(caps(q, np.full(len(q), w * .5) + h * k * soft * .10, np.clip(1.05 - h * .10, .25, 1) * smooth(h / .05 + .4), 6 + h * k * soft))
            elif t == 'f': F.append((q, float(np.clip(1.05 - h.mean() * .10, .25, 1)) * p, 6 + float(h.mean() * k.mean() * soft)))
        if dark > 0 and (Q or F):
            Q = np.concatenate(Q) if Q else np.zeros((0, 8))
            def f(im):
                z = 4 if c.K > .3 else 2 if c.K > .2 else 1; A = np.zeros((im.shape[0] // z, im.shape[1] // z), np.float32); k = c.K / z
                for q, a, sf in F: m = np.zeros_like(A); cv2.fillPoly(m, [np.ascontiguousarray(np.round(q * k * 16).astype(np.int32))], float(a), cv2.LINE_AA, 4); np.maximum(A, cv2.GaussianBlur(m, (0, 0), max(.6, sf * k * .5)), out=A)
                len(Q) and _caps(A, np.ascontiguousarray(Q), len(Q), k); m = 1 - dark * (cv2.resize(A, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR) if z > 1 else A)[..., None]; im[:] = (im * m + .5).astype(np.uint8)
            c._do(f)
        if polish > 0:
            G = [caps((lambda q: q[0])(W.px(c, P * (1, 1, -1))), w * .42, polish * np.clip(1 - P[:, 2] * .09, .2, 1), 5.) for t, P, w, col, p, p0, *_ in s.L if t == 'l' and p > .98 and p0 <= 0 and P[:, 2].max() > .05]
            if G: G = np.concatenate(G); c._do(lambda im: paint(im, G, c.K, WH))
        for t, P, w, col, p, p0, seed, cast, wob in s.L if ink else ():
            q, k = W.px(c, P)
            if t == 'f': c.fill(q, col, p)
            else: c.pen(q, col, w, p, seed, p0, wob)
