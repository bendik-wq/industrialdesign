"""They ghosted me for 3 months. One line runs from his hand, over a squeaky wheel, to an owner's shop. Calls, texts and emails sit on it as real weight. It hangs dead for three months; then the owner picks up and it snaps taut.
Physics: ../lab/physics.py, baked by ../longform/sims/physics_ghosted.py (python3 physics_ghosted.py [name])."""
import vert as V, motion as M, flow
from motion import *; from motion import _c, _r
from vert import at, end, cam                                              # (motion has an at() of its own)
import physics as P; from physics import A, take, rope_ink, wheel_ink
PRE = .8                                                                   # every bake runs this long before its shot starts, so the line hangs still
G = (110, 116, 116)                                                        # a thing that has gone quiet
WC, WR = A((-3.75, .6, 5.35)), .95                                         # the wheel
SHOP = A((4.05, .6, 4.55)); TIE = A((3.0, .6, 5.95))                        # the owner's place, and where the line is tied to it
HANDP = A((-3.6, .6, -6.5))                                                # his end, down behind his shoulder
# ---------------------------------------------------------------- times, all from his words
W_ = lambda phrase, after=0., nth=0: at(phrase, nth, after)
def CUT(phrase, after=0.): """start of the clip in which he says this: the only places where the picture may jump"""; t = W_(phrase, after); return max(n0 / F for n0, *_ in V.R['seg'] if n0 / F <= t + .1)
t10, tThree, tAway = W_('10'), W_('three owners'), W_('told me')
TUG = [W_("It's") + .06, W_('working') + .1, W_('getting') + .12]          # he pulls on the line: nothing
A2, CUTQ = CUT('Yeah'), CUT('Okay')
FALL = [0., 0., 2.7, 3.2, 3.75] + [t10 + d for d in (-.86, -.66, -.46, -.26, -.06)]   # ten calls come down and sit on the line like birds (the first three during the question)
BONK = (W_('so', 9.4), W_('yeah', 9.4), W_('fucked'))                       # the three that were thrown out come down on his head: so / yeah / f*cked
CUT1 = W_('the acquisitions') - .03
S3, S3b, S4, S5, S5b = CUT('you literally'), CUT("You've got"), CUT('Make the calls', 19.5), CUT('It takes'), CUT('The deals')
wCalls, wMails, wText = W_('calls', S4), W_('emails', S4), W_('text', S4); wMuch, wCan = W_('as much', S4), W_('can', S4); wMore = [W_('more', S4, i) for i in range(3)]
S6, S6b, S8, S9b, S10 = CUT('It was'), CUT('I might'), CUT('you are so'), CUT('I just need to see'), CUT('So the squeaky')
LET, SNAP, S7 = W_('ghosted') + .10, W_('well', S6) + .02, W_("you've", S6) - .06; MOONS = [LET + .30 + .62 * i for i in range(3)]; HARD = (W_('resilient', S8) + .10, W_('persistent', S8) + .10); OFF = W_('off', S8) - .02; S9 = W_('I don', S8) if False else W_("don't", S8) - .10
POST = [W_('emails', S8) - .34, W_('emails', S8) + .10, W_('keep', S8) - .16] + [lerp(W_('keep', S8), W_('through', S8) - .26, (i / 10) ** .85) for i in range(1, 11)]; SLOT = (.35, 5.55, 1.2); DOOR_Z = 2.3; DROP = W_('gets', S10) - .28
OWN, OWN_S, OWN_HR = A((.2, .6, 2.2)), 1.5, .5; OWN_R = OWN_HR * OWN_S; OWN_HEAD = OWN + (0, 0, (2.02 + OWN_HR + .04) * OWN_S); SHIVER = W_('all of a', S6) + .1
# ---------------------------------------------------------------- hard cuts: dark set <-> daylight on the frame of the cut, ink with it
WIDES = [(-9., CUTQ), (A2, CUT1), (S3, S3b), (S4, S5b), (S6, S6b), (S8, S9b), (S10, 999.)]
M.lit = lambda T: 1. if any(a - .012 <= T < b - .012 for a, b in WIDES) else 0.
def scene(a, b, **k):
    """a shot that starts and ends on a cut: full from its first frame, gone on its last. the function gets seconds since a"""
    def d(f):
        def g(c, t):
            if a - .012 <= c.T < b - .012: f(c, max(0., c.T - a))
        g.__name__ = f.__name__; g = flow.shutter(k['fine'])(g) if k.get('fine') else g; g.__name__ = f.__name__; g.__module__ = f.__module__; M.SHOTS.append(dict(t0=a - .4, t1=b, fn=g, blur=False, dim=1., name=f.__name__, mod=f.__module__)); return f
    return d
