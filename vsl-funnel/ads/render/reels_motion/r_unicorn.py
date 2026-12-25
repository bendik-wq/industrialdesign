"""The dream unicorn buyer. An owner's shop stands on a shelf on the real wall, with a price tag so long that it bends against the real ceiling. He waits. Ten years of sun go over the real wall and over everything on the shelf; what comes in the end is an old horse with a traffic cone.
Then the same ten years once more: the same tag comes down a piece a year and walks into his jar.
Room, sun and shadows: ../lab/years.py. Everything drawn stands in metres on the real wall (s along the wall toward us, t away from it, h up; origin: the corner under the window)."""
import math, os, sys
import cv2, numpy as np
import vert as V, motion as M, years as Y
from motion import *
from vert import at, end, cam
from motion import F
A = Y.A; pi = math.pi; sn, cs = math.sin, math.cos; R = V.R; tEnd = R['len']; HUGE = 1e9
G = Y.Room((4750, 1200), (155, 1198), (2310, 436), (2400, 128), (2480, 370), (3255, 3423))
HS, SD, TF = -.30, .27, .20                                                # the shelf: height of its top, depth; where the actors stand on it
WALLP = [(-900, -1600), (2395, -1600), (2395, 405), (2312, 437), (2312, 1700), (1400, 1650), (900, 1590), (700, 1530), (440, 1560), (330, 1530), (0, 1490), (-900, 1490)]
MK = (52, 46, 42)                                                          # black marker on a white wall
def say_(*w):
    for x in w:
        try: return at(x)
        except ValueError: pass
    raise ValueError(w)
# ---------------------------------------------------------------- when (all from his words)
tWant = end('that you want'); tFive, tTen = at('five years'), say_('10 years', 'ten years'); tTry = at('to try'); tDream, tUni, tBuy = at('dream'), at('unicorn'), at('buyer')
tBy = at('by that time'); tShut, tDown, tWalk, tNoth = at('shut down'), at('down', after=at('shut down')), at('walk away'), at('nothing', after=at('walk away')); cut = lambda i: R['seg'][i][0] / F
tFace1 = min((n / F for n, *_ in R['seg']), key=lambda x: abs(x - end('with nothing')))
tNot = at("they're not getting"); tPrice = at('price', after=tNot); tAfter = at('after', after=tNot); tSo = at('So', after=tNot); tNeed = at('need', after=tSo); tSet = at('settle'); tSome = at('something'); tRath = at('rather'); tNo2 = at('nothing', after=tSome)
tPay = at("I'll pay"); tFace2 = min((n / F for n, *_ in R['seg']), key=lambda x: abs(x - at("I'm basically"))); tOpen2 = min((n / F for n, *_ in R['seg']), key=lambda x: abs(x - tPay)); tMoney = at('money', after=tPay); tPlus = at('plus more'); tPriv = at('privilege'); tOver = at('over time', after=tPriv)
tRather = at("I'd rather"); tPaid = at('paid', after=tRather); tAll = end('at all'); tFace3 = min((n / F for n, *_ in R['seg']), key=lambda x: abs(x - at("it's an option")))
tMark = at('what the market'); tFace3b = min((n / F for n, *_ in R['seg']), key=lambda x: abs(x - tMark)); tToday = at('today'); tGive = at('you can give'); tSomeT = at('over some'); tSur = at("you'd be surprised"); tLast = min((n / F for n, *_ in R['seg']), key=lambda x: abs(x - at("And you'd"))); tWill = at('willing'); tLike = at('something like')
# ---------------------------------------------------------------- pen helpers: figures are flat shapes that stand upright on the shelf
def P(c, *p): """wall metres -> canvas pixels"""; return cv2.perspectiveTransform(np.float64(np.atleast_2d(G.px(*p) if len(p) == 3 else G.px(p[0])))[None], c.X)[0]
def curve(p, closed=False, n=7):
    """a soft line through the points"""
    p = np.asarray(p, float); q = np.vstack([p[-1], p, p[0], p[1]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); u = np.linspace(0, 1, n, endpoint=False)[:, None]; o = []
    for a, b, d, e in zip(q, q[1:], q[2:], q[3:]): o.append(.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u ** 2 + (3 * b - a - 3 * d + e) * u ** 3))
    return np.vstack(o + [p[:1] if closed else p[-1:]])
class Fig:
    """local drawing sheet: x right, z up, 1 = the figure's size in metres"""
    def __init__(s, c, pos, size=1., flip=1, tilt=0.): s.c = c; s.o = P(c, A(pos))[0]; s.k = G.k(*pos) * size * c.X[0, 0]; s.R = A([[cs(tilt), -sn(tilt)], [sn(tilt), cs(tilt)]]); s.f = flip
    def __call__(s, q): q = np.asarray(q, float) @ s.R.T; return s.o + s.k * np.stack([q[..., 0] * s.f, -q[..., 1]], -1)
    def fill(s, q, col=CARD): s.c.fill(s(q), col)
    def line(s, q, w=8, col=WH, p=1., seed=1): s.c.pen(s(q), col, w, p, seed)
    def blob(s, polys, w=8, col=WH, fill=CARD, seed=1):
        """several shapes grown together: one outline round all of them"""
        q = [s(p) for p in polys]
        for i, p in enumerate(q): s.c.pen(np.vstack([p, p[:2]]), col, w * 2, 1, seed + i)
        for p in q: s.c.fill(p, fill)
    def dot(s, x, z, r, col=WH, n=14): a = np.linspace(0, 2 * pi, n, endpoint=False); s.fill(np.stack([x + r * np.cos(a), z + r * np.sin(a)], 1), col)
def limb(p, w0, w1=None):
    """a soft tube along the points"""
    w1 = w0 if w1 is None else w1; q = curve(p, n=6); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1); r = np.linspace(w0, w1, len(q))[:, None] / 2; a = np.linspace(0, pi, 7)[1:-1]; cap = lambda c, u, v, r: [c + r * (v * cs(x) + u * sn(x)) for x in a]
    return np.vstack([q + n * r, cap(q[-1], d[-1], n[-1], r[-1]), (q - n * r)[::-1], cap(q[0], -d[0], -n[0], r[0])])
def ik(a, b, l1, l2, bend):
    """elbow or knee between a and b"""
    a, b = A(a), A(b); d = b - a; L = np.hypot(*d); L_ = min(L, (l1 + l2) * .999); x = (l1 * l1 - l2 * l2 + L_ * L_) / (2 * L_ + 1e-9); h = math.sqrt(max(0, l1 * l1 - x * x)); u = d / (L + 1e-9); return a + u * x + bend * h * A(-u[1], u[0])
