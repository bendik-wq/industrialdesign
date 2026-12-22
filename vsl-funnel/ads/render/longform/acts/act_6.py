"""Act 6 (1100 to 1350): what to offer, and business as arithmetic.  Bakes: sims/act_6_all.py"""
from motion import *
sin, cos, pi = math.sin, math.cos, math.pi
V = lambda *a: np.array(a, float)
# ---- small helpers
def hop(a, b, u, h=2., deep=0.):
    """flight from a to b, h units high, bulging `deep` units back into the room (so it passes behind him)"""
    a, b = np.asarray(a, float), np.asarray(b, float); return a + (b - a) * u + V(0, deep, h) * 4 * u * (1 - u)
def turn(R0, R1, u):
    """shortest turn from R0 to R1"""
    D_ = R1 @ R0.T; a = math.acos(max(-1., min(1., (np.trace(D_) - 1) / 2)))
    if a < 1e-4: return R1
    if a > 3.1: a = 3.1
    k = V(D_[2, 1] - D_[1, 2], D_[0, 2] - D_[2, 0], D_[1, 0] - D_[0, 1]); k /= np.linalg.norm(k) + 1e-9; K_ = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); a *= u; return (np.eye(3) + sin(a) * K_ + (1 - cos(a)) * K_ @ K_) @ R0
def resample(P, n):
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, P[:, 0]), np.interp(u, L, P[:, 1])], 1)
def figure(c, foot, h=2.4, ph=0., walk=0., face=1, col=WH, w=12, sit=0., lean=0., hands=None, p=1., seed=0):
    """a simple person standing on `foot`. ph = walking phase, walk 0..1, sit 0..1, lean in radians, hands = room point both hands reach for"""
    foot = np.asarray(foot, float); hip = V(0, .47 - .2 * sit); up = V(sin(lean) * face, cos(lean)); sh = hip + up * .33; hd = sh + up * .17
    r = lambda q: foot + V(q[0] * h, 0, q[1] * h); S = [[hd + .1 * V(cos(a), sin(a)) for a in np.linspace(pi / 2, -3 * pi / 2, 20)], [hd - up * .1, hip]]
    for k in (0, 1):
        s = sin(ph + k * pi); a = s * .55 * walk * face + (.0 if walk > .01 else (.13 if k else -.13)) * (1 - sit) + sit * 1.35 * face * (1 - .12 * k); b = a - max(0., cos(ph + k * pi)) * .8 * walk * face - sit * 1.35 * face; kn = hip + .25 * V(sin(a), -cos(a)); S.append([hip, kn, kn + .25 * V(sin(b), -cos(b))])
        if hands is None: a = -s * .5 * walk * face + (.3 if k else -.3) * (1 - walk) * (1 - sit) + sit * .7 * face; el = sh + .15 * V(sin(a), -cos(a)); S.append([sh, el, el + .15 * V(sin(a + .5 * walk * face + sit * .6 * face), -cos(a + .5 * walk * face + sit * .6 * face))])
    if hands is not None: t = (np.asarray(hands, float) - foot)[[0, 2]] / h; S.append([sh, (sh + t) / 2 + V(0, -.05), t])
    for i, s in enumerate(S):
        P = [r(q) for q in s]
        if i == 0: c.fill(c.px(P))
        c.path(P, col, w, cl(p * 1.5 - .1 * i), seed=seed + i)
def shadow(c, x, y, z, w, col=WH, p=1.): c.path([(x - w / 2, y, z), (x + w / 2, y, z)], col, 9, p, seed=3)
SHOP = ICON['shop']
def rod(c, a, b, col=WH, w=10, p=1., seed=1): c.path([a, b], col, w, p, seed=seed)

# 1 ---- owners play the same game: a question is volleyed back and forth behind his head, then he stops playing and it goes up, turning into money
@shot(1106.5, 1111.75)
def ping_pong(c, t):
    c.cam((0, 0, 2.6), pitch=-.16)
    HIT = [.55, 1.25, 1.95, 2.65, 3.35, 4.05]; LX, RX = V(-6.1, 0, 1.5), V(6.1, 0, 1.5); g = back(seg(t, .05, .5)); gone = into(seg(t, 4.5, .7))
    T_ = [V(-7.6, 1.2, -1.3), V(7.6, 1.2, -1.3), V(5.9, 7, -1.3), V(-5.9, 7, -1.3)]; q = c.px([V(0, 3, -1.3) + (a - V(0, 3, -1.3)) * lerp(.2, 1, out(seg(t, 0, .5))) - (0, 0, 4 * gone) for a in T_]); c.outline(q, WH, 11, out(seg(t, 0, .6)), 4)
    def ball():
        if t < HIT[0]: return hop(V(-9.8, 0, 3.4), LX + V(.5, 0, 0), into(seg(t, 0, HIT[0]), 1), .6)
        for i in range(5):
            if t < HIT[i + 1]:
                u = (t - HIT[i]) / (HIT[i + 1] - HIT[i]); a, b = (LX, RX) if i % 2 == 0 else (RX, LX); s = 1 if i % 2 == 0 else -1; a = a + V(.5 * s, 0, 0); b = b - V(.5 * s, 0, 0); x = lerp(a[0], b[0], u); y = 5.5 * 4 * u * (1 - u) * .8; B = .55; z = lerp(1.5, -1.05, u / B) + 5 * (u / B) * (1 - u / B) * .55 if u < B else lerp(-1.05, 1.5, (u - B) / (1 - B)) + 4.4 * ((u - B) / (1 - B)) * (1 - (u - B) / (1 - B)) * .6; return V(x, y, z)
        return None
    b = ball()
    def paddle(P, s, first):
        k = 0.
        for i, h in enumerate(HIT):
            if (i % 2 == 0) == first: k += math.exp(-((t - h) / .09) ** 2)
        R = rot(roll=s * (.35 - .75 * k)); o = P + V(-s * 1.5 * (1 - g) * 3 - s * .25 + s * .45 * k, 0, -7 * gone * (1 if first else .9)); st = [[(.78 * cos(a), .78 * sin(a) + .35) for a in np.linspace(-pi / 2 + .22, 1.5 * pi - .22, 30)], [(-.17, -.42), (-.14, -1.25), (.14, -1.25), (.17, -.42)], [(-.62, -.1), (.62, -.1)]]; c.icon(st, o, 1.25, WH, 13, 1, R=R)
    paddle(LX, 1, True); paddle(RX, -1, False)
    if b is not None: c.icon([[(.5 * cos(a), .5 * sin(a)) for a in np.linspace(0, 2 * pi, 24)]], b, 1.15, WH, 13); c.say('?', b - V(0, .02, 0), .66, 1, WH)
    else:
        u = seg(t, HIT[-1], .75); P = hop(RX, V(-5.4, 2.5, 7.4), out(u, 2), 1.2, 5); c.coin(P, .5 + .22 * u, .2, rot(yaw=u * 9), mix(WH, GRN, cl(u * 2)), 12)

