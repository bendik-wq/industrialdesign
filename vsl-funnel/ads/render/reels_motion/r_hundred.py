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
pi = math.pi; W = world.get(); G.install(); V3 = P.V3; fr = M.SRCF; END = R['len']; seg_ = lambda T, a, b: ease((T - a) / (b - a))
SH = 43 * 1001 / 24000 if R['seg'][0][1] > 40 else 0.                       # the reel starts at "remember this" (the take before it hides the house and cuts his hair): typed seconds below are those of the first cut
o = lambda t: t - SH
def cut(t): t = o(t); return min((q[0] / F for q in R['seg']), key=lambda q: abs(q - t)) - .0205       # the cut in his footage nearest to second t (half a frame early, so its first frame belongs to it)
C1, C2, C3, C4, C5, C6, C7, C8, C9 = map(cut, (10.97, 14.26, 17.02, 24.40, 24.98, 35.49, 42.58, 47.42, 53.76))
def act(t0, t1, dim=0., **k):
    """a scene that begins and ends exactly on a cut: nothing before it, nothing after it"""
    def d(f): h = lambda c, t: f(c, c.T) if t0 - 1e-3 <= round(c.T * F) / F < t1 - 1e-3 else None; h.__name__ = f.__name__; h.__module__ = f.__module__; shot(t0 - .45, t1, dim=dim, **k)(h); return f
    return d
def spot(T, x, y): v = M.VIEW(max(0., T)); return ((x - v[0, 2]) / v[0, 0], (y - v[1, 2]) / v[1, 1])     # canvas px -> source px
CY = 560                                                                   # the one height of the captions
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
def ink(c, place, pose, w=9., only=None, big=False, white=G.WHITE, extra=(), paper=PAPER):
    """the banker in this pose at place = (where his feet are, turn, size of one unit of his)"""
    pos, rt, sk = place; ok = (lambda n: True) if big else SMALL; f = only or (lambda n: True); G.ink(c, G.body(P.banker(**pose), pos=pos, rot=rt, scale=sk, paper=paper, white=white, only=lambda n: ok(n) and f(n)) + list(extra), w=G.px(c, pos + rt @ (V3(0, 0, 6.) * sk), w), tol=.14 if big else .07)
def blink(T, *at_, d=.2): return max([0.] + [math.sin(pi * cl((T - a) / d)) ** .7 for a in at_ if a <= T < a + d])
IDLE = dict(hl=(1.75, -1.0, 3.35), hr=(-1.75, -1.0, 3.35), smile=.4, eye=1.08, lid=(.06, .06), fl=(.55, -.1, 0.), fr=(-.55, -.1, 0.), toe=(.35, -.35), sh=.98, belly=1.)
FOLD = dict(hl=(.55, -1.75, 3.7), hr=(-.55, -1.75, 3.6))                     # hands folded before his waistcoat: polite, he can wait
def doff(q, up, k=1.):
    """he lifts his hat (up 0..1) with the hand on the left of the picture and puts it back"""
    if up <= 0: return q
    q0 = {**P.P0, **q}; Rq, mid = P.headframe(q0); on0 = np.array(mid + Rq @ V3(0, 0, .70)); ph = on0 + V3(-1.0, -.35, 1.35) * up * k; Hw = Rq @ P.rx(-.05) @ P.ry(-.42 * up); hd = ph + Hw @ V3(-1.42, -.1, .16) + V3(-.42, .1, -.30); u = cl(up * 3.); hr = np.array(q0['hr'], float) * (1 - u) + hd * u
    return dict(q, hat=tuple(Rq.T @ (ph - on0)), hatM=Hw, hr=hr, hr_R=P.grip((.75, -.3, .45), (.35, .1, .9)) if u > .5 else None, curl_r=((.55, .95, .5),) * 4, thumb_r=(.4, .4), pole_r=(-1, .3, -.6))
