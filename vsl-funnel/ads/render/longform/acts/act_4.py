"""Act 4 (670-895 s): getting organised, the first yes, and the two principles. Scenes use absolute timeline seconds T."""
import functools
from motion import *
def scene(a, b, **k):
    def d(f): g = functools.wraps(f)(lambda c, t: f(c, t + a)); shot(a, b, **k)(g); return f
    return d
gone = lambda T, a, d=.4: ease((T - a) / d)
def panel(c, x, z, y, w, h, yaw, col=WH, hinge=-1, p=1., seed=0, tint=0.):
    """a door leaf swinging on its left (-1) or right (1) edge"""
    R = rot(yaw=yaw); o = np.array((x + hinge * w / 2, y, z)); P = [o + R @ np.array((-hinge * a * w, 0, b * h)) for a, b in ((0, .5), (1, .5), (1, -.5), (0, -.5))]; q = c.px(P); c.fill(q, mix(CARD, col, tint * .35)); c.outline(q, col, 13 * c.scale((x, y, z)), p, seed); k = o + R @ np.array((-hinge * .84 * w, 0, 0)); c.path([k + (0, 0, .07 * h), k - (0, 0, .04 * h)], col, 13, p)

@scene(683.1, 694.8)
def half_and_half(c, T):
    """notes: one half planned in neat lines, the other half breaks loose as a freestyle scribble"""
    e = gone(T, 694.3); s = spring(T - 683.1, .6, 7); pos = np.array((-6.3, 0, 1.3 + 9 * (1 - s) + 8 * into((T - 694.1) / .7))); R = rot(roll=.5 * (1 - s) + .05 * math.sin(T * 1.6), yaw=-.18)
    c.icon('page', pos, 4.6, WH, 12, 1, R, seed=3); L = lambda u, v: pos + R @ np.array((u, -.02, v))
    for i in range(5): c.path([L(-1.25, 1.35 - i * .36), L(.15 + (.75 if i > 1 else 0) - .25 * (i == 4), 1.35 - i * .36)], GRN, 11, out((T - 692.3 - i * .13) / .4), seed=i)
    n = 260; a = np.linspace(0, 1, n); x = -1.1 + a * 13.6; loop = 1.05 * np.minimum(1, a * 3) * np.sin(a * 46); z = -1.15 + .55 * np.minimum(1, a * 4) * np.cos(a * 46) + a * 2.4 + .35 * np.sin(a * 9); y = 4.5 * np.sin(np.clip(a * 1.15, 0, 1) * math.pi); sc = [pos + (u + l * .5, w, v) for u, l, w, v in zip(x, loop, y, z)]
    c.path(sc, WH, 11, ease((T - 685.3) / 5.2), ease((T - 692.0) / 1.5))
    c.say('Freestyle', (6.6, 0, 3.1), .7, seg(T, 686.1, .7), WH, rot(yaw=.2, roll=-.06), e=gone(T, 693.9)); c.say('Planned', (6.6, 0, 2.0), .7, seg(T, 692.8, .6), GRN, rot(yaw=.2), e=gone(T, 694.2))

@scene(702.6, 713.4)
def four_fields(c, T):
    """name, number, email, company land one by one, then slide behind him into a sheet"""
    F4 = [('Name', 'person', 705.25), ('Number', 'phone', 706.1), ('Email', 'envelope', 706.9), ('Company', 'shop', 707.7)]; go = 709.5; ex = 9 * into((T - 712.6) / .7)
    g = ease((T - 709.0) / .9)
    if g > 0:
        X, Zs = (4.05, 8.75), np.linspace(3.35, -.65, 5)
        for z in Zs: c.path([(X[0], 0, z - ex), (X[1], 0, z - ex)], WH, 11, g)
        for x in (*X, 5.25): c.path([(x, 0, Zs[0] - ex), (x, 0, Zs[-1] - ex)], WH, 11, g)
    J = []
    for i, (w, ic, on) in enumerate(F4):
        if T < on - .35: continue
        fall = spring(T - on + .12, .55, 13); a = np.array((-6.2, 0, 3.3 - i * 1.2 + 6 * (1 - fall))); b = np.array((6.4, 0, 2.85 - i * 1. - ex)); u = ease((T - go - .22 * i) / 1.15); p = bez(a, (0, 11, 3.4 - i * .5), b, u); r = (1 - fall) * .5 * (-1) ** i; k = lerp(1, .8, u)
        def f(p=p, w=w, ic=ic, r=r, k=k, u=u, i=i): c.cube(p, (4.2 * k, .35, 1.02 * k), rot(yaw=u * 2 * math.pi, roll=r), mix(WH, GRN, ease(u * 4 - 3)), 12, seed=i * 40); (u < .2 or u > .8) and (c.icon(ic, p + (-1.5 * k, -.25, 0), .62 * k, GRN, 10, paper=False, seed=i), c.say(w, p + (-.95 * k, -.25, 0), .5 * k, 1, WH, align='l'))
        J.append((p, f))
    c.sort(J)

