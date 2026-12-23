"""bragging: "Sellers want $10M for a $500K business". The price tag is the object, light is the storyteller.
1 a tiny shop throws the shadow of a tower (delusion), the $10M tag drops, the lamp rises and the shadow shrinks to the truth   2 down the toilet   3 the office lights go out bank by bank round a price nobody wants
4 the tag is cut into ten by light   5 ten years: a light walks round him   6 a million a year lifts the seller above the market line   7 the ten years become a medal   8 the spotlight, 10X, wow   9 every other lamp goes out   10 the first picture again, answered."""
import math
import cv2, numpy as np
import motion as M
from motion import *
from motion import _c
from vert import at, end, cam, S0
import light_lens as LL
up = np.array((0, 0, 1.)); TAU = 2 * math.pi; A3 = lambda *p: np.array(p, float)
bump = lambda x, d=.4, h=1.: h * math.sin(cl(x / d) * math.pi)
def catch(x, v=22., w=9., k=2.6): """something falling that a string stops: how far below its resting place it is, x seconds after the string goes tight"""; return v / w * math.exp(-k * x) * math.sin(w * x) if x > 0 else 0.
# ---- the tag
TW, TH, CH = 4.6, 2.5, .62; _F = {}
def outline_(w=TW, h=TH, ch=CH): return [(-w / 2, -h / 2), (-w / 2, h / 2 - ch), (-w / 2 + ch, h / 2), (w / 2 - ch, h / 2), (w / 2, h / 2 - ch), (w / 2, -h / 2)]
def face(text, ts=.80, drop=.10):
    """the writing on the whole tag as one picture, so it can be cut with the tag"""
    if (text, ts) not in _F:
        a, _ = M.lettering(text.upper(), 150); w, h = 1104, 600; b = np.zeros((h, w), np.uint8); s = min(w * ts / a.shape[1], h * .62 / a.shape[0]); q = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); y, x = int((h - q.shape[0]) / 2 + drop * h), (w - q.shape[1]) // 2; b[y:y + q.shape[0], x:x + q.shape[1]] = q; _F[text, ts] = b
    return _F[text, ts]
def tag(c, o, R=None, text='$10M', k=1., col=WH, p=1., tcol=None, w=16, fill=0., hole=True, ta=1.):
    """the price tag standing at o. fill 0..1 = hatched green"""
    R = np.eye(3) if R is None else R; o = np.asarray(o, float); fr = lambda x, z: o + R @ np.array((x * k, 0, z * k)); P = outline_(); q = c.px([fr(*a) for a in P]); s = c.scale(o) * min(1.15, .45 + .55 * k); p > .3 and c.fill(q)
    if fill > 0: c.hatch(P, fr, tuple(v * .55 for v in GRN), 12 * k, fill, gap=.2, seed=900)
    c.outline(q, col, w * s, p, 3); hole and c.pen(c.px([fr(.13 * math.cos(a), TH / 2 - .27 + .13 * math.sin(a)) for a in np.linspace(0, 6.5, 16)]), col, 10 * s, cl(p * 3 - 2), 9)
    if text and ta > 0: LL.decal(c, face(text), c.px([fr(-TW / 2, TH / 2), fr(TW / 2, TH / 2), fr(TW / 2, -TH / 2), fr(-TW / 2, -TH / 2)]), tcol or col, ta)
    return fr
def string(c, a, b, col=WH, w=9, sag=0., p=1., p0=0.): a, b = np.asarray(a, float), np.asarray(b, float); c.path([a + (b - a) * u - up * sag * math.sin(u * math.pi) for u in np.linspace(0, 1, 9)], col, w, p, p0, seed=77)
# ---- the shop, and what it thinks it is
def shop(c, o, s=1., col=WH, w=13, p=1.):
    o = np.asarray(o, float); Q = lambda L: [o + (x * s, 0, z * s) for x, z in L]; c.fill(c.px(Q([(-.42, 0), (-.42, .62), (-.5, .62), (-.44, .95), (.44, .95), (.5, .62), (.42, .62), (.42, 0)])))
    for i, L in enumerate(([(-.42, .62), (-.42, 0), (.42, 0), (.42, .62)], [(-.5, .62), (.5, .62), (.44, .95), (-.44, .95), (-.5, .62)], [(.05, 0), (.05, .4), (.29, .4), (.29, 0)], [(-.3, .2), (-.3, .42), (-.08, .42), (-.08, .2), (-.3, .2)])): c.path(Q(L), col, w if i < 2 else w * .7, cl(p * 2 - i * .3), seed=i)
