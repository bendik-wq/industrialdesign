"""KEY SEA: a sea that is a town. Small shops with their silver-haired owners at the door ride on a real breaking wave; the foam is keys. See key_sea.md.
Everything is drawn straight from numbers every frame (no pictures, no bakes): `Pad` is a small drawing board with a transform stack, `shop`, `owner`, `key` draw on it, `Sea` puts hundreds of them on one moving wave.
Units on the board: final pixels of a 1080 x 1920 frame, x right, y down. Local drawings: 1 = their own size, x right, z UP, feet at 0."""
import math
import cv2, numpy as np
WH, GRN, RED, CARD = (248, 252, 252), (128, 226, 70), (62, 74, 255), (19, 15, 12)
SLATE, DEEP, GREY = (62, 51, 42), (36, 28, 22), (150, 156, 158)               # three washes of the same dark paper: a face in the light, a face in the shade, and pencil grey
pi = math.pi; sn, cs = math.sin, math.cos; cl = lambda x: min(1., max(0., x)); lerp = lambda a, b, p: a + (b - a) * p
def ease(x): x = cl(x); return x ** 3 * (x * (6 * x - 15) + 10)
mixc = lambda a, b, p: tuple(float(x + (y - x) * p) for x, y in zip(a, b))
def ring(cx, cz, r, a0=0., a1=360., n=18, rz=None): a = np.radians(np.linspace(a0, a1, n + 1)); return np.stack([cx + r * np.cos(a), cz + (rz or r) * np.sin(a)], 1)
def box(x0, z0, x1, z1): return np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], float)
def spline(P, n=10):
    """smooth curve through points (Catmull-Rom)"""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); u = (np.arange(n) / n)[:, None]; o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    return np.vstack(o + [P[-1:]])
class Pad:
    """draws on an image. q = image pixels per final pixel. fog 0..1 sinks the ink into the paper (far things)"""
    def __init__(s, im, q=1.): s.im, s.q = im, q; s.M = np.array([[q, 0, 0], [0, q, 0]], float); s.st = []; s.fog = 0.; s.lw = 1.; s.u = 1.
    def at(s, x, y, size=1., a=0., flip=1., sq=1.):
        """enter a local drawing: its feet at board point (x, y), 1 unit = size px, turned by a (radians, clockwise on screen), sq = squash"""
        s.st.append((s.M, s.u, s.lw)); c, k = cs(a), sn(a); L = np.array([[c * size * flip / math.sqrt(sq), k * size * sq, x], [k * size * flip / math.sqrt(sq), -c * size * sq, y]]); s.M = np.hstack([s.M[:, :2] @ L[:, :2], s.M[:, :2] @ L[:, 2:] + s.M[:, 2:]]); s.u = s.u * size; return s
    def sub(s, x, z, size=1., a=0., flip=1., sq=1.):
        """a local drawing inside a local drawing (z up, a turns counter-clockwise)"""
        s.st.append((s.M, s.u, s.lw)); c, k = cs(a), sn(a); L = np.array([[c * size * flip / math.sqrt(sq), -k * size * sq, x], [k * size * flip / math.sqrt(sq), c * size * sq, z]]); s.M = np.hstack([s.M[:, :2] @ L[:, :2], s.M[:, :2] @ L[:, 2:] + s.M[:, 2:]]); s.u = s.u * size; return s
    def __enter__(s): return s
    def __exit__(s, *a): s.M, s.u, s.lw = s.st.pop()
    def px(s, P): return np.asarray(P, float).reshape(-1, 2) @ s.M[:, :2].T + s.M[:, 2]
    def col(s, c): return mixc(c, CARD, s.fog) if s.fog else c
    def fill(s, P, c=CARD): cv2.fillPoly(s.im, [np.round(s.px(P) * 16).astype(np.int32)], s.col(c), cv2.LINE_AA, 4)
    def line(s, P, w=4., c=WH, close=False):
        """w = final pixels (times lw), not local units: ink keeps its strength when a thing is far away"""
        w = w * s.lw * s.q; P = np.round(s.px(P) * 16).astype(np.int32); n = max(1, int(w + .5)); cv2.polylines(s.im, [P], close, s.col(c), n, cv2.LINE_AA, 4)
        if n > 3 and not close: [cv2.circle(s.im, tuple(int(v) for v in p), int(w * 8), s.col(c), -1, cv2.LINE_AA, 4) for p in (P[0], P[-1])]
    def shape(s, P, c=CARD, w=4., lc=WH): s.fill(P, c); w and s.line(P, w, lc, True)
    def dot(s, x, z, r, c=WH): p = s.px((x, z))[0]; cv2.circle(s.im, tuple(int(v * 16) for v in p), int(max(.6 * s.q, r * s.u * s.q) * 16), s.col(c), -1, cv2.LINE_AA, 4)
