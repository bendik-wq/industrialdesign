"""ACT 2, 205 to 420 s: contacting owners.  Left stage = x -9.2..-2, right stage = x 4.8..9.2 (his raised hand covers the lower right after 335 s), his head is centred at about x 1."""
from motion import *
import json
pi = math.pi; sn, cs = math.sin, math.cos
def soft(st, n=2):
    """rounds the corners of a closed outline"""
    P = np.array(st, float)[:-1]
    for _ in range(n): Q = np.roll(P, -1, 0); P = np.stack([P * .75 + Q * .25, P * .25 + Q * .75], 1).reshape(-1, 2)
    return [tuple(q) for q in np.r_[P, P[:1]]]
HANDSET = [[(-.5, -.24), (-.52, .06), (-.36, .25), (.36, .25), (.52, .06), (.5, -.24), (.26, -.24), (.2, .02), (-.2, .02), (-.26, -.24), (-.5, -.24)]]; HANDSET = [soft(HANDSET[0])]; MAGNET = [soft(ICON['magnet'][0], 1)]
def ring(r, n=30, a0=0): a = np.linspace(a0, a0 + 2 * pi, n); return np.c_[np.cos(a) * r, np.sin(a) * r]
def flat(pos, R=None, k=1.):
    """(u, v) on a flat sheet standing at pos -> room point"""
    R = np.eye(3) if R is None else R; pos = np.asarray(pos, float); return lambda q: np.array([(u * k, 0, v * k) for u, v in q]) @ R.T + pos
def poly(c, f, q, col=WH, w=13, p=1., paper=True, seed=0, tint=0.):
    P = f(list(q)); paper and p > .5 and c.fill(c.px(P), mix(CARD, col, tint * .35)); c.path(np.r_[P, P[:1]], col, w, p, seed=seed)
def rect(w, h, x=0, y=0): return [(x - w / 2, y + h / 2), (x + w / 2, y + h / 2), (x + w / 2, y - h / 2), (x - w / 2, y - h / 2)]
def man(c, pos, size=1., col=WH, lean=0., step=None, arms=(.5, -.5), w=12, p=1., seed=0, push=False):
    """a pen figure standing on pos (feet). step = walking phase, arms = height of each hand (-1 down .. 1 up)"""
    s = size; x, y, z = pos; o = lambda u, v: (x + (u + lean * v) * s, y, z + v * s); a = 0 if step is None else sn(step)
    for i, k in enumerate((a, -a) if step is not None else (.5, -.5)): c.path([o(0, .42), o(k * .16 + .05 * (step is not None), .21), o(k * .24, 0)], col, w, p, seed=seed + i)
    c.path([o(0, .42), o(0, .74)], col, w, p, seed=seed + 2)
    for i, (d, h) in enumerate(zip((-1, 1), arms)): c.path([o(0, .7), o(.17, .6 + i * .04), o(.36, .66 + i * .08)] if push else [o(0, .7), o(d * .15, .6 + h * .1), o(d * .26, .6 + h * .3)], col, w, p, seed=seed + 3 + i)
    q = [o(u * .13, .89 + v * .13) for u, v in ring(1.)]; p > .5 and c.fill(c.px(q)); c.path(q, col, w, p, seed=seed + 5)
def phone(c, pos, size, t, ringing=1., col=WH, w=13, p=1., seed=0, dial=1.):
    """desk phone; its receiver jumps while it rings"""
    b = ringing * abs(sn(t * 26)); f = flat(pos, rot(roll=ringing * .05 * sn(t * 40)), size); poly(c, f, [(-.46, -.45), (-.3, .1), (.3, .1), (.46, -.45)], col, w, p, seed=seed); dial > .1 and c.path(f(ring(.14 * dial) + (0, -.18)), col, w * .8, p, seed=seed + 4)
    c.icon(HANDSET, np.asarray(pos, float) + (0, -.02, size * (.24 + .09 * b)), size * .95, col, w, p, R=rot(roll=ringing * .13 * sn(t * 40 + 1)), seed=seed + 6)
def curve(P, n=160):
    """smooth line through room points"""
    P = np.asarray(P, float); Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]; r = []
    for u in np.linspace(0, len(P) - 1 - 1e-6, n): i = int(u); f = u - i; a, b, c, d = Q[i:i + 4]; r.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(r)

# 1 ---------------------------------------------------------------- they do not want to be contacted: the shutter slams, the letters bounce off it
@shot(206.1, 211.6)
def no_contact(c, t):
    S = sim('a2_letters'); st = t - .1; hits = [1.17 + i * .46 for i in range(7)]; k = sum(sn((st - h) * 38) * math.exp(-(st - h) * 7) for h in hits if st > h) * .05
    y = 3.75; X, Z0 = -7., -2.4 - 12 * into((t - 4.95) / .6, 2); pp = ease(t / .8); f = flat((X, y, Z0 + k * .6)); poly(c, f, [(-3.4, 0), (-3.4, 5.2), (3.4, 5.2), (3.4, 0)], WH, 15, pp); poly(c, f, [(-3.8, 5.2), (-3.8, 5.9), (3.8, 5.9), (3.8, 5.2)], WH, 15, ease((t - .2) / .7), seed=9)
    c.path(f(np.array([(-.25, .25), (-.25, .75), (.25, .75), (.25, .25), (.75, .25), (.75, -.25), (.25, -.25), (.25, -.75), (-.25, -.75), (-.25, -.25), (-.75, -.25), (-.75, .25), (-.25, .25)]) * .8 + (0, 6.7)), WH, 13, ease((t - .45) / .45), seed=15)
    d = back(seg(t, .72, .36), .8) if t < 1.08 else 1 + .035 * sn((t - 1.08) * 30) * math.exp(-(t - 1.08) * 8); d = min(d, 1.); H0 = 4.4; bot = H0 * (1 - d)
    c.path(f([(-2.7, 0), (-2.7, H0), (2.7, H0), (2.7, 0)]), WH, 13, ease((t - .3) / .6), seed=20)
    if d > .02:
        g = flat((X, y - .05 + k, Z0)); c.fill(c.px(g([(-2.6, H0), (2.6, H0), (2.6, bot), (-2.6, bot)])), mix(CARD, RED, .13)); n = 7
        for i in range(n + 1):
            v = bot + i * H0 / n * 1.0
            if v < H0 + .01: c.path(g([(-2.6, v), (2.6, v)]), RED, 17 if i == 0 else 11, seed=30 + i)
        c.path(g([(-.35, bot + .32), (.35, bot + .32)]), RED, 18, seed=41)
    for i in np.argsort([-S.pose(j, st)[0][1] for j in range(S.n)]):
        P, R, _ = S.pose(i, st)
        if st > .55 + i * .46 and P[2] > -14: c.icon('envelope', P, 1.5, WH, 14, R=R, seed=50 + i * 5)

