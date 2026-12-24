"""more: "How much more do you want?"
The banker is a giant behind the real street as long as you beg. Every question answered before he asks it costs him a head of height, until an ordinary man stands beside you with his hat in his hand. One object carries it: the bowler hat.
Drawn with ../lab/giant_ink.py; the figures come from $BPY ../longform/sims/giant_ink_parts.py, the pins from ../longform/sims/giant_ink_track.py."""
import contextlib, math
from vert import *
from motion import *
from vert import at, end                                                   # reel second he says something (motion has its own at)
from vert import MUTE as vert_mute
import motion as M, blend_ink as B, giant_ink as G, giant_ink_parts as P, world, flow
pi = math.pi; W = world.get(); G.install(); V3 = P.V3; seg_ = lambda T, a, b: ease((T - a) / (b - a)); fr = M.SRCF
END = R['len']
def cut(t): return min((q[0] / F for q in R['seg']), key=lambda q: abs(q - t)) - .0205       # the cut in his footage nearest to second t (half a frame early, so its first frame belongs to it)
CUT1, CUT2, CUT3, CUTB, CUT4, CUT5, CUT6, CUT7, CUT8, CUT9, CUT10 = map(cut, (5.26, 9.47, 13.76, 19.89, 22.27, 23.61, 27.65, 39.50, 48.59, 50.26, 57.56))
def act(t0, t1, **k):
    """a scene that begins and ends exactly on a cut: nothing before it, nothing after it (the light belongs to G.LIGHT, not to the shot)"""
    def d(f): h = lambda c, t: f(c, c.T) if t0 - 1e-3 <= round(c.T * F) / F < t1 - 1e-3 else None; h.__name__ = f.__name__; h.__module__ = f.__module__; shot(t0 - .45, t1, dim=.02, **k)(h); return f
    return d
def spot(T, x, y): v = M.VIEW(max(0., T)); return ((x - v[0, 2]) / v[0, 0], (y - v[1, 2]) / v[1, 1])     # canvas px -> source px
# ================================================================ the real street
WALL = lambda T: W.src(T, np.array([(27.2, 46.5, z) for z in (-20, 90)]))[0]
CB, CT = (lambda y: V3(4.7 + (y - 5.4) * .0749, y, 17.55)), (lambda y: V3(3.0 + (y - 1.) * .066, y, 20.5))      # the canopy's lower and upper front edge, by distance along the street
_cr = {}
def canopy(T):
    """its front edges now, in source px: lower corner, lower edge far up, upper corner, upper edge far up (solved in 3D, set right by the pins)"""
    f = fr(T); pins = (('canopy_a', 812, 849, (1322, 270), 840), ('canopy', 876, 1021, (1145, 740), 905), ('canopy_c', 1030, 1111, (2170, 790), 1075))
    def res(n, a, b, p, r, f): k = int(np.clip(f, a, b)); pin = G.pin(n); ref = np.linalg.inv(pin.h(0, r)) @ (*p, 1.); X = CB(5.4) if n != 'canopy_c' else W.pick(0, p, world.Plane((0, 0, 17.55), (0, 0, 1.), x=(1, 0, 0)), f=r); return pin.at(0, ref[:2] / ref[2], k)[0] - W.src(0, X, k)[0][0]
    if f not in _cr:
        near = sorted(pins, key=lambda q: max(q[1] - f, f - q[2], 0))[:2]; d = [max(q[1] - f, f - q[2], 0) for q in near]; r = res(*near[0], f)
        if d[0] > 0 and d[1] < 40: r = (r * d[1] + res(*near[1], f) * d[0]) / (d[0] + d[1])
        cy = float((-W.cam(f)[0].T @ W.cam(f)[1])[1]); up = lambda E, y0: (lambda a, b: (a, b + (b - a) / max(1., a[1] - b[1]) * (b[1] + 5000)))(*(W.src(0, np.stack([E(y0), E(min(y0 - 1., cy + 14.))]), f)[0] + r)); _cr[f] = (*up(CB, 5.4), *up(CT, 1.0))
    return _cr[f]
def solids2(T):
    f = fr(T); o = []
    if f < 800: a, b = WALL(T); b = b + (b - a) * 4; o.append([a, b, (9000, b[1]), (9000, a[1])])
    if f >= 790: cb, cb2, ct, ct2 = canopy(T); o.append([cb, ct, ct2, (9000, -5000), (9000, cb[1] + (9000 - cb[0]) * .10)])
    return o
def lines2(T):
    # where captions sit up there the pen lines trail off below them
    f = fr(T); v = M.VIEW(T); y0 = (760. - v[1, 2]) / v[1, 1]; o = []; k = lambda a, b, y: a + (b - a) * ((y - a[1]) / (b[1] - a[1]))      # the point of a line at height y
    if f < 860: a, b = WALL(T); o.append(([k(a, b, 330), k(a, b, y0)], 13, 1 - seg_(T, 2.1, 2.75)))
    if f >= 790:
        cb, cb2, ct, ct2 = canopy(T)
        for a, b, w in ((cb, cb2, 13), (ct, ct2, 13)): s = min(300., a[1]); o.append(([k(a, b, s), k(a, b, y0)], w, seg_(T, 2.5, 2.8) if T < CUT1 else 1.))
        if cb[1] < 120: o.append(([cb, ct if ct[1] < 300 else k(cb, ct, 300.)], 13, seg_(T, 2.6, 2.9) if T < CUT1 else 1.))      # the end face, when it is above the picture
    return o
FAR = np.array([(27.6, 47, 45), (27.6, 50, 41), (27.6, 62, 37.6), (27.6, 80, 36.2), (27.6, 110, 34.4), (27.6, 180, 28.5), (27.6, 900, 12)])      # the roof line of the white building, running away from us
def pale2(T): q = W.src(T, FAR)[0]; return [[(q[0, 0], q[0, 1] - 3000 if fr(T) < 860 else q[0, 1]), *q, (q[-1, 0], 2160), (9000, 2160), (9000, q[0, 1] - 3000 if fr(T) < 860 else q[0, 1])]]
def _cross(l, y): a, b = l; return a + (b - a) * ((y - a[1]) / (b[1] - a[1]))                      # the point of a line at height y
# scene 1, the long white building: its parapet is measured in every frame (pin `roof`)
ROOF = [(130, 1310), (555, 792), (560, 770), (806, 492), (812, 430), (880, 330), (890, 303), (968, 330), (1000, 290), (1250, 0)]; EDGE = ((560, 770), (1250, 0)); BAND = ((600, 820), (1450, 28))
def roofline(T, l=EDGE): v = M.VIEW(T); return G.pin('roof').at(T, l) * v[0, 0] + v[:2, 2]                # two points of the parapet's upper edge, canvas px
def onroof(T, x): (a, b) = roofline(T); return np.array((x, a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0])))      # the point of that edge at canvas x (the pen carries it on above the picture)
CORNER = (2262, 0)                                                         # there (behind two street signs) a nearer white wall begins and hides the parapet
def corner(T):
    """its upright edge now: two points in source px, from inside the picture far up"""
    p = G.pin('roof').at(T, [CORNER])[0]; e, d = W.ray(T, p); X = e + d / np.linalg.norm(d) * 100; q = W.src(T, np.stack([X - (0, 0, 45), X + (0, 0, 90)]))[0]; return q
def meet(l, m): (a, b), (c, d) = l, m; k = np.linalg.solve(np.stack([b - a, c - d], 1), c - a); return a + (b - a) * k[0]      # where two lines cross
def solids1(T): q = G.pin('roof').at(T, ROOF); K = corner(T); u = _cross(K, -4500); return [[*q[:-1], meet(q[-2:], K), u, (9000, u[1]), (9000, 9000), (q[0, 0], 9000)]]
def lines1(T):
    v = M.VIEW(T); y0 = (760. - v[1, 2]) / v[1, 1]; o = []; K = corner(T); p = seg_(G.LIGHT(T), .02, .30)
    for l, w in ((EDGE, 13), (BAND, 12)): q = G.pin('roof').at(T, l); o.append(([_cross(q, 170), meet(q, K)], w, p))
    return o + [([_cross(K, 190), _cross(K, y0)], 13, p)]
def tones1(T):
    e, b, K = G.pin('roof').at(T, EDGE), G.pin('roof').at(T, BAND), corner(T); up = lambda q: _cross(q, -4500); return [([e[0], up(e), up(b), b[0]], (214, 212, 208), .92, .10), ([b[0], up(b), (9000, up(b)[1]), (9000, 9000), (b[0, 0], 9000)], (40, 36, 34), .92, .55), ([K[0], up(K), (9000, up(K)[1]), (9000, K[0, 1])], (222, 206, 190), .95, .0)]
