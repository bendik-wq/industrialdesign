"""two_sec: "Every deal takes two seconds". The bank is a sleeping giant, the cash flow of a business is his blanket. Too short: his feet stick out, NO. Exactly as long: until he turns over. One and a half times: he snores.
Technique: ../lab/coverlet.py (cloth with a length), bakes ../longform/sims/coverlet_two_sec.py, notes ../lab/coverlet.md. The place is the real Pilates studio (rebuilt empty room); what he says in the garage below is shown as the untouched picture only."""
import math, os
import cv2, numpy as np
import vert as V, motion as M, coverlet as C, blend_ink as B, giant_ink as G, giant_ink_parts as P, coverlet_parts as Q
import coverlet_two_sec as BK
from motion import WH, GRN, RED, CARD, ease, lerp, cl, keys, spring, shot, out
from vert import at, end, cam, CAPY, S0
F = M.F; ar = lambda *a: np.array(a, float)
cut = lambda T: round(T * F) / F                                             # a cut belongs to a whole frame
# ---- the cut list: (from, to, what). hero = the bed in the empty studio, him = he and the bed, face = the untouched picture
E1 = cut(at('net') - .04)
T_TURN = cut(at('EBITDA', 1) - .30); T_BANK = cut(at('when you go') - .19); T_PAY = cut(at('Because') - .11); T_FACE = cut(at('we need to pay') - .34); T_KNIT = cut(at('we best damn') - .1); T_SHIT = cut(at('afford') - .05); T_HOLE = cut(at('we cannot afford', 1) - .25)
T_SAVE = cut(at("We can't afford") - .15); T_ILL = cut(at('businesses that we need') - .1); T_PICK = cut(at('we cannot afford to pick') + .0); T_COLD = cut(at('even consider') - .12); T_RULE = cut(at('That is a golden') - .11); T_LAST = cut(at('free cash flow covering') - .1); T_END = V.R['len']
HERO = [(0., E1), (T_TURN, T_BANK), (T_PAY, T_FACE), (T_KNIT, T_SHIT), (T_HOLE, T_SAVE), (T_ILL, T_PICK), (T_COLD, T_END + 1)]
hero = lambda T: any(a - .02 <= T < b - .02 for a, b in HERO)
_v0, _w0 = V.view, V.viewr
SR, SX, SY = 1.30, 1930., 560.                                               # the empty studio: size of the picture, which source x is in the middle, where its top edge lies
def zoom(T):
    """how near the camera is to the thing it looks at (0 = the whole bed)"""
    T = T + .02                                                                # (the open shutter of the first frame after a cut may not still see the shot before)
    if T < T_TURN: return 1 - ease((T + .15) / 2.3)
    if T_KNIT <= T < T_SHIT: return 1 - ease((T - T_KNIT - 1.0) / 3.4)
    if T_ILL <= T < T_PICK: return 1. - .10 * ease((T - T_ILL) / 4)
    if T_COLD <= T < T_RULE: return .5 + .2 * ease((T - T_COLD) / 2.5)
    return 0.
def near(T):
    """(what it looks at, how large) for that"""
    z = zoom(T); T = T + .02; a, k = ((0, .4, 1.45), .30) if T < T_TURN else ((0, .0, 1.75), .46) if T < T_PICK else ((0, 3.4, 1.7), .45); return z, ar(*a), k
def far(T):
    """for the tape the camera steps back, and comes home while the last blanket falls"""; T = T + .02; return 0. if T < T_RULE else 1 - ease((T - T_LAST - .15) / 1.1)
def _set(T): z, _, k = near(T) if hero(T) else (0, 0, 0); q = (1 + k * z) ** .5 * (1 - .15 * far(T)); y = lerp(2060., SY, far(T)); return ar((SR * q, 0, 1080 - SX * SR * q), (0, SR * q, y - (y - SY) * q), (0, 0, 1.))
V.view = M.VIEW = lambda T: _set(T) if hero(T) else _v0(T)
V.viewr = M.VIEWR = lambda T: _set(T) if hero(T) else _w0(T)
def gone(im, ctx):
    """in the hero shots nobody is in front of the bed: his picture belongs to another place"""
    if hero(ctx['T']): ctx['matte'][:] = 0
    return im