def tower(c, o, k=.34, h=1., win=1.):
    """a tower with lit windows, wide as the shop, h = how tall it thinks it is"""
    o = np.asarray(o, float); Q = lambda L: c.px([o + (x * k, 0, z * k * h) for x, z in L]); B = [(-1.3, 0), (-1.3, 2.3), (-.95, 2.3), (-.95, 3.7), (-.55, 3.7), (-.55, 4.7), (-.12, 4.7), (0, 6.1), (.12, 4.7), (.55, 4.7), (.55, 3.7), (.95, 3.7), (.95, 2.3), (1.3, 2.3), (1.3, 0)]; P = [Q(B)]
    for z in np.arange(.35, 4.4, .5):
        hw = 1.3 if z < 2. else .95 if z < 3.4 else .55; n = 4 if hw > 1 else 3 if hw > .7 else 2
        if z + .3 > (2.3 if hw > 1 else 3.7 if hw > .7 else 4.7): continue
        for i in range(n): x = (i - (n - 1) / 2) * .56; d = .15 * win; d > .02 and P.append(Q([(x - d, z), (x - d, z + .30 * win), (x + d, z + .30 * win), (x + d, z)]))
    LL.cut(c, P)
# ---- the seller
def man(c, o, s=1., col=WH, arms=((-.3, -.3), (.3, .3)), legs=.2, w=12, R=None, p=1., lean=0., sq=1., seed=0, pts=False):
    """o = between his feet, 1.95 s tall. arms = (upper, lower) angle of each arm from hanging down, + = to the right. returns the point at his chest"""
    o = np.asarray(o, float); R = np.eye(3) if R is None else R; P = lambda x, z: o + R @ np.array((x * s + lean * z * s, 0, z * s * sq)); hip = (0, .82)
    for i, g in enumerate((-1, 1)): c.path([P(*hip), P(g * legs * .62, .42), P(g * legs, 0)], col, w, p, seed=seed + i)
    for i, (a, b) in enumerate(arms): e = (.32 * math.sin(a), 1.28 - .32 * math.cos(a)); c.path([P(0, 1.28), P(*e), P(e[0] + .32 * math.sin(b), e[1] - .32 * math.cos(b))], col, w, p, seed=seed + 3 + i)
    c.path([P(0, 1.42), P(.01, 1.1), P(*hip)], col, w * 1.1, p, seed=seed + 8); h = [P(x, z) for x, z in _c(0, 1.68, .25)]; p > .4 and c.fill(c.px(h)); c.path(h, col, w, p, seed=seed + 9); return P(0, 1.28)

# ================================================================ the camera
CLOSE = S0
cam(0, 1.0, d=0); cam(7.46, CLOSE, d=0); cam(12.45, 1.0, d=0); cam(14.97, .84, d=0); cam(17.07, CLOSE, d=0); cam(20.29, 1.0, d=0); cam(26.13, CLOSE, d=0); cam(28.5, 1.0, d=0); cam(35.06, CLOSE, d=0); cam(35.98, .84, d=0); cam(47.08, CLOSE, d=0)
# ================================================================ 1  delusion: the shadow is the ego
SH = A3(1.95, 0, 2.3); T10 = at('$10', 0, 3.) ; T500 = at('$500')
@shot(-1., 7.3)
def delusion(c, t):
    T = t - 1.; grow = ease((T + .5) / 3.); real = ease((T - T500 - .1) / 1.75); L = SH + A3(.12 - .1 * grow, -2.0 + .85 * grow, -.28) * (1 - real) + A3(.6, -5.2, 7.4) * real
    LL.light(c, L, 9, a=lerp(1.2, .55, real), size=.02 + .25 * real, him=False)
    with LL.ghost(c, 0., 1.): tower(c, SH, .40, lerp(1., .22, real), 1 - real)
    with LL.layer(c, 0.): shop(c, SH, 1.)
    TT = T10 + .02; P = A3(-2.25, 1.2, 9.9); x = T - TT; L0 = 4.35                       # the tag drops in, the string goes tight on "$10"
    if x > -.32:
        dz = -catch(x, 15, 8.5, 2.3) if x > 0 else -15 * x - 4.9 * 2 * x * x * -1; a = .075 * math.exp(-.5 * max(0, x)) * math.sin(2.6 * x) ; o = P + A3(-L0 * math.sin(a), 0, -L0 * math.cos(a) + dz)
        with LL.layer(c, 1.2, cast=.9): string(c, P + (0, 0, .6), o + rot(roll=a) @ A3(0, 0, TH / 2 - .14)); tag(c, o, rot(roll=a))
    c.say('$500K', SH + (.75, 0, .5), .62, ease((T - T500 - .15) / .7), WH, align='l')