# ---------------------------------------------------------------- a key: bow, neck, bit. 1 = its length, hangs down from (0, 0)
KEYH = ring(0, -.2, .2, 90, 450, 16); KEYB = np.array([(-.05, -.38), (.05, -.38), (.05, -.66), (.2, -.66), (.2, -.76), (.12, -.76), (.12, -.83), (.2, -.83), (.2, -.95), (.05, -.95), (.05, -1.), (-.05, -1.)])
def key(p, turn=1., c=WH, w=3.4, solid=True):
    """turn = how much of its face we see (-1..1): it spins about its long axis"""
    t = turn if abs(turn) > .16 else .16 * (1 if turn >= 0 else -1); S = np.array((t, 1.)); s = p.u
    if solid: p.fill(KEYB * S, c); p.fill(KEYH * S, c); p.fill(ring(0, -.19, .1, n=12) * S, CARD)
    else: p.shape(KEYB * S, CARD, w, c); p.shape(KEYH * S, CARD, w, c); p.line(ring(0, -.19, .09, n=12) * S, w * .8, c, True)
# ---------------------------------------------------------------- the owners. 1 = height. silver hair is the only solid white on them
def arm(p, sx, sz, a, b, l=.2, w=4., c=SLATE, lc=WH, thick=.062, hand=True):
    """shoulder, angle of the upper arm, angle of the forearm (0 = down, pi/2 = to the right, pi = up)"""
    e = np.array((sx + l * sn(a), sz - l * cs(a))); h = e + l * np.array((sn(b), -cs(b))); q = np.array([(sx, sz), e, h]); wd = thick * p.u / p.lw; p.line(q, wd + 1.5 * w, lc); p.line(q, max(1., wd - .5 * w), c); hand and p.dot(*(h), thick * .72, lc); return h
def owner(p, kind=0, wave=0., keyup=0., look=0., walk=None, w=3.6, detail=True, lid=0.):
    """a kind old shopkeeper. kind 0 moustache + bald top, 1 bun + glasses, 2 side parting + apron, 3 curls. wave = angle of the greeting forearm, keyup 0..1 holds up the key"""
    lg = [(-.07, 0), (.07, 0)] if walk is None else [(-.02 + .13 * sn(walk), max(0, .05 * cs(walk))), (.02 - .13 * sn(walk), max(0, -.05 * cs(walk)))]; bob = 0 if walk is None else .015 * abs(cs(walk))
    for x, z in lg: p.line([(x * .4, .34), (x, z + .02)], .07 * p.u / p.lw); p.line([(x, z + .015), (x + .055, z + .015)], .045 * p.u / p.lw)
    with p.sub(0, bob):
        body = np.array([(-.14, .3), (-.155, .5), (-.12, .66), (-.05, .72), (.05, .72), (.12, .66), (.155, .5), (.14, .3)]); arm(p, -.115, .645, -.25, .15, w=w)
        p.shape(body, SLATE, w)
        if detail and kind in (0, 2): p.shape(np.array([(-.085, .27), (-.085, .56), (.085, .56), (.085, .27)]), WH, 0); p.line([(-.085, .56), (-.06, .7)], w * .8); p.line([(.085, .56), (.06, .7)], w * .8)       # the apron
        elif detail: p.line([(0, .32), (0, .7)], w * .7); [p.dot(.035, z, .012) for z in (.42, .52, .62)]
        a = lerp(.35, 2.35, keyup); b = lerp(.1, 3.05, keyup) + wave; h = arm(p, .115, .645, a, b, w=w)
        with p.sub(look * .02, .72):
            if kind == 1: p.dot(-.02, .285, .06); p.dot(-look * .03, .155, .135)
            if kind == 3: [p.dot(.125 * cs(t), .15 + .125 * sn(t), .058) for t in np.linspace(-.35, pi + .35, 9)]
            p.shape(ring(0, .13, .115, n=16, rz=.125), SLATE, w)
            if kind == 0: [p.fill(ring(sg * .112, .14, .038, n=8, rz=.055), WH) for sg in (-1, 1)]
            if kind == 1: p.fill(np.vstack([ring(0, .135, .122, 8, 172, 10), [(-.05, .17), (.05, .19)]]), WH)
            if kind == 2: p.fill(np.vstack([ring(0, .135, .128, -8, 188, 12), [(-.1, .17), (.02, .2), (.1, .16)]]), WH)
            if detail:
                for sg in (-1, 1): p.dot(sg * .042 + look * .03, .14, .0135 * (1 - .5 * lid)) if kind != 1 else p.line(ring(sg * .046 + look * .03, .135, .034, n=10), w * .6, WH, True)
                p.dot(look * .045, .105, .02)
                if kind in (0, 2): p.fill(np.array([(-.075, .055), (-.03, .09), (0, .08), (.03, .09), (.075, .055), (.03, .058), (0, .066), (-.03, .058)]) + (look * .035, 0), WH)
                else: p.line(ring(look * .03, .078, .035, 205, 335, 6), w * .6)
    return h + (0, bob)