# ================================================================ money: one slab = one million. 100 slabs = the load = the full glass
BW, BH = 156., 19.4                                                         # width and height of a slab in the hero glass, canvas px (9.7 px of the finished film)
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
    if sign: x0 = sign * (r + 60); x1 = x0 + sign * 400; a, b = min(x0, x1), max(x0, x1); line(c, S, [(sign * (r - 90), H_), (x0, H_)], WH, 9, seed=16); q = rect(a, H_ - 66, b, H_ + 66); panel(c, S, q, w=10, seed=17); c.words('QUOTA', S.px(c, rect(a + 26, H_ - 46, b - 26, H_ + 46)), 1., WH, fit=True)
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
    awn7={1013: (292, 277, 106), 1037: (300, 280, 106), 1073: (308, 287, 106), 1109: (312, 283, 106), 1145: (308, 275, 106), 1181: (292, 262, 106)}, wall7={1013: (560, 462, 60), 1037: (602, 442, 90), 1073: (517, 437, 80), 1109: (557, 440, 90), 1145: (587, 435, 85), 1181: (560, 440, 70)},
    wall8={1463: (252, 297, 106), 1483: (354, 422, 100), 1507: (232, 327, 106), 1531: (147, 232, 106), 1554: (152, 237, 95), 1579: (182, 252, 95)},
    awn8={1617: (297, 302, 60), 1645: (277, 294, 100), 1679: (272, 290, 106), 1712: (270, 284, 106), 1741: (262, 278, 106), 1768: (264, 278, 106)}, wall9={1617: (94, 92, 60), 1645: (117, 125, 75), 1679: (92, 157, 80), 1712: (67, 142, 80), 1741: (57, 122, 75), 1768: (37, 122, 85)})
_ed = {}
def edge(name, T, y=-6000., low=430.):
    """that edge now: a point inside the picture (y = low) and one far above it, source px. Between two marked frames it turns with the solved camera"""
    m = EDGES[name]; f = int(np.clip(fr(T), min(m), max(m)))
    if (name, f) not in _ed:
        k = sorted(m); j = max(0, min(len(k) - 2, int(np.searchsorted(k, f, 'right')) - 1)); a, b = k[j], k[j + 1]; u = (f - a) / (b - a); q = []
        for i in (0, 1):
            d = []
            for g in (a, b): x0, x1, y1 = m[g]; p = (x0 * U_, 0.) if i == 0 else (x1 * U_, y1 * U_); e, v = W.ray(0, p, g); d.append(v / np.linalg.norm(v))
            v = d[0] * (1 - u) + d[1] * u; e, _ = W.ray(0, (1920, 1080), f); q.append(W.src(0, e + v * 1000, f)[0][0])
        _ed[name, f] = q
    p, r_ = _ed[name, f]; s = (p[0] - r_[0]) / min(-1., p[1] - r_[1]); return np.array([p[0] + (low - p[1]) * s, low]), np.array([p[0] + (y - p[1]) * s, y])
def between(T, left, right, far=9000.):
    """the area between two edges (None = the side of the picture), from inside the picture far up"""
    a = edge(left, T) if left else (np.array([-far, 430.]), np.array([-far, -6000.])); b = edge(right, T) if right else (np.array([far, 430.]), np.array([far, -6000.])); return [a[0], a[1], b[1], b[0]]
AREAS = [((188, 260), [(None, 'awn_out', (112, 108, 96))]), ((260, 352), [('awn_sign', 'awn_out', (214, 150, 62)), (None, 'awn_sign', (112, 108, 96))]), ((471, 566), [(None, 'wall5', (228, 218, 206))]), ((566, 600), [(None, 'wall5', (222, 210, 196))]), ((600, 656), [(None, 'wall5', (170, 166, 168)), ('wall5', 'awn5', (26, 22, 21))]), ((584, 600), [('wall5', 'awn5', (26, 22, 21))]), ((727, 936), [(None, 'wall6', (176, 178, 182)), ('wall6', 'awn6', (26, 22, 21))]),
         ((1010, 1186), [('awn7', 'wall7', (28, 24, 22)), ('wall7', None, (196, 186, 164))]), ((1460, 1584), [(None, 'wall8', (222, 206, 188))]), ((1614, 1772), [(None, 'wall9', (150, 150, 156)), ('wall9', 'awn8', (26, 22, 21))])]
