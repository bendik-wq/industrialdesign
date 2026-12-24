"""Motion engine for the marker style. Blender (or plain maths) supplies the choreography, the pen draws it, the room is the stage and he stands in the middle of it.

COORDINATES   px: 3840x2160 frame pixels.   room: units of 200 px at depth 0, x right, z up, y back into the room (y=0 is just behind him, y<0 comes toward the lens). (0,0,0) = centre of frame.
A SHOT        @shot(t0, t1)  def name(c, t): ...      t = seconds since t0; it is called once per frame and must be a pure function of t (no state).
LAYERS        everything is drawn behind him, unless inside   with c.front(): ...   (then it passes in front of him; keep it off his face).
"""
import contextlib, hashlib, json, math, os, sys, zlib
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../depth']
LF = os.environ.get('LF', '.'); FPS = os.environ.get('FPS', '24000/1001'); F = int(FPS.split('/')[0]) / int(FPS.split('/')[1]); VERT = os.environ.get('VERT') == '1'; W, H, Z, D = (*((2160, 3840) if VERT else (3840, 2160)), 200., 14.); LW, LH = W // 8, H // 8
# vertical reels (VERT=1, see ../reels_motion/vert.py): the canvas is 2160x3840, he stands at the bottom of a tall set. These hooks tell the engine where the footage comes from and where it sits
SRCF = lambda T: round(T * F)                 # moment -> frame of the source footage
CLIP0 = lambda T: 0                           # first source frame of the running clip (nothing may look back across a cut)
VIEW = lambda T: np.eye(3)                    # source pixels -> canvas pixels, him
VIEWR = lambda T: np.eye(3)                   # the same for the room behind him (moves less than he does: true parallax)
WIDE = lambda T: 0.                           # 0 = the raw picture is the background, 1 = the rebuilt room is
LIFT = 1.                                     # how much light the dark set keeps; a dim garage needs more than a white office (stage.json "lift")
DRIFT = 1.                                    # the drawn world's slow breathing; 0 where ink is nailed to real streets (stage.py, kind live)
HOOKS = dict(him=[], room=[], ink=[], final=[])       # finishing passes f(img, ctx) -> img: room = before the ink, ink = after it and still behind him, final = everything. ctx: T K L size depth normal matte light lamps fx plate him
WH, GRN, RED, CARD = (248, 252, 252), (128, 226, 70), (62, 74, 255), (19, 15, 12)      # BGR, the only colours: white = the thing, green = yes/money/gain, red = no/loss, card = dark paper
SHOTS, PUSH = [], []; FX = os.environ.get('FX', '1') == '1'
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
    a = _HEAD[int(min(len(_HEAD) - 1, max(0, SRCF(t))))]
    if VERT: v = VIEW(t); a = np.array((v[0, 0] * a[0] + v[0, 2], v[1, 1] * a[1] + v[1, 2], v[0, 0] * a[2] + v[0, 2], v[0, 0] * a[3] + v[0, 2]))
    return dict(x=float(a[0]), top=float(a[1]), left=float(a[2]), right=float(a[3]), y=float(a[1] + (a[3] - a[2]) * .75))