# ---------------------------------------------------------------- the shops. 1 = width of the front; they stand 3/4 to us, light falls from the left
def awning(p, x0, x1, z0, z1, n=6, out=.05, w=3.4):
    e = np.linspace(x0 - out, x1 + out, n + 1); t = np.linspace(x0, x1, n + 1); r = (e[1] - e[0]) / 2
    for i in range(n):
        q = np.vstack([[(t[i], z1), (e[i], z0)], ring((e[i] + e[i + 1]) / 2, z0, r, 180, 360, 6, rz=r * .8), [(e[i + 1], z0), (t[i + 1], z1)]]); p.shape(q, WH if i % 2 == 0 else DEEP, w)
def pole(p, x, z0, z1, r, T, w=3.):
    """the barber's pole. As long as it turns the business is running"""
    P_ = box(x - r, z0, x + r, z1); p.fill(P_, WH); n = 4; h = (z1 - z0) / n
    for i in range(-1, n + 1):
        a = z0 + (i + (T * .55) % 1) * h; q = np.array([(x - r, a), (x + r, a + h * .62), (x + r, a + h * 1.08), (x - r, a + h * .46)]); q[:, 1] = np.clip(q[:, 1], z0, z1); p.fill(q, CARD)
    p.line(P_, w, WH, True); p.shape(ring(x, z1, r * 1.35, 0, 180, 8), WH, 0); p.shape(ring(x, z0, r * 1.35, 180, 360, 8), WH, 0)