G.street(1, solids=solids1, lines=lines1, tones=tones1)
# scene 0, the same building seen steeper: the edge of its black awning (pin `awn0`, then `awn2`)
def _at(Q, ys): return np.array([_cross(next((l for l in zip(Q, Q[1:]) if l[1][1] <= y), (Q[-2], Q[-1])), y) for y in ys])
def awn(T):
    """that edge now, from its far corner up to the top of the picture"""
    u = cl((fr(T) - 38) / 6); o = 0.
    for n, l, k in (('awn0', [(1378, 1430), (1448, 1100), (1598, 400), (1672, 0)], 1 - u), ('awn2', [(1245, 1270), (1335, 880), (1430, 460), (1565, 0)], u)):
        if k > 0: q = G.pin(n).at(T, l); o = o + k * _at(q, (q[0, 1], 880, 460, 0))
    return o
def solids0(T): q = awn(T); u = q[-1] + (q[-1] - q[-2]) * 12; return [[q[0] + (-12, 14), *q, u, (9000, u[1]), (9000, 9000), (q[0, 0], 9000)]]
def lines0(T): v = M.VIEW(T); y0 = (760. - v[1, 2]) / v[1, 1]; q = awn(T)[-2:]; return [([_cross(q, 170), _cross(q, y0)], 13, seg_(T, 24.5, 25.35))]
# scene 3, the corner: a grey canopy on the left (pin `canopy3`), a white house, and a long cream one with a tower (pin `town`)
def solids3(T):
    if fr(T) < 1660: return []
    q = G.pin('canopy3').at(T, [(1292, 0), (1338, 940), (720, 1160), (260, 1130)]); u = _cross((q[1], q[0]), -4500); return [[u, q[0], q[1], q[2], q[3], (-9000, q[3, 1]), (-9000, u[1])]]
def pale3(T):
    if fr(T) < 1660: return []
    a = G.pin('town').at(T, [(2380, 1040), (2395, 1000), (2395, 850), (2515, 868), (2505, 1030), (2720, 1062), (2885, 1078), (2935, 1060), (3010, 1100), (3290, 1158), (3330, 1200), (3340, 1700), (2380, 1700)]); b = G.pin('white3').at(T, [(250, 1130), (1000, 1050), (1140, 1030), (1290, 1036), (1312, 1420), (1340, 1700), (200, 1700)]); return [a, b, a[-3] + np.array([(215, -30), (520, -80), (520, 700), (215, 700)])]
G.street(3, b0=150., b1=246., solids=solids3, notsky=pale3, tones=lambda T: [(q, (122, 116, 108), .95, .55) for q in solids3(T)])
G.street(0, solids=solids0, lines=lines0, tones=lambda T: [(solids0(T)[0], (40, 36, 34), .9, .8)])
G.street(2, solids=solids2, notsky=pale2, lines=lines2)
TICKS = [at('items'), at('materials'), at('present,'), at('answer'), at('even')]
KLIGHT = [(CUT4 - .02, 1.), (CUT4, 0.), (24.5, 0.), (26.5, 1.), (TICKS[0], 1.)] + [(t + .55, 1 - (i + 1) / 5) for i, t in enumerate(TICKS) for t in (t,)] + [(59.9, 0.), (END - .1, .62)]
KL = [(0, .62), (1.5, 1.)] + KLIGHT
G.LIGHT = lambda T: float(keys(T, *KL))
# ================================================================ 1  most people go to the bank

TOL = .14
HIP = lambda n: not n.startswith(('leg', 'shoe'))                            # a giant ends at his coat
_pl = {}
def place(keys_, T, z=7.6):
    """keys_ = [(T0, x, y, D, size, options)]: at second T0 his eyes are at canvas (x, y), D units away. Between two keys he moves in the world, outside them he stands still in it"""
    k = id(keys_); T = round(T * F) / F                                      # (he may walk against a camera pan: between two pictures that is no movement)
    if k not in _pl: _pl[k] = [G.facing(t, spot(t, x, y), D, z, sc, **o) for t, x, y, D, sc, o in keys_]
    A = _pl[k]; ts = [q[0] for q in keys_]
    for i in range(len(ts) - 1):
        if T < ts[i + 1]: return G.between(A[i], A[i + 1], ease((T - ts[i]) / (ts[i + 1] - ts[i])))
    return A[-1]
def below(T, at_, y, z=7.6):
    """while he walks and the camera swings: his eyes never come higher than canvas y (his hat stays under the caption)"""
    pos, rt, sk = at_; (q,), (d,) = W.canvas(T, pos + rt @ (V3(0, 0, z) * sk)); over = (y - q[1]) / 14.; k = 14 * (math.log1p(math.exp(min(60., over)))) if over > -8 else 0.
    return pos - V3(0, 0, k * d / (4 * 588.2 * M.VIEW(T)[1, 1])), rt, sk
def giant(c, at_, pose, w=13, paper=(26, 20, 15), only=HIP, z=7.6, front=False):
    pos, rt, sk = at_; it = G.body(P.banker(**pose), pos=pos, rot=rt, scale=sk, paper=paper, only=only)
    with contextlib.nullcontext() if front else G.behind(c), G.on(c): G.ink(c, it, w=G.px(c, pos + rt @ (V3(0, 0, z) * sk), w), tol=TOL)
GR = dict(coat=24., hl=(2.4, -.3, -16.), hr=(-2.4, -.3, -16.), arm=2.4)          # while his hands do nothing they hang out of sight, and his coat goes down behind the houses
def blink(T, *at_, d=.42): return max([0.] + [math.sin(pi * cl((T - a) / d)) ** .7 for a in at_ if a <= T < a + d])      # a giant's blink takes nearly half a second
# the lamp post: its collar is the ledge the small man stands on
POST = V3(-7.3, 6.34, 11.12); PA, PB = (820, 345), (972, 905)               # the same point in the two pins' reference frames
def post(c): a = fr(c.T) < 1050; return G.on(c, 'post_a' if a else 'post_b', PA if a else PB, POST)
def postpen(c, T, p):
    """while the collar is still above the picture the pen draws it, and a little of the post above it"""
    if p <= 0: return
    a = G.pin('post_a'); v = M.VIEW(T); q = lambda pts: a.at(T, pts) * v[0, 0] + v[:2, 2]; el = lambda A, C, d: [(A[0] + (C[0] - A[0]) * u, A[1] + (C[1] - A[1]) * u + d * math.sin(pi * u)) for u in np.linspace(0, 1, 12)]
    c.fill(q([(596, 470), (700, 372), (755, -260), (830, -3600), (900, -3600), (893, -260), (892, 392), (945, 560), (770, 560)]), CARD, .55)
    for i, (l, w) in enumerate((([(700, 372), (728, 190), (755, -260), (830, -3600)], 11), ([(892, 392), (890, 190), (893, -260), (900, -3600)], 11), (el((596, 452), (945, 552), 46), 13), (el((690, 312), (902, 372), 30), 11), ([(690, 340), (596, 452)], 11), ([(902, 392), (945, 552)], 11))): c.pen(q(l), WH, w, p, seed=90 + i)
