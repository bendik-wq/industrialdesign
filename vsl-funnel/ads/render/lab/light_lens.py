"""light_lens: the drawings really exist in his room. Import it in a reel or act (`import light_lens as LL`); it plugs itself into motion.HOOKS and does nothing on frames that do not use it.

Every surface of the office is a plane we know in 3D, every drawing sits at a known depth and his outline is known in every frame. So shadows, shafts and reflections are not painted, they are projected: one light + one
flat object + one wall = one 3x3 matrix. That is why it is exact (shadows break over the pillar where they should), soft in the right places (sharp near the wall, wide far from it), and costs milliseconds.

IN A SHOT  (c = Canvas, positions in room units, y into the room, y<0 = in front of him)
  LL.light(c, pos, r, col, a, size=.4, him=True, spot=None, haze=0)   a lamp that casts shadows: of him, and of everything drawn inside LL.layer(cast=...). size = how big the bulb is (bigger = softer shadows)
                                                                     spot = (target point, half angle in degrees[, softness]);  haze = how much the air shows the beam. It is cut by his outline and by the drawings
  with LL.layer(c, y=2., cast=1.): c.say(...)                          a sheet of ink at depth y. cast = it throws a shadow. blur = px at 4K (else taken from LL.lens). R = the sheet is turned. mirror = z of a dark floor it is mirrored in
                                                                     reach = the light stops there (a lamp inside a thought bubble stays inside it)
  LL.dim(c, .5)                                                        everything the lamp does not reach gets darker: shadows twice as black
  LL.lens(c, y, a=.35)                                                focus distance and aperture for the rest of the shot: layers and the room go soft with true circles of confusion. He is never touched
  LL.house(c, far=1, mid=1, near=1)                                   the office's own lights in three banks (1 = daylight as filmed). Use in a dim=1 shot. LL.clunk(t, t_off) gives a lamp's real switch-off curve
  LL.level(c, z, col, p)                                              a laser level: one height marked on every real surface it meets. z = metres in the room, see LL.wall().z_of
  W = LL.wall(c, 'pillar'); W.px(u, z)                                 draw ON a real surface: u -1..1 across it, z up it, returns frame pixels for c.pen / c.words / c.fill
  LL.board(c, 'pillar', p)                                            that surface becomes a blackboard (p = how far)
  LL.trail(c, fn, t, span, w, col)                                    long exposure of a moving light, fn(time) -> room point;   LL.echo(c, draw, t, span, n) the same for a whole drawing: draw(c, time)
  LL.run(c, pts, p, col, w, lamp=.5)                                  a line drawn by light: a hot point travels, the ink cools behind it, and the room is lit from where it really is
"""
import contextlib, math
import cv2, numpy as np
import motion as M
from motion import ease, lerp, cl, LW, LH
DEEP = 1.35                                                                   # for light the room is a little deeper than its photo says, so the ceiling clears drawings that stand far back
WARM = (214, 236, 255); FD = 2800.; SG = (0., 1.4, 3.6, 9., 22.)                                 # a white lamp; focal length in frame pixels; softness steps of a shadow (px at 270 wide)
sm3 = lambda x: (lambda x: x * x * (3 - 2 * x))(np.clip(x, 0, 1))
# ---- the room as planes: n . P = 1 in the drawings' own camera space (x right, y down, z away), outline in frame pixels
_P = {}
def planes(T, oy=0., op=0.):
    k = (round(T, 4), round(oy, 5), round(op, 5))
    if k in _P: return _P[k]
    import room as RM; O = _office(); st = M.room_state(T); L = M.lit(T); f = M.SRCF(T); V = M.VIEWR(T) if M.VERT else np.eye(3)
    F2 = V @ np.diag([4., 4., 1.]) @ O.pose(f); R = RM.Ry((st['yaw'] + .34 * oy) * L) @ RM.Rx((st['pitch'] + .34 * op) * L); piv = np.array((0, .4, 17.)); t0 = piv - R @ piv - np.array((st['side'] * L, 0, st['dolly'] * L)); iv = RM.KI @ np.linalg.inv(F2) @ np.array([[FD, 0, M.W / 2], [0, FD, M.H / 2], [0, 0, 1.]]); o = []
    for l in O.L:
        u = RM.ez((st['peel'] * 1.45 - l['o'] * .95) / .5); G = np.eye(3); g = np.zeros(3); al = 1.
        if u > 0: G = RM.Ry(l['tn'][0] * u) @ RM.Rx(l['tn'][1] * u); g = l['c'] - G @ l['c'] + l['mv'] * u ** 1.4; al = 1 - RM.ez((u - .55) / .45)
        if al <= .01: continue
        A = R @ G + np.outer(R @ g + t0, l['n']); q = F2 @ RM.KC @ A @ RM.KI @ np.vstack([l['poly'].T, np.ones(len(l['poly']))]); o.append(dict(name=l['name'], n=np.linalg.solve(A.T, l['n']) @ iv / DEEP, poly=(q[:2] / q[2]).T, al=al))
    if len(_P) > 24: _P.clear()
    _P[k] = o; return o
def _office():
    """remember the plain picture of the empty room each time the engine renders it (its colours are what our lamps light up)"""
    O = M.office()
    if not hasattr(O, 'll'):
        f = O.ll_view = O.view; O.ll = {}
        def view(*a, **k):
            r = f(*a, **k)
            if not k.get('buf', True): O.ll = {k.get('size'): r[0]}
            return r
        O.view = view
    return O
