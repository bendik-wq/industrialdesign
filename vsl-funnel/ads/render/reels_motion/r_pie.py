"""PIE "Never give away a piece of the pie". The running picture is a pie on a table (../lab/slice.py). An investor with a monocle eats it slice by slice, looks after it, picks the money out of the filling, blows out the candle and ties a napkin round his neck to explain how the rest has to be eaten, until his own slice lands in his face. The bank wants one crumb a month, lifts its hat and goes. See ../lab/slice.md"""
import math, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../lab', HERE + '/../longform/sims']
import motion as M; from motion import shot, ease, out, into, seg, spring, keys, lerp, cl, WH, GRN, RED, CARD
import slice as SL
from slice import V3, G, Man, tool, hands, bar, mix, PAPER
from vert import cam, at, end, CAPY, CEN, R as RL, S0, _i; CEN['bullshit'] = 'bullsh*t'      # as in the other reels
P = SL.P; pi = math.pi; F = M.F; SL.install(); END = RL['len']
PIE = SL.Pie(1080., 2830., 930., a0=math.radians(10), crust=(168, 192, 208)); LS = 4; W = .90              # the size of his picture while it is a pie
CUT = lambda k: RL['seg'][k][0] / F                                          # where footage cut k begins (reel seconds)
_cuts = sorted(q[0] / F for q in RL['seg']); near = lambda T: min(_cuts, key=lambda q: abs(q - T))
# ---------------------------------------------------------------- when the picture is a pie, and when it is only his face
A0, A1 = -1., near(at('Second'))                                             # frame 1 .. "diluting yourself"
B0, B1 = near(end('Second thing')), near(at("If you're looking"))            # oversight, bullshit
C0, C1 = at("because they're going") - .10, near(at('the reason why'))      # money back, the candle
D0, D1 = at('you', after=at('because one')) - .16, at('But at least') - .08  # whole again, the bank
E0, E1 = near(at("who's taken")), at("The bank's not a manager") - .06       # napkin, pied
F0_, F1 = at('The bank is your') - .06, END + 1.
VIEWS = [(A0, A1), (B0, B1), (C0, C1), (D0, D1), (E0, E1), (F0_, F1)]; PIEV = lambda T: any(a - 1e-4 <= round(T * F) / F + 1e-6 < b - 1e-4 for a, b in VIEWS)
SL.ON[0] = PIEV; CAPY.append((0, END + 1, 3130.))
for a, b in VIEWS: cam(max(0., a), W, d=0); b < END and cam(b, S0, d=0)
# ---------------------------------------------------------------- small helpers
s01 = lambda T, a, d: ease((T - a) / d)
def bump(T, a, d): u = (T - a) / d; return math.sin(pi * u) if 0 < u < 1 else 0.
def blink(T, *t): return max([0.] + [bump(T, q - .09, .2) for q in t])
def pose_of(i, x, y, z=0., turn=0., tilt=0., tip=0., k=1., r=.0):
    """G that brings the point at radius r of wedge i to canvas (x, y)"""
    g = G((0, 0, 0), turn, tilt, tip, k); am = PIE.ang(i) + PIE.da / 2; X = PIE.mover(i, g)(PIE.pol(r * PIE.R, am, 0.)[None])[0]; Z = X[2] + z; q = SL.F0 / (SL.F0 - Z); g.d = np.array(((x - PIE.cx) / q - X[0], (PIE.cy - y) / q - SL.SIG * Z - X[1], z)); return g
def rest_xy(i, r=.55): return PIE.prj(PIE.pol(r * PIE.R, PIE.ang(i) + PIE.da / 2, 0.)[None])[0]
def fly(T, i, *K, r=.55):
    """K = (time, x, y, z, turn, tilt, tip, k): the point r of wedge i goes through these"""; v = keys(T, *[(q[0], tuple(q[1:])) for q in K]); return pose_of(i, v[0], v[1], v[2], v[3], v[4], v[5], v[6], r)
def under(c, i, g, kind='fork', L=820., w=150., sink=.80, side=0.):
    """the tool that carries wedge i: it comes in under the crust -> (x, y) of the place where the hand holds it, direction"""
    a = PIE.tip_at(i, g, 1.18, -60.); b = PIE.tip_at(i, g, sink, -60.); u = (b - a) / (np.hypot(*(b - a)) + 1e-6); ca, sa = math.cos(side), math.sin(side); u = np.array((u[0] * ca - u[1] * sa, u[0] * sa + u[1] * ca)); tool(c, kind, b[0], b[1], u, L=L, w=w); h = b - u * L * .84; return h, u
def steam(c, T, a=1., x=(700, 1080, 1460), y=1850., h=620.):
    for i, x_ in enumerate(x if a > .12 else ()):
        u = np.linspace(0, 1, 26); ph = T * 1.7 + i * 2.1; q = np.stack([x_ + 60 * np.sin(u * 5.5 - ph) * (.25 + u), y - 40 * (i % 2) - h * (.75 + .25 * (i == 1)) * u], 1)
        for k in range(3): c.pen(q[8 * k:8 * k + 10], mix(PAPER, WH, a * (.50, .36, .18)[k]), (15, 13, 10)[k], seed=i, wob=.4)
def coin(c, x, y, r=62., sq=1., col=GRN):
    a = np.linspace(0, 2 * pi, 30); q = lambda k: np.stack([x + r * k * sq * np.cos(a), y + r * k * np.sin(a)], 1); c.fill(q(1.)); c.pen(q(1.), col, 12, seed=1, wob=.4)
    if sq > .3: c.words('$', [(x - r * .5 * sq, y - r * .62), (x + r * .5 * sq, y - r * .62), (x + r * .5 * sq, y + r * .62), (x - r * .5 * sq, y + r * .62)], 1., col, fit=True)
