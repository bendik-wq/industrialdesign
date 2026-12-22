"""Act 5 (895-1100 s): be direct, and why there is no need to chase. Every scene is written in absolute timeline seconds T."""
import functools
from motion import *
from motion import _c, _r
def scene(a, b, **k):
    def d(f): g = functools.wraps(f)(lambda c, t: f(c, t + a)); shot(a, b, **k)(g); return f
    return d
def back(x, s=1.4): x = cl(x) - 1; return 0. if x <= -1 else x * x * ((s + 1) * x + s) + 1
rnd = lambda i, k=0: (math.sin(i * 127.1 + k * 311.7 + 1.3) * 43758.5453) % 1            # steady "random" 0..1
sm = lambda P, n=8: np.array([mixp(P, i / n) for i in range((len(P) - 1) * n + 1)])
def mixp(P, u):
    """point u on a soft curve through P"""
    P = np.asarray(P, float); i = min(int(u), len(P) - 2); f = u - i; a, b, c_, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; return .5 * (2 * b + (c_ - a) * f + (2 * a - 5 * b + 4 * c_ - d) * f * f + (3 * b - a - 3 * c_ + d) * f ** 3)
def turn(P, a, o=(0, 0)): c, s = math.cos(a), math.sin(a); return [(o[0] + (x - o[0]) * c - (z - o[1]) * s, o[1] + (x - o[0]) * s + (z - o[1]) * c) for x, z in P]
MAN = [_c(0, .34, .16), [(-.3, -.5), (-.28, -.1), (-.13, .06), (.13, .06), (.28, -.1), (.3, -.5)]]
def man(c, pos, size=2., col=WH, wave=0., p=1., R=None, smile=0., w=13, seed=0):
    """a person; wave 0..1.. lifts one arm (swing it with a sine)"""
    c.icon(MAN, pos, size, col, w, p, R, paper=True, seed=seed)
    ex = []
    if wave > 0: a = lerp(-1.1, .62, cl(wave)) + max(0, wave - 1); ex.append([(.25, -.06), (.25 + .2 * math.cos(a), -.06 + .2 * math.sin(a)), (.25 + .2 * math.cos(a) + .2 * math.cos(a + .35), -.06 + .2 * math.sin(a) + .22 * math.sin(a + .35))])
    if smile > 0: ex.append([(.085 * math.cos(b), .345 + .085 * math.sin(b)) for b in np.linspace(math.pi * 1.12, math.pi * 1.88, 8)])
    if ex: c.icon(ex, pos, size, col, w, cl(p * 2 - 1) if p < 1 else 1, R, paper=False, seed=seed + 5)

# 1 -- nobody dares: a shoe tiptoes in, nearly lands on a toe, creeps away. A question peeks out from behind him and ducks back
SHOE = [[(-.5, -.3), (-.5, .22), (-.16, .27), (-.04, .08), (.22, -.02), (.44, -.08), (.52, -.2), (.5, -.3), (-.5, -.3)], [(-.5, -.19), (.52, -.19)], [(-.1, .17), (.02, .23)], [(-.02, .08), (.1, .15)]]
LEG = [[(-.47, .22), (-.5, 1.1)], [(-.17, .27), (-.1, 1.1)]]
@scene(896.7, 904.0)
def on_toes(c, T):
    fl = -1.05; a = out((T - 896.7) / .6)
    c.path([(-9.7, 0, fl), (-2.7, 0, fl)], WH, 12, a, p0=ease((T - 900.35) / .5))
    if T < 900.75:
        w1, w2 = seg(T, 900.0, .4), seg(T, 900.35, .4); dx = 2.2 * ease(w1) + 1.4 * ease(w2); hz = .5 * (math.sin(math.pi * w1) + math.sin(math.pi * w2)); c.icon(SHOE, (-3.95 + 1.3 * (1 - out((T - 896.75) / .55)) + dx, 0, fl + .78 + hz), 2.6, WH, 14, 1 if T > 896.8 else 0, np.diag([-1., 1, 1]), seed=3)
        c.icon(LEG, (-3.95 + 1.3 * (1 - out((T - 896.75) / .55)) + dx, 0, fl + .78 + hz), 2.6, WH, 14, ease((T - 896.9) / .5), np.diag([-1., 1, 1]), paper=False, seed=8)
        # tiptoe hops: (start, x from, x to)
        x = -11.5; hop = 0; tip = 0
        for s, d, n in ((897.0, .38, 1.7), (897.42, .38, 1.7)): u = seg(T, s, d); x += n * ease(u); hop += math.sin(math.pi * u) * .55; tip += math.sin(math.pi * u) * .3
        u = ease((T - 897.8) / .3); x += 2.0 * u; hop += 1.25 * u; tip -= .22 * u                                         # hangs right over the toe on "toes"
        fr = u * (1 - ease((T - 899.05) / .3)); hop += fr * .05 * math.sin(T * 46); tip += fr * .02 * math.sin(T * 39)      # frozen, trembling
        b = ease((T - 899.05) / .4); hop -= 1.25 * b; x -= 1.9 * b; tip += .22 * b
        for s in (899.45, 899.8): v = seg(T, s, .34); x -= 2.6 * ease(v); hop += math.sin(math.pi * v) * .5; tip -= math.sin(math.pi * v) * .3
        pos = np.array((x, -.3, fl + .87 + max(0, hop)))
        for st, pp in ((SHOE, True), (LEG, False)): c.icon([turn(k, tip, (.4, -.3)) for k in st], pos, 2.9, RED if .3 < u and T < 899.35 else WH, 15, 1, paper=pp, seed=20 if pp else 26)
    k = out((T - 900.45) / .5) - ease((T - 901.7) / .28) + .62 * ease((T - 902.3) / .45) - .62 * ease((T - 903.0) / .3)        # peeks, ducks, peeks, ducks
    if T > 900.4 and k > .01: r = rot(roll=.16 * (1 - k)); x = lerp(.6, 6.1, k); c.icon('bubble', (x, .8, 2.3), 4.2, WH, 15, 1, r); c.say('?', (x, .75, 2.72), 1.7, 1, WH, r)