M.HOOKS['him'].insert(0, gone); V.DUSK[0] = 0.; M.wake = lambda *a, **k: []
def scraps(im, ctx):
    """against the dark blanket bits of the bright glass wall show in his hair and beside his neck, on the right of the picture only. There, at his very edge, what is light and has no skin colour at all belongs to the old background. The left side (his bright cheek and ear by the window) is never touched"""
    if not T_BANK - .02 <= ctx['T'] < T_PAY: return im
    m = ctx['matte']; k = ctx['K'] * 2; h = M.head(ctx['T']); x0 = int((h['x'] + .27 * (h['right'] - h['left'])) * ctx['K']); y1 = int((h['top'] + 1.75 * (h['right'] - h['left'])) * ctx['K']); q = m[:y1, x0:]; g = im[:y1, x0:]
    if not q.size: return im
    r = max(3, int(22 * k) | 1); core = cv2.erode(np.uint8(q > .9), np.ones((r, r), np.uint8)); band = (q > .004) & (core == 0); f = cv2.GaussianBlur(g, (0, 0), max(.5, 1.1 * k)).astype(np.float32); y = f.mean(2); skin = np.clip((f[..., 2] - f[..., 0] - 5) / 8, 0, 1); skin = cv2.dilate(skin, np.ones((max(3, int(7 * k) | 1),) * 2, np.uint8)); old = np.clip((y - 48) / 26, 0, 1) * (1 - skin) * band
    q *= 1 - np.clip(cv2.GaussianBlur(old.astype(np.float32), (0, 0), .8 * k + .3) * 1.4, 0, 1); return im
M.HOOKS['him'].append(scraps)
cam(0, 1., d=0)
for t, s, x in ((E1, S0, .5), (T_TURN, 1., .5), (T_BANK, 1., .40), (T_PAY, 1., .5), (T_FACE, S0, .5), (T_KNIT, 1., .5), (T_SHIT, S0, .5), (T_HOLE, 1., .5), (T_SAVE, S0, .5), (T_ILL, 1., .5), (T_PICK, S0, .5), (T_COLD, 1., .5)): cam(t, s, x, 0)
CAPY += [(T_PAY, T_FACE, 3380.)] + [(a, b, 520.) for a, b in HERO] + [(T_FACE, T_KNIT, 3380.), (0., 999., 3010.)]
def scene(a, b, dim=0):
    """a hard cut in and out: the engine's soft beginnings and ends happen outside"""
    def d(f):
        def g(c, t):
            if a - .02 <= c.T < b - .008: f(c, max(0., c.T - a))
        g.__name__ = f.__name__; g.__module__ = f.__module__; shot(a - .5, b, dim=dim)(g); return f
    return d
# ---------------------------------------------------------------- the bed
breath = BK.breath
def lie(**kw):
    """his body in the bed: the banker without his suit -> items (only the parts named)"""
    only = kw.pop('only'); dim = kw.pop('dim', 1.); R = P.banker(**kw); return G.body(R, pos=(0, 2.0, .68), rot=P.rx(-math.pi / 2), only=lambda n: n.split('_')[0] in only, dim=dim)
def bumps(c, p=1., up=0.):
    """where the cloth lies on his toes: five little hills over each foot"""
    for j, (x, y, z, t) in enumerate(C.feet_pose()):
        s = (-1, 1)[j]; st, ct = math.sin(t), math.cos(t); f = lambda u, v: (x + C.FS * (ct * u + st * v), -.16 - .10 * (2.05 - v), z + C.FS * (-st * u + ct * v) + up)
        o = []                              # (big toe inside, four smaller ones: five little hills, so nobody takes it for anything but toes)
        for cx, cy, r in ((-.33, 1.80, .27), (-.02, 1.80, .17), (.18, 1.71, .15), (.36, 1.57, .14), (.51, 1.40, .13)): a = np.linspace(math.pi * 1.0, .12 * math.pi, 9); o += [(cx + r * math.cos(w), cy + r * .9 * math.sin(w)) for w in a]
        L = np.array(o[1:] + [(.66, 1.22), (.62, .95)]); c.path([f(s * u, v) for u, v in L], GRN, 8.5, p=p, seed=60 + j)
def sig(t, a, b, d=.18): return ease((t - a) / d) * (1 - ease((t - b) / d))
def toes(T, side, amp=1., cold=0.):
    """toes that look for warmth: a wave through the five, then a rest, then they curl"""
    w = .5 + .5 * math.sin(T * 2 * math.pi / 1.9 + (.9 if side > 0 else 0)); o = []
    for i in range(5): o.append(amp * (.42 * math.sin(2 * math.pi * 1.45 * T - i * .75 + (1.3 if side > 0 else 0)) * w + .10) + cold * (-.42 + .10 * math.sin(T * 37 + i * 2)))
    return tuple(o)