# ================================================================ 1  most people go to the bank and they go: please
PL = at('please'); BUY = at('I want'); HOW = at('how much money')
A1 = [(-1.3, 850, 2560, 600., 100., {}), (1.5, 850, 1530, 600., 100., {}), (2.5, 690, 1530, 600., 100., {}), (4.7, 630, 1680, 540., 103., dict(roll=.06))]
@act(0, CUT1)
def rise(c, T):
    lk = seg_(T, 1.0, 1.75); du = seg_(T, 2.9, 4.9); sm = .3 * seg_(T, HOW + .2, HOW + .9)
    pose = dict(GR, head=(-.12 * lk, .13 + .08 * lk, .03), gaze=(-.1 - .6 * lk, .8), lid=(.20 + .16 * lk + blink(T, .75, 3.0) * .8,) * 2, brow=(.35 - .2 * lk, .35 + .45 * lk), browz=(-.2, -.2), smile=.7 + sm, must=.1 + sm)
    giant(c, place(A1, T), pose); G.edges(c); postpen(c, T, 1 - seg_(T, 1.5, 2.0))
    # the customer climbs up the post, gets up on his toes and holds the letter under the giant's nose
    up = seg_(T, .35, 1.45); cl_ = 1 - up; hg = math.sin(T * 15) * cl_; a = seg_(T, PL - .30, PL + .12); tr = .010 * math.sin(T * 31) * a; talk = PL < T < end('me?') and .25 + .55 * abs(math.sin(T * 10.5))
    J = dict(hip=(.03, .43 + .03 * a), neck=(.03 + tr, .74 + .04 * a), head=(.05 + tr, .87 + .04 * a), el=(.14, .74 + .16 * a + .06 * hg), hl=(.10 + .13 * a, .88 + .26 * a + .10 * hg), er=(-.13, .70 - .06 * hg), hr=(-.02 - .13 * a, .84 - .24 * a - .10 * hg), kl=(.10, .24 + .05 * hg), fl=(.09, .02 * a + .04 * max(0, hg)), kr=(-.05, .23 - .05 * hg), fr=(-.04, .02 * a + .04 * max(0, -hg)), look=(.3, .9), brow=1., mouth=talk or 0., smile=-.25)
    if T > .3:
        with post(c): o = POST - V3(0, 0, 1) * 5.0 * cl_; f = G.guy(c, o, 5.6, J); a > .01 and G.sheet(c, f, (.27, 1.02 + .24 * a), (.25, .31), -.16 + .05 * math.sin(T * 6))
cam(-9, .8, .62, d=0); cam(2.7, .75, .794, d=2.1); CAPY.append((0, CUT4, 570))              # one caption height as long as he is a giant: over his hat
# ================================================================ 2  they laugh at you: so hard that he hangs on the post like a flag
NOT, LGH = at("That's not"), at('laugh')
A2 = [(5.4, 760, 2330, 420., 78., {}), (7.6, 760, 2330, 420., 78., {}), (8.35, 800, 2230, 420., 78., dict(tip=-.05)), (8.9, 740, 2370, 400., 78., dict(tip=.06)), (11., 740, 2370, 400., 78., dict(tip=.06))]
def ho(T): return max(0., T - LGH + .05)                                     # seconds since the first HO
@act(CUT1, CUT2)
def laugh(c, T):
    t = ho(T); inh = seg_(T, LGH - 1.0, LGH - .15) * (1 - seg_(T, LGH - .08, LGH + .12)); L = ease(t / .22); sh = abs(math.sin(pi * t / .46)) if t > 0 else 0.
    pose = dict(GR, head=(-.42 + .10 * L, .10 - .20 * inh - .10 * L + .09 * sh, .08), headp=(0, 0, .10 * sh), gaze=(-.8, .55), lid=(1., 1.) if L > .5 else (.25 + .5 * L,) * 2, lidc=1., brow=(.3 + .5 * L + .4 * inh,) * 2, browz=(-.2, -.2), smile=.6 + .4 * L, mouth=.10 * inh + L * (.72 + .28 * sh), jaw=L * (.6 + .4 * sh), must=.2 + .5 * L + .25 * sh, shrug=.4 * inh + L * .45 * sh, breath=2 * inh, hat=(0, 0, .10 * L * (1 - sh)))
    giant(c, place(A2, T), pose, w=12); G.edges(c)
    wind = ease((t - .04) / .3)                                             # the small man: letter up, then the storm
    J = dict(hip=(.03, .46), neck=(.03, .78), head=(.05, .91), el=(.14, .90), hl=(.23, 1.14), er=(-.13, .64), hr=(-.15, .60), kl=(.10, .24), kr=(-.05, .23), look=(.9, .5), brow=1., smile=-.2)
    if wind > 0:                                                            # both hands on the post, the rest of him is a flag
        hold = np.array((.10, .52)); w_ = lambda s: np.array((-s, .10 * math.sin(T * 27 - s * 6.5) * min(1., s * 2.2) + .12 * s)); K = lambda s: hold + w_(s); q = dict(hl=hold, hr=hold + (0, -.09), el=K(.14) + (.02, .06), er=K(.13) - (0, .07), neck=K(.27), head=K(.40) + (.02, .10), hip=K(.60), kl=K(.80) + (0, .03), kr=K(.79) - (0, .04), fl=K(1.0) + (0, .05), fr=K(.98) - (0, .06), look=(.6, .2), mouth=.9, smile=0); J = {k: (tuple(np.array(J.get(k, G.G0[k]), float) * (1 - wind) + np.array(v, float) * wind) if np.ndim(v) else v) for k, v in q.items()} | dict(brow=1.)
    with post(c):
        f = G.guy(c, POST, 5.6, J)
        if t <= 0: G.sheet(c, f, (.27, 1.26), (.25, .31), -.16 + .04 * math.sin(T * 6))
        elif t < 1.: u = t / 1.; G.sheet(c, f, (.27 - 3.6 * u ** 1.1, 1.26 + .9 * u + .16 * math.sin(u * 9)), (.25, .31), -.16 + 7 * u)
cam(CUT1, .75, .721, d=0)
# ================================================================ 3  they are going to take you for a ride
RIDE = at('going to take you for'); TOY = 5.6; HANDS = ('arm', 'cuff', 'palm', 'thumb', 'f0', 'f1', 'f2', 'f3', 'nail0', 'nail1', 'nail2', 'nail3')
hand_ = lambda n: P.PINCH['at'](n) * 1.25
def hanging(c, T, X, ang, size, J, held=1.15, down=False):
    """the small man hanging from two fingers at world point X, `size` canvas px tall. held = which point of him the fingers hold (1 = top of his head, 0 = his feet). ang = swing; down = upside down"""
    a, u = (W.cam(fr(T))[0].T @ V3(*v) for v in ((1, 0, 0), (0, 0, 1))); ang += pi if down else 0.; r, z = a * math.cos(ang) + u * math.sin(ang), u * math.cos(ang) - a * math.sin(ang); k = size / (M.Z * c.scale(X)); return G.guy(c, X - z * held * k, k, J, ax=(r, z))
def layers(c, T, at_, pose, sides='r', more=(), no=(), w=12, only=HIP, z=7.6, paper=(26, 20, 15), mid=None):
    """him, with the arms named in sides (r = left of the picture, l = right) nearer to us than the tree. mid = something drawn between his body and those arms"""
    pos, rt, sk = at_; R_ = P.banker(**pose); kw = dict(pos=pos, rot=rt, scale=sk, paper=paper); ref = pos + rt @ (V3(0, 0, z) * sk); near = lambda n: n.split('_')[-1] in sides and n.split('_')[0] in HANDS or n in more
    with G.on(c), G.behind(c): G.ink(c, G.body(R_, only=lambda n: only(n) and not near(n) and n not in no, **kw), w=G.px(c, ref, w), tol=TOL)
    G.edges(c); mid and mid()
    with G.on(c): G.ink(c, G.body(R_, only=lambda n: near(n) and n not in no, **kw), w=G.px(c, ref, w), tol=TOL)