@scene(721.6, 732.2)
def ai_sorts(c, T):
    """loose contact cards drift about the room, then sort themselves into rows (a collapse played backwards)"""
    B = sim('a4_sort'); t = T - 723.4; done = 730.6; out_ = into((T - 731.5) / .7) * 12; J = []
    for i in range(B.n):
        P, R, _ = B.pose(i, max(0, t)); a = ease((T - 721.6 - .03 * i) / .6); w = max(0, -t); P = P + np.array((0, 0, .25 * math.sin(T * 1.3 + i) * (1 if t < 0 else max(0, 1 - t)))) + np.array((0, 0, 6 * (1 - a) + (out_ * (1 if i % 2 else -1)))); g = ease((T - done - .035 * i) / .25)
        def f(P=P, R=R, g=g, i=i):
            c.cube(P, (1.62, .1, 1.), R, mix(WH, GRN, g), 11, seed=i * 17, tint=g * .5); fr = R @ np.array((0, -1, 0))
            if fr[1] < -.2: L = lambda u, v: P + R @ np.array((u, -.07, v)); c.path([L(-.18, .2), (L(.6, .2))], WH, 8); c.path([L(-.18, -.05), L(.45, -.05)], WH, 8); c.path([L(-.48 + .16 * math.cos(k), .08 + .16 * math.sin(k)) for k in np.linspace(0, 6.3, 12)], mix(WH, GRN, g), 8)
        J.append((P, f))
    c.sort(J)

@scene(736.6, 742.6)
def tug(c, T):
    """negotiate: a line between two sides, the knot slides back and forth behind his head"""
    a = out((T - 736.6) / .7); e = into((T - 742.0) / .55); k = keys(T, (736.7, 0.), (737.5, -4.6), (738.6, 5.), (739.8, -5.), (740.9, 5.2), (741.9, 4.4)); z = 1.3
    A, B = np.array((-7.7, 0, z - 9 * (1 - a) - 9 * e)), np.array((7.7, 0, z - 9 * (1 - a) - 9 * e)); bow = lambda x: np.array((x, 3.2 * (1 - (x / 7.7) ** 2), z + .18 * math.sin(x * 1.4 + T * 9) * (1 - (x / 7.7) ** 2) - 9 * (1 - a) - 9 * e))
    c.path([bow(x) for x in np.linspace(-7.4, 7.4, 50)], WH, 13); c.icon('person', A + (-.1 + .25 * max(0, -k / 5), 0, 0), 2.5, GRN, 13, 1, rot(roll=.16 * (k < 0) - .04), seed=1); c.icon('shop', B - (.25 * max(0, k / 5), 0, 0), 2.4, WH, 13, 1, rot(roll=-.12 * (k > 0)), seed=9); p = bow(k); c.path([p + (0, -.05, .55), p - (0, .05, .55)], RED, 22)

