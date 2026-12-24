"""You want my f*cking security? A banker protects himself: helmet, vest, armbands, ring, then a second vest over everything, until he is a ball as big as the garage and out of the ball comes one mitten with a form: YOUR HOUSE.
Against him stands a deal that needs none of it. He looks at the bricks, the air goes out, and what is left is a small friendly man in gloves three sizes too big.
Rubber and air: ../lab/inflate.py, baked by ../longform/sims/inflate_security.py (python3 inflate_security.py [name])."""
import math, os, sys
import cv2, numpy as np
import vert as V, motion as M, flow, type_ink as ti, inflate as I
from motion import *
from vert import at, end, cam
A = lambda *v: np.array(v[0] if len(v) == 1 else v, float); pi = math.pi; sn, cs = math.sin, math.cos
sys.path.insert(0, V.HERE + '/../longform/sims'); from inflate_security import HEAD, HELM, K
R = V.R; tEnd = R['len']; GREY = (150, 156, 158); DIM = (96, 101, 104)
# ---------------------------------------------------------------- stage units -> the picture (1 unit = 200 px, middle of the frame = 0)
class Stage:
    """where the drawn stage sits in the picture at this moment"""
    def __init__(s, x=0., z=0., k=1., turn=0.): s.o, s.k, s.c, s.s = A(x, z), k, cs(turn), sn(turn)
    def __call__(s, P): P = np.asarray(P, float).reshape(-1, 2) * s.k; return np.c_[1080 + 200 * (s.o[0] + s.c * P[:, 0] - s.s * P[:, 1]), 1920 - 200 * (s.o[1] + s.s * P[:, 0] + s.c * P[:, 1])]
def line(c, q, w=15., col=WH, seed=0, p=1., p0=0., boil=1.): q = np.asarray(q, float); len(q) > 1 and ti.stroke(c, q, np.broadcast_to(np.asarray(w, float), (len(q),)).copy(), col, p, p0, seed, boil)
def curve(P, n=8):
    """a smooth line through a few points"""
    P = np.asarray(P, float); q = np.r_[2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]; u = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * u + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * u ** 2 + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * u ** 3) for i in range(1, len(q) - 2)]; return np.r_[np.concatenate(o), P[-1:]]
def closed(q): return np.r_[q, q[:1]]
def inside(q, d):
    """a closed line moved inwards by d pixels (q anticlockwise in stage units = clockwise on the screen)"""
    t = np.roll(q, -2, 0) - np.roll(q, 2, 0); n = np.c_[t[:, 1], -t[:, 0]] / (np.hypot(*t.T)[:, None] + 1e-6); s = np.sign(((q.mean(0) - q) * n).sum(1).mean()); return q + n * s * np.asarray(d, float).reshape(-1, 1)
# ---------------------------------------------------------------- rubber
def rubber(c, S, P, pr, seed, w=17., face=None, tight=1., col=WH, seam=True, a=1., valve=None):
    """one cushion: dark skin, a firm outline, the welded seam where nothing touches it, creases where it is pinched, one glint if it is tight"""
    P = I.round_(P); q = S(P); n = len(q); pr = np.interp(np.arange(n) / 3, np.arange(len(pr) + 1), np.r_[pr, pr[:1]]); k = S.k
    c.fill(q, CARD); free = pr < 2e-4; j = int(np.argmax(np.convolve(np.r_[pr, pr, pr], np.ones(9), 'same')[n:2 * n]))
    q_ = np.roll(q, -j, 0); f_ = np.roll(free, -j); line(c, closed(q_), w, col, seed)
    if seam and tight > .3:                                                  # the longest stretch that touches nothing
        best = (0, 0); i = 0
        while i < n:
            if f_[i]:
                e = i
                while e < n and f_[e]: e += 1
                best = max(best, (e - i, i)); i = e
            else: i += 1
        m, i0 = best
        if m > 30: g = int(m * .10); idx = np.arange(i0 + g, i0 + m - g); z = inside(q_, 46 * k)[idx]; u = np.linspace(0, 1, len(z)); line(c, z, 7.5 * np.clip(np.minimum(u, 1 - u) * 9, .25, 1), DIM, seed + 50, boil=.5)
    if tight > .5:                                                           # the glint: always up on the left, it does not turn with the rubber
        d = q - q.mean(0); t = d @ A(-.55, -.84); i = int(np.argmax(t)); z = inside(q, 100 * k); idx = (i + np.arange(-9, 10)) % n; dirc = 1 if z[idx[-1], 0] > z[idx[0], 0] else -1; z = z[idx[::dirc]]; u = np.linspace(0, 1, len(z)); line(c, z[:12], 15 * k * np.sin(pi * np.clip(u[:12] * 1.45 + .06, .1, .94)) ** .5, WH, seed + 60, boil=.6); line(c, z[14:17], 13 * k, WH, seed + 61, boil=.6)