SW = [(-9, 0.), (RIDE - .55, 0.), (RIDE + .05, -.85), (RIDE + .72, 1.05), (RIDE + 1.42, -1.15), (RIDE + 2.1, 1.)]
A3 = [(9.5, 850, 1530, 600., 104., {}), (10.6, 850, 1530, 600., 104., {}), (12.1, 1180, 1530, 600., 104., {}), (13.3, 860, 1530, 600., 104., {}), (13.7, 860, 1530, 600., 104., {})]
FLAIL = lambda T, w_=0.: dict(head=(-.03, .87), neck=(0, .74), hip=(.02, .44), kl=(.12 + w_, .27), fl=(.16 + 1.8 * w_, .09), kr=(-.09 + w_, .26), fr=(-.13 + 1.5 * w_, .07), el=(.10, .93), hl=(.03, 1.15), er=(-.17, .70), hr=(-.31, .62 - 1.6 * w_), mouth=.9, brow=1., look=(.3, .6))      # hanging by one arm
@act(CUT2, CUT3)
def ride(c, T):
    at_ = below(T, place(A3, T), 1530.); v = M.VIEW(T); pk = CUT2 + 1.0; up = seg_(T, pk + .18, pk + 1.25); sg = float(keys(T, *SW)); a = G.pin('post_a').at(T, PA)[0] * v[0, 0] + v[:2, 2]
    x, y = np.array((a[0] + 8, a[1] - 232.)) * (1 - up) + np.array((470., 1760.)) * up; come = 1 - ease((T - CUT2 - .05) / (pk - CUT2 - .05)); y -= 820 * come; x += 40 * come - 130 * math.sin(sg) * up
    Rh = P.grip((.16 + .25 * math.sin(sg) * up, -.25, -1), (.9, -.5, 0)); op = 1 - seg_(T, pk - .24, pk + .02); hx = G.reach(T, at_, x, y, -2.2); cr = tuple(tuple(b * (1 - .45 * op) for b in q) for q in P.PINCH['curl'])
    ch = max(0., 1 - (T - CUT2) / 1.0); sh = abs(math.sin(pi * (T - CUT2 + .1) / .46)) * ch
    pose = dict(GR, head=(-.30 + .05 * up - .06 * math.sin(sg) * up, .20 + .02 * up + .05 * sh, .05), headp=(0, 0, .08 * sh), gaze=(-.75 - .15 * math.sin(sg) * up, .8), lid=(1., 1.) if ch > .55 else (.22 + blink(T, 12.5) * .8,) * 2, lidc=1. if ch > .5 else 0., brow=(.45, .45), browz=(-.15, -.15), smile=.95, must=.35 + .2 * sh, mouth=.5 * ch, jaw=.3 * ch, hr=hx - Rh @ hand_(-1), hr_R=Rh, curl_r=cr, thumb_r=(P.PINCH['thumb'][0] + .35 * op, P.PINCH['thumb'][1]), hand=1.25, arm=1.15, pole_r=(-1, -.1, .25), spread=.2)
    if T < pk:
        tr = .012 * math.sin(T * 40)
        with post(c): G.guy(c, POST, TOY, dict(hl=(.05 + tr, 1.14), el=(.13, .94), hr=(-.10, .58), er=(-.15, .62), smile=-.3, look=(.1, 1.), brow=1.))
        layers(c, T, at_, pose, no=('nail0_r',)); return
    layers(c, T, at_, pose, no=('nail0_r',))
    with G.on(c): hanging(c, T, G.space(at_, hx), sg * up, 215 + 195 * up, FLAIL(T, .06 * math.sin(T * 13)))
cam(CUT2, .75, .735, d=0); cam(12.45, .75, .56, d=.8)
# ================================================================ 4  the shakedown: everything you own falls into his hat
TAKE = [(at('guarantee'), 'gi_paper'), (at('assets'), 'gi_car'), (at('home'), 'gi_house'), (at('your business') + .22, 'gi_shop')]; ALL = at('take everything')
A4 = [(13.9, 1100, 1450, 600., 96., {}), (15.2, 1100, 1450, 600., 96., {}), (17.6, 1060, 1450, 600., 96., {}), (CUTB - .02, 1060, 1450, 600., 96., {}), (CUTB, 1060, 1450, 600., 96., {})]
LIE = [((-.70, .30, -.16), -.20, .86), ((-.40, -.50, -.12), .09, .44), ((.20, .40, -.16), -.05, .66), ((.72, -.25, -.12), -.10, .48)]      # where each thing ends up in the hat: right, away, up from the brim; tilt; size
@act(CUT3, CUT4)
def shakedown(c, T):
    at_ = place(A4, T); off = seg_(T, CUT3 + .10, CUT3 + 1.15); on_ = seg_(T, ALL + .26, CUT4 + .16); hits = [t for t, _ in TAKE]; dip = sum(.20 * math.exp(-(T - t) * 5.) * math.cos((T - t) * 15) * (T > t) for t in hits); hold = off * (1 - on_)
    # the hat: off the head, over, and out like a collection plate; at the end back on, with all of it inside
    head = dict(head=(-.24 * hold, .16 + .10 * hold, .05), headp=(0, 0, 0)); q0 = {**P.P0, **GR, **head}; Rq, mid = P.headframe(q0); on0 = np.array(mid + Rq @ V3(0, 0, .70)); tgt = G.reach(T, at_, 560, 2470, -2.6) + V3(0, 0, -dip); arc = math.sin(pi * hold) ; pos_h = on0 * (1 - hold) + tgt * hold + V3(.9, -1.6, .5) * arc * .9; flip = pi * hold
    Hw = P.ry(-flip) @ P.rx(.46 * hold); hat_ = Rq.T @ (pos_h - on0); hatr_ = Hw
    shk = sum(math.sin(pi * cl((T - t + .42) / .30)) * (1 if i < 4 else .7) for i, t in enumerate(hits + [ALL + .02])); x, y = 490. + 22 * math.sin(T * 3.1), 1660. - 190 * shk; drop = seg_(T, ALL + .10, ALL + .36); hx = G.reach(T, at_, x, y, -2.4); Rh = P.grip((.10, -.25, -1), (.9, -.5, 0))
    gR = P.grip((-1, -.10, .10 - .2 * hold), (0, .35, -1 if hold > .5 else 1)); brim = pos_h + V3(1.36, .0, .0) * (1 if True else 0)
    up_ = max([0.] + [seg_(T, t - .75, t - .5) * (1 - seg_(T, t - .06, t + .10)) for t in hits + [ALL + .02]]); head['head'] = (head['head'][0] - .07 * up_ * hold, head['head'][1] - .12 * up_ * hold + .05 * hold * math.sin(T * 1.6), head['head'][2])      # he looks at his catch, then down after what falls out of it
    pose = dict(GR, **head, gaze=(-.85, .80 - .75 * up_), lid=(.24 - .1 * up_ + blink(T, 14.9, 18.4) * .8,) * 2, brow=(.4 + .3 * shk, .4 + .3 * shk), browz=(-.2, -.2), smile=1., must=.45 + .2 * shk, hr=hx - Rh @ hand_(-1), hr_R=Rh, curl_r=P.PINCH['curl'], thumb_r=P.PINCH['thumb'], hand=1.25, arm=1.15, pole_r=(-1, -.1, .25), spread=.2, hl=brim + V3(.62, .10, -.05), hl_R=gR, curl_l=((.9, .9, .4),) * 4, thumb_l=(.2, .5), pole_l=(1, .2, -.6), hat=tuple(hat_), hatr=(0, 0, 0))
    pose['hatM'] = Hw
    def loot():
        """what has fallen out of his pockets so far"""
        it = []; pos, rt, sk = at_
        for i, ((t, n), (p, tl, k)) in enumerate(zip(TAKE, LIE)):
            u = (T - t + .20) / .32                                         # leaves his pocket before the word, lands on it
            if u <= 0 or hold < .02: continue
            up_ = V3(0, 0, 1.) if hold > .98 else -(Hw @ V3(0, 0, 1.)); inh = pos_h + V3(p[0], p[1], 0) + up_ * p[2]; a0 = G.reach(T, at_, x + 6, 2110, -2.5); s_ = k * (.45 + .55 * min(1., u * 1.4))
            if u < 1: P_ = a0 * (1 - u) + inh * u; P_[2] = a0[2] + (inh[2] - a0[2]) * u * u; r_ = tl + (1 - u) * (.9 if i % 2 else -.9)
            else: b = math.exp(-(T - t) * 6.5) * abs(math.sin((T - t) * 17)) * .20; P_ = inh + V3(0, 0, b); r_ = tl + .10 * math.exp(-(T - t) * 5) * math.sin((T - t) * 19)
            it.append(B.item(n, pos=G.space(at_, P_), rot=rt @ P.ry(r_ - (flip - pi)) @ P.rz(-.18), verts=B.model(n).V * s_ * sk, paper=(26, 20, 15)))
        if it:
            with G.on(c): G.ink(c, it, w=G.px(c, G.space(at_, pos_h), 11), tol=.03)
    layers(c, T, at_, pose, sides='rl', no=('nail0_r',), more=('hat', 'band0', 'band1') if hold > .02 else (), mid=loot if hold > .02 else None)
    with G.on(c):
        X = G.space(at_, hx) if drop <= 0 else G.space(at_, hx * (1 - drop) + (pos_h + Hw @ V3(0, 0, -.3)) * drop)
        if drop < 1: hanging(c, T, X, .30 * math.sin(T * 4.2) + .5 * shk * math.sin(T * 31), 390 * (1 - .45 * drop), {**FLAIL(T, .05 * math.sin(T * 17)), 'hl': (.20, 1.05), 'hr': (-.20, 1.08), 'el': (.18, .88), 'er': (-.18, .9), 'look': (0, -.5), 'kl': (.05, .22), 'fl': (.02, .0), 'kr': (-.13, .30), 'fr': (-.22, .16)}, held=.04, down=True)