# ================================================================ 2  down the toilet
@shot(11.95, 14.8)
def toilet(c, t):
    T = 11.95 + t; p = ease((T - 12.2) / .7); C = A3(0, 1., 4.0); y = 1.; g = at('down', 0, 13); fl = at('toilet'); z0 = 1.85
    ell = lambda r, a, dz=0.: C + A3(r * math.cos(a), r * .55 * math.sin(a), r * .34 * math.sin(a) + dz)
    with LL.layer(c, 1.5, cast=.8):
        q = [A3(-1.75, 1.6, 4.55), A3(-1.95, 1.6, 7.0), A3(1.95, 1.6, 7.0), A3(1.75, 1.6, 4.55)]; p > .5 and c.fill(c.px(q)); c.path(q, WH, 15, p, seed=1); c.path([A3(-2.15, 1.6, 7.05), A3(-2.15, 1.6, 7.45), A3(2.15, 1.6, 7.45), A3(2.15, 1.6, 7.05), A3(-2.15, 1.6, 7.05)], WH, 14, cl(p * 1.6 - .5), seed=2)
        h = ease((T - g + .25) / .18) * (1 - ease((T - g - .35) / .4)); c.path([A3(-1.35, 1.5, 6.45), A3(-1.35 + .75 * math.cos(-.9 * h), 1.5, 6.45 + .75 * math.sin(-.9 * h))], WH, 20, cl(p * 2 - 1), seed=3)
        b = [ell(2.75, math.pi + i * math.pi / 12) for i in range(13)]; bowl = [ell(2.75, 0)] + [A3(2.45, 1, 3.05), A3(1.6, 1, 2.55), A3(1.05, 1, 2.2), A3(1.3, 1, z0), A3(-1.3, 1, z0), A3(-1.05, 1, 2.2), A3(-1.6, 1, 2.55), A3(-2.45, 1, 3.05)] + [ell(2.75, math.pi)]; p > .5 and c.fill(c.px(b + bowl)); c.path(bowl, WH, 15, p, seed=4)
        c.path([ell(2.75, a) for a in np.linspace(.3, TAU + .3, 40)], WH, 16, p, seed=5); c.path([ell(2.2, a) for a in np.linspace(-.6, TAU - .6, 40)], WH, 9, cl(p * 1.5 - .5), seed=6)
    st = 12.62; U = lambda x: cl((x - st) / (fl + .28 - st))
    def pos(x):
        u = U(x); r = 1.75 * (1 - u ** 1.7) + .02; a = 2.2 + 3.2 * u + 15.5 * u ** 2.2; q = ell(r, a, .18 * (1 - u)); d = max(0, .30 - (x - st)); return q + A3(0, 0, 40 * d * d + 3 * d)
    s = lerp(1.15, .12, U(T) ** 2.2)
    if T > st - .3 and U(T) < 1:
        for j, (dx, dz) in enumerate(((-.42, 0), (.42, 0), (0, .95))): LL.trail(c, lambda x: pos(x) + A3(dx, 0, dz) * lerp(1.15, .12, U(x) ** 2.2), T, .55, 11, mix(WH, RED, ease((T - g) / .4)), 1., 30, t0=st - .1)
        shop(c, pos(T), s, mix(WH, RED, ease((T - g) / .4)), 13 * lerp(1, .5, U(T)))
        LL.light(c, pos(T) + (0, -1.2, 1.), 5, a=.35, size=.3)
# ================================================================ 3  nobody buys: the lights go out round it
OFF = [at('no', 0, 15.) , at('buy', 0, 15.) - .02, at('price.', 0, 16.) + .06]
@shot(14.96, 16.95)
def nobody(c, t):
    T = 14.96 + t; LL.house(c, *(LL.clunk(T, x) for x in OFF)); LL.sun(c, (-6, -30, 15), .75, 1.6); a = .035 * math.sin(T * 1.7); P = A3(.3, 1.2, 9.9); L0 = 5.2; o = P + A3(-L0 * math.sin(a), 0, -L0 * math.cos(a)); x = T - OFF[2]
    with LL.layer(c, 1.2, cast=1.): string(c, P + (0, 0, .6), o + rot(roll=a) @ A3(0, 0, 1.45 * (TH / 2 - .14))); fr = tag(c, o, rot(roll=a), k=1.45)
    for i, (p, q) in enumerate((((-2.0, .85), (2.0, -1.0)), ((2.0, .85), (-2.0, -1.0)))): c.path([fr(*p), fr((p[0] + q[0]) / 2 + .05, -.05), fr(*q)], RED, 30, ease((x - .02 - .16 * i) / .2), seed=40 + i)
# ================================================================ 4  the structure: ten strings, nine cuts of light, and then the only question that matters: when
KS = 1.42; SW = TW / 10
def slicepoly(i):
    a, b = -TW / 2 + SW * i, -TW / 2 + SW * (i + 1); h = lambda x: min(TH / 2, TH / 2 - CH + TW / 2 - abs(x)); xs = sorted({a, b} | {x for x in (-TW / 2 + CH, TW / 2 - CH) if a < x < b}); m = (a + b) / 2; return [(a - m, -TH / 2)] + [(x - m, h(x)) for x in xs] + [(b - m, -TH / 2)]
def slice_(c, i, o, R, k, col=WH, l=1., r=1., ta=1., w=14, fill=0., text='$10M'):
    """one tenth of the tag. l, r = how much of its left and right edge has been cut"""
    o = np.asarray(o, float); fr = lambda x, z: o + R @ np.array((x * k, 0, z * k)); P = slicepoly(i); c.fill(c.px([fr(*a) for a in P])); s = min(1.5, c.scale(o)); f = face(text); n = f.shape[1]; a, b = n * i // 10, n * (i + 1) // 10
    if fill > 0: c.hatch(P, fr, tuple(v * .8 for v in GRN), 12, fill, gap=.16, seed=i * 7)
    LL.decal(c, f[:, a:b], c.px([fr(-SW / 2, TH / 2), fr(SW / 2, TH / 2), fr(SW / 2, -TH / 2), fr(-SW / 2, -TH / 2)]), col, ta)
    c.path([fr(*q) for q in P[1:-1]], col, w, seed=i); c.path([fr(*P[0]), fr(*P[-1])], col, w, seed=i + 20)
    for e, (p, q) in ((l, (P[1], P[0])), (r, (P[-2], P[-1]))): e > 0 and c.path([fr(*p), fr(*q)], col, w, e, seed=i + 40)
    return fr