def look(c, push=0., up=0., back=0.):
    """the one camera of this reel: from the foot of the bed"""
    k = 1 - .05 * push; z, at_, m = near(c.T); B.look(c, (.02 * math.sin(c.T * .7), -7.6 * k - 1.9 * back, 6.0 * k + up + 1.0 * back), ar(0, 2.6, 1.05) * (1 - z) + at_ * z, fov=1.06 * (1 + m * z)); c.pp = (0, 110 + 60 * z - 620 * back); c.pp = (0, c.pp[1] + max(0., 700 - c.px([(0, 9.75, 3.55)])[0, 1]))      # his cap never reaches the caption
def stand(c, T):
    """the bed stands on the real carpet: a soft shadow and two short legs"""
    y0, z0 = -.45, -2.05
    for k in range(16): e = 1.22 - .035 * k; a = np.linspace(0, 2 * math.pi, 40); c.fill(c.px(np.stack([2.6 * e * np.cos(a), .15 + 1.15 * e * np.sin(a), 0 * a + z0], 1)), (22, 20, 18), .055)
    for s in (-1, 1): c.cube((s * 2.35, y0, (z0 - 1.0) / 2), (.34, .34, -z0 - 1.0 + .25), w=10, seed=int(3 + s))
def face(T, **kw):
    b = breath(T); d = dict(mouth=.12 + .42 * b, jaw=.10 + .30 * b, must=.9 + .5 * (1 - b), smile=.1); d.update(kw); return d
def bed(c, T, cloth=None, length=1., off=0., name=None, feet=None, head=None, extra=(), body=False, plug=False, w=11., dim=1.):
    h, fr = C.head_items(**face(T, **(head or {}))); I = C.bed_items() + h + (C.feet_items(shin=not body, **(feet or {})) if feet is not False else [])
    if cloth is not None: I.append(C.cloth_item(cloth, length, name=name, off=off))
    if plug: I.append(B.item('cv_plug', pos=(BK.DRAIN[0], BK.DRAIN[1] - .62, 0), paper=(6, 5, 4)))
    if body: I += lie(only=('torso', 'front', 'button0', 'button1'), breath=2 * breath(T), belly=.88)
    stand(c, c.T); G.ink(c, I + list(extra), w=w); return fr
def label(c, text, pos, size, col=WH, **k): c.say(text, pos, size, col=col, **k)
def bank(c, p=1.):
    """his name on the front of the mattress"""; q = c.px([(-1.35, -.64, -.22), (1.35, -.64, -.22), (1.35, -.64, -.86), (-1.35, -.64, -.86)]); c.words('BANK', q, p, WH, fit=True)
def watch(c, at_, r, u, T, verdict=0., ok=False):
    """a stop watch on a cord round his big toe. u = seconds it has run"""
    a, b = at_; col = M.mix(WH, GRN if ok else RED, ease(verdict * 1.5)); sw = .05 * math.sin(T * 2.1) * (1 - verdict) + .10 * math.sin(verdict * 9) * math.exp(-verdict * 3); m = a + ar(math.sin(sw) * np.hypot(*(b - a)), math.cos(sw) * np.hypot(*(b - a))); c.pen(M.bez(a, a * .5 + m * .5 + (14, 0), m - (0, r + 34), np.linspace(0, 1, 14)[:, None]), CARD, 21); c.pen(M.bez(a, a * .5 + m * .5 + (14, 0), m - (0, r + 34), np.linspace(0, 1, 14)[:, None]), WH, 9)
    th = np.linspace(0, 2 * math.pi, 60); ring = lambda k: np.stack([m[0] + k * r * np.sin(th), m[1] - k * r * np.cos(th)], 1); c.fill([m + (x, y) for x, y in ((-22, -r - 34), (22, -r - 34), (22, -r + 8), (-22, -r + 8))]); c.outline([m + (x, y) for x, y in ((-22, -r - 34), (22, -r - 34), (22, -r + 4), (-22, -r + 4))], col, 9); c.fill(ring(1.)); c.pen(ring(1.), col, 17, seed=3)
    if verdict <= 0:
        for k in range(12): d = ar(math.sin(k * math.pi / 6), -math.cos(k * math.pi / 6)); c.pen([m + d * r * .72, m + d * r * .86], WH, 8, seed=k)
        d = lambda x: ar(math.sin(x), -math.cos(x)); g = u * math.pi; n = max(2, int(g / .1)); c.fill([m] + [m + d(x) * r * .60 for x in np.linspace(0, g, n + 1)], RED, .55) if g > .1 else None; c.pen([m - d(g) * r * .16, m + d(g) * r * .66], WH, 13, seed=4, wob=.3)
    elif ok: c.pen(m + ar((-.48, .02), (-.14, .38), (.52, -.40)) * r, GRN, 30, cl(verdict * 5), seed=5)
    else:
        for j, (p, q) in enumerate((((-.42, -.42), (.42, .42)), ((.42, -.42), (-.42, .42)))): c.pen([m + ar(*p) * r, m + ar(*q) * r], RED, 26, cl(verdict * 9 - j), seed=5 + j)