def areas(T): f = fr(T); return [(between(T, a, b), col) for (f0, f1), L in AREAS if f0 <= f < f1 for a, b, col in L]
for k_ in range(4): G.street(k_, solids=lambda T: [q for q, _ in areas(T)], tones=lambda T: [(q, col, .97, .5) for q, col in areas(T)], fade=300.)
# ================================================================ 1  a bank gives you 100 million: the front of a real house is a door, and it stands open
def bigger(w, du=9.84, u0=-1.3, dv=10.5, v0=24.5):
    """the same real front, two windows wider and one storey higher: its own columns and rows once more, cut where the plaster is plain"""
    t, k = w.tex.t[0], w.tex.k; a = int(round((u0 - w.tex.u0) * k)); n = int(round(du * k)); t = np.concatenate([t[:, :a + n], t[:, a:]], 1); b = int(round((w.tex.v1 - v0) * k)); m = int(round(dv * k)); t = np.concatenate([t[:b + m], t[b:]], 0); q = RD.Wall.__new__(RD.Wall); q.__dict__.update(w.__dict__); q.tex = RD.Tex(t, w.tex.u0 - du, w.tex.v1 + dv, k); return q
TW0 = RD.Wall('tower'); TW0.twigs([(-8.2, -.3), (21.1, -.3), (21.1, 36.9), (-8.2, 36.9)]); TW = bigger(bigger(TW0), 0.); U0, U1, V1 = -18.0, 21.05, 57.8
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
OUT1 = o(4.36); cam(0, .9, (float(R['md'][2]) - 640) * .9 / 2160, d=0); CY = 510; CAPY[-1] = (0, END + 1, CY)
@act(0, OUT1 + .02)
def gate(c, T):
    with RD.front('tower'), TW.on(c):
        TW.paint(c, HOUSE)
        with GATE.inside(c):
            GATE.room(c); hall(c, TW, -16.4, 19.4, -.25, 55.8)
            sd = seg_(T, .15, 1.15); S = Stand((3.4 - 5.0 * sd, 3.2, -.25), .0385); L = Stand((7.4, 9., -.25), .0165); st = math.sin(sd * pi * 4) * (0 < sd < 1); hi = seg_(T, 1.05, 1.3) * (1 - seg_(T, 1.9, 2.2))
            pallet(c, L, 4 * BW, 62); load_(c, Local(L, 0, 62), 100, 4, lw=5)
            keeper(c, S, 0, 0, T, px_=41., look=.35 - .2 * hi, nod=.05 + .12 * hi, q=dict(doff=hi, smile=.6, lid=(.05 + blink(T, .35, 2.35) * .9,) * 2, fl=(.55 + .3 * st, -.1, .3 * max(0., st)), fr=(-.55 + .3 * st, -.1, .3 * max(0., -st))), w=7.)
        GATE.rim(c); GATE.leaf(c, swing(T))
# ================================================================ 2  they've got quotas to hit: a glass on a real roof, he stands on its rim and fills it
def drops(T, t0, z0, z1, g=5200.):
    """a thing let go at t0 at height z0: how high it is now, and when it lands on z1 (canvas px, g in px per second squared)"""
    tl = t0 + math.sqrt(2 * (z0 - z1) / g); u = max(0., min(T, tl) - t0); return z0 - .5 * g * u * u, tl
def keeper(c, S, x, z, T, px_=41., look=.6, nod=.15, gz=None, w=9., q=None, turn=0., **k):
    """him on his deck: look = where the head turns (+ = right of the picture)"""
    pose = dict(IDLE, **FOLD); pose.update(head=(look, nod, 0.), gaze=gz or (min(1., max(-1., look * 1.5)), nod * 1.6), breath=.5 + .5 * math.sin(T * 2.4)); pose.update(q or {}); up = pose.pop('doff', 0.); ink(c, S.body(x, z, px_, turn), doff(pose, up), w, **k)
def cheer(q, u):
    if u <= 0: return q
    return dict(q, hl=np.array(q.get('hl', FOLD['hl'])) * (1 - u) + V3(2.7, -.7, 7.7) * u, hr=np.array(q.get('hr', FOLD['hr'])) * (1 - u) + V3(-2.7, -.7, 7.7) * u, pole_l=(1, .2, -.3), pole_r=(-1, .2, -.3), curl_l=((.5, .9, .5),) * 4, curl_r=((.5, .9, .5),) * 4)