mixp = lambda a, b, p: {k: (type(a[k])(lerp(x, y, p) for x, y in zip(a[k], b[k])) if isinstance(a[k], (tuple, list)) else lerp(a[k], b[k], p)) for k in a}
# ---------------------------------------------------------------- the owner: apron, moustache, proud
REST = dict(hip=(0., .37), lean=0., hd=(0., 0.), hl=(-.19, .34), hr=(.19, .34), fl=(-.085, 0.), fr=(.085, 0.), fold=0., look=(0., 0.), turn=0., lid=1., brow=0., mouth=.4, sit=0., comb=0.)
SIT = {**REST, 'hip': (0., .36), 'fl': (-.095, .10), 'fr': (.095, .10), 'sit': 1., 'fold': 1., 'mouth': .1}
def owner(c, pos, p, size=.50, beard=0., old=0., sway=0., flip=1, hold=None, neat=0.):
    f = Fig(c, pos, size, flip); w = 7.5 * float(np.clip(f.k / 420, .5, 1.6)); hx, hz = p['hip']; ch = A(hx + p['lean'], hz + .235); hd = ch + A(p['lean'] * .4 + p['hd'][0], .215 + p['hd'][1]); tn = p['turn'] * .045
    legs = []
    for sd, ft in ((-1, p['fl']), (1, p['fr'])):
        a = A(hx + sd * .062, hz); kn = A(hx + sd * .105, hz - .06) if p['sit'] > .5 else ik(a, ft, .20, .19, sd * .4); legs += [limb([a, kn, A(ft) + A(0, .035)], .088, .070), curve([(ft[0] - .035 + sd * .01, ft[1]), (ft[0] - .04 + sd * .015, ft[1] + .045), (ft[0] + .02 * sd, ft[1] + .06), (ft[0] + .05 + sd * .03, ft[1] + .03), (ft[0] + .05 + sd * .025, ft[1])], True, 4)]
    f.blob(legs, w)
    body = curve([ch + A(-.125, .045), ch + A(0, .075), ch + A(.125, .045), ch + A(.135, -.08), (hx + .118, hz - .03), (hx, hz - .055), (hx - .118, hz - .03), ch + A(-.135, -.08)], True, 5); f.blob([body], w, seed=5)
    ap = curve([ch + A(-.062, .02), ch + A(.062, .02), ch + A(.075, -.07), (hx + .105, hz + .07), (hx + .115, hz - .085), (hx, hz - .10), (hx - .115, hz - .085), (hx - .105, hz + .07), ch + A(-.075, -.07)], True, 4); f.fill(ap, WH); f.line([(hx - .045, hz + .025), (hx - .04, hz - .035), (hx + .04, hz - .035), (hx + .045, hz + .025), (hx - .045, hz + .025)], w * .6, CARD, seed=3); f.line([ch + A(-.055, .02), ch + A(-.075, .06)], w * .8, seed=2); f.line([ch + A(.055, .02), ch + A(.075, .06)], w * .8, seed=4)
    arm = lambda sd, h: (lambda a: limb([a, ik(a, h, .155, .145, -sd * 1.), h], .072, .058))(ch + A(sd * .125, .025))
    def beard_():
        if beard <= .01: return
        L = .10 + beard * (hd[1] - .02); root = hd + A(tn * .6, -.045); n = 9; u = np.linspace(0, 1, n); mid = np.stack([root[0] + sway * u ** 1.6 * .5 + .018 * np.sin(u * 7 + c.T * 1.3) * u, root[1] - .03 - L * u], 1); wd = (.128 * (1 - u ** 2.6 * .86) + .012 * np.sin(u * 9)) * (1 if beard > .3 else .75 + beard * .8); q = np.vstack([mid + np.stack([-wd, 0 * u], 1), (mid + np.stack([wd, 0 * u], 1))[::-1]]); q = curve(q, True, 4); f.c.pen(np.vstack([f(q), f(q)[:2]]), CARD, w * 2.2, 1, 9); hr_ = mix(CARD, WH, cl(old * 1.6)); f.fill(q, hr_)
        for j, x in enumerate((-.55, -.05, .45)): a = .12 + .07 * j; k = (u > a) & (u < .93 - .1 * abs(x)); f.line(mid[k] + np.stack([wd[k] * x, 0 * u[k]], 1), w * .5, CARD if old > .35 else (150, 154, 152), seed=20 + j)
    if p['fold'] > .5:
        q = p['fold']; f.blob([limb([ch + A(-.128, .02), ch + A(-.165, -.115), ch + A(.065, -.075)], .072, .058)], w, seed=11); f.blob([limb([ch + A(.128, .02), ch + A(.165, -.125), ch + A(-.075, -.105)], .072, .058)], w, seed=12); f.blob([curve(ch + A(-.082, -.104) + .034 * np.stack([np.cos(np.linspace(0, 2 * pi, 8, endpoint=False)), np.sin(np.linspace(0, 2 * pi, 8, endpoint=False))], 1), True, 3)], w * .7, CARD, WH, seed=14); beard_()
    else: beard_(); f.blob([arm(-1, p['hl'])], w, seed=11); f.blob([arm(1, p['hr'])], w, seed=12); [f.blob([curve(A(h) + .036 * np.stack([np.cos(np.linspace(0, 2 * pi, 8, endpoint=False)), np.sin(np.linspace(0, 2 * pi, 8, endpoint=False))], 1), True, 3)], w * .7, CARD, WH, seed=14) for h in (p['hl'], p['hr'])]
    # head
    r = .142; ears = [hd + A(sd * (r + .004) + tn * .3, -.005) + .034 * np.stack([np.cos(np.linspace(0, 2 * pi, 10)), np.sin(np.linspace(0, 2 * pi, 10))], 1) for sd in (-1, 1)]; skull = curve([hd + A(-r, .02), hd + A(-.10, .125), hd + A(0, .16), hd + A(.10, .125), hd + A(r, .02), hd + A(.108, -.105), hd + A(0, -.150), hd + A(-.108, -.105)], True, 5); f.blob(ears + [skull], w * .75, CARD, WH, seed=30)
    hair = mix(CARD, WH, cl(old * 1.1)); top = curve([hd + A(-r - .004, .015), hd + A(-.118, .13), hd + A(-.02, .187), hd + A(.10, .150), hd + A(r + .004, .015), hd + A(.112, .062), hd + A(.02 + tn, .098), hd + A(-.07 + tn, .072), hd + A(-.118, .055)], True, 5); f.c.pen(np.vstack([f(top), f(top)[:2]]), CARD, w * 1.3, 1, 31); f.fill(top, hair)
    for j, x in enumerate((-.06, .0, .06)): f.line(curve([hd + A(x + .035, .098 - abs(x) * .3), hd + A(x + .01, .14), hd + A(x - .03, .160 - abs(x) * .3)]), w * .5, CARD if old > .5 else (150, 154, 152), seed=33 + j)
    e = hd + A(tn, .012); lx, lz = p['look']; op = cl(p['lid'])
    if neat > .01: q = curve([hd + A(-.135, .0), hd + A(-.115, -.09), hd + A(0, -.165 - .05 * neat), hd + A(.115, -.09), hd + A(.135, .0), hd + A(.09, -.045), hd + A(tn, -.062), hd + A(-.09, -.045)], True, 4); f.c.pen(np.vstack([f(q), f(q)[:2]]), CARD, w * .8, 1, 48); f.fill(q, hair)
    for sd in (-1, 1):
        x, z = e + A(sd * .052 + lx * .017, lz * .014)
        if op > .2: a = np.linspace(0, 2 * pi, 14, endpoint=False); f.fill(np.stack([x + .0185 * np.cos(a), z + .0235 * (.35 + .65 * op) * np.sin(a)], 1), CARD)
        else: f.line(curve([(x - .026, z), (x, z - .010), (x + .026, z)]), w * .7, CARD, seed=40)
        b = p['brow']; x = (e + A(sd * .054 + lx * .008, 0))[0]; z = e[1] + .056 + max(0., -b) * .014; f.line([(x - .032, z - sd * b * .017), (x + .032, z + sd * b * .017)], w * 1.05, CARD if old < .6 else (110, 112, 110), seed=41 + sd)
    m = hd + A(tn * 1.25, -.062); mo = p['mouth']
    if mo > 1: f.dot(m[0], m[1] - .034, .019 * min(2, mo), CARD, 10)
    else: f.line(curve([m + A(-.032, -.034 + mo * .012), m + A(0, -.038 - mo * .012), m + A(.032, -.034 + mo * .012)]), w * .7, CARD, seed=45)
    q = curve([m + A(0, .012), m + A(.045, .012), m + A(.092, -.018), m + A(.045, -.020), m + A(0, -.012), m + A(-.045, -.020), m + A(-.092, -.018), m + A(-.045, .012)], True, 4); f.c.pen(np.vstack([f(q), f(q)[:2]]), CARD, w * .8, 1, 46); f.fill(q, hair); f.blob([curve(m + A(0, .027) + .020 * np.stack([np.cos(np.linspace(0, 2 * pi, 8, endpoint=False)), np.sin(np.linspace(0, 2 * pi, 8, endpoint=False))], 1), True, 3)], w * .5, CARD, WH, seed=47)
    return f, hd, ch
def stool(c, pos, size=.50):
    f = Fig(c, pos, size); w = 7.; f.blob([limb([(sd * .05, .27), (sd * .10, 0)], .026) for sd in (-1, 1)] + [limb([(-.078, .10), (.078, .10)], .02)], w * .7); f.blob([curve([(-.125, .27), (-.125, .315), (0, .322), (.125, .315), (.125, .27), (0, .262)], True, 4)], w)