# 2 ---------------------------------------------------------------- call the company: the cord runs round him, the owner steps out
CORD = curve([(-6.9, 0, 1.2), (-8., -.4, -.8), (-6.6, -1.2, -2.6), (-2.5, -1.5, -3.55), (2.2, -1.5, -3.75), (5.0, -1., -3.0), (5.0, 0, -1.6), (5.6, .8, -.45)], 420)
@shot(223.75, 230.2)
def call_the_owner(c, t):
    P = CORD; a = np.linspace(0, 2 * pi * 34, len(P)); amp = .3 * np.minimum(1, np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 25); coil = P + np.c_[np.cos(a) * amp, 0 * a, np.sin(a) * amp]
    go = ease((t - 2.45) / .75); rg = cl((t - 3.1) * 6) * (1 - cl((t - 4.55) * 6)); j = rg * sn(t * 40) * .06; sp = (7., 1., 1.5)
    if t > .5: c.fill(c.px(flat(sp, rot(roll=j), 4.3)([(-.42, .16), (-.42, -.45), (.42, -.45), (.42, .16)])))
    c.icon('shop', sp, 4.3, WH, 13, ease((t - .1) / .8), R=rot(roll=j), seed=2)
    e = spring(t - .95, .3, 7); c.say('Company', (7., .9, 4.15 + 3 * (1 - e)), .82, 1., R=rot(roll=.25 * (1 - e))) if t > .95 else None
    if rg > 0:
        for i in range(2):
            for s in (-1, 1): q = ring(2.75 + i * .5 + .15 * abs(sn(t * 13)), 60)[24:31] if s < 0 else ring(2.75 + i * .5 + .15 * abs(sn(t * 13)), 60)[0:7]; s < 0 and c.path(flat((7., .9, 1.4))(q), WH, 12, rg, seed=60 + i)
    h = spring(t - 1.95, .6, 8); hp = (-6.2 - 6 * (1 - h), 0, 2.1); c.icon(HANDSET, hp, 4., WH, 16, R=rot(roll=-1.0 + .9 * (1 - h) + .03 * sn(t * 3)), seed=6)
    if go > 0:
        with c.front(): c.path(coil + ((-6 * (1 - h)), 0, 0), WH, 9, go, seed=70)
    if t > 4.55: e = spring(t - 4.6, .6, 7); man(c, (lerp(7.7, 7.6, e), .9 - 1.5 * e, lerp(-.45, -2.6, e)), 1.3 + 1.9 * e, GRN, 0, None, (-.6, .8 + .7 * sn((t - 4.6) * 9) * math.exp(-max(0, t - 4.9) * .8)), 15, seed=80)

# 3 ---------------------------------------------------------------- a grind: he pushes the phone uphill, slips, pushes, and gets it over the top
SL0, SL1 = np.array((-9.9, 1.6, -2.1)), np.array((5.0, 1.6, 1.3))
@shot(231.3, 237.9)
def uphill(c, t):
    r = 1.3; u = keys(t, (0, .16), (.55, .27), (.75, .24), (1.35, .36), (1.55, .335), (2.1, .47), (2.35, .44), (3.95, 1.)); d = (SL1 - SL0) / np.linalg.norm(SL1 - SL0); n = np.array((-d[2], 0, d[0])); top = SL1; pt = SL0 + (SL1 - SL0) * u; L = np.linalg.norm(SL1 - SL0)
    c.path([SL0, SL1, SL1 + (5, 0, 0)], WH, 16, ease(t / .8), seed=1)
    roll = u * L / r; ball = pt + n * r
    if t > 3.95: q = into((t - 3.95) / 1.2, 1.5); s = spring(t - 3.95, .45, 6); gone = 7 * into((t - 5.2) / 1.1, 2.2); ball = top + (3.1 * s + gone, 0, r + .0); roll += (3.1 * s + gone) / r
    q = seg(t, .1, .5); col = WH if t < 3.95 else GRN; P = ball + np.c_[ring(r)[:, 0], 0 * ring(r)[:, 0], ring(r)[:, 1]]; c.fill(c.px(P)); c.path(P, col, 16, ease(q), seed=3); c.icon(HANDSET, ball, 1.75, col, 14, ease(q), R=rot(roll=roll), paper=False, seed=4)
    w = pt - d * (r + 1.0) + n * .0 if t < 3.95 else top + (lerp(-r - 1.0, .75, ease((t - 3.95) / .6)), 0, 0); hop = .35 * abs(sn((t - 4) * 7)) * math.exp(-(t - 4) * 1.1) if t > 4 else 0
    man(c, w + (0, 0, hop), 2.5, WH, .3 * (1 - ease((t - 3.9) / .3)), u * 30 if t < 3.95 else None, (.7, .5) if t < 4 else (1.05, 1.05), 14, seed=10, push=t < 3.95)
    if t > 4: e = spring(t - 4., .5, 9); c.path([top + (4.1, .1, 0), top + (4.1, .1, 2.5 * e)], GRN, 14, seed=30); c.path([top + (4.1, .1, 2.5 * e), top + (2.9, .1, 2.0 * e + .12 * sn(t * 4)), top + (4.1, .1, 1.5 * e)], GRN, 14, cl(e), seed=31)