# 2 -- the email opener: flies in, opens, gets crumpled on "you don't", thrown behind him, bounces off his shoulder
def crumple(c, m, r, k, R, w=15, seed=0):
    """paper -> ball. k 0 flat sheet, 1 ball of radius r (m = middle, frame of size sx sz)"""
    n = 22; per = [(-1 + 2 * i / 6, 1) for i in range(6)] + [(1, 1 - 2 * i / 5) for i in range(5)] + [(1 - 2 * i / 6, -1) for i in range(6)] + [(-1, -1 + 2 * i / 5) for i in range(5)]
    P = []
    for i, (x, z) in enumerate(per): a = math.atan2(z, x); rr = r * (.78 + .36 * rnd(i // 2, seed) + .12 * (i % 2)); P.append((lerp(x * 2.3, math.cos(a) * rr, k), 0, lerp(z * 1.5 - (z < -.9) * 1.1, math.sin(a) * rr, k)))
    P = np.array(P) @ R.T + m; q = c.px(np.r_[P, P[:1]]); c.fill(q); c.pen(q, WH, w, 1, 3)
    if k > .1:                                                                       # creases: facets between the edge and a few inner folds
        for j, Z in enumerate((((-.8, .35), (-.25, .5), (-.4, .05), (.15, .2)), ((.75, .5), (.3, .62), (.45, .1), (.8, -.1)), ((-.65, -.45), (-.1, -.2), (-.2, -.65)), ((.1, -.35), (.55, -.4), (.3, -.75)))): X = np.array([(x * r, 0, z * r) for x, z in Z]) @ R.T + m; c.path(X, WH, w * .7, cl(k * 1.6 - .12 * j), seed=j)

@scene(908.2, 915.3)
def hope_youve_been_well(c, T):
    a = out((T - 908.2) / .95, 4); m = np.array(bez((-9, 26, 6), (-3, 12, 9), (6.5, 1.4, 1.3), a)); R = rot(yaw=2.2 * (1 - a), roll=-.5 * (1 - a) + .02 * math.sin(T * 1.6)); f = ease((T - 909.05) / .4); up = back((T - 909.4) / .55, 1.2)
    go = into((T - 911.75) / .55, 2); m = m + (0, 0, -9 * go); R = R @ rot(roll=.5 * go); L = lambda *P: np.array([(x, y, z) for x, y, z in P]) @ R.T + m
    W2, H2 = 2.6, 1.6; body = L((-W2, 0, H2), (W2, 0, H2), (W2, 0, -H2), (-W2, 0, -H2)); fa = math.pi * f; tip = (0, -.02 - 1.5 * math.sin(fa), H2 - 1.75 * math.cos(fa)); flap = L((-W2, 0, H2), tip, (W2, 0, H2))
    if go < 1: c.fill(c.px(body)); c.pen(c.px(np.r_[body, body[:1]]), WH, 15 * c.scale(m), 1, 1)
    if f > .5 and go < 1: c.fill(c.px(flap)); c.pen(c.px(flap), WH, 14 * c.scale(m), 1, 2)
    k = ease((T - 911.55) / .75)
    if T > 909.35 and T < 912.62:                                                      # the letter
        z = lerp(.1, 1.95, up) + .35 * k; s0 = np.array((6.5, 1.3, 1.3 + z - .9 * k)); r2 = rot(roll=.02 * math.sin(T * 1.6) + 1.2 * k)
        fo = max(-2.6, -.18 - s0[2])
        if k <= .001:
            q = c.px([s0 + (x, 0, zz) for x, zz in ((-2.3, 1.5), (2.3, 1.5), (2.3, fo), (-2.3, fo))]); c.fill(q); c.pen(np.r_[q, q[:1]], WH, 15, 1, 3)
        else: crumple(c, s0, 1.25 - .35 * k, k, r2)
        if k < .5:
            for i, (tx, t0) in enumerate((("Hope you've", 909.8), ('been well', 910.25))): c.say(tx, s0 + (0, -.05, .55 - i * 1.1) * np.array(1 - k), .62 * (1 - k), cl((T - t0) / .5), WH, r2)
    if go < 1 and T < 911.8:                                                           # front of the envelope hides the letter's foot
        fr = L((-W2, -.1, H2 * (1 if f < .5 else .0)), (0, -.1, -.35 if f > .5 else -.15), (W2, -.1, H2 * (1 if f < .5 else .0)), (W2, -.1, -H2), (-W2, -.1, -H2))
        if f > .5: V = L((-W2, -.1, H2), (0, -.1, -.35), (W2, -.1, H2), (W2, -.1, -H2), (-W2, -.1, -H2)); c.fill(c.px(V)); c.pen(c.px(V[:3]), WH, 14, 1, 4); c.pen(c.px(np.r_[V[2:], V[:1]]), WH, 15, 1, 5)
        else: c.pen(c.px(flap), WH, 14 * c.scale(m), 1, 2)
    if T >= 912.62:
        B = sim('a5_paper'); t = T - 912.62 - .1; hold = ease((T - 912.3) / .4); P, r, _ = B.pose(0, max(0, t)); P = P * (-1, 1, 1); P0 = np.array((6.5, 1.3, 2.65))
        crumple(c, mix(P0, P, ease((T - 912.62) / .22)), .9, 1, rot(roll=1.2 - 5.5 * max(0, t) * math.exp(-.12 * max(0, t)) ), 14)

# 3 -- small talk piles up on a shelf; "forget it" tips the shelf
@scene(927.2, 935.4)
def small_talk(c, T):
    B = sim('a5_talk'); t = T - 927.2; tx = ('Hi', 'How are you?', "How's your weekend?"); X = []
    for i in range(3): P, R, _ = B.pose(i + 1, t); X.append((P, functools.partial(c.cube, P, ((3.2, 4.4, 5.4)[i], 2., 1.35), R, WH, 13, 1, tx[i])))
    P, R, _ = B.pose(0, t); g = out((t) / .5)
    of = 8 * into((t - 7.15) / .5, 2); X.append((P - (0, 2, 0), lambda: c.cube(P - (6.2 * (1 - g) + of, 0, 0), (6.2, 1.8, .26), R, RED if t > 6.5 else WH, 13))); c.sort(X)

# 4 -- the long way round is one tangled line; "just ask" pulls it tight and it hits the owner
@scene(937.9, 945.5)
def just_ask(c, T):
    u = np.linspace(0, 1, 420); k = spring(T - 944.18, .5, 17) if T > 944.18 else 0; A = 1 - k; dr = lerp(0, 1, ease((T - 938.3) / 4.9)); env = np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** .6
    w = 2 * math.pi * 7 * u + .6 * np.sin(u * 13); rr = 1.35 + .55 * np.sin(u * 17 + 1) + .25 * np.sin(u * 41); x = lerp(-9., 5.7, u) + A * env * rr * np.sin(w); z = 1.9 + A * env * (rr * 1.05 * (np.cos(w) - .15) + .5 * np.sin(u * 9)); y = 1.2 + A * env * 1.4 * np.sin(w + 1)
    col = GRN if T > 944.2 else WH; q = np.stack([x, y, z], 1); c.path(q, col, 15 if T < 944.2 else 19, dr if T < 943.3 else 1, p0=into((T - 945.05) / .45, 2) * .97)
    hit = T - 944.3; ho = 0 if hit < 0 else .55 * abs(math.sin(hit * 9)) * math.exp(-hit * 3.4); a = back((T - 938.0) / .6)
    if T > 944.1: h = ease((T - 944.14) / .12); e = q[-1]; c.path([e + (-.75 * h, 0, .62 * h), e, e + (-.75 * h, 0, -.62 * h)], GRN, 19, 1)
    if a > 0: man(c, (7.6, 1.2, 1.6 - 7 * (1 - a) + ho), 3., GRN if hit > 0 else WH, 0 if hit < 0 else back(hit / .4), smile=hit > .05)

# 5 -- the phone rings, he is on the line, the name card flips John, Jimmy, Jill
@scene(948.1, 957.0)
def phone_call(c, T):
    a = back((T - 948.1) / .6, 1.1); ring = (1 - ease((T - 948.95) / .15)) * math.sin(T * 62) * .07; ex = into((T - 956.35) / .6, 2); m = np.array((6.4 + 5 * ex, .8, 1.3 - 9 * (1 - a))); R = rot(yaw=-.25 * math.cos((T - 948) * .7), roll=ring + .03); f = lambda x, z, d=0: (np.array((x, d, z)) @ R.T + m)
    V = np.array([f(x, z, d) for x in (-1.95, 1.95) for d in (-.14, .14) for z in (-3.1, 3.1)]); c.solid(V, CUBE[1], WH, 14)
    s = [f(x, z, -.15) for x, z in ((-1.72, 2.8), (1.72, 2.8), (1.72, -2.4), (-1.72, -2.4), (-1.72, 2.8))]; c.path(s, WH, 9, 1)
    if T < 949.0:
        for i in (0, 1):
            for sg in (-1, 1): c.path([m + (sg * (2.3 + i * .55 + .08 * math.cos(b)) * 1, 0, 2.6 * .5 * math.sin(b) * (.7 + .35 * i)) + np.array((sg * .35 * math.cos(b), 0, 0)) for b in np.linspace(-1, 1, 9)], GRN, 13, ease((T - 948.45 - .1 * i) / .15) * (1 if math.sin(T * 24) > -.6 else .8))
    if T > 948.95: c.icon(MAN, f(0, 1.25, -.2), 1.7, GRN, 12, ease((T - 949.0) / .5), R)
    c.say('Josh Li', f(0, -.35, -.2), .6, cl((T - 949.2) / .45), GRN, R); c.say('JC Health Group', f(0, -1.3, -.2), .33, cl((T - 949.65) / .7), WH, R)
    # the line runs behind his head to whoever picks up
    q = np.array([bez((4.5, 1.2, 1.4), (.5, 3, 7.4), (-3.3, 1.2, 3.2), i / 40) for i in range(41)]); p = ease((T - 950.4) / .6); c.path(q, GRN, 13, p, p0=ex)
    if p >= 1 and T < 956.3:
        for i in range(3): v = ((T - 950.9) * .8 + i / 3) % 1; c.path([bez((4.5, 1.2, 1.4), (.5, 3, 7.4), (-3.3, 1.2, 3.2), v), bez((4.5, 1.2, 1.4), (.5, 3, 7.4), (-3.3, 1.2, 3.2), min(1, v + .01))], WH, 26)
    F = [(951.15, 'John?'), (952.32, 'Jimmy?'), (952.98, 'Jill?'), (954.68, 'Yes')]; b = back((T - 950.75) / .5, 1.) ; o = np.array((-6., 1.2 , 3.2)) - (9 * (1 - b) + 9 * ex, 0, 0)
    if T > 950.7:
        th = 0; tx = ''; col = WH
        for t0, n in F:
            u = (T - t0) / .34
            if u > 0: th = math.pi * (1 - out(u, 2)); tx = n if u > .29 else tx; col = GRN if n == 'Yes' and u > .29 else WH
        R2 = rot(pitch=th if th < math.pi / 2 else th - math.pi); h = lambda x, z: np.array((x, 0, z)) @ R2.T + o
        s = c.px([h(*k) for k in ((-2.5, 1.15), (2.5, 1.15), (2.5, -1.15), (-2.5, -1.15), (-2.5, 1.15))]); c.fill(s); c.pen(s, col, 15, 1, 2); c.say(tx, h(0, .0) - (0, .05, 0), 1.05, 1, col, R2)
        for x in (-1.2, 1.2): c.path([o + (x, 0, 1.0), o + (x, 0, 1.45)], WH, 12)

# 6 -- one clinic becomes a network across the country
AUS = [(142.5, -10.7), (143.8, -14.3), (145.4, -15), (146.2, -18.9), (149, -20.5), (150.8, -23.4), (153.2, -25.5), (153.5, -28.5), (152.5, -32), (151, -34), (150, -37.3), (146.5, -39), (144.5, -38.2), (141, -38.3), (139.7, -36.8), (138.2, -35.5), (137.8, -33), (136, -34.8), (134, -32.8), (131, -31.5), (126, -32.3), (123.5, -33.9), (118, -35), (115.2, -34.3), (115.7, -31.8), (113.8, -27), (113.6, -22.8), (117, -20.7), (121, -19.5), (122.3, -17.2), (125, -15), (128, -14.8), (130, -13), (131, -12.2), (135, -12.1), (136.8, -12.3), (135.6, -15), (139.2, -17.4), (141, -16.5), (141.6, -13), (142.5, -10.7)]
geo = lambda lo, la, y=2.: np.array(((lo - 133.2) * .47 + .1, y, (la + 25) * .345 + .6))
CL = [(117.5, -30.6), (116.6, -23.8), (123.4, -19.2), (145.4, -19.2), (149.4, -24.6), (151.2, -30.4), (146.9, -36.2)]; WHEN = [961.0, 961.75, 962.0, 962.22, 962.42, 962.62, 962.82]; LK = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (1, 3), (0, 5)]
def clinic(c, P, s, col, a, seed): a > 0 and c.icon('clinic', np.asarray(P) + (0, 0, .5 * s * back(a, 2) - .5 * s), s * back(a, 2), col, 15, 1, seed=seed)
@scene(960.6, 970.6)
def network(c, T):
    g = T - 960.6; c.cam((.9 * math.sin((g - 5) * .22), -2.2 * (1 - ease(g / 3.2)) + .12 * g, .2), yaw=.05 * math.sin((g - 5) * .22)); ex = into((T - 969.9) / .7, 2)
    c.path(sm([geo(*p) for p in AUS], 4), WH, 15, ease((T - 961.7) / 1.5), p0=ex); c.path(sm([geo(*p) for p in [(144.8, -40.9), (148.2, -40.9), (148, -43), (146.5, -43.5), (144.8, -40.9)]], 4), WH, 12, ease((T - 962.9) / .4), p0=ex)
    P = [geo(*k, 1.6) for k in CL]; new = geo(142.0, -28.0, 1.2)
    for i, (a, b) in enumerate(LK):
        p = ease((T - max(WHEN[a], WHEN[b]) - .15 - .1 * (i > 5) * (i - 5)) / .45); n = (P[a] + P[b]) / 2 + (0, .3, .25); q = np.array([bez(P[a], n, P[b], k / 16) for k in range(17)]); c.path(q, GRN, 11, p, p0=ex, seed=i)
        if T > 964.9 + .13 * i and ex <= 0:                                             # cash flowing along the links
            v = ((T - 964.9 - .13 * i) * .42 * (1 + .1 * (i % 3))) % 1; m = bez(P[a], n, P[b], ease(v)); c.coin(m - (0, .1, 0), .3, .05, None, GRN, 10)
    for i, m in enumerate(P): clinic(c, m - (0, .3, 0), 1.75 + (.12 * math.sin(T * 2 + i) if 0 else 0), WH, seg(T, WHEN[i] - .1, .45) * (1 - ex), i)
    if T > 968.2:                                                                      # "such as yours"
        a = seg(T, 968.62, .5)
        for j, k in enumerate((4, 5, 6)): c.path([P[k], new], GRN, 13, ease((T - 968.95 - .08 * j) / .35), p0=ex)
        clinic(c, new - (0, .6, 0), 2.1, GRN, a * (1 - ex), 9); c.glow(new, 3., GRN, .3 * ease(a) * (1 - ex))

# 7 -- no: door slams. Yes: door opens
def door(c, m, w, h, a, col, swing=1, p=1., knob=True):
    """frame plus a leaf hinged on the outer side; a = angle open (radians, into the room)"""
    m = np.asarray(m, float); c.path([m + (-w / 2 - .2, 0, 0), m + (-w / 2 - .2, 0, h + .2), m + (w / 2 + .2, 0, h + .2), m + (w / 2 + .2, 0, 0)], WH, 14, p)
    X = np.array((-swing * math.cos(a), math.sin(a), 0)); o = m + (swing * w / 2, 0, 0); f = lambda u, z: o + X * u * w + (0, 0, z); q = c.px([f(0, 0), f(0, h), f(1, h), f(1, 0), f(0, 0)])
    if p > .5: c.fill(q); c.pen(q, col, 15, cl(p * 2 - 1), 4)
    if p >= 1:
        for z0, z1 in ((.1, .46), (.56, .9)): c.path([f(.2, h * z0), f(.2, h * z1), f(.78, h * z1), f(.78, h * z0), f(.2, h * z0)], col, 8)
        c.path([f(.89, h * .5) - (0, .06, 0), f(.89, h * .5) - (0, .06, .03)], col, 30)
@scene(971.4, 978.6)
def two_doors(c, T):
    a1 = back((T - 971.4) / .5, 1.) ; s = T - 973.12; al = lerp(.95, 0, into((T - 972.75) / .37, 3)); sh = 0 if s < 0 else math.exp(-s * 5) * math.sin(s * 42) * .07
    z0 = -1.6; L = np.array((-6., 1.2, z0)); gone = into((T - 974.0) / .6, 2); L = L + (0 + sh, 0, -9 * gone - 8 * (1 - a1))
    if gone < 1:
        nl = ease((T - 973.0) / .1); door(c, L, 2.9, 5.0, al, RED if s > -.05 else WH, 1)
        if T < 973.12: man(c, L + (-.75, 1.9, 1.75), 3.5, WH, 0) if al > .5 else None
        sw = .9 * math.exp(-max(0, s) * 1.3) * math.sin(max(0, s) * 6.5) if s > 0 else 0                 # sign on the door swings from the slam
        n = L + (0, -.25, 4.3); R = rot(roll=sw); kk = back((s + .02) / .2, 1.6); e = lambda x, z: np.array((x * kk, 0, z * kk)) @ R.T + n
        if kk > .02: q = c.px([e(-1, -.55), e(1, -.55), e(1, -1.75), e(-1, -1.75), e(-1, -.55)]); c.pen(c.px([e(-.7, -.55), n, e(.7, -.55)]), RED, 9); c.fill(q); c.pen(q, RED, 13); c.say('No', e(0, -1.17), .72, 1, RED, R)
    a2 = back((T - 973.75) / .5, 1.); o = back((T - 974.62) / .75, .9) * 1.12; ex = into((T - 978.0) / .6, 2); M = np.array((6.6, 1.2, z0 - 8 * (1 - a2) - 9 * ex))
    if a2 > 0:
        if o > .05: c.glow(M + (0, 0, 2.6), 5., GRN, .42 * min(1, o)); man(c, M + (.35, 1.4, 1.95), 3.8, GRN, 0 if T < 975.0 else back((T - 975.0) / .4) + .18 * math.sin(T * 9) * math.exp(-(T - 975) * .9), smile=1)
        door(c, M, 2.9, 5.0, max(0, o), GRN if o > .02 else WH, -1)

# 8 -- not convincing, just gathering: loose pages fly in from all over the room and square up into one stack
def page(c, P, R, w, h, col=WH, i=0, ln=1.):
    f = lambda x, z, y=0: np.array((x, y, z)) @ R.T + P; q = c.px([f(-w, h), f(w, h), f(w, -h), f(-w, -h), f(-w, h)]); k = c.scale(P); c.fill(q); c.pen(q, col, 13 * k, 1, i)
    for j, l in enumerate((.35, .75, .75, .5)):
        if ln > 0: c.path([f(-.7 * w, h * (.6 - j * .38)), f((-.7 + 1.4 * l) * w, h * (.6 - j * .38))], col, 8, cl(ln * 4 - j) if ln < 1 else 1, seed=j)
@scene(982.7, 988.4)
def gathering(c, T):
    B = sim('a5_gather'); t = (T - 982.75) * .99; land = 985.15; X = []; ex = into((T - 987.75) / .65, 2); d = np.array((-7 * ex, 0, 0)); sq = spring(T - land, .4, 16) if T > land else 0
    far = 1.6 * (1 - out((T - 982.7) / 1.1)); end = B.pose(0, 9)[0]
    for i in range(0, B.n, 1):
        if i in (3, 6, 9, 11): continue
        P, R, _ = B.pose(i, t); P = P + (P - end) * (far, 0, far); X.append((P, functools.partial(page, c, P + d, R, 1.5, 1.95, WH, i)))
    c.sort(X); P = B.pose(0, 9)[0] + d - (0, .3, 0)
    if T > 985.0:                                                                     # a band snaps round the stack, then a tick
        b = seg(T, 985.4, .4); c.icon([_c(0, 0, .5, 100, -275)], P + (1.45, -.3, -1.55), 1.7 * back(b, 1.6), GRN, 14, 1) if b > 0 else None; c.icon('tick', P + (1.45, -.4, -1.55), 1.0, GRN, 17, ease((T - 985.6) / .3), paper=False)

# 9 -- a street of shops to the horizon, everyone waiting; then we rise and it is the whole world
SHOP2 = [[(-.5, -.45), (-.5, .2), (.5, .2), (.5, -.45), (-.5, -.45)], [(-.56, .2), (-.46, .45), (.46, .45), (.56, .2), (-.56, .2)], [(-.36, -.45), (-.36, .06), (-.08, .06), (-.08, -.45)], [(.06, -.2), (.06, .06), (.4, .06), (.4, -.2), (.06, -.2)], [(-.24, .2), (-.24, .45)], [(0, .2), (0, .45)], [(.24, .2), (.24, .45)]]
@scene(992.7, 1003.6)
def street(c, T):
    g = T - 992.7; rise = ease((T - 996.0) / 3.6); fly = 60 * (g / 11) ** 1.0 + 6 * ease(g / 2) - 6; c.cam((0, fly, .6 + 13.5 * rise), pitch=-.36 * rise); cy = fly - D; gz = -3.2; a = ease(g / 1.1); X = []
    more = ease((T - 994.0) / 1.0)
    for col in range(-5, 6):
        if col == 0: continue
        x0 = (abs(col) - .5) * 11. * (1 if col > 0 else -1) + (1.2 if col > 0 else -1.2)
        if abs(col) > 1 and rise <= 0: continue
        for j in range(int((cy + 1.5) // 10), int((cy + 1.5) // 10) + 12):
            y = j * 10 + 3. + 5 * (abs(col) % 2 == 0); P = np.array((x0, y, gz + 2.2)); d = y - cy
            if d < 2.2 or d > 125: continue
            q = c.px([P])[0]; s = c.scale(P)
            if not (-500 < q[0] < W + 500) or q[1] > H + 700: continue
            p = cl(a * 3 - (d - 8) / 40) if g < 1.4 else 1.; near = cl((d - 2.2) / 2)
            if s < .1: X.append((P, s, p, 2)); continue
            X.append((P, s, p, 0 if s > .26 else 1))
    far = [x for x in X if x[3] == 2]; near = sorted([x for x in X if x[3] < 2], key=lambda z: z[1])
    # the rest of the world: little marks to the horizon
    if rise > 0:
        n = 1700; k = np.arange(n); u = np.modf(np.abs(np.sin(k * 12.9898) * 43758.5))[0]; v = np.modf(np.abs(np.sin(k * 78.233) * 12543.1))[0]; yy = cy + 118 + 900 * u ** 1.7; xx = (v - .5) * 1.7 * (yy - cy); c.marks(np.stack([xx, yy, np.full(n, gz + 1)], 1), 1.0, WH, .75 * rise * np.clip((T - 995.0) * 1.5 - u * 2, 0, 1), 'dash', 34)
    for P, s, p, _ in far: c.icon(SHOP2[:1], P, 4.6, WH, 14, p, paper=False)
    for P, s, p, l in near:
        i = int(P[1]) + int(P[0] * 7); lit_ = l == 0 and rnd(i, 3) < .3; c.icon(SHOP2 if s > .33 else SHOP2[:3] if s > .2 else SHOP2[:2], P, 4.6, WH, 13 if s > .33 else 10, p, paper=True, seed=i)
        if s > .3 and p >= 1 and abs(P[0]) < 8: h = back((T - 994.0 - rnd(i, 1) * .8) / .5); h > 0 and c.icon(MAN, P + (.5 if P[0] > 0 else 1.2, -1.2, -2.2 + .9 * h), 1.7 * h, GRN, 15, 1, seed=i)

# 10 -- waiting for a buyer to knock on the door
FIST = [[(-.36, -.2), (-.4, .22), (-.24, .36), (.28, .36), (.42, .2), (.4, -.12), (.26, -.26), (-.2, -.28), (-.36, -.2)], [(-.4, .2), (-.02, .2), (.02, .05), (-.16, -.02), (-.4, .0)], [(.12, .36), (.14, .06)], [(.3, .35), (.31, .08)], [(-.2, -.28), (-.55, -1.3)], [(.26, -.26), (.16, -1.3)]]
@scene(1003.7, 1009.6)
def knock(c, T):
    a = out((T - 1003.7) / 1.3, 3); m = np.array((lerp(3.0, 6.2, a), lerp(60, 1.6, a), lerp(-1., -1.8, a))); ex = into((T - 1009.1) / .5, 2); m = m + (0, 0, -10 * ex); K = (1006.2, 1006.46, 1006.72); n = sum(math.exp(-(T - k) * 9) * math.sin((T - k) * 55) for k in K if T > k); m = m + (n * .06, 0, 0)
    o = 1.15 * back((T - 1007.2) / .6, .8); s = c.scale(m)
    c.path([m + (-2.9, 0, 0), m + (-2.9, 0, 5.6), m + (2.9, 0, 5.6), m + (2.9, 0, 0)], WH, 15); aw = c.px([m + (-3.25, -.3, 5.2), m + (-2.8, -.1, 6.5), m + (2.8, -.1, 6.5), m + (3.25, -.3, 5.2), m + (-3.25, -.3, 5.2)]); c.fill(aw); c.pen(aw, WH, 15 * s)
    for i in range(1, 5): u = i / 5; c.path([m + (lerp(-3.25, 3.25, u), -.3, 5.2), m + (lerp(-2.8, 2.8, u), -.1, 6.5)], WH, 12)
    if o > .03: c.glow(m + (0, 0, 2.4), 4.5, GRN, .4 * min(1, o)); man(c, m + (.3, 1.2, 1.75), 3.4, GRN, back((T - 1007.45) / .4) + .15 * math.sin(T * 9) if T > 1007.45 else 0, smile=1)
    door(c, m + (0, -.05, 0), 2.7, 4.5, max(0, o), GRN if o > .03 else WH, -1)
    if 1005.2 < T < 1007.9:
        h = back((T - 1005.3) / .6, .8) * (1 - into((T - 1007.15) / .5, 2)); kn = sum(math.sin(math.pi * cl((T - k + .13) / .2)) for k in K); q = m + (lerp(-4.4, -1.6, h) + .35 * kn, -1.6, lerp(-3.4, 2.0, h) + .1 * kn); c.icon([turn(k, .35 - .3 * kn) for k in FIST], q, 2.5, WH, 15, 1)
        for k in K:
            u = (T - k) / .3
            if 0 < u < 1:
                for b in (.5, 1.2, 1.9): dr = np.array((math.cos(b), 0, math.sin(b))); c.path([q + dr * (1.4 + .7 * out(u)), q + dr * (1.8 + .9 * out(u))], GRN, 13 * (1 - u ** 3))
    u = seg(T, 1007.75, .55)                                                          # "offer them something": a coin tossed in from his side
    if 0 < u and T < 1009.6: P = bez((2.4, -.2, -3.4), (3.6, -.2, 3.4), (7.55, 1.3, .8), 1 - (1 - u) ** 1.6) - (0, 0, 10 * ex); c.coin(P, .5, .08, rot(yaw=(1 - u) * 6), GRN, 13)

# 11 -- 50, 60, 70: rocking, waiting; the picture of retirement is still a scribble
def rocker(c, m, a, s=1., col=WH, w=14, p=1., lean=0.):
    """someone in a rocking chair, side on, rocked by a radians"""
    g = lambda P: c.path([np.array(m) + np.array((x * s, 0, z * s)) for x, z in turn(P, a, (0, 3.))], col, w, p); h = lambda P: c.path([np.array(m) + np.array((x * s, -.05, z * s)) for x, z in turn(P, a, (0, 3.))], col, w, p)
    g([(4.7 * math.sin(b), 3. - 4.7 * math.cos(b)) for b in np.linspace(-.47, .45, 14)]); g([(-.95, -1.6), (-.8, -.1)]); g([(.9, -1.6), (.8, -.1)]); g([(-.95, -.1), (1.0, -.1)]); g([(-.9, -.1), (-1.45, 2.5)]); g([(-1.0, .75), (.75, .75), (.8, -.1)])
    hd = np.array(turn([(-.85 - lean * .2, 2.55)], a, (0, 3.))[0]); q = c.px([np.array(m) + np.array((hd[0] * s + .62 * s * math.cos(b), -.05, hd[1] * s + .62 * s * math.sin(b))) for b in np.linspace(0, 6.4, 26)]); c.fill(q); c.pen(q, col, w, p)
    h([(-.95, 1.85), (-.75, .25), (.85, .3), (1.2, -1.3), (1.75, -1.3)]); h([(-.88, 1.45), (.05, .85), (.7, .95)])
CLOUD = [(math.cos(b) * (2.75 + .22 * abs(math.sin(b * 4))), math.sin(b) * (1.75 + .25 * abs(math.sin(b * 4)))) for b in np.linspace(.2, .2 + 2 * math.pi, 73)]
@scene(1010.3, 1018.3)
def waiting_to_retire(c, T):
    a = back((T - 1010.3) / .6, 1.); ro = .1 * math.sin((T - 1010.3) * 2 * math.pi / 1.25) * (1 - .55 * ease((T - 1014.6) / .8)); m = np.array((-6.2, 1.2, .35 - 8 * (1 - a))); c.path([(-9.6, 1.2, -1.42), (-2.7, 1.2, -1.42)], WH, 11, ease((T - 1010.5) / .5)); rocker(c, m + (-4.2 * ro, 0, -.07), ro, 1.)
    N = [(1010.85, '50'), (1011.72, '60'), (1012.2, '70')]; o = np.array((6.3, 1.2, 1.8)); gone = ease((T - 1014.2) / .4)
    for i, (t0, n) in enumerate(N):                                                     # a counter drum rolling up
        t1 = N[i + 1][0] if i < 2 else 1014.2; u = out((T - t0) / .34, 3); v = ease((T - t1) / .3); th = (1 - u) * -1.25 + v * 1.25
        if T > t0 and v < 1: R = rot(pitch=-th); c.say(n, o + (0, 1.6 * (1 - math.cos(th)), 2.4 * math.sin(th)), 2.7, 1, WH if i < 2 else GRN, R) if abs(th) < 1.2 else None
    if .0 <= gone < 1 and T > 1010.7:
        for z in (2.05, -2.05): c.path([o + (-2.3, -.1, z), o + (2.3, -.1, z)], WH, 13, ease((T - 1010.7) / .4), p0=gone)
    for i in range(6):                                                                 # thought dots travel behind his head
        u = (i + .5) / 6; b = back((T - 1014.55 - .09 * i) / .35, 2); P = bez((-5.6, 1.4, 4.1), (.5, 3, 7.0), (4., 1.4, 3.2), u)
        if b > 0: c.icon('ring', P, (.3 + .07 * i) * b, WH, 14)
    k = back((T - 1014.95) / .5, 1.2)
    if k > 0:
        o = o + (.1, 0, .2); q = c.px([o + (x * k, 0, z * k) for x, z in CLOUD]); c.fill(q); c.pen(q, WH, 15)
        if T < 1017.2: c.path(sm([o + (x, -.1, z) for x, z in ((-1.7, -.7), (-.6, -.55), (.4, -.75), (1.7, -.6))]), WH, 12, ease((T - 1015.3) / .5)); c.path([o + (.7 + .45 * math.cos(b), -.1, .45 + .45 * math.sin(b)) for b in np.linspace(0, 6.4, 24)], WH, 12, ease((T - 1015.6) / .4))
        s = np.linspace(0, 1, 160); sc = np.stack([o[0] - 1.7 + 3.4 * s + .55 * np.sin(s * 71), np.full(160, 1.05), o[2] + (.95 * np.sin(s * 47) + .2 * np.sin(s * 23)) * np.sin(np.pi * s) ** .4], 1); c.path(sc, RED, 13, ease((T - 1016.9) / .85))     # not clear yet

# 12 -- so paint it for them, stroke by stroke
def arc(cx, cz, r, a, b, n=16): return [(cx + r * math.cos(x), cz + r * math.sin(x)) for x in np.linspace(a, b, n)]
ART = [(WH, 14, [(-2.35, -.35), (-1.2, -.3), (.2, -.36), (2.35, -.3)]), (GRN, 16, arc(.9, .75, .55, 0, 6.5, 26)), (WH, 14, list(map(tuple, sm([(-2.35, -1.3), (-1.2, -.95), (.4, -1.35), (2.35, -1.25)])))), (WH, 17, list(map(tuple, sm([(-1.55, -1.05), (-1.4, -.2), (-1.05, .75)])))),
       (GRN, 17, list(map(tuple, sm([(-2.2, .3), (-1.75, 1.0), (-1.05, .75), (-.4, 1.15), (-.05, .45)])))), (GRN, 17, list(map(tuple, sm([(-1.6, 1.5), (-1.3, 1.2), (-1.05, .75), (-.75, .35), (-.7, -.05)])))), (WH, 15, [(-.05, -.35), (.5, -1.2), (1.9, -1.2)]), (GRN, 15, [(.2, -.3), (.62, -.92), (1.15, -.55), (1.65, -.95)]), (GRN, 15, arc(.1, -.02, .23, 0, 6.5, 18))]
BRUSH = [[(0, 0), (-.1, .22), (-.12, .5), (.12, .5), (.1, .22), (0, 0)], [(-.12, .5), (.12, .5), (.1, .72), (-.1, .72), (-.12, .5)], [(-.08, .72), (-.13, 1.3), (-.05, 2.3), (.05, 2.3), (.13, 1.3), (.08, .72)]]
@scene(1018.5, 1024.3)
def paint_the_picture(c, T):
    t = T - 1018.95; dn = into((T - 1018.5) / .45, 2); nail = np.array((6.95, 1.2, 5.0)); sw = .2 * math.exp(-max(0, t) * 1.7) * math.cos(max(0, t) * 5.6) if t > 0 else .2; sw *= dn; ex = into((T - 1023.75) / .55, 2); R = rot(roll=sw + .35 * ex); o = nail + (0, 0, 7 * (1 - dn) - 10 * ex); f = lambda x, z, y=0: np.array((x, y, z - 3.2)) @ R.T + o
    c.path([f(-1.4, 2.0), o, f(1.4, 2.0)], WH, 10)
    for k, w in ((1., 16), (.88, 10)): q = c.px([f(x * 2.95 * k, z * 2.05 * (k if k == 1 else .84)) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))]); c.fill(q); c.pen(q, WH, w)
    c.path([o - (0, .1, .03), o + (0, -.1, .03)], WH, 28)
    t0, t1 = 1019.55, 1022.35; L = [np.hypot(*np.diff(np.array(s), axis=0).T).sum() + .35 for _, _, s in ART]; tot = sum(L); a = 0; pr = (T - t0) / (t1 - t0) * tot; tip = None
    for (col, w, s), l in zip(ART, L):
        p = cl((pr - a - .35) / (l - .35)); s = np.array(s) * .92; c.path([f(x, z, -.05) for x, z in s], col, w, ease(p) * .3 + p * .7 if p < 1 else 1)
        if a <= pr < a + l:
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(s, axis=0).T))]; e = (ease(p) * .3 + p * .7) * d[-1]; tip = np.array((np.interp(e, d, s[:, 0]), np.interp(e, d, s[:, 1]))); tc = col
            if pr < a + .35 and a > 0: u = ease((pr - a) / .35); tip = last * (1 - u) + tip * u
        last = s[-1]; a += l
    inn = out((T - 1019.0) / .6); off = into((T - t1 - .15) / .7, 2)
    if tip is None: tip = np.array(ART[0][2][0]) * .92 if T < t0 else last
    b = f(*tip, -.3) + (3.5 * (1 - inn) + 1.5 * off, 0, -5 * (1 - inn) - 8 * off); lean = -.55 + .1 * math.sin(T * 7) - 2.5 * off; c.icon([turn(k, lean) for k in BRUSH], b, 1.45, WH, 15, 1)
    if T > 1022.4: c.glow(f(0, 0), 4., GRN, .22 * ease((T - 1022.4) / .5) * (1 - ex))