def flag(c, x, y, u, text=None, s=1., seed=0, wv=0.):
    """a paper flag on a toothpick, as on a sandwich; u = 0..1 it has gone in"""
    y = y - (1 - u) * 240; L = 330 * s; c.pen([(x, y), (x, y - L)], CARD, 26 * s, seed=seed, wob=0); c.pen([(x, y), (x, y - L)], WH, 12 * s, seed=seed, wob=.2); w, h = (380 if text else 250) * s, 165 * s; X = np.linspace(0, 1, 10); wob = 9 * s * np.sin(X * 6 + wv); t = np.stack([x + X * w, y - L + wob], 1); b = np.stack([x + X * w, y - L + h + wob], 1); q = np.r_[t, [(x + w * .90, y - L + h / 2 + wob[-1])], b[::-1]]; c.fill(q, (246, 250, 250)); c.pen(np.r_[q, q[:1]], CARD, 9 * s, seed=seed, wob=.3)
    if text: c.words(text, [(x + 26 * s, y - L + 26 * s), (x + w * .86, y - L + 26 * s), (x + w * .86, y - L + h - 24 * s), (x + 26 * s, y - L + h - 24 * s)], 1., RED, fit=True)
    else:
        for j in range(3): v = np.linspace(0, 1, 14); c.pen(np.stack([x + (30 + v * (w * .72 - 40 * (j == 2))), y - L + (45 + 38 * j) * s + 7 * s * np.sin(v * 19 + seed + j)], 1), RED if j == 0 else CARD, 8 * s, seed=j, wob=.2)
def candle(c, x, y, h, fl=1., lean=0., T=0., smoke=0.):
    """on the pie; fl = the flame, smoke = seconds since it went out"""
    if h <= .02: return
    H = 330 * h; w = 38; q = np.array([(x - w, y), (x - w, y - H), (x + w, y - H), (x + w, y)]); c.fill(q, CARD); c.outline(q, WH, 11, seed=3)
    for j in range(4):
        yy = y - H + 60 + 80 * j
        if yy < y - 30: c.pen([(x - w, yy + 26), (x + w, yy - 26)], GRN, 12, seed=j, wob=.2)
    c.pen([(x, y - H), (x + 3, y - H - 34)], WH, 8, seed=9)
    if fl > .03: a = np.linspace(-pi / 2, 1.5 * pi, 26); hh = 78 * fl * (1 + .07 * math.sin(T * 17)); f = np.stack([x + 34 * fl * np.cos(a) * (1 - .35 * np.maximum(0, -np.sin(a))), y - H - 34 - hh + hh * np.sin(a) * np.where(np.sin(a) < 0, 1.35, .95)], 1); f[:, 0] += lean * 90 * ((y - H - 20 - f[:, 1]) / 160).clip(0, 2) ** 1.3; c.fill(f, (246, 250, 250)); c.pen(f, WH, 10, seed=4)
    if 0 < smoke < 2.5: u = np.linspace(0, 1, 24) * cl(smoke / .7); c.pen(np.stack([x + lean * 60 * np.exp(-u * 3) * 0 + 46 * np.sin(u * 7 - smoke * 3) * u, y - H - 40 - 430 * u], 1), mix(PAPER, WH, .75 * (1 - cl((smoke - .9) / 1.2))), 13, seed=5, wob=.4)
STICK = [(118., -36., 80.), (-150., 118., 58.), (-62., -262., 56.), (96., 250., 50.)]          # what stays: one coin where the monocle was, one on the cheek, one in his hair, one on the chin
def splat(c, x, y, t, stay=1., seed=4):
    """the filling: coins fly off to all sides, a few stay on his face"""
    g = np.random.default_rng(seed)
    for i in range(13):
        a = 2 * pi * (i + g.uniform(-.25, .25)) / 13; v = g.uniform(1500, 2500); sp = g.uniform(5, 12); X, Y = x + math.cos(a) * (170 + v * t), y + math.sin(a) * (170 + v * t) + 2900 * t * t
        if t < 1. and Y < 2100: coin(c, X, Y, 44. + 16 * (i % 3), sq=max(.12, abs(math.cos(sp * t + i))))
def stuck(c, m, t):
    H, mid = P.headframe(m.R['q']); f = m.px(mid + H @ V3(0, -1., 0)); hx, hy = f
    for i, (dx, dy, r) in enumerate(STICK): s_ = 0 if i == 0 else 220 * into((t - 1.35 - .12 * i) / .9, 2) * 6; coin(c, hx + dx, hy + dy + s_, r)
