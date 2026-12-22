"""Motion engine for the marker style. Blender (or plain maths) supplies the choreography, the pen draws it, the room is the stage and he stands in the middle of it.

COORDINATES   px: 3840x2160 frame pixels.   room: units of 200 px at depth 0, x right, z up, y back into the room (y=0 is just behind him, y<0 comes toward the lens). (0,0,0) = centre of frame.
A SHOT        @shot(t0, t1)  def name(c, t): ...      t = seconds since t0; it is called once per frame and must be a pure function of t (no state).
LAYERS        everything is drawn behind him, unless inside   with c.front(): ...   (then it passes in front of him; keep it off his face).
"""
import contextlib, hashlib, json, math, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../depth']
LF = os.environ.get('LF', '.'); F = 24000 / 1001; W, H, Z, D = 3840, 2160, 200., 14.
WH, GRN, RED, CARD = (248, 252, 252), (128, 226, 70), (62, 74, 255), (19, 15, 12)      # BGR, the only colours: white = the thing, green = yes/money/gain, red = no/loss, card = dark paper
SHOTS, PUSH = [], []
def shot(t0, t1, blur=False, dim=1.):
    """register a drawn scene on the edited timeline (seconds). dim = how dark the room goes (0 keeps daylight). blur=True averages 3 sub-frames: use for fast flights only"""
    def d(f): SHOTS.append(dict(t0=t0, t1=t1, fn=f, blur=blur, dim=dim, name=f.__name__, mod=f.__module__)); return f
    return d
def push(t0, t1, zoom=1.08, ease_in=1.2, ease_out=.9): PUSH.append((t0, t1, zoom, ease_in, ease_out))
# ---- timing
cl = lambda x: min(1., max(0., x)); lerp = lambda a, b, p: a + (b - a) * p
def ease(x): x = cl(x); return x ** 3 * (x * (6 * x - 15) + 10)
def out(x, n=3): return 1 - (1 - cl(x)) ** n
def into(x, n=3): return cl(x) ** n
def seg(t, a, d): """0..1 progress of a move that starts at a and lasts d"""; return cl((t - a) / d)
def spring(x, z=.62, w=9.): return 0. if x <= 0 else 1 - math.exp(-z * w * x) * (math.cos(w * math.sqrt(1 - z * z) * x) + z / math.sqrt(1 - z * z) * math.sin(w * math.sqrt(1 - z * z) * x))
def back(x, s=1.4): x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1
def keys(t, *k):
    """keys(t, (0, a), (1.2, b), ...): eased value (number or tuple) through key poses"""
    if t <= k[0][0]: return np.array(k[0][1], float) if np.ndim(k[0][1]) else k[0][1]
    for (a, p), (b, q) in zip(k, k[1:]):
        if t < b: e = ease((t - a) / (b - a)); return np.array(p, float) * (1 - e) + np.array(q, float) * e if np.ndim(p) else p + (q - p) * e
    return np.array(k[-1][1], float) if np.ndim(k[-1][1]) else k[-1][1]
def mix(a, b, p): return tuple(float(x + (y - x) * p) for x, y in zip(a, b))
def rot(yaw=0., pitch=0., roll=0.):
    """yaw turns about the upright axis, pitch tips forward/back, roll spins flat to the lens (radians)"""
    c, s = math.cos, math.sin; return np.array([[c(yaw), -s(yaw), 0], [s(yaw), c(yaw), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, c(pitch), -s(pitch)], [0, s(pitch), c(pitch)]]) @ np.array([[c(roll), 0, s(roll)], [0, 1, 0], [-s(roll), 0, c(roll)]])