# 13 -- look for the one who wants to sell: a lens slides along the row, one of them is jumping
@scene(1024.6, 1031.9)
def motivated(c, T):
    X = [-8.9, -6.6, -4.3, 4.6, 6.9, 9.2]; hot = 4; f = T - 1026.75; ex = ease((T - 1027.6) / .6); lx = keys(T, (1024.9, -12.), (1025.6, -7.6), (1025.95, -6.9), (1026.75, 6.75)); lz = 1.75 + .35 * math.sin((lx + 9) * .5) if f < 0 else 1.75 + .35 * math.sin(15.7 * .5); lz = lerp(lz, 1.75, ease(f / .3)); r = 1.9; fall = into((T - 1027.5) / .7, 2)
    for i, x in enumerate(X):
        if i == hot: continue
        a = back((T - 1024.6 - .06 * i) / .45, 1.4); u = (x - lx) / r; k = math.exp(-u * u * 1.3) if fall == 0 else 0
        if a > 0 and fall < 1: man(c, (x, 1.6, 1.0 - 5 * (1 - a) + .25 * k - 9 * fall * (1 + .15 * i)), 2. + .8 * k, WH, seed=i)
    a = back((T - 1024.84) / .45, 1.4); hz = (2.3 if T < 1030.4 else 3.4); j = abs(math.sin((T - 1026.0) * math.pi * hz)) * (.6 if f > -.5 else .35) * (1 - .8 * ease((T - 1027.9) / .3) * (T < 1029.1)); big = ease((T - 1027.55) / .6); run = into((T - 1031.25) / .6, 2)
    P = np.array((6.9 - .4 * big + 7 * run, 1.6 - 1.2 * big, 1.0 - 5 * (1 - a) + .1 * big + j + .3 * math.exp(-((6.7 - lx) / r) ** 2) * (1 - big))); g = f > -.05
    man(c, P, 2. + .8 * math.exp(-((6.7 - lx) / r) ** 2) * (1 - big) + 1.7 * big, GRN if g else WH, 1 + .25 * math.sin(T * 13) if T > 1025.6 else 0, smile=g, seed=7)
    lo = into((T - 1027.35) / .6, 2); lp = np.array((lx + 1. * lo, 1.3, lz + 8 * lo))
    if T > 1024.85 and lo < 1: c.path([lp + (r * math.cos(b), 0, r * math.sin(b)) for b in np.linspace(0, 6.35, 44)], GRN if g else WH, 20); c.path([lp + (r * .72, 0, -r * .72), lp + (r * 1.6, 0, -r * 1.6)], GRN if g else WH, 34)
    s = back((T - 1029.0) / .4, 1.8)                                                      # plants the sign on "sell"
    if s > 0: o = np.array((-6., .8, -1.5 + 7 * (1 - s) - 10 * run)); tw = .06 * math.exp(-(T - 1029.2) * 3) * math.sin((T - 1029.2) * 30) if T > 1029.2 else 0; R = rot(roll=tw); h = lambda x, z: np.array((x, 0, z)) @ R.T + o; c.path([h(0, 0), h(0, 5.6)], WH, 20); q = c.px([h(*k) for k in ((-2.5, 5.2), (2.5, 5.2), (2.5, 2.9), (-2.5, 2.9), (-2.5, 5.2))]); c.fill(q); c.pen(q, GRN, 16); c.say('For sale', h(0, 4.05) - (0, .1, 0), .95, 1, GRN, R)