def _dir(c, v): d = (np.asarray(v, float) @ c.oR.T) @ c.cr.T; return np.array((d[0], -d[2], d[1]))
# ---- calls from a shot
def light(c, pos, r=6., col=WARM, a=1., size=.4, him=True, spot=None, haze=0., steps=18, cast=True, reach=0.):
    if a <= .004: return
    _office(); p = c.cam3(pos); s = None
    if spot: d = c.cam3(spot[0]) - p; s = (d / (np.linalg.norm(d) + 1e-6), math.cos(math.radians(spot[1])), math.cos(math.radians(spot[1] * (1 - (spot[2] if len(spot) > 2 else .35)))))
    c.fx.append(('ll_lamp', dict(p=p, r=r, col=col, a=a, size=size, him=him, spot=s, haze=haze, steps=steps, cast=cast, reach=reach)))
def lens(c, y, a=.35): c.ll = (float(c.cam3((0, y, 0))[2]), a); c.fx.append(('ll_lens', *c.ll))
def coc(c, y): """radius of the blur disc in frame pixels for something at depth y"""; z = float(c.cam3((0, y, 0))[2]); q = getattr(c, 'll', None); return 0. if q is None else q[1] * abs(1 / q[0] - 1 / max(z, 1.)) * FD * .5 * D_
D_ = 1.6
def house(c, far=1., mid=1., near=1., a=1.): _office(); c.fx.append(('ll_house', (far * a, mid * a, near * a)))
def clunk(t, off, tail=.11): """1 while a lamp is on; at `off` it drops in two frames and the filament cools"""; x = t - off; return 1. if x <= 0 else (1 - .72 * cl(x / .07)) * math.exp(-max(0, x - .03) / tail)
def click(t, on, tail=.16): """0, then a lamp warming up from `on`"""; x = t - on; return 0. if x <= 0 else 1 - math.exp(-x / tail) * (1 + .15 * math.sin(x * 26))
def dim(c, a=.5): """the rest of the room gets darker, so that the one lamp of this shot throws a really dark shadow (0 = as it is, 1 = black without the lamp)"""; a > .01 and (_office(), c.fx.append(('ll_dim', a)))
def board(c, name, p=1., tone=(40, 46, 41)): p > .01 and (_office(), c.fx.append(('ll_board', name, p, tone)))
def gloss(c, a=.5): """the ink is mirrored softly in the painted pillar and the shiny counters"""; a > .01 and c.fx.append(('ll_gloss', a))
def _rgba(q, c, K, size):
    """what a list of strokes looks like on its own: colour (already times alpha) and alpha, both uint8"""
    k0 = c.K; c.K = K; b, w = np.zeros((size[1], size[0], 3), np.uint8), np.full((size[1], size[0], 3), 255, np.uint8)
    try:
        for f, a in q: f(b, *a); f(w, *a)
    finally: c.K = k0
    return b, 255 - cv2.subtract(w, b)[..., 1]