# ---------------------------------------------------------------- the horse
def horse_shapes(ph=0., head=0., cone=1., walk=1., step=.10):
    """nose to the left. ph: step phase in turns, head 0 tired .. 1 proud. -> dict of shapes in horse lengths"""
    H = {}; bob = .008 * sn(ph * 4 * pi) * walk; b = lambda x, z: (x, z + bob); sag = .05 * (1 - head)
    H['body'] = curve([b(-.30, .75), b(-.05, .70 - sag), b(.20, .735 - sag * .3), b(.36, .74), b(.47, .66), b(.46, .50), b(.32, .40), b(.02, .355 - sag * .4), b(-.24, .385), b(-.40, .50), b(-.41, .64)], True, 5); L = []
    for x, o, z0 in ((-.27, 0., .46), (-.20, .5, .46), (.36, .75, .52), (.29, .25, .52)):
        q = (ph + o) % 1.; fx = step * (cs(2 * pi * q)) * walk; up = max(0., sn(2 * pi * q)) * .075 * walk; hip = A(x, z0 + bob); ft = A(x + fx, up); kn = ik(hip, ft + A(0, .05), (z0 - .02) * .53, (z0 - .02) * .47, .5 if x < 0 else -.7) ; L.append(limb([hip, kn, ft + A(0, .05)], .105, .055)); L.append(curve([ft + A(-.045, 0), ft + A(-.032, .062), ft + A(.03, .062), ft + A(.036, 0)], True, 3))
    H['far'], H['near'] = L[2:4] + L[6:8], L[:2] + L[4:6]
    a = math.radians(lerp(196, 122, head)) + .04 * sn(ph * 4 * pi) * walk; n0 = A(b(-.31, .62)); n1 = n0 + .40 * A(cs(a), sn(a)); mid = (n0 + n1) / 2 + A(0, .045 + .02 * head); H['neck'] = limb([n0 + A(.04, -.02), mid, n1], .27, .135)
    g = math.radians(lerp(238, 214, head)) + .03 * sn(ph * 4 * pi + 1) * walk; u = A(cs(g), sn(g)); v = A(-u[1], u[0]); v = v if v[1] > 0 else -v; at_ = lambda x, y: n1 + u * x + v * y
    H['head'] = curve([at_(-.05, .055), at_(.06, .082), at_(.19, .055), at_(.285, .045), at_(.325, 0), at_(.29, -.045), at_(.18, -.05), at_(.07, -.09), at_(-.04, -.07)], True, 5); H['ear'] = curve([at_(-.045, .05), at_(-.085, .14), at_(-.01, .085)], True, 3); H['eye'] = at_(.085, .028); H['nos'] = at_(.285, .012); H['mouth'] = [at_(.315, -.022), at_(.25, -.024)]; H['u'], H['v'] = u, v
    cu = lerp(.5, .15, 0) * u + v; cu /= np.hypot(*cu); cv = A(cu[1], -cu[0]); base = at_(.035, .078); k = lambda x, y: base + cu * y + cv * x; H['cone'] = A([k(-.080, .0), k(-.016, .36), k(.016, .36), k(.080, .0)]); H['foot'] = A([k(-.118, -.014), k(-.118, .022), k(.118, .022), k(.118, -.014)]); H['b1'] = A([k(-.061, .108), k(-.045, .20), k(.045, .20), k(.061, .108)]); H['strap'] = curve([k(-.07, 0), at_(.02, -.02), at_(.055, -.10), at_(.10, -.02), k(.07, 0)], n=4)
    H['tail'] = limb([b(.45, .69), b(.54, .60), b(.53, .40 + .02 * sn(ph * 2 * pi)), b(.56 + .03 * sn(ph * 2 * pi + 1), .24)], .045, .075); m = lerp(0, 1, head); H['mane'] = [curve([n0 + (n1 - n0) * q + A(.03, .13 - .03 * q), n0 + (n1 - n0) * q + A(.05 + .02 * m, .06), n0 + (n1 - n0) * q + A(.045, -.01)]) for q in (.12, .34, .56, .78)]; e_ = n1 - n0; nn = A(-e_[1], e_[0]) / np.hypot(*e_); nn = nn if nn[1] > 0 else -nn; H['manef'] = curve([n0 + e_ * q + nn * z for q, z in ((.0, .13), (.3, .135), (.65, .105), (1.0, .075), (1.02, .02), (.86, .045), (.74, .0), (.60, .05), (.47, .005), (.34, .06), (.20, .02), (.08, .07))], True, 4); return H
def horse(c, pos, size=.56, ph=0., head=0., walk=1., lid=.45, look=0., flip=1, cone=1.):
    H = horse_shapes(ph, head, walk=walk); f = Fig(c, pos, size, flip); w = 7.5 * float(np.clip(f.k / 500, .4, 1.5)); f.blob([H['tail']], w * .8, seed=3); f.blob(H['far'], w * .8, seed=5); f.blob([H['body'], H['neck'], H['head'], H['ear']] + H['near'], w, seed=11); f.fill(H['manef'], WH)
    x, z = H['eye']; a = np.linspace(0, 2 * pi, 14, endpoint=False); f.fill(np.stack([x + .026 * np.cos(a), z + np.minimum(.028 * np.sin(a), .028 * (lid * 2 - 1))], 1), WH); f.dot(x - .008 + look * .01, z - .009, .012, CARD, 8); f.line([(x - .034, z + .028 * (lid * 2 - 1) + .006), (x + .034, z + .028 * (lid * 2 - 1) - .002)], w * .8, seed=60); f.dot(*H['nos'], .009, WH, 8); f.line(H['mouth'], w * .6, seed=61); q = (H['body'][20] + H['body'][24]) / 2
    if cone: f.line(H['strap'], w * .7, seed=62); f.blob([H['cone'], H['foot']], w * .8, CARD, RED, seed=63); f.fill(H['b1'], WH)
    return f, H
# ---------------------------------------------------------------- shelf, shop, tag
def shelf(c):
    s0, s1, th = 0., 3.2, .032; B = lambda *q: P(c, A(q))
    for s in (.42, 1.62): q = B((s, .01, HS - th), (s, SD * .86, HS - th), (s, SD * .80, HS - th - .02), (s, .03, HS - .20), (s, .01, HS - .20)); c.fill(q); c.pen(np.vstack([q[2:5], q[:1]]), w=7, seed=s * 10)
    c.fill(B((s0, 0, HS - th), (s1, 0, HS - th), (s1, SD, HS - th), (s0, SD, HS - th))); f = B((s0, SD, HS), (s1, SD, HS), (s1, SD, HS - th), (s0, SD, HS - th)); c.fill(f); c.pen(f[:2], w=9, seed=1); c.pen(f[2:], w=9, seed=2); c.pen(B((s0, 0, HS - th), (s1, 0, HS - th)), w=5, seed=3); c.pen(B((s0, SD, HS), (s0, SD, HS - th)), w=8, seed=4)
SH = (1.13, 1.53, .04, .23, .32)                                           # the shop: s right, s left, t back, t front, height
def shop(c, shut=0., lamp=0., ds=0., k=1.):
    s0, s1, t0, t1, h = SH; s0, s1, h = s0 + ds, s1 + ds, h * k; B = lambda *q: P(c, A(q)); w = 8.
    side = B((s1, t0, HS), (s1, t1, HS), (s1, t1, HS + h), (s1, t0, HS + h)); fr = lambda u, v, t=t1: (s1 + (s0 - s1) * u, t, HS + v * h); front = B(fr(0, 0), fr(1, 0), fr(1, 1), fr(0, 1)); c.fill(side); c.fill(front); c.outline(side, w=w, seed=1); c.outline(front, w=w, seed=2); q = B(fr(-.03, 1.), fr(1.03, 1.), fr(1.03, 1.10), fr(-.03, 1.10)); c.fill(q); c.outline(q, w=w, seed=3)
    glow = mix(CARD, (150, 205, 235), lamp); win = B(fr(.09, .20), fr(.54, .20), fr(.54, .60), fr(.09, .60)); door = B(fr(.63, 0), fr(.89, 0), fr(.89, .60), fr(.63, .60)); c.fill(win, glow); c.outline(win, w=w * .8, seed=5); c.pen(door[[0, 3, 2, 1]], w=w * .8, seed=6); c.pen(B(fr(.315, .20), fr(.315, .60)), w=w * .55, seed=7); c.pen(B(fr(.83, .27), fr(.83, .33)), w=w * .8, seed=8)
    if shut > .01:
        z = .62 * (1 - shut); q = B(fr(.04, z), fr(.95, z), fr(.95, .64), fr(.04, .64)); c.fill(q); c.outline(q, w=w * .7, seed=9)
        for j in range(8):
            v = z + .078 * (j + .5)
            if v < .62: c.pen(B(fr(.06, v), fr(.93, v)), w=w * .5, seed=80 + j)
    n = 7; a = np.linspace(-.04, 1.04, n + 1)
    for i in range(n): x0, x1 = a[i], a[i + 1]; e = np.linspace(0, pi, 6); q = B(fr(x0, .82), fr(x1, .82), *[fr(x1 + (x0 - x1) * j / 5, .64 - .055 * sn(e[j]), t1 + .075) for j in range(6)]); c.fill(q, WH if i % 2 == 0 else CARD); c.pen(np.vstack([q, q[:1]]), w=w * .6, seed=90 + i)