CH = lambda T, a, d=1.4, r=.34: (abs(math.sin(pi * (T - a) / r)) if a < T < a + d else 0.)      # chewing
# ================================================================ 1  he eats
BITE1, BITE2, KN1, EQ, DIL = at('investing'), at('investors,'), at('give up'), at('equity'), at('diluting')
def act1(c, T):
    # the investor: his place, his eyes
    hx, hy = keys(T, (0, (690., 800.)), (BITE1 - .5, (690., 800.)), (BITE1, (740., 815.)), (BITE1 + .3, (690., 790.)), (BITE2 - .25, (690., 790.)), (BITE2, (750., 815.)), (at('two'), (900., 760.)), (KN1, (980., 800.)), (EQ + .3, (980., 790.)), (EQ + 1.1, (1130., 820.)), (DIL, (960., 800.)), (A1, (900., 800.)))
    hy += 50.; m = Man(c, hx, hy + 6 * math.sin(T * 2.1), 300); ch = max(CH(T, BITE1 + .08, 1.2), CH(T, BITE2 + .1, 1.25), CH(T, EQ + 1.25, 1.2)); full = max(bump(T, BITE1, 1.5) ** .5, .0 if T < BITE2 else (1 - s01(T, at('two') - .1, .3)), .0 if T < EQ + 1.2 else 1 - s01(T, EQ + 2.2, .3))
    op = max(keys(T, (BITE1 - 1.5, .10), (BITE1 - .5, .95), (BITE1 - .05, 1.), (BITE1 + .05, .0)), keys(T, (BITE2 - .4, 0.), (BITE2 - .05, 1.), (BITE2 + .06, 0.)), keys(T, (EQ + .7, 0.), (EQ + 1.1, 1.), (EQ + 1.22, 0.)), keys(T, (DIL + .1, 0.), (DIL + .6, .8)))
    gx, gy = keys(T, (0, (.75, .55)), (BITE2 + .1, (.6, .5)), (BITE2 + .5, (0., -.1)), (at('two'), (-.2, .5)), (KN1 - .3, (-.8, .95)), (EQ, (-.8, .95)), (EQ + .8, (-.6, .6)), (EQ + 1.3, (0, 0)), (DIL - .3, (.8, .9)))
    # slices: 7 (right, on the fork from the first frame), 3 (left), 0 (upper right)
    x7, y7 = keys(T, (0, (1075., 1100.)), (BITE1 - 1.0, (1040., 1120.)), (BITE1 - .35, (1065., 1125.)), (BITE1, (905., 1135.)), (BITE1 + .4, (1005., 1150.)), (BITE2 - .3, (1005., 1150.)), (BITE2 + .02, (560., 1135.)), (BITE2 + .3, (560., 1135.))); w7 = .035 * math.sin(T * 2.6); have = [1] * 8; have[7] = 0; air = []
    b7 = 0. if T < BITE1 else .47; g7 = pose_of(7, x7, y7, 120, .10 + w7, -.12 + .10 * math.sin(T * 1.9), 0, .80, .40) if T < BITE2 + .06 else None
    t3 = EQ - .22; back3 = EQ + 1.12
    if T >= t3:
        have[LS] = 0
        if T < back3 + .06: x, y = rest_xy(LS, .4); air.append((LS, fly(T, LS, (t3, x, y, 0, 0, 0, 0, 1.), (EQ, x - 60, y - 60, 90, 0, .05, 0, 1.), (EQ + .55, 470., 1640., 260, .12, .16, 0, .92), (EQ + .95, 600., 1270., 160, -.02, .10, 0, .80), (back3, 890., 1180., 40, 0, .05, 0, .72), r=.4), 0.))
    t0 = DIL + .02
    if T >= t0: have[0] = 0; x, y = rest_xy(0, .4); air.append((0, fly(T, 0, (t0, x, y, 0, 0, 0, 0, 1.), (t0 + .25, x + 50, y - 90, 100, 0, -.05, 0, 1.), (t0 + .7, 1500., 1500., 220, -.35, -.14, 0, .9), (t0 + 1.1, 1240., 1130., 160, -.62, -.1, 0, .8), r=.4), 0.))
    # knife hand
    a1, a2 = PIE.ang(LS), PIE.ang(LS + 1); rim = lambda a, r: PIE.prj(PIE.pol(PIE.R * r, a)[None])[0]; k0 = np.array((330., 1560.)); c1, c2 = s01(T, KN1 - .02, .30), s01(T, at('up', after=KN1) + .30, .30)
    q1, q2 = rim(a1, 1.02 - .62 * c1), rim(a2, 1.02 - .40 * c2); tipk = keys(T, (KN1 - .55, tuple(k0)), (KN1 - .08, tuple(rim(a1, 1.02))), (KN1, tuple(q1)), (KN1 + .30, tuple(q1)), (KN1 + .55, tuple(rim(a2, 1.02))), (KN1 + .62, tuple(q2)), (KN1 + .9, tuple(q2)), (EQ - .15, tuple(rim(PIE.ang(LS) + PIE.da / 2, .95)))); kd = keys(T, (0, (.18, 1.)), (KN1 - .5, (.25, 1.)), (KN1 - .1, (.55, 1.)), (KN1 + .4, (.35, 1.)), (EQ - .1, (.5, .8)))
    knife = lambda: None; e3 = [q for q in air if q[0] == LS]; pose = {}; Lk = 900.; u = np.array(kd) / np.hypot(*kd); hk = tipk - u * Lk * .82
    if T > EQ - .15 and e3: b = PIE.tip_at(LS, e3[0][1], .55, -PIE.th); a = PIE.tip_at(LS, e3[0][1], 1.2, -PIE.th); v = (b - a) / np.hypot(*(b - a)); mixk = s01(T, EQ - .15, .15); u = u * (1 - mixk) + v * mixk; u /= np.hypot(*u); tipk = tipk * (1 - mixk) + b * mixk; hk = tipk - u * Lk * .80
    elif T > EQ: z = s01(T, back3, .5); u = np.array((lerp(.9, .18, z), lerp(.1, 1., z))); u /= np.hypot(*u); hk = np.array((lerp(120., 330., z), lerp(1150., 1000., z))); tipk = hk + u * Lk * .8
    # fork hand
    e0 = [q for q in air if q[0] == 0]; L = 800.
    if g7 is not None: b = PIE.tip_at(7, g7, .80, -80.); a = PIE.tip_at(7, g7, 1.18, -80.); uf = (b - a) / np.hypot(*(b - a)); tf = b
    elif e0: b = PIE.tip_at(0, e0[0][1], .80, -80.); a = PIE.tip_at(0, e0[0][1], 1.18, -80.); uf = (b - a) / np.hypot(*(b - a)); tf = b
    else:
        rz = PIE.prj(PIE.pol(PIE.R * .80, PIE.ang(0) + PIE.da / 2, -80.)[None])[0]; z = s01(T, DIL - .55, .5); p0 = keys(T, (BITE2 + .1, (800., 1090.)), (at('two'), (1420., 1500.)), (DIL - .6, (1460., 1640.))); d0 = keys(T, (BITE2 + .1, (-1., .1)), (at('two'), (-.45, .9))); tf = np.array(p0) * (1 - z) + rz * z; uf = np.array(d0) * (1 - z) + np.array((-.707, .707)) * z; uf /= np.hypot(*uf)
    hf = tf - uf * L * .84
    pose |= m.hold(hf[0], hf[1], (uf[0], 0, -uf[1]), 1) | m.hold(hk[0], hk[1], (u[0], 0, -u[1]), -1)
    bl = blink(T, 1.1, BITE2 + .55, at('two') + .3, DIL - .2); m.pose(gaze=(gx, gy), mouth=max(op, .18 * ch), jaw=max(op * .9, .28 * ch), fat=.9 * cl(full), smile=.55, must=.35 + .5 * ch * .4, lid=(.22 + .7 * bl, .10 + .8 * bl), brow=(.35 + .3 * op, .7 + .2 * op), head=(.05 * math.sin(T), .06 + .05 * ch, .06 * math.sin(T * 1.3)), **pose)
    m.draw(only=lambda n: not hands('l', 'r')(n)); PIE.dish(c); steam(c, T, .55, x=(1420, 1700) if T < BITE2 else (1330,), y=1850., h=420.) if False else None; PIE.rest(c, have)
    if T < EQ: PIE.crack(c, a1, c1); PIE.crack(c, a2, c2)
    fork = lambda: tool(c, 'fork', tf[0], tf[1], uf, L=L, w=150.); kn = lambda: tool(c, 'knife', tipk[0], tipk[1], u, L=Lk, w=130.)
    if e3: kn()
    for i, g, b in [q for q in air if q[0] == LS]: PIE.piece(c, i, g, b)
    if not e3: kn()
    fork()
    if g7 is not None: PIE.piece(c, 7, g7, b7)
    for i, g, b in e0: PIE.piece(c, i, g, b)
    m.draw(only=hands('l', 'r'), key='h')