# 2 ---- generous amounts, flexible structures: a bar laid across him takes coin after coin, bows deep on "flexible", then whips straight and throws them
@shot(1111.6, 1119.1)
def flexible_bar(c, t):
    B = sim('a6_flex'); c.cam((0, 0, 1.3), pitch=-.09); w = 10.2 * back(seg(t, .0, .7), .8) * (1 - into(seg(t, 6.75, .5)))
    if w > .3:
        P = [B.pose(i, t) for i in range(28)]; X = np.array([p[0] for p in P]); xs = np.linspace(-w, w, 44); z = np.interp(xs, X[:, 0], X[:, 2]); top, bot, bk = (np.stack([xs, np.full(44, y), z + d], 1) for y, d in ((1.75, .17), (1.75, -.17), (3.25, .17)))
        c.fill(np.r_[c.px(top), c.px(bk)[::-1]]); c.path(bk, WH, 9, seed=5)
        def bar(): c.fill(np.r_[c.px(top), c.px(bot)[::-1]]); [c.path(q, WH, 14, seed=k) for k, q in ((1, top), (2, bot))]; [c.path([top[i], bot[i]], WH, 11, seed=8) for i in (0, -1)]; [c.path([top[i], bk[i]], WH, 9, seed=9) for i in (0, -1)]
        bar()
    O = [(i, *B.pose(i, t)[:2]) for i in range(28, 38)]; c.sort([(o, lambda o=o, R=R, i=i: c.coin(o, .72, .34, R, GRN, 11, seed=i)) for i, o, R in O if -7 < o[2] < 7.6])

# 3 ---- three to five times EBITDA: one block multiplies behind his head into a tower, then the view climbs because he is willing to go higher
@shot(1119.8, 1129.7)
def multiply(c, t):
    s = 1.12; up = keys(t, (5.9, 0.), (8.6, 6.2)); c.cam((0, 0, up)); src = V(-6.2, 0, 1.7); LAND = [1.45, 1.7, 1.95, 2.3, 2.6]; HI = [5.7 + .3 * i for i in range(9)]
    k = out(seg(t, .1, .65)); pulse = sum(math.exp(-((t - l + .5) / .1) ** 2) for l in LAND); things = [(src, lambda: c.cube(lerp(V(0, 5, 1), src, k), 2.5 * lerp(.4, 1, k) * (1 + .07 * pulse), rot(yaw=.28 + 2.2 * (1 - k) + .05 * sin(t)), WH, 14, text='EBITDA', seed=1))]
    for i, l in enumerate(LAND + HI):
        u = seg(t, l - .6, .6)
        if u <= 0: continue
        P = hop(lerp(src, src + V(0, 0, up), cl(i - 4)), V(6.1, 0, -.95 + s * 1.02 * i), ease(u) * .35 + u * .65, 1.1, 6); hit = t - l; sq = .16 * math.exp(-9 * hit) * cos(26 * hit) if hit > 0 else 0; col = WH if i < 5 else GRN
        things.append((P + V(0, 0, i * 1e-3), lambda P=P, u=u, sq=sq, col=col, i=i: c.cube(P - V(0, 0, sq * .4), (s * (1 + sq * .5), s, s * (1 - sq)), rot(yaw=-.25 + 6.28 * (1 - u)), col, 12, tint=.25 if i >= 5 else 0, seed=20 + i)))
    c.sort(things)
    for a, b, tx in ((1.4, 2.25, '3x'), (2.3, 99, '5x')):
        if a <= t < b: c.say(tx, V(-6.2, 0, -.75), 1.35 * (1 + .25 * (1 - spring(t - a, .5, 14))), cl((t - a) / .18), WH)