@scene(751.4, 762.4)
def the_key(c, T):
    """the first question is the key: it is written, turns into a key, and the lock springs open"""
    ex = into((T - 761.6) / .7) * 9
    for i, (w, on) in enumerate((('Have you ever', 757.4), ('thought about', 758.0), ('selling?', 758.9))): c.say(w, (-8.6, 0, 3.2 - i * 1.05 - ex), .78, seg(T, on - .1, .55), GRN if i == 2 else WH, rot(yaw=-.12), align='l')
    s = spring(T - 751.5, .6, 8); op = spring(T - 760.1, .45, 13); L = np.array((6.5, 0, 1.0 + 8 * (1 - s) - ex)); col = mix(WH, GRN, ease((T - 760.05) / .25)); c.glow(L, 4, GRN, .32 * ease((T - 760.05) / .5) * (1 - ease((T - 761.5) / .6)))
    sh = [L + rot(yaw=op * .5) @ np.array((u, 0, v + .62 * op)) for u, v in [(-.72, .55), (-.72, 1.3), (-.6, 1.75), (-.3, 2.02), (0, 2.1), (.3, 2.02), (.6, 1.75), (.72, 1.3), (.72, .55 + .55 * op)]]; c.path(sh, col, 20); c.cube(L + (0, 0, -.5), (2.7, .8, 2.1), rot(yaw=.2 * math.sin(T * 1.1)), col, 14, tint=.5 * op, seed=4)
    c.path([L + (0, -.5, -.25), L + (0, -.5, -.8)], col, 22)
    u = ease((T - 754.4) / 1.2); v = into((T - 759.35) / .35, 2); tw = ease((T - 759.8) / .28) * math.pi / 2; K = bez((-6.4, -.4, -7), (-6.2, -.4, 3.), (3.6, -.6, .55), u) * (1 - v) + (L + (-1.05, -.7, -.5)) * v + np.array((0, 0, .12 * math.sin(T * 2.2) * u * (1 - v)))
    if T > 754.3 and T < 761.7: R = rot(pitch=tw, roll=.25 * math.sin(T * 1.7) * (1 - v) - .5 * (1 - u)); c.icon([[(-1.2 + .42 * math.cos(a), .42 * math.sin(a)) for a in np.linspace(0, -6.3, 20)], [(-.78, 0), (1.05, 0)], [(.62, 0), (.62, -.32)], [(.92, 0), (.92, -.38)]], K, 1.15, GRN, 17, R=R, seed=2)

@scene(778.6, 785.4)
def everyone_thought(c, T):
    """what owner hasn't thought about it: little thought bubbles pop up over a row of owners, one after the other"""
    J = []
    for i in range(8):
        x = (-8.6, -6.9, -5.2, -3.6, 3.6, 5.2, 6.9, 8.6)[i]; y = (0, .8, 1.6, 2.6, 2.6, 1.6, .8, 0)[i]; s = spring(T - 778.7 - .09 * i, .6, 9); q = spring(T - 780.3 - .28 * abs(i - 3.5) - .1 * (i % 2), .5, 10); d = 8 * into((T - 784.7 - .03 * i) / .6)
        def f(x=x, y=y, s=s, q=q, d=d, i=i):
            c.icon('person', (x, y, -1.05 - 6 * (1 - s) - d), 1.9, WH, 12, seed=i * 9)
            if q > .03: b = np.array((x, y, 1.5 + .1 * math.sin(T * 2 + i) + d * 1.3)); c.icon('ring', b, 1.35 * q, GRN, 12, seed=i); c.icon('shop', b, .72 * q, GRN, 9, paper=False, seed=i + 3); c.icon('ring', b - (.35, 0, .98 * q), .22 * q, GRN, 9, seed=i)
        J.append(((x, y, 0), f))
    c.sort(J)

@scene(791.3, 797.6)
def doors_say_yes(c, T):
    """most owners say yes: a street of doors swings open in a wave, green light behind them"""
    J = []; c.glow((-6, 4, .4), 5, GRN, .22 * ease((T - 792.6) / .8) * (1 - ease((T - 797) / .5))); c.glow((6, 4, .4), 5, GRN, .22 * ease((T - 793.4) / .8) * (1 - ease((T - 797) / .5)))
    for r in range(4):
        for i, x in enumerate((-9.4, -7.2, -5.0, 5.0, 7.2, 9.4)):
            y = r * 4.2; k = r * 6 + i; no = k in (4, 13, 20); s = ease((T - 791.3 - .05 * r - .04 * i) / .55); o = spring(T - 792.5 - .16 * r - .13 * i, .5, 7) * (not no); x_ = x * (1 + r * .13)
            def f(x_=x_, y=y, s=s, o=o, i=i, k=k):
                q = c.px([(x_ - .75, y, 1.9 * s - .9), (x_ + .75, y, 1.9 * s - .9), (x_ + .75, y, -1.5), (x_ - .75, y, -1.5)]); c.fill(q, mix(CARD, GRN, .4 * min(1, max(0, o)))); c.outline(q, mix(WH, GRN, cl(o)), 12 * c.scale((x_, y, 0)), 1, k); s > .9 and panel(c, x_, -.25, y - .05, 1.5, 2.5, -1.9 * o * (1 if i < 3 else -1), WH, -1 if i < 3 else 1, 1, k * 5)
            J.append(((x_, y, 0), f))
    c.sort(J); c.say('Most say yes', (-6.3, 0, 4.2), .85, seg(T, 792.4, .7), GRN, e=gone(T, 797.1))