_w = [14 / (14 - 3.4 + 2.35 * i) for i in range(10)]; _x = np.cumsum([0] + [(SW * KS * (a + b) / 2 + .30 * (a + b) / 2) for a, b in zip(_w, _w[1:])]); _x = _x - (_x[0] + _x[-1]) / 2 - .15
def queue(i):
    """where a year waits: one behind the other, into the room"""
    y = -3.4 + 2.35 * i; k = _w[i]; zb = lerp(2.35, 4.75, (1 - k / _w[0]) / (1 - _w[-1] / _w[0])); return A3(_x[i] / k, y, (zb + TH * KS * k / 2) / k)
CUT0 = at('change') - .05; CUT = lambda j: CUT0 + .115 * j; GO = 23.15; FOC = 24.9
@shot(19.95, 25.95)
def structure(c, t):
    T = 19.95 + t; O = A3(0, 1., 5.05); w = TW * KS; TOP = 10.4
    near = ease((T - GO) / 1.5); foc = ease((T - FOC) / .95); LL.lens(c, lerp(lerp(1., -3.4, near), 17.7, foc ** 1.4), .24 * ease((T - GO - .2) / 1.))
    drop = 0 if T > 20.75 else 0.; B = []; ent = catch(T - 20.42, 9, 8, 2.8) if T > 20.42 else 9 * (T - 20.42) - 14 * (T - 20.42) ** 2
    for i in range(10):
        dn = [ease((T - CUT(j) - .22) / .3) for j in range(9)]; off = .055 * (sum(dn[:i]) - sum(dn[i:])); m = (-TW / 2 + SW * (i + .5)) * KS; p0 = O + A3(m + off, 0, -ent); u = ease((T - GO - .045 * (9 - i)) / 1.25); q = queue(i); mid = (p0 + q) / 2 + A3(0, 1.5, .55); p = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * mid + u * u * q
        x = T - CUT(max(0, min(i, 8))) - .3; sw = .05 * math.exp(-1.6 * x) * math.sin(5.2 * x) if x > 0 else 0.; p = p + A3(0, 1.6 * sw * 3, 0); B.append((p, i, rot(yaw=.35 * math.sin(math.pi * u), roll=sw * .5)))
    pre = T < CUT(0) + .22
    if pre:
        with LL.layer(c, 1., cast=.9):
            string(c, A3(0, 1, TOP), O + A3(0, 0, KS * (TH / 2 - .14) - ent)); fr = tag(c, O - (0, 0, ent), None, k=KS); [string(c, A3(b[0][0], 1, TOP), A3(b[0][0], 1, O[2] - ent + KS * max(z for _, z in slicepoly(i))), p=ease((T - 20.55 - .035 * abs(i - 4.5)) / .55), w=7) for b, i in ((B[i], i) for i in range(10))]
    else:
        def one(p, i, R):
            f = ease((T - FOC - .02 - .086 * i) / .3); col = WH
            with LL.layer(c, p[1], cast=.9 * (1 - near)):
                l = 1. if i == 0 else ease((T - CUT(i - 1)) / .24); r = 1. if i == 9 else ease((T - CUT(i)) / .24); fr = slice_(c, i, p, R, KS, col, l, r); tp = fr(0, max(z for _, z in slicepoly(i)) - .02); string(c, tp + A3(0, 0, TOP - tp[2] + p[1] * .7), tp, w=7)
        c.sort([(b[0], lambda b=b: one(*b)) for b in B])
    for j in range(9):                                                          # the knife is a point of light
        e = (T - CUT(j)) / .24
        if 0 < e < 1.6: x = O[0] + (-TW / 2 + SW * (j + 1)) * KS; LL.run(c, [A3(x, .8, O[2] + KS * TH / 2 + .35), A3(x, .8, O[2] - KS * TH / 2 - .35)], e, WH, 13, tail=.5, lamp=.55 if e < 1.2 else 0, r=6, him=False)
    for i in range(10):                                                         # the focus walks from this year to the last one
        f = ease((T - FOC + .12 - .088 * i) / .3); b = B[i][0]
        if f > 0:
            k = _w[i]
            with LL.layer(c, b[1]): c.say(str(i + 1), b + A3(0, -.05, -KS * TH / 2 - .48), .66, f, GRN)