# 4 ---------------------------------------------------------------- hundreds of companies: one ringing phone, pull back, a wall of them
_r = np.random.RandomState(7); GX, GZ = 21, 11; WALL = [((i - 8) * 2.45, 6., (k - 5) * 2.55) for k in range(GZ) for i in range(GX)]; HOME = np.array(WALL[5 * GX + 8])
@shot(243.35, 249.5)
def hundreds(c, t):
    e = ease((t - .35) / 4.1); dist = 7.5 * (36 / 7.5) ** e; cx = lerp(3.05, 1.2 + HOME[0] + 1.6, ease((t - .35) / 4.1)); c.cam((HOME[0] + cx, 6 - dist + D, HOME[2] + lerp(-.4, 0, e)))
    k = c.scale(HOME); th = [np.hypot(p[0] - HOME[0], p[2] - HOME[2]) for p in WALL]
    for i, (p, r) in enumerate(zip(WALL, th)):
        t0 = -.2 + .42 * r ** .72 if r else -.4; a = t - t0
        if a <= 0: continue
        q = c.px(p)[0]
        if not (-300 < q[0] < W + 300 and -300 < q[1] < H + 300): continue
        rg = math.exp(-max(0, a - .5) * 1.3) * cl(a * 4) if r else 1. - .6 * e; rg = max(rg, .9 * cl(1.4 - abs(((t - 4.2) * 14) - r) / 2.2) if t > 4 else 0)
        crest = t > 4. and abs((t - 4.1) * 17 - r) < 1.8; col = GRN if crest else WH
        if k > .6: phone(c, p, 1.9 * back(cl(a / .3)), t + r, rg, col, 13, 1., seed=i, dial=cl((k - .6) / .25))
        else:                                                             # far phones: three quick strokes
            s = 1.9 * back(cl(a / .3)); ro = rg * .15 * sn(t * 40 + r * 3); f = flat(p, None, s); g = flat((p[0], p[1], p[2] + s * (.24 + .1 * rg * abs(sn(t * 26 + r)))), rot(roll=ro), s); w = 13 * k * 1.05; c.pen(c.px(f([(-.46, -.45), (-.3, .1), (.3, .1), (.46, -.45), (-.46, -.45)])), col, w, seed=i, wob=.5); c.pen(c.px(g([(-.46, -.14), (-.4, .12), (.4, .12), (.46, -.14)])), col, w * 1.5, seed=i + 1, wob=.5)

# 5 ---------------------------------------------------------------- the receptionist: talk falls out of the receiver and piles up on his shoulder
@shot(250.3, 257.35)
def blah(c, t):
    S = sim('a2_blah'); st = t - 3.72; drop = 11 * into((t - 6.7) / .75, 2); h = spring(t - .05, .6, 7); talk = sum(math.exp(-((t - w) / .09) ** 2) for w in (.45, .7, 1.4, 1.9, 2.1, 3.05, 3.25, 3.9, 4.2, 4.4, 4.95, 5.75, 6.0, 6.2)); hp = (-5.5, .9, 3.45 + 6 * (1 - h) + drop * .7)
    c.icon(HANDSET, hp, 4.6, WH, 16, R=rot(roll=.16 + .07 * talk), seed=1); e = ease((t - 3.2) / .4)
    c.say('Hi, this is', (-7.9, 0, 1.15), .7, ease((t - .42) / .5), align='l', e=e); c.say('Sally', (-7.9, 0, -.1), 1.05, ease((t - .66) / .45), align='l', e=e)
    for i in range(S.n):
        P, R, _ = S.pose(i, st)
        if st > (.17, .47, .79)[i] - .02: P = P + (0, 0, -drop); c.cube(P, (2.3, .3, 1.15), R, WH, 14, text='blah', seed=20 + i * 9)
    if t > 5.7: c.say('How can I help?', (-5.6, 0, .75), .72, ease((t - 5.72) / .55), e=ease((t - 6.65) / .3))

# 6 ---------------------------------------------------------------- let me speak to the boss: the lift shoots up past every floor
@shot(257.55, 262.2)
def to_the_boss(c, t):
    FH, N = 2.6, 9; s = N * (ease((t - .25) / .95) if t < 1.2 else 1 + .02 * sn((t - 1.2) * 16) * math.exp(-(t - 1.2) * 5)); X, y = -5.7, 1.2; z0 = .2; X *= (D + y) / D; f = flat((X, y, 0)); hw = 3.35; pp = ease(t / .35); top = z0 + (N - s) * FH + FH * .62
    zb = max(-7., z0 - s * FH - FH * .5); zt = min(7., top); c.fill(c.px(f([(-hw, zb), (-hw, zt), (hw, zt), (hw, zb)])))
    for sx in (-1, 1): c.path(f([(sx * hw, zb), (sx * hw, zb + (zt - zb) * pp)]), WH, 15, seed=1 + sx); c.path(f([(sx * 1.2, zb), (sx * 1.2, zb + (zt - zb) * pp)]), WH, 10, seed=4 + sx)
    for i in range(N + 1):
        z = z0 + (i - s) * FH
        if not -7 < z < 7: continue
        c.path(f([(-hw, z - FH * .38), (hw, z - FH * .38)]), WH, 11, pp, seed=10 + i)
        for sx in (-1, 1): sx * 1 and c.path(f(rect(1.05, 1.15, sx * 2.27, z + .25) + rect(1.05, 1.15, sx * 2.27, z + .25)[:1]), WH, 9, pp, seed=20 + i)
    if top < 6.5: c.path(f([(-hw - .3, top), (hw + .3, top)]), WH, 17, seed=40)
    op = ease((t - 1.15) / .35); cab = rect(2.2, 2.1, 0, z0 + .1); poly(c, f, cab, GRN, 14, pp, seed=50)
    if op > 0: e = spring(t - 1.2, .5, 9); g = spring(t - 1.85, .5, 7); boss(c, (X * (D + y - .1 - 2.2 * g) / (D + y), y - .1 - 2.2 * g, z0 - .92 - 1.55 * g), 1.75 * (.7 + .3 * e) + 1.35 * g, GRN, hop=.25 * abs(sn((t - 2.55) * 7)) * math.exp(-(t - 2.55) * 2) if t > 2.55 else 0)
    if t < 1.9:
        for sx in (-1, 1): a, b = sorted((sx * (1.1 * op), sx * 1.1)); (b - a) > .06 and poly(c, flat((X, y - .12, 0)), [(a, z0 + 1.1), (b, z0 + 1.1), (b, z0 - .92), (a, z0 - .92)], GRN, 11, seed=60 + sx)
    e = spring(t - 1.2, .45, 8); t > 1.2 and c.say('BOSS', (X, y, top + .72 - 1.0 * (1 - e)), 1., cl((t - 1.2) / .25), GRN)
def boss(c, pos, s, col, hop=0.):
    x, y, z = pos; z += hop; f = flat((x, y, z), None, s); poly(c, f, [(-.36, 0), (-.34, .36), (-.16, .56), (.16, .56), (.34, .36), (.36, 0)], col, 14, seed=90); c.path(f([(-.1, .56), (0, .42), (.1, .56)]), col, 11, seed=95); poly(c, f, [(0, .42), (-.07, .32), (0, .08), (.07, .32)], col, 11, seed=96, tint=1.); poly(c, f, ring(.19) + (0, .8), col, 14, seed=97)