GL = 1900.; BH = GL / 100                                                   # height of the glass in canvas px: 100 slabs, one = 9.5 px of the finished film
Q1, HITQ, CLOSE = at("They've got quotas"), at('to hit.'), o(13.70)
cam(C1, S0, .5, d=0); cam(Q1 - .42, .84, .654, d=.55); cam(CLOSE, S0, .5, d=0)
CAPY[:0] = [(C1, Q1 - .3, 2960), (CLOSE, C3, 2960)]
@act(Q1 - .42, CLOSE)
def quota(c, T):
    S = Far(o(13.3), 640, 2990); k = back(cl((T - Q1 + .22) / .5), .8); lev = 78 + 22 * seg_(T, Q1 + .1, HITQ + .02); yes = seg_(T, HITQ - .08, HITQ + .1)
    if k <= 0: return
    with W.on(c):
        L = Local(S, 0, 0); z = GL * k; glass(c, L, lev * k if k < 1 else lev, h=BH * k, sign=0 if k < .8 else 1, tick=k); deck(c, L, -430, -90, z, 1)
        q = dict(brow=(.4 * yes,) * 2, smile=.4 + .5 * yes, mouth=.55 * yes, lid=(.05 + blink(T, o(12.75)) * .9,) * 2, shrug=.6 * yes); keeper(c, L, -235, z, T, look=.55 * (1 - .8 * yes), nod=.14, q=cheer(q, yes))
# ================================================================ 3  the little banker minions: five of them, five little glasses. A new quarter: all empty again. Then the hand
MIN_, TGT, BOSS, HITN, BON = at('little banker'), at('little targets,'), at('big boss'), at('hit these'), at("you'll get a")
cam(C3, .84, .5, d=0)
HH = 7.6                                                                   # a slab in a small glass (100 of them again)
def giant_hand(c, x, y, k, T, pinch=1., roll=0., away=0.):
    """the boss: a hand as big as a car that comes down out of the sky. (x, y) = where thumb and finger meet, canvas px, k = canvas px per unit of his"""
    S = Far(T, x, y, D=600.); at_ = P.PINCH['at'](1); cu = tuple(tuple(a * pinch + b * (1 - pinch) for a, b in zip(p, (.25, .35, .3))) for p in P.PINCH['curl']); Rh = P.ry(roll) @ P.grip((.10, -.22, -1.), (-1., -.55, .0)); wr = V3(0, 0, 0); q = dict(hl=wr, hl_R=Rh, curl_l=cu, thumb_l=P.PINCH['thumb'], pole_l=(0., 1., .2), arm=1.); R_ = P.banker(**q); tip = Rh @ at_; sk = k * S.k; Rb = S.R @ P.ry(-.22)
    arm = P.tube(P.curve([Rh @ V3(0, 0, -.30) + V3(.0, .2, 0), V3(.35, .5, 1.6), V3(1.0, 1.0, 5.5), V3(1.7, 1.5, 9.)], 34), np.interp(np.linspace(0, 1, 34), (0, .06, 1), (.36, .44, .74)), 22); R_['dark'] = [(n, arm if n == 'arm_l' else V) for n, V in R_['dark']]
    keep = ('arm_l', 'cuff_l', 'palm_l', 'thumb_l', 'f0_l', 'f1_l', 'f2_l', 'f3_l', 'nail0_l', 'nail1_l', 'nail2_l', 'nail3_l')
    with W.on(c): G.ink(c, G.body(R_, pos=S.O - Rb @ tip * sk, rot=Rb, scale=sk, paper=PAPER, only=lambda n: n in keep), w=G.px(c, S.O, 13), tol=.14)