def bigtoe(c, side=-1):
    """the outer small toes of a foot: there the watch hangs, beside his feet"""; x, y, z, t = C.feet_pose()[side > 0]; u, v = side * .36, 1.60; return c.px([(x + C.FS * (math.cos(t) * u + math.sin(t) * v), .15, z + C.FS * (-math.sin(t) * u + math.cos(t) * v))])[0]
WATCH = ar(1560, 2470)
# ---------------------------------------------------------------- 1. much too short
@scene(0., E1)
def short(c, t):
    T = c.T; look(c, push=ease(t / 3.5)); t0, t1 = at('two seconds') - .62, end('find out') - .12; X = C.take('cv_short').at(T); rub = sig(T, .9, 1.75, .35)
    fe = dict(curl_l=toes(T, -1), curl_r=toes(T, 1), fan=.5 * math.sin(T * 2.4), lift=(.30 * rub * max(0, math.sin(T * 7)), .30 * rub * max(0, -math.sin(T * 7)))); bed(c, T, X, .6, feet=fe); bank(c)
    v = max(0., T - t1); u = cl((T - t0) / max(.1, t1 - t0)) * 2; watch(c, (bigtoe(c, 1), WATCH), 178, u, T, v)
# ---------------------------------------------------------------- 2. exactly as long as he is; he turns over; one and a half times
@scene(T_TURN, T_BANK)
def turn(c, t):
    T = c.T; q = QT; look(c, push=.5 * ease(t / 6)); u = ease((T - q['turn']) / .8); f = q['falls']; hide = T > f + .9; bare = ease((T - q['turn'] - .45) / .3)
    X = C.even_hem(C.take('cv_turn').at(T - q['turn0'])); hd = dict(turn=.20 * u, tilt=.14 * u, mouth=(.12 + .42 * breath(T)) * (1 - .6 * u)); h, fr = C.head_items(**face(T, **hd)); I = C.bed_items() + h
    duck = ease((T - q['turn'] - .15) / .2) * (1 - ease((T - q['turn'] - .74) / .12))      # while the cloth is torn over his toes they duck a little, so that none comes through it
    if T > q['turn'] + .25 and not hide: I += C.feet_items(tug=.22 * duck, lift=(-.34 * duck,) * 2, curl_l=toes(T, -1, 1., 0), curl_r=toes(T, 1, 1., 0), fan=.6 * bare * math.sin(T * 3))
    if not hide: I.append(C.cloth_item(X, 1., off=.42 * duck))
    if T > f: I.append(C.cloth_item(C.take('cv_long').at(T - f), 1.5))
    stand(c, T); G.ink(c, I, w=11.); T < q['turn'] + .06 and bumps(c); T > f + 1.15 and bumps(c, ease((T - f - 1.15) / .35))
QT = BK.times_now()

_PO = np.load(V.LF + '/room/track.npz')['M']
def drift(T):
    """in the one shot he shares with the bed the camera floats a little: the bed floats with the room"""
    f = lambda i: np.linalg.solve(np.vstack([_PO[i], [0, 0, 1]]), ar(480, 200, 1))[:2]; i = min(137, max(0, V.srcf(T))); r = _w0(T)[0, 0] * 4; return (f(i) - f(69)) * r