@scene(798.1, 804.6)
def first_domino(c, T):
    """get the yes first: a green YES block tips the first domino and each one topples a bigger one"""
    B = sim('a4_domino'); hs = [1.25 * 1.17 ** i for i in range(9)]; t = T - 798.2; e = 9 * into((T - 804.0) / .6); J = []
    for i in range(B.n):
        P, R, _ = B.pose(i, t); P = P - (0, 0, e + (0 if not i else 7 * (1 - ease((T - 798.1 - .04 * i) / .5)))); hit = i and np.arccos(np.clip(R[2, 2], -1, 1)) > .12
        J.append((P, (lambda P=P, R=R: c.cube(P, (2.3, .9, 1.3), R, GRN, 15, text='YES', tint=.5)) if i == 0 else (lambda P=P, R=R, h=hs[i - 1], hit=hit, i=i: c.cube(P, (h * .2, h * .62, h), R, GRN if hit else WH, 13, seed=i * 13, tint=.4 * hit))))
    c.sort(J)

@scene(810.4, 819.6)
def two_left(c, T):
    """not much of a process: the long chain of steps drops away, two boxes stay and become principle 1 and 2"""
    B = sim('a4_process'); t = T - 810.4; X = [-8.4, -6.2, -4.0, -1.8, .4, 2.6, 4.8, 7.0, 9.2]; J = []; m = ease((T - 814.9) / .9); ex = 8 * into((T - 819.0) / .55)
    for i in range(9):
        P, R, _ = B.pose(i, t); keep = i in (1, 7); s = spring(T - 810.4 - .06 * i, .6, 10); k = 1 + .75 * m * keep; P = P + (0, 0, 7 * (1 - s) - .3 * m * keep + ex * keep)
        if P[2] < -7: continue
        J.append((P + (0, 0 if keep else 2.5, 0), lambda P=P, R=R, k=k, keep=keep, i=i: c.cube(P + (0, 0 if keep else 2.5, 0), (1.5 * k, .8 * k, 1.15 * k), R @ rot(yaw=.14 * math.sin(T * 1.2 + i) * m), mix(WH, GRN, m * keep), 13, text=(('1' if i == 1 else '2') if m > .4 else None), seed=i * 15, tint=.35 * m * keep)))
        if i < 8 and T < 812.3: c.path([(X[i] + .85, 2.5, 1.6), (X[i + 1] - .85, 2.5, 1.6)], WH, 9, seg(T, 810.8 + .06 * i, .2))
    c.sort(J)

@scene(824.4, 831.2)
def let_go(c, T):
    """don't convince: he stops pulling, the rope goes slack, and the shop comes over on its own"""
    B = sim('a4_rope'); t = T - 824.4; s = ease((T - 824.4) / .6); pull = .12 * math.sin(T * 17) * (T < 826.35); mv = ease((T - 828.3) / 1.6); hop = abs(math.sin(mv * math.pi * 4)) * .3; ex = 9 * into((T - 830.6) / .55); P = [B.pose(i, t)[0] for i in range(B.n)]
    c.path([p + (pull * (1 - i / 18), 0, 9 * (1 - s) - ex) for i, p in enumerate(P)], WH, 17); x = 6.6 + pull * .5 - 1.6 * mv; c.icon('shop', (x, .3, .55 + hop + 9 * (1 - s) - ex), 3.1, mix(WH, GRN, mv), 14, 1, rot(roll=(.09 if T < 826.35 else -.05 * math.sin(mv * math.pi * 8))), seed=6)
    c.say("Don't", (-6.4, 0, 2.9 - ex), 1., seg(T, 825.3, .4), RED); c.say('convince', (-6.4, 0, 1.6 - ex), 1., seg(T, 826.2, .7), WH); q = seg(T, 826.95, .3); c.path([(-8.7, -.1, 1.45 - ex), (-6.5, -.1, 1.72 - ex), (-4.1, -.1, 1.55 - ex)], RED, 20, q)