@act(C3, C4)
def minions(c, T):
    S = Far(o(20.5), 1080, 2580); X = (-820, -410, 0, 410, 820); LV = (0, 2, 0, 1, 0)
    hx, hy = keys(T, (BOSS - .15, (1000., 20.)), (BOSS + .55, (1000., 900.)), (HITN - .05, (1000., 900.)), (HITN + .2, (1000., 980.)), (HITN + .42, (1000., 900.)), (HITN + .66, (1000., 980.)), (HITN + .9, (1000., 890.))); look = seg_(T, BOSS + .05, BOSS + .45); bon = seg_(T, BON + .1, BON + .5)
    with W.on(c):
        for i, (x, lv) in enumerate(zip(X, LV)):
            t0 = C3 - .1 + .09 * abs(i - 2); u = back(cl((T - t0) / .45), 1.1)
            if u <= 0: continue
            go = TGT - .06 + .07 * i; fall = max(0., T - go); lev = max(float(lv), 100. - .5 * 900. * fall * fall); L = Local(S, x, -1100 * (1 - u)); H_ = glass(c, L, lev, h=HH, w=64., lw=9., tick=.55, lip=16.); a = T * 2.1 + i * 1.7
            yes = seg_(T, t0 + .35, t0 + .6) * (1 - seg_(T, go, go + .16)); dn = seg_(T, go + .03, go + .3) * (1 - look); aim = math.atan2(hx - 1080. - x, 800.) * 1.1
            q = dict(lid=(.08 + blink(T, o(18.3 + .1 * i), o(20.4 + .3 * ((i * 3) % 5)), o(22.3 + .2 * i)) * .9,) * 2, brow=(.7 * look + .3 * dn,) * 2, browz=(.9 * dn,) * 2, smile=.35 + .4 * yes - .9 * dn * (1 - look) + .5 * bon, mouth=.5 * yes, fl=(.5, -.1, 0), fr=(-.5, -.1, 0)); nod = .08 + .62 * dn - .36 * look + .12 * bon; lk = aim * look + .10 * math.sin(a * .5) * (1 - look) * (1 - dn)
            keeper(c, L, 0, H_ + 16, T, px_=31., look=lk, nod=nod, q=cheer(q, yes * (1 if i % 2 else .92)), w=7.5)
        if T > BOSS - .1:
            x, z = hx - 1080., 2580. - hy; sw = .16 * math.sin((T - BOSS) * 4.6) * math.exp(-max(0., T - BOSS - .5) * .55); string(c, S, (x, z), (x + 120 * math.sin(sw), z - 90)); envelope(c, S, x + 120 * math.sin(sw), z - 90, sw, 1.05)
    if T > BOSS - .15: giant_hand(c, hx, hy, 330., T)
# ================================================================ 4  how are these people gonna hit their targets: not by doing your little million
HOW, TARG, BONUS, NOT1, MIL, LOAN1, NOT2, SHIT, FIFTY, LOAN2 = at('how are these'), at('hit their targets'), at('get their bonus?'), at("It's not by doing", 0, o(29.)), at('million dollar loan'), at('loan.', 0, o(31.)), at("It's not by doing", 0, o(32.)), at('shitty'), at('fifty'), at('loan.', 0, o(34.))
cam(C4, S0, .5, d=0); CAPY[:0] = [(C4, C5, 2960)]; cam(C5, .84, .38, d=0)
WHIP = o(33.45)
def prize(c, S, side, T, k=.72, sw=1.): z = GL + 420; string(c, S, (side * 300, z), (side * 300, z - 90)); line(c, S, [(side * 520, GL + 66), (side * 520, z), (side * 260, z)], WH, 9, seed=81); return envelope(c, S, side * 300, z - 90, .05 * sw * math.sin(T * 1.7), k)
@act(C5, WHIP)
def one_million(c, T):
    S = Far(o(29.), 1600, 2960); H_ = GL; let = MIL - .10; zz, land = drops(T, let, H_ + 40, 2., g=8600.); lev = 0. if T < land else 1.
    reach_ = seg_(T, BONUS - .15, BONUS + .15) * (1 - seg_(T, BONUS + .55, BONUS + .8)); hold = seg_(T, NOT1 - .1, NOT1 + .3); lean = seg_(T, let - .35, let) * (1 - seg_(T, land + .75, land + 1.05)); peer = seg_(T, land - .35, land) * (1 - seg_(T, land + .8, land + 1.05)); us = seg_(T, land + .85, land + 1.1); lv_ = seg_(T, HOW + .1, HOW + .5) * (1 - seg_(T, BONUS - .4, BONUS - .1))
    with W.on(c):
        glass(c, S, lev, sign=1); deck(c, S, -470, -90, H_, 1); prize(c, S, 1, T)
        if hold > 0 and T < land: x = -150 * (1 - lean); slab(c, S, x if T < let else 0, H_ + 158 - 118 * lean if T < let else zz, lw=6)
        q = dict(lean=(0., .10 * lean + .12 * reach_, 0.), brow=(.5 * reach_ + .2,) * 2, browz=(.8 * max(peer, lv_),) * 2, smile=.3 - .9 * us - .4 * lv_, lid=(.06 + .25 * us + blink(T, o(26.1), o(27.4), o(29.8), o(32.75)) * .9,) * 2, mouth=.25 * reach_)
        if reach_ > 0: q |= dict(hl=V3(.55, -1.75, 3.7) * (1 - reach_) + V3(4.1, -.6, 7.2) * reach_, pole_l=(1, .2, -.3), curl_l=((.1, .2, .2),) * 4, hl_R=P.grip((1, 0, .25), (0, -1, 0)) if reach_ > .5 else None, arm=1. + .25 * reach_)
        if hold > 0: a = hold * (1 - seg_(T, land + .7, land + 1.0)); q |= dict(hl=V3(.55, -1.75, 3.7) * (1 - a) + (V3(2.6, -1.6, 3.9) * (1 - lean) + V3(3.6, -1.2, 2.9) * lean) * a, hr=V3(-.55, -1.75, 3.6) * (1 - a) + (V3(.6, -1.9, 3.9) * (1 - lean) + V3(1.9, -1.7, 2.9) * lean) * a, hl_R=P.grip((.6, -.6, .1), (0, 0, 1.)) if a > .5 else None, hr_R=P.grip((.6, -.6, .1), (0, 0, 1.)) if a > .5 else None, curl_l=((.15, .3, .2),) * 4, curl_r=((.15, .3, .2),) * 4)
        keeper(c, S, -250 + 60 * reach_, H_, T, look=.55 * (1 - .9 * us), nod=.1 - .32 * reach_ + .55 * max(peer, lv_) + .12 * hold, q=q)