# ================================================================ 5  over ten years: a light walks round him, and his shadow walks round the room
def ring(a): s_ = math.sin(a); return A3(4.5 * math.cos(a), 2.6 + 6.6 * s_, 2.35 + 7.55 * s_)            # it passes under his chin, never over his face
PH = lambda i: math.radians(-27 + 26 * i); W0, W1 = 28.62, 31.0
@shot(28.0, 34.95)
def ten_years(c, t):
    T = 28. + t; u = seg(T, W0, W1 - W0); u = u * u * (3 - 2 * u) * .5 + u * .5; a = math.radians(-96 + 356 * u); on = ease((T - W0 + .35) / .4) * (1 - ease((T - W1) / .6)); L = ring(a); aa = np.linspace(math.radians(-96), a, max(3, int(90 * u) + 3)); P = [ring(x) for x in aa]
    LL.light(c, L + (0, -.2, .3), 9, a=1.15 * on, size=.22, him=True)
    def part(front):
        with (c.front() if front else LL.layer(c, 0)):
            j = [i for i, q in enumerate(P) if (q[1] < .2) == front]; g = np.split(np.array(j, int), np.flatnonzero(np.diff(j) > 1) + 1) if j else []
            for z in g:
                if len(z) > 1: c.path([P[i] for i in z], WH, 9, seed=5)
            for i in sorted(range(10), key=lambda i: -ring(PH(i))[1]):
                q = ring(PH(i))
                if (q[1] < .2) != front: continue
                e = (a - PH(i)) / .5 + .3; up_ = M.back(cl(e)) if e > 0 else 0.
                if up_ > .02: k = .62; b = [q + A3(x, 0, z * up_) for x, z in ((-.46, 0), (-.46, 1.35), (.46, 1.35), (.46, 0))]; d = c.px(b); c.fill(d); sc = c.scale(q); c.outline(d, WH, 13 * sc, 1., i); c.words(str(i + 1), c.px([q + A3(x, -.02, z * up_) for x, z in ((-.36, 1.2), (.36, 1.2), (.36, .15), (-.36, .15))]), 1., WH, fit=True)
            if on > .02 and (L[1] < .2) == front: LL.trail(c, lambda x: ring(max(math.radians(-96), a - (1 - x) * .9)), 1., 1., 26, LL.WARM, 1.2 * on, 30)
    part(False); T15 = at('your', 0, 31.); g = spring(T - T15, .62, 8)
    if T > T15:
        with LL.layer(c, 1.5, cast=.8): shop(c, A3(-1.75, 1.5, 2.45 - 3. * (1 - g)), 1.75, WH, 15)
    x = at('half', 0, 34.) - .55; c.say('$1.5M', A3(1.55, 1.5, 3.62), .95, ease((T - x) / .7), WH); c.say('profit', A3(1.55, 1.5, 2.62), .62, ease((T - at('profit.') + .05) / .5), WH)
    part(True)
# ================================================================ 6  a million a year: every payment slides under the seller and lifts him, past what the market pays; then ten payments become one medal
SB, SZ, SS = A3(3.0, 1.6, .15), .5, .555                                          # the shop; first step of the pile; height of a step
PAY0, PAY1 = at('million', 0, 37.5) - .05, at('every', 0, 40.) + .5; PAY = lambda i: lerp(PAY0, PAY1, i / 9); ABOVE = at('above'); BRAG = at('bragging', 0, 45.)
def pile_x(c): """the pile stands against the real pillar"""; w = LL.wall(c, 'pillar'); return float((w.px(0, 3.)[0] - M.W / 2) / M.Z * (14 + 2.4) / 14)
def step_z(T): """how high the seller stands"""; return SZ + SS * sum(ease((T - PAY(i) + .16) / .26) for i in range(10)) + sum(bump(T - PAY(i) + .16, .34, .2) for i in range(10))
def slab(c, o, col, tint=0., a=1., k=1., w=11, text='$1M'):
    c.cube(o, (2.5 * k, 1.0 * k, (SS - .03) * k), None, col, w, 1., seed=int(abs(o[2]) * 9) % 50, tint=tint); q = c.px([o + A3(x * k, -.52 * k, z * k) for x, z in ((-.75, .2), (.75, .2), (.75, -.2), (-.75, -.2))]); c.words(text, q, 1., col, fit=True)