w2b = lambda d: (d[0], -d[2], d[1])                                          # a direction in the room -> in his own body, which lies on its back
def hand_out(T, u, close=0., beck=0.):
    """his right-hand side: a hand comes out from under the blanket, palm up"""
    W = lerp(ar(.75, 5.0, 1.5), ar(.75, 3.3, 2.35), u); k = beck * (.5 + .5 * math.sin(T * 9.)); cu = tuple(tuple(v + close * a + k * (.5 + .1 * i) for v, a in zip((.16, .22, .16), (1.15, 1.25, .8))) for i in range(4))
    kw = dict(hl=(W[0], -(W[2] - .68), W[1] - 2.0), hl_R=P.grip(w2b((.25, -1, .30)), w2b((.05, .30, 1))), curl_l=cu, spread=.16, thumb_l=(1.0 - .5 * close, .3 + .5 * close), pole_l=(1, .5, -.3), hand=1.35, hr=(-.3, 2., 3.)); return C.skin(lie(only=('palm', 'f0', 'f1', 'f2', 'f3', 'thumb'), **kw)) + [{**i, 'paper': CARD} for i in lie(only=('arm', 'cuff'), **kw)], W
def left_only(I):
    for i in I: i['hide'] = set(i['hide']) | {n for n in B.model(i['name']).names if n.endswith('_r')}
    return I
# ---------------------------------------------------------------- 3. they want monthly payments
@scene(T_PAY, T_FACE)
def pockets(c, t):
    """closer, without him (the garage take still carries an old title here): the hand shuts and goes home with the money"""; pays(c, t, True)
@scene(T_BANK, T_PAY)
def pays(c, t, near_=False):
    T = c.T
    if near_: B.look(c, (-.1, -4.2, 5.5), (.5, 6.4, 1.9), fov=1.75); c.pp = (0, -250 - 40 * t)
    else: B.look(c, (-.4, -4.6, 5.6 + .1 * t), (0, 8.0, 1.6), fov=1.16); c.pp = (190, -880); c.pp = tuple(ar(*c.pp) + drift(T))
    a, m, p, i = at('the bank', 0, T_BANK), at('they want', 0, T_BANK), at('principal') - .12, at('and interest')
    op = ease((T - a) / .30); u = out((T - m) / .55, 3); w = ease((T - T_PAY - .24) / .34) if near_ else 0.; u -= w; op *= 1 - ease((T - T_PAY - .30) / .25) if near_ else 1; I, W = hand_out(T, u, close=(ease((T - T_PAY + .10) / .22) if near_ else 0.), beck=sig(T, at('monthly', 0, T_BANK) - .1, end('payments', 0, T_BANK) - .1, .15))
    X = C.take('cv_long').at(9.); hd = dict(hat_up=.9 * op, lid=(1. - .80 * op, 1.), gaze=(-.5, .55), brow=(.5 * op, 0), mouth=.05 + .3 * breath(T) * (1 - op), jaw=.1, turn=-.12 * op)
    h, fr = C.head_items(**face(T, **hd)); G.ink(c, C.bed_items() + h + [C.cloth_item(X, 1.5)] + (left_only(I) if u > .22 else []), w=11.)
    for t0, r, k in ((p, .52, 0), (i, .30, 1)):
        x = (T - t0 + .10) / .30
        if x > 0 and not (near_ and T > T_PAY + .20): z = W[2] + .42 + .26 * k + (3.4 * (1 - min(1, x) ** 2)) + .22 * abs(math.sin(max(0, x - 1) * 5)) * math.exp(-max(0, x - 1) * 3); c.coin((W[0] + .22 - .18 * k, W[1] - .95, z), r, .16, M.rot(pitch=.95 - .25 * min(1, x), roll=.2 - .5 * k), GRN, 11, seed=k)
# ---------------------------------------------------------------- the little shop
SHOP, LEAN = .66, -.52                                                      # it leans back a little, so that you see its door and not only its roof
def shop_items(T, tilt=0., hop=0., ill=0., dim=1.):
    o = B.item('gi_shop', pos=(0, -.42, .02 + hop), rot=P.rx(LEAN) @ P.ry(tilt), scale=(SHOP, SHOP, SHOP * (1 + .05 * hop)), dim=dim); return [o]
def rod(c, a, b, w=15, col=WH, knob=True):
    q, y = c._p([a, b]); k = float(M.D / y.mean() * c.cf); c.pen(q, CARD, w * 2.4 * k, seed=1, wob=.1); c.pen(q, col, w * k, seed=2, wob=.25)
    if knob: q, y = c._p([a]); r = w * 1.5 * float(M.D / y[0] * c.cf); th = np.linspace(0, 2 * math.pi, 20); k = np.stack([q[0, 0] + r * np.cos(th), q[0, 1] + r * np.sin(th)], 1); c.fill(k, col)