LIT = (214, 226, 228)
def shop(p, kind='barber', T=0., door=0., light=1., w=3.6, face=SLATE, man=None, big=False):
    """kind: barber garage bakery clinic florist keys. door 0..1 opens. man = function(p) that draws whoever stands in the open door"""
    lit = mixc(DEEP, LIT, light); H = .78 if kind != 'garage' else .7; d, e = .17, .07                                                      # d, e: the side wall runs back to the right
    p.shape([(.5, 0), (.5 + d, e), (.5 + d, H + e), (.5, H)], DEEP, w)
    if kind in ('barber', 'clinic', 'florist'): p.shape([(-.5, 0), (.5, 0), (.5, H), (-.5, H)], face, w); p.shape([(-.54, H), (.54, H), (.54 + d, H + e), (-.54 + d, H + e)], DEEP, w); p.shape(box(-.55, H - .04, .55, H + .03), face, w)
    elif kind == 'garage': p.shape([(.5, H), (.5 + d, H + e), (d, H + .24 + e), (0, H + .24)], DEEP, w); p.shape([(-.5, 0), (.5, 0), (.5, H), (0, H + .24), (-.5, H)], face, w)
    else: p.shape([(-.55, H), (.55, H), (.42 + d, H + .3 + e), (-.42 + d, H + .3 + e)], DEEP, w); p.shape([(-.5, 0), (.5, 0), (.5, H), (-.5, H)], face, w); p.shape(box(.12, H + .16, .25, H + .46), face, w)
    if kind == 'garage':
        o = .16; p.shape(box(-.36, 0, .36, .56), lit, w); [p.line([(-.36, z), (.36, z)], w * .7, CARD) for z in (.56 - o * .33, .56 - o * .66)]; p.fill(box(-.36, .56 - o, .36, .56), face); [p.line([(-.36, .56 - o * k), (.36, .56 - o * k)], w * .7) for k in (.33, .66, 1)]
        p.fill(np.array([(-.3, .1), (-.29, .22), (-.2, .24), (-.13, .36), (.13, .36), (.2, .24), (.29, .22), (.3, .1)]), CARD); [p.dot(x, .19, .03, LIT) for x in (-.21, .21)]; p.fill(box(-.27, 0, -.17, .1), CARD); p.fill(box(.17, 0, .27, .1), CARD); p.fill(np.array([(-.1, .26), (-.08, .33), (.08, .33), (.1, .26)]), LIT)
        with p.sub(0, H + .04, .2, -.7): p.line([(-.5, 0), (.35, 0)], w * 1.5); p.line(ring(.55, 0, .2, 40, 320, 8), w * 1.3)                              # spanner on the gable
    else:
        p.shape(box(-.42, .14, .1, .47), lit, w); p.line([(-.16, .14), (-.16, .47)], w * .8, CARD if light > .5 else WH); p.shape(box(.19, 0, .42, .47), lit if door > .02 else DEEP, w)
        if door < .98: a = 1 - door; p.shape([(.19, 0), (.19 + .23 * a, -.03 * door), (.19 + .23 * a, .47 + .02 * door), (.19, .47)], face, w); a > .4 and p.fill(box(.225, .25, .225 + .16 * a, .42), lit)
        if kind != 'clinic': awning(p, -.46, .46, .47, .62, w=w * .8)
        if kind == 'clinic': p.line([(-.46, .52), (.46, .52)], w); q = np.array([(-.03, .09), (.03, .09), (.03, .03), (.09, .03), (.09, -.03), (.03, -.03), (.03, -.09), (-.03, -.09), (-.03, -.03), (-.09, -.03), (-.09, .03), (-.03, .03)]) * 1.75; p.shape(box(-.24, H - .22, .24, H + .24), face, w); p.fill(q + (0, H + .01), WH)
        if kind == 'barber': pole(p, -.57, .16, .56, .045, T, w * .7)
        if kind == 'barber' and big: pass
        if kind == 'bakery': p.fill(np.vstack([ring(-.3, .2, .07, 0, 180, 6)]), CARD); p.fill(np.vstack([ring(-.06, .2, .07, 0, 180, 6)]), CARD); [p.line(np.array([(x, H + .53 + z * .5), (x + .03 * sn(T * 1.4 + z * 9), H + .53 + z * .5 + .08)]), w * .8, GREY) for x, z in ((.18, .02), (.2, .2))]
        if kind == 'florist': [(p.line([(x, .14), (x + .02 * sn(T + x * 9), .27)], w * .7, CARD), p.dot(x + .02 * sn(T + x * 9), .29, .035, CARD)) for x in (-.34, -.25, -.08, .02)]
        if kind == 'keys':
            with p.sub(-.1, H + .27, .3, -pi / 2): key(p, 1., WH)
    man and man(p)
KINDS = ('barber', 'garage', 'bakery', 'clinic', 'florist', 'keys')
# ---------------------------------------------------------------- the sea. Two edges make the wave: OUT (its back and crest) and IN (the hollow it stands over). Every row of the town lies on a line between them
# key poses, same number of points, final pixels: 0 flat town by the sea, 1 a hill, 2 the great wave, 3 it closes over the room
OUT = np.array([[(-160, 905), (60, 900), (250, 893), (430, 888), (600, 884), (760, 880), (900, 877), (1040, 874), (1240, 870)],
                [(-160, 800), (20, 690), (170, 590), (330, 510), (500, 480), (660, 510), (800, 600), (920, 700), (1100, 800)],
                [(-160, 640), (-50, 460), (80, 300), (240, 180), (430, 120), (630, 125), (810, 200), (925, 330), (945, 500)],
                [(-160, 560), (-50, 380), (90, 225), (270, 120), (480, 80), (690, 95), (880, 185), (1000, 340), (1010, 540)]], float)
IN = np.array([[(-160, 1200), (60, 1190), (250, 1180), (430, 1172), (600, 1166), (760, 1160), (900, 1156), (1040, 1152), (1240, 1150)],
               [(-160, 1300), (120, 1290), (330, 1230), (480, 1130), (600, 1040), (720, 960), (840, 900), (960, 860), (1100, 850)],
               [(-160, 1420), (170, 1400), (380, 1270), (490, 1090), (515, 910), (535, 740), (610, 590), (750, 505), (945, 500)],
               [(-160, 1420), (170, 1400), (380, 1270), (490, 1090), (505, 890), (535, 700), (640, 545), (810, 470), (1010, 540)]], float)