# 7 ---------------------------------------------------------------- a lot of calls: the tally marks are the gate, and the gate opens
@shot(264.9, 269.2)
def tally_gate(c, t):
    op = spring(t - 2.05, .55, 5.) if t > 2.05 else 0.
    for g in range(9):                                                    # small tallies, faster and faster
        t0 = .15 + 1.6 * (g / 9) ** .8; x, z = 5.6 + (g % 3) * 1.55, 3.9 - (g // 3) * 1.75; c.nofront = False
        for i in range(5): a = [(x + i * .26 - .39, .5, z + .5), (x + i * .26 - .42, .5, z - .5)] if i < 4 else [(x - .62, .5, z - .3), (x + .62, .5, z + .32)]; c.path(a, WH, 12, cl((t - t0 - i * .05) / .09), seed=g * 5 + i)
    man_y = keys(t, (1.95, -3.2), (3.5, 7.)); mz = lerp(-3.1, -2.1, seg(t, 1.95, 1.4))
    leaf = lambda s: flat((-5.5 + s * 3.25, .5, -1.9), rot(yaw=-s * 1.75 * op))
    M = lambda: t > 1.95 and man(c, (-5.5 * (D + man_y) / D, man_y, mz), 3.1, GRN, .06, t * 9, (.0, .0), 14, seed=99)
    if man_y > .5: M()
    for s in (-1, 1):
        f = leaf(s)
        for i in range(5):
            q = [(-s * (.35 + i * .82), 5.4), (-s * (.32 + i * .82), 0)] if i < 4 else [(-s * -.05, 1.1 if s < 0 else 4.2), (-s * 3.2, 4.2 if s < 0 else 1.1)]; c.path(f(q), WH, 19, ease((t - .05 - (.6 if s > 0 else 0) - i * .12) / .16), seed=60 + i + s)
    if man_y <= .5: M()

# 8 ---------------------------------------------------------------- scripts handed out to every client, free
@shot(271.15, 274.6)
def handed_out(c, t):
    X = [(-7.9, 0, -1.7), (-5.4, 0, -1.3), (-2.9, 0, -.9), (6.0, 0, -.9), (8.3, 0, -1.3)]; land = [1.36, 1.24, 1.08, 1.16, 1.3]
    for i, (P, l) in enumerate(zip(X, land)):
        P = np.array(P); e = spring(t - .06 * i - .05, .55, 9); up = ease((t - l) / .25); hop = .22 * abs(sn((t - l) * 6)) * math.exp(-max(0, t - l) * 2.2) if t > l else 0
        man(c, P + (0, 0, -3.5 * (1 - e) + hop), 2.4, WH, 0, None, (.3 + .9 * up,) * 2, 14, seed=i * 8); u = seg(t, l - .62, .62); e2 = u * u * (3 - 2 * u)
        if u > 0: a = np.array((1.2, 3.5, 1.5)); b = P + (0, -.1, 3.45 + hop); m = (a + b) / 2 + (0, 2.5, 3.6); q = bez(a, m, b, e2); s = lerp(.7, 1.75, u); col = GRN if t > l else WH; R = rot(yaw=(1 - e2) * 7, roll=(1 - e2) * 1.5 * (1 if P[0] > 0 else -1) + .05 * sn(t * 3 + i)); c.icon('page', q, s, col, 14, R=R, seed=50 + i); f = flat(q, R, s); [c.path(f([(-.2, v), (.2 - .1 * (j == 2), v)]), col, 9, seed=70 + j) for j, v in enumerate((.12, -.08, -.28))]
    if t > 1.2: c.say('FREE', (-5.4, 0, 4.2), 1.15, ease((t - 1.22) / .35), GRN)

# 9 ---------------------------------------------------------------- what to say, when to say it, get to an outcome: the script folds into a dart and hits
def basis(f, v): f = f / np.linalg.norm(f); v = v - f * (v @ f); v /= np.linalg.norm(v); return f, v, np.cross(v, f)
@shot(276.45, 283.0)
def script_dart(c, t):
    A = np.array((-5.7, 0, 1.7)); G = np.array((7.3, 2., 2.4)); C = np.array((.8, 6., 4.6)); f1, f2 = ease((t - 2.55) / .5), ease((t - 3.05) / .5); w, h = 1.6, 2.15; hit = 4.92; u = into((t - 4.3) / (hit - 4.3), 1.25); aim = ease((t - 3.45) / .55)
    r = spring(t - 3.3, .6, 8); wob = (.3 * sn((t - hit) * 16) * math.exp(-(t - hit) * 3.2)) if t > hit else 0
    if t > 3.25:
        col = GRN if t > hit else WH; Rt = rot(yaw=-.25 + wob, roll=.0)
        for i, k in enumerate((1.75, 1.12, .48)): q = flat(G, Rt)(ring(k * r)); i == 0 and c.fill(c.px(q)); c.path(q, col, 15, seed=40 + i)
    if t < 4.3: pos = A + np.array((-.5, 0, -.15)) * ease((t - 3.95) / .3) + np.array((0, 0, 4 * (1 - spring(t, .65, 7) if t < 2 else 0)))
    else: pos = bez(A + (-.5, 0, -.15), C, G + (-.5, -.4, 0), u)
    vel = bez(A, C, G, min(1, u + .02)) - bez(A, C, G, min(1, u + .02) - .02); F0, V0 = np.array((0., 0, 1)), np.array((1., 0, 0)); F1 = vel if t >= 4.3 else bez(A, C, G, .02) - A; F1 = F1 / np.linalg.norm(F1); V1 = np.array((.35, -.75, -.55)); fw, v, n = basis(F0 * (1 - aim) + F1 * aim, V0 * (1 - aim) + V1 * aim); n = -n if n[1] > 0 and aim < .2 else n
    s = lerp(1., .62, u) * lerp(1., .92, aim); phi = .5 * f2; keel = .55 * f2; p = ease((t - .1) / .5)
    P = lambda a, b, d=0.: pos + (fw * b + v * a + n * d) * s
    def half(sx):
        y1 = lerp(h, h - w, f1); y1 = lerp(y1, -h, f2); x1 = lerp(w, w * .72, f2) * sx; up = -math.tan(phi) * .5; return [P(0, h), P(x1 if f1 >= 1 else lerp(sx * w, sx * w, f1), y1, abs(x1) * up * f2), P(x1, -h, abs(x1) * up * f2), P(0, -h)]
    K = [P(0, h), P(0, -h, keel * 1.2), P(0, -h)]
    if keel > .02: c.fill(c.px(K)); c.path(K + K[:1], WH, 11, seed=60)
    for sx in (-1, 1): q = half(sx); c.fill(c.px(q)); c.path(q, WH, 14, p, seed=50 + sx)
    if f2 > .02: c.path([P(0, h), P(0, -h)], WH, 11, seed=59)
    if 0 < f1 < 1 or f1 == 1 and f2 < .5:                                      # the two folded corners
        for sx in (-1, 1): a = pi * f1; tip = P(sx * w * lerp(1, 0, .5 - .5 * cs(a)), lerp(h, h - w, .5 - .5 * cs(a)), -.8 * sn(a)); q = [P(0, h), tip, P(sx * w, h - w)]; c.fill(c.px(q)); c.path(q + q[:1], WH, 12, seed=70 + sx)
    e = f1 * 1.0
    if e < 1:
        for j in range(5): z = 1.05 - j * .62; q = [P(-1.05, z), P((1.05, .8, 1.05, .5, .9)[j], z)]; c.path(q, WH, 12, cl((t - 1.35 - j * .16) / .2) * (1 - cl(e * 2)), seed=80 + j)
    if t > hit + .1: c.say('Outcome', (7.2, 1.6, -.3), .8, ease((t - hit - .05) / .4), GRN)

# 10 --------------------------------------------------------------- scripts are a guideline: the page unrolls into a road, every marker gets touched
ROAD = curve([(-10.8, -1.5, -2.1), (-7.4, -.8, -1.0), (-3.6, .8, .7), (.8, 3.2, 2.0), (5.2, 2.6, .9), (7.9, .9, 1.2), (10.6, .3, 1.9)], 240)
def road(u): x = cl(u) * (len(ROAD) - 1); i = min(int(x), len(ROAD) - 2); return ROAD[i] + (ROAD[i + 1] - ROAD[i]) * (x - i)
@shot(283.5, 290.9)
def guideline(c, t):
    X = np.array((-.12, .72, .62)) * 1.05; go = ease((t - .1) / 1.7); n = max(2, int(go * 239)); L = ROAD[:n]; c.fill(np.r_[c.px(L + X), c.px(L - X)[::-1]]); c.path(L + X, WH, 14, seed=1); c.path(L - X, WH, 14, seed=2)
    for i in range(1, 27):                                                # lines of writing on the page
        u = i / 27
        if u < go - .02: a, b = road(u), road(u + .022); [c.path([a + X * k, b + X * k], WH, 8, seed=100 + i * 3 + j) for j, k in enumerate((.45, -.45))]
    if go < .995: r = 1.0 - .55 * go; q = np.linspace(0, 5 * pi, 60); o = road(go); sp = np.c_[np.cos(q) * r * (1 - q / 24), 0 * q, np.sin(q) * r * (1 - q / 24)] + o + (0, 0, r); c.fill(c.px(np.array([(cs(a) * r, 0, sn(a) * r) for a in np.linspace(0, 2 * pi, 30)]) + o + (0, 0, r) + X)); c.path(sp + X, WH, 12, seed=3); c.path(sp - X, WH, 14, seed=4); c.path([o + X + (r, 0, r), o - X + (r, 0, r)], WH, 10, seed=5)
    U = [.13, .24, .345, .70, .83]; T = [2.75, 3.45, 4.3, 5.6, 6.35]; m = U[0]; hz = 0.
    for i, (u, tt) in enumerate(zip(U, T)):
        e = spring(t - 1.5 - i * .12, .55, 9); col = GRN if t > tt else WH; k = e * (1 + .3 * math.exp(-(t - tt) * 5) * (t > tt)); o = road(u); q = np.array([o + X * v * .55 * k + np.array((1, 0, .25)) * x * .62 * k for x, v in ring(1.)]) if e > .01 else None
        if q is not None and i < 4: c.fill(c.px(q), mix(CARD, col, .3 if t > tt else 0)); c.path(q, col, 14, seed=30 + i)
    ti = [2.2] + T
    for i in range(5):
        a, b = (T[i] - .5, T[i])
        if t >= a: f = seg(t, a, b - a); u0 = U[i - 1] if i else .02; m = lerp(u0, U[i], f * f * (3 - 2 * f)); hz = 4 * f * (1 - f) * (1.1 if i else .5)
    if t > T[0] - .5: man(c, road(m) + (0, 0, hz + (.3 * abs(sn((t - T[4]) * 6)) * math.exp(-(t - T[4]) * 2) if t > T[4] else 0)), 2.1, GRN if t > T[4] else WH, .0 + .12 * (hz > .05), None, (.9, .9) if hz > .05 or t > T[4] else (-.4, -.4), 14, seed=60)
    o = road(.91); e = spring(t - 1.9, .5, 8); col = GRN if t > T[4] else WH; c.path([o, o + (0, 0, 2.9 * e)], col, 14, seed=70) if e > .01 else None; e > .5 and poly(c, lambda q: np.array([o + (u, 0, v) for u, v in q]), [(0, 2.9 * e), (-1.35, 2.45 * e + .1 * sn(t * 4)), (0, 2.0 * e)], col, 14, seed=71, tint=1. if t > T[4] else 0)

# 11 --------------------------------------------------------------- a little bit of money lands on his shoulders, then he spends it
@shot(297.05, 304.75)
def little_money(c, t):
    S = sim('a2_coins')
    for i in range(S.n):
        P, R, _ = S.pose(i, t)
        if t > 6.5: g = t - 6.5; P = P + np.array((-3. if P[0] < 0 else 3., 0, -1.6)) * g * g * (.6 + .12 * i)
        if -9 < P[2] < 6.6: c.coin(P, .66, .2, R, GRN, 13, seed=i * 3)

# the machine: a box with a hopper, a window with a turning gear and one button
def machine(c, pos, k=1., gear=0., press=0., sq=0., col=WH, p=1., mouth=0.):
    x, y, z = pos; sx, sz = k * (1 + .12 * sq), k * (1 - .16 * sq); w, d, h = 4.4 * sx, 2.4, 2.7 * sz; zb = z; m = np.array((x, y, zb + h / 2)); R = rot(yaw=.16); f = lambda q: np.array([(u * sx, -d / 2 - .02, v * sz + 0) for u, v in q]) @ R.T + (x, y, zb)
    c.solid(np.array([(a * w / 2, b * d / 2, e * h / 2) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]) @ R.T + m, CUBE[1], col, 15, p, seed=1)
    T = lambda a, b, zz: np.array((a * sx, b, zz)) @ R.T + (x, y, zb + h); hp = [T(-.75, -.6, 0), T(-1.6, -.9, 1.25 * k), T(1.6, -.9, 1.25 * k), T(.75, -.6, 0)]; bk = [T(-1.55, 1.1, 1.15 * k), T(1.55, 1.1, 1.15 * k)]; rim = [hp[1], bk[0], bk[1], hp[2]]; 0
    yield
    c.fill(c.px(hp)); c.path(hp + hp[:1], col, 14, p, seed=22); lip = [hp[1] + (-.25, 0, 0), hp[2] + (.25, 0, 0)]; c.path(lip, col, 19, p, seed=26); g = f(ring(.72) + (-1.05, 1.5)); c.path(g, col, 12, p, seed=24)
    for i in range(6): a = gear + i * pi / 3; c.path(f([(-1.05 + cs(a) * .2, 1.5 + sn(a) * .2), (-1.05 + cs(a) * .56, 1.5 + sn(a) * .56)]), col, 12, p, seed=30 + i)
    b = f(ring(.42 * (1 - .22 * press)) + (1.05, 1.75)); c.fill(c.px(b), mix(CARD, GRN, .55 if press > .3 else .18)); c.path(b, GRN, 14, p, seed=40); s = [(-1.5, .42), (1.5, .42)]; q = f([(-1.35, .5 + .12 * mouth), (1.35, .5 + .12 * mouth), (1.35, .3 - .12 * mouth), (-1.35, .3 - .12 * mouth)]); c.fill(c.px(q), (6, 5, 4)); c.path(np.r_[q, q[:1]], col, 11, p, seed=42)
def website(c, pos, k, R, t, TT=0.):
    f = flat(pos, R, k); poly(c, f, rect(4.3, 2.7), WH, 14, seed=1); c.path(f([(-2.15, .72), (2.15, .72)]), WH, 11, seed=5); [c.path(f(ring(.1, 10) + (-1.8 + i * .34, 1.03)), WH, 9, seed=6 + i) for i in range(3)]; (t <= 0 and TT % .9 < .5 and c.path(f([(-1.6, .1), (-1.6, -.85)]), GRN, 13, seed=9)); c.words('.com', c.px(f([(-1.7, .5), (1.7, .5), (1.7, -1.15), (-1.7, -1.15)])), t, GRN, fit=True)
def nametag(c, pos, k, R, a, b):
    f = flat(pos, R, k); poly(c, f, rect(4.3, 1.9), WH, 14, seed=11); c.path(f(ring(.27) + (-1.45, .32)), WH, 12, seed=15); c.path(f([(-1.95, -.6), (-1.85, -.2), (-1.45, -.05), (-1.05, -.2), (-.95, -.6)]), WH, 12, seed=16)
    for s, q, v in (('first name', a, .42), ('last name', b, -.42)): c.words(s, c.px(f([(-.65, v + .4), (1.95, v + .4), (1.95, v - .4), (-.65, v - .4)])), q, WH, fit=True)

# 12 --------------------------------------------------------------- the website and the owner's name go into the machine
@shot(310.75, 322.3)
def feed_it(c, t):
    A, B = np.array((7., 0, 3.35)), np.array((7., 0, .75)); M = np.array((-5.6, 1., -.9)); inn = M + (0, .4, 3.6); e1, e2 = ease((t - .9) / .8), ease((t - 6.15) / .8); e3 = spring(t - 8.85, .55, 7); g1, g2 = seg(t, 9.55, .8), seg(t, 9.85, .8); gulp = sum(math.exp(-max(0, t - k) * 5) * sn((t - k) * 18) * (t > k) for k in (10.33, 10.63))
    def fly(P, g): u = g * g * (3 - 2 * g); return bez(P, (0, 5., 7.4), inn + (0, 0, -.3 * into(g, 6)), u), lerp(1., .5, u) * (1 - .6 * into(g, 7)), rot(yaw=u * 5.2, roll=-.5 * sn(pi * g))
    m = machine(c, M + (0, 0, 7 * (1 - e3)), 1., t * (1.2 if t < 10.3 else 5), 0, .9 * gulp + .0, WH) if t > 8.85 else iter([0]); next(m)
    if e1 > 0 and g1 < 1: p, k, R = fly(A + (0, 0, .07 * sn(t * 1.6)), g1) if g1 > 0 else (bez((0, 6, 3), (4, 7, 4), A + (0, 0, .07 * sn(t * 1.6)), e1), lerp(.4, 1, e1), rot(yaw=(1 - e1) * 3 + .06 * sn(t * 1.3))); website(c, p, k * .98, R, ease((t - 4.0) / .4), t)
    if e2 > 0 and g2 < 1: p, k, R = fly(B + (0, 0, .07 * sn(t * 1.6 + 1)), g2) if g2 > 0 else (bez((0, 6, 1), (4, 7, 2), B + (0, 0, .07 * sn(t * 1.6 + 1)), e2), lerp(.4, 1, e2), rot(yaw=(1 - e2) * 3 + .06 * sn(t * 1.3 + 1))); nametag(c, p, k * .98, R, ease((t - 6.95) / .4), ease((t - 7.95) / .4))
    next(m, None)

# 13 --------------------------------------------------------------- free credits stack up; every contact costs one token
@shot(322.95, 329.6)
def tokens(c, t):
    N = 12; tk = {3 + 0: 0}; go = [4.05, 4.7, 5.15]; Rf = rot(pitch=1.2); X = (-7.0, -4.2); out_i = [N - 1, N - 2, N - 3]
    for i in range(N):
        s = i % 2; lv = i // 2; t0 = .2 + i * .1; g = t - t0
        if g <= 0: continue
        if i in out_i and t > go[out_i.index(i)]: continue
        fall = min(1., (g / .38)) ** 2; b = 0 if g < .38 else .16 * abs(sn((g - .38) * 13)) * math.exp(-(g - .38) * 7); c.coin((X[s] + .08 * sn(i * 2.4), .5, lerp(7.5, -1.35 + lv * .52, fall) + b), 1.12, .44, Rf, GRN, 13, text=None, seed=i * 3)
    if t > 2.1: c.say('FREE', (-5.6, .4, 3.5), 1.35, ease((t - 2.12) / .4), GRN)
    for j, (g0, i) in enumerate(zip(go, out_i)):
        u = seg(t, g0, .75); e = u * u * (3 - 2 * u); B = np.array(((6.1, 8.15, 6.1)[j], 0, (3.7, 2.1, .7)[j]))
        if u <= 0: continue
        A = np.array((X[i % 2], .5, -1.35 + (i // 2) * .52)); P = bez(A, (.8, 6, 7.5), B, e); a = e * 3 * pi; R = rot(yaw=a)
        if e < .84: c.coin(P, lerp(1.12, 1.15, e), .3, R @ rot(pitch=1.2 * (1 - cl(u * 4))), GRN, 13, text=None, seed=40 + j * 3)
        else: k = (cs((1 - e) / .16 * pi / 2)); r = 1.15; q = np.array([(x * k, 0, z) for x, z in ring(r)]) + P; c.fill(c.px(q)); c.path(q, GRN, 14, seed=50 + j); c.icon('person', P + (0, -.05, -.05), 1.5, WH, 13, R=np.diag([max(k, .05), 1, 1]), paper=False, seed=60 + j * 4)

# 14 --------------------------------------------------------------- hit search, boom: it scrapes, two emails drop out, and sometimes the number
@shot(333.05, 346.5)
def boom(c, t):
    M = np.array((-5.5, 1., 1.0)); e0 = spring(t + .12, .6, 9); press = keys(t, (.3, 0.), (.48, 1.), (.62, 1.), (.85, 0.)); run = cl((t - .5) * 3) * (1 - cl((t - 6.6) * 3)); sh = run * sn(t * 34) * .035; ev = [(1.52, 1.), (7.05, .7), (9.35, .4), (12., 1.)]; sq = sum(a * math.exp(-(t - k) * 5) * sn((t - k) * 20 + .5) for k, a in ev if t > k) + .45 * run * sn(t * 9) * .4
    cough = [11.15, 11.55]; sq += sum(.6 * math.exp(-(t - k) * 9) * sn((t - k) * 24) for k in cough if t > k); mouth = max([0.] + [math.exp(-((t - k) / .16) ** 2) for k in (1.6, 7.1, 11.2, 11.6, 12.05)])
    m = machine(c, M + (sh, 0, 6 * (1 - e0) + .9 * abs(sn((t - 1.5) * 7)) * math.exp(-(t - 1.5) * 3.2) * (t > 1.5)), 1., t * .4 + run * 0 + 7 * min(max(t - .5, 0), 6.1), press, .8 * sq, mouth=mouth); next(m)
    for i in range(12):                                                   # scraping: pages come out of the depth of the room into the hopper
        u = seg(t, 2.5 + i * .3, 1.2); e = u * u * (3 - 2 * u)
        if 0 < u < 1: A = np.array((13.2 + (i * 1.7) % 2.6, 7, 6.8 - (i * 2.3) % 4.6)); P = bez(A, (1., 7, 9.0 - i % 3), M + (0, .4, 3.8 - .5 * into(u, 8)), e); c.icon('page', P, lerp(2.3, 1.2, u) * (1 - .5 * into(u, 9)), WH, 13, R=rot(yaw=(1 - u) * 6 + i, roll=.4 * sn(i + u * 5)), seed=50 + i)
    next(m, None)
    sp = ease((t - 8.25) / .45); pop = seg(t, 7.02, .5); e = spring(t - 7.02, .5, 8)
    if pop > 0:
        for s, lab, tl in ((-1, 'personal', 8.5), (1, 'work', 9.4)):
            if s > 0 and sp <= 0: continue
            P = np.array((-5.5 + s * 2.55 * sp, -.4, 1.4 - 2.0 * e)); r = s * .1 * sn(pi * sp); c.icon('envelope', P, lerp(1.1, lerp(2.5, 1.95, sp), cl(e)), GRN if t > tl else WH, 15, R=rot(roll=r), seed=70 + s * 6); t > tl and c.say(lab, P + (0, 0, -1.12), .58, ease((t - tl) / .35), GRN)
    if t > 11.98: e = spring(t - 12., .42, 8); c.icon('phone', (-5.5, -1.2, 1.2 - 1.75 * e), .7 + 1.5 * e, GRN, 15, R=rot(roll=.16 * sn((t - 12) * 34) * math.exp(-max(0, t - 12.2) * 1.6)), seed=90)

# 15 --------------------------------------------------------------- it does not matter which way: three tracks, one cup
@shot(362.8, 370.6)
def any_track(c, t):
    S = sim('a2_marbles'); J = json.load(open(LF + '/sims/a2_marbles.json')); x0, x1, z0, z1 = J['CUP']; yy = .5; land = 6.76; got = t > land; col = GRN if got else WH; k = .05 * sn((t - land) * 24) * math.exp(-(t - land) * 5) if got else 0
    for i, (a, b, x, z) in enumerate(J['R']): c.path([(a, yy, b), (x, yy, z)], WH, 17, ease((t - .1 * i) / .5), seed=i)
    for i in range(3):
        P, R, _ = S.pose(i, t)
        if t > (0, .28, 2.74)[i] and P[2] < 6: q = np.array([(x, 0, z) for x, z in ring(.46)]) + P; c.fill(c.px(q), mix(CARD, GRN, .3)); c.path(q, GRN, 14, seed=20 + i); a = R @ np.array((0, 0, .3)); a[1] = 0; c.path([P - a, P + a], GRN, 9, seed=30 + i)
    c.path([(x0 - .25, yy, z1), (x0 + k, yy, z0), (x1 + k, yy, z0), (x1 + .25, yy, z1)], col, 20, ease((t - .3) / .6), seed=40)
    if got: c.icon('tick', (-5.2, yy, .55), 1.7 * spring(t - land - .05, .5, 9), GRN, 20, 1., seed=44)

# 16 --------------------------------------------------------------- Apollo pulls the companies, the founders and the CEOs out of the room
@shot(372.0, 382.0)
def apollo(c, t):
    e = spring(t - .1, .6, 8); hits = [4.75, 5.0, 5.3, 6.75, 8.65]; kick = sum(.09 * math.exp(-(t - h) * 7) * sn((t - h) * 30) for h in hits if t > h); M = np.array((-7.7 - 6 * (1 - e) - kick, .2, 1.0)); c.icon(MAGNET, M, 3.5, WH, 16, R=rot(roll=pi / 2 + (.16 * (1 - ease((t - 3.4) / .6)) + .015) * sn(t * 2.6)), seed=1); pull = cl((t - 3.2) * 2)
    c.say('Apollo', (-5.6, 0, 4.05), 1.3, ease((t - .22) / .5), GRN)
    T = [(-5.35, 1.95), (-3.55, 1.7), (-5.35, .0), (-3.7, -.35), (-2.75, 1.0)]; T = [(-5.3, 2.05), (-3.5, 2.0), (-5.3, .1), (-3.5, .1), (-4.4, -1.55)]
    for i, (h, (x, z)) in enumerate(zip(hits, T)):
        u = seg(t, h - 1.25, 1.25); g = into(u, 2.2); B = np.array((x - kick, 0, z)); A = np.array((17. + i % 2 * 4, 22., 5. - (i * 2.7) % 7))
        if u <= 0: continue
        P = bez(A, (1.5, 9., 3.2 - i % 3), B, g) + (0, 0, .05 * sn(t * 2 + i) * (u >= 1)); R = rot(roll=.7 * sn(u * 4 + i) * (1 - g), yaw=(1 - g) * 1.6); j = .05 * sn((t - h) * 30) * math.exp(-(t - h) * 7) if u >= 1 else 0; P = P + (j, 0, 0)
        if i < 3: c.icon('shop', P, 1.5, WH, 15, R=R, seed=20 + i * 6)
        elif i == 3: c.icon('person', P, 1.6, GRN, 15, R=R, seed=50)
        else: boss(c, P + (0, 0, -.75), 1.6, GRN)

# 17 --------------------------------------------------------------- particularly the number: a keypad builds itself; the email gets flicked away
@shot(399.15, 408.4)
def the_number(c, t):
    S = sim('a2_keys'); st = t + .55; full = 1.78; gr = t > 5.8; ks = '123456789*0#'; idx = []
    for i in range(12):
        P, R, _ = S.pose(i, st); hit = math.exp(-(t - 5.83 - .025 * i) * 5) * sn((t - 5.83 - .025 * i) * 14) if t > 5.83 + .025 * i else 0; pr = max([0.] + [math.exp(-((t - 7.45 - n * .13) / .05) ** 2) for n in range(9) if (n * 5 + 3) % 12 == i]); col = GRN if t > 5.8 + .025 * i else WH; idx.append((P, (lambda P=P, R=R, col=col, i=i, hit=hit, pr=pr: c.cube(P + np.array((0, -.6 * hit + .5 * pr, 0)), (1.4 * (1 - .12 * pr), .5, 1.4 * (1 - .12 * pr)), R, col, 14, text=ks[i], seed=i * 9, tint=.9 * pr))))
    c.sort(idx); a = spring(t - 3.6, .6, 8); u = max(0, t - 4.62)
    if t > 3.6 and u < 1.5: c.icon('envelope', (7.2 + 5 * u, 0, 3.3 + 4 * (1 - a) + 4 * u - 13 * u * u), 2.5, RED if u > 0 else WH, 15, R=rot(roll=5 * u + .05 * sn(t * 2)), seed=130)

# 18 --------------------------------------------------------------- the squeaky wheel gets the grease
@shot(410.3, 417.9)
def squeaky_wheel(c, t):
    hit = 2.2; ok = ease((t - hit) / .5); bad = 1 - ok; r = 2.25; roll_t = max(0., t - 4.35); s = 3.6 * roll_t ** 2 / (1 + .32 * roll_t) if roll_t else 0.; e = spring(t - .02, .6, 8)
    a0 = -(1.1 * t + .34 * sn(t * 9) * bad); ang = -(1.1 * min(t, hit) + .34 * sn(min(t, hit) * 9) * math.exp(-max(0, t - hit) * 3)) - 5.5 * max(0, t - hit) * ease((t - hit) / .7) - s / r * .4; wob = bad * (.33 * sn(t * 8) + .1 * sn(t * 21)); col = GRN if t > hit + .08 else WH; lift = ease((t - 3.95) / .5)
    X = np.array((-5.4 + s * 1.0, .6 + min(3.2, s * .45), -.1 - .0 * s + (9 * (1 - e) if t < 1.5 else 0))); R = rot(yaw=wob, roll=wob * .35); f = flat(X, R @ rot(roll=0), r)
    g = lambda q: f(np.asarray(q) @ np.array([[cs(ang), sn(ang)], [-sn(ang), cs(ang)]]))
    fk = np.array((-5.4 + .2 * wob, .3, 0 + (9 * (1 - e) if t < 1.5 else 0) + 8 * lift)); [c.path([fk + (sx * .28, 0, -.1), fk + (sx * .55, 0, 2.75), fk + (0, 0, 3.0), fk + (0, 0, 5.8)], WH, 14, seed=12 + sx) for sx in (-1, 1)] if lift < 1 else None
    q = f(ring(1., 44)); c.fill(c.px(q)); c.path(np.r_[q[int(0):], q[:1]], col, 19, seed=1); c.path(f(ring(.84, 40)), col, 12, seed=2)
    for i in range(6): a = i * pi / 3; c.path(g([(cs(a) * .16, sn(a) * .16), (cs(a) * .84, sn(a) * .84)]), col, 14, seed=5 + i)
    hub = f(ring(.16)); c.fill(c.px(hub), mix(CARD, col, .3)); c.path(hub, col, 14, seed=3); 0
    if t < hit:                                                            # little squeaks at the rim, in time with the wobble
        for sx in (-1, 1): k = cl(abs(sn(t * 8 + (sx > 0) * 1.5)) * 1.6 - .5); [c.path([X + (sx * (2.75 + .0), 0, z0), X + (sx * (2.75 + .6), 0, z0 * 1.5)], RED, 13, k, seed=30 + j) for j, z0 in enumerate((.55, 0, -.55))]
    u = (t - 1.55) / (hit - 1.55); top = np.array((-3.6, -.5, 5.6))
    cz = 1 - ease((t - .95) / .4) + ease((t - 2.5) / .5)
    if .9 < t < 3.05: o = np.array((-3.55, -.6, 3.35 + 4.5 * cz)); h = rot(roll=-.5 * ease((t - 1.25) / .3)); cf = flat(o, h, 1.); poly(c, cf, [(.25, .8), (1.1, .8), (1.6, -.7), (-.25, -.7)], GRN, 14, seed=40); poly(c, cf, [(-.02, .1), (-1.5, .95), (-1.5, .75), (-.18, -.4)], GRN, 13, seed=45)
    if 0 < u < 1: z = lerp(2.9, .1, u * u); x = lerp(-5.05, -5.4, u); d = [(.0, .5), (-.24, .0), (-.2, -.2), (0, -.32), (.2, -.2), (.24, .0)]; poly(c, flat((x, -.7, z), None, .95), d, GRN, 13, seed=50, tint=1.2)

push(213.2, 220.4, 1.06); push(238.3, 242.6, 1.06); push(292.2, 296.2, 1.05); push(347.6, 361.6, 1.09, 2.5); push(384.2, 397.8, 1.08, 2.5)