cam(CUT3, .75, .675, d=0); cam(CUTB, .75, .635, d=0)
# ================================================================ 5  if you let them: his face, no ink
cam(CUT4, S0, .58, d=0); cam(CUT4 + .08, S0, .47, d=.5)                       # (he turns to us: the crop goes with him)
# ================================================================ 6  how are you removing the risk? ... fingers drum on the roof behind him
cam(CUT5, .85, .60, d=0); CAPY.append((CUT5, CUT6, 570))
DOWN = V3(0, 0, -1.); CUR = ((.20, 1.25, .40), (.16, 1.30, .42), (.18, 1.28, .40), (.24, 1.2, .38))
def street0(T): a = W.ray(T, _cross(awn(T)[-2:], G.horizon(T)))[1]; a[2] = 0; a = P.unit(a); return a, P.unit(np.cross(a, DOWN))      # along that awning (away from us), and out of its front toward the road
eye = lambda T: -W.cam(fr(T))[0].T @ W.cam(fr(T))[1]
KNOCK = [[25.42, 26.34], [25.56, 26.47], [25.70, 26.60], [25.84, 26.73]]         # when the little finger .. index lands, twice, in the two gaps he leaves
@act(24.45, CUT6)
def drum(c, T):
    """the bank waits for an answer: four fingers as thick as lamp posts come over the awning behind him and drum on it"""
    al, n_ = street0(T); v = M.VIEW(T); p = _cross(awn(T)[-2:], (1620. - v[1, 2]) / v[1, 1]); e = eye(T); X = W.pick(T, p, world.Plane((0, 0, e[2] + 10.), (0, 0, 1.), x=(1, 0, 0))); Rw = P.grip(n_, DOWN); k = V3(4.1, 5.2, 5.8); come = seg_(T, 25.05, 25.5)
    curl = []
    for i in range(4):
        L = KNOCK[3 - i]; up = 1 - ease((T - L[0] + .13) / .13) if T < L[0] + .1 else 0.; up = max(up, math.sin(pi * cl((T - L[1] + .30) / .30)) ** 1.2 * .9 if L[1] - .30 < T < L[1] else 0.); curl.append((CUR[i][0] - .34 * up, CUR[i][1] - .52 * up, CUR[i][2] - .2 * up))
    R_ = P.banker(hl=(0, 0, 0), hl_R=np.eye(3), curl_l=tuple(curl), spread=.14); it = G.body(R_, pos=X - Rw @ (V3(0, .12, .72 + 1.5 * (1 - come)) * k), rot=Rw, scale=k, only=lambda n: n[-2:] == '_l' and (n[0] == 'f' and n[1].isdigit() or n[:4] in ('nail', 'palm')))
    G.edges(c)
    with G.on(c), G.behind(c): G.ink(c, it, w=G.px(c, X, 13), tol=TOL)
# ================================================================ 7  a whole gamut of questions: every tick costs him a head of height
cam(CUT6, .8, .64, d=0); cam(33.2, .9, .64, d=6.3); CAPY.append((CUT6, CUT7, 570)); T6 = 30.                  # canvas places in this scene are meant as seen at second T6
_wl = {}
def on_wall(T, x, y=None, T0=T6):
    """the point of the real wall that is at canvas (x, y) at second T0 (y None = on the parapet's edge), wherever it is now"""
    if (x, y, T0) not in _wl:
        if len(_wl) > 4000: _wl.clear()
        q = onroof(T0, x) if y is None else np.array((x, y)); a = np.linalg.inv(G.pin('roof').h(T0)) @ (*spot(T0, *q), 1.); _wl[x, y, T0] = a[:2] / a[2]
    v = M.VIEW(T); return G.pin('roof').at(T, _wl[x, y, T0])[0] * v[0, 0] + v[:2, 2]
SIZES = [300, 252, 206, 166, 134, 116]                                      # canvas px per head width / 2
FACE = [(800, 2.32), (772, 2.26), (742, 2.12), (712, 1.96), (672, 1.70), (612, .52)]      # where he looks over the roof: canvas x, and how high his eyes are above the edge (in his own size)
def stage_(T):
    """how far he has shrunk: 0 whole .. 5 nothing left but hat and eyes, with a little overshoot at every step"""
    return sum(back(cl((T - t - .02) / .55), 1.1) for t in TICKS)
def lerp_(L, k): k = min(len(L) - 1.001, max(0., k)); i = int(k); a, b = np.array(L[i], float), np.array(L[i + 1], float); return a + (b - a) * (k - i)
def street1(T): a = W.ray(T, G.pin('roof').at(T, (-330, 1470))[0])[1]; a[2] = 0; a = P.unit(a); return a, P.unit(np.cross(a, DOWN))       # along the building (away from us), and out of its front toward the road
def roofgrip(T, at_, p, g, lift=0.):
    """a hand laid over the parapet at canvas point p: fingers go out over the edge and hang down its front -> wrist, turn (body space)"""
    al, n_ = street1(T); Rb = at_[1].T @ P.grip(n_, DOWN); e = G.reach(T, at_, p[0], p[1] - lift, -1.6); return e - Rb @ (V3(0, .14, .93) * g), Rb
ROLL = at('whole') + .52; ROWS = 5; XL, XR, YB = 415., 765., 3225.             # the list: when it drops, how many questions, its place on the wall
_bd = {}
def board(T):
    """the plane of the wall below the parapet: fn(u across 0..1, v down in rows) -> canvas px. Solved once at T6, then carried by the pin"""
    if not _bd:
        al, _ = street1(T6); v = M.VIEW(T6); e, d = W.ray(T6, spot(T6, *onroof(T6, (XL + XR) / 2))); X0 = e + d / np.linalg.norm(d) * 100; q = lambda U, V: W.src(T6, X0 + np.outer(U, al) + np.outer(V, DOWN))[0] * v[0, 0] + v[:2, 2]; us = np.linspace(-70, 70, 561); x = q(us, us * 0)[:, 0]; o = np.argsort(x); u0, u1 = np.interp((XL, XR), x[o], us[o]); vs = np.linspace(0, 160, 641); v1 = np.interp(YB, q(vs * 0 + (u0 + u1) / 2, vs)[:, 1], vs); _bd.update(q=q, u0=u0, u1=u1, v1=v1, Hi=np.linalg.inv(G.pin('roof').h(T6)), V0=v)
    b = _bd; v = M.VIEW(T); H = v @ G.pin('roof').h(T) @ b['Hi'] @ np.linalg.inv(b['V0'])
    def f(P_): P_ = np.asarray(P_, float).reshape(-1, 2); q = np.c_[b['q'](b['u0'] + (b['u1'] - b['u0']) * P_[:, 0], P_[:, 1] * b['v1'] / ROWS), np.ones(len(P_))] @ H.T; return q[:, :2] / q[:, 2:]
    return f
QM = P.curve([(.27, .33), (.31, .19), (.50, .12), (.70, .19), (.71, .35), (.55, .47), (.49, .57), (.49, .68)], 26); OK_ = np.array([(.17, .50), (.40, .80), (.86, .16)])
def list_(c, T, t0=ROLL, w=12, off=0.):
    """his list drops over the parapet, a question in every row. Each one that is answered becomes a green tick"""
    u = (T - t0) / .95
    if u <= 0 or off is None: return
    f_ = board(T); f = f_ if not off else (lambda q: f_(np.asarray(q, float).reshape(-1, 2) + (0, off))); n = ROWS + .12; l = n * (u * u if u < 1 else 1 - .05 * abs(math.sin((T - t0 - .95) * 9.)) * math.exp(-(T - t0 - .95) * 4.5)); r = .11 + .10 * (1 - l / n)
    e = np.linspace(0, 1, 7); c.fill(f([(0, 0), (1, 0), *((1, l * k) for k in e), *((0, l * k) for k in e[::-1])]), CARD)
    for i in range(ROWS):
        if l < i + .75: break
        d = TICKS[i]; k = cl((T - d) / .10); g = cl((T - d - .05) / .22)
        a, b, t, o = f([(0, i + .5), (1, i + .5), (.5, i), (.5, i + 1)]); y_ = lambda q: (a + b) / 2 + (np.asarray(q, float) - .5) @ np.stack([(b - a) * (1, .45), o - t])      # the writing leans half as much as the wall does: it stays readable
        if k < 1: m = QM.mean(0); a_ = ease((l - i - .75) / .3); c.pen(y_(m + (QM - m) * (1 - k)), WH, w * 1.05, a_, seed=300 + i); a_ >= 1 and k <= 0 and c.pen(y_([(.49, .83), (.49, .865)]), WH, w * 1.5, 1., seed=320 + i)
        if g > 0: c.pen(y_(OK_), GRN, w * 1.75, g, seed=340 + i)
    c.pen(f([(0, 0), (0, l)]), WH, w, 1., seed=350); c.pen(f([(1, 0), (1, l)]), WH, w, 1., seed=351)
    c.fill(f([(-.03, l - r * .4), (1.03, l - r * .4), (1.03, l + r), (-.03, l + r)]), CARD)             # the rest of the paper is still rolled up at its foot
    c.pen(f([(-.03, l - r * .4), (1.03, l - r * .4)]), WH, w * .9, 1., seed=352); c.pen(f([(-.03, l - r * .4), (-.05, l + r * .3), (-.03, l + r), (1.03, l + r), (1.06, l + r * .3), (1.03, l - r * .4)]), WH, w, 1., seed=353)