class Canvas:
    def __init__(s, im, T, K, v=None): s.im, s.T, s.K, s.v, s.later, s.q, s.n, s.tips = im, T, K, int(T * 4) % 3 if v is None else v, [], None, 0, []; s.fx = []; s.pp = (0., 0.); s.k1 = 0.; s.orbit(); s.cam(); s.nofront = False
    # -- camera for the drawings (his footage never moves with it: that is what makes the parallax)
    def cam(s, pos=(0, 0, 0), yaw=0., pitch=0., fov=1.): s.cp, s.cr, s.cf = np.array((pos[0], pos[1] - D, pos[2]), float), rot(yaw, pitch).T, fov
    def orbit(s, yaw=0., pitch=0., pivot=(0, 3., -.4)):
        """swing the whole drawn world round a point behind him while he stays put (bullet time, or a slow drift)"""
        s.oy, s.op_ = yaw + .02 * DRIFT * math.sin(s.T * .41), pitch + .007 * DRIFT * math.sin(s.T * .29 + 1); s.oR = rot(yaw=s.oy, pitch=s.op_); s.oP = np.array(pivot, float)
    # -- finishing effects, applied to the room and the ink, never to him
    def cam3(s, pos): """room point -> x right, y down, z away from the lens"""; d = ((np.asarray(pos, float) - s.oP) @ s.oR.T + s.oP - s.cp) @ s.cr.T; return np.array((d[0], -d[2], d[1]))
    def shock(s, pos, age, amp=1., col=WH):
        """a ripple that bends the room, spreading from an impact; age = seconds since it hit"""
        if 0 <= age < 1.4: q, y = s._p(pos); s.fx.append(('shock', q[0], age, amp * float(np.clip(D / y[0], .4, 1.6)), s.cam3(pos), col))
    def rays(s, pos, a=1.): """light streams outward from a drawing, he blocks it"""; a > .01 and s.fx.append(('rays', s.px(pos)[0], a))
    def void(s, a=1.): """the room falls away into darkness, for the shots that need scale"""; a > .01 and s.fx.append(('void', a))
    def splat(s, pos, age, col=WH, n=14, size=1., seed=0):
        """ink thrown up by an impact: a few drops and flecks, gone in half a second"""
        if not 0 <= age < .75: return
        g = np.random.default_rng(seed + 7); pos = np.asarray(pos, float); e = 1 - (1 - min(1, age / .75)) ** 2.2
        for i in range(n):
            a = g.uniform(.08, math.pi - .08); v = g.uniform(.9, 3.2) * size; f = lambda e, u: pos + (math.cos(a) * v * e, g_y, math.sin(a) * v * e - 2.6 * u * u * size); g_y = g.uniform(-.6, .4); k = 1 - max(0, (age - .3) / .45); q = f(e, age); b = f(max(0, e - .16), max(0, age - .05)); s.path([b, q], col, g.uniform(9, 22) * k * size, 1, seed=i)
    def px(s, p):
        """room points -> frame pixels"""; return s._p(p)[0]
    def _p(s, p):
        d = ((np.asarray(p, float).reshape(-1, 3) - s.oP) @ s.oR.T + s.oP - s.cp) @ s.cr.T; y = np.maximum(d[:, 1], .4); k = D / y * s.cf; k = k * (1 + s.k1 * np.minimum(1.2, (d[:, 0] ** 2 + d[:, 2] ** 2) / y ** 2)) if s.k1 else k; return np.stack([W / 2 + s.pp[0] + d[:, 0] * Z * k, H / 2 + s.pp[1] - d[:, 2] * Z * k], 1), y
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
        if .02 < p < .985 and T * p > 60 and w > 5: s.tips.append((x[-1], y[-1], w, col))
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
            sc = min(1., (np.ptp(q, axis=0).max()) / max(w, h) * 1.25)
            if min(w, h) * sc < 1.6: return
            al = cv2.resize(al, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) if sc < .95 else al; hh, ww = al.shape; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), q - np.float32([x0, y0])); al = cv2.warpPerspective(al, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)[..., None]; r = im[y0:y1, x0:x1]; r[:] = (r * (1 - al) + np.float32(col) * al + .5).astype(np.uint8)
        s._do(f, q)
        if .03 < p < .97 and s.K < .2: od = o.astype(np.float32) / 255; hit = np.argwhere((np.abs(od - p) < .02) & (a > 128)); hit.size and s.tips.append((*(lambda uv: ((q[0] * (1 - uv[1]) + q[3] * uv[1]) * (1 - uv[0]) + (q[1] * (1 - uv[1]) + q[2] * uv[1]) * uv[0]))((hit[:, 1].mean() / w, hit[:, 0].mean() / h)), 14, col))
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
        """a lamp in the room: coloured light that falls on the real walls and ceiling with their true distance and angle (never on him); r in units"""
        if a > .01: s.fx.append(('lamp', s.cam3(pos), r, col, a))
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
_H = None
def wake(T, n=9):
    """where his hands have just been and how fast: [(x, y, vx, vy)] in frame pixels, newest first, fading"""
    global _H
    if _H is None:
        p = np.concatenate([np.load(f'{LF}/hands_{i}.npz')['p'] for i in range(4)])[:, :, [0, 5, 9, 17]].mean(2); v = np.full_like(p, np.nan)
        for h in (0, 1): d = np.stack([p[1:, h] - p[:-1, k] for k in (0, 1)]); l = np.where(np.isnan(d[..., 0]), 1e9, np.hypot(d[..., 0], d[..., 1])); b = l.argmin(0); q = d[b, np.arange(len(b))]; q[l.min(0) > 620] = np.nan; v[1:, h] = q
        _H = (p, v)
    f = SRCF(T); o = []; v = VIEW(T) if VERT else None; f0 = CLIP0(T)
    for k in range(n):
        if f0 <= f - k < len(_H[0]):
            for h in (0, 1):
                x, y, a, b = *_H[0][f - k, h], *_H[1][f - k, h]
                if v is not None: x, y, a, b = v[0, 0] * x + v[0, 2], v[1, 1] * y + v[1, 2], v[0, 0] * a, v[1, 1] * b
                if np.isfinite(a) and a * a + b * b > 900: g = .8 ** k * (1 - .1 * k); o.append((float(x), float(y), float(a) * g, float(b) * g))
    return o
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
_NZ = {}
def _noise(h, w):
    if (h, w) not in _NZ:
        g = np.random.default_rng(4); n = sum(cv2.resize(g.random((max(2, h * k // 540), max(2, w * k // 540))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * a for k, a in ((9, .5), (40, .3), (150, .2))); _NZ[h, w] = (n - n.min()) / (n.max() - n.min())
    return _NZ[h, w]
def draw(bg, T, K, TS=None, tips=None, fx=None):
    """paint every live shot onto the room; returns the strokes that belong in front of him. TS = the shutter: moments to average for motion blur"""
    later = []; TS = TS or [T]; v = int(T * 4) % 3
    for s in sorted(SHOTS, key=lambda z: z['t0']):
        if not s['t0'] <= T <= s['t1'] + .4: continue
        e = 1 - ease((T - s['t1']) / .4); e = min(e, ease((T - s['t0'] + .03) / .34)) if lit(s['t0'] - .04) < .5 else e; keep = bg.copy() if e < 1 or len(TS) > 1 else None
        def one(im, TT):
            c = Canvas(im, TT, K, v); s['fn'](c, max(0., TT - s['t0'])); tips is not None and tips.extend(c.tips); fx is not None and fx.extend(c.fx + [('cam', c.oy, c.op_)]); return c.later
        if len(TS) > 1:
            acc = np.zeros(bg.shape, np.uint16)
            for k, TT in enumerate(TS):
                im = keep.copy(); q = one(im, TT); acc += im
                if k == len(TS) // 2: lq = q
            bg[:] = (acc // len(TS)).astype(np.uint8); later += [(f, a, e) for f, a in lq]
        else: later += [(f, a, e) for f, a in one(bg, T)]
        if e < 1: m = np.clip((e * 1.3 - _noise(*bg.shape[:2])) / .3, 0, 1).astype(np.float32); bg[:] = cv2.blendLinear(bg, keep, m, 1 - m)     # leaves like drying ink, not a fade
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
_DU = np.random.default_rng(11).random((46, 7))
ROOM = []                                     # (from, to, fn(T) -> dict(peel=, yaw=, pitch=, dolly=, side=, atom=)): what the office itself is doing, set in acts/moves.py
_R = {}
def office():
    if 'r' not in _R: import stage; _R['r'] = stage.make(); globals()['LIFT'] = float(stage.ST.get('lift', 1.)) if stage.ST else 1.
    return _R['r']
def room_state(T):
    d = dict(peel=0., yaw=0., pitch=0., dolly=0., side=0., atom=0.)
    for a, b, f in ROOM:
        if a <= T <= b:
            for k, v in f(T).items(): d[k] = max(d[k], v) if k in ('peel', 'atom') else d[k] + v
    return d
def _small(T, tips=None, fx=None): q = np.zeros((LH, LW, 3), np.uint8); draw(q, T, .125, tips=tips, fx=fx); return q
_AT = np.random.default_rng(21).random((5200, 8))
def atoms(img, D, u, T):
    """the office crumbles into specks that drift toward the lens, far things first; u 0..1. Run backwards it builds itself again"""
    h, w = img.shape[:2]; F_ = _noise(h, w) * .45 + np.clip((44 - D) / 27, 0, 1) * .55; e = u * 1.25; k = np.clip((F_ - e) / .05 + .5, 0, 1)[..., None]; o = img * k + 0.; x, y = (_AT[:, 0] * (w - 1)).astype(int), (_AT[:, 1] * (h - 1)).astype(int); b = F_[y, x]; l = (e - b) / .42; q = np.nonzero((l > 0) & (l < 1))[0]; o = o.clip(0, 255).astype(np.uint8)
    for i in q: a = l[i]; z = 1 + a * a * (.5 + _AT[i, 2]); px, py = (x[i] - w / 2) * z + w / 2 + 26 * a * math.sin(_AT[i, 3] * 6.3 + a * 4 + T), (y[i] - h / 2) * z + h / 2 - 34 * a * _AT[i, 4] + 14 * a * math.cos(_AT[i, 5] * 6.3 + a * 5); g = math.sin(math.pi * min(1, a * 1.02)) ** .6; c = img[y[i], x[i]].astype(float) * (1.1 + 1.2 * a) + 26; cv2.circle(o, (int(px * 16), int(py * 16)), int((.6 + 1.7 * _AT[i, 6] * z) * 10), tuple(float(v * g) for v in c), -1, cv2.LINE_AA, 4)
    return o
def dust(T, w, h):
    """a few specks of dust hanging in the dark room, near ones large and soft"""
    m = np.zeros((h, w), np.float32); wd = w * 3840 / W
    for a, b, d, e, f, g, u in _DU:
        z = .35 + d * d * 2.2; x = (a * 1.2 - .1 + .012 * z * math.sin(T * (.12 + .1 * e) + f * 6) + T * .0035 * z * (1 if g > .5 else -1)) % 1.1 - .05; y = (b * 1.2 - T * .004 * z + .01 * math.sin(T * .21 + e * 6)) % 1.1 - .05; r = z * wd / 620; al = (.16 + .2 * e) / (1 + z) * (.6 + .4 * math.sin(T * (.5 + u) + f * 9)); cv2.circle(m, (int(x * w * 16), int(y * h * 16)), int(r * 16), al, -1, cv2.LINE_AA, 4)
    return cv2.GaussianBlur(m, (0, 0), wd / 560)
def compose(im, m, T, K, raw=None):
    """one finished frame: im = footage (BGR uint8), m = his cut-out (float 0..1, same size), T = timeline second, K = size relative to 3840, raw = the untouched picture if im had work done on it (hair edge): it stays the background in daylight"""
    L = lit(T); h, w = im.shape[:2]; busy = L > .004 or (VERT and WIDE(T) > 0) or any(s['t0'] <= T <= s['t1'] + .45 for s in SHOTS)
    if busy:
        s = max(1, max(w, h) // 960); sw, sh = w // s, h // s; later = []; TS = None; f = SRCF(T); lw, lh = LW, LH; vr = VIEWR(T) if VERT else None; tips, fx = [], []
        I = _small(T, tips, fx); A, B = (_small(T + d / F) for d in (-.25, .25)); ma, mb = (np.uint8(x.max(2) > 60) for x in (A, B)); out_ = (mb & (1 - cv2.dilate(ma, np.ones((3, 3), np.uint8)))).sum(); fast = out_ / max(60, mb.sum()); TS = [T + ((k + .5) / 8 - .5) * .55 / F for k in range(8)] if fast > .035 else None
        # the office, seen from the drawings' own camera
        st = room_state(T); cy = [f_ for f_ in fx if f_[0] == 'cam']; yaw = st['yaw'] + .34 * max([f_[1] for f_ in cy] or [0.], key=abs); pit = st['pitch'] + .34 * max([f_[2] for f_ in cy] or [0.], key=abs); kw = dict(yaw=yaw * L, pitch=-pit * L, dolly=st['dolly'] * L, side=st['side'] * L, peel=st['peel']); O = office(); sm, _, _, flats = O.view(f, buf=False, size=(sw, sh), V=vr, **kw); lo, Dp, Nm, _ = O.view(f, size=(lw, lh), V=vr, **kw); wide = WIDE(T) if VERT else 0.
        if wide > 0 and L < .996: day = O.view(f, buf=False, size=(w, h), V=vr, **kw)[0]; y0 = max(0., vr is not None and VIEW(T)[1, 2] * K); q = np.clip((np.arange(h, dtype=np.float32) - y0) / (90 * K), 0, 1) * (1 - wide); q = np.repeat(np.float32(q)[:, None], w, 1); r_ = np.repeat(np.float32(np.clip((y0 + 60 * K - np.arange(h)) / (520 * K), 0, 1))[:, None], w, 1); day = cv2.blendLinear(cv2.GaussianBlur(day, (0, 0), 34 * K), day, r_, 1 - r_) if y0 > 0 else day; base = day if wide >= 1 else cv2.blendLinear(im, day, q, 1 - q)     # above his picture there is only the rebuilt room
        else: base = im if raw is None else raw
        sm = cv2.addWeighted(cv2.GaussianBlur(sm, (0, 0), 1.2 + 5.2 * L), .7 * L, cv2.GaussianBlur(sm, (0, 0), 1.2), 1 - .7 * L, 0)
        O_ = LIFT; dk = cv2.LUT(cv2.transform(sm, _M), _CURVE).astype(np.float32); dk = dk * O_ if O_ != 1 else dk; void = max(st['peel'], st['atom'], *[f_[1] for f_ in fx if f_[0] == 'void'], 0.)
        # light: ink shines by its colour, big masses are held back
        light = np.clip(I.astype(np.float32) - 26, 0, 255); ink = np.minimum(1, light.max(2) / 60)
        for x, y, wd, col in tips: cv2.circle(light, (int(x / 8), int(y / 8)), max(2, int(wd / 5)), tuple(float(v) * 2.2 for v in col), -1, cv2.LINE_AA)
        mx = light.max(2); sat = (mx - light.min(2)) / (mx + 1.); light *= ((.42 + .58 * sat) * min(1., 9. / (mx.mean() + 1e-3)))[..., None]; near, far = cv2.GaussianBlur(light, (0, 0), 3.2), cv2.GaussianBlur(light, (0, 0), 26); shaft = 0.
        for f_ in fx:
            if f_[0] == 'rays':                                                 # the old Shine trick: smear the light outward from its source, in doubling steps; he blocks it
                q = cv2.GaussianBlur(light, (0, 0), 1.2); cx, cy_ = f_[1] / 8
                for k in range(6): z = 1 + .022 * 2 ** k; q = q * .54 + cv2.warpAffine(q, np.float32([[z, 0, cx * (1 - z)], [0, z, cy_ * (1 - z)]]), (lw, lh), flags=cv2.INTER_LINEAR) * .52
                shaft = shaft + q * f_[2] * .9 * (.85 + .15 * math.sin(T * 2.3))
        # lamps: every drawing is a light source in the real room, falling off with true distance and the angle of the wall
        yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32); ray = np.dstack([(xx - lw / 2) * 8 / 2800., (yy - lh / 2) * 8 / 2800., np.ones((lh, lw), np.float32)]); P3 = ray * Dp[..., None]; lampmap = np.zeros((lh, lw, 3), np.float32); lamps = [(f_[1], f_[2] * 1.7, f_[3], f_[4] * 1.9) for f_ in fx if f_[0] == 'lamp']
        for b0, b1, a0, a1 in (((0, 150, 0, LW), (150, 250, 0, LW), (250, LH, 0, LW)) if VERT else ((0, LH, 0, 170), (0, LH, 170, 310), (0, LH, 310, 480))):
            q = light[b0:b1, a0:a1]; e = q.sum((0, 1)); t_ = e.sum()
            if t_ > 9e3: m_ = q.sum(2); cx, cy_ = (m_ * xx[b0:b1, a0:a1]).sum() / t_, (m_ * yy[b0:b1, a0:a1]).sum() / t_; lamps.append((np.array(((cx - lw / 2) * 8 / 2800., (cy_ - lh / 2) * 8 / 2800., 1.)) * 15.2, 5.2, tuple(e / (e.max() + 1) * 235), min(1.1, t_ / 3.6e5) * (.3 + .7 * float((e.max() - e.min()) / (e.max() + 1)))))
        for lp, rr, col, a in lamps: d = np.float32(lp) - P3; d2 = (d * d).sum(2); ndl = np.clip((Nm * d).sum(2) / np.sqrt(d2 + 1e-3), 0, 1); lampmap += (a / (1 + d2 / (rr * rr)) * (.05 + .95 * ndl))[..., None] * np.float32(col)
        sk = [f_ for f_ in fx if f_[0] == 'shock']; dx = dy = np.zeros((lh, lw), np.float32)
        for _, q, age, amp, c3, col in sk:                                      # a wave that runs across floor, wall and ceiling at true distance, bending the picture as it passes
            d3 = np.sqrt(((np.float32(c3) - P3) ** 2).sum(2)); d3 = np.where(Dp > 150, np.hypot(xx * 8 - q[0], yy * 8 - q[1]) / 170., d3); R0 = 1.5 + 46 * (1 - math.exp(-age * 1.35)); b = (d3 - R0) / (1.5 + 2.2 * age); g = np.exp(-b * b); k = amp * math.exp(-age * 2.5) * min(1, age * 30); lampmap += (np.exp(-(b * 1.4 + .3) ** 2) * k * 1.15)[..., None] * np.float32(col); ax, ay = xx * 8 - q[0], yy * 8 - q[1]; d = np.hypot(ax, ay) + 60.; v = g * np.sin(b * 2.4) * 52 * k; dx, dy = dx + ax / d * v, dy + ay / d * v
        wk = wake(T)
        if wk:                                                                  # his hand drags ink, dust and light along behind it
            sx = sy = sw_ = np.zeros((lh, lw), np.float32)
            for x, y, a, b in wk: g = np.exp(-((xx * 8 - x) ** 2 + (yy * 8 - y) ** 2) / (2 * 330. ** 2)); sx, sy, sw_ = sx + g * a, sy + g * b, sw_ + g
            q = .62 / (1 + .35 * sw_); m_ = np.hypot(sx, sy) * q + 1e-3; q = q * np.minimum(1, 120. / m_) * L; dx, dy = dx - sx * q, dy - sy * q
        lampmap = cv2.GaussianBlur(lampmap, (0, 0), 2.2); lampmap = lampmap / (1 + lampmap.max(2, keepdims=True) / 260.)
        up = lambda z, n=(w, h): cv2.resize(z, n, interpolation=cv2.INTER_LINEAR); shade = 1 - .45 * cv2.GaussianBlur(ink, (0, 0), 5) * L; vg = 1 - .26 * L * np.clip(((xx / lw - .5) ** 2 * 1.5 + (yy / lh - .5) ** 2 * 1.3) * 2, 0, 1); gain = shade * vg * (1 - .8 * max([0.] + [f_[1] for f_ in fx if f_[0] == 'void']) * L)
        dk = dk * up(gain, (sw, sh))[..., None] + (sm.astype(np.float32) / 255 * .92 + .05) * up(lampmap * L, (sw, sh)) * .40
        if st['atom'] > .001: dk = atoms(dk.clip(0, 255).astype(np.uint8), up(Dp, (sw, sh)), st['atom'], T).astype(np.float32)
        dk += up(dust(T, lw, lh)[..., None] * (np.float32((120, 116, 108)) * (.8 + 1.5 * void) + far * 5.) * L, (sw, sh)); dk = dk.clip(0, 255).astype(np.uint8)
        dk = cv2.resize(dk, (w, h), interpolation=cv2.INTER_CUBIC) if s > 1 else dk; bg = dk.copy() if L > .996 else cv2.addWeighted(dk, L, base, 1 - L, 0)
        ctx = dict(T=T, K=K, L=L, size=(w, h), depth=Dp, normal=Nm, matte=m, light=light, lamps=lamps, fx=fx, him=im, view=vr)
        for f_ in HOOKS['room']: bg = f_(bg, ctx)
        ctx['plate'] = bg.copy() if HOOKS['ink'] or HOOKS['final'] else None
        for n_, poly, al, u_ in flats:                                          # each flat of the set gets a pen outline as it leaves
            e = min(1, u_ * 6) * al * (1 - ease((u_ - .5) / .5)); e > .05 and Canvas(bg, T, K, int(T * 4) % 3).outline(np.array(poly) * (w / sw) / K, tuple(v * e + 10 for v in WH), 11, 1, zlib.crc32(n_.encode()) % 50)
        later = draw(bg, T, K, TS)
        if FX:
            bg = cv2.add(bg, up((near * .34 + far * .22 + shaft).clip(0, 255).astype(np.uint8)))
            if sk or wk:
                mp_ = lambda a, b: cv2.resize(np.float32((a * 8 + b) * K + (K * 4 - .5)), (w, h), interpolation=cv2.INTER_LINEAR); bg = cv2.remap(bg, mp_(xx, dx), mp_(yy, dy), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        for f_ in HOOKS['ink']: bg = f_(bg, ctx)
        for f_ in HOOKS['him']: im = f_(im, ctx)
        im = cv2.blendLinear(im, bg, m, 1 - m)
        if FX:                                                                  # coloured light from the drawings catches the edge of him that faces it (never white: that would be an outline)
            a = cv2.resize(m, (lw, lh), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(light, (0, 0), 15); g = np.maximum(0, g - g.min(2, keepdims=True) * 1.05); rim = a * np.clip(1 - cv2.GaussianBlur(a, (0, 0), 6), 0, 1); kiss = (g * (rim * 2.6 + a * .10)[..., None]).clip(0, 90)
            if kiss.max() > 2: im = cv2.add(im, up(kiss.astype(np.uint8)))
        over(im, later)
        for f_ in HOOKS['final']: im = f_(im, ctx)
    return im if VERT else lens(im, T, K)
def load(names=None):
    """import act files; acts/act_1.py ... register their shots on import"""
    import glob, importlib; sys.path.insert(0, HERE + '/acts')
    for f in sorted(glob.glob(HERE + '/acts/act_*.py')):
        n = os.path.basename(f)[:-3]
        if names is None or n in names: importlib.import_module(n)
    try: from cuts import CUT
    except ImportError: CUT = {}
    SHOTS[:] = [s for s in SHOTS if s['name'] not in CUT]
    if FX:
        try: import fx_layer; fx_layer.apply()
        except ImportError: pass