MK = 3.05
@shot(35.6, 46.95)
def every_year(c, t):
    T = 35.6 + t; X = pile_x(c); y = 2.4; col = GRN; n = sum(ease((T - PAY(i)) / .3) for i in range(10)); conv = ease((T - BRAG + .85) / .75); g = spring(T - 35.75, .66, 8); hi = ease((T - ABOVE) / .5) * (1 - conv); zt = step_z(T); m = A3(X, y, zt)
    lv = ease((T - at('got', 0, 42.) + .1) / .8) * (1 - ease((T - BRAG + .9) / .5)); spot = LL.click(T, at('rights.') - .04) * (1 - ease((T - 46.6) / .35) * 0)
    LL.light(c, A3(X + 1.6, -1.5, lerp(1., 4.4, n / 10)), 7, tuple(v * .75 + 40 for v in GRN), .10 * n * (1 - .75 * conv), .5, him=False); LL.gloss(c, .5)
    if lv > 0: lp = LL.level(c, MK * (LL.wall(c, 'pillar').z0) / 14, WH, 10, lv, .95)
    with LL.layer(c, 1.6, cast=.7): shop(c, SB - (0, 0, 4 * (1 - g)), 1.7 * (1 + .05 * sum(bump(T - PAY(i) + .55, .3) for i in range(10))), WH, 15)
    with LL.layer(c, y, cast=.9):
        c.path([A3(X - 1.7, y, SZ - .03), A3(X + 1.7, y, SZ - .03)], WH, 11, ease((T - 35.8) / .6), seed=3)
        for i in range(10):
            d = T - PAY(i); z = SZ + SS * (i + .5); above = z * 14 / (14 + y) > MK - .1; dimm = 1 - .62 * hi * (not above) - .55 * conv; cc = tuple(v * dimm for v in mix(GRN, WH, .55 * conv))
            if d >= 0: slab(c, A3(X, y, z), cc, (.45 + .3 * hi * above) * (1 - conv))
        ar = ease((T - ABOVE) / .3); ar2 = ease((T - BRAG - .05) / .3); wv = .25 * math.sin(T * 9) * ar * (1 - ar2); a0 = lerp(.35, 2.55, max(ar * (1 - ease((T - 44.5) / .5)), ar2)); ch = man(c, m, .82, WH, ((-a0 - wv, -a0 - .25), (a0 + wv, a0 + .25)), .22, 13, seed=70)
        # the ten payments rise out of the pile and become the medal
        MM = m + A3(0, -.05, 2.55); f = ease((T - BRAG + .22) / .3); dr = into(seg(T, BRAG + .12, .3), 2); med = lerp(MM, ch + A3(0, -.12, -.42), dr) + A3(0, 0, .10 * math.exp(-5 * max(0, T - BRAG - .42)) * math.sin(16 * max(0, T - BRAG - .42)))
        if f > 0: medal(c, med, .27 * M.back(f), ch + A3(0, -.1, .12) if dr > .6 else None)
    for i in range(10):
        d = T - PAY(i)
        if -.62 < d < .0:                                                       # it leaves the shop, arcs up and slides in under his feet
            pos = lambda x: (lambda u: bez(SB + A3(0, 0, 1.2), A3((SB[0] + X) / 2 + .6, 1.8, SZ + SS * (i + .5) + 2.1), A3(X, y - .1, SZ + SS * (i + .5)), .25 * u + .75 * u * u))(cl((x - PAY(i) + .62) / .62)); k = lerp(.35, 1, ease((d + .62) / .5)); LL.trail(c, pos, T, .3, 26, GRN, .8, 20, t0=PAY(i) - .62); slab(c, pos(T), GRN, .4, k=k)
        u = (T - BRAG + .95 - .035 * (9 - i)) / .75
        if 0 < u < 1.25: q0 = A3(X, y - .3, SZ + SS * (i + .5)); s_ = 1 if i % 2 else -1; rise = lambda x: bez(q0, q0 + A3(s_ * (1.9 + .1 * i), -.3, 1.4), MM, ease(cl(x))); LL.trail(c, rise, min(u, 1.) if u < 1 else u, .35, 24, GRN, 1. * (1 - cl((u - 1) / .25)), 20)
    if spot > .01: LL.light(c, A3(X, y - .4, zt + 5.2), 9, LL.WARM, 1.5 * spot, .3, him=False, spot=(m, 13), haze=1., cast=False)
    c.say('market rate', A3(2.6, .5, MK + .55), .56, ease((T - at('market', 0, 42.) - .02) / .6), WH, e=ease((T - BRAG + .9) / .45))
def medal(c, o, k, neck=None, text='$10M', col=GRN, w=17):
    """the tag, small, on a ribbon"""
    if k <= .01: return
    h = o + A3(0, 0, k * (TH / 2 - .2)); nk = neck if neck is not None else o + A3(0, 0, k * TH * .5 + .5)
    for s_ in (-1, 1): c.path([h, nk + A3(s_ * .16 * (1 if neck is not None else 1.4), 0, 0)], col, 9, seed=4)
    tag(c, o, None, text, k, col, 1., col, w, fill=0., hole=False)
# ================================================================ 7  I sold for 10X: a small man, one lamp, and the shadow he always wanted
MS = A3(1.35, 2., 2.55); SOLD = at('sold', 0, 52.); X10 = at('10x.'); GOD = at('oh', 0, 57.); CRZ = at('crazy,'); WOW = [at('wow,', 0, 59.), at('wow,', 1, 59.), at('wow.', 0, 59.)]
def ego(c, o, s, arms, crown=1.):
    """his shadow: the same man, but broad, and with a crown"""
    f = lambda q, w: c.path([o + A3(x * s, 0, z * s) for x, z in q], M.CARD, w * s); hip = (0, .8)
    for g in (-1, 1): f([(0, .85), (g * .16, .4), (g * .24, 0)], 46)
    c.fill(c.px([o + A3(x * s, 0, z * s) for x, z in ((-.17, .78), (-.36, 1.36), (-.12, 1.46), (.12, 1.46), (.36, 1.36), (.17, .78))]))
    for g, (a, b) in zip((-1, 1), arms): e = (g * .27 + .32 * math.sin(a), 1.32 - .32 * math.cos(a)); f([(g * .22, 1.32), e, (e[0] + .34 * math.sin(b), e[1] - .34 * math.cos(b))], 34)
    c.fill(c.px([o + A3(x * s, 0, z * s) for x, z in _c(0, 1.72, .24)])); k = crown
    if k > .02: c.fill(c.px([o + A3(x * s, 0, (1.88 + z * k) * s) for x, z in ((-.24, 0), (-.30, .36), (-.13, .17), (0, .42), (.13, .17), (.30, .36), (.24, 0))]))