# ================================================================ 2  he looks after it
OV, FL_ = at('oversight.'), [at('burdened', 1), at('by', 1), at('bullshit.')]; HAVE2 = [0, 1, 1, 1, 0, 1, 1, 0]
SPOT = [(500., 2370., 0., None, .92), (1330., 2100., 1., None, .92), (830., 2170., 2., 'MY IDEA', 1.12)]
def flags(c, T, last=9.):
    for i, (x, y, sd, tx, s) in enumerate(SPOT): u = 1. if T > last else s01(T, FL_[i] - .10, .12); T > FL_[i] - .10 and flag(c, x, y, u, tx, s, int(sd) + 3, T * 2.2 + i + 6 * bump(T, FL_[i], .6))
def act2(c, T):
    t = T - B0; hx, hy = keys(T, (B0, (1080., 880.)), (B0 + .75, (1080., 1130.)), (FL_[0] - .4, (1080., 1130.)), (FL_[0], (1040., 1090.)), (FL_[2], (1060., 1080.))); m = Man(c, hx, hy + 5 * math.sin(T * 1.9), 345); lens = s01(T, OV - .55, .5) * (1 - s01(T, FL_[0] - .45, .3)); pose = {}
    gl = keys(T, (B0, (1750., 1900.)), (OV - .55, (1750., 1850.)), (OV - .02, (hx + 130., hy - 50.)), (FL_[0] - .45, (hx + 130., hy - 50.)), (FL_[0] - .1, (1800., 1950.))); gx = .9 * math.sin((T - OV) * 2.4) if T > OV else 0.
    pick = None; ph = 0.
    for i, (x, y, sd, tx, s) in enumerate(SPOT):
        a = FL_[i]
        if a - .42 < T < a + .22: w_ = s01(T, a - .42, .34) if T < a else 1 - s01(T, a + .02, .2); pick = (lerp(420., x, w_), lerp(1700., y - 330 * s - 30 - 240 * (1 - s01(T, a - .10, .12)), w_), i, T < a - .10)
    hw = np.array((gl[0] + 150., gl[1] + 420.)); pose |= m.hold(hw[0], hw[1], (-.25, 0, 1.), 1)
    if pick: x, y = pick[:2]; RR = P.grip((.35, 0, -1), (0, -.2 + 1.2, 0)); pose |= dict(hr=m.at(x, y, -1.9) - RR @ (V3(.417, .27, .70) * 1.1), hr_R=RR, curl_r=P.PINCH['curl'], thumb_r=P.PINCH['thumb'])
    else: pose |= dict(hr=m.at(430., 1790., -1.5) - V3(0, 0, .2), hr_R=P.grip((.3, -.2, -1), (0, 1., 0)), curl_r=((.5, .9, .6),) * 4)
    talk = .55 * abs(math.sin(T * 9.5)) * (T > FL_[0] - .1); bl = blink(T, B0 + .5, FL_[0] - .3, FL_[1] + .3)
    m.pose(gaze=(gx if T < FL_[0] - .4 else (-.5, .5, -.1)[2 if T > FL_[2] - .4 else 1 if T > FL_[1] - .4 else 0], .95), mouth=talk, jaw=talk * .6, smile=.45, must=.4, lid=(.18 + .8 * max(bl, .75 * lens), .05 + .8 * bl), brow=(.1 - .3 * lens, .5 + .4 * lens), head=(0, .16, .05 * math.sin(T * 1.2)), **pose)
    m.draw(only=lambda n: not hands('l', 'r')(n)); PIE.dish(c); PIE.rest(c, HAVE2); flags(c, T, B1 + 1)
    if pick and pick[3]: x, y, i, _ = pick; flag(c, x, y + 330 * SPOT[i][4] + 30, 1., SPOT[i][3], SPOT[i][4], i + 3, T * 9)
    # the magnifying glass and the one eye that sees everything
    r = 235.; a = np.linspace(0, 2 * pi, 44); q = np.stack([gl[0] + r * np.cos(a), gl[1] + r * np.sin(a)], 1); d = hw - np.array(gl); d /= np.hypot(*d); hd = [np.array(gl) + d * r, np.array(gl) + d * (r + 420)]
    op_ = ease((lens - .45) / .4); c.fill(q, SL.SKIN, op_) if op_ > .02 else None
    if op_ > .05:
        e = np.stack([gl[0] + 168 * np.cos(a), gl[1] + 178 * op_ * np.sin(a)], 1); c.fill(e, (250, 252, 252)); c.pen(e, SL.INK, 14, seed=3); px, py = gl[0] + 62 * gx, gl[1] + 74 * op_; c.fill(np.stack([px + 82 * np.cos(a), py + 88 * op_ * np.sin(a)], 1), CARD); c.fill(np.stack([px - 26 + 20 * np.cos(a), py - 34 * op_ + 20 * op_ * np.sin(a)], 1), (246, 250, 250))
    c.pen(hd, CARD, 62, seed=5, wob=.1); c.pen(q, CARD, 40, seed=6, wob=.2); c.pen(q, WH, 20, seed=6, wob=.3); n = np.array((-d[1], d[0])) * 24; c.outline(np.array([hd[0] - n, hd[0] + n, hd[1] + n, hd[1] - n]), WH, 12, seed=7)
    m.draw(only=hands('l', 'r'), key='h')
