"""tsunami: "The silver tsunami"
Behind the real glass wall of a Pilates studio stands a wave as high as the room. It is made of small shops with their light on, and at every door stands an owner with silver hair who holds up a key.
One of them, a barber, is followed through the reel: he sits down, his shop carries him, money hangs in front of him and he looks past it, he is off to Dubai, and the pole by his door never stops turning. At the end the wave breaks without a sound, it rains keys, and one falls into Josh's real open hand.
Drawing board, shops, people, wave: ../lab/key_sea.py. Decisions: ../lab/key_sea.md"""
import contextlib, math, os
import cv2, numpy as np
import vert as V, motion as M, key_sea as S, room
from motion import ease, lerp, shot, seg, spring, keys, cl, back, WH, GRN, RED, CARD, F
from vert import at, end, cam, CAPY, MUTE
pi = math.pi; sn, cs = math.sin, math.cos; R = V.R; END = R['len']; key, Pad = S.key, S.Pad
DIM = .5
M.DRIFT = 0.                                                                # the camera stands: glass and frames stay to the pixel where they are filmed
cut = lambda t: min((q[0] / F for q in R['seg']), key=lambda q: abs(q - t)) - .0205                     # the cut in his footage nearest to second t, half a frame early
frame = lambda t: round(t * F) / F - .0205                                  # a cut of ours: half a frame before a whole picture
def act(t0, t1, dim=.5, soft=False, **k):
    """a scene that begins and ends exactly there (soft: it fades in while the camera pulls back)"""
    def d(f):
        def h(c, t):
            if not t0 - 1e-3 <= round(c.T * F) / F < t1 - 1e-3: return
            a = ease((c.T - t0 - .22) / .4) if soft else 1.; k = []
            if a <= 0: return
            if a < 1: c._do(lambda im: k.append(im.copy()))
            f(c, c.T)
            if a < 1: c._do(lambda im: im.__setitem__(slice(None), cv2.addWeighted(im, a, k[0], 1 - a, 0)))
        h.__name__ = f.__name__; h.__module__ = f.__module__; shot(t0 - .45 if t0 > .5 else -1., t1, dim=dim, **k)(h); return f
    return d
# ================================================================ the real glass wall, in pixels of the 1740 wide reference picture
PANES = [[(-160, -60), (268, -60), (337, 591), (-160, 850)], [(306, -60), (313, 0), (335, 200), (345, 300), (358, 440), (363, 578), (537, 493), (522, 300), (503, 0), (499, -60)], [(507, -60), (511, 0), (530, 300), (546, 489), (626, 442), (616, 300), (601, 30), (597, -60)], [(615, -60), (620, 20), (636, 300), (642, 434), (680, 412), (672, 300), (652, 0), (649, -60)]]
_tr = np.load(M.LF + '/track_glass.npz')['M']; _g = {}
def toc(T, P):
    """reference picture (1740 wide) -> board pixels (1080 wide), the room's own movement included"""
    m = np.vstack([_tr[M.SRCF(T)], (0, 0, 1)]); m[:2, 2] *= 4; Q = np.c_[np.asarray(P, float).reshape(-1, 2) * 3840 / 1740, np.ones(len(np.asarray(P).reshape(-1, 2)))]; q = (M.VIEWR(T) @ np.linalg.inv(m) @ Q.T).T; return q[:, :2] / 2