def affine(P, Q): A_, t, a = I.rigid(P, Q); return lambda X: np.asarray(X, float).reshape(-1, 2) @ A_.T + t
def turned(P, Q):
    """only place and turn, no squash"""
    P, Q = np.asarray(P), np.asarray(Q); _, _, a = I.rigid(P, Q); m, o = Q.mean(0), P.mean(0); co, si = cs(a), sn(a); return lambda X: (np.asarray(X, float).reshape(-1, 2) - o) @ A([(co, si), (-si, co)]) + m
def ell(x, z, a, b, n=26, t0=90.): t = np.radians(t0) + np.linspace(0, 2 * pi, n, endpoint=False); return np.c_[x + a * np.cos(t), z + b * np.sin(t)]
def head(c, S, q, st, seed=900):
    """his face: two eyes, two brows, a nose, a mouth; the helmet; a visor that fogs up. q = bodies of a bake, st = what he feels: gaze (x, z), lid, brow (height, worry), smile, open, wide, visor 0 down .. 1 up, fog"""
    st = dict(gaze=(0, 0), lid=0., brow=(0., 0.), smile=.4, open=0., wide=1., visor=None, fog=0., wipe=0., puff=0., helmet=True) | st; F_ = affine(HEAD, q['head']); H = turned(HELM, q['helmet']) if 'helmet' in q else F_; f = lambda X: S(F_(A(X) * K)); h = lambda X: S(H(A(X) * K)); k = S.k; w = 14 * k
    sq = np.linalg.svd(np.stack([F_((1, 0))[0] - F_((0, 0))[0], F_((0, 1))[0] - F_((0, 0))[0]]))[1][1]
    P = S(I.round_(q['head'])); c.fill(P, CARD); line(c, closed(np.roll(P, 60, 0)), 14 * k, WH, seed)
    gx, gz = st['gaze']
    for g in (-1, 1):                                                        # eyes: white, with the lid as a straight edge
        x0, z0, a, b = g * .215, -.02, .125, .155; top = z0 + b - 2 * b * min(1., st['lid'] + (.0 if not st['puff'] else .3 * st['puff'])); e = ell(x0, z0, a, b); e[:, 1] = np.minimum(e[:, 1], top + .02 * np.cos((e[:, 0] - x0) / a * 1.4))
        if st['lid'] < .86: c.fill(f(e), WH); p = ell(x0 + gx * .055, z0 + gz * .065, .062, .074, 18); p[:, 1] = np.minimum(p[:, 1], top); c.fill(f(p), CARD)
        else: line(c, f(curve([(x0 - .12, z0 - .02), (x0, z0 - .07), (x0 + .12, z0 - .02)])), 11 * k, WH, seed + 5 + g)
        bh, bw = st['brow']; line(c, f(curve([(g * .09, .215 + bh * .10 + bw * .07), (g * .22, .245 + bh * .11), (g * .35, .20 + bh * .10 - bw * .07)])), 13 * k, WH, seed + 9 + g)
    line(c, f(curve([(-.045, -.17), (-.03, -.225), (.03, -.225), (.05, -.165)])), 9 * k, WH, seed + 14)
    sm, op, wd = st['smile'], st['open'], st['wide'] * min(1., sq * 1.02); z0 = -.40
    if op > .05: c.fill(f(ell(0, z0, .07 + .06 * wd, .02 + .10 * op)), (30, 26, 60)); line(c, closed(f(ell(0, z0, .07 + .06 * wd, .02 + .10 * op))), 10 * k, WH, seed + 16)
    else: line(c, f(curve([(-.15 * wd, z0 + .05 * sm), (0, z0 - .045 * sm), (.15 * wd, z0 + .05 * sm)])), 11 * k, WH, seed + 16)
    if sq < .93 or st['puff'] > .05: b_ = max(st['puff'], (1 - sq) * 3); [line(c, f(curve([(g * .30, -.27), (g * (.235 - .02 * b_), -.38), (g * .29, -.49)])), 9 * k, WH, seed + 18 + g) for g in (-1, 1)]
    if not st['helmet']: return f, h
    out_ = [(-.55, -.17), (-.69, -.13), (-.725, .12), (-.67, .42), (-.47, .70), (-.18, .84), (0, .86), (.18, .84), (.47, .70), (.67, .42), (.725, .12), (.69, -.13), (.55, -.17)]; arch = [(.535, .08), (.46, .27), (.25, .375), (0, .40), (-.25, .375), (-.46, .27), (-.535, .08)]; o, r_ = curve(out_), curve([out_[-1]] + arch + [out_[0]])
    c.fill(h(np.r_[o, r_]), CARD); line(c, h(o), 16 * k, WH, seed + 20); line(c, h(r_), 12 * k, WH, seed + 21)
    for g in (-1, 1): line(c, h(curve([(g * .10, .41), (g * .115, .62), (g * .10, .835)])), 8 * k, GREY, seed + 23 + g); line(c, h(curve([(g * .33, .47), (g * .37, .60)])), 9 * k, GREY, seed + 26 + g); line(c, np.r_[h([(g * .60, -.17)]), f([(g * .44, -.50), (g * .20, -.72)])], 8 * k, GREY, seed + 28 + g)
    if st['visor'] is not None:                                              # it turns about its two hinges
        u = st['visor']; up = lambda X: A([(x, .16 + (z - .16) * cs(u * 2.05) + .60 * sn(u * 2.05) * (1 - (x / .72) ** 2 * .55)) for x, z in X]); lo = curve([(-.655, .14), (-.62, -.16), (-.36, -.30), (0, -.335), (.36, -.30), (.62, -.16), (.655, .14)]); hi = curve([(.655, .14), (.45, .30), (0, .405), (-.45, .30), (-.655, .14)])
        z = h(np.r_[up(lo), up(hi)]); c.fill(z, (120, 116, 110), .20); line(c, h(up(lo)), 11 * k, WH, seed + 30)
        if st['fog'] > .01 and u < .3: fo = st['fog']; m = A(0, -.36 + .10 * fo); v = A([(m[0] + .62 * min(1, fo * 1.25) * cs(a) * (1 + .05 * sn(3 * a + 5)), max(-.33 + .10 * abs(cs(a)) ** 2, m[1] + .60 * fo * sn(a))) for a in np.linspace(0, 2 * pi, 40)]); c.fill(h(v), (236, 238, 238), .80)
        for g, x in enumerate((.30, .42)): line(c, h(up([(x + .05, .20), (x - .05, -.08)])), 8 * k, WH, seed + 32 + g)
        for g in (-1, 1): c.fill(h(ell(g * .675, .14, .05, .05)), WH)
    return f, h
