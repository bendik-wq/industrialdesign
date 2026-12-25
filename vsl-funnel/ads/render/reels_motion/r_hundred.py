"""hundred: "It is easier to borrow 100 million than 1 million"
Behind the real white walls of a real street sits the bank. For 100 million the whole front of a house swings open, for one million you get stuck in the flap. The reason is a glass with 100 marks on it: QUOTA.
TRUE TO SCALE: the glass holds exactly 100 green slabs, one slab = one million = one mark. Fifty thousand is a twentieth of a slab: half a pixel. The load on the hook and on the trolley is 4 x 25 = 100 slabs of the same size.
Walls: ../lab/real_door.py (flat pictures of them from ../longform/sims/real_door_flat.py). Banker: ../longform/sims/giant_ink_parts.py. Sky above the picture: ../lab/giant_ink.py. Shot list and decisions: ../lab/real_door.md"""
import contextlib, math
from vert import *
from motion import *
from vert import at, end                                                   # reel second he says something (motion has its own at)
from vert import MUTE as vert_mute
import motion as M, blend_ink as B, giant_ink as G, giant_ink_parts as P, real_door as RD, world, flow
import vert as _vert; _vert._mt.hair_gaps = lambda im, m, f, *a: (im, m)                              # his hair is lit from behind in this street: the splitting took the bright strands for sky and cut a hole; whole hair looks right on every wall here
pi = math.pi; W = world.get(); G.install(); V3 = P.V3; fr = M.SRCF; END = R['len']; seg_ = lambda T, a, b: ease((T - a) / (b - a))
SH = (R['seg'][0][1] - 16) / F                       # the reel starts at "remember this" (the take before it hides the house and cuts his hair): typed seconds below are those of the first cut
o = lambda t: t - SH
def cut(t): t = o(t); return min((q[0] / F for q in R['seg']), key=lambda q: abs(q - t)) - .0205       # the cut in his footage nearest to second t (half a frame early, so its first frame belongs to it)
C1, C2, C3, C4, C5, C6, C7, C8, C9 = map(cut, (10.97, 14.26, 17.02, 24.40, 24.98, 35.49, 42.58, 47.42, 53.76))
def act(t0, t1, dim=0., **k):
    """a scene that begins and ends exactly on a cut: nothing before it, nothing after it"""
    def d(f): h = lambda c, t: f(c, c.T) if t0 - 1e-3 <= round(c.T * F) / F < t1 - 1e-3 else None; h.__name__ = f.__name__; h.__module__ = f.__module__; shot(t0 - .45, t1, dim=dim, **k)(h); return f
    return d
def spot(T, x, y): v = M.VIEW(max(0., T)); return ((x - v[0, 2]) / v[0, 0], (y - v[1, 2]) / v[1, 1])     # canvas px -> source px
M.FX = False                                                               # full daylight: ink is ink here, not a lamp. No glow on the street and none on him
CY = 510                                                                   # the one height of the captions
CAPY.append((0, END + 1, CY))
PAPER = (26, 20, 15); MONEY = (40, 74, 24); GRAY = tuple(.62 * v for v in WH)
# ================================================================ a stage far away: designed in canvas px of one moment, then nailed to the directions of the real street
class Far:
    def __init__(s, T0, x, y, D=900., roll=0.):
        Q, q, K = W.cam(fr(T0)); s.e = -Q.T @ q; sc = M.VIEW(T0)[0, 0]; f = Q[1]; d = W.ray(T0, spot(T0, x, y))[1]; z = np.array((0, 0, 1.)); u = z - f * (z @ f); u /= np.linalg.norm(u); r = np.cross(f, u); r, u = r * math.cos(roll) + u * math.sin(roll), u * math.cos(roll) - r * math.sin(roll)
        s.k = D / (4 * K[0] * sc); s.O = s.e + d / (d @ f) * D; s.r, s.u, s.f = r, u, f; s.R = np.stack([r, f, u], 1)
    def at(s, x, z, y=0.): x, z, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float), np.asarray(y, float)); return s.O + (x[..., None] * s.r + z[..., None] * s.u + y[..., None] * s.f) * s.k
    def px(s, c, P_, dx=0., dz=0.): P_ = np.asarray(P_, float).reshape(-1, 2); return c.px(s.at(P_[:, 0] + dx, P_[:, 1] + dz))
    def body(s, x, z, px_, turn=0., tip=0., roll=0.): return s.at(x, z), s.R @ P.rz(turn) @ P.rx(tip) @ P.ry(roll), px_ * s.k
class Stand(Far):
    """a stage that stands somewhere in the world: O = its (0, 0), axes right / up / away, k = world units per canvas-like px"""
    def __init__(s, O, k, r=(1, 0, 0), u=(0, 0, 1), f=(0, 1, 0)): s.O, s.k = np.asarray(O, float), k; s.r, s.u, s.f = (np.asarray(q, float) for q in (r, u, f)); s.R = np.stack([s.r, s.f, s.u], 1)
class Local:
    """a part of a stage with its own place, turn and size"""
    def __init__(s, S, x=0., z=0., a=0., k=1.): s.S, s.x, s.z, s.c, s.s, s.kk = S, x, z, math.cos(a), math.sin(a), k; s.a = a
    def at(s, x, z, y=0.): x, z = np.asarray(x, float) * s.kk, np.asarray(z, float) * s.kk; return s.S.at(s.x + x * s.c - z * s.s, s.z + x * s.s + z * s.c, y)
    def px(s, c, P_, dx=0., dz=0.): P_ = np.asarray(P_, float).reshape(-1, 2); return c.px(s.at(P_[:, 0] + dx, P_[:, 1] + dz))
    def body(s, x, z, px_, turn=0., tip=0., roll=0.): b = s.S.body(0, 0, px_ * s.kk, turn, tip, roll - s.a); return s.at(x, z), b[1], b[2]