# ================================================================ 3  he picks the money out of the filling; the candle
PK1, PK2, FOC, FUN = at('money', after=C0), at('things', after=C0), at('focusing'), at('fun'); BLOW = at('company.', after=FUN) + .12
def act3(c, T):
    hx, hy = keys(T, (C0, (1130., 800.)), (PK1, (980., 900.)), (PK1 + .5, (1080., 800.)), (PK2, (980., 900.)), (FOC + .5, (1080., 810.)), (at('You might') + .3, (1130., 760.)), (BLOW - .1, (1190., 800.)), (BLOW + .1, (1110., 860.)), (BLOW + .7, (1130., 790.))); hy += 50.; m = Man(c, hx, hy + 5 * math.sin(T * 1.9), 320); PIECE = lambda f: PIE.prj(PIE.pol(PIE.R * f, PIE.ang(LS), -105.)[None])[0]; p1, p2 = PIECE(.74), PIECE(.62)
    eye = m.px(P.headframe({**P.P0, 'head': (0, .08, 0)})[1] + P.headframe({**P.P0, 'head': (0, .08, 0)})[0] @ V3(.345, -1., .11)) - (36., 60.); pk = np.array((hx + 300., hy + 830.)); tip = keys(T, (C0, (760., 1800.)), (PK1 - .35, tuple(p1 + (60, -260))), (PK1, tuple(p1)), (PK1 + .12, tuple(p1)), (PK1 + .55, tuple(eye + (40, 90))), (PK1 + 1.0, tuple(eye + (40, 90))), (PK1 + 1.35, tuple(pk)), (PK1 + 1.6, tuple(pk + (0, 20))), (PK2 - .3, tuple(p2 + (60, -260))), (PK2, tuple(p2)), (PK2 + .1, tuple(p2)), (FOC + .35, tuple(eye + (30, 70))), (end('money.', after=FOC) + .1, tuple(eye + (30, 70))), (at('You might') + .35, tuple(pk)), (FUN, (1700., 1700.)))
    ud = keys(T, (C0, (-.45, 1.)), (PK1, (-.45, 1.)), (PK1 + .5, (-1., -.15)), (PK1 + 1.0, (-1., -.15)), (PK1 + 1.4, (-.9, .5)), (PK2 - .3, (-.45, 1.)), (PK2, (-.45, 1.)), (FOC + .35, (-1., -.15)), (end('money.', after=FOC), (-1., -.15)), (at('You might') + .35, (-.9, .5)), (FUN, (-.3, .95))); ud = np.array(ud) / np.hypot(*ud); L = 860.; hd = np.array(tip) - ud * L * .84
    has = (PK1 < T < PK1 + 1.45) or (PK2 < T < at('You might') + .33); foc_ = s01(T, FOC, .5) * (1 - s01(T, end('money.', after=FOC) + .05, .2)); cd = spring(cl((T - FUN + .12) / .8), .55, 11.) if T > FUN - .12 else 0.; puff = s01(T, BLOW - .55, .45) * (1 - s01(T, BLOW + .02, .22)); bl_ = bump(T, BLOW, .5); shr = bump(T, at('Who knows') - .02, .9) ** .6 if T > at('Who knows') - .02 else 0.; seen = T > FUN - .05
    to = np.array(tip) - (hx, hy); gz = (float(np.clip(to[0] / 500, -1, 1)), float(np.clip(to[1] / 600, -1, 1))) if not seen else (-.35 * (1 - shr), .85 * (1 - shr)); bl = blink(T, C0 + .4, PK1 + 1.2, FUN + .18); pose = m.hold(hd[0], hd[1], (ud[0], 0, -ud[1]), 1)
    if shr > .01: pose |= dict(hr=m.at(lerp(480., 300., shr), lerp(2050., 1270., shr), -1.5), hr_R=P.grip((-.75, 0, .55), (0, -1., .4)), curl_r=((.15, .25, .2),) * 4, thumb_r=(1.1, .2), spread=.25)
    else: pose |= dict(hr=m.at(480., 2050., -1.5))
    m.pose(gaze=gz, eye=1. + .25 * foc_, mouth=max(.25 * foc_, .32 * bl_), mw=.42 - .25 * max(puff, bl_), jaw=.15 * bl_, fat=1.15 * puff, smile=.6 * (1 - puff) - .5 * shr, must=.35 + .3 * puff, lid=(.22 + .78 * bl - .2 * foc_, .08 + .8 * bl), brow=(.3 + .4 * shr + .3 * seen, .6 + .4 * max(foc_, shr)), shrug=shr, head=(0, .08 + .12 * bl_, -.10 * shr), **pose)
    fr_ = hands('l', 'r') if shr > .01 else hands('l'); m.draw(only=lambda n: not fr_(n)); PIE.dish(c); PIE.rest(c, HAVE2)
    if T < FUN - .1: flags(c, T, 0)
    else: candle(c, 960., 2170., cd, fl=(1 - s01(T, BLOW + .12, .10)) * cl((T - FUN - .12) / .15), lean=-1.3 * bl_, T=T, smoke=T - BLOW - .16)
    if bl_ > .02 and T < BLOW + .4:
        for j in range(3): x0, y0 = hx - 60, hy + 330; u = np.linspace(.15, .9, 12); z = s01(T, BLOW, .25); c.pen(np.stack([x0 + (960 - x0) * u + (j - 1) * 50 * u, y0 + (1790 - y0) * u + 12 * np.sin(u * 8 + j)], 1), mix(PAPER, WH, .6), 9, z, seed=j, p0=max(0, z - .5))
    for f, a in ((.74, PK1), (.62, PK2)):                                     # the holes he leaves
        if T > a + .05: x, y = PIECE(f); q = np.linspace(0, 6.3, 16); c.fill(np.stack([x + 34 * np.cos(q), y + 34 * np.sin(q)], 1), PAPER)
    tool(c, 'fork', tip[0], tip[1], ud, L=L, w=140.); has and coin(c, *(np.array(tip) + ud * 6), r=66 + 34 * foc_); m.draw(only=fr_, key='h')