def quat(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def at(px, py, y=0.): """room point that appears at frame pixel (px, py) when it sits at depth y (still camera)"""; k = (D + y) / D; return np.array(((px - W / 2) / Z * k, y, (H / 2 - py) / Z * k))
def bez(p0, p1, p2, u): p0, p1, p2 = (np.asarray(p, float) for p in (p0, p1, p2)); return (1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u * u * p2
# ---- lettering, written stroke by stroke
_T = {}; FONT = HERE + '/../../remotion/public/fonts/CaveatBrush-Regular.ttf'
def lettering(text, z=150):
    """alpha + pen order of one line (cached on disk); 2x the size it is meant to be seen at"""
    k = (text, z)
    if k not in _T:
        f = f"{LF}/type/{hashlib.md5(repr(k).encode()).hexdigest()[:12]}.npz"; os.makedirs(LF + '/type', exist_ok=True)
        if not os.path.exists(f):
            from ink import Ink, S; from PIL import ImageFont; ft = ImageFont.truetype(FONT, z * S); b = ft.getbbox(text, anchor='ls'); w, h = (b[2] - b[0]) / S + 24, (b[3] - b[1]) / S + 24; i = Ink(int(w), int(h)); i.text(12 - b[0] / S, 12 - b[1] / S, text, z); tmp = f + f'.{os.getpid()}.npz'; np.savez_compressed(tmp, a=(cv2.resize(i.a, None, fx=2 / S, fy=2 / S, interpolation=cv2.INTER_AREA) * 255).astype(np.uint8), o=(cv2.resize(np.clip(i.o / max(i.t, 1), 0, .985), None, fx=2 / S, fy=2 / S, interpolation=cv2.INTER_NEAREST) * 255).astype(np.uint8)); os.replace(tmp, f)
        d = np.load(f); _T[k] = (d['a'], d['o'])
    return _T[k]
# ---- line shapes (flat, about 1 unit big, x right / z up, list of strokes)
def _c(cx, cz, r, a0=90, a1=-270, n=28): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def _r(x0, z0, x1, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0), (x0, z1)]
ICON = dict(
 phone=[_r(-.27, -.5, .27, .5), _r(-.2, -.3, .2, .38), [(-.07, -.41), (.07, -.41)]], clinic=[[(-.5, -.45), (-.5, .15), (0, .55), (.5, .15), (.5, -.45), (-.5, -.45)], [(-.16, .02), (.16, .02)], [(0, .18), (0, -.14)]],
 shop=[[(-.5, .42), (.5, .42), (.44, .16), (-.44, .16), (-.5, .42)], [(-.42, .16), (-.42, -.45), (.42, -.45), (.42, .16)], [(.06, -.45), (.06, -.05), (.3, -.05), (.3, -.45)]], person=[_c(0, .3, .17), [(-.32, -.5), (-.3, -.12), (-.14, .04), (.14, .04), (.3, -.12), (.32, -.5)]],
 envelope=[_r(-.5, -.34, .5, .34), [(-.5, .34), (0, -.04), (.5, .34)]], page=[[(-.36, .5), (.18, .5), (.36, .32), (.36, -.5), (-.36, -.5), (-.36, .5)], [(.18, .5), (.18, .32), (.36, .32)]], coin=[_c(0, 0, .5), _c(0, 0, .39)], bubble=[[(-.5, .38), (.5, .38), (.5, -.2), (-.12, -.2), (-.3, -.46), (-.28, -.2), (-.5, -.2), (-.5, .38)]],
 tick=[[(-.4, 0), (-.12, -.32), (.45, .4)]], cross=[[(-.4, .4), (.4, -.4)], [(.4, .4), (-.4, -.4)]], arrow=[[(-.5, 0), (.5, 0)], [(.22, .24), (.5, 0), (.22, -.24)]], ring=[_c(0, 0, .5, 100, -275)], pin=[[(0, -.5), (-.28, .08), (-.27, .28), (-.12, .44), (.12, .44), (.27, .28), (.28, .08), (0, -.5)], _c(0, .2, .1)],
 lens=[_c(-.1, .1, .32), [(.13, -.13), (.45, -.45)]], door=[_r(-.3, -.5, .3, .5), _c(.19, 0, .035, n=8)], wheel=[_c(0, 0, .5), _c(0, 0, .1)] + [[(.1 * math.cos(a), .1 * math.sin(a)), (.5 * math.cos(a), .5 * math.sin(a))] for a in np.arange(8) * math.pi / 4], bolt=[[(.1, .5), (-.22, -.04), (.02, -.04), (-.1, -.5), (.24, .1), (0, .1), (.1, .5)]],
 calendar=[_r(-.42, -.45, .42, .36), [(-.42, .14), (.42, .14)], [(-.2, .28), (-.2, .48)], [(.2, .28), (.2, .48)]], lock=[_r(-.32, -.45, .32, .1), [(-.2, .1), (-.2, .3), (-.08, .44), (.08, .44), (.2, .3), (.2, .1)]], magnet=[[(-.4, .45), (-.4, 0), (-.25, -.33), (0, -.45), (.25, -.33), (.4, 0), (.4, .45), (.17, .45), (.17, 0), (0, -.2), (-.17, 0), (-.17, .45), (-.4, .45)]],
 hand=[[(-.3, -.5), (-.34, 0), (-.42, .2), (-.32, .24), (-.2, .05), (-.2, .42), (-.09, .42), (-.07, .1), (-.03, .5), (.08, .5), (.09, .1), (.14, .44), (.24, .42), (.22, .06), (.3, .28), (.38, .24), (.32, -.1), (.22, -.5)]], star=[[(.5 * (1 if i % 2 == 0 else .42) * math.sin(i * math.pi / 5), .5 * (1 if i % 2 == 0 else .42) * math.cos(i * math.pi / 5)) for i in range(11)]])
CUBE = (np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]), [(1, 5, 4, 0), (7, 3, 2, 6), (3, 1, 0, 2), (5, 7, 6, 4), (3, 7, 5, 1), (0, 4, 6, 2)])   # face 0 looks at the lens
_HEAD = None
def head(t):
    """his head in frame pixels at timeline second t: dict(x centre, top, left, right, y about his eyes)"""
    global _HEAD
    if _HEAD is None: _HEAD = np.load(LF + '/head.npz')['h']
    a = _HEAD[int(min(len(_HEAD) - 1, max(0, round(t * F))))]; return dict(x=float(a[0]), top=float(a[1]), left=float(a[2]), right=float(a[3]), y=float(a[1] + (a[3] - a[2]) * .75))