# 14 -- they want to travel: a paper plane takes one lap round him and leaves for the far end of the room
PL = np.array([(1.5, 0, 0), (-1.1, .95, .12), (-1.1, .16, .1), (-.95, 0, -.5), (-1.1, -.16, .1), (-1.1, -.95, .12)])
@scene(1035.7, 1041.2)
def travel(c, T):
    h = c.head(); hx = (h['x'] - W / 2) / Z * .5 + .15
    def pos(t):
        a = lerp(math.pi * .93, math.pi * -1.32, ease((t - 1035.9) / 3.0) * .55 + .45 * cl((t - 1035.9) / 3.0)); P = np.array((hx + 6.9 * math.cos(a), 1.0 + 5.2 * math.sin(a), .4 + (3.1 if math.sin(a) > 0 else 3.6) * math.sin(a) + .5 * math.cos(a))); P = P + np.array((-9, 0, 1.)) * (1 - out((t - 1035.7) / .7)); u = into((t - 1038.75) / 2.2, 2); return P * (1 - u) + np.array((36., 60, 21.)) * u
    P = pos(T); v = pos(T + .04) - pos(T - .04); v /= np.linalg.norm(v) + 1e-6; s = np.cross((0, 0, 1), v); s /= np.linalg.norm(s) + 1e-6; up = np.cross(v, s); b = .55; s, up = s * math.cos(b) + up * math.sin(b), up * math.cos(b) - s * math.sin(b); V = P + (PL[:, :1] * v + PL[:, 1:2] * s + PL[:, 2:] * up) * 1.15
    for i in range(15):                                                                # dashes left hanging in the air
        a = T - .16 - i * .11
        if a < 1035.85: continue
        A, B = pos(a), pos(a - .055); f = lambda: c.path([A, B], GRN, 12 * (1 - i / 15), 1, seed=i)
        if A[1] < -.5:
            with c.front(): f()
        else: f()
    def plane():
        for t in ((0, 1, 2), (0, 5, 4), (0, 2, 3), (0, 4, 3)): q = c.px(V[list(t) + [t[0]]]); c.fill(q); c.pen(q, WH, 14 * max(.35, min(1.4, c.scale(P))), 1, t[1])
    if P[1] < -.5:
        with c.front(): plane()
    else: plane()