# ================================================================ 4  whole again; the bank
BACK = [at("don't", after=D0) - .02, at('have to dilute') + .10, at('yourself,', after=D0)]; ORD = [7, 0, LS]; BK = at('bank', after=D0); GIVE = at('money', after=BK); WANT = at('whatever'); INT = at("they'll charge") + .06; BCK = at('back', after=INT); EVM = at('every')
def bankman(c, T, hx, hy, hw=258., hat_on=0., hand=None, low=None, bow=0., plate=0., **kw):
    """a polite man behind the pie. hat_on 0 = in his hand (left of the picture), 1 = on his head"""
    m = Man(c, hx, hy, hw, rig=P.banker); k = m.k; q0 = {**P.P0, 'head': (0, .25 * bow, 0), 'lean': (0, .22 * bow, 0)}; HR, mid = P.headframe(q0); on = mid + HR @ V3(0, 0, .70); off = m.at(hx - 2.05 * hw, hy + 2.05 * hw, -1.7); u = ease(hat_on); hp = off * (1 - u) + on * u + V3(-1.2, -.6, .2) * math.sin(pi * u); Hw = P.rx((-2.75 * plate - .02 * (1 - plate)) * (1 - u) - .05) @ P.ry((.12 * plate - .16 * (1 - plate)) * (1 - u))
    if low is not None: hp = off
    pose = dict(q0, hat=tuple(HR.T @ (hp - on)), hatM=Hw, hr=hp + V3(-1.30 + .1 * u, -.10, -.55 * u + .35 * (1 - u)) - V3(0, 0, .55), hr_R=P.grip((.45, -.1, 1), (.6, .5, -.2)), curl_r=((.7, 1., .6),) * 4, thumb_r=(.7, .5), smile=.75, must=.25, brow=(.5, .5), browz=(.45, .45), lid=(.12, .12), gaze=(.3, .7)); pose.update(kw)
    if hand is not None: RR = P.grip((-.2, -.2, -1), (0, 1., 0)); pose.update(hl=m.at(hand[0], hand[1], -1.9) - RR @ V3(-.417, .27, .70), hl_R=RR, curl_l=P.PINCH['curl'], thumb_l=P.PINCH['thumb'])
    m.pose(**pose); return m
def crumb(c, x, y, s=1.): a = np.linspace(0, 6.283, 9); r = np.array([26, 20, 27, 19, 25, 22, 28, 20, 26]) * s; q = np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1); c.fill(q, PIE.crust); c.pen(q, CARD, 7, seed=2, wob=.2)
def bundle(c, x, y, a=0., s=1.):
    """money, tied"""
    ca, sa = math.cos(a), math.sin(a); Q = lambda P_: np.array([(x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s) for u, v in P_]); q = Q([(-190, -60), (190, -60), (190, 60), (-190, 60)])
    for j in (2, 1, 0): z = q + np.array((0, 26 * j)) * s; c.fill(z); c.outline(z, GRN, 12, seed=j)
    c.words('$', Q([(-60, -52), (60, -52), (60, 52), (-60, 52)]), 1., GRN, fit=True)
    for u in (-120, 120): c.pen(Q([(u, -60), (u, 60)]), GRN, 10, seed=5)
DROP, CATCH, LOSE = at('do', after=GIVE) + .04, WANT + .42, INT + .02; CX = 1330.; CRUM = lambda: PIE.prj(PIE.pol(PIE.R + PIE.w * .62, math.acos((CX - PIE.cx) / PIE.R), 10.)[None])[0]
def visit(c, T, a, z, first=False, d=1.):
    """he comes, takes one crumb, puts it in his hat, lifts the hat, goes: from second a to second z"""
    u = (T - a) / (z - a)
    if not 0 <= u <= 1: return None
    x = keys(u, (0, 60. if not first else 980.), (.22, 980.), (.76, 980.), (1., -260.)); bob = 14 * abs(math.sin(u * 40)) * (u < .20 or u > .80); cx, cy = CRUM(); hh = keys(u, (0, (x + 330, 1650.)), (.18, (x + 330, 1650.)), (.36, (cx, cy - 6)), (.42, (cx, cy - 6)), (.56, (x - 470., 1330.)), (.62, (x - 470., 1400.)), (.72, (x + 330, 1650.)))
    if u > .72: hh = (x + 330, 1650. - bob)
    m = bankman(c, T, x, 1000. - bob, hat_on=s01(u, .64, .12), bow=bump(u, .30, .20) * .7, hand=hh, plate=1. if not first else s01(u, .16, .14), gaze=(.6, .8) if u < .46 else (-.6, .8) if u < .64 else (.1, .5), lid=(.12 + .8 * bump(u, .66, .1),) * 2); return m, (hh if .40 < u < .60 else None)
_HP = {}
def palm(T):
    """canvas point on the finger tips of his raised hand (left in the picture)"""
    if 'h' not in _HP: _HP['h'] = np.concatenate([np.load(f'{M.LF}/hands_{i}.npz')['p'] for i in range(4)])
    P_ = []
    for d in (-2, -1, 0, 1, 2):
        q = _HP['h'][M.SRCF(T + d / F)][:, [6, 8, 10, 12, 14]].mean(1); q = q[np.isfinite(q[:, 0])]
        if len(q): P_.append(q[q[:, 0].argmin()])
    v = M.VIEW(T); q = np.mean(P_, 0) if P_ else np.array((880., 1480.)); return np.array((v[0, 0] * q[0] + v[0, 2], v[1, 1] * q[1] + v[1, 2]))