CELL, WT, TT, RB = .185, .24, .15, .06                                     # the tag: one piece, its width, its distance from the wall, how tightly it bends under the ceiling
Z0 = HS + .485; UPL = G.hc - .012 - RB - Z0; ST = SH[0] + .15               # where its first piece begins; how much of it is upright; where it stands
def tagpt(u, x):
    """a point of the tag: u metres along it from its lower end, x across (-.5 .. .5)"""
    if u < UPL: t, h = TT, Z0 + u
    elif u < UPL + RB * pi / 2: a = (u - UPL) / RB; t, h = TT + RB * (1 - cs(a)), Z0 + UPL + RB * sn(a)
    else: t, h = TT + RB + u - UPL - RB * pi / 2, G.hc - .012
    return (ST - x * WT, t, h)
def cell(c, u, col=WH, text='$', line=True, wide=1.):
    a = np.linspace(u, u + CELL, 5); L = P(c, A([tagpt(v, -.5 * wide) for v in a])); Rr = P(c, A([tagpt(v, .5 * wide) for v in a])); c.fill(np.vstack([L, Rr[::-1]])); w = 8. * float(np.clip(np.hypot(*(L[0] - Rr[0])) / 330, .7, 1.6)); c.pen(L, col, w, seed=1); c.pen(Rr, col, w, seed=2)
    for z in ((0, -1) if line else ()): c.pen([L[z], Rr[z]], col, w * .7, seed=3)
    m = lambda q, r, k: q + (r - q) * k; tl, tr, br, bl = L[-1], Rr[-1], Rr[0], L[0]; q = A([m(m(tl, tr, x), m(bl, br, x), y) for x, y in ((.14, .10), (.86, .10), (.86, .90), (.14, .90))]); c.words(text, q, 1, col, fit=True)
def tag(c, n=9, col=WH, off=0., first=0, cols=None):
    """n pieces hang from the first one; off: how far (pieces) the whole tag has slipped down"""
    if n <= 0: return
    q0 = P(c, A(tagpt(0, -.5))[None])[0], P(c, A(tagpt(0, .5))[None])[0]; k = CELL * .36; pt = lambda x, u: P(c, A((ST - x * WT, TT, Z0 - u))[None])[0]; tip = A([q0[0], pt(-.20, k), pt(.20, k), q0[1]]); col0 = cols[0] if cols else col; roof = P(c, A((ST, .14, HS + SH[4] * 1.1))[None])[0]; hole = pt(0, k * .55)
    c.pen(curve([roof + A(-14, 0), hole + A(-10, 4), hole + A(8, -6), roof + A(16, 0)], n=6), WH, 6, seed=4)
    for i in range(first, n):
        u = (i - off) * CELL
        if u > -.02: cell(c, u, cols[i] if cols else col)
    c.fill(tip); c.pen(tip, col0, 8, seed=5); a = np.linspace(0, 2 * pi, 12); c.pen(hole + 13 * np.stack([np.cos(a), np.sin(a)], 1), col0, 6, seed=6)
def ticket(c, pos, size=.15, tilt=0., col=GRN, text='$'):
    """one piece of the tag on its own feet"""
    f = Fig(c, pos, size, 1, tilt); q = A([(-.55, 0), (.55, 0), (.55, .86), (-.55, .86)]); f.fill(q); p = f(q); w = 7.5; c.outline(p, col, w, seed=2); m = p.mean(0); c.words(text, [m + (z - m) * .82 for z in p[[3, 2, 1, 0]]], 1, col, fit=True)
def waddle(c, s0, s1, u, size=.15, steps=7, col=GRN, text='$', t=TF):
    """walks like a wardrobe: from corner to corner"""
    q = u * steps; k = 1 if int(q) % 2 else -1; a = .20 * sn(pi * (q % 1.)) * k * (1 if 0 < u < 1 else 0); ticket(c, (lerp(s0, s1, u), t, HS + abs(a) * size * .5), size, a, col, text)
# ---------------------------------------------------------------- things that grow and small props
def tally(c, n, col=MK, s=1.56, h=-.52, L=.13, gap=.052):
    """years on the wall, five and five"""
    if getattr(c, "shadow", False): return                                 # ink on the wall itself throws no shadow
    for i in range(int(math.ceil(n))):
        p = cl(n - i); r, j = divmod(i, 5); z = h - r * .19
        if j < 4: x = s - j * gap; q = [(x, 0, z), (x + .006 * sn(i * 7), 0, z - L)]
        else: q = [(s + gap * .6, 0, z - L * .82), (s - 3.6 * gap, 0, z - L * .16)]
        c.pen(P(c, A(q)), col, 15, ease(p), seed=100 + i)
_g = np.random.default_rng(12); IVY = []
def _ivy():
    """stems with real side shoots along the shelf's front edge, hanging lower the older they are: (points in wall metres, birth, length of growth)"""
    for s0, dr, b0, ln in ((2.05, -1, .05, 1.0), (0.02, 1, .30, .42), (1.62, -1, .42, .5)):
        n = 26; s = s0 + dr * np.linspace(0, ln, n); z = HS - .02 - .012 * np.sin(np.linspace(0, 14, n) + s0) ; IVY.append((np.stack([s, np.full(n, SD + .01), z], 1), b0, .45))
        for j in range(3, n - 1, 5): m = int(5 + 5 * _g.random()); d = _g.uniform(.06, .20); q = np.linspace(0, 1, m); IVY.append((np.stack([s[j] + dr * .03 * q + .012 * np.sin(q * 7 + j), np.full(m, SD + .012), z[j] - d * q], 1), b0 + .45 * j / n + .05, .3))