# ---------------------------------------------------------------- props
def shop(c, pos=SHOP, s=1., col=WH, lit=0., w=14, p=1., tip=0., peek=0., look=(-.6, .2), ground=True, dy=0.):
    """the owner's place: awning, door, window. lit 0..1 = the light goes on inside. tip = it is dragged over its near corner (radians). peek 0..1 = the owner's head comes up in the window"""
    O = A(pos) + (-1.0 * s, 0, 0); ca, sa = math.cos(tip), math.sin(tip); q = lambda x, z: O + A((ca * (x + 1.) - sa * z, dy, sa * (x + 1.) + ca * z)) * s * (1, 1 / s, 1); W_ = 1.0; body = [q(-W_, 0), q(-W_, 1.5), q(W_, 1.5), q(W_, 0)]
    if ground: c.path([A(pos) + (x * s, 0, 0) for x in (-1.35, 1.5)], col, w, p, seed=21)
    c.fill(c.px(body)); c.path(body + body[:1] if tip else body, col, w, p, seed=22)
    win = [q(-.78, .5), q(-.78, 1.24), q(.14, 1.24), q(.14, .5), q(-.78, .5)]; dr = [q(.36, 0), q(.36, 1.2), q(.82, 1.2), q(.82, 0)]
    if lit > 0: c.fill(c.px(win[:4]), mix(CARD, GRN, .5 * lit)); c.fill(c.px(dr), mix(CARD, GRN, .5 * lit))
    if peek > .02:
        h = lambda x, z: q(-.32 + x, .5 + z); r = .235; cz = -.27 + .62 * peek; th = np.linspace(0, 2 * math.pi, 26); P_ = [(r * math.cos(a), cz + r * 1.05 * math.sin(a)) for a in th]; P_ = [(x, max(z, .0)) for x, z in P_]
        if cz + r > .03:
            c.path([h(*z) for z in P_], col, w * .72, seed=27)
            for x in (-.07, .1):
                e = cz + .03 + look[1] * .07
                if e > .05: z_ = c.px([h(x + look[0] * .06, e)]); c.pen([z_[0], z_[0] + (1, 1)], col, w * 1.25, seed=28)
    c.path(win, mix(col, GRN, lit), w * .75, p, seed=23); c.path(dr, mix(col, GRN, lit), w * .75, p, seed=24)
    aw = [q(-W_ - .22, 1.5), q(-W_ + .02, 2.1), q(W_ - .02, 2.1), q(W_ + .22, 1.5)]; n = 5; sc = [q(-W_ - .22 + (2 * W_ + .44) * (i + u) / n, 1.5 - .2 * math.sin(math.pi * u)) for i in range(n) for u in np.linspace(0, 1, 6)[:-1]] + [aw[3]]; c.fill(c.px(aw + sc[::-1])); c.path(aw[:], col, w, p, seed=25); c.path(sc, col, w * .85, p, seed=26)
    for i in range(1, n): c.path([q(-W_ + .02 + (2 * W_ - .04) * i / n, 2.1), q(-W_ - .22 + (2 * W_ + .44) * i / n, 1.5)], col, w * .6, p, seed=26 + i)
bell_ = lambda x: 16 * cl(x) ** 2 * (1 - cl(x)) ** 2
def tie(tip, pos=SHOP): """where the line is fixed on the wall of a shop that has been tipped"""; O = A(pos) + (-1., 0, 0); return O + A((-math.sin(tip) * 1.4 - .03, 0, math.cos(tip) * 1.4))
def flock(c, pz, kind, size=1., col=WH, w=12, order=None):
    """many things at once; whatever passes behind the caption goes quiet while it is there"""
    z = (H / 2 - V.capy(c.T)) / 200; d = np.abs(pz[:, 2] - z) * (np.abs(pz[:, 0]) < 3.9) + 9 * (np.abs(pz[:, 0]) >= 3.9); m = np.clip((1.25 - d) / .5, 0, 1) * .74; col = col if isinstance(col, list) else [col] * len(pz); P.flock(c, pz, kind, size, [mix(a, CARD, b) if b > .01 else a for a, b in zip(col, m)], w, order=order)
def squeak(c, a, pos=WC):
    """the wheel complains: two short red arcs on each side, as strong as it is being forced (a 0..1)"""
    for s_ in (-1, 1): [c.path([pos + (s_ * r_ * math.cos(b), 0, r_ * math.sin(b)) for b in np.linspace(.35, 1.0, 8)], RED, 12 * a, seed=70 + i) for i, r_ in enumerate((1.22, 1.42))]
def bracket(c, pos=WC, w=13, col=WH, top=8.6):
    c.path([A(pos) + (0, .05, 0), A(pos) + (0, .05, top - pos[2])], col, w, seed=41)