class Canvas:
    def __init__(s, im, T, K): s.im, s.T, s.K, s.v, s.later, s.q, s.n = im, T, K, int(T * 4) % 3, [], None, 0; s.cam(); s.nofront = False
    # -- camera for the drawings (his footage never moves with it: that is what makes the parallax)
    def cam(s, pos=(0, 0, 0), yaw=0., pitch=0., fov=1.): s.cp, s.cr, s.cf = np.array((pos[0], pos[1] - D, pos[2]), float), rot(yaw, pitch).T, fov
    def px(s, p):
        """room points -> frame pixels"""; return s._p(p)[0]
    def _p(s, p):
        d = (np.asarray(p, float).reshape(-1, 3) - s.cp) @ s.cr.T; y = np.maximum(d[:, 1], .4); k = D / y * s.cf; return np.stack([W / 2 + d[:, 0] * Z * k, H / 2 - d[:, 2] * Z * k], 1), y
    def scale(s, p): """how big a unit looks at p, 1 = full size"""; return float(D / s._p(p)[1][0] * s.cf)
    @contextlib.contextmanager
    def front(s):
        """draw in front of him (skipped by the preview checker if it covers his face)"""; keep, s.q = s.q, s.later; yield; s.q = keep
    def _do(s, f, *a): s.q.append((f, a)) if s.q is not None else f(s.im, *a)
    # -- pen
    def fill(s, q, col=CARD, a=1.):
        """flat patch of paper, q in frame pixels"""
        def f(im, q):
            i = np.ascontiguousarray(np.round(np.asarray(q) * s.K * 16).astype(np.int32))
            if a >= 1: cv2.fillPoly(im, [i], col, cv2.LINE_AA, 4); return
            x0, y0 = np.maximum(i.min(0) // 16 - 1, 0); x1, y1 = np.minimum(i.max(0) // 16 + 2, (im.shape[1], im.shape[0]))
            if x1 > x0 and y1 > y0: r = im[y0:y1, x0:x1]; m = np.zeros(r.shape[:2], np.uint8); cv2.fillPoly(m, [i - np.int32((x0, y0)) * 16], int(255 * a), cv2.LINE_AA, 4); m = m[..., None].astype(np.float32) / 255; r[:] = (r * (1 - m) + np.float32(col) * m).astype(np.uint8)
        s._do(f, np.array(q, float))
    def pen(s, q, col=WH, w=14, p=1., seed=None, p0=0., wob=1.):
        """one marker stroke through frame pixels q, drawn from p0 to p (0..1). w = width in frame pixels (12-18 for main lines)"""
        q = np.asarray(q, float); s.n += 1; seed = s.n if seed is None else seed
        if p <= p0 or w <= .3 or len(q) < 2: return
        if q[:, 0].max() < -200 or q[:, 0].min() > W + 200 or q[:, 1].max() < -200 or q[:, 1].min() > H + 200: return
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; T = L[-1]
        if T < 2: return
        n = int(min(900, max(3, T * (p - p0) / 12))); u = np.linspace(T * p0, T * p, n); x, y = np.interp(u, L, q[:, 0]), np.interp(u, L, q[:, 1]); ph = seed * 2.399 + s.v * .7; m = wob * min(1., w / 9, T / 150); x = x + m * (2.2 * np.sin(u / 44 + ph) + .9 * math.sin(ph * 5)); y = y + m * (2.2 * np.cos(u / 56 + ph * 2) + .9 * math.cos(ph * 7))
        r = u - T * p0; e = T * p - u; ww = w * (1 + .13 * np.sin(u / 66 + ph)) * (1 - .3 * np.exp(-r / 18) - .3 * np.exp(-e / 28)); dx, dy = np.gradient(x), np.gradient(y); g = np.hypot(dx, dy) + 1e-6; nx, ny = -dy / g * ww / 2, dx / g * ww / 2; poly = np.r_[np.c_[x + nx, y + ny], np.c_[x - nx, y - ny][::-1]]
        def f(im): k = s.K * 16; cv2.fillPoly(im, [np.ascontiguousarray(np.round(poly * k).astype(np.int32))], col, cv2.LINE_AA, 4); [cv2.circle(im, (int(x[i] * k), int(y[i] * k)), max(1, int(ww[i] / 2 * k)), col, -1, cv2.LINE_AA, 4) for i in (0, -1)]
        s._do(f)
    def path(s, pts, col=WH, w=14, p=1., p0=0., seed=None):
        """a stroke through room points; width shrinks with distance"""
        q, y = s._p(pts); s.pen(q, col, w * float(np.clip(D / np.median(y) * s.cf, .12, 2.2)), p, seed, p0)
    def outline(s, q, col=WH, w=14, p=1., seed=0):
        """closed shape in frame pixels, each side its own stroke"""
        q = np.asarray(q, float); n = len(q)
        for i in range(n): a, b = q[i], q[(i + 1) % n]; d = (b - a) / (np.hypot(*(b - a)) + 1e-6) * w * .4; s.pen([a - d, b + d], col, w, cl(p * n - i), seed + i)
    # -- things in the room
    def icon(s, name, pos, size=1., col=WH, w=13, p=1., R=None, paper=True, seed=0, col2=None):
        """an ICON (or your own list of strokes) standing at pos. p = how much is drawn. R = rot(...) to turn it. paper=False leaves it see-through. col2 = colour of the inner strokes"""
        st = ICON[name] if isinstance(name, str) else name; R = np.eye(3) if R is None else R; P = [np.array([(x * size, 0, z * size) for x, z in k]) @ R.T + np.asarray(pos, float) for k in st]; q, y = s._p(np.concatenate(P)); k = float(np.clip(D / y.mean() * s.cf, .1, 2.5)); w = w * max(.25, k * min(1.3, .55 + .45 * size)); i = 0
        if paper and p > .5 and len(st[0]) > 3: s.fill(q[:len(P[0])])
        L = [np.hypot(*np.diff(np.array(z), axis=0).T).sum() for z in st]; t = sum(L); a = 0
        for j, z in enumerate(P): s.pen(q[i:i + len(z)], (col2 or col) if j else col, w * (1 if j == 0 else .8), cl((p * t - a) / L[j]), seed + j); i += len(z); a += L[j]
    def solid(s, V, faces, col=WH, w=12, p=1., paper=CARD, seed=0, tint=0.):
        """a convex solid from room vertices + faces wound anticlockwise as seen from outside; hidden lines removed. tint 0..1 washes the paper with the line colour"""
        q, y = s._p(V); k = float(np.clip(D / y.mean() * s.cf, .12, 2.2)); seen = set(); vis = []
        for f in faces:
            a = q[list(f)]; ar = sum(a[i - 1][0] * a[i][1] - a[i][0] * a[i - 1][1] for i in range(len(f)))
            if ar > 0: vis.append(f); p > .45 and s.fill(a, mix(paper, col, tint * .35))
        for f in vis:
            for i in range(len(f)):
                e = tuple(sorted((f[i], f[(i + 1) % len(f)])))
                if e not in seen: seen.add(e); s.pen([q[e[0]], q[e[1]]], col, w * k, cl(p * 1.6 - .05 * len(seen)), seed + e[0] * 9 + e[1])
        return vis
    def cube(s, pos, size=1., R=None, col=WH, w=12, p=1., text=None, tcol=None, seed=0, tint=0.):
        """a box (size number or (w,d,h)); text is written on the face that looks at the lens"""
        R = np.eye(3) if R is None else R; V = (CUBE[0] * np.asarray(size, float)) @ R.T + np.asarray(pos, float); vis = s.solid(V, CUBE[1], col, w, p, seed=seed, tint=tint)
        if text and CUBE[1][0] in vis: q = s.px(V[list(CUBE[1][0])]); m = q.mean(0); s.words(text, [m + (z - m) * .8 for z in q], cl(p * 2.2 - 1.1), tcol or col, fit=True)
        return vis
    def coin(s, pos, r=.4, th=.1, R=None, col=GRN, w=11, p=1., text='$', seed=0):
        """a drawn coin, facing the lens when R is None"""
        R = np.eye(3) if R is None else R; n = 26; a = np.linspace(0, 2 * math.pi, n, endpoint=False); ring = np.stack([np.cos(a) * r, np.zeros(n), np.sin(a) * r], 1); f, b = ((ring + (0, d, 0)) @ R.T + np.asarray(pos, float) for d in (-th / 2, th / 2)); nrm = R @ np.array((0, -1, 0)); vis = nrm @ (np.asarray(pos, float) - s.cp) < 0; hull = cv2.convexHull(np.float32(s.px(np.r_[f, b])))[:, 0]; k = s.scale(pos)
        s.fill(hull); s.pen(np.r_[hull, hull[:1]], col, w * k, p, seed); c = f if vis else b; q = s.px(c); s.pen(np.r_[q, q[:1]], col, w * k * .7, p, seed + 1)
        if text: e = .72 * r; u, y = (np.eye(3)[[0, 2]] * e) @ R.T; o = np.asarray(pos, float) + (nrm if vis else -nrm) * th * .5; g = 1 if vis else -1; s.words(text, s.px([o - u * g + y, o + u * g + y, o + u * g - y, o - u * g - y]), cl(p * 2 - 1), col, fit=True)
    def hatch(s, poly, frame, col=GRN, w=13, p=1., gap=.15, ang=28, seed=0):
        """pen hatching over a convex flat shape given as (u, v); frame(u, v) -> room point"""
        P = np.asarray(poly, float); a = math.radians(ang); d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); g = P @ n; ks = np.arange(g.min() + gap / 2, g.max(), gap)[::-1]
        for i, k in enumerate(ks):
            X = [A + (B - A) * (A @ n - k) / (A @ n - B @ n) for A, B in zip(P, np.roll(P, -1, 0)) if (A @ n - k) * (B @ n - k) < 0]
            if len(X) == 2: X.sort(key=lambda z: z @ d); s.path([frame(*z) for z in X], col, w, cl(p * len(ks) - i), seed=seed + i * 3)
    # -- words
    def words(s, text, quad, p=1., col=WH, fit=False, e=0., z=150):
        """writing laid on four frame-pixel corners (tl tr br bl). p writes it, e rubs it out the same way. fit=True keeps the lettering's own proportions inside the quad"""
        if p <= 0 or e >= 1 or not text: return
        text = text.upper(); a, o = lettering(text, z); h, w = a.shape; q = np.float32(quad)
        if fit:
            qw, qh = np.hypot(*(q[1] - q[0])) + 1e-3, np.hypot(*(q[3] - q[0])) + 1e-3; r = (w / h) / (qw / qh); fx, fy = (1, 1 / r) if r > 1 else (r, 1); m = q.mean(0); ux, uy = (q[1] - q[0]) / 2, (q[3] - q[0]) / 2; q = np.float32([m - ux * fx - uy * fy, m + ux * fx - uy * fy, m + ux * fx + uy * fy, m - ux * fx + uy * fy])
        def f(im, q):
            q = q * s.K; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, (im.shape[1], im.shape[0]))
            if x1 - x0 < 3 or y1 - y0 < 3: return
            al = a.astype(np.float32) / 255
            if p < 1 or e > 0: od = o.astype(np.float32) / 255; al = al * np.clip((p * 1.02 - od) / .012 + .5, 0, 1) * (np.clip((od - e) / .012 + .5, 0, 1) if e > 0 else 1)
            sc = min(1., (np.ptp(q, axis=0).max()) / max(w, h) * 1.25); al = cv2.resize(al, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) if sc < .95 else al; hh, ww = al.shape; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), q - np.float32([x0, y0])); al = cv2.warpPerspective(al, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)[..., None]; r = im[y0:y1, x0:x1]; r[:] = (r * (1 - al) + np.float32(col) * al + .5).astype(np.uint8)
        s._do(f, q)
    def say(s, text, pos, size=.6, p=1., col=WH, R=None, e=0., align='c', z=150):
        """a line of writing standing in the room. size = cap height in units (0.5 small label, 0.8 normal, 1.6 huge). align l/c/r about pos. returns its width in units"""
        text = text.upper(); a, _ = lettering(text, z); hh = size * a.shape[0] / (z * 1.36); ww = hh * a.shape[1] / a.shape[0]; R = np.eye(3) if R is None else R; o = {'c': 0, 'l': ww / 2, 'r': -ww / 2}[align]; P = np.array([(x * ww / 2 + o, 0, y * hh / 2) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))]) @ R.T + np.asarray(pos, float); s.words(text, s.px(P), p, col, e=e, z=z); return ww
    def letters(s, text, pos, size=.6, col=WH, fn=None, align='c', z=150):
        """each letter its own object: fn(i, n) -> dict(d=(dx,dy,dz), R=rot(...), p=.., e=.., k=scale) for letters that fall, scatter, assemble"""
        text = text.upper(); from PIL import ImageFont; ft = ImageFont.truetype(FONT, 300); u = size / (ft.getbbox('H', anchor='ls')[1] * -1); wd = ft.getlength(text) * u; x = {'c': -wd / 2, 'l': 0, 'r': -wd}[align]; pos = np.asarray(pos, float)
        for i, ch in enumerate(text):
            adv = ft.getlength(ch) * u
            if ch != ' ':
                k = dict(d=(0, 0, 0), R=np.eye(3), p=1., e=0., k=1.); k.update(fn(i, len(text)) if fn else {}); b = [v * u for v in ft.getbbox(ch, anchor='ls')]; g = 12 * size / (z * .7); c = np.array((x + (b[0] + b[2]) / 2, 0, -(b[1] + b[3]) / 2 - size / 2)); hw, hh = (b[2] - b[0]) / 2 + g, (b[3] - b[1]) / 2 + g; P = np.array([(a * hw * k['k'], 0, q * hh * k['k']) for a, q in ((-1, 1), (1, 1), (1, -1), (-1, -1))]) @ np.asarray(k['R']).T + pos + c + np.asarray(k['d'], float); s.words(ch, s.px(P), k['p'], k.get('col', col), e=k['e'], z=z)
            x += adv
    # -- light and many things
    def glow(s, pos, r=3., col=GRN, a=.35):
        """soft coloured light falling on the room (never on him); r in units"""
        q, y = s._p(pos); q = q[0] * s.K; R = r * Z * s.K * D / y[0] * s.cf
        def f(im):
            h, w = im.shape[:2]; n = 8; gy, gx = np.mgrid[0:h // n + 1, 0:w // n + 1].astype(np.float32) * n; m = np.exp(-((gx - q[0]) ** 2 + (gy - q[1]) ** 2) / (2 * (R * .5) ** 2)) * a; m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]; im[:] = np.clip(im + (np.float32(col) * .55 + im * 1.2) * m, 0, 255).astype(np.uint8)
        s._do(f)
    def marks(s, P, size=.08, col=WH, a=.6, kind='plus', w=5):
        """thousands of tiny quiet marks at once (kind plus | dot | dash). P = N room points, size/a may be arrays"""
        q, y = s._p(P); k = D / y * s.cf; sz = np.broadcast_to(size, len(q)) * Z * k * s.K; al = np.broadcast_to(a, len(q)); ok = (q[:, 0] > -50) & (q[:, 0] < W + 50) & (q[:, 1] > -50) & (q[:, 1] < H + 50) & (sz > .25) & (al > .02); q, sz, al, k = q[ok] * s.K, sz[ok], al[ok], k[ok]
        def f(im):
            m = np.zeros(im.shape[:2], np.uint8); lv = np.clip(np.round(al * 10), 1, 10).astype(int); th = np.maximum(1, np.round(w * k * s.K)).astype(int)
            for l in np.unique(lv):
                for t in np.unique(th[lv == l]):
                    i = (lv == l) & (th == t); c, r = q[i], sz[i, None]; X = np.float64([[1, 0]]) * r; Y = np.float64([[0, 1]]) * r; b = [np.stack([c - X, c + X], 1), np.stack([c - Y, c + Y], 1)] if kind == 'plus' else [np.stack([c - X, c + X], 1)] if kind == 'dash' else [np.stack([c, c + .01], 1)]; cv2.polylines(m, list(np.ascontiguousarray(np.round(np.concatenate(b) * 16).astype(np.int32))), False, int(25 * l), int(t if kind != 'dot' else max(1, round(float(np.median(r)) * 2))), cv2.LINE_AA, 4)
            m = m[..., None].astype(np.uint16); im[:] = ((im * (255 - m) + np.uint16(col) * m + 127) // 255).astype(np.uint8)
        s._do(f)
    def sort(s, things):
        """painter's order: things = [(room point, callable)], far ones drawn first"""
        for _, _, f in sorted(((-s._p(p)[1][0], i, f) for i, (p, f) in enumerate(things)), key=lambda z: z[:2]): f()
    def head(s, dt=0.): """his head right now, in frame pixels (x, top, left, right, y)"""; return head(s.T + dt)
_S = {}
class Sim:
    """a Blender bake ($LF/sims/NAME.npz from bake.py): sim('name').pose(i, t) -> (pos, R, scale), .n objects, .names"""
    def __init__(s, name): d = np.load(f'{LF}/sims/{name}.npz', allow_pickle=False); s.loc, s.q, s.s, s.names = d['loc'], d['quat'], d['scale'], list(d['names']); s.n = s.loc.shape[1]; s.len = (len(s.loc) - 1) / F
    def pose(s, i, t):
        f = min(len(s.loc) - 1.001, max(0., t * F)); a = int(f); u = f - a; q0, q1 = s.q[a, i], s.q[a + 1, i]; q1 = -q1 if q0 @ q1 < 0 else q1; q = q0 * (1 - u) + q1 * u; return s.loc[a, i] * (1 - u) + s.loc[a + 1, i] * u, quat(q / np.linalg.norm(q)), s.s[a, i] * (1 - u) + s.s[a + 1, i] * u
def sim(name):
    if name not in _S: _S[name] = Sim(name)
    return _S[name]
# ---- frame assembly, used by the preview and by the 4K render
def lit(t):
    v = 0.; S = sorted(SHOTS, key=lambda z: z['t0'])
    for s in S:
        if s['t0'] - .1 < t < s['t1'] + 1.: v = max(v, s['dim'] * ease((t - s['t0']) / .45) * (1 - ease((t - s['t1']) / .7)))
    for p, q in zip(S, S[1:]):
        if 0 <= q['t0'] - p['t1'] < 1.6 and p['t1'] <= t <= q['t0'] + .5: v = max(v, min(p['dim'], q['dim']))
    return v
def zoom(t): return max([1.] + [1 + (z - 1) * ease((t - a) / i) * (1 - ease((t - b) / o)) for a, b, z, i, o in PUSH if a - .1 < t < b + o])
def live(t): return any(s['t0'] <= t <= s['t1'] + .45 for s in SHOTS) or lit(t) > .004 or zoom(t) > 1.0002
def draw(bg, T, K):
    """paint every live shot onto the room; returns the strokes that belong in front of him"""
    later = []
    for s in sorted(SHOTS, key=lambda z: z['t0']):
        if not s['t0'] <= T <= s['t1'] + .4: continue
        e = 1 - ease((T - s['t1']) / .4); keep = bg.copy() if e < 1 or s['blur'] else None
        def one(im, TT, last): c = Canvas(im, TT, K); s['fn'](c, TT - s['t0']); return c.later
        if s['blur']:
            acc = np.zeros(bg.shape, np.uint16)
            for k in (0, 1, 2): im = keep.copy(); q = one(im, T + (k - 1) * .25 / F, k == 1); acc += im; later_k = q if k == 1 else later_k if k else None
            bg[:] = (acc // 3).astype(np.uint8); later += [(f, a, e) for f, a in later_k]
        else: later += [(f, a, e) for f, a in one(bg, T, True)]
        if e < 1: cv2.addWeighted(bg, e, keep, 1 - e, 0, bg)
    return later
def over(im, later):
    for f, a, e in later:
        if e >= 1: f(im, *a)
        elif e > 0: k = im.copy(); f(k, *a); cv2.addWeighted(k, e, im, 1 - e, 0, im)
def lens(im, T, K):
    z = zoom(T)
    if z <= 1.0002: return im
    h = head(T); x, y = np.array((lerp(W / 2, h['x'], .5), lerp(H / 2, h['y'], .5))) * K; hh, w = im.shape[:2]; return cv2.warpAffine(im, np.float32([[z, 0, x * (1 - z)], [0, z, y * (1 - z)]]), (w, hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
_M = np.array([[.446, .236, .12], [.0427, .624, .116], [.0414, .222, .489]], np.float32); _g = np.arange(256) / 255.; _CURVE = np.clip((_g * _g * .34 + _g * .055) * 255 + .5, 0, 255).astype(np.uint8)
def compose(im, m, T, K):
    """one finished frame: im = footage (BGR uint8), m = his cut-out (float 0..1, same size), T = timeline second, K = size relative to 3840"""
    L = lit(T); h, w = im.shape[:2]; busy = L > .004 or any(s['t0'] <= T <= s['t1'] + .45 for s in SHOTS)
    if busy:
        s = max(1, w // 960); sm = cv2.GaussianBlur(cv2.resize(im, (w // s, h // s), interpolation=cv2.INTER_AREA) if s > 1 else im, (0, 0), 1.3); dk = cv2.LUT(cv2.transform(sm, _M), _CURVE); dk = cv2.resize(dk, (w, h), interpolation=cv2.INTER_CUBIC) if s > 1 else dk; bg = dk.copy() if L > .996 else cv2.addWeighted(dk, L, im, 1 - L, 0); later = draw(bg, T, K); im = cv2.blendLinear(im, bg, m, 1 - m); over(im, later)
    return lens(im, T, K)
def load(names=None):
    """import act files; acts/act_1.py ... register their shots on import"""
    import glob, importlib; sys.path.insert(0, HERE + '/acts')
    for f in sorted(glob.glob(HERE + '/acts/act_*.py')):
        n = os.path.basename(f)[:-3]
        if names is None or n in names: importlib.import_module(n)
    try: from cuts import CUT
    except ImportError: CUT = {}
    SHOTS[:] = [s for s in SHOTS if s['name'] not in CUT]
