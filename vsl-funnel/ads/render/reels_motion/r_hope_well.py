"""HOPE_WELL. The polite sentence is a character: the letter H. Its uprights carry the eyes, its crossbar is the mouth. HOPE you've been well, HI, HOW are you, HOW is your weekend, HAVE you ever thought about selling: every line he says starts with it.
It climbs out of the envelope, bows, pads itself until it is wrapped round him, tiptoes, gets struck out word by word, and stands up straight as the only line that was needed. The green ? is the real question: hidden at first, carried in the open at the end."""
import math, os
import numpy as np
import motion as M, vert, type_ink as ti
from motion import *
from type_ink import Text, aitch, doll, marker, strike, stroke, gait, limb, pop, bend, squash
A, E, cam = vert.at, vert.end, vert.cam; pi, sn, cs = math.pi, math.sin, math.cos
bump = lambda t, a, d, k=1.: k * math.sin(pi * cl((t - a) / d)) ** 2                    # out and home
def blink(t, *at_, d=.16): return max([0.] + [math.sin(pi * cl((t - a) / d)) for a in at_])
def look(t, *k): v = keys(t, *k); return float(v[0]), float(v[1])
QM = Text('?', 1.)                                                                      # the real question
def question(c, pos, s=1., lean=0., sq=1., col=GRN, bow=0.):
    """the ? standing on its dot at pos"""
    def sh(P, l): P = (P - (.29, 0.)) * s; P = squash(P, sq); P = bend(P, bow, .1 * s, .95 * s); P = P + np.c_[P[:, 1] * lean, np.zeros(len(P))]; return np.c_[P[:, 0], np.zeros(len(P)), P[:, 1]] + np.asarray(pos, float)
    QM.draw(c, col=col, shape=sh, wk=s, seed=900)
# ---- the envelope: first and last picture
def envelope(c, pos, s=1., sq=1., inside=None, open_=1., seed=0):
    """an envelope, mouth at the top; inside() is drawn between its back and its front. open_ 1 = flap up, 0 = shut"""
    w, h = 2.75 * s / math.sqrt(sq), 3.1 * s * sq; x, y, z = pos; P = lambda a, b: np.array((x + a * w, y, z + b * h)); tip = P(0, 1 + (.62 if open_ > .5 else .58) * (2 * open_ - 1)); W_ = s ** .5
    c.fill(c.px([P(-1, 0), P(-1, 1), P(1, 1), P(1, 0)])); fl = c.px([P(-1, 1), tip, P(1, 1)])
    if open_ >= .5: c.fill(fl); c.pen(fl, WH, 13 * W_, seed=seed + 1)
    inside and inside()
    q = c.px([P(-1, 1), P(0, .42), P(1, 1), P(1, 0), P(-1, 0)]); c.fill(q); c.pen(np.r_[q, q[:1]], WH, 15 * W_, seed=seed + 2); c.pen(c.px([P(-1, 0), P(-.12, .52)]), WH, 11 * W_, seed=seed + 3); c.pen(c.px([P(1, 0), P(.12, .52)]), WH, 11 * W_, seed=seed + 4)
    if open_ < .5: c.fill(fl); c.pen(np.r_[fl, fl[:1]], WH, 13 * W_, seed=seed + 1)
# ================================================================ 1  the sentence climbs out of the envelope and bows
T_ = (A('hope'), A("you've"), A('been'), A('well.')); ROW1, ROW2 = Text("HOPE YOU'VE", 1.25), Text('BEEN WELL', 1.25); Z1, Z2 = 5.62, 4.02; HX = -ROW1.w / 2 + .42 * 1.25; I_ = np.eye(3)
def polite(c, f=None, col=WH, only=None):
    """the sentence in its two rows without its H. f(word 0..3, place 0..16, letter, row) -> motion"""
    for r, (T, z) in enumerate(((ROW1, Z1), (ROW2, Z2))):
        def g(l, r=r): w = r * 2 + l['word']; return None if (r == 0 and l['i'] == 0) or (only is not None and w not in only) else f(w, l['i'] + 9 * r, l, r) if f else {}
        T.draw(c, (0, 0, z), f=g, col=col, seed=100 * r)
W0 = [ROW1.words[0][1]['i'], ROW1.words[1][0]['i'], 9, 9 + len(ROW2.words[0])]           # first letter of each word, counted through
def leap(t, a, frm, to, d=.36, h=1.): """anticipation is the caller's; this is the flight: (place, progress, seconds since landing)"""; u = cl((t - a) / d); e = u * u * (3 - 2 * u); return np.array(frm, float) * (1 - e) + np.array(to, float) * e + (0, 0, 4 * h * u * (1 - u)), u, t - a - d
def thud(age, k=.26): """squash of a landing, 1 = at rest"""; return 1. if age < 0 else 1 - k * math.exp(-7.5 * age) * cs(21 * age)
@shot(-1., A('why', 0) + .02)
def s01_out_of_the_envelope(c, t):
    t -= 1.; a0 = T_[0]; k = sum(ease((t - a + .05) / .45) for a in T_) / 4; rec = sum(bump(t, a - .18, .40, .13) for a in T_); s = lerp(1., .40, k); z = lerp(3.0, 2.2, k); duck = ease((t - a0 + .46) / .24) * (t < a0 - .12); nod = lambda i: bump(t, a0 + .92 + .042 * i, .66); L0 = a0 - .13
    def inside():
        if t < L0: aitch(c, (0, 0, z + .95 - duck * .62 + .10 * sn(t * 2.1)), 2.15, look=look(t, (.10, (-.8, .1)), (.40, (-.8, .1)), (.58, (.8, .1)), (.88, (.8, .1)), (1.06, (0, -.8))), wide=1 + .10 * bump(t, .5, .3), brow=1., browz=.25 * bump(t, .45, .5) - .3 * duck, mouth=.2, leg=0, lid=blink(t, .5, .97), sq=1 - .16 * duck)
    envelope(c, (0, 0, z), s, 1 - rec, inside, open_=1 - ease((t - T_[3] - .18) / .3))
    if t >= L0:                                                                          # the H leaps to the head of its line
        p, u, age = leap(t, L0, (0, 0, 3.4), (HX, 0, Z1), h=.9); aitch(c, p, lerp(2.15, 1.25, ease(u)), look=look(t, (a0 + .25, (.8, -.1)), (a0 + .70, (.8, -.3)), (a0 + .92, (-.0, -.9))), brow=1., mouth=lerp(.1, .95, ease((t - a0 - .3) / .4)), leg=0, sq=(1 + .25 * sn(pi * u)) * thud(age), bow=.95 * nod(0), lid=max(.5 * nod(0), blink(t, a0 + 1.70)))
    def f(w, n, l, r):
        a = T_[w] - .13 + .026 * (n - W0[w]) + (.05 if w == 0 else 0)
        if t < a: return None
        x = l['x'] + l['adv'] / 2; T, Zr = ((ROW1, Z1), (ROW2, Z2))[r]; p, u, age = leap(t, a, (T.w / 2 - x, 0, 3.1 * s + z - .6 - Zr), (0, 0, 0), h=.7); return dict(d=p, k=lerp(.3, 1, out(u, 2)), sq=(1 + .2 * sn(pi * u)) * thud(age, .2), bend=.95 * nod(n if r == 0 else n - 8), piv=(x, 0.))
    polite(c, f)