_ivy()
LEAF = A([(0, 0), (.30, .30), (.62, .22), (.60, .0), (1., -.02), (.60, -.12), (.55, -.34), (.26, -.26)])
def ivy(c, p):
    if p <= .02: return
    k = G.k(1., SD, HS) * c.X[0, 0]
    for i, (q, b, d) in enumerate(IVY):
        a = cl((p - b) / d)
        if a <= 0: continue
        x = P(c, q); c.pen(x, (46, 52, 40), 9, a, seed=i)
        for j in range(1, len(x), 3 if len(x) > 20 else 2):
            g = ease(cl((a * len(x) - j) / 3.5))
            if g <= .05: continue
            v = x[j] - x[j - 1]; an = math.atan2(v[1], v[0]) + (1.05 if (j // 2 + i) % 2 else -1.05); r = k * .062 * g * (.8 + .4 * ((i * 7 + j * 3) % 5) / 5); L = x[j] + r * LEAF @ A([[cs(an), sn(an)], [-sn(an), cs(an)]]); c.fill(L, (46, 52, 40)); c.pen([x[j], x[j] + (L[4] - x[j]) * .8], (150, 160, 140), 3., seed=j)
def scissors(c, o, ang, size, op):
    """o: the crossing point in canvas pixels, ang: where the blades look, op: how far open"""
    for sd in (1, -1):
        a = ang + sd * op; u = A(cs(a), sn(a)); v = A(-u[1], u[0]) * sd; at_ = lambda x, y: o + size * (u * x + v * y); q = np.stack([at_(*z) for z in ((-.18, -.05), (0, -.075), (.95, .0), (0, .055), (-.18, .05))]); an = np.linspace(0, 2 * pi, 18, endpoint=False); ring = lambda r: np.stack([at_(-.42 + r * 1.15 * cs(z), -.13 + r * sn(z)) for z in an]); O, I = ring(.24), ring(.145)
        c.pen(np.vstack([O, O[:2]]), RED, 15, seed=2); c.fill(O); c.fill(q); c.pen(np.vstack([q, q[:1]]), RED, 9, seed=3); c.pen(np.vstack([I, I[:1]]), RED, 8, seed=4); c.fill(I, CFGBG(c, I))
    c.pen(o + 9 * np.stack([np.cos(np.linspace(0, 6.3, 9)), np.sin(np.linspace(0, 6.3, 9))], 1), RED, 8, seed=5)
def CFGBG(c, q):
    """the wall seen through a hole: its own colour there"""
    b = Y.CFG.get('bg'); m = np.mean(q, 0) * c.K
    if b is None or b.shape[0] != c.im.shape[0]: return Y.KEY if tuple(c.im[0, 0]) == Y.KEY else (200, 200, 200)
    y, x = int(np.clip(m[1], 0, b.shape[0] - 1)), int(np.clip(m[0], 0, b.shape[1] - 1)); return tuple(float(v) for v in b[y, x])
def jar(c, pos, n, size=.40, fall=None):
    """a glass jar with n tickets in it"""
    f = Fig(c, pos, size); q = curve([(-.36, .02), (-.39, .30), (-.37, .66), (-.27, .80), (-.27, .90), (.27, .90), (.27, .80), (.37, .66), (.39, .30), (.36, .02), (0, 0.)], True, 4); f.blob([q], 7.5, seed=1); g = np.random.default_rng(5); k = 0
    for i in range(int(n)):
        r, j = divmod(i, 2); x = (-.17 if j == 0 else .17) + g.uniform(-.03, .03); z = .035 + r * .150; a = g.uniform(-.2, .2); qq = A([(-.155, 0), (.155, 0), (.155, .135), (-.155, .135)]) @ A([[cs(a), sn(a)], [-sn(a), cs(a)]]) + A(x, z); f.fill(qq); p = f(qq); c.outline(p, GRN, 5.5, seed=i); c.words('$', p[[3, 2, 1, 0]], 1, GRN, fit=True)
    f.blob([curve([(-.31, .86), (-.31, .93), (.31, .93), (.31, .86)], True, 3)], 6, seed=2); f.line(curve([(-.30, .62), (-.325, .40), (-.31, .22)]), 5, seed=3); return f
def suitcase(c, f, x, z, a=0., open_=0.):
    r = A([[cs(a), sn(a)], [-sn(a), cs(a)]]); at_ = lambda q: A(q) @ r + A(x, z); f.line(at_([(-.04, 0), (-.035, .035), (.035, .035), (.04, 0)]), 7, seed=1); f.blob([at_([(-.13, 0), (.13, 0), (.13, -.17), (-.13, -.17)])], 7, seed=2); f.line(at_([(-.07, 0), (-.07, -.17)]), 5, seed=3); f.line(at_([(.07, 0), (.07, -.17)]), 5, seed=4)
# ================================================================ the story
OW = .78                                                                   # where he waits
JW, OC = .86, .44                                                          # second half: jar and he
sgm = lambda T, a, b: ease((T - a) / (b - a)); pulse = lambda T, a, d: sn(pi * cl((T - a) / d)) if a < T < a + d else 0.
tOpen = tNot - .45
# ---- years
tY0, tY1 = tWant + .10, tTry + .45
clock1 = Y.clockwork([(0, .03), (tWant, .03), (tWant + .35, .75), (tFive - .1, 1.1), (tFive + .35, 9.), (tTen, 60.), (tTen + .45, 60.), (tY1, .004), (tShut - .3, .004), (tShut + .4, .11), (tWalk + .3, .06), (tFace1, .02)], .40, [(tY1, .728)])
yrs1 = lambda T: float(np.interp(T, [tWant + .5, tFive - .15, tFive + .75, tTen + .62], [0, .8, 5, 10]))
tk = [tPriv - .05, tOver - .75]                                            # a piece of the tag comes down at these moments: two while he says it, the rest while the years run
_u = np.linspace(0, 1, 7); tk += list(tRather + .15 + (tAll - .55 - tRather - .15) * (_u ** .80)); NT = len(tk); JW, OC = .84, .36
clock2 = Y.clockwork([(tOpen2, .02), (tRather - .3, .03), (tRather + .3, .8), (tRather + 1.2, 1.4), (tPaid + .1, 9.), (tPaid + .8, 50.), (tAll - 1., 50.), (tAll - .1, .03), (tFace3, .02)], .40, [(tAll - .1, .45)])
yrs2 = lambda T: float(np.interp(T, [tk[0] + 1.] + [x + .75 for x in tk[1:]] + [tAll + .1], list(range(1, NT + 1)) + [10])) if T > tk[0] + .7 else 0.
clock3 = Y.clockwork([(tFace3b, .02), (tGive - .1, .02), (tGive + .5, .85), (tLast - 1.1, .85), (tLast - .3, .05)], .44)
still_ = lambda h: (lambda T: h + .012 * T)
def clock(T):
    if T < tFace1: return clock1(T)
    if T < tFace2: return .47 + .012 * (T - tOpen)
    if T < tFace3: return clock2(T)
    if T < tFace3b: return .46 + .012 * (T - tFace3)
    if T < tLast: return clock3(T)
    return .40 - .012 * (tEnd - T)
def mix_(T):
    if T < tFace1 - 1e-6: return 1.
    if T < tFace2 - 1e-6: return sgm(T, tOpen, tOpen + .8)
    if T < tOpen2 - 1e-6: return 0.
    if T < tFace3 - 1e-6: return 1.
    return 1.
# ---- A: the wait
STAND = {**REST, 'hip': (0., .40)}
def walkpose(ph, base=STAND): q = ph * 2 * pi; return {**base, 'fl': (.10 * sn(q), max(0, cs(q)) * .05), 'fr': (-.10 * sn(q), max(0, -cs(q)) * .05), 'hip': (0, .395 + .008 * cs(2 * q))}
tUp = tDream + .12; HS0 = [tBuy + .16, tBuy + .74, tBuy + 1.02]                      # horse: seen in the window, at the corner, down on the shelf
def ghostpath(T): return float(np.interp(T, [tTry + .45, tDream + .22, tUni + .30, HS0[0] + .05, HS0[1]], [2.7, .70, .665, .54, .02]))
def ghosts(T):
    if not tTry + .5 < T < HS0[1] + .05: return ()
    t = ghostpath(T); mv = 1. if T < tDream + .22 or T > tUni + .32 else .0; H = horse_shapes((2.75 - t) / .40, 1. + .16 * sn(pi * cl((T - tUni + .08) / .5)), walk=mv); k = .52; return ([[(G.sw + .01, t + (x + .22) * k * 1.12, z * k * 1.12 - .02) for x, z in q] for q in H['far'] + H['near'] + [H['body'], H['neck'], H['head'], H['tail'], H['cone'], H['ear']]],)
def sceneA(c, T):
    y = yrs1(T); shelf(c); tag(c, 9); shop(c, shut=sgm(T, tShut + .05, tDown + .25) if T > tShut else 0., lamp=.0); ivy(c, y / 10); tally(c, y)
    p = dict(SIT); s = OW
    p['look'] = tuple(keys(T, (0, (.0, .0)), (.35, (.0, .0)), (.55, (-1., 1.)), (1.15, (-1., 1.)), (1.4, (.0, .1)), (tWant + .1, (.0, .1)), (tWant + .4, (1., .3)), (tTry + .5, (1., .1)), (tTry + .8, (-1., .4)), (tBuy - .1, (.9, .4)), (HS0[2], (1., .1)), (HS0[2] + .4, (1., -.4)), (HS0[2] + .85, (1., -.4)), (HS0[2] + 1.1, (0., 0.)))); p['turn'] = keys(T, (0, 0.), (.35, 0.), (.55, -.8), (1.15, -.8), (1.4, 0.), (tWant + .1, 0.), (tWant + .4, .8), (tTry + .5, .8), (tTry + .8, -1.), (tBuy - .1, 1.), (HS0[2] + .85, 1.), (HS0[2] + 1.1, 0.))
    p['hd'] = (0, -.012 * y / 10 * (T < tTry + .6)); p['lid'] = 0. if pulse(T, 1.5, .16) or pulse(T, tWant + .75, .18) or pulse(T, HS0[2] + .62, .16) else 1.; p['brow'] = keys(T, (0, .25), (tTry + .55, .1), (tTry + .75, -.9), (HS0[1], -.9), (HS0[2] + .2, 0.)); p['mouth'] = keys(T, (0, .2), (tTry + .6, .1), (tTry + .8, 1.8), (tUni, 1.), (HS0[1], 1.), (HS0[2] + .1, -.6))
    st = sgm(T, tUp, tUp + .34); s = OW + .15 * sgm(T, HS0[2] - .1, HS0[2] + .5)
    if st > 0:
        comb = tUni - .05 < T < HS0[2]; q = dict(STAND); a = T * 2.6 * 2 * pi / 2; q['hr'] = (.10, lerp(.62, .34, .5 - .5 * cs(a))) if comb else (.17, .36); q['hl'] = (-.12, .52) if comb else (-.18, .35); q.update({k: p[k] for k in ('look', 'turn', 'hd', 'lid', 'brow', 'mouth')}); p = mixp({**p, 'fold': p['fold'] if st < .3 else 0.}, {**q, 'sit': 0. if st > .5 else 1.}, st); p['hip'] = (0, p['hip'][1] + .06 * sn(pi * st)); p['sit'] = 0. if st > .5 else 1.; p['fold'] = 1. if st < .3 else 0.
    wk = cl((T - (tDown + .0)) / (tFace1 - tDown)); sway = .02 * sn(T * 2); z = HS
    if wk > 0: s = OW + .15 + 1.0 * wk ** 1.15; q = walkpose(wk * 3.2); q.update(look=(-1., -.5), turn=-1., brow=.0, mouth=-.8, hd=(-.015, -.03), lid=.75, lean=-.02, hl=(-.17, .33), hr=(.17, .34)); p = mixp(p, q, sgm(T, tDown, tDown + .3)); p['fold'] = p['sit'] = 0.; sway = .20 * sgm(T, tDown, tDown + .5)
    stool(c, (OW, TF - .02, HS))
    if HS0[0] - .4 < T:                                                    # the buyer
        if T < HS0[1]: u = (T - HS0[0]) / (HS0[1] - HS0[0]); t = lerp(.80, .16, u); horse(c, (-.02, t, 0.), .50, (2.75 - t) / .40, .12)
        else: u = cl((T - HS0[1]) / (HS0[2] - HS0[1])); v = sgm(T, HS0[2] - .05, HS0[2] + .5); hp = (lerp(-.02, .10, u) + .06 * v, lerp(.16, TF, u), lerp(0, HS, u ** 1.6) + .07 * sn(pi * u) * (1 - u)); horse(c, hp, lerp(.48, .52, u), v * .8, .05 + .42 * sgm(T, HS0[2] + .25, HS0[2] + .8) - .4 * sgm(T, tShut - .1, tShut + .5), walk=1 - v * .9 if v < 1 else 0., lid=.45 if not 0 < pulse(T, HS0[2] + 1., .22) else .1, look=-.6)
    f, hd, ch = owner(c, (s, TF, z + (.0 if st > 0 or True else 0)), p, beard=.02 + 1.12 * (y / 10) ** 1.1 if y > 0 else 0., old=y / 10, sway=sway)
    if tUni - .05 < T < HS0[2] and st > .9: x, zz = p['hr']; f.blob([A([(x - .06, zz - .015), (x + .045, zz - .015), (x + .045, zz + .02), (x - .06, zz + .02)])], 5, seed=70); [f.line([(x - .05 + .02 * i, zz - .015), (x - .05 + .02 * i, zz - .05)], 4, seed=71) for i in range(5)]
    if wk > 0: suitcase(c, f, p['hl'][0], p['hl'][1], .10 * sn(wk * 3.2 * 4 * pi))
# ---- B: the scissors
SN = [(tPrice + .02, 9, 5), (tAfter + .28, 5, 3), (tSet + .10, 3, 1)]
def sceneB(c, T):
    n = 9
    for t, a, b in SN: n = b if T >= t else n
    p = dict(STAND); took = sgm(T, tSome + .1, tSome + .55)
    shelf(c); shop(c); up = sgm(T, tOpen + .8, tPrice - .1); k = max(0, max([i for i, x in enumerate(SN) if T >= x[0]] or [-1])); hit = pulse(T, SN[k][0], .5)
    if took < .5: tag(c, n)
    for t, a, b in SN:                                                     # what was cut off comes down
        for i in range(b, a):
            g = T - t - .03 * (i - b)
            if 0 < g < 1.1: x, y_, h = tagpt((i + .5) * CELL, 0); q = np.random.default_rng(i * 5 + a); ticket(c, (x + (q.random() - .7) * .5 * g, y_ + .12 + .5 * g, h - .1 - 3.4 * g * g), .19, (q.random() - .5) * 7 * g, RED)
    p['look'] = tuple(keys(T, (tOpen, (0., 0.)), (tPrice - .35, (-1., 1.)), (SN[2][0] + .5, (-1., .8)), (tSome + .4, (-.4, -1.)), (tNo2 + .1, (0., 0.)))); p['turn'] = keys(T, (tOpen, 0.), (tPrice - .35, -1.), (tSome + .4, -.4), (tNo2 + .1, 0.)); p['brow'] = keys(T, (tOpen, 0.), (tPrice, .0), (tPrice + .15, -1.), (tSo + .2, -.7), (tNeed, .3), (tSome + .5, -.2)); p['mouth'] = keys(T, (tOpen, .2), (tPrice, .1), (tPrice + .12, 1.8), (tAfter, 1.4), (tNeed, -.6), (tSome + .6, -.3), (tNo2 + .3, .5)); p['lid'] = 0. if pulse(T, tNeed - .4, .18) or pulse(T, tNo2 - .2, .16) else 1.
    p['hl'] = tuple(keys(T, (tPrice, (-.18, .35)), (tPrice + .2, (-.24, .80)), (tAfter + .5, (-.22, .78)), (tNeed, (-.18, .36)), (tSome, (-.20, .40)), (tSome + .45, (-.165, .40)))); p['hr'] = tuple(keys(T, (tPrice, (.18, .35)), (tPrice + .2, (.24, .80)), (tAfter + .5, (.22, .78)), (tNeed, (.18, .36)), (tSome, (.18, .36)), (tSome + .45, (.165, .40))))
    f, hd, ch = owner(c, (OW + .02, TF, HS), p)
    if took >= .5 or took > 0: s0 = A(tagpt(.5 * CELL, 0)); s1 = A((OW + .02, TF + .01, HS + .150)); u = took; pos = s0 + (s1 - s0) * u; pos[2] += .10 * sn(pi * u); took >= .02 and ticket(c, pos, lerp(.21, .17, u), .25 * sn(pi * u), WH); [f.blob([curve(A(h) + .036 * np.stack([np.cos(np.linspace(0, 2 * pi, 8, endpoint=False)), np.sin(np.linspace(0, 2 * pi, 8, endpoint=False))], 1), True, 3)], 5, CARD, WH, seed=14) for h in (p['hl'], p['hr'])] if u > .9 else None
    # the scissors come, look for the line, bite
    tin = tOpen + .75
    if T > tin:
        at_ = lambda n_: P(c, A(tagpt(n_ * CELL, .5)))[0]; tgt = keys(T, (tin, at_(5) + A(900, -300)), (SN[0][0] - .22, at_(5) + A(150, -30)), (SN[0][0] + .15, at_(5) + A(120, -20)), (SN[1][0] - .2, at_(3) + A(150, -30)), (SN[1][0] + .3, at_(3) + A(170, -40)), (tNeed - .3, at_(1) + A(330, -190)), (tSet - .35, at_(1) + A(300, -170)), (SN[2][0] - .08, at_(1) + A(150, -20)), (SN[2][0] + .25, at_(1) + A(170, -30)), (tRath + .5, at_(5) + A(1300, -500)))
        op = .42
        for t, *_ in SN: op = min(op, .42 - .40 * (sgm(T, t - .13, t) - sgm(T, t + .16, t + .45)))
        scissors(c, np.asarray(tgt), pi - .12 + .05 * sn(T * 2.2), 310, max(.02, op))
# ---- C: the same money, over time
def sceneC(c, T):
    grow = np.interp(T, [tPay + .25, tMoney + .75], [1, 10]); n = int(min(10, grow)) if T < tMoney + .8 else 10; n = min(NT, n); gone = 0; off = 0.
    for t in tk: gone += T >= t; off += sgm(T, t + .02, t + .34)
    shelf(c); y = yrs2(T); tally(c, y, (70, 150, 40)); left = NT - gone
    cols = [GRN] * NT; left > 0 and tag(c, max(n, 0) if T < tk[0] else NT, GRN, off, gone, cols); shop(c)
    inn = 0; plusT = tPlus + .08
    p = {**SIT, 'fold': 0., 'hl': (-.20, .50), 'hr': (.10, .33)}; old = cl(y / 10); p['mouth'] = keys(T, (tOpen2, .1), (tMoney, 1.6), (tMoney + .7, .6), (tPriv, .5), (tAll, 1.)); p['brow'] = keys(T, (tOpen2, .1), (tPay + .3, -.8), (tPriv, -.1)); p['look'] = tuple(keys(T, (tOpen2, (0., 0.)), (tPay + .2, (-1., .3)), (tMoney + .4, (-1., 1.)), (tPlus, (-1., 1.)), (plusT + .35, (-.9, -.8)), (tPriv, (-1., .2)), (tAll - .4, (-1., -.1)), (tAll + .2, (0., 0.)))); p['turn'] = keys(T, (tOpen2, 0.), (tPay + .2, -.9), (tAll - .4, -.9), (tAll + .2, 0.)); p['lid'] = 0. if pulse(T, tPlus - .3, .16) or pulse(T, tOver + .1, .16) or pulse(T, tAll + .4, .2) else 1.
    glad = max([pulse(T, t + float(np.interp(t, [tRather, tPaid, tAll], [1.25, .95, .85])) - .06, .34) for t in tk]); p['hd'] = (0., .022 * glad); p['hl'] = (-.20 - .03 * glad, .50 + .10 * glad)
    for i, t in enumerate(tk):                                             # drop, walk, jump
        d = np.interp(t, [tRather, tPaid, tAll], [1.25, .95, .85]); a = .22; h = .30; g = T - t
        if g >= d: inn += 1; continue
        if g < 0: continue
        if g < a: u = g / a; ticket(c, (ST, TF, lerp(Z0 - .05, HS, u * u)), .185, 0.)
        elif g < d - h: waddle(c, ST, JW + .20, (g - a) / (d - h - a), .185, 3)
        else: u = (g - d + h) / h; ticket(c, (lerp(JW + .20, JW, u), TF, HS + .30 * u + .34 * sn(pi * u) * (1 - .35 * u)), .185 * (1 - .15 * u), 1.2 * u)
    extra = T > plusT; jn = inn + (T > tPriv + .02)
    jar(c, (JW, TF, HS), jn)
    if extra:                                                              # plus more: it comes down by itself, waits to be seen, and is his
        g = T - plusT; e_ = tPriv - .28 - plusT
        if g < e_ + .30: u = seg(g, e_, .30); z = lerp(1.25, .52, out(seg(g, 0, .55), 4)) + .006 * sn(g * 5); ticket(c, (JW, TF + .01, HS + lerp(z, .20, u * u)), lerp(.25, .17, u), .06 * sn(g * 4) * (1 - u), GRN, '+')
    stool(c, (OC, TF - .02, HS)); owner(c, (OC, TF, HS), p, old=old, neat=ease(cl((y - 5) / 4)))
# ---- E: the deck chair, and next door
def deck(c, s, T, u=1., lying=True):
    """u: how far unfolded"""
    f = Fig(c, (s, TF, HS), .56); w = 7.5; q = lambda P_: [(x * (1.22 - .22 * u), .02 + z * u) for x, z in P_]
    f.blob([limb(q([(-.50, .0), (.34, .62)]), .035)], w * .7, seed=1); f.blob([limb(q([(.30, 0), (-.36, .36)]), .035)], w * .7, seed=2); sl = curve(q([(-.42, .34), (-.22, .20), (.02, .20), (.20, .38), (.34, .62)])); f.line(sl, w * 1.7, seed=3)
    if not lying: return f
    br = .006 * sn(T * 1.9); body = [limb([(.20, .50 + br), (.02, .31 + br), (-.12, .30)], .20, .16), limb([(-.10, .30), (-.36, .43), (-.62, .30)], .10, .075), limb([(-.10, .30), (-.30, .40), (-.60, .37)], .10, .075)]; f.blob(body, w, seed=5); f.fill(limb([(.13, .47 + br), (.02, .36 + br), (-.08, .345)], .10, .10), WH); f.blob([curve([(-.60, .33), (-.68, .34), (-.69, .45), (-.62, .45), (-.58, .39)], True, 4), curve([(-.62, .26), (-.70, .27), (-.71, .38), (-.64, .38), (-.60, .33)], True, 4)], w, seed=6)
    hd = A(.30, .70 + br); a = np.linspace(0, 2 * pi, 18, endpoint=False); f.blob([limb([(.16, .50 + br), (.10, .36 + br), (-.10, .37 + br)], .07, .06)], w, seed=8); f.blob([curve(A(-.12, .375 + br) + .034 * np.stack([np.cos(a), np.sin(a)], 1)[::2], True, 2)], w * .7, CARD, WH, seed=14); f.blob([np.stack([hd[0] + .145 * np.cos(a), hd[1] + .15 * np.sin(a)], 1)], w * .75, CARD, WH, seed=7); bq = lambda q: (f.c.pen(np.vstack([f(q), f(q)[:2]]), CARD, w * .8, 1, 48), f.fill(q, WH)); bq(curve([hd + A(-.10, -.10), hd + A(-.19, -.17), hd + A(-.02, -.20), hd + A(.10, -.09), hd + A(.0, -.06)], True, 4)); bq(curve([hd + A(-.14, -.035), hd + A(-.05, -.01), hd + A(0, -.05), hd + A(-.08, -.075), hd + A(-.17, -.075)], True, 4))
    f.fill(curve([hd + A(-.155, .055), hd + A(-.035, .05), hd + A(-.05, -.01), hd + A(-.135, -.012)], True, 3), CARD); f.line([hd + A(-.05, .045), hd + A(.10, .035)], w * .8, CARD, seed=9)
    hat = curve([hd + A(-.23, .075), hd + A(-.10, .10), hd + A(-.09, .20), hd + A(.02, .235), hd + A(.12, .19), hd + A(.13, .09), hd + A(.22, .05), hd + A(0, .055)], True, 4); f.blob([hat], w, seed=10); f.line([hd + A(-.095, .115), hd + A(.128, .105)], w * 1.1, seed=11); return f
DK, tCh, tLie = 1.34, at('what they think'), at('what they do')
def sceneC2(c, T):
    """what he does deserve: a deck chair. It takes two tries, as it always does"""
    shelf(c); jar(c, (JW, TF, HS), 10); u = float(keys(T, (tCh - .25, 0.), (tCh + .40, .92), (tCh + .60, .92), (tCh + .78, .05), (tCh + 1.35, .05), (tCh + 1.95, 1.))); j = seg(T, tLie - .12, .62); land = j >= 1
    if T > tCh - .3: deck(c, DK, T, u, land)
    if not land:
        s = float(keys(T, (tFace3, OC), (tFace3 + .9, OC))); p = {**STAND, 'hl': (-.17, .36), 'hr': (.17, .36), 'mouth': .6, 'look': (-1., .1), 'turn': -.9}
        up = sgm(T, tFace3 + .25, tFace3 + .6); p = mixp({**SIT, 'fold': 0., 'hl': (-.20, .50), 'hr': (.10, .33), 'mouth': 1., 'look': (-1., -.1), 'turn': -.9, 'sit': 0.}, p, up); p['sit'] = 1. if up < .5 else 0.; q = pulse(T, tCh + .62, .55); p['brow'] = -q; p['lid'] = 0. if pulse(T, tCh + 1.12, .16) else 1.
        if j > 0: u_ = ease(j); s, z = lerp(OC, DK - .05, u_), .30 * sn(pi * j) + .16 * j; p.update(hl=(-.22, .85), hr=(.22, .85), mouth=1.5)
        else: z = .035 * sn(pi * up)
        stool(c, (OC, TF - .02, HS)); owner(c, (s, TF + .01, HS + z), p, old=1., neat=1.)
    else: stool(c, (OC, TF - .02, HS))
# ---- D: too tall for today, long enough for a row
CS = 1.02                                                                   # where the pile stands
def sceneD(c, T):
    shelf(c); u0 = tGive + .05
    for i in reversed(range(9)):
        a = sgm(T, u0 + .20 * i, u0 + .20 * i + .6); s = .20; h = HS + i * .172; over = h - (G.hc - .175); b = A((CS, TF, h)) if over < 0 else A((CS, TF + over, G.hc - .175)); e = A((.70 + .275 * i, TF + .03, HS)); q = b + (e - b) * a; q[2] += .12 * sn(pi * a); jolt = pulse(T, tToday - .05, .55); q[2] += .012 * abs(sn((T - tToday) * 22)) * jolt * (i > 0) * (1 - a); ticket(c, q, s, .10 * sn(pi * a) + .05 * jolt * sn(T * 30 + i) * (1 - a), GRN if a > .5 else WH)
    g = sgm(T, u0 + .5, u0 + 1.2); owner(c, (.27, TF, HS), {**STAND, 'look': (-1., lerp(1., -.3, g)), 'turn': -.9, 'mouth': lerp(-.5, .9, g), 'brow': lerp(.0, -.4, g), 'hl': (-.17, .36), 'hr': (.17, .36)})
# ---- E: and next door
tArr = tLast + 2.35                                                        # next door has arrived
E_ = lambda T, a, b: ease((T - tLast - a) / (b - a))
def sceneE(c, T):
    """he retires: the old horse pulls the deck chair out of the picture, he does not look up. Close behind it, the same way, next door pushes its own shop into the free place, up goes the same tag, and it all begins again"""
    shelf(c); g = max(0., T - tLast); dx = .11 * g + .245 * g * g; s = 1.08 + dx; hs = s + .69
    if g > .75:                                                            # the neighbour: pushes, puts down his stool, sits, looks up at his price, folds his arms
        d = -1.10 * (1 - E_(T, .75, 2.35)); shop(c, ds=d); n = np.interp(T, [tArr - .12, tArr + .72], [0, 9]); n > .5 and tag(c, int(n + .5)); back = E_(T, 2.27, 2.57); sp = lerp(OW + .16 + d, OW, back)
        if sp > .03 or back > 0:
            w = walkpose((d + 1.10) * 2.6 + back * .5); push_ = 1 - E_(T, 2.23, 2.40); p = {**w, 'hl': (lerp(-.18, -.27, push_), lerp(.36, .56, push_)), 'hr': (.20, .40), 'look': (-1., .1), 'turn': -1., 'mouth': .3, 'lean': -.03 * push_, 'brow': .1}
            si = E_(T, 2.50, 2.74); p = mixp(p, {**SIT, 'fold': 0., 'sit': 0., 'brow': .25, 'mouth': .2}, si); p['sit'] = 1. if si > .5 else 0.; p['fold'] = 1. if g > 2.90 else 0.; up = E_(T, 2.52, 2.68) * (1 - E_(T, 3.02, 3.20)); p['look'] = (lerp(p['look'][0], -1., up), lerp(p['look'][1], 1., up)); p['turn'] = lerp(p['turn'], -.8, up); p['lid'] = 0. if pulse(T, tLast + 3.03, .15) else 1.
            q = E_(T, 2.23, 2.44); stool(c, (lerp(sp - .15, OW, q) if q < 1 else OW, TF - .02, HS + .11 * (1 - q))); owner(c, (sp, TF, HS + .03 * sn(pi * si)), p)
    if s - .5 < 2.1:
        jar(c, (s - .36, TF, HS), 10); horse(c, (hs, TF - .02, HS), .48, dx / .23 * .5, .04, lid=.4)
        a, b = P(c, (hs - .16, TF, HS + .33))[0], P(c, (s + .20, TF + .01, HS + .20))[0]; sag = 6 + 30 * math.exp(-g * 5); l = curve([a, (a + b) / 2 + A(0, sag), b], n=8); c.pen(l, CARD, 16, seed=3); c.pen(l, WH, 7, seed=3); deck(c, s, T)
def everything(c):
    T = c.T; c.X = Y.place(T)
    if T < tFace1 - 1e-6: sceneA(c, T)
    elif tOpen <= T < tFace2 - 1e-6: sceneB(c, T)
    elif tOpen2 - 1e-6 <= T < tFace3 - 1e-6: sceneC(c, T)
    elif tFace3 - 1e-6 <= T < tFace3b - 1e-6: sceneC2(c, T)
    elif tFace3b - 1e-6 <= T < tLast - 1e-6: sceneD(c, T)
    elif T >= tLast - 1e-6: sceneE(c, T)
def reg(a, b, nm):
    def f(c, t): everything(c)
    f.__name__ = nm; shot(a, b, dim=0)(f)
reg(-1., tFace1, 'wait'); reg(tOpen, tFace2, 'scissors'); reg(tOpen2 - .45, tFace3, 'over_time'); reg(tFace3 - .45, tFace3b, 'what_he_deserves'); reg(tFace3b - .45, tLast, 'row'); reg(tLast - .45, tEnd + 1, 'deck_chair')      # everything() itself starts and stops them on the cut
# ---- the camera: in every wide picture the room stands still, at the same place on the frame (only he moves in it); close up it is the bench's own framing of his face
S1, L1, L3, L4 = 1.35, 1150., 850., 640.                                   # L3: he leans over there, the stage follows him
LOCK = [(-1., S1, L1, 0), (HS0[2] - .1, 1.62, 1420., .8), (tDown + .1, S1, L1, .9), (tFace1, 0, 0, 0), (tOpen, S1, L1, .9), (tFace2, 0, 0, 0), (tOpen2, S1, L1, 0), (tFace3, S1, L3, 0), (tLast, S1, L4, 0), (tLast + 1.08, S1, L1, 1.45)]
cam(0, V.S0, .5, 0); _view = V.view
def lens_(T):
    """(size, left column, 0..1 how much of it instead of the face framing)"""
    Tf = round(T * F) / F + 1e-6; s, l, k = S1, L1, 1.
    for t, s1, l1, d in LOCK:
        if (T if d > 0 else Tf) < t: break
        e = ease((T - t) / d) if d > 0 else 1.
        if s1 == 0: k = 0.; continue
        s, l, k = (s * (s1 / s) ** e, lerp(l, l1, e), k) if k > .999 else (s1, l1, e)
    return s, l, k
def view(T):
    s, l, k = lens_(T); a = _view(T) if k < .999 else None
    if k < .001: return a
    b = Y.locked(T, s, l); return b if a is None else a * (1 - k) + b * k
def camera(T): s, l, k = lens_(T); return lerp(V.S0, s, k), .5
V.view = view; V.viewr = view; M.VIEW = view; M.VIEWR = view; V.camera = camera
V.CAPY.append((0, 999, 3060.))
Y.install(G, clock, mix_, everything, (0, 3.2, HS - .035, HS, SD), ghosts=ghosts, wall=WALLP, delta=TF)
def mood(T):
    """the golden hour of the unicorn: the light stands taller and warmer, the room steps back"""
    k = sgm(T, tTry + .1, tTry + .6) * (1 - sgm(T, HS0[2], HS0[2] + .8)); return .62 * k, 1 + .35 * k, 1 - .20 * k
Y.CFG['light'].mood = mood; Y.CFG['light'].cuts = [tFace1, tFace2, tOpen2, tFace3, tFace3b, tLast]
_sound = V.sound
def sound(a=0, b=None):
    """his last word is "that"; the next sentence starts a tenth of a second later. So his voice is out before it, and the quiet of the same room carries the last pictures"""
    o, sr = _sound(a, b); a_ = round(a / F * sr); t = (a_ + np.arange(len(o))) / sr; q = end('something like that')
    if t[-1] < q: return o, sr
    z0 = round((tFace3b - .29) * F); room, _ = _sound(z0, z0 + 5)      # his quietest pause
    room = room.astype(np.float32); k = np.clip((t - q) / .085, 0, 1); v = np.cos(k * pi / 2); i = np.arange(len(o)) % (2 * len(room) - 2); i = np.where(i < len(room), i, 2 * len(room) - 2 - i); out_ = np.clip((R['len'] - t) / .04, 0, 1)
    return (o * v[:, None] + room[i] * (np.sin(k * pi / 2) * out_)[:, None]).clip(-32768, 32767).astype(np.int16), sr
V.sound = sound