def needles(c, T, ph, w=1.05, lift=0., tilt=0.):
    """two needles out of its two front windows; ph = stitches done so far"""
    y, z, _ = BK.NEEDLE; k = math.sin(ph * 2 * math.pi); e = .09 * k
    for s in (-1, 1): rod(c, (s * (w + .22), y - .42, z - 1.95 + s * e * .7 + lift), (-s * (w + .02) , y - .14 - .05 * s, z + .10 - s * e + lift + tilt * s), 13)
def yarn(c, T, ph, p=1., slack=0.):
    """the wool is the money that comes out of its own door"""
    y, z, _ = BK.NEEDLE; u = np.linspace(0, 1, 40)[:, None]; a, b = ar(.59 * SHOP, -.62, .42), ar(1.0 * math.sin(ph * math.pi), y - .2, z + .03); m1, m2 = ar(1.5, -1.25 - slack, .1), ar(1.7, -.9, 1.8 - slack); L = (1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * m1 + 3 * u * u * (1 - u) * m2 + u ** 3 * b
    L[:, 0] += .05 * np.sin(u[:, 0] * 22 - T * 12) * np.sin(u[:, 0] * math.pi); c.path(L, GRN, 10, p=p, seed=7)
def loops(c, ph, n=7):
    """on the needles you see the wool become loops: every stitch lifts one more over"""
    y, z, w = BK.NEEDLE; k = int(ph) % n; f = ease((ph % 1) * 1.6)
    for r in range(1):
        for i in range(n):
            x = -w * .92 + 1.84 * w * (i + .5) / n; on = 1. if i < k else f if i == k else 0.; h = r * .26 + .26 * (1 - on) * 0; zz = z + .10 + .27 * r + (.30 * math.sin(math.pi * f) if i == k and r == 0 else 0); a = np.linspace(-.35 * math.pi, 1.35 * math.pi, 16); d = w * 1.05 / n
            c.path(np.stack([x + d * 1.15 * np.cos(a), 0 * a + y - .24 + .05 * r, zz + .20 * np.sin(a)], 1), GRN, 8 if r == 0 else 6, seed=i + 20 * r)
def cast_off(X, u):
    """the last row leaves the needles: the cloth opens like a sail over his feet and lands as the blanket that is exactly as long as he is (both ends are computed cloth, the way between them is a throw: the hem last and in the highest arc)"""
    Z = C.even_hem(C.take('cv_turn').at(.8)); v = np.linspace(0, 1, C.NV)[:, None]; w = np.clip(u * 1.45 - .45 * v, 0, 1); w = w * w * (3 - 2 * w); o = X * (1 - w[..., None]) + Z * w[..., None]; arc = np.sin(math.pi * w) * v ** 1.5; o[..., 2] += 1.5 * arc; o[..., 1] -= .9 * arc; return o
@scene(T_KNIT, T_SHIT)
def knit(c, t):
    T = c.T; q = QT; TE = KN_END; go = ease((T - TE) / .5); look(c, push=.8 * ease(t / 7), up=.25); c.pp = (0, c.pp[1] - 210 * ease((T - TE + .1) / .8)); X = C.take('cv_knit').at(min(T, TE - .06) - q['knit0']); st = 3.1 * (min(T, TE) - T_KNIT); x = min(1., max(0., (T - q['knit0']) / (TE - q['knit0']))); n = (.10 + .90 * x) * (C.NV - 1)
    lay = cl((T - TE - .02) / .62); cov = ease((lay - .8) / .2); fe = dict(curl_l=toes(T, -1, 1 - .8 * x), curl_r=toes(T, 1, 1 - .8 * x), fan=.3); j = cl((T - TE) / .46); hop = .10 * abs(math.sin(st * math.pi)) * (go <= 0); sh = shop_items(T, .05 * math.sin(st * math.pi) * (1 - j), hop)
    if j > 0: sh[0]['M'][:, 1, 3] -= 1.55 * j; sh[0]['M'][:, 2, 3] += 1.9 * math.sin(math.pi * j) * (1 - j * .3) - 2.0 * j ** 2
    Y = X.copy(); k = int(math.ceil(n)); Y[min(k, C.NV - 1):] = Y[min(k, C.NV - 1)]; Y = cast_off(Y, lay) if lay > 0 else Y; h, fr = C.head_items(**face(T, smile=.2 + .8 * cov, mouth=(.12 + .42 * breath(T)) * (1 - .6 * cov)))
    body = lie(only=('torso', 'front'), belly=.70, breath=2 * breath(T)) if lay < .6 else []; stand(c, T); G.ink(c, C.bed_items() + h + body + ([] if cov > .5 else C.feet_items(**fe)) + sh + [C.cloth_item(Y, 1., smooth=1 if go > 0 else 2, off=.14 * math.sin(math.pi * lay))], w=11.)
    if j <= 0: yarn(c, T, st); needles(c, T, st); loops(c, st)
    else: cov > .5 and bumps(c, ease((T - TE - .62) / .3))
KN_END = QT['knit1'] - 1.15 + .28
# ---------------------------------------------------------------- 4. down the toilet
@scene(T_HOLE, T_SAVE)
def drain(c, t):
    T = c.T; q = QT; look(c, push=.7 * ease(t / 4), up=.3); X = C.take('cv_drain').at(T - q['hole0']); e_ = 1 - ease((T - q['drain'] + .60) / .35); X = X * (1 - e_) + C.even_hem(X) * e_; g = ease((T - at('going down') + .1) / .5); end_ = ease((T - end('toilet') + .15) / .3); fe = dict(curl_l=toes(T, -1, .7, g), curl_r=toes(T, 1, .7, g), fan=.5)
    fr = bed(c, T, X if end_ < 1 else None, 1., off=.20 * (1 - e_), feet=fe, body=True, plug=True, extra=C.moth_items(X, off=.20 * (1 - e_)) if end_ < 1 else (), head=dict(hat_up=.9 * end_, lid=(1 - .75 * end_, 1 - .75 * end_), gaze=(0, .9), brow=(.8 * end_,) * 2, browz=(.6 * end_,) * 2, mouth=.12 + .42 * breath(T) * (1 - end_)))
@scene(T_ILL, T_PICK)
def ill(c, t):
    T = c.T; look(c, push=.6 * ease(t / 5)); s0, s1 = at('to save') - .15, at('using debt') + .2; done = ease((T - s0) / .5); st = .5 * done; dry = ease((T - s1) / .9); cough = math.sin(max(0, T - T_ILL - .5) * 26) * math.exp(-max(0, T - T_ILL - .5) * 5) * (T > T_ILL + .5)
    fe = dict(curl_l=toes(T, -1, .3, 1.), curl_r=toes(T, 1, .3, 1.), fan=-.4); sh = shop_items(T, .07 + .02 * cough + .05 * dry, 0); X = rag(T, 5 + 2 * done); hd = dict(hat_up=.9 * ease(t / .4), lid=(.35, .35), gaze=(.0, .95), brow=(.6, .6), browz=(.8, .8), mouth=.06, jaw=0.)
    bed(c, T, None, feet=fe, body=True, head=hd, extra=sh + [C.cloth_item(X, .6, smooth=0)]); yarn(c, T * .15, st, p=1 - dry, slack=.5 * dry) if dry < .97 else None; needles(c, T, st, tilt=-.12 * dry, lift=-.10 * dry); plaster(c, .07 + .02 * cough + .05 * dry)
def rag(T, n):
    """all it ever made: a few rows that hang from the needles"""
    y, z, w = BK.NEEDLE; v = np.linspace(0, 1, C.NV)[:, None]; u = np.linspace(-1, 1, C.NU)[None]; L = .13 * n; return np.stack([np.repeat(u * w * .8, C.NV, 0) * (1 + .06 * v), y - .20 - .10 * np.sin(u * 7) * v - .02 * np.ones_like(v * u), z - .02 - L * (1 - v) + .05 * np.sin(u * 5 + 1) * (1 - v) + .02 * math.sin(T * 2) * (1 - v)], -1)[::-1]
def plaster(c, tilt):
    for (x, z), a in (((-.45, 1.24), .6), ((-.45, 1.24), -.6), ((.52, 1.30), .35)):
        a += tilt; w, h = .34, .095; R_ = P.rx(LEAN); q = c.px([R_ @ ar(x + dx * math.cos(a) - dz * math.sin(a), -.56 if z < .95 else -.10, z + dx * math.sin(a) + dz * math.cos(a)) + ar(0, -.42, .02) for dx, dz in ((-w, h), (w, h), (w, -h), (-w, -h))]); c.fill(q, WH); c.outline(q, CARD, 5)
@scene(T_COLD, T_RULE)
def cold(c, t):
    T = c.T; look(c, push=.5 * ease(t / 3)); c.pp = (5 * math.sin(T * 47), c.pp[1]); sh = shop_items(T, .20, 0); fe = dict(curl_l=toes(T, -1, .2, 1.), curl_r=toes(T, 1, .2, 1.), lift=(.20 * max(0, math.sin(T * 8)), .20 * max(0, -math.sin(T * 8)))); look_ = ease((T - at('non-cash-flowing') + .1) / .4); sv = .03 * math.sin(T * 43)
    bed(c, T, None, feet=fe, body=True, head=dict(hat_up=.9, lid=(.25, .25), gaze=(sv, .9 - 1.0 * look_), brow=(.4 + .3 * look_,) * 2, browz=(.9, .9), mouth=.10 + .05 * math.sin(T * 40), jaw=.05, must=sv * 6, turn=sv, smile=-.4))
# ---------------------------------------------------------------- 5. the rule
TX = 2.5                                                                     # the tape lies on the mattress beside him, from the crown of his head to his soles, over the edge and on along the carpet
_TP = np.array([(TX, y, z) for y, z in ((9.6, .06), (6., .06), (3., .06), (0., .06), (-.50, .05), (-.66, -.06), (-.70, -.2), (-.72, -1.0), (-.76, -1.8), (-.85, -1.98), (-1.1, -2.03), (-2.0, -2.04), (-4.5, -2.04))], float); _TL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_TP, axis=0), axis=1))]; _ONE = 9.6
def tape(c, L):
    """a tape measure beside the sleeper, L = how far it is out (1 = the soles of his feet)"""
    f = lambda l: np.array([np.interp(l * _ONE, _TL, _TP[:, k]) for k in range(3)]); w = .27; n = max(2, int(L * 90)); u = np.linspace(0, L, n); P_ = np.array([f(v) for v in u]); A, B_ = c.px(P_ - (w, 0, 0)), c.px(P_ + (w, 0, 0)); q = np.r_[A, B_[::-1]]; c.fill(q, WH); c.outline([A[-1], B_[-1]], CARD, 6)
    for k in range(1, int(L * 10 + 1e-6) + 1): p = f(k / 10); big = k in (10, 15); a, b = c.px([p - (w, 0, 0), p + (w * (1. if big else .0), 0, 0)]); c.pen([a, b], CARD, 15 if big else 8, seed=k, wob=.3)
    return f