# 15 -- the reason must not be the business: the tower goes, and we do not buy it
@scene(1048.4, 1056.0)
def not_failing(c, T):
    B = sim('a5_tower'); t0 = 1050.85; X = []; r = ease((T - 1051.35) / .4); col = mix(WH, RED, r)
    for i in range(B.n):
        P, R, _ = B.pose(i, max(0, T - t0)); a = (T - 1048.4 - .13 * i) / .42; P = P + (0, 0, 11 * (1 - cl(a) ** 2) + (.25 * abs(math.sin((a - 1) * 5)) * math.exp(-(a - 1) * 4) if a > 1 else 0)); w = 2.9 - i * .14
        def f(P=P, R=R, i=i, w=w):
            c.cube(P, (w, 1.7, 1.42), R, col, 14, seed=i)
            g = lambda x, z: np.array((x, -.86, z)) @ R.T + P
            if (R @ np.array((0, -1, 0)))[1] < -.2:
                if i == 0: c.path([g(-.35, -.7), g(-.35, .3), g(.35, .3), g(.35, -.7)], col, 10)
                else: [c.path([g(x - .26, -.3), g(x - .26, .32), g(x + .26, .32), g(x + .26, -.3), g(x - .26, -.3)], col, 9) for x in (-.72, .72)]
        a > 0 and X.append((P, f))
    c.sort(X); x = seg(T, 1053.05, .5)
    if x > 0:                                                                          # "we're not buying"
        o = np.array((6.3, .5, 1.9)); c.icon([[(-.42, .42), (.42, -.42)]], o, 4., RED, 18, ease(x * 2), paper=False); c.icon([[(.42, .42), (-.42, -.42)]], o, 4., RED, 18, ease(x * 2 - 1), paper=False, seed=4)