DRUM = [[30.62, 31.12], [30.74, 31.24], [30.86, 31.36], [30.98, 31.48]]           # his other hand drums on the roof while he waits for the answers
def tap(T, K, amp=1.):
    """four fingers (index first) that lift and land at the seconds in K (little finger first)"""
    o = []
    for i in range(4): up = max([0.] + [math.sin(pi * cl((T - t + .26) / .26)) ** 1.2 for t in K[3 - i] if t - .26 < T < t]) * amp; o.append((CUR[i][0] - .34 * up, CUR[i][1] - .52 * up, CUR[i][2] - .2 * up))
    return tuple(o)
@act(CUT6, CUT7)
def gamut(c, T):
    k = stage_(T); z = M.VIEW(T)[0, 0] / .8; pr = float(lerp_([(q,) for q in SIZES], k)[0]); px_ = pr * z; x, h = lerp_(FACE, k);      # pr = his size as seen at T6, px_ = now that the camera has come closer
    up = seg_(T, ROLL - .55, ROLL - .12) * (1 - seg_(T, ROLL - .08, ROLL + .30)); nod = seg_(T, ROLL - .05, ROLL + .25) * (1 - seg_(T, ROLL + 1.05, ROLL + 1.7)); s = M.VIEW(T)[0, 0]; D = 400.; br = .02 * math.sin(T * 1.7)
    e = on_wall(T, x); at_ = G.facing(T, spot(T, e[0], e[1] - (h + br + .16 * up - .06 * nod) * px_), D, 7.6, px_ * D / (4 * 588.2 * s))
    jolt = sum(math.exp(-(T - t) * 4.5) * (T > t) for t in TICKS); look = sum(seg_(T, t - .06, t + .06) * (1 - seg_(T, t + .5, t + .8)) for t in TICKS) + nod; g = 1.25; w_ = min(k, 4.) / 4
    wl, Rl = roofgrip(T, at_, on_wall(T, x - 1.75 * pr), g); wr, Rr = roofgrip(T, at_, on_wall(T, x + 1.75 * pr), g)
    pose = dict(GR, head=(.06 - .10 * look, .15 - .10 * jolt + .06 * nod - .05 * up, .02), gaze=(.42 - 1.05 * look, .62 + .25 * look), lid=(max(0., .22 * (1 - jolt) - .2 * w_) + blink(T, 28.35, 30.3, 34.3, 38.2) * .8,) * 2, brow=(.3 + .6 * jolt + .35 * up,) * 2, browz=(-.2 + 1.2 * jolt + .25 * min(k, 4),) * 2, smile=.75 - .3 * k, must=.25 + .1 * up - .15 * k, mouth=.2 * jolt, mw=.42 - .15 * jolt, eye=1 + .06 * k + .25 * jolt, hr=wl, hr_R=Rl, hl=wr, hl_R=Rr, curl_r=CUR, curl_l=tap(T, DRUM), thumb_r=(1.1, .2), thumb_l=(1.1, .2), hand=g, arm=1.1, spread=.10, pole_r=(-1, .3, -.3), pole_l=(1, .3, -.3))
    pos, rt, sk = at_; R_ = P.banker(**pose); kw = dict(pos=pos, rot=rt, scale=sk); ref = pos + rt @ (V3(0, 0, 7.6) * sk); fing = lambda n: n[0] == 'f' and n[1].isdigit() or n.startswith('nail'); lw = 12
    with G.on(c), G.behind(c): G.ink(c, G.body(R_, only=lambda n: HIP(n) and not fing(n), paper=(26, 20, 15), **kw), w=G.px(c, ref, lw), tol=TOL)
    G.edges(c); list_(c, T)
    with G.on(c): G.ink(c, G.body(R_, only=fing, paper=(26, 20, 15), **kw), w=G.px(c, ref, lw), tol=TOL)
# ================================================================ 8  you present everything up front: an ordinary man climbs down his own list and asks, politely
def place_x(x): return x + (float(R['md'][min(R['n'] - 1, round(CUT7 * F) + 2)]) - float(R['md'][round(CUT6 * F) + 2])) * .8 / 2160       # (the street stays where it was, only he has moved)
cam(CUT7, .8, place_x(.64), d=0); cam(44.75, .9, (float(R['md'][round(CUT7 * F) + 2]) * .9 - 213) / 2160, d=1.7); CAPY.append((CUT7, CUT8, 1180))
EVERY, HOWM = at('everything', after=39.), at('how', after=44.8); OVER, LAND, NEAR_ = EVERY + .45, EVERY + 1.40, EVERY + 3.66      # he climbs over, he lands, he stands beside him
SMALL = lambda n: n.split('_')[0] not in ('lidline', 'mline', 'nail0', 'nail1', 'nail2', 'nail3', 'button0', 'button1', 'pocket', 'hanky', 'band1', 'ear')      # what a pen leaves out of a figure as tall as a thumb
def man(c, T, x, y, px_, pose, w=12, front=False, **o):
    """him at an ordinary size: eyes at canvas (x, y), px_ canvas px per head width / 2"""
    s = M.VIEW(T)[0, 0]; at_ = G.facing(T, spot(T, x, y), 4 * 588.2 * s / px_, 7.6, 1., **o); pos, rt, sk = at_
    with G.on(c): G.ink(c, G.body(P.banker(**pose), pos=pos, rot=rt, scale=sk, paper=(26, 20, 15), only=SMALL if px_ < 75 else None), w=G.px(c, pos + rt @ (V3(0, 0, 7.6) * sk), w), tol=TOL * (1 if px_ > 75 else .5))
    return at_
def beside(T, gap=330.):
    """canvas x (as at the start of the scene) of the left edge of his hair, calmed down over half a second, minus a gap: where somebody can stand next to him without being covered"""
    o = []; tx = M.VIEW(CUT7 + .05)[0, 2]
    for d in np.linspace(-.30, .30, 13): t = min(max(T + d, CUT7 + .03), CUT8 - .03); o.append(R['_h'][fr(t), 2] * .8 + tx)
    w = np.hanning(15)[1:-1]; return float(np.array(o) @ w / w.sum()) - gap
def stride(ph, a=1.):
    """walking toward us: feet, arms and the rise of the body for phase ph"""
    f = lambda q, s: (s * .55, -.1 - .9 * a * math.sin(q), .62 * a * max(0., math.cos(q)) ** 1.3); h = lambda q, s: (s * 1.95, -.3 + .75 * a * math.sin(q), 2.85 + .12 * a * abs(math.sin(q)))
    return dict(fl=f(ph, 1), fr=f(ph + pi, -1), hl=h(ph + pi, 1), hr=h(ph, -1)), .16 * a * abs(math.sin(ph))
def says(T, a, b):
    """a drawn mouth that says his words with him: open while a word between a and b sounds"""
    return max([0.] + [(.16 + .40 * abs(math.sin(T * 10.2))) * ease((T - x + .04) / .08) * ease((y + .05 - T) / .08) for x, y, _ in R['words'] if a - .05 <= x < b and x - .04 < T < y + .05])