def collar(c, S, q, seed=800):
    """the first ring round his neck, squeezed between him and the cushions: a tube with creases"""
    P = I.round_(q['collar']); H_ = np.r_[I.round_(q['head']), I.round_(q['helmet'])]; m = q['head'].mean(0) + A(0, .08); an = np.arctan2(*(P - m).T[::-1]); d = H_ - m; ah = np.arctan2(d[:, 1], d[:, 0]); r = np.hypot(*d.T); inn = []
    for a in an: w = np.abs((ah - a + pi) % (2 * pi) - pi) < .16; inn.append(r[w].max() if w.any() else .8)
    inn = np.array(inn); k = np.hanning(25); inn = np.convolve(np.r_[inn[-12:], inn, inn[:12]], k / k.sum(), 'valid') + .05; Q_ = m + np.c_[np.cos(an), np.sin(an)] * inn[:, None]; o, i_ = S(P), S(Q_); c.fill(o, CARD); line(c, closed(o), 14, WH, seed); n = len(o)
    for j in range(14): a = int((j + .5) * n / 14); u = .30 + .10 * ((j * 7) % 3); z = o[a] + (i_[a] - o[a]) * np.linspace(0, u, 6)[:, None]; line(c, z, np.linspace(9, 4, 6), GREY, seed + 2 + j)
    return i_
def mitten(c, S, wr, ang, k=1., seed=700, flip=1, cuff=True, col=WH, grip=0.):
    """a round safety glove. wr = wrist (stage units), ang = where the fingers point (radians), flip = which side the thumb is, grip 0..1 closes it"""
    co, si = cs(ang), sn(ang); f = lambda X: S(A(wr) + (np.asarray(X, float) * (1, flip) * k) @ A([(co, si), (-si, co)])); g = grip
    pal = curve([(0, -.17), (.20, -.25), (.52 - .08 * g, -.25 + .03 * g), (.70 - .14 * g, -.10 + .06 * g), (.70 - .16 * g, .10), (.52 - .08 * g, .21), (.36, .20), (.30, .19), (.12, .19), (0, .17)]); th = curve([(.10, .17), (.17, .30 - .02 * g), (.29 + .05 * g, .40 - .08 * g), (.40 + .06 * g, .36 - .10 * g), (.39 + .05 * g, .25 - .06 * g), (.32, .17)]); z = f(th); c.fill(z, CARD); line(c, z, 13 * S.k, col, seed + 1); z = f(pal); c.fill(z, CARD); line(c, z, 14 * S.k, col, seed); line(c, f(curve([(.30, .19), (.27, .10), (.30, .03)])), 8 * S.k, col, seed + 2)
    if cuff: q_ = A([(-.16, -.21), (.02, -.21), (.02, .21), (-.16, .21)]); c.fill(f(q_), CARD); [line(c, f([a, b]), 13 * S.k, col, seed + 3 + j) for j, (a, b) in enumerate(zip(q_, np.roll(q_, -1, 0)))]
    return f