# ---------------------------------------------------------------- 1  "how many calls did you make? ... like 10"   2  "three owners ... told me to go away"
@scene(A2, CUT1)
@scene(-1, CUTQ)
def ten_calls(c, t):
    t = c.T
    k = take('ph_ten'); t += PRE; X = k.at(t); pz = k.pose(t); tu = k.turn(t); t -= PRE; no = ease(seg(t, tAway - .24, .12)); bad = [9, 8, 7]
    bracket(c); wheel_ink(c, WC, WR, tu); sp_ = np.mean([abs(k.turn(t + PRE + d) - k.turn(t + PRE + d - .05)) for d in np.linspace(-.08, .08, 5)]) / .05; t < A2 - .5 and squeak(c, cl(sp_ / 2.2) * .95); col = [WH] * 10
    for j, i in enumerate(bad): e = ease(seg(t, tThree + j * .22, .25)); col[i] = mix(mix(WH, GRN, e), RED, ease(seg(t, tAway - .04 + .08 * j, .1)))
    shop(c, col=mix(WH, RED, no)); rope_ink(c, X[k.rope(0)], WH); flock(c, pz, k.kind, k.size, col, 16)
    n = 2 + sum(t > a + .2 for a in FALL[2:]); b = 1 + .16 * math.exp(-9 * max(0, t - [a + .2 for a in FALL][n - 1])) * (n > 2)
    if t > A2 - .1: c.say(str(n), (0, .5, 3.3), 1.7 * b, 1, e=ease(seg(t, t10 + 1.15, .4)))
# ---------------------------------------------------------------- 3  "you literally just made 10 calls": the ten sit on the first span of a line that never ends
def _road(n=26):
    """poles at even steps along a road that winds up a hill to the owner's shop, laid out by where it should appear in the picture"""
    u = np.linspace(0, 1, 900); y = 8. + 95 * u ** 2.1; sx = np.interp(u, [0, .16, .32, .50, .68, .84, 1], [-4.4, 1.2, 4.0, .6, -2.6, -.6, 1.6]); sx = np.convolve(np.pad(sx, 60, 'edge'), np.hanning(121) / np.hanning(121).sum(), 'valid'); sz = 3.9 + 3.4 * u ** .72; k = (D + y) / D; W3 = np.stack([sx * k, y, sz * k], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W3, axis=0), axis=1))]; v = np.linspace(0, 1, n) * L[-1]; return np.stack([np.interp(v, L, W3[:, i]) for i in range(3)], 1)
POLE = _road(); NP = len(POLE); SPAN = [P.hang(a, b, 1.03, 26) for a, b in zip(POLE, POLE[1:])]
@scene(S3, S3b)
def just_ten(c, t):
    e = ease(seg(t, .30, 1.30)); c.void(.85 * e); m = (POLE[0] + POLE[1]) / 2; d0 = 9.5; c.cam(pos=(m[0] * (1 - e), lerp(m[1] + D - d0, 0, e), (m[2] - 3.3) * (1 - e)))
    for i in range(NP - 1, -1, -1):
        p = POLE[i]; f = cl(1.2 - i / NP * .8); col = mix(CARD, WH, f); g = p - (0, 0, 2.9); dst = p[1] - c.cp[1]
        if i < NP - 1: sw = .06 * math.sin(c.T * 1.5 + i * .9) * np.sin(np.linspace(0, math.pi, 26)); c.path(SPAN[i] + np.c_[sw, 0 * sw, .3 * sw], col, 14, seed=i)
        if i == NP - 1: shop(c, p + (3.0, .1, -2.2), 2.6, WH)
        c.path([g, p + (0, 0, .35)], col, 15, seed=40 + i); c.path([p + (-.5, -.1, 0), p + (.5, .1, 0)], col, 13, seed=70 + i)
        if i == 0: n = 10; u = np.linspace(.12, .88, n); S = SPAN[0]; x = np.stack([np.interp(u, np.linspace(0, 1, 26), S[:, k]) for k in range(3)], 1); x[:, 2] += .06 * .3 * math.sin(c.T * 1.5) * np.sin(u * math.pi) + .44; flock(c, np.c_[x, .05 * np.sin(c.T * 1.5 + np.arange(n))], 'phone', .8, WH, 15)
# ---------------------------------------------------------------- 4  "make the calls, send the emails, do the text ... more, more, more": the weight on the line drags the owner's whole shop over
LANDS = [(wCalls, .035), (wMails, .035), (wText, .03), (wMuch, .03), (lerp(wMuch, wCan, .5), .035), (wCan, .035)] + [(m, k) for m, k in zip(wMore, (.07, .08, .13))]
def tip4(T):
    """how far the shop has been pulled over: a lurch with every load, a swing back, a creak"""
    v = 0.
    for a, k in LANDS: x = T - a - .10; v += k * spring(x, .32, 11.) if x > 0 else 0.
    return v