def hat_off(q, tgt, up, off, two, turn=(-.06, 0.)):
    """one hand goes up to the brim (up), the hat comes off in an arc and stops at tgt (off), the other hand takes the other side of the brim (two). turn = how the hat is held at the end (nod, tilt)"""
    q0 = {**P.P0, **q}; Rq, mid = P.headframe(q0); on0 = np.array(mid + Rq @ V3(0, 0, .70)); arc = math.sin(pi * off); ph = on0 * (1 - off) + np.asarray(tgt) * off + V3(1.5, -1.3, 1.2) * arc; Rh = Rq @ P.rx(-.05); U, _, Vt = np.linalg.svd(Rh * (1 - off) + P.rx(turn[0]) @ P.ry(turn[1]) * off); Hw = U @ Vt @ P.ry(-.5 * arc)
    gr = lambda sd: P.grip((-sd * .75, -.35, -.45), (-sd * .35, .1, .9)); hd = lambda sd: ph + Hw @ V3(sd * 1.45, .0, .14) + V3(sd * .62, .32, .30); c4 = lambda k: tuple(tuple(a * (1 - k) + b * k for a, b in zip((.35, .4, .3), (.55, .95, .5))) for _ in range(4))
    return dict(hat=tuple(Rq.T @ (ph - on0)), hatM=Hw, hl=np.array(q['hl']) * (1 - up) + hd(1) * up, hr=np.array(q['hr']) * (1 - two) + hd(-1) * two, hl_R=gr(1) if up > .3 else None, hr_R=gr(-1) if two > .3 else None, curl_l=c4(up), curl_r=c4(two), thumb_l=(.4, .4), thumb_r=(.4, .4), pole_l=(1, .3, -.8), pole_r=(-1, .3, -.8), hand=1.1)
@act(CUT7, CUT8)
def ordinary(c, T):
    n = lambda a, b: seg_(T, a, b)
    if T < OVER:                                                            # he looks at his list, looks at you, and is gone behind the roof
        dn = n(EVERY - .30, EVERY + .30); px_ = 116 - 62 * dn; x = 612 - 18 * dn; h = .52 - 3.5 * dn; e = on_wall(T, x); s = M.VIEW(T)[0, 0]; at_ = G.facing(T, spot(T, e[0], e[1] - h * px_), 400., 7.6, px_ * 400. / (4 * 588.2 * s)); look = n(CUT7 + .05, CUT7 + .2) * (1 - n(CUT7 + .55, CUT7 + .7)); g = 1.25; hold = T < EVERY - .22
        pose = dict(GR, head=(.06 - .16 * look, .10 + .1 * look, .02), gaze=(.42 - 1.2 * look, .55 + .3 * look), lid=(blink(T, CUT7 + .62) * .8,) * 2, brow=(.5,) * 2, browz=(.9,) * 2, smile=-.5, eye=1.3, must=-.4, hand=g, arm=1.1, spread=.10)
        if hold: (wl, Rl), (wr, Rr) = (roofgrip(T, at_, on_wall(T, x + q * 1.75 * px_), g) for q in (-1, 1)); pose |= dict(hr=wl, hr_R=Rl, hl=wr, hl_R=Rr, curl_r=CUR, curl_l=CUR, thumb_r=(1.1, .2), thumb_l=(1.1, .2), pole_r=(-1, .3, -.3), pole_l=(1, .3, -.3))
        pos, rt, sk = at_; R_ = P.banker(**pose); kw = dict(pos=pos, rot=rt, scale=sk, paper=(26, 20, 15)); ref = pos + rt @ (V3(0, 0, 7.6) * sk); fing = lambda m: m[0] == 'f' and m[1].isdigit() or m.startswith('nail')
        with G.on(c), G.behind(c): G.ink(c, G.body(R_, only=lambda m: HIP(m) and not fing(m), **kw), w=G.px(c, ref, 12), tol=TOL)
        list_(c, T)
        if hold:
            with G.on(c): G.ink(c, G.body(R_, only=fing, **kw), w=G.px(c, ref, 12), tol=TOL)
        return
    if T < LAND:                                                            # over the edge and down the paper, hand under hand
        u = cl((T - OVER) / (LAND - OVER)); cl_ = ease(u / .30); sl = cl((u - .30) / .62); sl = sl * sl; ph = u * 19; y = 2440 - 130 * cl_ + (3253 - 2310) * sl; e = on_wall(T, 590, y); wob = math.sin(ph) * (1 - sl)
        pose = dict(hl=(.55, -1.1, 9.1 + .25 * wob), hr=(-.45, -1.1, 9.3 - .25 * wob), hl_R=P.grip((-.2, 0, 1), (-1, 0, 0)), hr_R=P.grip((.2, 0, 1), (1, 0, 0)), curl_l=((1.3, 1., .5),) * 4, curl_r=((1.3, 1., .5),) * 4, pole_l=(1, 0, -.2), pole_r=(-1, 0, -.2), fl=(.62, -.6, .9 + .3 * wob), fr=(-.62, -.5, .7 - .3 * wob), brow=(.6, .6), browz=(.6, .6), smile=-.2, gaze=(.2, .9), eye=1.2)
        list_(c, T)
        with contextlib.nullcontext() if cl_ >= 1 else G.behind(c): man(c, T, e[0], e[1], 32., pose, w=6.5, roll=.10 * wob)
        return
    v = ease((T - LAND + .1) / .5); drop = max(0., T - LAND - .02); list_(c, T, off=(9.5 * drop * drop if drop < 1. else None))
    u = cl((T - LAND - .30) / (NEAR_ - LAND - .30)); u = u if u < .72 else .72 + .28 * (1 - (1 - (u - .72) / .28) ** 2) * 1.0; D0, D1 = 1882 / 32., 1882 / 215.; D = D0 + (D1 - D0) * u; px_ = 1882 / D; w_ = (1 - n(NEAR_ - .45, NEAR_)) * n(LAND + .22, LAND + .5); ph = (T - LAND) * 9.6; J, bob = stride(ph, w_); land = math.exp(-max(0., T - LAND) * 9) * math.cos((T - LAND) * 14)
    x = 590 + (min(560., beside(T)) - 590) * u; y = 3350 - 3.02 * px_ - bob * px_ + .55 * land * px_ * (T < LAND + .5)
    up_, off, two = n(NEAR_ - .22, NEAR_ + .20), n(NEAR_ + .16, NEAR_ + .82), n(NEAR_ + .50, NEAR_ + .95); ask = n(HOWM - .15, HOWM + .1); more = [n(t - .12, t + .12) for t in (at('more', after=46.), at('more', nth=1, after=46.))]; talk = says(T, HOWM, CUT8); bow = n(NEAR_ + .45, NEAR_ + .78) * (1 - n(NEAR_ + .80, NEAR_ + 1.1)); want = n(at('want?', after=46.) - .05, at('want?', after=46.) + .3)
    head = dict(head=(.30 * n(NEAR_ - .3, NEAR_ + .2), .02 + .26 * bow - .04 * ask, .05 * off + .05 * sum(more)), headp=(0, 0, 0))
    pose = dict(J, **head, gaze=(.75, .10 - .1 * ask), lid=(.10 + blink(T, NEAR_ + .1, 45.75, 47.55) * .8 + .5 * bow,) * 2, brow=(.35 + .5 * ask,) * 2, browz=(.35 + .35 * ask,) * 2, smile=.45 + .35 * want, must=.1 + .25 * want, mouth=talk, jaw=talk * .5, eye=1.05)
    if up_ > 0: pose |= hat_off(pose, V3(.0, -2.15, 4.55 + .10 * sum(more)), up_, off, two)      # hat off, in both hands before his chest
    v = M.VIEW(T); v0 = M.VIEW(CUT7 + .05); z = v[0, 0] / v0[0, 0]; x = (x + 17 * sum(more) - v0[0, 2]) * z + v[0, 2]; y = (y - v0[1, 2]) * z + v[1, 2]      # (the camera comes closer while he asks)
    man(c, T, x, y, px_ * z, pose, w=8 + 4 * cl((px_ - 32) / 100), roll=.045 * math.sin(ph) * w_ + .035 * sum(more), tip=.05 * bow)