@shot(51.45, 60.3)
def tenx(c, t):
    T = 51.45 + t; top = LL.click(T, 51.62); foot = ease((T - X10 + .12) / .5); pr = ease((T - SOLD) / .35); hop_ = sum(bump(T - w_, .3, .28) for w_ in WOW) + bump(T - X10, .4, .3); a0 = lerp(.35, 1.2, pr); a0 = lerp(a0, 2.5, ease((T - X10 + .1) / .28)); sw = .12 * math.sin(T * 5.2) * foot; arms = ((-a0 - sw, -a0 - .2 - sw), (a0 - sw, a0 + .2 - sw)); breathe = 1 + .02 * math.sin(T * 2.4)
    LL.light(c, MS + A3(-.2, -.3, 6.6), 10, LL.WARM, 1.5 * top * (1 - .45 * foot), .3, him=False, spot=(MS, 15), haze=1.)
    LL.light(c, MS + A3(-.35 - .15 * math.sin(T * .7), -2.6, .35), 9, LL.WARM, 1.25 * foot, .03, him=False)
    if foot > .02:
        with LL.ghost(c, 2., foot): ego(c, MS + A3(0, 0, hop_), 1.42, arms, ease((T - X10 - .1) / .4))
    with LL.layer(c, 2., cast=.8, mirror=2.5):
        ch = man(c, MS + A3(0, 0, hop_), 1.42, WH, arms, .2, 16, sq=breathe, seed=80); medal(c, ch + A3(0, -.1, -.62), .36, ch + A3(0, -.1, .18))
    c.path([MS + A3(-1.5, 0, -.04), MS + A3(1.5, 0, -.04)], WH, 11, ease((T - 51.6) / .5), seed=6)
    LL.gloss(c, .6 * foot)
    if T > X10 - .1:                                                            # 10X: written in light, then it stays
        k = ease((T - X10 + .1) / .42)
        with LL.layer(c, 1.6): c.say('10X', A3(-2.75, 1.6, 6.0), 2.3, k, GRN)
    # all their friends, from behind
    for i in range(9):
        x = -4.75 + 1.19 * i; u = spring(T - at('friends') - .05 * abs(i - 4), .6, 8); up_ = ease((T - GOD - .06 * abs(i - 5.5)) / .3); j = sum(bump(T - w_ - .02 * i, .3, .26) for w_ in WOW) + .07 * abs(math.sin(T * 4.5 + i * 1.3)) * up_
        if T < at('friends') - .1: continue
        o = A3(x, -.6, 1.72 - 2.6 * (1 - u) + j); a = lerp(.4, 2.6 + .2 * math.sin(T * 7 + i), up_); P = lambda px, pz: o + A3(px, 0, pz); w = 13
        for g in (-1, 1): c.path([P(g * .33, .16), P(g * (.33 + .25 * math.sin(a)), .16 - .25 * math.cos(a)), P(g * (.33 + .34 * math.sin(a * 1.06)), .16 - .62 * math.cos(a * 1.06))], WH, w, seed=i * 5)
        c.path([P(-.4, -.42), P(-.34, .16), P(-.12, .27), P(.12, .27), P(.34, .16), P(.4, -.42)], WH, w, seed=i * 5 + 1); h = [P(px, pz) for px, pz in _c(0, .52, .24)]; c.fill(c.px(h)); c.path(h, WH, w, seed=i * 5 + 2)
    for w_, (x, yy, z, s_, r_) in zip(WOW, ((-3.1, 0., 3.75, .95, .14), (3.75, -1., 5.3, .85, -.12), (-.2, 0, 4.7, .8, .05))):
        u = T - w_ + .04
        if u > 0: k = M.back(cl(u / .26), 2.2); c.say('wow', A3(x, yy, z), s_ * k, 1., WH, rot(roll=-r_))