OVER = wMore[1] + .06
def shop4(T):
    """the shop: dragged over its corner, and at last off its ledge -> (dx, dz, tip)"""
    x = T - OVER; a = tip4(min(T, OVER)); return (0., 0., a) if x <= 0 else (-1.5 * x - 1.2 * x * x, -22. * max(0, x - .06) ** 2, a + 1.2 * x + 3.6 * x * x)
def tie4(T): dx, dz, a = shop4(T); return tie(a) + (dx, 0, dz)
@scene(S4, S5 + .75, fine=3)
def pile_on(c, t):
    k = take('ph_pile'); t += PRE; X = k.at(t); T = c.T; hz = A((0, 0, 7 * into(seg(T, S5 - .12, .45), 2))); bracket(c, WC + hz); wheel_ink(c, WC + hz, WR, k.turn(t)); up = .62 * ease(seg(T, wMuch - .15, .3)) + .38 * ease(seg(T, wMore[0] + .12, .16)) ; ds = shop4(T); age = t - k.t0; pz = k.pose(t); col = [mix(WH, G, .62 * ease((a - 1.) / .8)) for a in age]; back_ = np.nonzero(pz[:, 1] > .9)[0]; flock(c, pz, k.kind, k.size, col, 15, order=back_); shop(c, SHOP + (ds[0], 0, ds[1]), tip=ds[2], peek=up, ground=False, look=(-1., -.2 + .9 * math.sin(T * 3.1) * (T < wMore[0]))); c.path([SHOP + (x, 0, 0) for x in (-1.35, 1.5)], WH, 14, 1 - ease(seg(T, S5, .3)), seed=21); rope_ink(c, X[k.rope(0)] + hz, WH, 17)
    flock(c, pz, k.kind, k.size, col, 15, order=np.nonzero(pz[:, 1] <= .9)[0])     # what has landed goes quiet, the new ones shine