# ================================================================ 9  do you want some more money: he turns up at the other shoulder, the hat full
cam(CUT8, .8, .30, d=0); CAPY.append((CUT8, CUT9, 1180)); MORE = at('more money', after=48.)
@act(CUT8, CUT9)
def money(c, T):
    n = lambda a, b: seg_(T, a, b); in_ = back(cl((T - CUT8 - .02) / .42), 1.0); jog = math.exp(-max(0., T - MORE) * 6) * math.sin((T - MORE) * 21) * (T > MORE); px_ = 188.; x = 2700 - 948 * in_; y = 2600 - 12 * abs(jog)
    hp = V3(-1.38, -1.9, 5.45 + .16 * abs(jog)); Hw = P.ry(pi + .05 + .05 * jog) @ P.rx(.12); q0 = dict(head=(-.30, .06 - .05 * abs(jog), -.06), headp=(0, 0, 0)); Rq, mid = P.headframe({**P.P0, **q0}); on0 = np.array(mid + Rq @ V3(0, 0, .70))
    pose = dict(q0, gaze=(-.85, .10), lid=(.05 + blink(T, 49.2) * .8,) * 2, brow=(.75, .75), browz=(.35, .35), smile=.9, must=.45, mouth=says(T, CUT8, CUT9), jaw=.3 * says(T, CUT8, CUT9), eye=1.05, hat=tuple(Rq.T @ (hp - on0)), hatM=Hw, hr=hp + V3(.78, .10, -1.52), hr_R=P.grip((-1, -.25, .05), (0, 0, 1.)), curl_r=((.12, .25, .2),) * 4, thumb_r=(1.0, .2), pole_r=(-.4, .2, -1.), spread=.22, hand=1.15, arm=.95)      # the hat upside down on his flat hand, like a waiter
    s = M.VIEW(T)[0, 0]; at_ = G.facing(T, spot(T, x, y), 4 * 588.2 * s / px_, 7.6, 1., roll=-.04); pos, rt, sk = at_; R_ = P.banker(**pose); front_ = lambda m: m in ('hat', 'band0', 'band1') or m.split('_')[0] in HANDS and m.endswith('_r'); kw = dict(pos=pos, rot=rt, scale=sk, paper=(26, 20, 15))
    with G.on(c):
        w_ = G.px(c, pos + rt @ (V3(0, 0, 7.6) * sk), 12); G.ink(c, G.body(R_, only=lambda m: not front_(m), **kw), w=w_, tol=TOL)
        G.ink(c, [B.item('gi_money', pos=G.space(at_, hp + V3(0, 0, .10 * abs(jog))), rot=rt @ P.ry(.05 + .05 * jog), verts=B.model('gi_money').V * np.array((1.12, 1., 1.05)) * sk, paper=(38, 62, 24))], w=w_ * .85, tol=.03)
        G.ink(c, G.body(R_, only=lambda m: front_(m) and m != 'thumb_r', **kw), w=w_, tol=TOL)
# ================================================================ 10  and nobody gives a damn: the small one on the post is now him
def tx_(t): return float(R['md'][min(R['n'] - 1, round(t * F) + 2)]) * .8                          # (where the view has to stand so that a street point keeps its place: x = (tx_ + shift) / 2160)
cam(CUT9, S0, .5, d=0); cam(51.85, .8, (tx_(CUT9) - 410) / 2160, d=1.15); CAPY.append((at('but corporate') - .02, CUT10, 1180)); vert_mute.append((CUT10, CUT10 + .36)); vert_mute.append((52.12, at('but corporate') - .04))      # (while the camera pulls back nothing stands on his forehead)
SIGN = np.array((5.467, 2.682, 7.935)); _fix = ((1480, 1486, 1492, 1498, 1501, 1538, 1547, 1556, 1560), (8., 4., 4., 1., -4., 6.7, 9.5, 9.2, 6.), (-11., -3., 3., 5., 2., 2.7, 3.4, 2.3, -2.))
def poletop(T): f = fr(T); return W.src(T, SIGN)[0][0] + (np.interp(f, _fix[0], _fix[1]), np.interp(f, _fix[0], _fix[2]))       # the post of the round-about sign: solved in 3D from the frames that show it, set right where it is seen
BUT = at('but corporate'); UNREG = at('unregulated'); GIVES = at('gives a')
@act(BUT + .16, CUT10)
def ignored(c, T):
    n = lambda a, b: seg_(T, a, b); up = n(BUT + .24, BUT + .98); cl_ = 1 - up; hg = math.sin(T * 14) * cl_; px_ = 42.; s = M.VIEW(T)[0, 0]; hid = n(54.15, 54.4) * (1 - n(55.15, 55.45)) + n(56.1, 56.35); sad = n(GIVES + .1, GIVES + .6); wave = math.sin(T * 9.5) * hid * (1 - sad); hop = abs(math.sin(T * 6.2)) * .28 * max(hid * (1 - sad), .35 * n(BUT + .9, BUT + 1.1))
    o = poletop(T); at_ = G.facing(T, o + (0, 7.2 * cl_ * px_ / s), 4 * 588.2 * s / px_, 0., 1., roll=.05 * wave + .06 * (1 - hid)); pos, rt, sk = at_
    lo, hi = V3(3.0, -1.4, 5.7), V3(.35 + .9 * wave, -.8, 11.1); hp = (lo * (1 - hid) + hi * hid) * up + V3(1.1, -1.2, 9.6) * cl_ + V3(0, 0, .12 * math.sin(T * 5)) - V3(0, 0, 5.2) * sad; Hw = P.ry(pi + .12 * wave) @ P.rx(.12); q0 = dict(head=(-.35 * (1 - hid) - .1, .05 - .12 * hid + .4 * sad, .04 * wave), headp=(0, 0, 0)); Rq, mid = P.headframe({**P.P0, **q0}); on0 = np.array(mid + Rq @ V3(0, 0, .70))
    hr = hp + V3(-1.35 + .9 * (1 - hid), .1, -.9 - .5 * (1 - hid)); hl = (hp + V3(1.35, .1, -.9)) * hid + V3(1.2, -1.0, 5.2) * (1 - hid) + V3(-.7, -.4, 3.6) * cl_
    pose = dict(q0, gaze=(.9, -.1), lid=(.05 + .35 * sad + blink(T, 53.9, 55.9) * .8,) * 2, brow=(.7 - .3 * sad,) * 2, browz=(.5 + .5 * sad,) * 2, smile=.7 - 1.2 * sad, must=.2 - .4 * sad, eye=1.1, hat=tuple(Rq.T @ (hp - on0)), hatM=Hw, hr=hr, hl=hl, hr_R=P.grip((.2, -.2, 1), (.6, 0, -.2)), hl_R=P.grip((-.2, -.2, 1), (-.6, 0, -.2)), curl_l=((.6, .9, .5),) * 4, curl_r=((.6, .9, .5),) * 4, arm=1.5, hand=1.1, fl=(.34, -.1, hop + .5 * max(0, hg)), fr=(-.34, -.1, hop + .5 * max(0, -hg)), toe=(.5, -.5), pole_l=(1, .2, -.4), pole_r=(-1, .2, -.4))
    R_ = P.banker(**pose); kw = dict(pos=pos + rt @ (V3(0, 0, hop) * sk), rot=rt, scale=sk, paper=(26, 20, 15)); front_ = lambda m: m in ('hat', 'band0'); small = lambda m: SMALL(m) and not m.startswith(('thumb', 'cuff'))
    with G.on(c):
        w_ = G.px(c, pos + rt @ (V3(0, 0, 7.6) * sk), 7.5); G.ink(c, G.body(R_, only=lambda m: small(m) and not front_(m), **kw), w=w_, tol=TOL * .5)
        G.ink(c, [B.item('gi_money', pos=G.space((kw['pos'], rt, sk), hp), rot=rt @ P.ry(.12 * wave), verts=B.model('gi_money').V * np.array((1.15, 1., 1.25)) * sk, paper=(38, 62, 24), hide=[m for m in B.model('gi_money').names if m[0] == 'c'])], w=w_ * .85, tol=.03)
        G.ink(c, G.body(R_, only=front_, **kw), w=w_, tol=TOL * .5)
# ================================================================ 11  let me say that again: he looks round, nobody there, and then
cam(CUT10, S0, .37, d=0); cam(58.95, .8, (tx_(CUT10) - 740) / 2160, d=1.15); CAPY.append((59.5, END + 1, 1180))
FACE_ = ('head', 'ear', 'nose', 'hat', 'eye', 'pupil', 'lid', 'lidline', 'shut', 'brow', 'must', 'mline', 'mouth', 'band0', 'band1')      # the roof hides the rest
@act(59.9, END + 1)
def heard(c, T):
    up = ease((T - 60.15) / 1.75); px_ = 235.; q = G.pin('town').at(T, [(2900, 1085)])[0]; v = M.VIEW(T); s = v[0, 0]; roof = q[1] * s + v[1, 2]; x = q[0] * s + v[0, 2] - 40; y = roof + 2.95 * px_ - 4.15 * px_ * up
    nar = seg_(T, END - .62, END - .3); pose = dict(GR, head=(-.10, .12, .03), gaze=(-.75, .62), lid=(.16 + .28 * nar,) * 2, brow=(.3 - .3 * nar, .3 + .5 * nar), browz=(-.25 - .3 * nar, -.25), smile=.2, must=.1)
    giant(c, G.facing(T, spot(T, x, y), 700., 7.6, px_ * 700. / (4 * 588.2 * s)), pose, w=12, only=lambda m: m.split('_')[0] in FACE_)