@scene(843.6, 849.9)
def only_yes(c, T):
    """yes or no: two coins on a beam; the only answer we want stays, the no slides off"""
    s = spring(T - 843.6, .6, 8); tilt = .0 + .07 * math.sin((T - 844) * 5) * math.exp(-(T - 844) * .8) - .42 * ease((T - 847.9) / .5) + .3 * ease((T - 848.9) / .6); ex = into((T - 849.3) / .6) * 9; o = np.array((0, 3.4, .3 - 8 * (1 - s) - ex)); R = rot(roll=-tilt); pt = lambda x, z=0.: o + R @ np.array((x, 0, z)); c.path([pt(-9.6), pt(9.6)], WH, 17); c.path([o, o - (0, 0, 6)], WH, 15)
    y = spring(T - 844.75, .55, 9); n = spring(T - 846.0, .55, 9); sl = into((T - 848.05) / .85); c.cube(pt(-7.4, .95 + 7 * (1 - y)), (3.3, 1, 1.75), R, GRN, 15, text='YES', tint=.45 * ease((T - 848.2) / .3), seed=1)
    if sl < 1: c.cube(pt(7.4 + 7 * sl, .95 + 7 * (1 - n) - 5 * sl ** 3), (3.3, 1, 1.75), R @ rot(roll=sl * 1.6), RED, 15, text='NO', seed=30)

@scene(851.0, 860.6)
def off_the_ledge(c, T):
    """as soon as you hear no: it lands, the ledge tips, off it goes"""
    B = sim('a4_cliff'); t = T - 851.0; s = ease((T - 851.0) / .6); e = 7 * into((T - 860.0) / .5); P, R, _ = B.pose(0, t); c.cube(P + (6 * (1 - s) + e, 0, 0), (4.2, 1.6, .35), R, WH, 14, seed=2); P, R, _ = B.pose(1, t)
    if t > 2.2 and P[2] > -9: c.cube(P, (2.3, 1.1, 1.6), R, RED, 15, text='NO', seed=40)
    b = spring(T - 851.3, .6, 9) * (1 - ease((T - 860) / .4)); b > .02 and (c.icon('bubble', (-6.3, 0, 1.5), 3.6 * b, GRN, 14, seed=5), c.icon('shop', (-6.3, -.1, 1.8), 1.5 * b, GRN, 10, paper=False), T > 851.9 and c.say('?', (-5.0, -.1, 1.85), .8 * b, 1, GRN))

GLASS = [(-1.25, 2), (-1.25, 1.35), (-.27, .08), (-.27, -.08), (-1.25, -1.35), (-1.25, -2), (1.25, -2), (1.25, -1.35), (.27, -.08), (.27, .08), (1.25, 1.35), (1.25, 2), (-1.25, 2)]
def _pile():
    P, z = [], -1.86; r = np.random.default_rng(1)
    while z < -.42: hw = 1.1 if z < -1.4 else 1.08 - (z + 1.4) * .77; n = int(2 * hw / .2) + 1; P += [((k - (n - 1) / 2) * .2 + r.uniform(-.03, .03), z + r.uniform(-.02, .02)) for k in range(n)]; z += .175
    return np.array(P)
PILE = _pile()
def grains(tau, dur):
    """x, z of every grain: the top empties from the neck, the bottom fills from the floor"""
    n = len(PILE); out_ = []
    for k in range(n):
        a, b = -PILE[n - 1 - k], PILE[k]; u = cl((tau - k * dur / n) / .42)
        out_.append(a if u <= 0 else b if u >= 1 else a * (1 - u / .35) + np.array((0, .06)) * (u / .35) if u < .35 else np.array((b[0] * ((u - .35) / .65) ** 2, .06 + (b[1] - .06) * ((u - .35) / .65) ** 2)))
    return np.array(out_)