# ================================================================ 8  nobody else: one lamp after the other goes out
LX = [-3.9, -1.95, 0., 1.95, 3.9]; LZ = .05; LOFF = [at('business', 0, 63.4), at('price', 0, 64.), at('else.', 0, 65.), at('one', 0, 66.5)]; TAKE = at('taken')
@shot(62.0, 69.3)
def nobody_else(c, t):
    T = 62. + t; y = 2.; xs = keys(T, (62.3, LX[0] - 3.2), (LOFF[0] - .45, LX[0]), (LOFF[0] - .05, LX[0]), (LOFF[1] - .35, LX[1]), (LOFF[1] - .02, LX[1]), (LOFF[2] - .35, LX[2]), (LOFF[2], LX[2]), (LOFF[3] - .35, LX[3]), (LOFF[3], LX[3]), (TAKE - .1, LX[4])); v = (keys(T + .04, (0, 0), (1, 0)) if False else 0.); g = ease((T - TAKE) / .4)
    for i, x in enumerate(LX):
        on = LL.click(T, 62.15 + .07 * i) * (LL.clunk(T, LOFF[i]) if i < 4 else 1.); last = i == 4; x_ = x; h = 5.6
        LL.light(c, A3(x_, y - .3, LZ + h + .1), 7, mix(LL.WARM, tuple(v * .6 + 90 for v in GRN), g * last), 1.5 * on * (1 + .5 * g * last), .22, him=False, spot=(A3(x_, y + .1, LZ), 12.5), haze=.95, steps=11, cast=False)
        k = .16 + .84 * on
        cc = tuple(v * k + 12 * (1 - k) for v in mix(WH, GRN, g * last)); c.path([A3(x_, y, 9.5), A3(x_, y, LZ + h + .62)], cc, 7, ease((T - 61.95 - .05 * i) / .4), seed=i)
        c.path([A3(x_ - .42, y, LZ + h), A3(x_ - .16, y, LZ + h + .55), A3(x_ + .16, y, LZ + h + .55), A3(x_ + .42, y, LZ + h), A3(x_ - .42, y, LZ + h)], cc, 11, ease((T - 62.0 - .05 * i) / .4), seed=i + 9)
        no = ease((T - LOFF[i] + .42) / .22) * (1 - 0) if i < 4 else 0.; shake = .10 * math.sin((T - (LOFF[i] if i < 4 else 0)) * 24) * bump(T - (LOFF[i] if i < 4 else 0) + .4, .42) if i < 4 else 0.; take = ease((T - TAKE + .3) / .3) if last else 0.; a = lerp(.32, 1.45, no); a = lerp(a, 2.72, take)
        rise = spring(T - 62.05 - .07 * i, .7, 9); man(c, A3(x_ + shake, y, LZ - 1.2 * (1 - rise)), 1.12 * max(.05, rise), cc, ((-a, -a - .3 * no), (a, a + .3 * no)), .2, 13, seed=i * 11)
    bob = .10 * abs(math.sin((xs - LX[0]) / 1.95 * math.pi)); tz = lerp(LZ + 3.55 + bob, LZ + 2.95, ease((T - TAKE + .1) / .25)); tl = .10 * math.sin((xs - LX[0]) / 1.95 * TAU); col = mix(WH, GRN, g)
    with LL.layer(c, y - .4, cast=.6): tag(c, A3(xs, y - .4, tz), rot(roll=tl), '$10M', .43, col, 1., col, 22, fill=g)
# ================================================================ 9  the first picture again, answered
DR = at('dream', 0, 71.); SEC = at('second'); BEST = at('offer'); ME = at('me.')
@shot(69.3, 80.)
def second_best(c, t):
    T = 69.3 + t; pull = ease((T - at("you've", 0, 73.4) + .1) / .9); LL.lens(c, lerp(15., 0., pull), .30); away = ease((T - DR - .2) / 3.2); a = ease((T - 69.35) / .8); low = ease((T - ME + .75) / .95)
    # the dream: far away, bright, and further with every word
    o = A3(lerp(-.6, -1.4, away), lerp(11., 26., away), lerp(9.6, 15.5, away)); y = o[1]; dim = 1 - .55 * pull; cc = tuple(v * dim for v in WH)
    if pull < 1 or low < 1:
        with LL.layer(c, y, a=1 - low): string(c, o + A3(0, 0, 2.3), o + A3(0, 0, 14), col=cc); tag(c, o, rot(roll=.05 * math.sin(T * 1.6)), '$10M', 2.35 * (.96 + .04 * a), cc, a, cc, 15, ta=ease((T - 69.6) / .5))
    # the offer: here, now, on the same little shop
    L = lerp(SH + A3(-1.6, -4.5, 5.2), SH + A3(.02, -1.15, -.28), low); LL.light(c, L, 9, LL.WARM, lerp(.45, 1.2, low) * ease((T - 69.6) / 1.), lerp(.27, .02, low), him=False)
    with LL.ghost(c, 0., low): tower(c, SH, .40, lerp(.22, 1., low), low)
    with LL.layer(c, 0.): shop(c, SH, 1., mix(WH, GRN, ease((T - BEST) / .4) * 0), 13)
    x = T - BEST; k = .62; P = A3(-2.0, -.4, 3.6); u = T - SEC + .05
    if u > -.25:
        dz = -catch(u, 11, 9, 2.6) if u > 0 else -11 * u
        with LL.layer(c, -.4, cast=.0):
            string(c, P + A3(0, 0, 8), P + A3(0, 0, dz + k * 1.42 * (TH / 2 - .14))); o2 = P + A3(0, 0, dz)
            for i in range(10): slice_(c, i, o2 + A3((-TW / 2 + SW * (i + .5)) * k * 1.42 + (i - 4.5) * .03, 0, 0), np.eye(3), k * 1.42, GRN, 1., 1., 1., 10, fill=ease((T - BEST - .04 * i) / .25))
cam(51.55, 1.0, d=0); cam(60.42, CLOSE, d=0); cam(62.3, .84, d=0); cam(69.48, 1.0, d=0)