# 16 -- "I'm done": the shop sign turns over, then lets go of its strings
@scene(1067.2, 1074.0)
def im_done(c, T):
    B = sim('a5_sign'); t = T - 1067.2; P, R, _ = B.pose(0, t); P = P - (12.7, 0, 0); d = 5.6 * (1 - out(t / .5)); y = math.pi * spring(T - 1070.35, .5, 9.) if T > 1070.35 else 0; bk = math.cos(y) < 0; S = R @ rot(yaw=y); f = lambda x, z, e=-.16: np.array((x, e, z)) @ S.T + P + (0, 0, d); col = GRN if bk else WH
    for i in (1, 2): Q, r, _ = B.pose(i, t); Q = Q - (12.7, 0, 0); L = 1.72; off = t > (5.45, 6.35)[i - 1]; e = np.array((0, 0, L / 2 + .1)); (not off) and c.path([Q + r @ e + (0, 0, d), Q - r @ e + (0, 0, d)], WH, 11)
    if t < 6.4: c.path([(-6.3 - 2.4, 1, 5.32 + d), (-6.3 + 2.4, 1, 5.32 + d)], WH, 14, 1)
    V = np.array([f(x, z, e) for x in (-2.45, 2.45) for e in (-.15, .15) for z in (-1.15, 1.15)]); c.solid(V, CUBE[1], col, 15)
    if bk: S2 = S @ rot(yaw=math.pi); c.say("I'm done", f(0, 0, .2), .95, 1, col, S2)
    else: c.say('Open', f(0, 0, -.2), 1.15, 1, col, S)