def act4(c, T):
    # his room comes back
    have = [0 if i in ORD else 1 for i in range(8)]; air = []
    for i, a in zip(ORD, BACK):
        am = PIE.ang(i) + PIE.da / 2; x, y = rest_xy(i, .5); o = np.array((math.cos(am), -math.sin(am)))
        if T >= a: have[i] = 1
        elif T > a - .55: dz = 1.; q = (x + o[0] * 700, y + o[1] * 700 - 260); air.append((i, fly(T, i, (a - .55, *q, 420., .5 if i != LS else -.5, .4, 0, 1.0), (a - .14, x + o[0] * 60, y + o[1] * 60 - 60, 110., 0, .06, 0, 1.), (a, x, y, 0, 0, 0, 0, 1.), r=.5)))
    vis = None; give = T < INT - .12
    if give:
        x = keys(T, (D0 - .25, -200.), (D0 + .55, 965.), (BK - .2, 965.), (BK + .4, 975.)); bob = 14 * abs(math.sin((T - D0) * 11)) * (T < D0 + .5); y = 1000. - bob
        dn = s01(T, GIVE - .35, .45); got = T > BK - .1; bx, by = lerp(x + 330, 640., dn), lerp(1560., 2150., dn); let = T > DROP; hh = (bx + 120, by - 70) if not let and got else (lerp(x + 330, bx + 120, s01(T, BK - .5, .4)), lerp(1650., by - 70, s01(T, BK - .5, .4))) if not got else tuple(keys(T, (DROP, (bx + 120, by - 70)), (DROP + .5, (x + 330, 1600.))))
        vis = bankman(c, T, x, y, hand=hh, bow=.8 * bump(T, GIVE - .4, 1.1), gaze=(.9 if T < BACK[1] else 1. if T < BACK[1] + .25 else .2, .75 if T < BACK[1] + .1 else 1.) if T < BK - .3 else (.5, .9) if T < WANT + .1 else (-.9, -.35), lid=(.12 + .5 * (T > WANT + .15),) * 2, brow=(.9, .9) if T > WANT + .1 else (.5, .5)), None
    elif not give:
        for a, z in ((INT - .12, BCK - .02), (BCK, D1 + .02)): vis = vis or visit(c, T, a, z, first=a == INT - .12)
    vis and vis[0].draw(only=lambda n: not hands('l')(n)); PIE.dish(c); PIE.rest(c, have); steam(c, T, .9 * s01(T, BACK[2] + .1, .6), x=(1500, 1770), y=1850.)
    for i, g in air: PIE.piece(c, i, g)
    if vis and give and BK - .1 < T <= DROP: bundle(c, bx, by, .06 * math.sin(T * 5) * (1 - dn), 1.05)
    elif DROP < T < LOSE + .5:
        h = palm(min(T, LOSE)) if T > DROP + .3 else palm(CATCH); z = cl((T - DROP) / (CATCH - DROP)); q = np.array((lerp(bx, h[0] + 40, z), lerp(by, h[1] - 150, z ** 2))) if T < CATCH else h + (40, -150 + 1500 * max(0, T - LOSE) ** 1.6 * 2); bundle(c, max(200., q[0]), q[1], lerp(0, -.14, z), 1.05)
    if T > WANT: candle(c, 1640., 2400., spring(cl((T - WANT) / .8), .6, 10.), fl=cl((T - WANT - .3) / .2), T=T)
    if vis: vis[0].draw(only=hands('l'), key='h'); vis[1] is not None and crumb(c, vis[1][0], vis[1][1] + 36, 2.1)