def _disc(r): n = int(math.ceil(r)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype(np.float32); return k / k.sum()
@contextlib.contextmanager
def layer(c, y=0., cast=0., blur=None, R=None, at=None, a=1., mirror=None, gain=1.):
    keep = c.q; q = c.q = []
    try: yield
    finally: c.q = keep
    p = c.cam3(at if at is not None else (0, y, 0)); m = np.array((0, 0, 1.)) if R is None else _dir(c, np.asarray(R) @ np.array((0, 1., 0))); m = m if m[2] > 0 else -m; rad = coc(c, y if at is None else at[1]) if blur is None else blur
    if cast > .01 and c.K < .13 and a > .02: _office(); b, al = _rgba(q, c, c.K * HI, (LW * HI, LH * HI)); al.any() and c.fx.append(('ll_cast', cv2.convertScaleAbs(al, alpha=cast * a), m, float(m @ p), al))
    fl = None if mirror is None else float(c.px((0, y if at is None else at[1], mirror))[0][1])
    def comp(im):
        r = rad * c.K; h, w = im.shape[:2]
        if fl is not None: _sheet(im, q, c, max(2.5 * c.K / .25, r), .30 * a, fl)
        if r < .7 and a > .995:
            for f, g in q: f(im, *g)
        else: _sheet(im, q, c, r, a, None, gain)
    c._do(comp)
@contextlib.contextmanager
def ghost(c, y=0., a=1., at=None):
    """an object nobody sees: only its shadow falls into the room. A tiny shop can throw the shadow of a tower. for holes that let light through draw with LL.cut()"""
    keep = c.q; q = c.q = []
    try: yield
    finally: c.q = keep
    if c.K < .13 and a > .01: _office(); p = c.cam3(at if at is not None else (0, y, 0)); b, al = _rgba(q, c, c.K * HI, (LW * HI, LH * HI)); al.any() and c.fx.append(('ll_cast', cv2.convertScaleAbs(al, alpha=a), np.array((0, 0, 1.)), float(p[2]), al * 0))
def cut(c, polys, col=M.CARD):
    """a filled shape with holes: polys = [outline, hole, hole ...] in frame pixels"""
    c._do(lambda im: cv2.fillPoly(im, [np.round(np.asarray(q) * c.K * 16).astype(np.int32) for q in polys], col, cv2.LINE_AA, 4))
def decal(c, tex, quad, col=M.WH, a=1.):
    """an alpha picture (uint8) laid on four frame-pixel corners tl tr br bl: a piece of lettering, a slice of it, a stamp"""
    if a <= .01: return
    q = np.float32(quad)
    def f(im):
        z = q * c.K; x0, y0 = np.maximum(np.floor(z.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(z.max(0)).astype(int) + 2, (im.shape[1], im.shape[0]))
        if x1 - x0 < 3 or y1 - y0 < 3: return
        t = tex; s = max(np.hypot(*(z[1] - z[0])) / t.shape[1], np.hypot(*(z[3] - z[0])) / t.shape[0]) * 1.25; t = cv2.resize(t, None, fx=max(s, 2.5 / t.shape[1]), fy=max(s, 2.5 / t.shape[0]), interpolation=cv2.INTER_AREA) if s < .95 else t; h, w = t.shape
        A = cv2.warpPerspective(t, cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), z - np.float32([x0, y0])), (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] * (a / 255); r = im[y0:y1, x0:x1]; r[:] = (r * (1 - A) + np.float32(col) * A + .5).astype(np.uint8)
    c._do(f)
def _sheet(im, q, c, r, a, flip=None, gain=1.):
    h, w = im.shape[:2]; s = min(1., 4.5 / max(r, 1e-3)); s = 1. if s > .8 else .5 if s > .4 else .25 if s > .2 else .125; n = (max(8, int(w * s)), max(8, int(h * s))); b, al = _rgba(q, c, c.K * s, n); ys, xs = np.nonzero(al.max(1))[0], np.nonzero(al.max(0))[0]
    if not len(ys): return
    pd = int(r * s) + 3; y0, y1, x0, x1 = max(0, ys[0] - pd), min(n[1], ys[-1] + pd + 1), max(0, xs[0] - pd), min(n[0], xs[-1] + pd + 1); f = np.dstack([b[y0:y1, x0:x1].astype(np.float32) / 255, al[y0:y1, x0:x1].astype(np.float32) / 255]); f[..., :3] *= f[..., :3]
    if r * s > .6: f = cv2.copyMakeBorder(f, pd, pd, pd, pd, cv2.BORDER_CONSTANT); f = cv2.filter2D(f, -1, _disc(r * s), borderType=cv2.BORDER_REPLICATE)[pd:-pd, pd:-pd]
    if flip is not None:                                                        # the same drawing upside down in a dark floor, fading with distance
        Y = flip * c.K * s; f = f[::-1]; y0, y1 = int(round(2 * Y)) - y1, int(round(2 * Y)) - y0; t = max(0, int(Y) - y0); f = f[t:]; y0 += t
        if y0 >= n[1] or not len(f): return
        f = f[:n[1] - y0]; y1 = y0 + len(f); f = f * np.float32(np.exp(-(np.arange(len(f)) + y0 - Y) / (260 * c.K * s)))[:, None, None]
    X0, X1, Y0, Y1 = (int(round(v / s)) for v in (x0, x1, y0, y1)); X1, Y1 = min(X1, w), min(Y1, h)
    if X1 <= X0 or Y1 <= Y0: return
    f = cv2.resize(f, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_LINEAR) if s < 1 else f[:Y1 - Y0, :X1 - X0]; g = im[Y0:Y1, X0:X1].astype(np.float32) / 255; g = g * g * (1 - f[..., 3:] * a) + f[..., :3] * (a * gain); im[Y0:Y1, X0:X1] = cv2.convertScaleAbs(cv2.sqrt(cv2.max(g, 0.)), alpha=255)
LIN = (np.arange(256, dtype=np.float32) / 255) ** 2; _max3 = lambda a: (lambda q: cv2.max(cv2.max(q[0], q[1]), q[2]))(cv2.split(a))
def _add(im, acc, gain=1.):
    """add light to a picture in linear light; acc = float (h', w', 3), any size"""
    h, w = im.shape[:2]; m = np.uint8(cv2.resize(_max3(acc), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA) > 1e-4); x, y, a, b = cv2.boundingRect(m)
    if not a: return
    if w > 720 and acc.shape[1] < w and gain == 1.:                              # big picture: work out the added light at half size, add the difference
        sm = cv2.resize(im, (w // 2, h // 2), interpolation=cv2.INTER_AREA); o = sm.copy(); _add(sm, acc); im[:] = cv2.add(im, cv2.resize(cv2.subtract(sm, o), (w, h), interpolation=cv2.INTER_LINEAR)); return
    s = w / acc.shape[1]; y0, y1, x0, x1 = max(0, y * 4 - 4), (y + b) * 4 + 5, max(0, x * 4 - 4), (x + a) * 4 + 5; q = acc[y0:y1, x0:x1]; Y0, X0 = int(y0 * s), int(x0 * s); q = q if s == 1 else cv2.resize(q, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR); q = q[:h - Y0, :w - X0]; r = im[Y0:Y0 + q.shape[0], X0:X0 + q.shape[1]]; r[:] = cv2.convertScaleAbs(cv2.sqrt(cv2.scaleAdd(q, gain, cv2.LUT(r, LIN))), alpha=255)
def trail(c, fn, t, span=.6, w=14, col=M.WH, a=1., n=36, t0=None, pw=1.3):
    """light painting: where a light has been during the last `span` seconds, thinning and cooling"""
    u = np.linspace(0, 1, n); tt = t - span * u; tt = tt if t0 is None else np.maximum(tt, t0); P = np.array([fn(x) for x in tt], float); q, y = c._p(P); k = np.clip(M.D / y, .12, 2.5)
    if np.hypot(*np.ptp(q, axis=0)) < 6: return
    def f(im):
        s = .5 if c.K > .13 else 1.; h, w_ = im.shape[:2]; b = np.zeros((int(h * s), int(w_ * s), 3), np.float32); K = c.K * s
        for i in range(n - 1, 0, -1): e = (1 - u[i]) ** pw; cv2.line(b, *(tuple(int(v * K * 16) for v in q[j]) for j in (i, i - 1)), tuple(float((v / 255) ** 2 * e) for v in col), max(1, round(w * k[i] * (1 - .75 * u[i]) * K)), cv2.LINE_AA, 4)
        _add(im, cv2.GaussianBlur(b, (0, 0), .8), a)
    c._do(f)
def echo(c, draw, t, span=.5, n=12, a=.55, pw=1.2, t0=None):
    """long exposure of a whole drawing: draw(c, time) n times over the last `span` seconds, added up as light"""
    n = n if c.K > .13 else 4; L = []; keep = c.q; tips = list(c.tips); fx = list(c.fx)
    for k in range(1, n + 1):
        x = t - span * k / n
        if t0 is not None and x < t0: continue
        c.q = []; draw(c, x); L.append(((1 - k / (n + 1)) ** pw, c.q))
    c.q = keep; c.tips[:] = tips; c.fx[:] = fx
    if not L: return
    def f(im):
        s = .25 if c.K > .24 else 1.; h, w = im.shape[:2]; acc = np.zeros((int(h * s), int(w * s), 3), np.float32); k0 = c.K; c.K = k0 * s
        try:
            for e, q in L:
                b = np.zeros(acc.shape, np.uint8)
                for g, z in q: g(b, *z)
                b = b.astype(np.float32) / 255; acc += b * b * (e / len(L) ** .6)
        finally: c.K = k0
        _add(im, acc, a)
    c._do(f)
def run(c, pts, p, col=M.WH, w=15, tail=.22, lamp=.5, r=4., size=.3, seed=None, him=True, haze=0., ink=True):
    """a line drawn by a travelling light. returns the room point where the light is"""
    P = np.asarray(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at_ = lambda u: np.array([np.interp(cl(u) * L[-1], L, P[:, i]) for i in range(3)]); ink and c.path(P, col, w, cl(p), seed=seed)
    if 0 < p < 1 + tail:
        e = min(1, p * 8) * (1 - ease((p - 1) / tail) if p > 1 else 1); trail(c, lambda x: at_(min(1, p) - (1 - x) * tail * 1.0), 1., 1., w * 1.5, tuple(min(255, v * .35 + 165) for v in col), 1.3 * e, 24); lamp and light(c, at_(p) - (0, .5, 0), r, tuple(v * .5 + 120 for v in col), lamp * e, size, him, haze=haze)
    return at_(p)
# ---- drawing on the room itself
class Wall:
    def __init__(s, c, name): s.c = c; s.l = next(p for p in planes(c.T, c.oy, c.op_) if p['name'] == name); p = s.l['poly']; s.p = p; m = p.mean(0); s.z0 = 1 / (s.l['n'] @ np.array(((m[0] - M.W / 2) / FD, (m[1] - M.H / 2) / FD, 1.))); s.k = M.D / s.z0
    def edges(s, y):
        x = []
        for a, b in zip(s.p, np.roll(s.p, -1, 0)):
            if (a[1] - y) * (b[1] - y) < 0: x.append(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]))
        return (min(x), max(x)) if len(x) > 1 else (0., 0.)
    def px(s, u, z): """frame pixel of a mark u (-1..1) across the surface at height z (same units and heights as a drawing at depth 0)"""; y = M.H / 2 - z * M.Z; a, b = s.edges(y); return np.array(((a + b) / 2 + u * (b - a) / 2, y))
    def rect(s, u0, z0, u1, z1): return [s.px(u0, z1), s.px(u1, z1), s.px(u1, z0), s.px(u0, z0)]
    def room(s, u, z): """the same mark as a room point, for a lamp or a shadow"""; q = s.px(u, z); k = s.z0 - .15; return np.array(((q[0] - M.W / 2) / FD * k, k - M.D, -(q[1] - M.H / 2) / FD * k))
def wall(c, name): return Wall(c, name)
def level(c, y, col=M.WH, w=9, p=1., a=1., only=None):
    """a level line at true height y (units above the lens, in the room's own scale) on every surface it really meets: it steps at the pillar and climbs with the ceiling. returns the drawn pieces [(name, p0, p1)] in frame pixels"""
    L = planes(c.T, c.oy, c.op_); o = []; X = np.arange(0, M.W + 1, 24.)
    for i, l in enumerate(L):
        if only and l['name'] not in only: continue
        n = l['n']; b = n[1] + 1 / y                                             # P.y = -y  ->  ray.y + y (n . ray) = 0
        rx = (X - M.W / 2) / FD; ry = -y * (n[0] * rx + n[2]) / (1 + y * n[1]); q = np.stack([X, ry * FD + M.H / 2], 1); ok = np.array([cv2.pointPolygonTest(np.float32(l['poly']), (float(a_), float(b_)), False) >= 0 and not any(cv2.pointPolygonTest(np.float32(f['poly']), (float(a_), float(b_)), False) >= 0 for f in L[i + 1:]) for a_, b_ in q]); j = np.flatnonzero(ok)
        if len(j) > 1:
            for s in np.split(j, np.flatnonzero(np.diff(j) > 1) + 1):
                if len(s) > 1: o.append((l['name'], q[s[0]], q[s[-1]]))
    o.sort(key=lambda z: z[1][0]); tot = M.W
    for i, (nm, p0, p1) in enumerate(o): u = cl((p * tot - p0[0]) / max(1., p1[0] - p0[0])); c.pen([p0, p0 + (p1 - p0) * .5, p1], tuple(v * a for v in col), w, u, seed=70 + i, wob=.4)
    return o
# ---- finishing: room
_DAY = {}
def _day(O, PL, f, size, V):
    """the office by day at full size (400 ms). The camera is on a tripod: while every corner of the set stays within a quarter of a pixel the last one is used again"""
    q = np.concatenate([l['poly'] for l in PL]) * (size[0] / M.W); o = _DAY.get(size)
    if o is None or o[0].shape != q.shape or np.abs(o[0] - q).max() > .25: _DAY[size] = o = (q, O.ll_view(f, buf=False, size=size, V=V)[0])
    return o[1]
def _cam_sway(ctx): cy = [f for f in ctx['fx'] if f[0] == 'cam']; return max([f[1] for f in cy] or [0.], key=abs), max([f[2] for f in cy] or [0.], key=abs)
_G = {}
def _grid(n, w, h):
    """viewing rays on a w x h grid"""
    if (w, h) not in _G: y, x = np.mgrid[0:h, 0:w].astype(np.float32); _G[w, h] = ((x + .5) / w * M.W / FD - M.W / 2 / FD, (y + .5) / h * M.H / FD - M.H / 2 / FD)
    return _G[w, h]
class _Casters:
    """everything that can stand in a light's way: flat sheets with softer and softer copies"""
    def __init__(s, ctx):
        s.L = []; him = cv2.resize(ctx['matte'], (LW * HI, LH * HI), interpolation=cv2.INTER_AREA); s.L.append(dict(k='him', m=np.array((0, 0, 1.)), d=M.D, a=[np.clip(him * 255, 0, 255).astype(np.uint8)], b=cv2.BORDER_REPLICATE))
        for f in ctx['fx']:
            if f[0] == 'll_cast': s.L.append(dict(k='ink', m=f[2], d=f[3], a=[f[1]], b=cv2.BORDER_CONSTANT))
    def soft(s, q, i):
        """copy i of an outline. 0 and 1 are kept at 540 x 960, the softer ones at 270 x 480 and blurred from an even smaller one"""
        while len(q['a']) <= i:
            j = len(q['a']); a = q['a'][-1]; g = math.sqrt(SG[j] ** 2 - SG[j - 1] ** 2)
            if j < 2: a = cv2.GaussianBlur(a, (0, 0), g * HI, borderType=cv2.BORDER_REPLICATE)
            else: k = 1 if j == 2 else .5 if j == 3 else .25; n = (int(LW * k), int(LH * k)); a = cv2.resize(cv2.GaussianBlur(cv2.resize(a, n, interpolation=cv2.INTER_AREA), (0, 0), g * k, borderType=cv2.BORDER_REPLICATE), (LW, LH), interpolation=cv2.INTER_LINEAR)
            q['a'].append(a)
        return q['a'][i]
    def air(s, q, i):
        v = q.setdefault('v', {})
        if i not in v: a = s.soft(q, i); v[i] = cv2.resize(a, (LW, LH), interpolation=cv2.INTER_AREA) if a.shape[1] > LW else a
        return v[i]
HI = 2                                                                         # outlines that cast shadows are kept at 540 x 960: a lamp close by magnifies them
KH = np.array([[FD / 8 * HI, 0, LW * HI / 2 - .5], [0, FD / 8 * HI, LH * HI / 2 - .5], [0, 0, 1.]])
KM = np.array([[FD / 8, 0, LW / 2 - .5], [0, FD / 8, LH / 2 - .5], [0, 0, 1.]])
def _under(p, PL, g=2.4):
    """a lamp that travels up to the ceiling glides along under it instead of going through (which would switch the ceiling off in one frame)"""
    for l in PL:
        if l['name'][:7] == 'ceiling': k = np.linalg.norm(l['n']); d = (1 - l['n'] @ p) / k; e = d if d > 2 * g else g + max(0., d) ** 2 / (4 * g); p = p - l['n'] / k * (e - d)
    return p
def _light_on_planes(ctx, PL, lamp, cast, sw, sh, vals=None):
    """how much of a lamp reaches every visible point of the room: float32 (sh, sw). vals(P, n) instead of a lamp for other per-surface maps"""
    acc = np.zeros((sh, sw), np.float32); Ki = np.array([[M.W / sw / FD, 0, (.5 * M.W / sw - M.W / 2) / FD], [0, M.H / sh / FD, (.5 * M.H / sh - M.H / 2) / FD], [0, 0, 1.]]); g = 8; gw, gh = sw // g + 2, sh // g + 2
    for l in PL:
        q = l['poly'] * (sw / M.W); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, (sw, sh))
        if x1 - x0 < 2 or y1 - y0 < 2: continue
        w, h = int(x1 - x0), int(y1 - y0); m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round((q - (x0, y0)) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) * (l['al'] / 255)
        cw, ch = max(2, w // g), max(2, h // g); X, Y = np.meshgrid(np.linspace(x0 + w / cw / 2, x1 - w / cw / 2, cw, dtype=np.float32), np.linspace(y0 + h / ch / 2, y1 - h / ch / 2, ch, dtype=np.float32)); rx, ry = X * np.float32(Ki[0, 0]) + np.float32(Ki[0, 2]), Y * np.float32(Ki[1, 1]) + np.float32(Ki[1, 2]); n = l['n']; Zp = 1 / np.maximum(n[0] * rx + n[1] * ry + n[2], 1e-3); Zp = np.minimum(Zp, 120.).astype(np.float32); up = lambda a: cv2.resize(np.float32(a), (w, h), interpolation=cv2.INTER_LINEAR)
        if vals is not None: v = up(vals(rx * Zp, ry * Zp, Zp, l)); r = acc[y0:y1, x0:x1]; r[:] = cv2.blendLinear(v, r.copy(), m, 1 - m); continue
        Lp = lamp['p']; dx, dy, dz = Lp[0] - rx * Zp, Lp[1] - ry * Zp, Lp[2] - Zp; d2 = dx * dx + dy * dy + dz * dz + 1e-3; d1 = np.sqrt(d2); nn = -n / np.linalg.norm(n); nl = np.clip((nn[0] * dx + nn[1] * dy + nn[2] * dz) / d1, 0, 1); E = (.05 + .95 * nl) / (1 + d2 / (lamp['r'] ** 2))
        if lamp.get('flat'): E = np.ones_like(E)
        if lamp.get('reach'): E = E * (1 - sm3((d1 - lamp['reach']) / (.12 * lamp['reach']) + .5))
        if lamp['spot'] is not None: ax, c0, c1 = lamp['spot']; E = E * sm3((-(dx * ax[0] + dy * ax[1] + dz * ax[2]) / d1 - c0) / (c1 - c0))
        r = acc[y0:y1, x0:x1]
        if E.max() < .004: r[:] = r * (1 - m); continue
        v = up(E)
        for q in cast.L:
            if q['k'] == 'him' and not lamp['him'] or q['k'] == 'ink' and not lamp['cast']: continue
            mo, d = q['m'], q['d']; mL = mo @ Lp; k_ = 1. if q['k'] == 'ink' else float(sm3((d - mL - .1) / 3.)); mP = mo[0] * rx * Zp + mo[1] * ry * Zp + mo[2] * Zp; t = (d - mP) / np.where(np.abs(mL - mP) < 1e-3, 1e-3, mL - mP); ok = sm3(t / .03) * (t < .995)
            if k_ < .01 or not ok.any(): continue                               # (he is not a paper doll: as a light walks past his side his shadow thins out, it does not switch off)
            Qz = np.maximum(Zp + t * (Lp[2] - Zp), 1.); s = np.clip(lamp['size'] * t * (FD / 8) / Qz, 0, SG[-1]); lv = np.interp(s, SG, np.arange(len(SG))); see = ok > .05; a, b = int(np.floor(lv[see].min())), int(np.ceil(lv[see].max())); A = (mL - d) * np.eye(3) - np.outer(Lp, mo - d * n); H = A @ Ki @ np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.]]); sh_ = None
            for i in range(a, b + 1):
                al_ = cast.soft(q, i); z = cv2.warpPerspective(al_, (KH if al_.shape[1] > LW else KM) @ H, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=q['b']).astype(np.float32); z = z if a == b else z * up(np.clip(1 - np.abs(lv - i), 0, 1)); sh_ = z if sh_ is None else sh_ + z
            v = v * np.maximum(1 - sh_ * up(ok) * (k_ / 255.), 0)
        r[:] = cv2.blendLinear(v, r.copy(), m, 1 - m)
    return acc