def form(c, S, p, ang, k=1., seed=600, sway=0., strike=0., tick=0., a=1.):
    """the paper: a small house, YOUR HOUSE, a line to sign on. p = middle of its upper edge"""
    co, si = cs(ang), sn(ang); w, h = 1.02, 2.55; f = lambda X: S(A(p) + (np.asarray([(x + sway * (z / h) ** 2 * .5, z) for x, z in np.asarray(X, float).reshape(-1, 2)]) * k) @ A([(co, si), (-si, co)])); E = [f(curve(q, 6)) for q in ([(-w, 0), (0, .02), (w, 0)], [(w, 0), (w, -h / 2), (w, -h)], [(w, -h), (0, -h), (-w, -h)], [(-w, -h), (-w, -h / 2), (-w, 0)])]
    c.fill(np.concatenate(E), CARD); [line(c, e, 14 * S.k, WH, seed + i) for i, e in enumerate(E)]; H = [[(-.42, -.98), (-.42, -.58), (0, -.24), (.42, -.58), (.42, -.98), (-.42, -.98)], [(-.12, -.98), (-.12, -.70), (.12, -.70), (.12, -.98)]]; [line(c, f(z), 11 * S.k, WH, seed + 5 + i) for i, z in enumerate(H)]
    q = f([(-.86, -1.10), (.86, -1.10), (.86, -1.46), (-.86, -1.46)]); c.words('YOUR HOUSE', q, 1, RED, fit=True)
    line(c, f([(-.72, -1.72), (.72, -1.72)]), 6 * S.k, GREY, seed + 9); line(c, f([(-.72, -1.92), (.40, -1.92)]), 6 * S.k, GREY, seed + 10); line(c, f([(-.72, -2.30), (.76, -2.30)]), 8 * S.k, WH, seed + 11); [line(c, f(z), 8 * S.k, WH, seed + 12 + i) for i, z in enumerate(([(-.70, -2.24), (-.56, -2.08)], [(-.70, -2.08), (-.56, -2.24)]))]
    return f
def tie(c, S, p, sw=0., k=1., seed=650):
    f = lambda X: S(A(p) + A([(x + sw * (z / 1.5) ** 2, z) for x, z in X]) * k); b = f([(-.10, -.20), (-.21, -1.12), (0, -1.42), (.21, -1.12), (.10, -.20)]); c.fill(b, CARD); line(c, closed(b), 12 * S.k, WH, seed); kn = f([(-.15, .02), (.15, .02), (.10, -.22), (-.10, -.22)]); c.fill(kn, CARD); line(c, closed(kn), 12 * S.k, WH, seed + 1); [line(c, f([(-.15 + .02 * j, -.62 - .22 * j), (.13 + .02 * j, -.46 - .22 * j)]), 8 * S.k, GREY, seed + 2 + j) for j in range(2)]
def ball(c, S, k, t, st, order=('crown', 'hoodL', 'hoodR', 'bellyL', 'bellyR', 'sleeveL', 'sleeveR'), tight=None):
    """the whole second vest with his face in it"""
    q = k.at(t); m = q['head'].mean(0); c.fill(S(ell(*m, 2.4, 2.6)), CARD)
    for j, n in enumerate(order): rubber(c, S, q[n], k.press(n, t), 100 + j * 70, tight=1. if tight is None else tight.get(n, 1.))
    collar(c, S, q); return q, head(c, S, q, st)
# ---------------------------------------------------------------- the first look
V.CAPY.append((0, 1e9, 500))
cam(-9, .8, .42, d=0)
@shot(-.5, 9.9, dim=.45)
def hero(c, t):
    k = I.take('if_hero'); T = c.T; S = Stage(); u = T % 2.9; q, _ = ball(c, S, k, u, dict(visor=0., fog=.5 * (T > 4), gaze=(.4, -.9), smile=.6)); m = q['head'].mean(0); tie(c, S, m + A(0, -1.02), .1)
    b = q['sleeveR']; e = b[int(np.argmin(np.hypot(*(b - m - A(2.35, -3.6)).T)))]; w = e + A(.10, -.55); line(c, S(curve([e + A(-.22, .10), w + A(-.17, -.02)])), 14, WH, 690); line(c, S(curve([e + A(.24, .02), w + A(.17, .02)])), 14, WH, 691); form(c, S, w + A(.05, -.55), .05); mitten(c, S, w, -pi / 2 + .1, 1., flip=1, grip=.4)
    b = q['sleeveL']; e = b[int(np.argmin(np.hypot(*(b - m - A(-3.1, -4.0)).T)))]; mitten(c, S, e + A(-.05, -.2), -pi / 2 - .3, 1., 720, flip=-1)