# ================================================================ 5  the napkin, and pied
TK, NAP, DICT, EAT, GOV, PIED = at('piece', after=E0), end('pie', after=E0) + .06, at('dictate'), at('eaten,'), at('governed'), at('pied.'); PEEL = at('going', after=PIED) - .05
def act5(c, T):
    beat = lambda f: math.sin(T * f); hx, hy = keys(T, (E0, (1080., 680.)), (E0 + .5, (1000., 790.)), (DICT, (960., 780.)), (GOV, (920., 760.)), (PIED - .1, (900., 780.)), (PIED + .05, (890., 750.)), (PIED + .4, (890., 790.))); hy += 60.; m = Man(c, hx, hy + 5 * beat(2.), 320); nap = s01(T, NAP + .10, .42); sw = 1.1 * math.exp(-max(0, T - NAP - .5) * 3.2) * math.cos((T - NAP - .5) * 9) if T > NAP + .4 else 1.
    con = cl((T - DICT + .2) / .3) * (T < PIED - .5); wild = s01(T, GOV - .3, .5); have = [1] * 8; g0 = None; L = 780.; x, y = rest_xy(0, .4)
    face = np.array((hx, hy + 40.)); th0 = PIED - .46                          # the slice leaves the fork
    if T > TK - .05 and T < PEEL + .55:
        have[0] = 0; cx_, cy_ = 1560 + (120 + 90 * wild) * beat(5.2 + 0 * wild) * con, 1060 + (110 + 100 * wild) * math.sin(T * 10.4 + .6) * con
        up_ = lambda q: fly(T, 0, (TK - .05, x, y, 0, 0, 0, 0, 1.), (TK + .20, x + 60, y - 110, 100, 0, -.06, 0, 1.), (TK + .75, cx_, cy_, 200, -.15 + .16 * beat(5.2) * con, -.12, 0, .74), r=.4)
        if T < th0: g0 = up_(0)
        elif T < PIED: v = (T - th0) / (PIED - th0); s = np.array((1560., 1000.)); xx = lerp(s[0], face[0] + 0, v); yy = lerp(s[1], face[1], v) - 1500 * v * (1 - v) + 0; g0 = pose_of(0, xx, yy, 260 * (1 - v) + 60, lerp(-.15, -pi / 4 - pi / 2 + .2, v), lerp(-.1, pi * .86, ease(v)), 0, lerp(.74, 1.12, v), .55)
        elif T < PEEL: sl = 90 * into((T - PIED - .3) / 1.2, 2) if T > PIED + .3 else 0.; g0 = pose_of(0, face[0], face[1] + sl, 60, -pi / 4 - pi / 2 + .2 + .03 * math.sin((T - PIED) * 30) * math.exp(-(T - PIED) * 8), pi * .86, 0, 1.12, .55)
        else: g0 = fly(T, 0, (PEEL, face[0], face[1] + 60, 60, -pi / 4 - pi / 2 + .2, pi * .86, 0, 1.12), (PEEL + .30, 1300., 1650., 200, -.4, 1.2, 0, .95), (PEEL + .55, *rest_xy(0, .55), 0, 0, 0, 0, 1.), r=.55)
    # hands: the fork on the right, the left one ties the napkin, lifts one finger, conducts
    if g0 is not None and T < th0: b = PIE.tip_at(0, g0, .80, -80.); a = PIE.tip_at(0, g0, 1.18, -80.); uf = (b - a) / np.hypot(*(b - a)); tf = b
    elif T < TK: rz = PIE.prj(PIE.pol(PIE.R * .80, PIE.ang(0) + PIE.da / 2, -80.)[None])[0]; z = s01(T, E0 + .05, TK - E0 - .15); tf = np.array((1900., 1250.)) * (1 - z) + rz * z; uf = np.array((-.707, .707))
    else: z = out((T - th0) / .25, 2); q = s01(T, PIED + .15, .6); tf = np.array((lerp(lerp(1520., 1420., z), 1560., q), lerp(lerp(1010., 640., z), 1200., q))); uf = np.array((-1., lerp(lerp(.15, -.9, z), -.2, q))); uf /= np.hypot(*uf)
    hd = tf - uf * L * .84; pose = m.hold(hd[0], hd[1], (uf[0], 0, -uf[1]), 1); fg = s01(T, NAP + .55, .35) * (1 - s01(T, th0 - .1, .3)); lx, ly = keys(T, (E0, (430., 1640.)), (NAP - .1, (560., 1500.)), (NAP + .12, (1220., 1330.)), (NAP + .50, (560., 1300.)), (NAP + .85, (300., 980.)))
    if T > NAP + .5: sw2 = con * 34; lx += sw2 * beat(5.2); ly += sw2 * math.sin(T * 10.4)
    if T > PIED - .1: z = s01(T, PIED - .02, .25); lx, ly = lerp(lx, 250., z), lerp(ly, 1180., z)
    pose |= dict(hr=m.at(lx, ly + 150, -1.5), hr_R=P.grip((.12, 0, 1), (0, -1. if T > NAP + .5 else 1., 0)), thumb_r=(.4, .9) if fg > .5 else (.8, .3), curl_r=tuple(tuple(a * (1 - fg) + b * fg for a, b in zip((.4, .6, .4) if T < PIED else (.05, .15, .1), q)) for q in ((.05, .06, .05), (1.4, 1.5, .8), (1.45, 1.5, .8), (1.45, 1.5, .8))), spread=.25 if T > PIED else .1)
    talk = con * (.25 + .5 * abs(math.sin(T * 8.3))); hit = T >= PIED; up = th0 - .05 < T < PIED; tie = bump(T, NAP, .9)
    m.pose(napkin=nap, nwave=sw if nap > 0 else 0, gaze=(0, -1.) if up else (.8, .5) if T < NAP + .3 else (-.1 + .5 * beat(2.6), .25), mouth=max(talk, .8 * up), jaw=max(talk * .7, .6 * up), smile=.5 - .9 * up, must=.45, fat=0, lid=(.05,) * 2 if up else (.30 + .7 * blink(T, NAP + .4, DICT + .9), .15 + .8 * blink(T, NAP + .4, DICT + .9)), brow=(1., 1.) if up else (.3 + .3 * con, .8), head=(.12 * beat(2.6) * con, -.14 * up + .05 + .08 * tie, .10 * beat(5.2) * con * (.5 + wild)), **pose)
    m.draw(only=lambda n: not hands('l', 'r')(n)); PIE.dish(c); PIE.rest(c, have)
    # how it should be eaten: his portions, in red
    for j, i in enumerate((1, 2, 3, 7)):
        p = s01(T, EAT - .25 + .12 * j, .30) * (1 - s01(T, PIED + .1, .3)); a = PIE.ang(i) + PIE.da * .5
        for k in range(6): p > (k + .5) / 6 and c.pen(PIE.prj(np.array([PIE.pol(PIE.R * (.97 - .11 * k), a), PIE.pol(PIE.R * (.91 - .11 * k), a)])), RED, 16, seed=k, wob=.3)
    if hit: stuck(c, m, T - PIED); splat(c, face[0], face[1], T - PIED)
    T < TK + 9 and tool(c, 'fork', tf[0], tf[1], uf, L=L, w=150.); g0 is not None and PIE.piece(c, 0, g0)
    m.draw(only=hands('l', 'r'), key='h')
# ================================================================ 6  the bank again, and the knife comes back
OWN = at('your', after=F0_) + .28
def act6(c, T):
    z0 = OWN; vis = visit(c, T, F0_ - .35, z0 + .1); kn = seg(T, z0 - .10, .55)
    m = None
    if kn > 0:
        m = Man(c, 760., lerp(2500., 850., out(kn, 3)), 300); hk = (330., lerp(2600., 1000., out(kn, 3))); hf = (1850., lerp(2700., 1010., out(kn, 3))); m.pose(gaze=(.5, .9), mouth=.1, smile=.8, must=.5, lid=(.2, .1), brow=(.4, .8), **(m.hold(*hk, (.18, 0, -1.), -1) | m.hold(*hf, (-.55, 0, -1), 1))); m.draw(only=lambda n: not hands('l', 'r')(n))
    vis and vis[0].draw(only=lambda n: not hands('l')(n)); PIE.dish(c); PIE.rest(c, [1] * 8)
    if vis: vis[0].draw(only=hands('l'), key='h'); vis[1] is not None and crumb(c, vis[1][0], vis[1][1] + 36, 2.1)
    if m and kn > .3: u = np.array((.18, 1.)) / math.hypot(.18, 1.); t = np.array(hk) + u * 740; tool(c, 'knife', t[0], t[1], u, L=900., w=130.); v = np.array((-.48, .88)); t = np.array(hf) + v * 670; tool(c, 'fork', t[0], t[1], v, L=800., w=150.); m.draw(only=hands('l', 'r'), key='h2')
ACTS = [act1, act2, act3, act4, act5, act6]
@shot(-1., END + 1., dim=0)
def pie(c, t):
    for (a, b), f in zip(VIEWS, ACTS):
        if a - 1e-4 <= round(c.T * F) / F + 1e-6 < b - 1e-4: f(c, c.T)