# ================================================================ 6  the big one: a wagon with 10 x 10 slabs, all of it into the glass, exactly full on "target". Then the glass is a floor and he can walk over to his bonus
GETM, MULTI, OUT_, TARG2, BON2 = at('get money'), at('multi-million'), at('So it goes'), at('target', 0, o(41.)), at('bonus.', 0, o(42.))
cam(C6, .84, .64, d=0)
N0 = 1; FLOW = (MULTI + .10, TARG2 + .02)                                      # the first million of scene 4 is still in there: 99 of the wagon's 100 fill the glass
def launched(T): u = cl((T - FLOW[0]) / (FLOW[1] - FLOW[0] - .42)); return 99 * (.55 * u ** 2.2 + .45 * u)      # slabs that have left the wagon
_la = np.interp(np.arange(1, 100), [launched(t) for t in np.linspace(*FLOW, 600)], np.linspace(*FLOW, 600)); _la[-1] = FLOW[1] - .42      # when slab i leaves
@act(C6, C7)
def big_one(c, T):
    S = Far(o(38.5), 610, 2960); H_ = GL; dz = H_; x1 = 1900.; roll = 1500 * (1 - out(cl((T - C6 - .30) / 1.25), 2.4)); xw = 545. + roll; fl = .42; gone = int((_la <= T).sum()); lev = float(N0 + (_la + fl <= T).sum()); ding = T - (_la[98] + fl); jolt = 12 * math.exp(-max(0., ding) * 9) * math.sin(max(0., ding) * 40); w10 = 10 * BW; wz = dz + 74
    walk = cl((ding - .12) / .72); wx = 245. - 420. * ease(walk); got = seg_(T, BON2 - .16, BON2 + .08); step_ = math.sin(walk * pi * 4) * (0 < walk < 1)
    with W.on(c):
        deck(c, S, 90, x1 + 400, dz, -1); [line(c, S, [(x, dz - 26), (x + 46, dz - 120)], GRAY, 7, seed=60 + i) for i, x in enumerate(np.arange(420, 2000, 330))]
        glass(c, Local(S, 0, jolt), lev, sign=-1); Lp = None
        if got <= 0: Lp = prize(c, S, -1, T, sw=1. + 3 * (ding > 0))
        else: z = GL + 420; string(c, S, (-300, z), (-300 + 24 * math.sin(T * 9), z - 84)); line(c, S, [(-520, GL + 66), (-520, z), (-260, z)], WH, 9, seed=81)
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
        keeper(c, S, wx if ding > 0 else 245., dz + abs(step_) * 10, T, look=look + .6 * got, nod=nod, q=q)
        if got > 0: e = S.body(wx, dz, 41.); envelope(c, S, wx - 2.6 * 41 + 10, dz + 7.4 * 41 + 60 * got, .10 * math.sin((T - BON2) * 14) * math.exp(-max(0., T - BON2) * 5), .72)