# 17 -- nobody wants to name a price: back and forth behind his head, then the ball drops dead
PAD = [_c(0, .2, .5, -70, -430, 30), [(.17, -.27), (-.17, -.27)], [(-.09, -.27), (-.1, -.85), (.1, -.85), (.09, -.27)]]
@scene(1084.5, 1096.2)
def price_tennis(c, T):
    HL = [1085.25, 1086.45, 1087.95, 1089.4, 1090.75, 1092.15]; A, Bp = np.array((-7.3, 1., 1.3)), np.array((7.7, 1., 1.3)); end = 1093.35; ps = [T - h for h in HL]
    for sg, m, hits, col in ((1, A, HL[0::2], GRN), (-1, Bp, HL[1::2], WH)):
        sw = sum(math.sin(math.pi * cl((T - h + .22) / .5)) for h in hits); tw = sum(ease((T - h + .3) / .22) - ease((T - h + .02) / .4) for h in hits); a = back((T - 1084.5 - (.12 if sg < 0 else 0)) / .5, 1.2); ex = into((T - 1095.6) / .5, 2); c.icon([[(sg * x, z) for x, z in turn(k, .25 - .55 * sw + .25 * tw, (0, -.8))] for k in PAD], m + (sg * (.75 * sw - .75 * tw - .5), .3, -.35 - 7 * (1 - a) - 8 * ex), 2.7, col, 16, 1, seed=sg + 2)
    P = None; spin = 0
    if T < HL[0]: u = (T - 1084.75) / .5; P = A + (.7, 0, 0) + np.array((0, 0, 3.0 * 4 * cl(u) * (1 - cl(u)) * .5)) if u > 0 else None
    elif T < end:
        i = max(k for k, h in enumerate(HL) if T >= h); p, q = (A + (.8, 0, 0), Bp - (.8, 0, 0)) if i % 2 == 0 else (Bp - (.8, 0, 0), A + (.8, 0, 0)); n = HL[i + 1] if i < 5 else end; u = cl((T - HL[i]) / (n - HL[i])); hi = (3.0, 2.4, 3.2, 2.6, 3.2, 1.7)[i]
        if i == 5: q = np.array(sim('a5_drop').pose(0, 0)[0])
        P = p + (q - p) * u + np.array((0, 1.4 * math.sin(math.pi * u), hi * 4 * u * (1 - u))); spin = u * 5 * (1 if i % 2 else -1)
    else: D_ = sim('a5_drop'); P = D_.pose(0, T - end)[0] ; spin = -(P[0] + 2.9) / .55 * -1
    if T >= end + .5: c.path([(-2.6, 1, -.75), (-6.9, 1, -.75)], WH, 11, ease((T - end - .45) / .4), p0=ease((T - 1095.6) / .4))
    if P is not None: c.coin(P + (0, 0, -9 * into((T - 1095.7) / .5)), .72, .1, rot(roll=spin), GRN, 14, text='$')
    # what each side says, sat above their bat
    for tx, t0, t1, x, col in (('How much?', 1085.3, 1087.85, -6.1, GRN), ('What are you offering?', 1092.2, 1095.5, 6.15, WH)):
        k = back((T - t0) / .4, 1.3) * (1 - ease((T - t1) / .3))
        if k > .02: c.say(tx, (x, .9, 4.35 + .0), (.78 if col == GRN else .48) * k, 1, col)

# slow pushes on the parts where he just talks, and on two settled pictures
push(916.4, 926.4, 1.07); push(941, 945.3, 1.05); push(998.5, 1003.2, 1.06); push(1042.2, 1048.0, 1.06); push(1057.4, 1066.4, 1.08); push(1074.9, 1083.6, 1.07)