rect = lambda x0, z0, x1, z1: [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
def panel(c, S, q, col=WH, w=11, paper=PAPER, a=1., seed=1): p = S.px(c, q); c.fill(p, paper, a); w and c.outline(p, col, w, 1., seed)
def line(c, S, q, col=WH, w=11, p=1., seed=1): c.pen(S.px(c, q), col, w, p, seed)
# ================================================================ the people: one banker, one customer
SMALL = lambda n: n.split('_')[0] not in ('lidline', 'mline', 'nail0', 'nail1', 'nail2', 'nail3', 'button0', 'button1', 'pocket', 'hanky', 'band1', 'ear', 'edge')      # what a pen leaves out of a figure as tall as a thumb
def lens(c, pos, anchor=None):
    """the pen bends its lines with his lens, the figures are drawn without it (blend_ink): far above the picture that is 50 px. So a figure is moved until its anchor (his feet, a finger tip) is where the pen would put it"""
    if not c.k1: return pos
    a = np.asarray(pos if anchor is None else anchor, float); q, k = c.px(a)[0], c.k1; c.k1 = 0.; q = q - c.px(a)[0]; c.k1 = k; y = float((c.cr @ (a - c.cp))[1]); return pos + c.cr.T @ (np.array((q[0], 0., -q[1])) * y / (M.Z * M.D * c.cf))
def ink(c, place, pose, w=9., only=None, big=False, white=G.WHITE, extra=(), paper=PAPER):
    """the banker in this pose at place = (where his feet are, turn, size of one unit of his)"""
    pos, rt, sk = place; pos = lens(c, pos); ok = (lambda n: True) if big else SMALL; f = only or (lambda n: True); G.ink(c, G.body(P.banker(**pose), pos=pos, rot=rt, scale=sk, paper=paper, white=white, only=lambda n: ok(n) and f(n)) + list(extra), w=G.px(c, pos + rt @ (V3(0, 0, 6.) * sk), w), tol=.14 if big else .07)
def blink(T, *at_, d=.2): return max([0.] + [math.sin(pi * cl((T - a) / d)) ** .7 for a in at_ if a <= T < a + d])
IDLE = dict(hl=(1.75, -1.0, 3.35), hr=(-1.75, -1.0, 3.35), smile=.4, eye=1.08, lid=(.06, .06), fl=(.55, -.1, 0.), fr=(-.55, -.1, 0.), toe=(.35, -.35), sh=.98, belly=1.)
FOLD = dict(hl=(.55, -1.75, 3.7), hr=(-.55, -1.75, 3.6))                     # hands folded before his waistcoat: polite, he can wait
def doff(q, up, k=1.):
    """he lifts his hat (up 0..1) with the hand on the left of the picture and puts it back"""
    if up <= 0: return q
    q0 = {**P.P0, **q}; Rq, mid = P.headframe(q0); on0 = np.array(mid + Rq @ V3(0, 0, .70)); ph = on0 + V3(-1.0, -.35, 1.35) * up * k; Hw = Rq @ P.rx(-.05) @ P.ry(-.42 * up); hd = ph + Hw @ V3(-1.42, -.1, .16) + V3(-.42, .1, -.30); u = cl(up * 3.); hr = np.array(q0['hr'], float) * (1 - u) + hd * u
    return dict(q, hat=tuple(Rq.T @ (ph - on0)), hatM=Hw, hr=hr, hr_R=P.grip((.75, -.3, .45), (.35, .1, .9)) if u > .5 else None, curl_r=((.55, .95, .5),) * 4, thumb_r=(.4, .4), pole_r=(-1, .3, -.6))
# ================================================================ money: one slab = one million. 100 slabs = the load = the full glass
BW, BH = 156., 17.                                                          # width and height of a slab in the hero glass, canvas px (8.5 px of the finished film)
def slab(c, S, x, z, w=BW, h=BH, col=GRN, lw=5., a=0.):
    L = Local(S, x, z, a); p = L.px(c, rect(-w / 2, 0, w / 2, h)); c.fill(p, MONEY); c.outline(p, col, lw, 1., 3)
def load_(c, S, n=100, cols=4, w=BW, h=BH, lw=5.):
    """n slabs in even columns on a pallet, x from the middle, z = 0 the pallet's top; the fullest layers first"""
    W_ = cols * w; full = n // cols; rest = n % cols; x0 = -W_ / 2; H_ = full * h
    if full: p = S.px(c, rect(x0, 0, -x0, H_)); c.fill(p, MONEY)
    for i in range(full + 1): line(c, S, [(x0, i * h), (-x0, i * h)], GRN if i in (0, full) or i % 5 == 0 else tuple(.62 * v for v in GRN), lw * (1.25 if i in (0, full) else .72), seed=i)
    if full:
        for i in range(cols + 1): line(c, S, [(x0 + i * w, 0), (x0 + i * w, H_)], GRN, lw * (1.25 if i in (0, cols) else .9), seed=40 + i)
    for i in range(rest): slab(c, S, x0 + (i + .5) * w, H_, w, h, lw=lw)
def pallet(c, S, w, z=0.): panel(c, S, rect(-w / 2 - 26, z - 30, w / 2 + 26, z), w=9, seed=4); [panel(c, S, rect(x - 22, z - 62, x + 22, z - 30), w=8, seed=5 + i) for i, x in enumerate((-w / 2 + 10, 0, w / 2 - 10))]
# ================================================================ the glass
def glass(c, S, lev, h=BH, w=BW, n=100, base=True, sign=0, lip=5., lw=12., tick=1.):
    """a tube that holds exactly n slabs. S = stage with (0, 0) = the middle of its floor. lev = slabs in it (a float: 1.05 = one million and fifty thousand). sign = -1 / 1: the board QUOTA on that side, pointing at the top mark"""
    H_ = n * h; r = w / 2 + 11; c.fill(S.px(c, rect(-r, -12, r, H_ + lip)), PAPER, .93)
    if lev > 0:
        c.fill(S.px(c, rect(-w / 2, 0, w / 2, lev * h)), MONEY); k = int(math.ceil(lev - 1e-6))
        for i in range(k): c.pen(S.px(c, [(-w / 2 + 3, min(lev, i + 1) * h - 1.5), (w / 2 - 3, min(lev, i + 1) * h - 1.5)]), GRN, min(5., 5. * (min(lev, i + 1) - i) * 1.2) if i == k - 1 and lev - i < .5 else 4.4, 1., 7 + i % 5, wob=.4)
        for s_ in (-1, 1): c.pen(S.px(c, [(s_ * (w / 2 - 2), 0), (s_ * (w / 2 - 2), lev * h)]), GRN, 5., 1., 3, wob=.4)
    for i in range(1, n + 1):
        z = i * h; L = 74 if i % 50 == 0 else 54 if i % 10 == 0 else 38 if i % 5 == 0 else 24; dark = i <= lev; c.pen(S.px(c, [(r - 5, z), (r - 5 - L * tick, z)]), (16, 34, 10) if dark else WH if i % 10 == 0 else GRAY, 6.5 if i % 10 == 0 else 4.2, 1., 1, wob=0.)
    for s_ in (-1, 1): line(c, S, [(s_ * r, -14), (s_ * r, H_ + lip)], WH, lw, seed=11 + s_)
    base and panel(c, S, rect(-r - 34, -52, r + 34, -12), w=lw * .85, seed=15)
    if sign: x0 = sign * (r + 40); x1 = x0 + sign * 320; a, b = min(x0, x1), max(x0, x1); line(c, S, [(sign * (r - 90), H_), (x0, H_)], WH, 9, seed=16); q = rect(a, H_ - 66, b, H_ + 66); panel(c, S, q, w=10, seed=17); c.words('QUOTA', S.px(c, rect(a + 20, H_ - 46, b - 20, H_ + 46)), 1., WH, fit=True)
    return H_
def deck(c, S, x0, x1, z, side):
    """the little platform beside the mouth of the glass"""
    panel(c, S, rect(x0, z - 26, x1, z), w=9, seed=21); e = x0 if side > 0 else x1; o = x1 if side > 0 else x0; line(c, S, [(o, z - 26), (e + side * 14, z - 150)], WH, 8, seed=22)
def envelope(c, S, x, z, a=0., k=1., text='BONUS', col=WH, open_=0.):
    L = Local(S, x, z, a, k); panel(c, L, rect(-190, -240, 190, 0), col, 11, seed=31); line(c, L, [(-190, 0), (0, -112), (190, 0)], col, 9, seed=33); c.words(text, L.px(c, rect(-160, -222, 160, -116)), 1., col, fit=True); return L
def string(c, S, a, b, w=6): line(c, S, [a, b], WH, w, seed=35)
def dots(c, S, x, z, age, n=9, seed=3, col=WH, size=1.):
    """dust: a few specks that puff out and sink"""
    if not 0 <= age < .8: return
    g = np.random.default_rng(seed); e = 1 - (1 - age / .8) ** 2.4
    for i in range(n): an = g.uniform(.05, pi - .05); v = g.uniform(30, 150) * size; q = S.px(c, [(x + math.cos(an) * v * e, z + math.sin(an) * v * .5 * e - 60 * age * age)])[0]; c.pen([q, q + (3, 0)], col, g.uniform(6, 14) * (1 - age / .8) * size, 1., i)
# ================================================================ the real street goes on above his picture: where awnings and walls cross its top edge, measured in single frames
U_ = 4.424                                                                 # the unit of these marks in source px
EDGES = dict(                                                              # frame: (x on the top edge, x and y of a second point further down the same edge)
    awn_out={188: (703, 632, 106), 208: (752, 665, 106), 232: (724, 729, 18), 256: (603, 625, 60), 270: (558, 600, 75), 279: (536, 577, 75), 301: (470, 561, 82), 318: (548, 672, 70), 335: (328, 444, 98), 349: (305, 372, 90)},
    awn_sign={188: (690, 625, 106), 208: (740, 655, 106), 232: (640, 625, 60), 256: (553, 607, 106), 270: (505, 580, 106), 279: (450, 540, 100), 301: (370, 490, 106), 318: (395, 530, 100), 335: (258, 400, 106), 349: (216, 335, 106)},
    wall5={471: (165, 160, 90), 500: (165, 210, 90), 530: (178, 235, 90), 560: (190, 260, 100), 590: (133, 130, 75), 620: (85, 165, 75), 652: (75, 200, 106)}, awn5={590: (341, 340, 75), 620: (343, 346, 90), 652: (338, 345, 80)},
    awn6={727: (347, 346, 106), 775: (341, 342, 106), 823: (404, 406, 106), 871: (422, 430, 100), 919: (452, 462, 106), 932: (470, 480, 106)}, wall6={727: (128, 240, 106), 775: (130, 240, 106), 823: (205, 330, 106), 871: (260, 345, 90), 919: (237, 340, 85), 932: (250, 355, 85)},
    w34={941: (362, 363, 54), 946: (452, 457, 107), 953: (476, 479, 107), 960: (482, 486, 90), 967: (506, 509, 90), 974: (574, 581, 107), 978: (583, 585, 90)}, s34={960: (50, 22, 100), 967: (83, 54, 100), 974: (217, 192, 107), 978: (258, 228, 107)},
    awn7={1013: (292, 277, 106), 1037: (300, 280, 106), 1073: (308, 287, 106), 1109: (312, 283, 106), 1145: (308, 275, 106), 1181: (292, 262, 106)}, wall7={1013: (560, 462, 60), 1037: (602, 442, 90), 1073: (517, 437, 80), 1109: (557, 440, 90), 1145: (587, 435, 85), 1181: (560, 440, 70)},
    wall8={1463: (252, 297, 106), 1483: (354, 422, 100), 1507: (232, 327, 106), 1531: (147, 232, 106), 1554: (152, 237, 95), 1579: (182, 252, 95)},
    awn8={1617: (297, 302, 60), 1645: (277, 294, 100), 1679: (272, 290, 106), 1712: (270, 284, 106), 1741: (262, 278, 106), 1768: (264, 278, 106)}, wall9={1617: (94, 92, 60), 1645: (117, 125, 75), 1679: (92, 157, 80), 1712: (67, 142, 80), 1741: (57, 122, 75), 1768: (37, 122, 85)})
SHARP = dict(awn_out=(188, 350), awn6=(727, 933), awn7=(1013, 1182), awn8=(1617, 1769), awn5=(590, 653), w34=(941, 979))
_fx = None
def _measure():
    """the marks are typed by eye in a few frames; here the true edge is looked up in every frame of the small copy (its strongest step near the expected place), at two heights, and calmed over time"""
    p = LF + '/sims/rd_edges.npz'; key = str(EDGES) + str(SHARP) + 'b'
    if os.path.exists(p) and str(np.load(p)['key']) == key: d = np.load(p); return {n: d[n] for n in SHARP}
    import pv; o_ = {}
    for n, (a, b) in SHARP.items():
        q = np.full((b - a, 2), np.nan)
        for f, im, m in pv.frames(a / pv.F, b - a):
            if f >= b: break
            P0, P1 = _edge(n, f, y=0., low=240., raw=True); g = cv2.GaussianBlur(im[:70], (0, 0), 1.2).astype(np.float32).mean(2)
            for j, y in enumerate((4, 44)):
                x = P1[0] / 4 + (P0[0] - P1[0]) / 4 * (1 - y / 60.); k = np.arange(-15, 16); xs = x + k
                if xs[0] < 3 or xs[-1] > 956: continue
                row = lambda yy: np.interp(np.r_[xs - 2, xs + 2], np.arange(960), g[yy]); sl = (P1[0] - P0[0]) / 240.; v = np.mean([np.interp(np.r_[xs - 2, xs + 2] + sl * d, np.arange(960), g[y + d]) for d in (-3, 0, 3)], 0); st = np.abs(v[31:] - v[:31]) * np.exp(-(k / 11.) ** 2); i = int(st.argmax()); his = m[max(0, y - 3):y + 4, max(0, int(xs[i]) - 4):int(xs[i]) + 5].max() > .05
                if st[i] > 14 and not his: w_ = st ** 2 * (np.abs(k - k[i]) < 3); q[f - a, j] = (w_ * k).sum() / w_.sum() * 4
        t = np.arange(b - a); r_ = np.zeros_like(q)
        for j in (0, 1):
            ok = np.isfinite(q[:, j])
            if ok.sum() > 5: z = np.interp(t, t[ok], cv2.medianBlur(np.float32(q[ok, j])[:, None], 5)[:, 0]); e = np.exp(-np.arange(-4, 5) ** 2 / 5.); r_[:, j] = np.convolve(np.pad(z, 4, 'edge'), e / e.sum(), 'valid')
        o_[n] = r_
    np.savez(p, key=key, **o_); return o_
_ed = {}
def edge(name, T, y=-6000., low=2160.):
    """that edge now: a point inside the picture (y = low) and one far above it, source px. Between two marked frames it turns with the solved camera"""
    return _edge(name, fr(T), y, low)
def _edge(name, f, y=-6000., low=2160., raw=False):
    global _fx
    m = EDGES[name]; f = int(np.clip(f, min(m), max(m)))
    if (name, f) not in _ed:
        k = sorted(m); j = max(0, min(len(k) - 2, int(np.searchsorted(k, f, 'right')) - 1)); a, b = k[j], k[j + 1]; u = (f - a) / (b - a); q = []
        for i in (0, 1):
            d = []
            for g in (a, b): x0, x1, y1 = m[g]; p = (x0 * U_, 0.) if i == 0 else (x1 * U_, y1 * U_); e, v = W.ray(0, p, g); d.append(v / np.linalg.norm(v))
            v = d[0] * (1 - u) + d[1] * u; e, _ = W.ray(0, (1920, 1080), f); q.append(W.src(0, e + v * 1000, f)[0][0])
        _ed[name, f] = q
    p, r_ = _ed[name, f]
    if not raw and name in SHARP:
        if _fx is None: _fx = _measure()
        a = SHARP[name][0]; d = _fx[name][int(np.clip(f - a, 0, len(_fx[name]) - 1))]; g = lambda y_: d[0] + (d[1] - d[0]) * (y_ - 16.) / 160.; p, r_ = p + (g(p[1]), 0.), r_ + (g(min(r_[1], 240.)), 0.)
    s = (p[0] - r_[0]) / min(-1., p[1] - r_[1]); return np.array([p[0] + (low - p[1]) * s, low]), np.array([p[0] + (y - p[1]) * s, y])
def between(T, left, right, far=9000., f=None):
    """the area between two edges (None = the side of the picture), from inside the picture far up"""
    f = fr(T) if f is None else f; a = _edge(left, f) if left else (np.array([-far, 2160.]), np.array([-far, -6000.])); b = _edge(right, f) if right else (np.array([far, 2160.]), np.array([far, -6000.])); return [a[0], a[1], b[1], b[0]]
AREAS = [((936, 965), [(None, 'w34', (28, 25, 25)), ('w34', None, (212, 202, 192))]), ((965, 985), [('s34', 'w34', (28, 25, 25)), ('w34', None, (212, 202, 192))]),
         ((188, 260), [(None, 'awn_out', (112, 108, 96))]), ((260, 352), [('awn_sign', 'awn_out', (172, 140, 96)), (None, 'awn_sign', (112, 108, 96))]), ((471, 566), [(None, 'wall5', (228, 218, 206))]), ((566, 600), [(None, 'wall5', (222, 210, 196))]), ((600, 656), [(None, 'wall5', (170, 166, 168)), ('wall5', 'awn5', (26, 22, 21))]), ((584, 600), [('wall5', 'awn5', (26, 22, 21))]), ((727, 936), [(None, 'wall6', (176, 178, 182)), ('wall6', 'awn6', (26, 22, 21))]),
         ((1010, 1186), [('awn7', 'wall7', (28, 24, 22)), ('wall7', None, (196, 186, 164))]), ((1460, 1584), [(None, 'wall8', (222, 206, 188))]), ((1614, 1772), [(None, 'wall9', (150, 150, 156)), ('wall9', 'awn8', (26, 22, 21))])]
def _tones(n=5):
    """the real colour of each of these areas just inside the picture, measured once in a few frames; between them it changes slowly"""
    p = LF + '/sims/rd_tones.json'; key = str(AREAS); q = json.load(open(p)) if os.path.exists(p) else {}
    if q.get('key') != key:
        import pv; o_ = {}
        for i, ((f0, f1), L) in enumerate(AREAS):
            for f in np.unique(np.linspace(f0, f1 - 1, n).astype(int)):
                _, im, m = next(pv.frames(int(f) / pv.F, 1))
                for j, (a, b, col) in enumerate(L):
                    k = np.zeros((540, 960), np.uint8); cv2.fillPoly(k, [np.round(np.clip(np.float32(between(0, a, b, f=int(f))), -9000, 9000) / 4 * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); k = (k[2:22] > 250) & (m[2:22] < .02); o_.setdefault(f'{i}_{j}', []).append((int(f), np.median(im[2:22][k], 0).tolist() if k.sum() > 60 else None))
        q = dict(key=key, t=o_); json.dump(q, open(p, 'w'))
    return q['t']
_tn = None
def tone(i, j, f, col):
    global _tn
    if sum(col) < 100: return col                                          # a black awning is black
    if _tn is None: _tn = _tones()
    L = [(g, c) for g, c in _tn[f'{i}_{j}'] if c is not None]; return col if not L else tuple(float(np.interp(f, [g for g, _ in L], [c[k] for _, c in L])) for k in range(3))
def areas(T): f = fr(T); return [(between(T, a, b), tone(i, j, f, col)) for i, ((f0, f1), L) in enumerate(AREAS) if f0 <= f < f1 for j, (a, b, col) in enumerate(L)]
def toned(A):
    """these areas with their colours; the colour first reaches a little over the edge (share 0), so the soft edge has no dark seam"""
    g = np.array(((-16, 0), (-16, 0), (16, 0), (16, 0))); return [(np.array(q) + g, col, 0., 0.) for q, col in A] + [(q, col, .97, .5) for q, col in A]
for k_ in range(4): G.street(k_, solids=lambda T: [q for q, _ in areas(T)], tones=lambda T: toned(areas(T)), fade=300.)
# ================================================================ 1  a bank gives you 100 million: the front of a real house is a door, and it stands open
def bigger(w, du=9.84, u0=-1.3, dv=10.5, v0=24.5):
    """the same real front, two windows wider and one storey higher: its own columns and rows once more, cut where the plaster is plain"""
    t, k = w.tex.t[0], w.tex.k; a = int(round((u0 - w.tex.u0) * k)); n = int(round(du * k)); t = np.concatenate([t[:, :a + n], t[:, a:]], 1); b = int(round((w.tex.v1 - v0) * k)); m = int(round(dv * k)); t = np.concatenate([t[:b + m], t[b:]], 0); q = RD.Wall.__new__(RD.Wall); q.__dict__.update(w.__dict__); q.tex = RD.Tex(t, w.tex.u0 - du, w.tex.v1 + dv, k); return q
def cleaned(w, sharp=None, cell=4.92, c0=8.55, mid=6.18):
    """the front without the tree: one window column and one bare strip were seen clearly, and the house is symmetric, so the others are the same column and the same strip again"""
    t, k = w.tex.t[0].copy(), w.tex.k; X = lambda u: int(round((u - w.tex.u0) * k)); Y = lambda v: int(round((w.tex.v1 - v) * k))
    if sharp is not None: s, ks = sharp.tex.t[0], sharp.tex.k; h, wd = t.shape[:2]; xx, yy = np.meshgrid(np.arange(wd), np.arange(h)); u, v = w.tex.u0 + (xx + .5) / k, w.tex.v1 - (yy + .5) / k; q = cv2.remap(s, np.float32((u - .05 - sharp.tex.u0) * ks - .5), np.float32((sharp.tex.v1 - v) * ks - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); m = np.clip((u - 8.4) / .3, 0, 1) * np.clip((13.6 - v) / .8, 0, 1) * np.clip((13.35 - u) / .3, 0, 1) * np.clip((v + .1) / .4, 0, 1); m = np.float32(m)[..., None]; ok = m[..., 0] > .99; g = np.median(t[ok], 0) / np.median(q[ok], 0); t = (t * (1 - m) + q * g * m).clip(0, 255).astype(np.uint8)
    a, n = X(c0), int(round(cell * k)); src = t[:, a:a + n].copy()
    for i in (1, 2): t[:, a - i * n:a - (i - 1) * n] = src
    e = a - 2 * n; m = int(round(2 * (mid - w.tex.u0) * k)); cols = np.clip(m - np.arange(e), 0, t.shape[1] - 1); t[:, :e] = t[:, cols]; q = RD.Wall.__new__(RD.Wall); q.__dict__.update(w.__dict__); q.tex = RD.Tex(t, w.tex.u0, w.tex.v1, k); return q
TWR = RD.Wall('tower'); TW0 = cleaned(TWR, RD.Wall('tower0') if os.path.exists(LF + '/sims/rd_tower0.npz') else None); TW0.twigs([(-8.2, -.3), (21.1, -.3), (21.1, 36.9), (-8.2, 36.9)]); TW = bigger(bigger(TW0), 0.); U0, U1, V1 = -18.0, 21.05, 57.8
FINS = [(x, V1 + (2.5 if f else 0)) for x0 in (-11.6, -6.7, -1.75, 3.2, 8.1, 13.1) for x, f in ((x0 - .75, 0), (x0 - .6, 1), (x0 + .35, 1), (x0 + .6, 0))]
HOUSE = [(U0, -.3), (U1, -.3), (U1, V1), *FINS[::-1], (U0, V1)]; GATE_ = [(-16.4, -.25), (19.4, -.25), (19.4, 55.8), (-16.4, 55.8)]; GATE = RD.Door(TW, GATE_, 'l', d=2.0)
RD.LUM = lambda N, n0: np.float32((1., 1., 1.)) * (1 + .13 * float(N @ n0 - 1)) + np.float32((.01, -.01, -.03)) * (1 - float(N @ n0))
def swing(T): return math.radians(48. - 13. * math.exp(-max(0., T + .02) / .8) + .3 * math.exp(-max(0., T - 2.0) * 5) * math.sin(max(0., T - 2.0) * 16) * (T > 2.0))
def hall(c, w, x0, x1, z0, z1, deep=(9., 18., 29., 42., 58.), wd=5.5):
    """the bank behind the wall w: ribs that run away into the dark"""
    P_ = lambda *q: c.px(np.stack([w.at(x, z, -y) for x, y, z in q]))
    for i, y in enumerate(deep): c.pen(P_((x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)), tuple(v * (.70 - .13 * i) for v in WH), wd, 1., i)
    for x in (x0, x1):
        for z in (z0, z1): c.pen(P_((x, 2., z), (x, deep[-1], z)), tuple(v * .42 for v in WH), wd * .8, 1., int(x + z) % 9)
A_BANK, A_BANKER, GIVE, HUND, THAN, MILL = at('for a bank,'), at('for a banker'), at('give you 100'), at('100 million'), at('than it is'), at('a million dollars,')
OUT1 = round(1.72 * F) / F - .0205; cam(0, .9, (float(R['md'][2]) - 790) * .9 / 2160, d=0); CY = 510; CAPY[-1] = (0, END + 1, CY)
@act(0, OUT1 + .02)
def gate(c, T):
    with RD.front('tower'), TW.on(c):
        TW.paint(c, HOUSE)
        with GATE.inside(c):
            GATE.room(c); hall(c, TW, -16.4, 19.4, -.25, 55.8)
            sd = seg_(T, .08, .92); S = Stand((6.1 - 7.2 * sd, 3.2, -.25), .0385); L = Stand((9.6 - 1.6 * sd, 9., -.25), .0165); st = math.sin(sd * pi * 6) * (0 < sd < 1); hi = seg_(T, .95, 1.2)
            pallet(c, L, 4 * BW, 62); load_(c, Local(L, 0, 62), 100, 4, lw=5)
            keeper(c, S, 0, 0, T, px_=41., look=.35 - .2 * hi, nod=.05 + .12 * hi, q=dict(doff=hi, smile=.6, lid=(.05 + blink(T, .35, 2.35) * .9,) * 2, fl=(.55 + .3 * st, -.1, .3 * max(0., st)), fr=(-.55 + .3 * st, -.1, .3 * max(0., -st))), w=7.)
        GATE.rim(c); GATE.leaf(c, swing(T))
# ================================================================ the same house, set up in front of us: gate, flap, and the man in it
PXU = 38.; GP = [(3.5, -.25), (19.6, -.25), (19.6, 21.4), (3.5, 21.4)]; MAN = 60.; H0, H1, HV = -8.2, 21.05, 36.9
FIN0 = [(x, HV + (2.5 if f else 0)) for x0 in (-1.75, 3.2, 8.1, 13.1) for x, f in ((x0 - .75, 0), (x0 - .6, 1), (x0 + .35, 1), (x0 + .6, 0))]; HOUSE0 = [(H0, -.3), (H1, -.3), (H1, HV), *FIN0[::-1], (H0, HV)]
FU, FV, FW, FH = 6.9, 5.5, 4.1, 4.9                                          # the flap: middle, sill, width, height. 
NOTHAT = lambda n: n.split('_')[0] not in ('band0', 'band1', 'must', 'mline')
HAIR = P.curve([(.02, .02, -.34, 0), (.80, .80, -.36, .10), (1.02, 1.0, -.34, .10), (1.10, 1.08, -.16, .08), (1.12, 1.10, .10, .05), (1.02, 1.0, .40, 0), (.74, .74, .64, -.04), (.38, .38, .76, -.04), (.02, .02, .79, -.02)], len(P.HAT))
def man(c, place, pose, w=8., half=None, z=3.05):
    """the customer: hair instead of a hat, no moustache, a tie and one sheet of paper. half = 'legs' (what is left outside) or 'top' (what got through)"""
    pos, rt, sk = place; pos = lens(c, pos); q = dict(sh=.92, belly=.84, eye=1.1, **pose); R_ = P.banker(**q); HR_, hm = P.hatframe(R_['q']); R_['dark'] = [(n, P.rings(HAIR, 48) @ HR_.T + hm if n == 'hat' else V) for n, V in R_['dark']]; leg = ('leg', 'shoe'); low = lambda n: n.split('_')[0] in leg or n == 'torso'
    if half: R_ = dict(R_, **{g: [(n, (np.c_[V[:, :2], np.minimum(V[:, 2], z + .75)] if half == 'legs' else np.c_[V[:, :2], np.maximum(V[:, 2], z)]) if n == 'torso' else V) for n, V in R_[g]] for g in ('dark', 'white', 'line')})
    ok = lambda n: NOTHAT(n) and SMALL(n) and (low(n) if half == 'legs' else n.split('_')[0] not in leg if half == 'top' else True) and not (half == 'legs' and n == 'hat'); kw = dict(pos=pos, rot=rt, scale=sk); G.ink(c, G.body(R_, paper=PAPER, only=lambda n: ok(n) and n != 'hat', **kw) + (G.body(R_, paper=(128, 120, 112), only=lambda n: n == 'hat', **kw)[:1] if half != 'legs' else []), w=G.px(c, pos + rt @ (V3(0, 0, 6.) * sk), w), tol=.07)
def lock(c, S, x, z, k=1., col=RED, open_=0.):
    L = Local(S, x, z, 0., k); line(c, L, [(-34, 0), (-34, 46 + 30 * open_), (-20, 66 + 30 * open_), (20, 66 + 30 * open_), (34, 46 + 30 * open_), (34, 0)], col, 11, seed=41); panel(c, L, rect(-56, -82, 56, 4), col, 10, seed=42); line(c, L, [(0, -30), (0, -54)], col, 9, seed=43)
def bare(w, u0, v0, u1, v1, src=(13.9, 1.)):
    """no window here: bare plaster from the right-hand strip of the same front"""
    t, k = w.tex.t[0].copy(), w.tex.k; X = lambda u: int(round((u - w.tex.u0) * k)); Y = lambda v: int(round((w.tex.v1 - v) * k)); h, n = Y(v0) - Y(v1), X(u1) - X(u0); a, b = X(src[0]), Y(src[1]); m = min(n, X(20.6) - a); p = t[b - h:b, a:a + m]; p = np.concatenate([p, p[:, ::-1]], 1)[:, :n]; g = np.minimum(np.minimum(np.arange(n), np.arange(n)[::-1])[None], np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]); g = np.clip(g / (.5 * k), 0, 1)[..., None]; q = t[Y(v1):Y(v0), X(u0):X(u1)]; q[:] = (q * (1 - g) + p * g).astype(np.uint8); z = RD.Wall.__new__(RD.Wall); z.__dict__.update(w.__dict__); z.tex = RD.Tex(t, w.tex.u0, w.tex.v1, k); return z
TWF = bare(TW0, 2.9, .3, 9.2, 13.6)
class Bank:
    """the house front as a set: S = the stage it stands on (canvas px, (0, 0) = left foot of the first window), w = the real wall, moved here"""
    def __init__(s, *k):
        """k = (second, x, y): where the left foot of the first window stands in the picture; several of them = it glides from one to the next"""
        s.k = k; s.set(k[0][0])
    def set(s, T):
        k = s.k; A = [Far(*q, D=130.) for q in k]; S = A[0]
        for i in range(1, len(k)):
            u = seg_(T, k[i - 1][0], k[i][0])
            if u > 0: S.O = S.O * (1 - u) + A[i].O * u; S.k = S.k * (1 - u) + A[i].k * u; Q_, _, V_ = np.linalg.svd(S.R * (1 - u) + A[i].R * u); S.R = Q_ @ V_; S.r, S.f, S.u = S.R.T
        s.S = S; s.w = TWF.moved(s.S.O, s.S.r, s.S.u, -s.S.f, PXU * s.S.k); s.base = TW0.plain((13.9, 2., 20.4, 11.)).moved(s.S.O, s.S.r, s.S.u, -s.S.f, PXU * s.S.k); s.gate = RD.Door(s.w, GP, 'l', d=2.0, soft=1.2)
    def stand(s, u, y=0., v=-.25, k=1.): return Stand(s.w.at(u, v, -y), s.S.k * k, s.w.x, s.w.up, -s.w.n)
    def draw(s, c, T, th, inside=None, legs=None, top=None, chain=0., locks=()):
        s.set(T); w = s.w; s.base.paint(c, [(H0, -90.), (H1, -90.), (H1, -.3), (H0, -.3)], .93); s.base.paint(c, [(H0 - .9, -3.4), (H1 + .9, -3.4), (H1 + .9, -.25), (H0 - .9, -.25)], 1.03); s.base.paint(c, [(H0 - .9, -4.5), (H1 + .9, -4.5), (H1 + .9, -3.4), (H0 - .9, -3.4)], .52); w.paint(c, HOUSE0)
        at_ = s.gate.frame(th); lw = w.moved(at_.o, at_.x, at_.up, at_.n, w.s)
        if th > .002:
            with s.gate.inside(c): s.gate.room(c); hall(c, w, GP[0][0], GP[1][0], -.25, 35.2, wd=8); inside and inside()
            s.gate.rim(c)
        else: q = c.px(w.at(*RD.dense(s.gate.P, 6).T)); c.pen(np.r_[q, q[:1]], (150, 146, 140), 4.5, 1., 5, wob=.2)
        fl = RD.Door(lw, [(FU - FW / 2, FV), (FU + FW / 2, FV), (FU + FW / 2, FV + FH), (FU - FW / 2, FV + FH)], 't', d=.5, soft=1.)
        def outer(at_):
            if legs is None: return
            S = Stand(at_(FU, FV - 3.1 * MAN / PXU, 0.), w.s, at_.x, at_.up, -at_.n)
            with fl.inside(c): fl.room(c)
            fl.rim(c); wob = legs(S); fl.leaf(c, .95 + .10 * wob, back=.6)
            if chain > 0:
                C = Stand(at_(FU, FV + .9, 1.6), s.S.k, at_.x, at_.up, -at_.n); x = np.linspace(-185, 185, 15); q = np.stack([x, 30 * (x / 185) ** 2 - 14], 1); n = int(round(14 * chain))
                for i in range(n): line(c, C, q[i:i + 2] + ((0, 5 * (-1) ** i), (0, 5 * (-1) ** i)), WH, 13 if i % 2 else 8, seed=90 + i)
                for j, (x, p) in enumerate(locks):
                    if p > 0: lock(c, C, x, -74 + 110 * (1 - p), 1.12)
        def inner(at_):
            P_ = lambda *q: c.px(np.stack([at_(u, v, -s.gate.d) for u, v in q])); u0, v0, u1, v1 = s.gate.box; seen = (RD.eye(c.T) - at_((u0 + u1) / 2, (v0 + v1) / 2)) @ at_.n < 0
            for i, x in enumerate(np.linspace(u0, u1, 6) if seen else ()): c.pen(P_((x, v0), (x, v1)), WH if i in (0, 5) else GRAY, 10 if i in (0, 5) else 6, 1., 20 + i)
            for i, z in enumerate((v0, 12.4, v1) if seen else ()): c.pen(P_((u0, z), (u1, z)), WH if i in (0, 3) else GRAY, 10 if i in (0, 3) else 6, 1., 30 + i)
            if top is None or th < .05: return
            with s.gate.inside(c) if th < .62 else contextlib.nullcontext():      # as long as he is still behind the wall he is seen through the hole only
                c.fill(P_((FU - FW / 2, FV), (FU + FW / 2, FV), (FU + FW / 2, FV + FH), (FU - FW / 2, FV + FH)), (150, 140, 128)); top(Stand(at_(FU, FV - 3.05 * MAN / PXU, -s.gate.d), w.s, -at_.x, at_.up, at_.n))
        s.gate.leaf(c, th, outer=outer, inner=inner, ink=PAPER)
def kicking(c, T, power=1.):
    """his legs outside the wall, seen from behind: fn(stage) -> how much the little door on his back shakes"""
    def f(S):
        a = T * 11.; b = .5 + .5 * math.sin(T * 1.9); k = power * (.35 + .65 * b); l, r_ = max(0., math.sin(a)) * k, max(0., -math.sin(a)) * k; man(c, S.body(0, 0, MAN / PXU, turn=pi), dict(fl=(.62 + .5 * l, .1 - 1.1 * l, .1 + 1.5 * l), fr=(-.62 - .5 * r_, .1 - 1.1 * r_, .1 + 1.5 * r_), toe=(.25, -.25)), half='legs'); return k * math.sin(a * 2)
    return f
def host(c, T, B_, u=9.6, ul=None, hat=0., show=0., nod=.08, look=-.1, y=5., bow=0.):
    """the banker in his hall with the hundred slabs behind him"""
    L = B_.stand(min(u + 6.2, 17.4) if ul is None else ul, y + (5. if ul is None else 9.), k=1.0); pallet(c, L, 4 * BW * .58, 62); load_(c, Local(L, 0, 62), 100, 4, w=BW * .58, h=BH * .58, lw=5); q = dict(doff=hat, smile=.65, lean=(0., .5 * bow, 0.), lid=(.05 + blink(T, o(8.1), o(46.9), o(50.4), o(52.3)) * .9,) * 2)
    if show > 0: q |= dict(hl=np.array(FOLD['hl']) * (1 - show) + V3(3.3, -.9, 5.0) * show, hl_R=P.grip((1, -.2, .1), (0, -.3, 1)) if show > .5 else None, curl_l=((.1, .15, .1),) * 4, thumb_l=(1., .2))
    keeper(c, B_.stand(u, y), 0, 0, T, px_=54., look=look, nod=nod, q=q)
OPEN = 128.
cam(OUT1, S0, .5, d=0); WIDE2 = round(o(7.2) * F + 2) / F - .0205; cam(WIDE2, .84, .36, d=0); BK3 = Bank((o(7.9), 610, 2130), (o(10.3), 640, 2230), (o(10.92), 640, 2240))
@act(WIDE2, C1)
def million(c, T):
    th = math.radians(OPEN) * (1 - seg_(T, THAN - .05, THAN + 1.15)); hat = seg_(T, HUND - .05, HUND + .2) * (1 - seg_(T, HUND + .75, HUND + 1.)); shut = T - (THAN + 1.15)
    with W.on(c):
        BK3.draw(c, T, th, inside=lambda: host(c, T, BK3, hat=hat, show=seg_(T, WIDE2 - .1, WIDE2 + .25) * (1 - hat), nod=.08 + .12 * hat), legs=kicking(c, T, .55 + .45 * seg_(T, MILL - .1, MILL + .1)))
        dots(c, BK3.S, 140, 960, shut, 7, 3, (222, 226, 226)); dots(c, BK3.S, 760, 20, shut, 7, 5, (222, 226, 226))
# ================================================================ 2  they've got quotas to hit: a glass on a real roof, he stands on its rim and fills it
def drops(T, t0, z0, z1, g=5200.):
    """a thing let go at t0 at height z0: how high it is now, and when it lands on z1 (canvas px, g in px per second squared)"""
    tl = t0 + math.sqrt(2 * (z0 - z1) / g); u = max(0., min(T, tl) - t0); return z0 - .5 * g * u * u, tl
def grounded(c, S, x, z, place, pose):
    """seen from below, his soles would hang over the edge he stands on: he is let down until the lower shoe touches that line in the picture"""
    pos, rt, sk = place; V = np.concatenate([V for g in ('dark', 'white') for n, V in P.banker(**{k: v for k, v in pose.items() if k in ('fl', 'fr', 'toe', 'lean', 'sh', 'belly')})[g] if n.startswith('shoe')]).reshape(-1, 3); g, e = c.px(np.stack([S.at(x, z), S.at(x, z + 10)])); low = c.px(pos + V @ rt.T * sk)[:, 1].max(); return pos + (S.at(x, z + 10) - S.at(x, z)) * ((low - g[1]) / (g[1] - e[1])), rt, sk
def keeper(c, S, x, z, T, px_=52., look=.6, nod=.15, gz=None, w=9., q=None, turn=0., **k):
    """him on his deck: look = where the head turns (+ = right of the picture)"""
    pose = dict(IDLE, **FOLD); pose.update(head=(look, nod, 0.), gaze=gz or (min(1., max(-1., look * 1.5)), nod * 1.6), breath=.5 + .5 * math.sin(T * 2.4)); pose.update(q or {}); up = pose.pop('doff', 0.); calm = 'hl' not in (q or {}); k.setdefault('only', (lambda n: not n.startswith(('f0', 'f1', 'f2', 'f3')) or not calm and n.endswith('_l' if up > 0 or 'hr' not in q else ('_l', '_r'))) if calm or up > 0 else None); pose = doff(pose, up); ink(c, grounded(c, S, x, z, S.body(x, z, px_, turn), pose), pose, w, **k)
def cheer(q, u):
    if u <= 0: return q
    return dict(q, hl=np.array(q.get('hl', FOLD['hl'])) * (1 - u) + V3(2.7, -.7, 7.7) * u, hr=np.array(q.get('hr', FOLD['hr'])) * (1 - u) + V3(-2.7, -.7, 7.7) * u, pole_l=(1, .2, -.3), pole_r=(-1, .2, -.3), curl_l=((.5, .9, .5),) * 4, curl_r=((.5, .9, .5),) * 4)
GL = 1700.; BH = GL / 100                                                   # height of the glass in canvas px: 100 slabs, one = 8.5 px of the finished film
Q1, HITQ, CLOSE = at("They've got quotas"), at('to hit.'), o(13.58)
fr_ = lambda t: round(t * F) / F - .0205                                    # a cut on a whole frame
QA, QB = fr_(10.50), fr_(10.92)                                              # his hair leaves the footage here: on the word "quotas." we are on his face
cam(C1, .84, .60, d=0); cam(QA, S0, .5, d=0); cam(QB, .84, .66, d=0); cam(QB + .1, .84, .775, d=.8); cam(CLOSE, S0, .5, d=0)
@act(C1, CLOSE)
def quota(c, T):
    if QA <= round(T * F) / F < QB: return
    """the glass stands there from the cut on, a bank does not pop up; all we see is how far it still has to rise"""
    S = Far(o(13.3), 640, 2990); u = cl((T - C1) / (HITQ - .30 - C1)); lev = 34 + 66 * (.6 * ease(u) + .4 * u); yes = seg_(T, HITQ - .34, HITQ - .16)
    with W.on(c):
        L = Local(S, 0, 0); z = GL; glass(c, L, lev, sign=1); deck(c, L, -480, -90, z, 1)
        q = dict(brow=(.4 * yes,) * 2, smile=.4 + .5 * yes, mouth=.55 * yes, lid=(.05 + blink(T, o(12.75)) * .9,) * 2, shrug=.6 * yes); keeper(c, L, -260, z, T, look=.55 * (1 - .8 * yes), nod=.14, q=cheer(q, yes))
# ================================================================ 3  the little banker minions: five of them, five little glasses. A new quarter: all empty again. Then the hand
MIN_, TGT, BOSS, HITN, BON = at('little banker'), at('little targets,'), at('big boss'), at('hit these'), at("you'll get a")
HEY0, HEY1 = (round(q * F) / F - .0205 for q in (at('hey,'), at("and you'll") - .04))      # "hey, hit these numbers": he plays the boss himself, his face alone
cam(C3, .84, .5, d=0); cam(HEY0, S0, .5, d=0); cam(HEY1, .84, .5, d=0)
HH = 7.6                                                                   # a slab in a small glass (100 of them again)
def giant_hand(c, x, y, k, T, lean=0., pinch=1., far=9.):
    """the boss: a hand as big as a car. (x, y) = where thumb and finger meet, canvas px, k = canvas px per unit of his, lean = where the arm comes from (0 = straight from above, 1.2 = from the right)"""
    S = Far(T, x, y, D=600.); at_ = P.PINCH['at'](1); cu = tuple(tuple(a * pinch + b * (1 - pinch) for a, b in zip(p, (.25, .35, .3))) for p in P.PINCH['curl']); Rh = P.grip((.10, -.22, -1.), (-1., -.55, .0)); q = dict(hl=V3(0, 0, 0), hl_R=Rh, curl_l=cu, thumb_l=P.PINCH['thumb'], pole_l=(0., 1., .2), arm=1.); R_ = P.banker(**q); tip = Rh @ at_; sk = k * S.k; Rb = S.R @ P.ry(lean)
    arm = P.tube(P.curve([Rh @ V3(0, 0, -.30) + V3(.0, .2, 0), V3(.35, .5, 1.6), V3(.8, 1.0, 5.5), V3(1.2 + .1 * (far - 9), 1.5, far)], 34), np.interp(np.linspace(0, 1, 34), (0, .06, 1), (.36, .44, .70)), 22); R_['dark'] = [(n, arm if n == 'arm_l' else V) for n, V in R_['dark']]
    keep = ('arm_l', 'cuff_l', 'palm_l', 'thumb_l', 'f0_l', 'f1_l', 'f2_l', 'f3_l', 'nail0_l', 'nail1_l', 'nail2_l', 'nail3_l')
    with W.on(c): G.ink(c, G.body(R_, pos=lens(c, S.O - Rb @ tip * sk, S.O), rot=Rb, scale=sk, paper=PAPER, only=lambda n: n in keep), w=G.px(c, S.O, 13), tol=.14)
@act(C3, C4)
def minions(c, T):
    if HEY0 <= round(T * F) / F < HEY1: return
    S = Far(o(20.5), 1080, 2790); X = (-690, 0, 690); LV = (0, 2, 1); h = 8.4; pw = 49.
    hx, hy = keys(T, (BOSS - .2, (2700., 820.)), (BOSS + .55, (1190., 960.)), (BON - .02, (1190., 960.)), (BON + .2, (1190., 1030.)), (BON + .46, (1190., 950.))); look = seg_(T, BOSS + .1, BOSS + .5); bon = seg_(T, BON + .1, BON + .5)
    with W.on(c):
        for i, (x, lv) in enumerate(zip(X, LV)):
            t0 = C3 + .1 + .10 * abs(i - 1)
            go = TGT - .06 + .11 * i; fall = max(0., T - go); lev = max(float(lv), 100. - .5 * 900. * fall * fall); L = Local(S, x, 0); H_ = glass(c, L, lev, h=h, w=112., lw=10., tick=.8, lip=6.); a = T * 2.1 + i * 1.7
            yes = seg_(T, t0, t0 + .25) * (1 - seg_(T, go, go + .16)); dn = seg_(T, go + .03, go + .3) * (1 - look); aim = math.atan2(hx - 1080. - x, 800.) * 1.1
            q = dict(lid=(.08 + blink(T, o(18.3 + .1 * i), o(20.4 + .3 * ((i * 2) % 3)), o(22.3 + .2 * i)) * .9,) * 2, brow=(.7 * look + .3 * dn,) * 2, browz=(.9 * dn,) * 2, smile=.35 + .4 * yes - .9 * dn * (1 - look) + .5 * bon, mouth=.5 * yes, fl=(.55, -.1, 0), fr=(-.55, -.1, 0)); nod = .08 + .62 * dn - .36 * look + .12 * bon; lk = aim * look + .10 * math.sin(a * .5) * (1 - look) * (1 - dn)
            keeper(c, L, 0, H_ + 6, T, px_=pw, look=lk, nod=nod, q=cheer(q, yes), w=8.5)
        if T > BOSS - .2:
            x, z = hx - 1080., 2790. - hy; sw = .16 * math.sin((T - BOSS) * 4.6) * math.exp(-max(0., T - BOSS - .5) * .55); string(c, S, (x, z), (x + 80 * math.sin(sw), z - 60)); envelope(c, S, x + 80 * math.sin(sw), z - 60, sw, 1.05)
    if T > BOSS - .2: giant_hand(c, hx, hy, 300., T, lean=1.12)
# ================================================================ 4  how are these people gonna hit their targets: not by doing your little million
HOW, TARG, BONUS, NOT1, MIL, LOAN1, NOT2, SHIT, FIFTY, LOAN2 = at('how are these'), at('hit their targets'), at('get their bonus?'), at("It's not by doing", 0, o(29.)), at('million dollar loan'), at('loan.', 0, o(31.)), at("It's not by doing", 0, o(32.)), at('shitty'), at('fifty'), at('loan.', 0, o(34.))
cam(C4, S0, .5, d=0); cam(C5, .84, .38, d=0); NO0, NO1 = fr_(at("It's not by doing") - .06), fr_(at('million dollar loan') - .98); cam(NO0, S0, .5, d=0); cam(NO1, .84, .38, d=0)      # "it's not by doing": his face, then what it is not
WHIP = round(at('your shitty') * F) / F - .0205                             # he turns round in the street: that second belongs to his face
def prize(c, S, side, T, k=.72, sw=1.): z = GL + 420; string(c, S, (side * 262, z), (side * 262, z - 80)); line(c, S, [(side * 436, GL + 66), (side * 436, z), (side * 225, z)], WH, 9, seed=81); return envelope(c, S, side * 262, z - 80, .05 * sw * math.sin(T * 1.7), k)
@act(C5, WHIP)
def one_million(c, T):
    if NO0 <= round(T * F) / F < NO1: return
    S = Far(o(29.), 1545, 2985); H_ = GL; let = MIL - .10; zz, land = drops(T, let, H_ + 40, 2., g=8600.); lev = 0. if T < land else 1.
    reach_ = seg_(T, BONUS - .15, BONUS + .15) * (1 - seg_(T, BONUS + .55, BONUS + .8)); hold = seg_(T, NOT1 - .1, NOT1 + .3); lean = seg_(T, let - .35, let) * (1 - seg_(T, land + .75, land + 1.05)); peer = seg_(T, land - .35, land) * (1 - seg_(T, land + .8, land + 1.05)); us = seg_(T, land + .85, land + 1.1); lv_ = seg_(T, HOW + .1, HOW + .5) * (1 - seg_(T, BONUS - .4, BONUS - .1))
    with W.on(c):
        glass(c, S, lev, sign=1); deck(c, S, -500, -90, H_, 1); prize(c, S, 1, T)
        if hold > 0 and T < land: x = -150 * (1 - lean); slab(c, S, x if T < let else 0, H_ + 158 - 118 * lean if T < let else zz, lw=6)
        q = dict(lean=(0., .10 * lean + .12 * reach_, 0.), brow=(.5 * reach_ + .2,) * 2, browz=(.8 * max(peer, lv_),) * 2, smile=.3 - .9 * us - .4 * lv_, lid=(.06 + .25 * us + blink(T, o(26.1), o(27.4), o(29.8), o(32.75)) * .9,) * 2, mouth=.25 * reach_)
        if reach_ > 0: q |= dict(hl=V3(.55, -1.75, 3.7) * (1 - reach_) + V3(4.1, -.6, 7.2) * reach_, pole_l=(1, .2, -.3), curl_l=((.1, .2, .2),) * 4, hl_R=P.grip((1, 0, .25), (0, -1, 0)) if reach_ > .5 else None, arm=1. + .25 * reach_)
        if hold > 0: a = hold * (1 - seg_(T, land + .7, land + 1.0)); q |= dict(hl=V3(.55, -1.75, 3.7) * (1 - a) + (V3(2.6, -1.6, 3.9) * (1 - lean) + V3(3.6, -1.2, 2.9) * lean) * a, hr=V3(-.55, -1.75, 3.6) * (1 - a) + (V3(.6, -1.9, 3.9) * (1 - lean) + V3(1.9, -1.7, 2.9) * lean) * a, hl_R=P.grip((.6, -.6, .1), (0, 0, 1.)) if a > .5 else None, hr_R=P.grip((.6, -.6, .1), (0, 0, 1.)) if a > .5 else None, curl_l=((.15, .3, .2),) * 4, curl_r=((.15, .3, .2),) * 4)
        keeper(c, S, -275 + 60 * reach_, H_, T, look=.55 * (1 - .9 * us), nod=.1 - .32 * reach_ + .55 * max(peer, lv_) + .12 * hold, q=q)
# ================================================================ 6  the big one: a wagon with 10 x 10 slabs, all of it into the glass, exactly full on "target". Then the glass is a floor and he can walk over to his bonus
GETM, MULTI, OUT_, TARG2, BON2 = at('get money'), at('multi-million'), at('So it goes'), at('target', 0, o(41.)), at('bonus.', 0, o(42.))
cam(C6, .84, .64, d=0)
N0 = 1; FLOW = (MULTI + .10, TARG2 + .02)                                      # the first million of scene 4 is still in there: 99 of the wagon's 100 fill the glass
def launched(T): u = cl((T - FLOW[0]) / (FLOW[1] - FLOW[0] - .42)); return 99 * (.55 * u ** 2.2 + .45 * u)      # slabs that have left the wagon
_la = np.interp(np.arange(1, 100), [launched(t) for t in np.linspace(*FLOW, 600)], np.linspace(*FLOW, 600)); _la[-1] = FLOW[1] - .42      # when slab i leaves
@act(C6, C7)
def big_one(c, T):
    S = Far(o(38.5), 610, 3120); H_ = GL; dz = H_; x1 = 1900.; roll = 1500 * (1 - out(cl((T - C6 - .30) / 1.25), 2.4)); xw = 590. + roll; fl = .42; gone = int((_la <= T).sum()); lev = float(N0 + (_la + fl <= T).sum()); ding = T - (_la[98] + fl); jolt = 12 * math.exp(-max(0., ding) * 9) * math.sin(max(0., ding) * 40); w10 = 10 * BW; wz = dz + 74
    walk = cl((ding - .12) / .72); wx = 262. - 336. * ease(walk); got = seg_(T, BON2 - .16, BON2 + .08); step_ = math.sin(walk * pi * 4) * (0 < walk < 1)
    with W.on(c):
        deck(c, S, 90, x1 + 400, dz, -1); [line(c, S, [(x, dz - 26), (x + 46, dz - 120)], GRAY, 7, seed=60 + i) for i, x in enumerate(np.arange(420, 2000, 330))]
        glass(c, Local(S, 0, jolt), lev, sign=-1); Lp = None
        if got <= 0: Lp = prize(c, S, -1, T, sw=1. + 3 * (ding > 0))
        else: z = GL + 420; string(c, S, (-262, z), (-262 + 24 * math.sin(T * 9), z - 80)); line(c, S, [(-436, GL + 66), (-436, z), (-225, z)], WH, 9, seed=81)
        rows, part = divmod(100 - gone, 10)
        for i, x in enumerate((xw + 170, xw + w10 - 170)): a = roll / 52.; q = [(x + 50 * math.cos(b), dz + 50 + 50 * math.sin(b)) for b in np.linspace(0, 2 * pi, 26)]; c.fill(S.px(c, q), PAPER); line(c, S, q, WH, 9, seed=70 + i); [line(c, S, [(x, dz + 50), (x + 46 * math.cos(b - a), dz + 50 + 46 * math.sin(b - a))], WH, 5, seed=72 + j) for j, b in enumerate(np.arange(5) * 2 * pi / 5)]
        L = Local(S, xw + w10 / 2, wz); load_(c, L, 10 * rows, 10, lw=5); [slab(c, L, -w10 / 2 + (9 - j + .5) * BW, rows * BH) for j in range(part)]; panel(c, S, rect(xw - 26, wz - 22, xw + w10 + 26, wz), w=9, seed=77)
        for i in range(gone):                                                # in the air: up out of the wagon, over the rim, down the glass
            u = (T - _la[i]) / fl
            if 0 <= u < 1:
                r_, j = divmod(99 - i, 10); a = np.array((xw + (j + .5) * BW, wz + r_ * BH)); top = np.array((0., H_ + 40)); lz = min(99., N0 + i) * BH
                if u < .62: v = u / .62; p = a * (1 - v) + top * v; p[1] += 190 * math.sin(pi * v); an = -.5 * math.sin(pi * v)
                else: v = (u - .62) / .38; p = np.array((0., top[1] + (lz - top[1]) * v * v)); an = 0.
                slab(c, S, p[0], p[1], a=an)
        look = -.45 + 1.0 * seg_(T, C6 + .35, C6 + .7) - 1.0 * seg_(T, MULTI - .1, MULTI + .25); q = dict(brow=(.5 * seg_(T, C6 + .3, C6 + .6) + .4 * got,) * 2, smile=.35 + .6 * seg_(T, GETM, GETM + .4), lid=(.05 + blink(T, o(36.3), o(38.8), o(40.2)) * .9,) * 2, mouth=.4 * got, must=.3 * got, fl=(.55 + .3 * step_, -.1, .35 * max(0., step_)), fr=(-.55 + .3 * step_, -.1, .35 * max(0., -step_)))
        nod = .1 + .34 * seg_(T, FLOW[0], FLOW[0] + .3) - .34 * seg_(T, FLOW[1] - 1.2, FLOW[1]) - .1 * got
        up_ = seg_(T, BON2 - .5, BON2 - .16); q |= dict(hr=V3(-.55, -1.75, 3.6) * (1 - up_) + V3(-2.6, -.8, 7.6 - .6 * got) * up_, curl_r=((.5, .8, .4),) * 4, pole_r=(-1, .2, -.4)) if up_ > 0 else {}
        keeper(c, S, wx if ding > 0 else 262., dz + abs(step_) * 10, T, look=look + .6 * got, nod=nod, q=q)
        if got > 0: envelope(c, S, wx - 2.6 * 52 + 10, dz + 7.4 * 52 + 20 * got, .10 * math.sin((T - BON2) * 14) * math.exp(-max(0., T - BON2) * 5), .72)

# ================================================================ 5  nor by doing your shitty little fifty thousand: the foot of the glass from close by, on a real white wall. The slip is a twentieth of a slab
WALL5 = fr_(31.88); cam(WHIP, S0, .5, d=0); OFF5 = fr_(at('dollar loan.', 0, FIFTY) - .02); cam(WALL5, .84, .38, d=0); cam(OFF5, S0, .5, d=0); K5 = 4.; DROP = at('fifty') + .02      # "dollar loan." is his face again (his hair is cut there)
@act(WALL5, OFF5)
def fifty(c, T):
    S = Far(OFF5 - .1, 1480, 2800); h = BH * K5; y0 = h; hang = 620 - 470 * seg_(T, WALL5 + .1, DROP - .3); let = DROP; zz, land = drops(T, let, y0 + 150, y0, g=2600.); lev = 1.05 if T >= land else 1.; back_ = seg_(T, land + .1, land + .5)
    with W.on(c):
        H5 = glass(c, S, lev, h=h, w=BW * 2.7, n=27, lw=15., tick=2.2, lip=0.); rr = BW * 1.35 + 11; zz_ = [(-rr, H5 + 40), (-rr * .30, H5 + 112), (rr * .02, H5), (rr * .34, H5 + 112), (rr, H5 + 48)]      # the break line of a technical drawing: it goes on, there is no room for all of it (and the caption stays free)
        c.fill(S.px(c, zz_ + [(rr, H5), (-rr, H5)]), PAPER, .93); line(c, S, [(-rr, H5 - 30), *zz_, (rr, H5 - 30)], WH, 13, seed=52); z = y0 + (150 if T < let else 150 + 260 * back_) + (hang - 150 if T < DROP - .3 else 0)
        if T < land: c.fill(S.px(c, rect(-140, (z if T < let else zz), 140, (z if T < let else zz) + h * .05)), GRN)
        g = 16 + 26 * seg_(T, let - .06, let + .04); p = S.px(c, [(0, z + 560)])[0]
        for s_ in (-1, 1): line(c, S, [(s_ * 60, z + 560), (s_ * (60 + g * .8), z + 300), (s_ * g, z - 4)], WH, 15, seed=50 + s_)
    giant_hand(c, p[0], p[1], 190., T, lean=1.02, pinch=.9, far=19.)
# ================================================================ 7  little business, a lot of risk: he is still stuck. Then the gate opens for somebody else, with him on it
LB, RISK, BIGB, LESS, LM, HARD, BM, EASY, JUST, PRES, PROP = at('little business'), at('risk,', 0, o(44.)), at('big business'), at('less risk'), at('Little money'), at('hard to get'), at('big money'), at('easy to get'), at('just a matter'), at('presenting'), at('properly.')
C7B = fr_(at('a lot of risk') - .95); cam(C7, S0, .5, d=0); cam(C7B, .84, (float(R['md'][int(C7 * F) + 4]) - 1255) * .84 / 2160, d=0); C8B = fr_(at('big money') - .36); cam(C8, S0, .5, d=0); cam(C8B, .84, (float(R['md'][int(C8 * F) + 4]) - 1255) * .84 / 2160, d=0);      # "little money, hard to get": his face
BK7, BK8 = Bank((o(45.6), 640, 2235)), Bank((o(49.4), 727, 2130), (o(50.6), 720, 2090), (o(52.6), 700, 2090))
import vert as V_
def scraps(old=V_.alone):
    """where the set stands behind his head, bits of the real street that the cut-out kept at the edge of his hair show up against the plain wall: a yellow and a green sign. Only what has the colour of a sign and touches his outline goes (a rule for the grey trunk beside his jaw bit into his cheek: dropped)"""
    lo, hi = fr(C7B + .05), fr(C8 - .05); HD = np.load(LF + '/head.npz')['h']
    def f(m, g, im):
        m = old(m, g, im); n = m.shape[0]
        if HD[g][1] > 45: e = np.clip((np.arange(n // 40 + 1) / n * 2160 - 8) / 30, 0, 1)[:, None].astype(np.float32); m = m.copy(); m[:len(e)] *= e      # one loose hair that touches the top edge must not melt the whole crown of his head
        if not lo <= g <= hi: return m
        h, w = m.shape; k = w / 3840; x, top, l, r_ = HD[g] * k; q = (im if im.shape[:2] == (h, w) else cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)); q = cv2.GaussianBlur(q, (0, 0), max(.5, 3 * k)).astype(np.float32); b, gr, rd = q[..., 0], q[..., 1], q[..., 2]; W_ = r_ - l; Y, X = np.ogrid[:h, :w]
        sign = (gr - b > 45) & (rd - gr < 45); core = cv2.erode(np.uint8(m > .6), np.ones((int(70 * k) | 1,) * 2, np.uint8)); big = lambda a, n: cv2.dilate(np.uint8(a), np.ones((max(3, int(n * k) | 1),) * 2, np.uint8)).astype(np.float32); bad = big(sign & (X > x + .3 * W_) & (core == 0), 34)
        return m * (1 - cv2.GaussianBlur(bad, (0, 0), max(.6, 4 * k)))
    return f
if not getattr(V_, '_scraps', 0): V_._scraps = 1; V_.alone = scraps()
@act(C7B, C8)
def carried(c, T):
    th = math.radians(OPEN) * seg_(T, BIGB - .12, BIGB + 1.35); ch = seg_(T, RISK - .45, RISK - .1); lk = [(-128, into(seg(T, RISK - .16, .18), 2)), (128, into(seg(T, RISK + .2, .18), 2))]; hat = seg_(T, LESS - .1, LESS + .2) * (1 - seg_(T, LESS + .7, LESS + 1.))
    with W.on(c): BK7.draw(c, T, th, inside=lambda: host(c, T, BK7, u=14.6, ul=9.4, hat=hat, nod=.08 + .12 * hat), legs=kicking(c, T, .45 + .55 * seg_(T, BIGB, BIGB + .2)), top=lambda S: stuck(c, S, T, BK7), chain=ch, locks=lk)
def stuck(c, S, T, B_, look=0.):
    """what got through: head, arms, tie, from the bank's side"""
    a = T * 7.; pu = .5 + .5 * math.sin(T * 2.6); man(c, S.body(0, 0, MAN / PXU, turn=-.55, roll=.07 * math.sin(a) * pu), dict(hl=(1.75, -1.3, 3.15), hr=(-1.75, -1.3, 3.15), hl_R=P.grip((.3, -1, .1), (0, 0, -1)), hr_R=P.grip((-.3, -1, .1), (0, 0, -1)), shrug=.5 + .4 * pu, head=(.75 * look + .1 * math.sin(a * .5) * (1 - look), .10 - .10 * pu, .08 * math.sin(a)), gaze=(look, .1), lid=(.35 * pu * (1 - look), .35 * pu * (1 - look)), brow=(.3 + .3 * look,) * 2, browz=(.9 - .5 * look,) * 2, smile=-.5 + .5 * look, mouth=.18 * pu), half='top')
OUT_M = JUST - .55; LAND_M = OUT_M + .36
@act(C8B, C9)
def properly(c, T):
    hat = seg_(T, PROP - .1, PROP + .1); show = seg_(T, BM - .05, BM + .3) * (1 - seg_(T, JUST, JUST + .3)); look = seg_(T, BM + .1, BM + .45); free = T >= OUT_M
    with W.on(c):
        BK8.draw(c, T, math.radians(OPEN), inside=lambda: host(c, T, BK8, u=14.8, ul=9.4, hat=hat, show=show, look=-.35 * free - .1, nod=.10 + .16 * hat, bow=.5 * hat), top=None if free else (lambda S: stuck(c, S, T, BK8, look)))
        if free:
            a = np.array((2.6, 3.5)); b = np.array((6.0, -.25)); u = cl((T - OUT_M) / .36); p = a + (b - a) * np.array((u, u * u)) + (0, 1.5 * math.sin(pi * u)); sq = math.exp(-max(0., T - LAND_M) * 9) * math.cos((T - LAND_M) * 20) * (T > LAND_M); up = seg_(T, LAND_M + .15, LAND_M + .5); tie = seg_(T, JUST + .12, JUST + .35) * (1 - seg_(T, JUST + .8, JUST + 1.0)); pap = seg_(T, PRES + .1, PRES + .45); S = BK8.stand(p[0], -.7, p[1])
            q = dict(head=(.55 * up, .18 * (1 - up) + .10 * tie, 0.), gaze=(.6 * up, .15), smile=.1 + .5 * pap, brow=(.3 * up,) * 2, lid=(.1 + blink(T, LAND_M + .4) * .9,) * 2, lean=(0., .25 * (1 - up), 0.), hl=V3(1.6, -.9, 3.2) * (1 - tie) + V3(.35, -1.75, 5.5) * tie, hr=V3(-1.6, -.9, 3.2) * (1 - tie) + V3(-.25, -1.75, 5.0) * tie, fl=(.55, -.1, 0), fr=(-.55, -.1, 0), toe=(.3, -.3))
            if pap > 0: q |= dict(hl=np.array(q['hl']) * (1 - pap) + V3(1.15, -1.9, 4.5) * pap, hr=np.array(q['hr']) * (1 - pap) + V3(-1.0, -1.9, 4.5) * pap)
            man(c, S.body(0, 0, 54. * (1 + .06 * sq)), q)
            if pap > .2: L = Local(S, 4, 54 * 4.4); g = 78 * (.6 + .4 * pap); pq = L.px(c, rect(-g, -6, g, 168 * pap)); c.fill(pq, G.WHITE); c.outline(pq, PAPER, 5, 1., 8); [line(c, L, [(-g * .66, 134 * pap - i * 34), (g * (.66 if i < 3 else .1), 134 * pap - i * 34)], PAPER, 6, seed=60 + i) for i in range(4)]
# ================================================================ 8  so let's remember this: a wall in a street, nothing else. Then a thin line runs up the plaster, all the way round, and the wall gives way: second 0
LARG, THAN2, SMAL, LAST = at('larger amounts'), at('than it is', 0, o(59.)), at('smaller amounts'), at('of money.', 0, o(61.)); WIDE9 = LARG - .45
cam(C9, S0, .5, d=0); cam(WIDE9, .84, (float(R['md'][int(C9 * F) + 4]) - 900) * .84 / 2160, d=.8)
PW = RD.Wall('plaster') if os.path.exists(LF + '/sims/rd_plaster.npz') else None; G0, G1, GB, GT = 1.1, 17.6, -17., (11.9, 9.6); WG = [(G0, GB), (G1, GB), (G1, GT[1]), (G0, GT[0])]; k_ = .1; SX, SY = 11.6, -5.6; WS = [(SX, SY), (SX + (G1 - G0) * k_, SY), (SX + (G1 - G0) * k_, SY + (GT[1] - GB) * k_), (SX, SY + (GT[0] - GB) * k_)]      # the small one is the large one divided by ten: a hundredth of its area
def roof9(T, f=None):
    """the top of that wall, from two points of its edge"""
    f = fr(T) if f is None else f; q = [W.src(0, (lambda e, d: e + d / np.linalg.norm(d) * 30)(*W.ray(0, p, 1380)), f)[0][0] for p in ((1560, 0), (3120, 262))]; a, b = q; k = (b[1] - a[1]) / (b[0] - a[0]); return [(-9000., a[1] + (-9000 - a[0]) * k), tuple(b), (b[0], 2160.), (-9000., 2160.)]
G.street(2, notsky=lambda T: [roof9(T)], solids=lambda T: [roof9(T)], tones=lambda T: [(np.array(roof9(T)) + ((0, -16), (0, -16), (0, 0), (0, 0)), (236, 228, 218), 0., 0.), (roof9(T), (236, 228, 218), .97, .5)], fade=300.)
def saw(c, L, p, w=8.5):
    """a thin cut in the plaster: a dark line with a lit edge"""
    if p > 0: q = c.px(np.concatenate([PW.at(*np.linspace(a, b, 24).T) for a, b in zip(L, L[1:])])); c.pen(q, (62, 58, 55), w, p, 3, wob=.2); c.pen(q + (w * .7, w * .35), (250, 248, 246), w * .5, p, 3, wob=.2)
def bluer(c, T, k=(1.10, 1.01, .88)):
    """no sky of its own in this take, only a white wall: what goes on above it gets the blue of the first take"""
    q = np.array(roof9(T)[:2]) * M.VIEW(T)[0, 0] + M.VIEW(T)[:2, 2]
    def f(im):
        h, w = im.shape[:2]; K = w / M.W; m = RD.mask((w, h), [np.array([q[0], q[1], (q[1][0] + 4000, q[1][1]), (9000, -9000), (-9000, -9000)])], K); m = cv2.GaussianBlur(m, (0, 0), 3 * K + .3).astype(np.float32)[..., None] / 255; n = int(min(h, max(q[:, 1]) * K + 40 * K + 200 * K)); im[:n] = (im[:n] * (1 + (np.float32(k) - 1) * m[:n])).clip(0, 255).astype(np.uint8)
    c._do(f)
@act(WIDE9, END + 1)
def cut_line(c, T):
    bluer(c, T)
    if PW is None: return
    t0 = LAST - .74; u = max(0., T - t0) / (END - t0); th = math.radians(35.) * into(u, 1.75)
    with PW.on(c):
        if th > .004:
            D_ = RD.Door(PW, WG, 'r', d=1.6, soft=1.)
            with D_.inside(c): D_.room(c); hall(c, PW, G0, G1, GB, 10.6, deep=(5., 10., 16., 24., 34.), wd=8)
            D_.rim(c); at_ = D_.leaf(c, th); q = c.px(at_(*np.array(WS + WS[:1]).T)); c.pen(q, (62, 58, 55), 6.5, 1., 4, wob=.2)
        else: saw(c, [WG[0], WG[3], WG[2], WG[1]], ease((T - (LARG - .1)) / 1.75)); saw(c, WS + WS[:1], ease((T - (SMAL - .05)) / .75), 6.5)