_NB = {}
def _boardtex(w, h):
    if (w, h) not in _NB: g = np.random.default_rng(8); q = sum(cv2.resize(g.random((max(2, h // a), max(2, w // b))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * k for a, b, k in ((160, 40, .5), (40, 160, .3), (9, 60, .2))); _NB[w, h] = np.float32(.72 + .56 * (q - q.min()) / np.ptp(q))[..., None]
    return _NB[w, h]
def on_room(bg, ctx):
    fx = ctx['fx']; my = [f for f in fx if f[0][:3] == 'll_']
    if not my: return bg
    w, h = ctx['size']; s = max(1, max(w, h) // 960); sw, sh = w // s, h // s; O = _office(); T, L = ctx['T'], ctx['L']; PL = planes(T, *_cam_sway(ctx)); alb = O.ll.get((sw, sh))
    if alb is None or not PL: return bg
    lamps = [f[1] for f in my if f[0] == 'll_lamp']; hs = [f[1] for f in my if f[0] == 'll_house']; cast = ctx['ll_cast'] = _Casters(ctx); al = cv2.LUT(alb, LIN); k = max([f[1] for f in my if f[0] == 'll_dim'] or [0.]) * L; bg = cv2.convertScaleAbs(bg, alpha=1 - k) if k > .01 else bg
    for _, name, p, tone in (f for f in my if f[0] == 'll_board'):              # one real surface turns into a blackboard, from the bottom up
        for l in PL:
            if l['name'] != name: continue
            q = np.round(l['poly'] * (sw / M.W) * 16).astype(np.int32); m = np.zeros((sh, sw), np.uint8); cv2.fillPoly(m, [q], 255, cv2.LINE_AA, 4)
            for f in PL[PL.index(l) + 1:]: cv2.fillPoly(m, [np.round(f['poly'] * (sw / M.W) * 16).astype(np.int32)], 0, cv2.LINE_AA, 4)
            e = np.clip((p * 1.25 - 1 + np.linspace(0, 1, sh)[:, None] - .12 * _boardtex(sw, sh)[..., 0]) / .05, 0, 1); m = np.float32(m * (e / 255))[..., None]; c = np.float32(tone) / 255 * _boardtex(sw, sh); al = al * (1 - m) + c * c * 2.4 * m; b = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]; bt = c * 255 * .62; bt = bt if s == 1 else cv2.resize(bt, (w, h)); bg = (bg * (1 - b) + bt * b).astype(np.uint8)
    if lamps or hs:
        if lamps:
            E = [np.zeros((sh, sw), np.float32) for _ in range(3)]
            for q in lamps:
                q = q if q['spot'] is not None else dict(q, p=_under(q['p'], PL)); v = _light_on_planes(ctx, PL, q, cast, sw, sh); k = q['a'] * L
                for i in range(3): cv2.scaleAdd(v, k * float(LIN[int(q['col'][i])]), E[i], E[i])
            k = 1.5 / (1 + cv2.max(cv2.max(E[0], E[1]), E[2]) * .25); E = cv2.merge([cv2.multiply(e, k) for e in E]); lin = cv2.multiply(al + .008, E)
            o = bg if s == 1 else cv2.resize(bg, (sw, sh), interpolation=cv2.INTER_AREA); n = cv2.convertScaleAbs(cv2.sqrt(cv2.add(cv2.LUT(o, LIN), lin)), alpha=255); bg = n if s == 1 else cv2.add(bg, cv2.resize(cv2.subtract(n, o), (w, h), interpolation=cv2.INTER_LINEAR))
        if hs:                                                                  # the office's own lights, in three banks from the back wall to the ceiling over his head
            f3 = np.max(hs, 0); val = lambda X, Y, Z, l: (lambda a, b: a * f3[0] + (1 - a) * (1 - b) * f3[1] + (1 - a) * b * f3[2])(sm3((Z / DEEP - 19.6) / 3.), sm3((16.6 - Z / DEEP) / 2.6)); g = _light_on_planes(ctx, PL, None, None, sw, sh, val); day = O.ll.get((w, h)) if s == 1 else _day(O, PL, M.SRCF(T), (w, h), ctx['view'])
            for f in my:                                                        # by day a drawing takes light away instead of giving it
                if f[0] == 'll_sun' and g.max() > .02: g *= 1 - f[1]['a'] * (1 - _light_on_planes(ctx, PL, dict(f[1], r=1e4, flat=True), cast, sw, sh))
            g = cv2.sqrt(cv2.min(cv2.max(g, 0.), 1.)); g = g if s == 1 else cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR); bg = cv2.blendLinear(day, bg, g, 1 - g)
    for f in my:
        if f[0] == 'll_gloss': bg = _gloss(bg, ctx, PL, f[1])
    f = [f for f in my if f[0] == 'll_lens']
    if f: bg = _roomfocus(bg, ctx, *f[-1][1:])
    return bg
def sun(c, pos, a=.6, size=1.2): """daylight has a direction: drawings (and he) shade the real walls. use with house()"""; a > .01 and c.fx.append(('ll_sun', dict(p=c.cam3(pos), a=a, size=size, him=True, cast=True, spot=None, col=WARM)))
GL = dict(pillar=(.5, 3.), cabinet=(.8, 1.4), low_wall=(.8, 1.4), windows_l=(1., .8), windows_r=(1., .8), floor=(.7, 2.))
def _gloss(bg, ctx, PL, a):
    """the drawings mirrored in the real surfaces: reflect the ink's plane through the wall, one matrix each"""
    I = np.clip(ctx['light'], 0, 255).astype(np.uint8); h, w = bg.shape[:2]; acc = np.zeros((LH, LW, 3), np.uint8); Ki = np.linalg.inv(KM); d = M.D + 1.5
    for i, l in enumerate(PL):
        if l['name'] not in GL: continue
        mk = np.zeros((LH, LW), np.uint8); cv2.fillPoly(mk, [np.round(l['poly'] / 8 * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); [cv2.fillPoly(mk, [np.round(f['poly'] / 8 * 16).astype(np.int32)], 0, cv2.LINE_AA, 4) for f in PL[i + 1:]]
        x, y, ww, hh = cv2.boundingRect(mk)
        if ww * hh < 60: continue
        r, bl = GL[l['name']]; n = l['n']; k = 1 / np.linalg.norm(n); N = n * k; m = np.array((0, 0, 1.)) - 2 * N[2] * N; d_ = d - 2 * k * N[2]      # Q = Q' - 2 (N.Q' - k) N  ->  Q.z = d  is the plane m . Q' = d - 2 k N.z
        Hh = np.eye(3) - 2 * np.outer(N, N - k * m / d_); z = cv2.warpPerspective(I, KM @ Hh @ Ki @ np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]]), (ww, hh), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); z = cv2.GaussianBlur(z, (0, 0), bl * 1.2, sigmaY=bl * 3); acc[y:y + hh, x:x + ww] = cv2.add(acc[y:y + hh, x:x + ww], cv2.multiply(z, cv2.merge([mk[y:y + hh, x:x + ww]] * 3), scale=r * a * .5 / 255))
    return cv2.add(bg, cv2.resize(acc, (w, h), interpolation=cv2.INTER_LINEAR)) if acc.any() else bg
def _roomfocus(bg, ctx, zf, A):
    """the empty room through the same lens: three soft copies mixed by true distance"""
    h, w = bg.shape[:2]; s = max(1, w // 540); q = bg if s == 1 else cv2.resize(bg, (w // s, h // s), interpolation=cv2.INTER_AREA); D = cv2.GaussianBlur(ctx['depth'] * DEEP, (0, 0), 1.5); r = np.minimum(A * np.abs(1 / zf - 1 / np.minimum(D, 80)) * FD * .5 * D_ / 4, 16) * L_(ctx); S = (0., 2.5, 7., 16.); P = [q] + [None] * 3; f = q
    for i in (1, 2, 3): z = 1 if i == 1 else 2 if i == 2 else 4; t = cv2.resize(q, None, fx=1 / z, fy=1 / z, interpolation=cv2.INTER_AREA) if z > 1 else q; t = cv2.filter2D(t, -1, _disc(S[i] / z)); P[i] = cv2.resize(t, (q.shape[1], q.shape[0]), interpolation=cv2.INTER_LINEAR) if z > 1 else t
    lv = cv2.resize(np.interp(r, S, np.arange(4)).astype(np.float32), (q.shape[1], q.shape[0]), interpolation=cv2.INTER_LINEAR); o = P[3]
    for i in (2, 1, 0): m = np.clip(lv - i, 0, 1); o = cv2.blendLinear(o, P[i], m, 1 - m)
    if s == 1: return o
    m = np.clip(cv2.resize(lv, (w, h), interpolation=cv2.INTER_LINEAR) * 2, 0, 1); return cv2.blendLinear(cv2.resize(o, (w, h), interpolation=cv2.INTER_LINEAR), bg, m, 1 - m)
L_ = lambda ctx: ctx['L']
# ---- finishing: the air (behind him, over the ink)
def on_ink(bg, ctx):
    H_ = [f[1] for f in ctx['fx'] if f[0] == 'll_lamp' and f[1]['haze'] > .01]
    if not H_: return bg
    cast = ctx.get('ll_cast') or _Casters(ctx); gw, gh = LW // 2, LH // 2; rx, ry = _grid(0, gw, gh); Dp = cv2.resize(ctx['depth'], (gw, gh), interpolation=cv2.INTER_AREA) * DEEP; acc = np.zeros((gh, gw, 3), np.float32); ink = [(q['d'] / max(q['m'][2], .2), cv2.resize(cast.air(q, 1), (gw, gh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255) for q in cast.L if q['k'] == 'ink']
    for q in H_:
        Lp = q['p']; n = q['steps']; z0, z1 = max(6., Lp[2] - 9), min(52., Lp[2] + 16)
        if q['spot'] is not None: rl = min(15., q['reach'] * 1.1 or 15.); R_ = rl * math.sqrt(max(1e-4, 1 / q['spot'][1] ** 2 - 1)); e_ = rl * q['spot'][0][2]; z0, z1 = max(6., Lp[2] - R_ + min(0, e_)), min(52., Lp[2] + R_ + max(0, e_))      # only the slices the beam can reach
        u = np.linspace(-1, 1, n) if q['spot'] is not None else np.linspace(-.8, 1, n); bend = np.sinh(3.4 * u) / math.sinh(3.4); S = Lp[2] + np.where(u < 0, (Lp[2] - z0) * bend / (1. if q['spot'] is not None else .5), (z1 - Lp[2]) * bend); dS = np.gradient(S); tot = np.zeros((gh, gw), np.float32); wh = np.sqrt(rx * rx + ry * ry + 1)
        for s, ds in zip(S, dS):                                                # slices of air, thin ones near the lamp where the beam is narrow
            dx, dy, dz = rx * s - Lp[0], ry * s - Lp[1], s - Lp[2]; d2 = dx * dx + dy * dy + dz * dz + .6; f = np.minimum(1, np.clip((Dp - s) / ds + .5, 0, 1)) / (1 + d2 / (q['r'] ** 2)) / (1 + .10 * d2 if q['spot'] is None else .10 + .125 * (d2 - .58))       # a beam is brightest where it leaves the lamp
            if q['spot'] is not None: ax, c0, c1 = q['spot']; f = f * sm3(((dx * ax[0] + dy * ax[1] + dz * ax[2]) / np.sqrt(d2 - .58) - c0) / (c1 - c0)) * 1.5
            if q['reach']: f = f * (1 - sm3((np.sqrt(d2) - q['reach']) / (.12 * q['reach']) + .5))
            for o in cast.L:                                                    # what stands between this slice of air and the lamp leaves a dark shaft in it
                if o['k'] == 'him' and not q['him'] or o['k'] == 'ink' and not q['cast']: continue
                zq = o['d'] / max(o['m'][2], .2); t = (zq - s) / (Lp[2] - s) if abs(Lp[2] - s) > 1e-3 else -1
                if not 0 < t < .99: continue
                k = (1 - t) * s / zq; g = FD / 16; bx, by = t * Lp[0] / zq * g, t * Lp[1] / zq * g; sg = max(q['size'] * t * (FD / 8) / zq, ds * t * np.hypot(Lp[0], Lp[1]) / zq * 20 * .35); i = int(np.clip(np.interp(sg, SG, np.arange(len(SG))) + .5, 1, 4)); mq = cast.air(o, i)
                # mask pixel = centre + 2 (k (p - centre) + b)
                k_ = 1. if o['k'] == 'ink' else float(sm3((zq - Lp[2] - .1) / 3.)) if Lp[2] < zq else float(sm3((Lp[2] - zq - .1) / 3.)); f = f * (1 - k_ * cv2.warpAffine(mq, np.float32([[2 * k, 0, LW / 2 - .5 + 2 * (bx - k * (gw / 2 - .5))], [0, 2 * k, LH / 2 - .5 + 2 * (by - k * (gh / 2 - .5))]]), (gw, gh), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=o['b']).astype(np.float32) / 255)
            for zq, a in ink:
                if s > zq: f = f * (1 - a)
            tot += f * ds
        tot *= wh * q['haze'] * q['a'] * .10 * ctx['L']; acc += tot[..., None] * np.float32([LIN[int(v)] for v in q['col']])
    acc = cv2.GaussianBlur(acc, (0, 0), 1.3); acc = acc / (1 + _max3(acc)[..., None] * .8); bg = bg.copy(); _add(bg, cv2.resize(acc, (LW * 2, LH * 2), interpolation=cv2.INTER_CUBIC).clip(0)); return bg
if on_room not in M.HOOKS['room']: M.HOOKS['room'].append(on_room); M.HOOKS['ink'].append(on_ink)