@scene(865.4, 874.4)
def wasted_time(c, T):
    """your time runs out grain by grain, and when they turn around it all starts over"""
    u = cl((T - 868.95) / .75); g = math.pi * (spring(T - 868.95, .75, 8) if T > 868.95 else 0); s = spring(T - 865.4, .6, 8); o = np.array((6.6, 0, 1.0 + 9 * (1 - s) - 9 * into((T - 873.8) / .55))); R = rot(roll=g); k = 1.25; on = lambda x, z: o + R @ np.array((x * k, 0, z * k)); c.fill(c.px([on(x, z) for x, z in GLASS]))
    if T < 868.95: P = [on(x, z) for x, z in grains(T - 865.7, 2.7)]
    elif T < 869.6: P = [on(x, z) for x, z in PILE]
    else: P = [on(-x, -z) for x, z in grains(T - 869.75, 3.9)]
    c.marks(np.array(P), .1, RED, .95, 'dot'); c.path([on(x, z) for x, z in GLASS], WH, 15); [c.path([on(-1.55, z), on(1.55, z)], WH, 22) for z in (-2.08, 2.08)]
    c.say('Your time', (-6.4, 0, 1.4), .95, seg(T, 869.5, .7), RED, e=gone(T, 873.8))

@scene(883.5, 887.6)
def the_sieve(c, T):
    """you only want the yes: it falls through, the no cannot"""
    B = sim('a4_sieve'); t = T - 883.6; s = ease((T - 883.5) / .45); ex = 9 * into((T - 887.1) / .5); J = []
    for i in range(6): x = 3.4 + 1.12 * i; J.append(((x, 0, 1.2), lambda x=x: c.cube((x + 7 * (1 - s) + ex, 0, 1.2), (.16, .9, .16), None, WH, 13)))
    for x in (3.3, 9.1): J.append(((x, .1, 1.9), lambda x=x: c.cube((x + 7 * (1 - s) + ex, 0, 1.9), (.18, 1, 1.5), None, WH, 12)))
    for i in range(B.n):
        P, R, _ = B.pose(i, t); no = i < 2
        if -8 < P[2] < 6: J.append((P - (0, .1, 0), (lambda P=P, R=R, i=i: c.cube(P + (ex, 0, 0), (1.5, .7, 1.15), R, RED, 13, text='NO', seed=i * 9)) if no else (lambda P=P, R=R, i=i: c.coin(P, .42, .22, R, GRN, 13, text='Y', seed=i * 9))))
    c.sort(J); c.say('Only the yes', (-6.3, 0, 1.6), .85, seg(T, 884.8, .6), GRN, e=gone(T, 887.2))

@scene(888.1, 894.2)
def pulled_straight(c, T):
    """be upfront, be direct: a tangle is pulled tight into one straight arrow behind him"""
    n = 300; a = np.linspace(0, 1, n); u = ease((T - 889.5) / .75); d = out((T - 888.1) / 1.1); x = lerp(-6.2 + 2.1 * np.sin(a * 31) + a * .8, -9 + a * 18, u); z = lerp(1.2 + 1.7 * np.cos(a * 23 + 1) * np.sin(a * 7 + .6), 1.35 + .0 * a + .22 * math.exp(-max(0, T - 890.2) * 3) * np.sin(a * 9 + T * 30) * (T > 890.2), u); y = 3.2 * np.sin(np.clip((x + 9) / 18, 0, 1) * math.pi) * u; f = 22 * into((T - 893.4) / .7)
    P = np.c_[x + f, y, z]; c.path(P, mix(WH, GRN, u), 17, d); h = spring(T - 890.15, .5, 11)
    if h > .02: c.path([(8.7 + f - .95 * h, 0, 1.35 + .75 * h), (9.05 + f, 0, 1.35), (8.7 + f - .95 * h, 0, 1.35 - .75 * h)], GRN, 19)
    c.say('Be direct', (-6.4 - f * .6, 0, 2.9), 1., seg(T, 889.9, .5), GRN)
push(742.8, 750.8, 1.07); push(763.5, 777.8, 1.08); push(831.6, 842.8, 1.08)