@scene(T_RULE, T_LAST)
def rule(c, t):
    T = c.T; look(c, push=.3 * ease(t / 3), back=far(T)); L = 1.0 * ease((T - at('golden') + .20) / .70) + .5 * ease((T - at('with debt') + .02) / .55); fe = dict(curl_l=toes(T, -1, .2, .8), curl_r=toes(T, 1, .2, .8)); bed(c, T, None, feet=fe, body=True, head=dict()); L > .02 and tape(c, L); marks(c, T)
def marks(c, T, fade=1.):
    p = cl((T - at('rule')) / .25); g = cl((T - at('with debt') - .45) / .3); p > 0 and c.say('1', (1.72, -.70, -.34), .75, p=p, col=WH); g > 0 and c.say('1.5', (1.05, -2.35, -1.75), 1.0, p=g, col=GRN)
@scene(T_LAST, T_END + 1)
def last(c, t):
    T = c.T; q = QT; look(c, push=.3 * (1 - ease(t / 3.4)), back=far(T)); f = T - q['last']; X = C.take('cv_last').at(f); on = f > 1.0; h, fr = C.head_items(**face(T, smile=.2 + .8 * ease((f - .8) / .5)))
    stand(c, T); I = C.bed_items() + h
    if not on: marks(c, T); I += C.feet_items(shin=False, curl_l=toes(T, -1, .2, .8), curl_r=toes(T, 1, .2, .8)) + lie(only=('torso', 'front', 'button0', 'button1'), breath=2 * breath(T), belly=.88); G.ink(c, I, w=11.); f < .8 and tape(c, 1.5); I = []
    G.ink(c, I + [C.cloth_item(X, 1.5)], w=11.); f > 1.15 and bumps(c, ease((f - 1.15) / .35)); v = T - at('1.5', 1); v > 0 and watch(c, (bigtoe(c, 1), WATCH), 178, 0., T, v + .06, ok=True)