def pose(K, g): i = int(min(len(K) - 2, max(0, math.floor(g)))); return K[i] + (K[i + 1] - K[i]) * (g - i)
class Sea:
    """rows of shops on one wave. draw(pad, g, T): g = the pose (0 flat .. 2 great wave .. 3 closing), T = seconds (slow swell, drift, everybody's small life)"""
    def __init__(s, rows=6, size=150., seed=3, drift=5.):
        s.rows, s.size, s.drift = rows, size, drift; g = np.random.default_rng(seed); s.J = []
        for j in range(rows): n = 60; s.J.append(dict(kind=(g.permutation(np.tile(np.arange(6), 10)))[:n], man=g.integers(0, 4, n), dz=g.uniform(-.06, .06, n), ph=g.uniform(0, 1, n), k=g.uniform(.92, 1.1, n), gap=g.uniform(1.16, 1.3, n)))
    def line(s, v, g, T, amp=1.):
        """row line v (0 back .. 1 hollow): points, tangent"""
        a, b = spline(pose(OUT, g), 12), spline(pose(IN, g), 12); P = a + (b - a) * v; d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        e = np.sin(L / 118. - T * .95 + v * 9.) * 9 + np.sin(L / 61. - T * 1.4 + v * 23.) * 3.5; e = e * amp * np.clip((L[-1] - L) / 260, 0, 1); return P + np.stack([d[:, 1], -d[:, 0]], 1) * -e[:, None] * -1, d, L
    def draw(s, p, g, T, up=lambda x: 0., door=lambda x: 0., fog=.5, foam=1., light=1., wave=lambda x: 0., v1=.87, w=3.2, skip=None):
        a, _, _ = s.line(0, g, T); b, _, _ = s.line(1, g, T); tip = cl(g - 1)
        p.fill(np.vstack([a, b[::-1]]), DEEP)
        for j in range(s.rows):
            v = (j / (s.rows - 1)) ** .9 * v1; P, d, L = s.line(v, g, T); near = j / (s.rows - 1); sz = s.size * lerp(.62, 1.08, near); q = s.J[j]; p.fog = fog * (1 - near) ** 1.3
            x = (T * s.drift * lerp(.7, 1.2, near) + 37 * j) - 60; i = 0; R_, M_ = [], []
            while x < L[-1] - lerp(30, 130, tip) and i < 60:
                if x > 0: R_.append((x, i))
                x += sz * q['gap'][i]; i += 1
            for x, i in R_:
                X, Y = np.interp(x, L, P[:, 0]), np.interp(x, L, P[:, 1]); tx, ty = np.interp(x, L, d[:, 0]), np.interp(x, L, d[:, 1]); ang = math.atan2(ty, tx); lean = ang * (.42 if ang < 0 else .85); fade = ease((L[-1] - x - lerp(20, 90, tip)) / 160)
                if X < -200 or X > 1280 or fade <= .05: continue
                k = sz * q['k'][i] * (.35 + .65 * fade); o = 1 - .0
                with p.at(X, Y + k * .05, k, lean): shop(p, KINDS[q['kind'][i]], T + q['ph'][i], door=door(X), light=light, w=w * lerp(.62, 1, near))
                if up(X) > .02 and k > 50: M_.append((x + sz * .6, i, k))
            for x, i, k in M_:
                if x > L[-1] - lerp(30, 150, tip): continue
                X, Y = np.interp(x, L, P[:, 0]), np.interp(x, L, P[:, 1]); ang = math.atan2(np.interp(x, L, d[:, 1]), np.interp(x, L, d[:, 0])); lean = ang * (.3 if ang < 0 else .7); m = up(X)
                with p.at(X, Y + k * .07, k * .62 * m, lean): owner(p, q['man'][i], .35 * sn(T * 3.2 + q['ph'][i] * 6) * wave(X), wave(X), look=.6, w=w * lerp(.6, .9, near), detail=k > 78)
            # the water in front of their feet: a dark band with one strong white edge and two pulled lines, like a print
            e = np.array([[0, 0]]); Q = P + np.stack([-d[:, 1], d[:, 0]], 1) * 0; n = np.stack([-d[:, 1], d[:, 0]], 1); c = np.sin(L / 24. - T * 1.1 + j) * 2.2; Q = P + n * (c + sz * .02)[:, None]; p.fill(np.vstack([Q, b[::-1]]), mixc(CARD, DEEP, near)); p.line(Q, 7.5 * lerp(.55, 1, near) * foam)
            wd = sz * .62
            for f, ww in ((.22, 2.4), (.4, 1.6)): r = slice(int(len(Q) * (.06 + .1 * f)), int(len(Q) * (.93 - .3 * f))); p.line((Q + n * wd * f)[r], ww * lerp(.7, 1, near), GREY)
        p.fog = 0.; s.crest(p, g, T, a, b, foam)
    def crest(s, p, g, T, a, b, foam=1.):
        """the white of the wave: a heavy rope of foam along the crest that opens into claws, and every claw lets go of keys"""
        t = cl((g - .8) / 1.2) * foam
        if t <= .01: p.line(a, 5); return
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; L /= L[-1]; d = np.gradient(a, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); th = 58 * t * np.clip((L - .18) / .5, 0, 1) ** 1.2 * (1 + .0 * L); k = np.sin(L * 46 - T * .9); up_ = a - n * (6 + 9 * t * (.5 + .5 * k) * np.clip(L * 3 - .4, 0, 1))[:, None]; lo = a + n * (th * (1 + .28 * np.sin(L * 60 + 1 - T * .7)))[:, None]; p.fill(np.vstack([up_, lo[::-1]]), WH); e_ = a[-1] + n[-1] * th[-1] * .42; p.fill(ring(e_[0], e_[1], th[-1] * .62, n=14), WH)
        r = np.random.default_rng(8); C_ = np.array([(-.5, -.1), (-.46, .3), (-.28, .68), (.06, .92), (.5, .98), (.82, .8), (.92, .5), (.78, .66), (.5, .76), (.3, .66), (.26, .4), (.42, .12), (.5, -.1)])      # one claw: root at 0, hangs down, its tip curls back
        for i, u in enumerate(np.linspace(.44, 1., 10)):
            q = np.array([np.interp(u, L, a[:, c]) for c in (0, 1)]); dd = np.array([np.interp(u, L, d[:, c]) for c in (0, 1)]); nn = np.array((-dd[1], dd[0])); le = lerp(46, 118, ((u - .44) / .56) ** 1.3) * t * r.uniform(.86, 1.1); sw = .10 * sn(T * .8 + i * .7); th_ = np.interp(u, L, th) * .72; o = q + nn * th_; f = dd * cs(sw) + nn * sn(sw); g_ = nn * cs(sw) - dd * sn(sw); W_ = le * .62; K_ = spline(o + C_[:, :1] * W_ * f + C_[:, 1:] * le * g_, 4); p.fill(K_, WH)
            for m, (x, z) in enumerate(((.62, .3), (-.1, .45))): p.line(np.array([o + f * W_ * (x - .5) + g_ * le * (z - .3), o + f * W_ * (x - .44) + g_ * le * z]), 2.4, GREY)