def glass(im, T):
    """where the world outside is seen: through the panes, and above the picture where the wall goes on into the dark. The wooden posts of the machine in front of the glass are told by their colour"""
    h, w = im.shape[:2]; top = M.VIEW(T)[1, 2] / 2; ks = (w, M.SRCF(T), round(M.VIEW(T)[0, 0], 3))
    if ks not in _g:
        len(_g) > 4 and _g.clear(); q = w / 1080; m = np.zeros((h, w), np.uint8)
        for P in PANES: cv2.fillPoly(m, [np.round(toc(T, P) * q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        m[:int(max(0, top * q))] = 0
        (x0, y0), (x1, y1) = toc(T, [(355, 395), (560, 600)]) * q; x0, x1, y0, y1 = (int(max(0, v)) for v in (x0, x1, y0, y1)); r = im[y0:y1, x0:x1].astype(np.float32)
        if r.size: r = cv2.GaussianBlur(r, (0, 0), 1.1 * q); wood = np.clip((r[..., 2] - r[..., 0] * 1.04 - 3) / 9, 0, 1); m[y0:y1, x0:x1] = (m[y0:y1, x0:x1] * (1 - wood)).astype(np.uint8)
        if top > 1: y = np.arange(h) / q; a = np.clip((top + 1.5 - y) / 1.5, 0, 1); m = np.maximum(m, (255 * a)[:, None].astype(np.uint8))
        _g[ks] = m
    return _g[ks]
@contextlib.contextmanager
def outside(c, im, T, shine=.10):
    """what is drawn in here stands behind the real glass; the frames hold it out and the pane keeps a little of its own light"""
    keep = im.copy(); G_ = glass(keep, T); yield; m = cv2.cvtColor(G_, cv2.COLOR_GRAY2BGR).astype(np.float32) / 255; im[:] = (keep * (1 - m) + (im * (1 - .5 * shine) + keep * shine * (m < 1)) * m).clip(0, 255).astype(np.uint8)
def board(c, f): c._do(lambda im: f(Pad(im, im.shape[1] / 1080.), im))
# ================================================================ when
T_TS, T_LOT, T_OWN, T_TRAD, T_HC, T_IN = at('Silver'), at('lot of owners'), at('owners,'), at('traditional industries'), at('healthcare'), at("that I'm")
K1, K2, K3, K4, K5, K6, K7, K8 = (cut(t) for t in (at("There's a lot"), at('businesses', 1), at('This is the type'), at('Money is always'), at('It could be they'), at('Right, so'), at('Selling your') - .2, END))
T_BEC, T_MOT, T_AND, T_MEAN = at("because they're") - .08, at('motivated seller') - .1, frame(at('And it could') - .06), frame(at("doesn't mean") - .06)
T_BREAK, T_HAND, T_UP = at('Selling your') + .25, end('business is') + .4, at('building something')
# ================================================================ camera: 1.0 = wide with the wave above him, he sits on the right, the glass is on the left
X_ = .70
cam(0, 1., X_, 0); cam(T_IN - .25, V.S0, .5, .7); cam(K1, 1., X_, 0); cam(K3, V.S0, .5, 0); cam(T_BEC, 1., X_, .7); cam(K4, V.S0, .5, 0); cam(T_MOT, 1., X_, .7); cam(T_AND, V.S0, .5, 0); cam(K5, 1., X_, 0); cam(K6, V.S0, .5, 0); cam(T_MEAN, 1., X_, 0); cam(K7, 1., X_, 0)
CAPY.append((0, END + 1, 3130))
SEA = S.Sea(rows=6, size=150.); Y0 = 884                                    # Y0: the water the near shops float on
def pose_(T):
    """the wave through the whole reel. The end runs into the beginning"""
    if T < 20: return keys(T, (-4.2, .0), (2.5, 2.3), (T_LOT + .5, 2.42), (T_TRAD - .8, 2.42), (T_TRAD + 1.3, .15))
    return keys(T - END, (-4.2, .0), (2.5, 2.3))
def sea(p, im, c, T, g, tt=None, **k):
    tt = T if tt is None else tt
    with outside(c, im, T): SEA.draw(p, g, tt, **k)
# ================================================================ 1 the wave
@act(0, T_IN + .5, dim=DIM)
def wave1(c, T):
    g = pose_(T); up = lambda x: 1.; w = lambda x: cl(spring((T - T_OWN - .1 - x / 1500.) / .8, .7, 7))
    def f(p, im): sea(p, im, c, T, g, up=up, wave=w, light=1.)
    board(c, f); T > T_TRAD + .1 and board(c, lambda p, im: parade(p, T))
def parade(p, T):
    """three of them come up out of the water, each on its word: a barber, a garage, and over Josh's own head the clinic ("that I'm in")"""
    e = ease((T - T_TRAD - .1) / .8); y = Y0 + 130 * (1 - e) ** 2; S.swell(p, -20, 1100, y, T); dry = p.im.copy(); any_ = False
    for X, t0, k, m in ((180, at('industries') - .1, 'barber', 0), (527, at('service') - .05, 'garage', 2), (874, T_HC - .22, 'clinic', 3)):
        u = (T - t0) / .75
        if u <= 0: continue
        z = float(S.water(X, T)); up = spring((T - t0) / 1.1, .85, 6.5); any_ = True
        with p.at(X, y + z + 4 + 400 * (1 - up), 318, .03 * cs(X / 150. - T * 1.1)):
            S.shop(p, k, T, door=0, w=4.4)
            with p.sub(.33, 0, .56): S.owner(p, m, .35 * sn(T * 3.4 + m), ease((T - t0 - .45) / .4), look=-.3 if X > 800 else .3, w=4.2)
    if any_: wl = int((Y0 + 26) * p.q); p.im[wl:] = dry[wl:]
    any_ and S.swell(p, -20, 1100, y + 6, T, depth=70)
# ================================================================ the barber's shop on its bit of street
def street(p, x0, x1, w=5.): p.shape([(x0, 0), (x1, 0), (x1 + .04, -.075), (x0 + .04, -.075)], S.SLATE, w)
def floatz(T, hits=()): return sum(a * math.exp(-1.9 * (T - t)) * sn((T - t) * 5.2) for t, a in hits if T > t)      # something heavy lands: the shop goes down in the water and comes up again
def bg(p, im, c, T, g=.12): sea(p, im, c, T, g, fog=.72, up=lambda x: 0.)
@act(K1, K2, dim=DIM)
def retire(c, T):
    t0 = at("There's a lot"); tw, tr, ts = at('owners', 0, t0), at('ready to'), at('retire'); tb = at('but', 0, ts); tf = at('fine')
    def f(p, im):
        bg(p, im, c, T); S.swell(p, -20, 1100, Y0, T); X = 584; z = float(S.water(X, T)); r = .016 * cs(X / 150. - T * 1.1); sz = 465
        with p.at(X, Y0 + z - 14, sz, r):
            street(p, -1.24, 1.02); go = ease((T - tb - .35) / .5) - ease((T - tb - 1.15) / .4) + ease((T - tf - .05) / .4)
            S.salon(p, T, door=max(1 - ease((T - t0 - 1.) / .5), cl(go)), w=4.4)
            q = [(ease((T - tb - .4) / .8), 0), (0, 1)]; step = ease((T - tb - .6) / .7) + ease((T - tf - .3) / .7)
            for u, i in q:
                x = .66 + .215 * i - .215 * min(i, step); wl = 6.5 * min(i, step)
                if u > 0: x = lerp(x if i == 0 else .64, .31, u); wl += 7 * u
                if u < .97:
                    with p.sub(x, .0, .5 * (1 - .06 * u)): S.customer(p, 0, wl, look=-1)
            # he: out of the door, a look at his watch, the chair, down
            u = ease((T - t0 - .15) / (tw - t0 - .1)); x = lerp(.3, -.6, u); d = ease((T - tr + .25) / .3); s = spring((T - ts + .12) / 1., .55, 8) if T > ts - .12 else 0.
            if T < tr - .05: o = ease((T - tr + .45) / .3)
            with p.sub(-.92, 0, .54, 0, -1): d > .02 and S.deckchair(p, .05 * math.exp(-2.2 * max(0, T - ts)) * sn(9 * max(0, T - ts)), fold=1 - back(d))
            if s <= .02:
                watch = ease((T - tw + .05) / .25) * (1 - ease((T - tr + .3) / .25)); wk = u * 14 if u < 1 else 0
                with p.sub(x - .28 * ease((T - tr) / .4), 0, .57): S.old(p, look=-1 + .3 * watch, head=-.12 * watch, legs=((.45 * sn(wk) - .06, .3 * sn(wk) - .1), (-.45 * sn(wk) + .06, -.3 * sn(wk))), arms=(lp((-.3, .1), (-.9, 1.7), watch), (.3, -.1)), front=0)
            else:
                b = max(0, T - ts); P = S.SIT
                with p.sub(-.92, .0, .54, 0, -1): S.old(p, **{**P, 'hip': (P['hip'][0], lerp(.42, P['hip'][1], cl(s) if s < 1 else s)), 'lean': P['lean'] * cl(s), 'arms': ((-.2, .75), lp((.6, 2.2), (.35, .9), ease((T - ts - .5) / .5)))}, look=.7, lid=ease((T - tb - .8) / .3) * (1 - ease((T - tf - .5) / .3)), mouth=ease((T - ts - .3) / .4))
        S.swell(p, -20, 1100, Y0 + 8, T, depth=70)
    board(c, f)
lp = lambda a, b, u: tuple(lerp(x, y, u) for x, y in zip(a, b))
# ================================================================ the roof: he sits on what he has built
def roofman(p, T, look=.7, lid=0., arms=None, head=None, rock=0., legs=None, **k):
    P = dict(S.SIT); arms and P.update(arms=arms); head is not None and P.update(head=head); legs and P.update(legs=legs)
    S.deckchair(p, rock)
    with p.sub(0, 0, 1., rock): S.old(p, **P, look=look, lid=lid, **k)
@act(K2, K3, dim=DIM)
def lifestyle(c, T):
    a, b, d = at('under a mill') + .1, at('over a mill') + .05, at('couple mill') + .05; t1, t2, t3 = at('supporting') + .12, at("person's") + .12, at('lifestyle') + .15; ty, tz = at('for the past'), end('years')
    def f(p, im):
        bg(p, im, c, T); S.swell(p, -20, 1100, Y0, T); X = 480; g1, g2, g3 = (spring((T - q) / 1., .5, 8.5) if T > q else 0. for q in (a, b, d)); sz = 215 + 25 * g1 + 95 * g2 + 105 * g3; fl = 1 + max(0, g3) * 1.; z = float(S.water(X, T)) + floatz(T, ((t1, 26), (t2, 15), (t3, 10))); r = .016 * cs(X / 150. - T * 1.1); tl = 20 * ease((T - ty) / (tz - ty)) if T > ty else 0; tl = 20 * cl((T - ty) / (tz - ty))
        with p.at(X, Y0 + z - 6, sz, r): H = S.salon(p, T, fl, tl, door=0, w=4.6)
        top = Y0 + z - 6 - H * sz; v = max(0, sn(min(pi, max(0, (T - b) * 5))) * (T > b), sn(min(pi, max(0, (T - d) * 5))) * (T > d)); up_ = 2.6 * v
        kx = sz / 440
        with p.at(X - 38 * kx - 30, top - 26 * v, 240, r, -1): roofman(p, T, look=.7, mouth=1 - 2 * v, open_=v, brow=v, arms=((-.2 - up_ * .3, .75 - up_), (.4 + up_ * .6, 1.6 + up_ * .5)), head=-.35 + .25 * v)
        if T > t1 - .5:
            u = cl((T - t1 + .5) / .5); y = top - 700 * (1 - u * u)
            with p.at(X + 100, y, 268, r): S.parasol(p, open_=ease((T - t1 - .02) / .35), sway=-.12 + .02 * sn(T * 2))
        if T > t2 - .5:
            u = cl((T - t2 + .5) / .5); y = top + 0 - 150 * sn(pi * u) ** 1 * (u < 1) + 0; x = lerp(980, X + 190, u)
            with p.at(x, lerp(Y0 - 60, top, ease(u * 1.4)) - 120 * sn(pi * u), 92, r - .5 * sn(2 * pi * u) * (u < 1), -1): S.dog(p, T)
        S.swell(p, -20, 1100, Y0 + 8, T, depth=70)
    board(c, f)
# ================================================================ close on the roof
def roofside(p, T, y=560, sz=640, X=470, sign=0., tally=20):
    """his roof from near: the upper storey, below it everything sinks into the dark"""
    H = (.78 + .4 + .03) * sz; keep = p.im.copy()
    with p.at(X, y + H, sz): S.salon(p, T, 2., tally, w=5.2)
    r0, r1 = int((y + .325 * sz) * p.q), int((y + .392 * sz) * p.q); a = np.clip(1 - np.arange(r1 - r0) / (r1 - r0), 0, 1)[:, None, None]; p.im[r0:r1] = (p.im[r0:r1] * a + keep[r0:r1] * (1 - a)).astype(np.uint8); p.im[r1:] = keep[r1:]
@act(T_BEC, K4, dim=DIM, soft=True)
def nomoney(c, T):
    a, n, m, mo, ri = T_BEC + .15, at('not necessarily'), at('motivated by'), at('money, right'), at('right?', 0, at('money, right'))
    def f(p, im):
        bg(p, im, c, T); y = 640; roofside(p, T, y, 720, 500); X = 600
        with p.at(X + 285, y, 165, 0, -1): S.dog(p, T, asleep=.6)
        # the bag comes down on its line right in front of his eyes; he looks past it, twice; then one slipper moves it aside, kindly
        dn = ease((T - a) / .9); follow = ease((T - m + .1) / .45) * (1 - ease((T - mo + .55) / .3)); kick = ease((T - mo + .5) / .35); away = ease((T - ri - .1) / 1.); sw = .5 * math.exp(-1.1 * max(0, T - mo + .3)) * cs(4.2 * max(0, T - mo + .3)) * kick; bx, by = 262, lerp(-260, 345, dn) + 12 * sn(T * 2.2) - 110 * follow - 900 * away
        peek = ease((T - n) / .4) * (1 - ease((T - m) / .3)); high = ease((T - m + .25) / .4) * (1 - ease((T - mo + .5) / .3))
        nap = ease((T - ri) / .4)
        with p.at(X, y, 430, 0, -1): roofman(p, T, look=.95, head=-.35 + .62 * peek - .3 * high + .1 * nap, lid=1. if nap > .5 else 0., mouth=.2 + .8 * kick, brow=.8 * max(peek, high), arms=((-.2, .75), lp((.35, .9), (.5, 1.4), kick)), legs=(lp((1.75, .55), (1.75, 2.0), kick * (1 - away)), (1.95, .75)))
        with p.at(bx, -20, 1, sw * .45):
            with p.sub(0, -(by + 20), 215): S.bait(p, 5.)
    board(c, f)
@act(T_MOT, T_AND, dim=DIM, soft=True)
def forsale(c, T):
    s, b, w0 = at('sell the'), at('business', 0, at('sell the')), at('wants to sell')
    def f(p, im):
        bg(p, im, c, T); y = 600; roofside(p, T, y); u = ease((T - s + .12) / .3); X = 430
        with p.at(730, y, 300, 0, -1): S.deckchair(p, .0)
        kk = spring((T - b + .1) / 1., .55, 8) if T > b - .1 else 0.; look = -.6 + 1.3 * ease((T - b + .2) / .3); bend = ease((T - w0) / .4) * (1 - ease((T - s - .15) / .4))
        with p.at(X, y, 350): S.old(p, look=look, lean=.12 * bend, head=.1 * bend, brow=kk * .6, mouth=.5 + .5 * kk, legs=((-.1, -.02), (.1, .02)), arms=((-.35 - .3 * bend, .1), lp((.4, .5), (1.75, 2.75), kk)), hold=lambda q: hang(q, T, kk))
        if u > 0: sign(p, c, 470, y + 58 + 0 * u, u, .10 * math.exp(-1.8 * max(0, T - s)) * cs(6 * max(0, T - s)))
    board(c, f)
def hang(q, T, k):
    if k > .05:
        with q.sub(0, .03, .42 * min(1, k), .12 * sn(T * 2.6)): key(q, 1., WH)
def sign(p, c, x, y, u, a=0., w=330, h=118):
    """FOR SALE, on two strings from the edge of the roof"""
    with p.at(x, y - 20, 1, a):
        z = -lerp(0, 62, u); hh = h * u; p.line([(-w * .36, 0), (-w * .36, z)], 4); p.line([(w * .36, 0), (w * .36, z)], 4); p.shape(S.box(-w / 2, z - hh, w / 2, z), CARD, 6); q = p.px([(-w * .43, z - hh * .14), (w * .43, z - hh * .14), (w * .43, z - hh * .9), (-w * .43, z - hh * .9)]) / p.q
    u > .5 and text(p, 'FOR SALE', q, WH)
def text(p, s, q, col): cv = M.Canvas(p.im, 0., p.q / 2, 0); cv.words(s, np.asarray(q) * 2, 1, col, fit=True)
# ================================================================ gone
@act(K5, K6, dim=DIM)
def gone(c, T):
    mv, wa, rl, du = at('move'), at('want to relocate') - .05, at('relocate'), at('Dubai')
    def f(p, im):
        bg(p, im, c, T); X, sz = 735, 330; hop = mv + .12; lnd = hop + .62; z = float(S.water(X, T)) + floatz(T, ((hop, 9),)); y = Y0 + z - 6; top = y - 1.21 * sz; gr = back(ease((T - rl + .1) / .8), 1.1)
        if gr > .02:
            with p.at(165, Y0 - 4, 380): S.dubai(p, 3.6, gr)
        S.swell(p, -20, 1100, Y0, T)
        with p.at(X, y, sz, .012 * cs(T)): S.salon(p, T, 2., 20, w=4.6)
        with p.at(X + 48, top, 205, 0, -1): S.deckchair(p, .17 * math.exp(-.75 * max(0, T - hop)) * cs(5.4 * max(0, T - hop)) * (T > hop) if T > hop else 0)
        with p.at(X + 160, top, 84, 0, -1): S.dog(p, T, asleep=.4)
        sign(p, c, X + 6, top + 40, 1., .03 * sn(T * 2), 210, 76)
        x0, x1 = X - 110, 455; dry = p.im.copy(); wl = int((Y0 + 16) * p.q)
        if T < lnd:
            u = cl((T - hop) / (lnd - hop)); cr = .1 * ease((T - hop + .3) / .25) * (1 - ease((T - hop + .02) / .1)); x = lerp(x0, x1, u); yy = lerp(top, Y0 + 20, u * u) - 190 * u * (1 - u) * 1.6
            with p.at(x, yy, 230, -.5 * u): S.old(p, hip=(0, .36 - cr), look=-1, hat=1, ring_=1, apron=0, mouth=1, legs=((-.12 - 7 * cr - .7 * u, -.02 + 7 * cr), (.12 + 7 * cr * .5 + .9 * u, .02 + .9 * u - 5 * cr)), arms=((-.3 - 2 * u, .1 - 2.4 * u), (.3 + 2 * u, -.1 + 2.4 * u)))
            p.im[wl:] = dry[wl:]
        else:
            q = T - lnd; x = x1 - 34 * q; yy = Y0 + 62 + float(S.water(x, T)) + 40 * math.exp(-2.6 * q) * cs(6 * q); st = q * 5.5
            with p.at(x, yy, 230, -.1 + .04 * sn(T * 2)): S.old(p, look=-1, hat=1, ring_=1, apron=0, mouth=1, arms=((-1.4 + .5 * sn(st), -.9 + .8 * sn(st + .6)), (1.2 + .5 * sn(st + 2), 1.0 + .7 * sn(st + 2.6))))
            p.im[wl:] = dry[wl:]
            S.swell(p, -20, 640, Y0 + 14, T, depth=90)
            if q < .6: dry = p.im.copy(); drops(p, x1, Y0 + 8, q); p.im[wl:] = dry[wl:]
        S.swell(p, 440, 1100, Y0 + 8, T, depth=70)
    board(c, f)
def drops(p, x, y, q, n=9, v=420):
    g = np.random.default_rng(4)
    for i in range(n): a = lerp(.5, pi - .5, i / (n - 1)) + g.uniform(-.1, .1); k = v * g.uniform(.6, 1.1); o = lambda s: (x + cs(a) * k * s, y - sn(a) * k * s + 900 * s * s); p.line([o(max(0, q - .06)), o(q)], 6)
# ================================================================ it is not failing
@act(T_MEAN, K7, dim=DIM)
def failing(c, T):
    h = at('failing') + .10; t0 = T_MEAN
    def f(p, im):
        bg(p, im, c, T); S.swell(p, -20, 1100, Y0, T); X, sz = 470, 400; z = float(S.water(X, T)) + floatz(T, ((h, 34),)); y = Y0 + z - 10; sq = 1 - .10 * math.exp(-7 * max(0, T - h)) * cs(16 * (T - h)) * (T > h)
        with p.at(X, y, sz, .012 * cs(T) + .03 * math.exp(-3 * max(0, T - h)) * sn(12 * max(0, T - h)) * (T > h), 1., sq):
            street(p, -.95, 1.42); e = T - t0; dr = cl(ease((e - .5) / .3) - ease((e - 2.6) / .3)); H = S.salon(p, T, 2., 20, door=dr, w=4.6)
            u = ease((e - .65) / 1.1)
            with p.sub(lerp(.31, 1.16, u), 0, .47): e > .6 and S.customer(p, 1, 9 * u, look=1)
            u = ease((e - 1.35) / 1.1); x = lerp(.9, .31, u)
            if u < .98:
                with p.sub(x, 0, .47): S.customer(p, 0, 8 * u, look=-1)
            with p.sub(-.12, H, .5, 0, -1): S.deckchair(p, .05 * sn(T * 2.2))
        sign(p, c, X, y - 1.18 * sz * sq + 22, 1., .02 * sn(T * 2) + .12 * math.exp(-2 * max(0, T - h)) * sn(9 * max(0, T - h)) * (T > h), 236, 84)
        # the stamp: from very near, hits, and has no effect
        q = T - h; dry = p.im.copy()
        if q > -.5:
            if q < 0: s = 1 + 2.6 * (1 - ease((q + .5) / .5)) ** .8; cx, cy, a, al = X + 10, 640 - 120 * (s - 1), -.12, 1
            else: s = 1; cx = X + 10 + 560 * q; cy = 640 - 640 * q + 1500 * q * q; a = -.12 + 2.6 * q; al = 1
            W, H_ = 560 * s, 176 * s; cc, ss = cs(a), sn(a); box = lambda k: np.array([(cx + x * cc - v * ss, cy + x * ss + v * cc) for x, v in ((-W / 2 * k, -H_ / 2 * k), (W / 2 * k, -H_ / 2 * k), (W / 2 * k, H_ / 2 * k), (-W / 2 * k, H_ / 2 * k))]); B_ = box(1.)
            pp = Pad(p.im, p.q); cv2.fillPoly(p.im, [np.round(B_ * p.q * 16).astype(np.int32)], CARD, cv2.LINE_AA, 4); cv2.polylines(p.im, [np.round(B_ * p.q * 16).astype(np.int32)], True, RED, int(11 * p.q), cv2.LINE_AA, 4)
            i = box(1.); m = np.array([(cx + x * cc - v * ss, cy + x * ss + v * cc) for x, v in ((-W * .43, -H_ * .36), (W * .43, -H_ * .36), (W * .43, H_ * .36), (-W * .43, H_ * .36))]); text(p, 'FAILING', m, RED); wl = int((Y0 + 10) * p.q); p.im[wl:] = dry[wl:]
        S.swell(p, -20, 1100, Y0 + 8, T, depth=70)
    board(c, f)
# ================================================================ it breaks, and one key is for him
_H = np.concatenate([np.load(f'{M.LF}/hands_{i}.npz')['p'] for i in range(4)])
def palm(T):
    """his open left hand (on the right of the picture), its 21 points in board pixels. Smoothed over a few frames"""
    o = []
    for k in range(-2, 3):
        f = M.SRCF(T + k / F); v = M.VIEW(T); q = [h for h in _H[min(len(_H) - 1, max(0, f))] if np.isfinite(h).all() and h[:, 0].mean() > PX]
        if q: h = max(q, key=lambda h: h[:, 0].mean()); o.append((h * v[0, 0] + v[:2, 2]) / 2)
    return np.mean(o, 0) if o else None
cam(T_HAND - .1, 1., .60, .9)
T_GONE = float(np.nonzero(R['fr'] == 1758)[0][0]) / F                         # source frame in which his hand goes down again
cam(T_GONE + .1, 1., X_, 1.3)                                               # the picture gives his hand room while it holds the key, and is back in place for frame 1
PX = 2000                                                                   # source pixels: everything right of this is that hand
_L = {}
def fall():
    """where the shops stand at the moment it breaks: (x, y, size, lean, row), and when each lets go: the lip first, the foot last"""
    if not _L:
        o = []; SEA.draw(Pad(np.zeros((60, 40, 3), np.uint8), .02), 2.42, T_BREAK, out=o); P = np.array(o); d = np.hypot(P[:, 0] - 950, P[:, 1] - 520); _L.update(P=P, t=T_BREAK + d / 1250., r=np.random.default_rng(5).uniform(0, 1, (len(P), 4)))
    return _L
@act(K7, END, dim=DIM)
def breaks(c, T):
    b = T_BREAK
    def f(p, im):
        L = fall(); P, t0, rr = L['P'], L['t'], L['r']
        if T < b + 1.3:
            g = 2.42 + .25 * ease((T - b) / .9); a = 1 - ease((T - b - .45) / .75); keep = im.copy(); sea(p, im, c, T, g, tt=min(T, b), up=lambda x: 1. - ease((T - b + x / 2400. - .3) / .4), wave=lambda x: 1., gone=lambda x, y: ease((T - b - math.hypot(x - 950, y - 520) / 1250.) / .22))
            if a < 1: im[:] = cv2.addWeighted(im, a, keep, 1 - a, 0)
        if T > b + .6: keep = im.copy(); a = ease((T - b - .6) / .8); sea(p, im, c, T, pose_(T), T - END, up=lambda x: ease((T - T_UP + .2 - x / 3000) / .7), wave=lambda x: 0.); a < 1 and im.__setitem__(slice(None), cv2.addWeighted(im, a, keep, 1 - a, 0))
        for i in np.argsort(P[:, 4]):
            t = T - t0[i]
            if t <= 0: continue
            x, y, k, ln, _ = P[i]; r0, r1, r2, r3 = rr[i]; q = max(0, t - .16); yy = y - .45 * k + (70 + 60 * r1) * q + (190 + 90 * r0) * q * q; s = .78 * k * back(ease(t / .26), 1.6); a = 1 - ease((yy - 1450) / 330)
            if yy > 1800 or a < .04: continue
            an = lerp(ln, 0, ease(q)) + .5 * sn(q * (1.5 + r2) + 0) * (1 if r3 > .5 else -1); p.fog = max(1 - a, .35 * (1 - P[i, 4] / 5)); u = p.at(x + 26 * sn(q * 1.6 + r3 * 6) * min(1, q), yy, s, an); key(u, cs(q * (2 + r1 * 1.5) * (1 if r2 > .5 else -1))); u.__exit__(); p.fog = 0.
    board(c, f)
    h = T_HAND; T0 = b + .55; te = T_GONE
    if T0 < T < te + .25 and (H := palm(min(max(T, h), te))) is not None:
        def g(p, im):
            """the one key: it comes down between his thumb and his first finger; the fingers are in front of it, because they are"""
            u = cl((T - T0) / (h - T0)); q = max(0, T - h); L = 150; ax = H[5] - (H[4] + H[8]) / 2; ang = math.atan2(ax[1], ax[0]); m = (H[4] + H[8]) / 2 - ax / np.linalg.norm(ax) * 26; z = 24 * abs(sn(9 * q)) * math.exp(-6 * q); d = ax / np.linalg.norm(ax); lv = max(0, T - te); o = m - d * z + (500 * lv, 1500 * lv + 3000 * lv * lv)
            xx, yy = lerp(880, o[0], ease(u) if u < 1 else 1), lerp(330, o[1], u ** 1.6); aa = lerp(-2.6, ang - pi / 2, ease(u)) + .10 * sn(11 * q) * math.exp(-4 * q)
            keep = im.copy()
            with p.at(xx, yy, L, aa): p.line(S.KEYB * (1, 1), 15, CARD, True); p.line(S.KEYH, 15, CARD, True); key(p, 1.)
            if u > .9:                                                      # skin that lies in front: his fingers, told from the black shirt by their light
                k = p.q; m_ = np.zeros(im.shape[:2], np.uint8)
                for i, j in ((5, 6), (6, 7), (7, 8), (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (0, 5), (5, 17)): cv2.line(m_, tuple(int(v * k) for v in H[i]), tuple(int(v * k) for v in H[j]), 255, int(46 * k), cv2.LINE_AA)
                lum = cv2.GaussianBlur(keep, (0, 0), 1.2 * k).max(2).astype(np.float32); a = (cv2.GaussianBlur(m_, (0, 0), 3 * k).astype(np.float32) / 255 * np.clip((lum - 58) / 30, 0, 1))[..., None]; im[:] = (im * (1 - a) + keep * a).astype(np.uint8)
        with c.front(): board(c, g)