# 4 ---- not giving them a number: the tag is pulled away; loose figures drop at the other side and the owner puts them in order alone
TAG = [[(-2.1, .55), (-1.45, 1.05), (2.1, 1.05), (2.1, -1.05), (-1.45, -1.05), (-2.1, -.55), (-2.1, .55)], [(-1.62 + .13 * cos(a), .13 * sin(a)) for a in np.linspace(0, 6.3, 12)]]
@shot(1135.2, 1142.0)
def let_them_work_it_out(c, t):
    drop = 1 - back(seg(t, .05, .6), 1.1); yank = into(seg(t, 2.05, .4), 2); pull = .35 * sin(pi * seg(t, 1.8, .25)); z = 1.3 + 6 * drop + 7.5 * yank - pull; a = .16 * math.exp(-.5 * t) * sin(4.2 * t) + .06 * sin(2 * t); R = rot(roll=a, yaw=.5 * yank)
    if yank < 1: O = V(-6., 0, z); hole = O + R @ V(-1.62, 0, .13); c.path([hole, V(-7.4, 0, 9)], WH, 9, seed=3); c.icon(TAG, O, 1, WH, 14, 1, R=R); q = [O + R @ V(x * 1.25 + .28, -.02, y * .78) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; c.words('$ ? ?', c.px(q), cl((t - .5) / .5), WH, fit=True)
    S = sim('a6_figure'); go = 2.35
    if t > go:
        for k, (i, ch, x, sz) in enumerate(((1, '3', 4.75, 1.3), (2, 'TO', 5.85, .75), (3, '5', 7.0, 1.3), (0, 'x', 8.0, 1.0))):
            P, R, _ = S.pose(i, (t - go) * 1.15); R = turn(R, np.eye(3), .62 * ease(seg(t, go + .75, .5))); P = P + V(0, 0, .35 * ease(seg(t, go + .75, .5))); u = seg(t, 4.0 + .16 * k, .42); e = back(u, 1.2)
            if u > 0: P = hop(P, V(x, 0, 1.75), e, .9); R = turn(R, np.eye(3), cl(e))
            c.say(ch, P, sz, 1, mix(WH, GRN, ease(seg(t, 4.75, .3))), R=R)
        c.icon('bubble', V(6.35, .1, 1.6), 5., WH, 11, ease(seg(t, 4.7, .55)), paper=False)

# 5 ---- $500K times three, times five: boxes land on the words, the sums appear, then the shelf lets go
@shot(1147.35, 1154.0)
def three_to_five(c, t):
    B = sim('a6_500'); f = lambda t: 1 - ease(seg(t, 5.75, .3)); c.say('EXAMPLE', V(-8.8, 0, 4.35), .42, seg(t, .5, .4), WH, align='l', e=1 - f(t))
    for x0, x1, a in ((-8.3, -4.7, .5), (3.4, 8.4, 2.0)): c.path([(x0, -.45, -1.52), (x1, -.45, -1.52)], WH, 11, out(seg(t, a, .4)) * f(t), seed=2)
    c.sort([(P + V(0, .02 * abs(P[0]) - .1 * P[2], 0), lambda P=P, R=R, i=i: c.cube(P, 1.5, R, WH, 12, text='$500K', seed=i * 9)) for i in range(8) for P, R, _ in [B.pose(i, t)] if -6 < P[2] < 5.72 and i != 2 or i == 2 and -6 < P[2] < 7.6])
    for x, tx, a in ((-6.5, '$1.5M', 3.05), (5.9, '$2.5M', 3.75)): c.say(tx, V(x, 0, 2.55), 1.15 * (1 + .2 * (1 - spring(t - a, .5, 12))), seg(t, a, .4), GRN, e=1 - f(t))

# 6 ---- yes or no, no haggling: a sign that only has two sides; then one page flies in from the far end of the room
@shot(1155.0, 1164.9)
def yes_or_no(c, t):
    down = back(seg(t, .1, .7), 1.) - into(seg(t, 6.3, .55), 2); z = lerp(7.8, 1.5, down); y = keys(t, (.1, -5 * pi), (1.95, 0.), (2.35, 0.), (2.68, pi)); y += .35 * math.exp(-2.2 * max(0, t - 2.68)) * sin(9 * max(0, t - 2.68)) + .05 * sin(1.7 * t); R = rot(yaw=y); O = V(-6.2, 0, z)
    if down > .001:
        for sx in (-1.3, 1.3): c.path([O + R @ V(sx, 0, .95), V(-6.2 + sx * .3, 0, 9)], WH, 9, seed=5)
        c.cube(O, (4.1, .22, 1.95), R, WH, 13, seed=2); ok = cos(y) > 0; n = 1 if ok else -1; q = [O + R @ V(n * u * 1.7, -.13 * n, v * .8) for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        if abs(cos(y)) > .08: c.words('YES' if ok else 'NO', c.px(q), 1, GRN if ok else RED, fit=True)
    if t > 6.9:
        u = seg(t, 6.9, 1.15); e = out(u, 3); P = lerp(V(.5, 46, 5), V(6.1, 0, 1.15), e) + V(2.2, 0, .6) * sin(pi * e); R = rot(yaw=(1 - e) * 7, roll=(1 - e) * 1.5 + .04); s = 4.3 * (1 + .05 * math.exp(-8 * max(0, t - 8.05)) * sin(22 * max(0, t - 8.05)))
        c.icon('page', P, s, WH, 14, 1, R=R); L = lambda x0, x1, z, p, w=10: c.path([P + R @ V(x0 * s, -.02, z * s), P + R @ V(x1 * s, -.02, z * s)], WH, w, p, seed=4)
        q = [P + R @ V(a * .25 * s, -.02, (.17 + b * .1) * s) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; c.words('THE DEAL', c.px(q), 1, WH, fit=True); [L(-.24, .24 - .1 * (k == 1), -.02 - .1 * k, 1) for k in range(2)]
        c.icon('tick', P + R @ V(.02 * s, -.03, -.31 * s), 1.35, GRN, 20, ease(seg(t, 8.5, .4)), R=R)

# 7 ---- deal structures as pieces: three click together, the last one waits on the other side and closes the picture on "no money down"
def _piece(ix, iz):
    """outline of one jigsaw piece, unit cell centred on 0"""
    def side(a, b, bump):
        a, b = V(*a), V(*b); d = b - a; n = V(-d[1], d[0]); return [a] + [a + d * (.5 + .125 * sin(k)) + n * bump * (.12 + .125 * cos(k)) for k in np.linspace(-2.55, 2.55, 15)] if bump else [a]
    top = 0 if iz else 1; r = 0 if ix else 1; b = 0 if not iz else -1; l = 0 if not ix else -1; return side((-.5, .5), (.5, .5), top) + side((.5, .5), (.5, -.5), r) + side((.5, -.5), (-.5, -.5), b) + side((-.5, -.5), (-.5, .5), l) + [V(-.5, .5)]
PIECE = {}
for _x in (0, 1):
    for _z in (0, 1):
        cell = []
        for s_ in SHOP:
            P_ = resample([(a * 1.55, b * 1.55) for a, b in s_], 160); run = []
            for q_ in P_:
                if (q_[0] >= 0) == bool(_x) and (q_[1] >= 0) == bool(_z): run.append(q_ - V(_x - .5, _z - .5))
                elif len(run) > 3: cell.append(run); run = []
                else: run = []
            if len(run) > 3: cell.append(run)
        PIECE[_x, _z] = ([_piece(_x, _z)], cell)
@shot(1165.7, 1172.9)
def pieces_click(c, t):
    s = 2.2; C = V(-6.15, 0, 1.25); WAIT = V(6.2, 0, 1.4); IN = [((0, 0), .75, V(-13, -3, -3), 2.5), ((1, 0), 1.2, V(1, 30, 3), -5), ((0, 1), 1.65, V(-7, 6, 10), 3), ((1, 1), 5.75, WAIT, 0)]; done = t - 5.75; g = ease(seg(t, 5.75, .3)); things = []
    for (k, l, a, sp) in IN:
        home = C + V(k[0] - .5, 0, k[1] - .5) * s; kick = V(k[0] - .5, 0, k[1] - .5) * .34 * sum(math.exp(-7 * (t - m)) * sin(20 * (t - m)) for _, m, _, _ in IN if t > m)
        if l > 5: u0 = seg(t, 1.3, 1.); idle = lerp(V(0, 9, 2), WAIT, out(u0)) + V(0, 0, .12 * sin(2 * t)); u = seg(t, l - .6, .6); e = into(u, 2) * .5 + u * .5; P = hop(idle, home, e, .5, 5); R = rot(yaw=.45 * sin(1.3 * t) * (1 - e) + 6.28 * ease(u), roll=.22 * (1 - e)); vis = u0 > 0
        else: u = seg(t, l - .7, .7); e = out(u, 2); P = lerp(a, home, e); R = rot(yaw=sp * (1 - e), roll=sp * .3 * (1 - e)); vis = u > 0
        if vis:
            def f(P=P + kick, R=R, k=k): o, i = PIECE[k]; c.icon(o, P, s, WH, 12, 1, R=R); [c.path([P + R @ V(x * s, -.03, z * s) for x, z in r], GRN, 13 + 4 * math.exp(-5 * max(0, done)) * (done > 0), seed=6) for r in i]
            things.append((P, f))
    c.sort(things)

# 8 ---- how do vendors get paid, how do you get paid: coins leave the shop and hop behind him to each of them
@shot(1173.2, 1179.3)
def who_gets_paid(c, t):
    S = V(-6.3, 0, .3); FL = -1.25; A = [(1.45 + .22 * i, 4.6) for i in range(3)] + [(3.6 + .22 * i, 7.6) for i in range(3)]; beat = sum(math.exp(-((t - l + .75) / .09) ** 2) for l, _ in A)
    c.icon('shop', S + V(0, 0, 4 * (1 - out(seg(t, 0, .01)))) + V(-5 * (1 - back(seg(t, 0, .55), .8)), 0, 0), 3.2 * (1 + .05 * beat), WH, 14); shadow(c, -6.3, 0, FL + .07, 4, p=out(seg(t, .3, .4)))
    for x, tx, a in ((4.6, 'SELLER', .35), (7.6, 'YOU', .5)):
        hit = sum(math.exp(-6 * (t - l)) * abs(sin(9 * (t - l))) for l, xx in A if xx == x and t > l); paid = ease(seg(t, min(l for l, xx in A if xx == x), .5)); figure(c, V(x, 0, FL + .13 * hit - 5 * (1 - back(seg(t, a, .5), .8))), 2.9, col=mix(WH, GRN, paid), w=13, seed=int(x)); c.say(tx, V(x, 0, FL - .55), .45, seg(t, a + .4, .3), WH)
    for i, (l, x) in enumerate(A):
        u = seg(t, l - .75, .75); k = i % 3
        if u > 0: P = hop(S + V(0, 0, .6), V(x, -.05, 2.45 + .52 * k), u, 1.6, 6); r = .42; c.coin(P, r, .16, rot(yaw=9 * (1 - u) + (.6 * sin(1.5 * t + k) if u >= 1 else 0)), GRN, 11, seed=i)

# 9 ---- none of your own money, across the whole period: an empty wallet gets shaken out while the shop still travels over to your side
@shot(1181.0, 1188.9)
def empty_wallet(c, t):
    k = out(seg(t, .05, .55)); R0 = pi * keys(t, (2.2, 0.), (2.95, 1.)); sh = .5 * sin(26 * t) * seg(t, 3.0, .15) * (1 - seg(t, 3.75, .3)); O = V(-6.3, 0, lerp(8, 3.15, back(k, .9)) + .5 * abs(sh)); R = rot(roll=R0 + .12 * sh); op = keys(t, (.7, 0.), (1.3, 1.)) * (1 + .15 * sh); W_, H_ = 1.55, .95; P = lambda x, z, y=0.: O + R @ V(x, y, z)
    c.fill(c.px([P(-W_, H_), P(W_, H_), P(W_, H_ + .75 * op), P(-W_, H_ + .75 * op)])); c.outline(c.px([P(-W_, H_, .3), P(W_, H_, .3), P(W_ * .94, H_ + .75 * op, .3), P(-W_ * .94, H_ + .75 * op, .3)]), WH, 11, 1, 30)
    c.outline(c.px([P(-W_, H_), P(W_, H_), P(W_, -H_), P(-W_, -H_)]) if 0 else c.px([P(-W_, -H_), P(W_, -H_), P(W_, H_), P(-W_, H_)]), WH, 14, 1, 2); c.fill(c.px([P(-W_ + .05, -H_ + .05), P(W_ - .05, -H_ + .05), P(W_ - .05, H_ - .05), P(-W_ + .05, H_ - .05)])); c.path([P(W_, .3), P(.75, .3), P(.75, -.3), P(W_, -.3)], WH, 11, seed=8); c.path([P(1.05 + .07 * cos(a), .07 * sin(a)) for a in np.linspace(0, 6.3, 9)], WH, 9, seed=9)
    if t > 3.15:                                                          # all that comes out is one moth
        u = seg(t, 3.15, 3.2); m = V(-6.2 + 1.4 * sin(3.1 * u * pi) * u + .6 * u, -.1, lerp(1.7, 5.9, into(u, 2)) - 1.2 * sin(pi * min(1, u * 1.6))); f = .25 + .75 * abs(sin(17 * t)); [c.path([m + V(s * x * f, 0, z) * 1.5 for x, z in ((0, .02), (.3, .3), (.42, .1), (0, -.02), (.26, -.2), (0, -.1))], WH, 9, seed=12) for s in (-1, 1)]
    u = ease(seg(t, 3.9, 2.7)); FL = -1.55; x = lerp(6.6, -6.3, u); y = 5 * sin(pi * u); c.path([(X, 5 * sin(pi * (6.6 - X) / 12.9) if -6.3 < X < 6.6 else 0, FL) for X in np.linspace(8.3, -8.6, 60)], WH, 10, ease(seg(t, .9, 1.)), seed=4)
    for i in range(13): X = lerp(7.8, -8, i / 12); Y = 5 * sin(pi * cl((6.6 - X) / 12.9)); on = X > x; c.path([(X, Y, FL), (X, Y, FL - .3)], GRN if on and u > .01 else WH, 10, seg(t, 1. + .06 * i, .2), seed=i)
    a = back(seg(t, 1., .5), 1.); c.icon('shop', V(x, y, FL + 1.12 * a + .05 * abs(sin(9 * x)) * (0 < u < 1)), 2.3 * max(a, .01), mix(WH, GRN, seg(t, 6.45, .3)), 13, R=rot(yaw=.5 * sin(pi * u)))

# 10 ---- scale by acquisition: shops glide out of the distance and join the first one (calm part, nothing jumps)
@shot(1199.5, 1206.1)
def row_of_shops(c, t):
    A = [(-7.35, .1), (-4.75, 1.75), (4.75, 2.75), (7.35, 3.2)]; Z0 = .15; T_ = []
    for i, (x, a) in enumerate(A):
        e = 1 - (1 - seg(t, a, 1.5)) ** 4
        if seg(t, a, 1.5) > 0: P = lerp(V(x * 1.6, 60, 6), V(x, 0, Z0), e); T_.append((P, lambda P=P, i=i, a=a: c.icon('shop', P, 2.3, mix(WH, GRN, ease(seg(t, a + 1.1, .5))) if i else WH, 13)))
    c.sort(T_); c.path([(x, 0, Z0 - 1.25) for x in np.linspace(-8.7, 8.7, 40)], WH, 11, ease(seg(t, .4, 4.2)), seed=2)

# 11 ---- not in the clinic, not working in the business: he walks out behind Josh and sits down, the business keeps turning
@shot(1215.6, 1223.7)
def out_of_the_business(c, t):
    FL = -1.45; g = back(seg(t, 0, .6), .8); C = V(-6.4, 0, FL + 1.63); c.path([(x, 0, FL) for x in np.linspace(-8.9, 8.9, 30)], WH, 10, ease(seg(t, .1, 1.1)), seed=2); s = 3.6 * max(.02, g); c.icon([ICON['clinic'][0]], C, s, WH, 14)
    c.icon('wheel', C + V(-.75, -.03, -.35), 1.25 * max(.02, g), GRN, 12, R=rot(roll=t * 1.5)); c.path([C + V(x, -.03, z) for x, z in ((.45, -1.62), (.45, -.05), (1.3, -.05), (1.3, -1.62))], WH, 11, seg(t, .5, .4), seed=5)
    u = seg(t, 2.6, 3.0); w = min(1, 4 * u, 5 * (1 - u)) if 0 < u < 1 else 0; e = u * .85 + .15 * ease(u); x = lerp(-5.55, 6.3, e); y = 3.2 * sin(pi * e); si = ease(seg(t, 5.7, .55)); ch = out(seg(t, 1.9, .6))
    for q in ([(5.75, -.35), (6.95, -.35), (7.25, 1.)], [(5.9, -.35), (5.75, FL)], [(6.9, -.35), (7.05, FL)]): c.path([(a, .02, b) for a, b in q], WH, 12, ch, seed=7)
    face = 1 if si < .01 else -1
    if t > .7: figure(c, V(x + .1 * si, y, FL + (.02 if y > .1 else 0)), 2.35, ph=x * 2.6, walk=w, face=face, sit=si, w=12, p=seg(t, .7, .4) * 1.5, seed=3, col=WH)

# 12 ---- only the right people: a track with one gap, most roll past, the right ones drop in
@shot(1238.4, 1247.4)
def right_people(c, t):
    B = sim('a6_filter'); Y = 1.5; st = .9 + 1.62 * t; g = ease(seg(t, 0, .55)); sl = -.3108
    for k, pts in enumerate((((-12, 2.75 + 5.3 * .3108), (-6.7, 2.75)), ((-5.35, 2.38), (12, 2.38 - 17.35 * .2239)))): c.path([(x, Y - .4, z) for x, z in (pts if k == 0 else pts)], WH, 14, g, seed=k)
    c.path([(-7.9, Y - .4, -.1), (-7.75, Y - .4, -1.72), (-4.45, Y - .4, -1.72), (-4.3, Y - .4, -.1)], GRN, 14, ease(seg(t, .2, .6)), seed=4)
    for i in range(7):
        P = B.pose(i, st)[0] + (B.pose(i, 9.9)[0] - B.pose(i, 9.7)[0]) * 5 * max(0, st - 9.9); r = .5 if i in (1, 3, 5) else .92; ok = i in (1, 3, 5)
        if abs(P[0]) > 12: continue
        P = P + V(0, -.4, 0); col = mix(WH, GRN, seg(P[2], 0, 1) * 0 + (cl((2.9 - P[2]) / 1.2) if ok else 0)); c.icon([[(.5 * cos(a), .5 * sin(a)) for a in np.linspace(0, 2 * pi, 26)]], P, 2 * r, col, 11, seed=i)
        for q in ICON['person']: c.path([P + V(x * 1.05 * r, -.01, z * 1.05 * r) for x, z in q], col, 11 if r > .6 else 9, seed=i + 1)
    for j, i in enumerate((1, 5, 3)): P = B.pose(i, st)[0]; c.icon('tick', V(-7.0 + .92 * j, 1., .55), .62, GRN, 17, ease(seg(t, 5.7 + .4 * j, .35)), paper=False)

# 13 ---- negotiations: a tug of war goes back and forth behind his head until the rope is cut on "don't"
@shot(1252.05, 1256.3)
def no_tug_of_war(c, t):
    B = sim('a6_rope'); CUT = 2.36; P = np.array([B.pose(i, t)[0] for i in range(61)]); K = 46; g = ease(seg(t, 0, .4)); e = t - CUT; run = into(seg(e, .1, .8), 2); P = P + np.where(np.arange(61) < K, -1, 1)[:, None] * V(5.5 * run, 0, 0)
    if e < 0: c.path(P, WH, 15, 1, seed=1) if g >= 1 else (c.path(P[:31], WH, 15, g, seed=1), c.path(P[:29:-1], WH, 15, g, seed=2))
    else: c.path(P[:K], WH, 15, seed=1); c.path(P[K:], WH, 15, seed=2)
    fall = into(seg(e, .1, .8), 2)
    for s in (-1, 1): x = P[0 if s < 0 else -1][0]; i = 5 if s < 0 else 55; h = P[i] if e < 0 else P[0 if s < 0 else 60] + V(-s * 1.2, 0, -.2); ft = V(s * 7.9 + s * 1.2 * (1 - out(seg(t, 0, .4))) * 3 + s * 3.8 * fall, 1.4, -1.5 + .25 * fall); figure(c, ft, 3.3, face=s, lean=.3 + .16 * sin(5.2 * min(t, CUT)) * s + 1.0 * fall, hands=h + V(s * 2.2 * fall, 0, 0), w=13, seed=30 + s)
    u = seg(t, 1.75, .5); q = V(4.75, .9, 1.25) + V(0, 0, 4.2 * (1 - out(u)) + 6 * into(seg(e, .3, .5))); a = .45 * (1 - ease(seg(t, CUT - .14, .14)) + ease(seg(e, .12, .2))) + .06
    if u > 0:
        for s in (-1, 1): r = lambda x, z: q + V(x * cos(a * s) + z * sin(a * s), 0, -x * sin(a * s) + z * cos(a * s)); c.path([r(0, -1.25), r(0, .8)], RED, 15, seed=5); c.path([r(s * .1 + .38 * cos(k), 1.2 + .42 * sin(k)) for k in np.linspace(0, 6.4, 16)], RED, 12, seed=6)

# 14 ---- humans are complex, business is simple: one thread, a living tangle on the left, pulled through behind his head into one clean drawing
_r = np.random.RandomState(5); _A = _r.uniform(-1, 1, (4, 7)); _A /= np.arange(2, 9) ** .55
def tangle(s, t): f = np.arange(3, 10) * 2 * pi; w = 1 + .1 * np.arange(7); a = s[:, None] * f + t * .55 * w; x, z = (np.sin(a) @ _A[0] + np.cos(a) @ _A[1]), (np.sin(a) @ _A[2] + np.cos(a) @ _A[3]); return np.stack([-6.1 + 2.5 * np.tanh(x * .85), .3 * np.sin(9 * s), 1.1 + 2.1 * np.tanh(z * .85)], 1)
ONE = [(-.42, -.45), (-.42, .16), (-.5, .42), (.5, .42), (.42, .16), (-.42, .16), (.42, .16), (.42, -.45), (.3, -.45), (.3, -.05), (.06, -.05), (.06, -.45), (-.42, -.45), (.42, -.45)]
@shot(1266.4, 1273.4)
def one_thread(c, t):
    n = 420; s = np.linspace(0, 1, n); T_ = tangle(s, t); S = resample(ONE, n) * 4.1; S = np.stack([S[:, 0] + 6.2, 0 * s, S[:, 1] + 1.15], 1); u = ease(seg(t, 3.55, 1.75)); g = ease(seg(t, .1, 1.7)); k = int(u * (n - 1)); q = lambda P, i, col, w, sd: c.pen(c.px(P), col, w, seed=sd, wob=.6) if len(P) > 2 else None
    q(T_[k:max(k + 1, int(n * g))], 0, WH, 11, 1)
    if 0 < u: q(S[:k + 1], 0, GRN, 15, 2)
    if 0 < u < 1: m = np.array([bez(T_[k], V(0, 6, 1.6), S[k], v) for v in np.linspace(0, 1, 20)]); c.path(m, WH, 11, seed=3)
    c.say('HUMANS', V(-6.1, 0, 4.1), .6, seg(t, 2.1, .4), WH, e=ease(seg(t, 4.6, .4))); c.say('BUSINESS', V(6.2, 0, 4.1), .6, seg(t, 4.65, .4), WH)

# 15 ---- what you make, what you spend: the pile grows, spending swipes most of it past his back to the other side
@shot(1274.3, 1281.4)
def make_and_spend(c, t):
    B = sim('a6_spend'); c.cam((0, 0, 1.5), pitch=-.1); hit = seg(t, 1.75, .5); left = ease(seg(t, 2.5, .5)); D_ = [(i, *B.pose(i, t)[:2]) for i in range(10)]
    c.sort([(P, lambda P=P, R=R, i=i: c.coin(P, 1., .36, R, mix(WH, GRN, left) if i < 4 else mix(WH, RED, hit), 12, text='$', seed=i)) for i, P, R in sorted(D_, key=lambda d: d[1][2]) if P[2] < 6.6])
    H_ = B.pose(10, t)[0]
    if H_[0] > -11: c.icon('page', H_ + V(0, -.3, .1), 2.5, RED, 13, R=rot(roll=.15)); [c.path([H_ + V(-.55, -.32, z), H_ + V(.55, -.32, z - .16)], RED, 10, seed=4) for z in (.55, .1, -.35)]
    c.say('MAKE', V(-6.4, 0, -2.1), .75, seg(t, .95, .3), WH, e=ease(seg(t, 1.7, .25))); c.say('SPEND', V(6.6, 0, -2.1), .75, seg(t, 2.0, .35), RED); c.say('LEFT', V(-6.4, 0, -2.1), .75, seg(t, 3.1, .35), GRN)

# 16 ---- the owner sends the numbers: paper planes from the far end of the room, round him, each unfolds into a page; then you just look
def dart(c, P, R, s, seed=0):
    q = [P + R @ (V(*v) * s) for v in ((0, -1.1, 0), (-.62, .8, .16), (0, .75, 0), (.62, .8, .16), (0, .75, -.34))]; [(c.fill(c.px([q[i] for i in f])), c.outline(c.px([q[i] for i in f]), WH, 11 * float(np.clip(c.scale(P), .25, 1.6)), 1, seed + k)) for k, f in enumerate(((0, 2, 4), (0, 1, 2), (0, 3, 2)))]
@shot(1282.9, 1289.8)
def planes_to_pages(c, t):
    PG = [(1.55, V(-7.2, .3, 1.3), -.1), (2.05, V(-6.2, .15, 1.2), .02), (2.75, V(-5.2, 0, 1.1), .1)]; T_ = []
    for i, (l, H_, ro) in enumerate(PG):
        u = seg(t, l - 1.5, 1.5); way = [V(14, 50, 7), V(9.5, 8, 3.2), V(5.5, 1.5, .6), V(0, 4.5, 2.6), H_]
        def at_(u): v = cl(u) * 4; j = min(3, int(v)); f = v - j; g = lambda k: way[max(0, min(4, k))]; a, b, d, e = g(j - 1), g(j), g(j + 1), g(j + 2); return .5 * (2 * b + (d - a) * f + (2 * a - 5 * b + 4 * d - e) * f * f + (3 * b - a - 3 * d + e) * f ** 3)
        if 0 < u < 1: P = at_(u); d = at_(u + .02) - P if u < .97 else P - at_(u - .02); T_.append((P, lambda P=P, d=d, i=i, u=u: dart(c, P, rot(yaw=math.atan2(d[0], -d[1]) + 0., pitch=0, roll=.5 * sin(5 * u)), 1.15, seed=i * 9)))
        elif u >= 1:
            o = back(seg(t, l, .4), 1.3); s = 3.5; R = rot(yaw=1.45 * (1 - o), roll=ro)
            def pg(H_=H_, R=R, i=i, o=o):
                c.icon('page', H_, s, WH, 13, R=R); look = ease(seg(t, 5.2 + .15 * i, .5)) if i == 2 else 0
                if i == 2: [c.path([H_ + R @ V(x, -.02, -1.25), H_ + R @ V(x, -.02, -1.25 + h * out(seg(t, l + .3 + .1 * j, .45)))], mix(WH, GRN, ease(seg(t, 5.25 + .13 * j, .3))), 34, seed=j) for j, (x, h) in enumerate(((-.8, .7), (-.27, 1.15), (.27, 1.6), (.8, 2.05)))]
            T_.append((H_, pg))
    c.sort(T_)
    if t > 4.6: u = out(seg(t, 4.6, .7)); x = lerp(-6.1, -4.35, ease(seg(t, 5.2, 1.0))); P = V(x, -1., lerp(-5, 1.0, u) + .1 * sin(2 * t)); c.path([P + V(1. * cos(a), 0, 1. * sin(a)) for a in np.linspace(0, 6.35, 30)], WH, 15, seed=1); c.path([P + V(.72, 0, -.72), P + V(1.5, 0, -1.5)], WH, 22, seed=2)

# 17 ---- two plus two is four: coins roll in from both sides and click; then one and one
@shot(1290.6, 1295.7)
def two_plus_two(c, t):
    r = .68; FL = .1; X = [-8.35 + 1.38 * i for i in range(4)]; c.path([(x, .1, FL - .06) for x in np.linspace(-9.2, -3.3, 20)], WH, 12, out(seg(t, 0, .5)), seed=1); HIT = 1.38; away = ease(seg(t, 2.4, .6))
    for i in range(4):
        x0, l = ((-12.5 + 1.38 * i, .75) if i < 2 else (X[i] + 13, HIT)); u = seg(t, l - (.65 if i < 2 else .9), .65 if i < 2 else .9); e = out(u, 2) if i < 2 else (u * .75 + .25 * out(u, 2)); x = lerp(x0, X[i], e); k = (t - HIT); x += (-.16 if i < 2 else .1) * math.exp(-7 * k) * sin(15 * k) * (1.4 - .4 * i if i < 2 else 1) if k > 0 else 0
        y = 5 * sin(pi * cl(e)) if i > 1 else 0
        if i == 0: x -= 4 * away
        if i == 3: x += 15 * away; y += 6 * away
        if u > 0 and x > -11: c.coin(V(x, y, FL + r), r, .2, rot(roll=(x - X[i]) / r), GRN, 12, seed=i)
    def eq(tx, T_, z, off): c.letters(tx, V(6.35, 0, z), 1.05, WH, lambda i, n: dict(k=max(.01, spring(t - T_[i // 2], .5, 13)), p=1. if t > T_[i // 2] else 0., d=(0, 0, off), col=GRN if i == n - 1 else WH, R=rot(roll=.3 * (1 - spring(t - T_[i // 2], .5, 13)))))
    up = ease(seg(t, 2.2, .4)); eq('2 + 2 = 4', [.7, .88, 1.1, 1.42, 1.9], 2.35, 1.5 * up)
    if t > 2.3: eq('1 + 1 = 2', [2.4, 2.52, 2.7, 2.92, 3.2], 1.85, 0)

# 18 ---- only worth what it is worth: the needle settles, a hand leans on it, it goes straight back
@shot(1295.9, 1302.2)
def the_scale(c, t):
    X = -6.2; push_ = ease(seg(t, 3.5, .45)) * (1 - ease(seg(t, 4.5, .12))); land = t - .55; sag = .16 * spring(land, .35, 13) + .3 * push_ + (-.22 * math.exp(-4 * (t - 4.62)) * sin(16 * (t - 4.62)) if t > 4.62 else 0); nd = lerp(-2.2, .35, spring(t - .6, .22, 7)) + 1.25 * push_ + (-.8 * math.exp(-2.8 * (t - 4.62)) * sin(12 * (t - 4.62)) if t > 4.62 else 0)
    g = 1 - back(seg(t, 0, .45), 1.); O = V(X, 0, .25 - 6 * g); b = [(-2.05, -1.75), (2.05, -1.75), (1.55, 1.45), (-1.55, 1.45)]; q = c.px([O + V(x, .05, z) for x, z in b]); c.fill(q); c.outline(q, WH, 14, 1, 2); c.path([O + V(1.32 * cos(a), 0, -.15 + 1.32 * sin(a)) for a in np.linspace(pi / 2, pi / 2 - 6.35, 40)], WH, 12, seed=7)
    for i in range(9): a = lerp(-2.2, 2.2, i / 8); c.path([O + V(k * sin(a), 0, -.15 + k * cos(a)) for k in (1.12, 1.28)], WH, 9, seed=i)
    c.path([O + V(-.2 * sin(nd), -.02, -.15 - .2 * cos(nd)), O + V(1.0 * sin(nd), -.02, -.15 + 1.0 * cos(nd))], RED if push_ > .3 else GRN, 17, seed=3); c.say('XYZ', O + V(0, -.02, -.95), .5, seg(t, 1.25, .35), GRN)
    pz = 1.95 - sag; c.path([O + V(0, 0, 1.45), O + V(0, 0, pz)], WH, 16, seed=4); c.path([O + V(x, 0, pz + .02 + .14 * abs(x / 1.9) ** 3) for x in np.linspace(-1.9, 1.9, 16)], WH, 15, seed=5)
    z = O[2] + pz + .8 if land > 0 else lerp(7.5, O[2] + pz + .8, into(seg(t, .15, .4), 2)); c.icon('shop', V(X, 0, z), 1.65, WH, 12)
    h = lerp(6.6, O[2] + pz + 2.35, out(seg(t, 2.9, .6))) if t < 4.5 else lerp(O[2] + 1.65 + 2.35, 8, out(seg(t, 4.5, .5)))
    if 2.9 < t < 5.: c.icon('hand', V(X, -.1, h), 1.7, RED, 13, R=rot(roll=pi))

# 19 ---- expecting way too much: the price blows up until it carries the little shop away
@shot(1308.0, 1315.2)
def balloon(c, t):
    P = [(.95, .35), (1.7, .3), (2.65, .35), (3.6, .4), (4.55, .5), (4.95, .3)]; r = .55 + sum(d * spring(t - a, .4, 11) for a, d in P) * .66; g = back(seg(t, .1, .5), 1.); fl = into(seg(t, 5.35, 1.7), 2); FL = -1.5; x = -6.2 + .8 * sin(1.1 * max(0, t - 5.35)) * fl * 2; zs = FL + .5 + 9 * fl; zb = max(1.75, FL + 1.55 + 1.14 * r) + 9.2 * fl + .06 * sin(2.3 * t); col = mix(WH, RED, ease(seg(t, 3.5, 1.1)))
    sw = .1 * sin(2.1 * t) * (.4 + fl); shadow(c, -6.2, 0, FL - .02, 3. * (1 - ease(seg(t, 5.6, .7))) + .01, p=out(seg(t, .2, .4))); C = V(x + sw, 0, zb); knot = C + V(0, 0, -r * 1.12)
    c.path([knot, (knot + V(x, 0, zs + .45)) / 2 + V(.18 * sin(3 * t), 0, 0), V(x, 0, zs + .45)], WH, 9, seed=3); c.icon('shop', V(x, 0, zs), 1.05 * max(.02, g), WH, 11, R=rot(roll=.5 * sw * 4 * fl))
    a = np.linspace(-pi / 2, 1.5 * pi, 44); E = np.stack([C[0] + r * np.cos(a) * (1 - .1 * np.clip(-np.sin(a), 0, 1) ** 2), 0 * a, C[2] + r * 1.1 * np.sin(a)], 1); c.fill(c.px(E)); c.path(E, col, 15, seed=1); c.path([knot, knot + V(-.16, 0, -.2), knot + V(.16, 0, -.2), knot], col, 11, seed=2); c.say('$', C, r * 1.05, 1, col)
    c.path([C + V(r * .72 * cos(b), -.01, r * .8 * sin(b)) for b in np.linspace(2.0, 2.75, 10)], col, 10, seed=6)

# 20 ---- $10 million for a $500,000 business: the asking price slams one end down, the business lands on the other and changes nothing
@shot(1317.25, 1324.3)
def seesaw(c, t):
    B = sim('a6_seesaw'); a = seg(t, 0, .4); P, R, _ = B.pose(0, t); c.cube(P, (19 * out(a), 1.6, .3), R, WH, 14, seed=1); Q, S, _ = B.pose(1, t); c.cube(Q, (3.6, 1.3, 2.5), S, RED, 15, text='$10M', seed=20)
    s, W_, _ = B.pose(2, t)
    if s[2] < 6.6: c.icon('shop', s + W_ @ V(0, -.55, -.02), 1.42, WH, 12, R=W_); far = cl((abs(s[0]) - 2.6) / .8); c.say('$500K', s + W_ @ V(.25, -.55, 1.25), .52, 1 if far > 0 else 0, WH, R=W_)

# 21 ---- don't convince, answer: a question straightens itself out into a tick
QM = resample([(-.32, .3), (-.28, .5), (-.1, .66), (.14, .66), (.32, .5), (.33, .28), (.2, .1), (.03, -.05), (0, -.28)], 40); TK = resample([(-.42, .08), (-.12, -.3), (.5, .52)], 40)
@shot(1326.2, 1332.2)
def questions_to_ticks(c, t):
    for i, (H_, a, m) in enumerate(((V(-6.2, 0, 1.6), .1, 1.65), (V(6.2, 0, 1.6), 1.9, 4.25))):
        u = seg(t, a, 1.1)
        if u <= 0: continue
        e = out(u, 4); P = lerp(V(H_[0] * .55, 42, 4), H_, e) + V(0, 0, .08 * sin(2 * t + i)); hop_ = t - m; s = 4.0 * (1 + (.12 * math.exp(-6 * hop_) * sin(18 * hop_) if hop_ > 0 else 0)); R = rot(yaw=(1 - e) * 2.5 * (-1) ** i); k = back(seg(t, m - .12, .42), 1.3); col = mix(WH, GRN, cl(k)); fl = [[(-x if i else x, z) for x, z in ICON['bubble'][0]]]; c.icon(fl, P, s, col, 14, R=R, seed=i)
        G = QM * (1 - k) + TK * k; kk = lerp(.37, .5, cl(k)); c.path([P + R @ V(x * s * kk, -.02, (z * kk + .08) * s) for x, z in G], col, 22, seed=5)
        if k < .9: c.path([P + R @ V(.09 * cos(b) * (1 - k), -.02, -.5 * s * .37 + .08 * s + .09 * sin(b) * (1 - k)) for b in np.linspace(0, 6.3, 8)], col, 16, seed=6)

# 22 ---- helping the person on the other side: planks rise into a bridge behind him, one walks over, the business and the money change hands
@shot(1332.8, 1343.3)
def bridge(c, t):
    B = sim('a6_bridge'); st = min(t, B.len - .05); T_ = []; deck = lambda x: -.75 + .55 * (1 - (min(9, abs(x)) / 9) ** 2) + .1
    for i in range(13):
        P, R, _ = B.pose(i, st)
        if P[2] > -6: T_.append((P + V(0, .8, 0), lambda P=P, R=R, i=i: c.cube(P, (1.32, 1.9, .2), R, WH, 11, seed=i * 9)))
    out_ = into(seg(t, 9.9, .5)); u = seg(t, 4.35, 1.75); e = .8 * u + .2 * ease(u); xa = lerp(-7.6, 4.5, e); w = min(1, 5 * u, 6 * (1 - u)) if 0 < u < 1 else 0; Y = 1.2; ga, gb = out(seg(t, 1.2, .5)), out(seg(t, 3.3, .5)); give = seg(t, 7.85, .6); own = V(7.6, Y, deck(7.6))
    T_.append((V(xa, Y, 0), lambda: figure(c, V(xa, Y, deck(xa) - 6 * (1 - ga)), 2.5, ph=xa * 2.4, walk=w, w=13, seed=1))); T_.append((own, lambda: figure(c, own - V(0, 0, 6 * (1 - gb)), 2.5, w=13, col=mix(WH, GRN, seg(t, 8.4, .3)), seed=9, face=-1)))
    s = ease(seg(t, 6.5, 1.15)); xs = lerp(6.1, -6.4, s); ys = Y + .3 + 1.0 * sin(pi * s); T_.append((V(xs, ys, 0), lambda: c.icon('shop', V(xs, ys, deck(xs) + .98 - 6 * (1 - gb)), 2.05, mix(WH, GRN, seg(t, 7.5, .3)), 12)))
    c.sort(T_); P = hop(V(xa, Y - .1, deck(xa) + 3.05 - 6 * (1 - ga)), V(7.6, Y - .1, deck(7.6) + 3.05), give, 1.1); c.coin(P, .42, .16, rot(yaw=6.28 * ease(give) + .5 * sin(1.6 * t)), GRN, 11)

for a, b, z in ((1100.6, 1105.4, 1.05), (1130.4, 1134.2, 1.05), (1192.2, 1198.2, 1.05), (1207.6, 1214.0, 1.05), (1225.0, 1236.6, 1.07), (1302.8, 1306.8, 1.05), (1344.2, 1349.2, 1.05)): push(a, b, z)