# ---------------------------------------------------------------- 5  "it takes 7 to 17 times for someone to understand something": a head that fills up, one call at a time
HO, HS = A((1.15, .6, 4.75)), 1.2                                          # the head: where, how big
FACE = [(-.62, -2.05), (-.66, -1.55), (-1.12, -1.52), (-1.28, -1.36), (-1.24, -1.12), (-1.36, -.98), (-1.27, -.86), (-1.38, -.72), (-1.28, -.52), (-1.74, -.36), (-1.70, -.22), (-1.40, .30), (-1.44, .62), (-1.38, 1.12)]
SKULL = [(1.02, -2.05), (1.02, -1.3), (1.22, -.8), (1.60, -.2), (1.72, .5), (1.60, 1.12)]
LID = [(-1.38, 1.12), (-1.18, 1.60), (-.72, 2.00), (0., 2.18), (.74, 2.06), (1.30, 1.70), (1.60, 1.12)]
def _sm(Q, n=60): Q = A(Q, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; u = np.linspace(0, L[-1], n); q = np.stack([np.interp(u, L, Q[:, i]) for i in (0, 1)], 1); k = np.hanning(5); k /= k.sum(); q[2:-2] = np.stack([np.convolve(q[:, i], k, 'valid') for i in (0, 1)], 1); return q
FACE_, SKULL_, LID_ = _sm(FACE), _sm(SKULL), _sm(LID)
HITS = np.r_[np.linspace(S5 + .52, W_('7') + .36, 7), np.linspace(W_('7') + .62, W_('17') + .22, 10)]; GETS = W_('understand') + .06
@scene(S5 + .22, S5b)
def sink_in(c, t):
    t = c.T - S5
    k = take('ph_head'); T = c.T; pz = k.pose(t); n = int(sum(T >= h for h in HITS)); full = ease(seg(T, GETS, .25)); jolt = sum(.05 * math.exp(-11 * (T - h)) * math.sin(26 * (T - h)) for h in HITS if 0 < T - h < .6) + .07 * P.ring(T - GETS, 4., 6.); col = mix(WH, GRN, full)
    q = lambda Q: np.c_[HO[0] + Q[:, 0] * HS * (1 - .5 * jolt), np.full(len(Q), .6), HO[2] + (Q[:, 1] + 2.05) * HS * (1 + jolt) - 2.05 * HS]
    lift = (1.05 - .07 * math.sin(T * 2)) * (1 - into(seg(T, GETS - .2, .2), 2)) + .06 * abs(P.ring(T - GETS, 6., 9.)); h = A((1.60, 1.12)); ca, sa = math.cos(-lift), math.sin(-lift); lid = (LID_ - h) @ A([[ca, sa], [-sa, ca]]) + h
    body = q(np.r_[FACE_, SKULL_[::-1]]); T > S5 + .5 and c.fill(c.px(body)); full > 0 and c.glow(HO, 5, GRN, .35 * full)
    flock(c, pz, k.kind, k.size, [mix(mix(WH, G, .6 * ease((t - k.t0[i] - .7) / .6)), GRN, ease(seg(T, GETS + .02 * i, .2))) for i in range(len(pz))], 14)
    dr_ = out(seg(T, S5 + .22, .40)); c.path(q(FACE_), col, 17, dr_, seed=1); c.path(q(SKULL_), col, 17, dr_, seed=2); L_ = q(lid); lift < .4 and c.fill(c.px(q(np.r_[lid])), CARD, 0.); c.path(L_[::-1], col, 17, dr_, seed=3)
    e = q(A([(-1.03, .02)]))[0]; op = ease(seg(T, GETS + .04, .14)); c.fill(c.px([e + (-.34, -.01, -.34), e + (.40, -.01, -.34), e + (.40, -.01, .36), e + (-.34, -.01, .36)])); c.path([e + (.24 * math.cos(a), -.02, .17 * math.sin(a) * (op if a > 0 else 1.)) for a in np.linspace(-math.pi, 0, 12)] + ([e + (.24 * math.cos(a), -.02, .19 * op * math.sin(a)) for a in np.linspace(0, math.pi, 12)] if op > 0 else []), col, 14, dr_, seed=5)
    if op > .3: z = c.px([e + (-.06, -.03, .0)]); c.pen([z[0], z[0] + (1, 1)], col, 34 * op, seed=6)
    a7, a17 = W_('7') - .06, W_('17') - .04; T < a17 and c.say('7', (-3.35, .5, 4.7), 2.1, ease(seg(T, a7, .24)), WH, e=ease(seg(T, a17 - .34, .26))); c.say('17', (-3.35, .5, 4.7), 2.1, ease(seg(T, a17, .34)), mix(WH, GRN, full))
# ---------------------------------------------------------------- 6  "getting ghosted for three months ... and then all of a sudden: well f*ck, man"
def moon(c, p, r, col=WH, tilt=-.5, cut=.55):
    """a crescent: the sickle we all draw"""
    a = np.linspace(.62, 2 * math.pi - .62, 34); x0, z0 = math.cos(.62), math.sin(.62); R2 = math.hypot(x0 - cut * .9, z0); b0 = math.atan2(z0, x0 - cut * .9); b = np.linspace(2 * math.pi - b0, b0, 22); Q = np.r_[np.c_[np.cos(a), np.sin(a)], np.c_[cut * .9 + R2 * np.cos(b), R2 * np.sin(b)]]; Q = np.r_[Q, Q[:1]] @ A([[math.cos(tilt), math.sin(tilt)], [-math.sin(tilt), math.cos(tilt)]]); X = A(p) + np.c_[Q[:, 0] * r, 0 * Q[:, 0], Q[:, 1] * r]; c.fill(c.px(X), mix(CARD, col, .22)); c.path(X, col, 15, seed=9)
SLOW = [(S6, S6), (SNAP + .16, SNAP + .16), (SNAP + .34, SNAP + .28), (SNAP + .86, SNAP + .46), (S7 + .30, SNAP + .95), (S7 + 1.3, SNAP + 1.95)]      # time nearly stops while everything hangs in the air
WIN = SHOP[[0, 2]] + (-.32, .87); ZT = (S7 - .34, S7 + .16)
def zoomed(T): e = ease(seg(T, ZT[0], ZT[1] - ZT[0])); return 10.4 ** e * (1 + .75 * seg(T, ZT[0], ZT[1] - ZT[0]) ** 3), WIN + (A((0, 4.9)) - WIN) * e
@scene(S6, S7 + .17, fine=4)
def ghosted(c, t):
    import fx_layer as X_
    T = c.T; U = X_.pchip(T, SLOW); k = take('ph_ghost'); u = U - S6 + PRE; X = k.at(u); pz = k.pose(u); go = ease(seg(T, SNAP - .02, .16)); dead = ease(seg(T, LET - .1, .4)) * (1 - go)
    for i, m in enumerate(MOONS):                                              # three moons go over: three months
        s = (T - m) / .78
        if 0 < s < 1: s = lerp(s, ease(s), .35); a = math.pi * (1.04 - 1.08 * s); p = A((8.2 * math.cos(a), 6., 1.5 + 8.6 * math.sin(a))); moon(c, p, 1.35); c.glow(p, 9, (170, 160, 140), .5 * math.sin(math.pi * s))
    z_, q_ = zoomed(T); z_ > 1.001 and P.zoom_in(c, WIN, q_, z_); c.orbit(yaw=.16 * math.sin(2 * math.pi * ease(seg(T, SNAP + .1, S7 - SNAP - .1))) , pitch=.05 * bell_(seg(T, SNAP + .1, S7 - SNAP - .1)))
    bracket(c); wheel_ink(c, WC, WR, k.turn(u)); shop(c, col=mix(mix(WH, G, .8 * dead), GRN, go), lit=go * (1 - ease(seg(T, ZT[0] + .04, .30))), peek=ease(seg(T, SNAP + .02, .12)) * (1 - ease(seg(T, ZT[0] - .14, .14))), look=(-1, .3)); go > 0 and c.glow(SHOP + (0, 0, 1), 5, GRN, .45 * go); go > 0 and c.shock(TIE, T - SNAP, .5, GRN)
    rope_ink(c, X[k.rope(0)], mix(mix(WH, G, .35 * dead), GRN, go), 17); age = u - k.t0; flock(c, pz, k.kind, k.size, [mix(mix(WH, G, .62 * ease((a - 1.) / .8) * (1 - go)), WH, go) for a in age], 15)
# ---------------------------------------------------------------- 7  "you've been spam calling me for the past three months": all of it comes down on the owner
import type_ink
@scene(ZT[0] + .01, S6b, fine=4)
def owner_buried(c, t):
    T = c.T; k = take('ph_owner'); u = T - (S7 - .2); pz = k.pose(u); z_, q_ = zoomed(T); z7 = z_ / 10.4 / (1 + .75 * seg(T, ZT[0], ZT[1] - ZT[0]) ** 3); z7 < .999 and P.zoom_in(c, (0, 4.9), q_, z7)
    v = flow.voice(T); hit = sum(P.ring(T - (W_(w_, S6) + .02), 5., 9.) for w_ in ('spam', 'calling', 'me')); age = u - k.t0; col = [mix(WH, G, .30 + .42 * ease((a - .8) / .7)) for a in age]; back_ = np.nonzero(np.arange(len(pz)) % 3 == 0)[0]; fr = np.nonzero(np.arange(len(pz)) % 3)[0]
    c.path([OWN + (x, 0, -.05) for x in (-5.3, 5.1)], WH, 14, seed=30); flock(c, pz, k.kind, k.size, col, 15, order=back_)
    sh = .10 * math.sin(T * 13) * v; hd = type_ink.doll(c, OWN + (0, .05, 0), OWN_S, 1, spine=.04 * math.sin(T * 5), tilt=.05 * hit + .05 * math.sin(T * 7) * v, feet=((-.26, 0), (.24, 0)), hands=((-.62, 2.42), (.92 + .1 * math.sin(T * 9), 1.75 + .5 * v + sh)), look=(.1, .1), brow=-1.2, mouth=None, hair=1, w=17, hr=OWN_HR, elbow=(-1, -1)); h = A(hd['head'])
    m = h + (.12, -.1, -.30); rx, rz = .15 + .05 * v, .03 + .20 * v; O_ = [m + (rx * math.cos(a), 0, rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20)]; c.fill(c.px(O_), CARD); c.path(O_, WH, 14, seed=61)     # he shouts with the real voice
    e = h + (-OWN_R - .10, -.12, -.02); H_ = [e + A((z * 1.15 * .9, 0, -x * 1.25)) @ rot(roll=.12) for x, z in P.CALL[0]]; c.fill(c.px(H_)); c.path(H_, GRN, 15, seed=62); lo = A((-5.6, .5, 2.9)); c.path(P.hang(lo, H_[0], 1.04, 24), GRN, 16, seed=63)     # the line, alive
    flock(c, pz, k.kind, k.size, col, 15, order=fr)
# ---------------------------------------------------------------- 8  "man, you are so resilient, you're so persistent"
PH = [P.fine([(x / .57 + .5, z / 1.05 + .5) for x, z in P.SHAPE['phone'][i]], n) for i, n in ((0, 70), (1, 50), (2, 6))]
@scene(S8, S9 + .30, fine=4)
def resilient(c, t):
    k = take('ph_soft'); u = t + PRE; X = k.at(u); a, nx, nz = (int(v) for v in k.more['soft']); T = c.T; ok = ease(seg(T, HARD[1] + .30, .25)); off = ease(seg(T, OFF, .12)); ringing = ok * (1 - off) * ease(seg(T, W_('I', S8, 0), .2)) * ease(.5 + 1.3 * math.sin((T - HARD[1]) * 7.5)); lc = mix(GRN, G, off); rope_ink(c, X[k.rope(0)], lc, 17); L = X[a:a + nx * nz] + (.05 * ringing * math.sin(T * 60), 0, 0); q = [P.skin(L, nx, nz, z) for z in PH]; c.fill(c.px(q[0]), mix(CARD, GRN, .22 * ok * (1 - off))); ok > 0 and c.glow(L.mean(0), 4, GRN, .35 * ok * (1 - off))
    for i, z in enumerate(q): c.path(z, mix(mix(WH, GRN, ok), G, off), 18 if i == 0 else 14, seed=i)
    if ringing > .004:
        m = L.mean(0)
        for s_ in (-1, 1): [c.path([m + (s_ * r_ * math.cos(b), 0, .5 + r_ * math.sin(b)) for b in np.linspace(-.55, .55, 10)], GRN, 14 * ringing, seed=60 + i) for i, r_ in enumerate((1.15, 1.55))]
    pz = k.pose(u)
    for i in range(len(pz)):
        if pz[i, 2] > 40: continue
        R = rot(roll=-pz[i, 3]); V_ = A([(-1.45, 0, .55), (1.45, 0, .55), (1.45, 0, -.55), (-1.45, 0, -.55)]) @ R.T + pz[i, :3]; Q_ = c.px(V_); c.fill(Q_); c.outline(Q_, RED, 17, seed=80 + i); c.words('GO AWAY', Q_.mean(0) + (Q_ - Q_.mean(0)) * .84, 1, RED, fit=True)
# ---------------------------------------------------------------- 9  "I don't read your emails, but f*ck, you keep sending it through": the letterbox in the owner's door, seen from inside
@scene(S9, S9b)
def keep_sending(c, t):
    T = c.T; k = take('ph_post'); X = k.at(t); SX, SZ, Y = SLOT; p = out(seg(t, 0, .42)); dx, dw, z0, z1 = SX, 2.15, DOOR_Z, 7.75; thud = sum(P.ring(T - a, 7., 12.) for a in POST if 0 < T - a < .5) * .035; q = lambda x, z: (dx + x + thud * (z - z0) * .2, Y, z)
    c.path([(-5.3, Y, z0), (5.3, Y, z0)], WH, 14, p, seed=1); D_ = [q(-dw, z0), q(-dw, z1), q(dw, z1), q(dw, z0)]; c.path(D_, WH, 17, p, seed=2); [c.path([q(x0, a), q(x0, b), q(x1, b), q(x1, a), q(x0, a)], WH, 10, cl(p * 1.6 - .6), seed=3 + i) for i, (x0, x1, a, b) in enumerate(((-1.7, 1.7, z0 + .45, SZ - .75), (-1.7, 1.7, SZ + .75, z1 - .35)))]
    op = cl(sum(ease(seg(T, a - .10, .10)) * (1 - ease(seg(T, a + .16, .22))) for a in POST)); s0, s1, h0, h1 = -.92, .92, -.13, .19; c.fill(c.px([q(s0, SZ + h1), q(s1, SZ + h1), q(s1, SZ + h0), q(s0, SZ + h0)]), mix(CARD, WH, .0)); c.path([q(s0, SZ + h0), q(s1, SZ + h0), q(s1, SZ + h1), q(s0, SZ + h1), q(s0, SZ + h0)], WH, 13, cl(p * 1.8 - .8), seed=9)
    kn = [q(1.62 + .17 * math.cos(a), SZ - .02 + .17 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)]; c.path(kn, WH, 11, cl(p * 1.8 - .8), seed=8)
    n = len(k.sheets); GR = [k.sheet(X, i) for i in range(n)]; last = n - 1; go = ease(seg(T, POST[last] - .02, .12)); O_ = [i for i in range(n) if GR[i][..., 2].max() < 40]
    for i in sorted(O_, key=lambda i: (i == last, -GR[i][..., 1].mean() - .02 * i)):
        y = GR[i][..., 1].mean(0); v1 = 1.
        if y.max() > Y: v1 = float(np.interp(-Y, -y[::-1] if y[0] > y[-1] else -y, np.linspace(0, 1, len(y))[::-1] if y[0] > y[-1] else np.linspace(0, 1, len(y))[::1])) if y.min() < Y else 0.
        if y[0] < y[-1] and y.max() > Y: v1 = float(np.interp(Y, y, np.linspace(0, 1, len(y))))
        if v1 > .03: age = T - POST[i]; P.letter(c, GR[i], mix(mix(WH, G, .62 * ease((age - .45) / .5)), GRN, go * (i == last)), 15, v1, seed=i * 2)
    # the flap of the slot rides on what comes through
    f = .30 * op + .02; c.path([q(s0, SZ + h1), (dx + s0, Y - f, SZ + h1 - .26 * (1 - op)), (dx + s1, Y - f, SZ + h1 - .26 * (1 - op)), q(s1, SZ + h1)], WH, 12, cl(p * 1.8 - .8), seed=12)
# ---------------------------------------------------------------- 10  "so the squeaky wheel gets the grease": he really holds the line, and he really pulls it
_HP = {}
def hold(T):
    """his fingers on the line, frame by frame; when the hand leaves the picture the line has gone with it"""
    if not _HP:
        a = V._i(S10); q = [P.pinch(i / F) for i in range(a, V.R['n'])]; ok = [i for i, z in enumerate(q) if z is not None]; e = ok[-1]; q = np.array([q[i] if q[i] is not None else np.full(3, np.nan) for i in range(e + 1)]); q = np.stack([np.interp(np.arange(e + 1), np.nonzero(np.isfinite(q[:, j]))[0], q[np.isfinite(q[:, j]), j]) for j in range(3)], 1); _HP.update(a=a, q=q, e=e, v=np.array((.10, 0, -.55)))
    x = T * F - _HP['a']; e = _HP['e']; i = int(np.clip(x, 0, e - 1)); u = np.clip(x - i, 0, 1); p = _HP['q'][i] * (1 - u) + _HP['q'][i + 1] * u; return p + _HP['v'] * min(9, max(0, x - e)), x < e + .5
def rope_len(T): p, _ = hold(T); return float(np.linalg.norm(p - (WC - (WR, 0, 0))))
def spin(T, free):
    """the wheel turns with his hand; once it is greased it keeps going"""
    a = (rope_len(min(T, free)) - rope_len(S10)) / WR; x = T - free; return a + (0 if x <= 0 else 7.5 * (1 - math.exp(-1.5 * x)) / 1.5 + (rope_len(free) - rope_len(free - .08)) / .08 / WR * 0)
@scene(S10, 999.)
def grease(c, t):
    T = c.T; hit = DROP + .62; z = ease(seg(T, W_('grease') + .02, .85)); k_ = lerp(2.05, 1., z); p0 = A((WC[0], WC[2])); q0 = A((-1.5, 4.95)) * (1 - z) + p0 * z; inv = lambda s: A(((s[0] - q0[0]) / k_ + p0[0], .6, (s[2] - q0[1]) / k_ + p0[1])); k_ > 1.001 and P.zoom_in(c, p0, q0, k_)
    a = -spin(T, hit); go = ease(seg(T, hit, .3)); h, held = hold(T); w_ = inv(h); col = mix(WH, GRN, go); left = WC + (-WR - .05, 0, 0); bracket(c, w=11, top=9.5)
    adv = -a * WR; TI = TIE; L = P.hang(WC + (0, 0, WR + .05), TI, 1.02 - .015 * go, 40); n = 6; arc = [WC + ((WR + .05) * math.cos(b), 0, (WR + .05) * math.sin(b)) for b in np.linspace(math.pi, math.pi / 2, 12)]; shop(c, col=mix(WH, GRN, ease(seg(T, hit + .35, .3))), lit=ease(seg(T, hit + .35, .3)))
    line = [w_] + [left * (1 - u) + w_ * u + (.10 * P.ring(T - hit, 4, 3) * math.sin(math.pi * u), 0, 0) for u in np.linspace(.9, .1, 9)] + arc; c.path(np.r_[line, L[1:]], col, 17 / k_ ** .35, seed=3); wheel_ink(c, WC, WR, a, WH, 15 / k_ ** .3)
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; pos = np.array([.35, 1.05]) + max(0, adv) * .55; pp = np.stack([np.interp(pos, s_, L[:, j]) for j in range(3)], 1); sl = np.interp(pos, s_, np.arctan2(np.gradient(L[:, 2]), np.gradient(L[:, 0]))); flock(c, np.c_[pp[:, 0] - np.sin(sl) * .46, pp[:, 1], pp[:, 2] + np.cos(sl) * .46, sl], 'phone', .86, col, 14)
    v = np.mean([abs(spin(T - d, hit) - spin(T - d - .05, hit)) for d in np.linspace(-.10, .10, 7)]) / .05; sq = cl(v / 4.5) * (1 - go)                                             # it complains exactly when he pulls
    squeak(c, sq)
    if T > DROP:
        k = take('ph_grease'); X = k.at(T - DROP)[k.liq] * (1, 1, 1) + (WC[0], 0, WC[2]); g_ = seg(T, DROP, .12); P.drip(c, X, GRN, 12, .75, h=.13); go > 0 and c.glow(WC, 4, GRN, .4 * go)
    if held:
        with c.front(): c.path([inv(h + (0, 0, 0)), inv(h + (.05, 0, -.5)), inv(h + (.12 + .05 * math.sin(T * 5), 0, -1.0))], col, 17 / k_ ** .35, seed=4)
# ---------------------------------------------------------------- the camera
# he plays two people: the one who complains stands in the dark set, the one who answers is close, in daylight
cam(0, 1., d=0)
for a_, b_ in WIDES[1:]: cam(a_, 1., d=0)
for a_, b_ in WIDES[:-1]: cam(b_, V.S0, d=0)
cam(S5, .86, d=0)
V.CAPY.append((CUT('And so'), CUT1, 1330))