if __name__ == '__main__':
    import sys
    if sys.argv[2:]:
        O = []
        for g in map(float, sys.argv[2:]):
            im = np.zeros((1920 * 3 // 2, 1080 * 3 // 2, 3), np.uint8); im[:] = (64, 56, 50); im[1260:] = (150, 140, 130); Sea().draw(Pad(im, 1.5), g, 3., up=lambda x: 1., wave=lambda x: .8); O.append(cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA))
        cv2.imwrite(sys.argv[1], np.hstack(O)); sys.exit()
    im = np.zeros((1600, 2160, 3), np.uint8); im[:] = (70, 60, 52); p = Pad(im, 2.)
    for i, k in enumerate(KINDS):
        with p.at(190 + (i % 3) * 340, 330 + (i // 3) * 330, 230): shop(p, k, .3, door=[0, 1, .9, 1, .5, 0][i])
        with p.at(190 + (i % 3) * 340 + 150, 340 + (i // 3) * 330, 130): owner(p, i % 4, .3 * (i % 2), i % 2)
    for i in range(6):
        with p.at(60 + i * 60, 700, 60): key(p, cs(i * .6), solid=i % 2 == 0)
        with p.at(500 + 70 * i, 780, 60): owner(p, i % 4, 0, 1, detail=True, w=3)
        with p.at(500 + 70 * i, 720, 60): shop(p, KINDS[i], w=2.4)
    cv2.imwrite(sys.argv[1], cv2.resize(im, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA))
