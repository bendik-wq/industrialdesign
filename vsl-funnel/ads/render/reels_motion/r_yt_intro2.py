"""r_yt_intro2: the long hard channel intro, 16.7 s, 16:9, 24 fps on twos (400 frames = 200 drawings), beat = 10 frames.
    . env.sh yt_intro2;  python3 r_yt_intro2.py all [D0 D1] | still D .. | film OUT.mp4 [H] [WAV] | check
Look: lab/trailer_look.py; the person before the wall: r_yt_intro.py. Pictures come from $LF first, then from version 1.
Times follow voice/hits3.json. d = number of the drawing (frame / 2), k = drawings since the start of a section.

  A    0  Everyone    10 tells you   20 to start (door)   30 a business.
  B   40  From        45 0           50 No customers.     57 No team.   65 No money.   70 No No No No
  C   75  silence: "Or", then black
  D   80  Buy one.    90 boardroom   93 nearer            95 Already open.   100 Already running.
  E  105  Find it.   115 Fund it.   125 Sign it.         135 Own it. (three beats)
  F  150  tiles      153 negative   155 heat   157 real  160 .. ten portraits   175 eye   178 black
  G  180  Josh Li    190 push       195 calm
"""
import glob
import os
import subprocess
import sys
import time
from functools import lru_cache
import cv2
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lab'))
import trailer_look as T
import r_yt_intro as V

LF = os.environ['LF']
OLD = os.path.join(os.path.dirname(LF.rstrip('/')), 'yt_intro')
N = 200
f3 = np.float32


def find(kind, name):
    """first folder or clip of that name: this film, then version 1"""
    for b in (f'{LF}/{kind}', f'{OLD}/{kind}'):
        p = sorted(glob.glob(f'{b}/{name}'))
        if p:
            return p
    return []


@lru_cache(8)
def josh(who, k=0):
    L = find('josh', f'{who}/0*.png')
    a = cv2.imread(L[0], -1)[..., 3]
    x, y, w, h = cv2.boundingRect(np.uint8(a > 20))
    i = cv2.imread(L[min(k, len(L) - 1)], -1)[:-30]
    i = i[max(0, y - 20):, max(0, x - 40):x + w + 40]
    return i[:np.nonzero(i[..., 3].max(1) > 128)[0].max() - 3]


@lru_cache(4)
def sheet(kind, f):
    L = find('sets', f'{kind}/0*.png')
    n = [int(os.path.basename(p)[:5]) for p in L]
    return T.pic(cv2.imread(L[int(np.argmin([abs(a - f) for a in n]))]))


V.josh, V.sheet, V.SETS = josh, sheet, OLD + '/sets'


# ---------------------------------------------------------------- rows of pictures of one brightness
# clip (part of its name in archive/, after | what stands in for it), its frame, how many drawings it stands, middle, zoom
ROWS = dict(
    everyone=[('a1_crowd', 4, 2, (.5, .55), 1.05), ('a4_mouth', 4, 2, (.6, .5), 1.05), ('a3_crowd', 6, 1, (.5, .5), 1.05), ('a7_type', 2, 2, (.5, .5), 1.05), ('a2_crowd', 6, 1, (.5, .5), 1.05), ('a5_press', 10, 2, (.35, .5), 1.1)],
    tells=[('a8_trombone', 4, 2, (.5, .55), 1.1), ('e3_operators', 4, 2, (.5, .5), 1.05), ('e3b_operators', 6, 1, (.5, .5), 1.05)],
    business=[('a6_typists', 12, 2, (.5, .50), 1.15), ('hard_2', 10, 1, (.4, .6), 1.1), ('d5_chimneys', 6, 2, (.5, .5), 1.1), ('hard_1', 30, 1, (.5, .5), 1.05), ('hard_5', 20, 1, (.5, .6), 1.1), ('hard_6', 22, 3, (.58, .42), 1.4)],
    zero=[('a9_pendulum', 6, 3, (.35, .5), 1.05), ('e2_exchange', 6, 1, (.5, .5), 1.05), ('e2_exchange', 8, 1, (.5, .5), 1.35)],
    customers=[('b2_chairs', 4, 5, (.5, .6), 1.05), ('b1_chairs', 8, 2, (.45, .5), 1.05)],
    team=[('b4_man', 8, 5, (.45, .45), 1.12), ('b3_bench', 8, 3, (.45, .4), 1.05)],
    money=[('hard_4', 8, 3, (.6, .5), 1.05), ('hard_4', 14, 2, (.45, .72), 1.8)],
    open=[('hard_3', 14, 5, (.5, .6), 1.1)],
    running=[('d1_switch', 9, 2, (.5, .5), 1.05), ('d2_gears', 6, 1, (.4, .5), 1.05), ('d3_belt', 4, 1, (.6, .4), 1.05), ('d4_cranks', 6, 1, (.5, .5), 1.05)],
    find=[('buy_2', 29, 2, (.5, .5), 1.05), ('e4_eye', 8, 1, (.5, .5), 1.05), ('JOSH', 'up', 2, (1.30, .36), .78), ('buy_3', 30, 2, (.6, .4), 1.4), ('d6_arc', 4, 1, (.5, .5), 1.05), ('buy_4', 18, 2, (.5, .5), 1.05)],
    fund=[('e1_hand', 4, 2, (.45, .5), 1.05), ('SET', 'vault', 1, (4, 8), 1.05), ('JOSH', 'gym', 2, (1.30, .16), .62), ('e1_hand', 14, 2, (.4, .35), 1.8), ('buy_1', 18, 1, (.5, .5), 1.05), ('SET', 'vault', 2, (8, 10), 1.35)],
    sign=[('buy_1', 12, 2, (.35, .4), 1.6), ('buy_6', 20, 1, (.5, .5), 1.05), ('JOSH', 'fleece', 2, (1.32, .40), .86), ('buy_1', 16, 2, (.4, .5), 1.1), ('hard_3', 6, 1, (.5, .5), 1.2), ('buy_5', 24, 2, (.45, .5), 1.7)])
MEAN = .155


@lru_cache(40)
def clip(name, f):
    p = next(q for q in (find('archive', f'*{x}*.mp4') for x in name.split('|')) if q)
    c = cv2.VideoCapture(p[0])
    c.set(cv2.CAP_PROP_POS_FRAMES, min(f, int(c.get(7)) - 1))
    return c.read()[1]


def pick(name, k):
    """entry of a row that stands at drawing k, and how long it has stood"""
    R, i = ROWS[name], 0
    while k >= R[i][2] and i < len(R) - 1:
        k -= R[i][2]
        i += 1
    return R[i], k


def raw(name, k, S, push=.04):
    """drawing k of a row: every picture moves (its own frames) and is pushed while it stands"""
    (n, f, _, fo, z), k = pick(name, k)
    if n == 'SET':
        return T.cover(sheet(f, fo[min(k, 1)]), S, z * (1 + push * k))
    return T.cover(T.pic(clip(n, f + 2 * k)), S, z * (1 + push * k), focus=fo)


def tone(p, mean):
    p = T.curve(p, **T.level(p, mean))
    return p * min(1., mean / max(1e-3, float(T.luma(p).mean())))


def row(name, k, S, d, world='archive', mean=MEAN, **kw):
    e, j = pick(name, k)
    if e[0] == 'JOSH':                                      # he stands in his own colours between the green pictures
        return portrait(S, d, e[1], 2 + j, *e[3], e[4] * (1 + .05 * j), DARK, (-.6, 0))
    return T.film(T.grade(tone(raw(name, k, S, **kw), mean), world), d, world)


def calm(g, m, amount=.62):
    """the picture gives way under the letters where it is light: every word reads at once"""
    h = g.shape[0]
    return g * (1 - amount * np.clip(1.5 * T.blur(m, .035 * h), 0, 1) * T.smooth(T.blur(T.luma(g), .01 * h), .16, .5))[..., None]


# ---------------------------------------------------------------- him: placed by his eyes
# take: eyes x y and height from crown to chin in px of the 4K picture
HEAD = dict(fleece=(1908, 888, 1092), gym=(1920, 888, 870), jacket=(1860, 828, 762), lens=(2052, 480, 1410), street=(2550, 990, 1512), think=(1890, 660, 1380), up=(1680, 840, 1572),
            reveal=(1752, 840, 610), portrait_side=(1680, 782, 1032), portrait_cafe=(1752, 1008, 792))
GR = dict(gain=.95, gamma=1.2, contrast=.35)
GREEN, RUST, AMB, DARK = T.rgb(12, 60, 45), T.rgb(112, 38, 22), T.rgb(122, 68, 26), T.rgb(9, 36, 28)


@lru_cache(6)
def take(who, k):
    L = find('josh', f'{who}/0*.png') or find('josh', f't_{who}/0*.png')
    return cv2.imread(L[min(k, len(L) - 1)], -1)[:-30]


def portrait(S, d, who, k, ex, ey, hh, ground, at):
    """ex ey: where his eyes are, hh: crown to chin, all in frame heights"""
    x, y, q = HEAD[who]
    i = take(who, k)
    H, W = i.shape[:2]
    z = hh / q                                              # frame heights per px
    p, _ = T.put(T.flat(S, ground, .8, 1.25, at), np.dstack([T.grade(i[..., :3], 'real', **GR), i[..., 3].astype(f3) / 255]).astype(f3), ex + (W / 2 - x) * z, ey + (H / 2 - y) * z, H * z)
    return T.film(p, d, 'real', grain_=.75)


def black(S):
    g = np.empty(S + (3,), f3)
    g[:] = T.INK
    return g


def mx(*m):
    m = [x for x in m if x is not None]
    return np.maximum.reduce(m)


def typ(S, l, **k):
    return T.set_type(S, l, **{**dict(x=.5, y=.5, align='c'), **k})


# ---------------------------------------------------------------- A  what everybody says
def everyone(S, d):
    k = d
    g = row('everyone', k, S, d)
    w = typ(S, 'Everyone', fill=.90)
    if k < 5:                                               # falls back from far beyond the frame
        m = T.hit(S, w, k, 'huge')
    else:                                                   # and then it is everyone: rows that pass each other
        j, h = k - 5, S[0]
        m = T.letters(S, w, 1.)
        for i, s in ((-1, 1), (1, -1)):
            for n in (-1, 0):
                x = s * (.42 - .16 * min(j, 1) - .045 * j) + s * n * 1.68
                q = T.letters(S, w, 1., (x, i * .305))
                m = mx(m, T.streak(q, .16) if j == 0 else q)
    return T.ink(g, m, 'light', d)


def tells(S, d):
    k = d - 10
    if k < 5:                                               # the two words stand crossed and change places
        g = row('tells', k, S, d)
        w = typ(S, ['tells', 'you'], cap=.33, x=.075, align='l')
        a, b = w[0], w[1]
        u = (0., .5, 1.)[min(k, 2)]
        dy = (b.y - a.y) / S[0]
        p = T.letters(S, [a], 1., ((1 - u) * .52, (1 - u) * dy))
        q = T.letters(S, [b], 1., ((1 - u) * .52, (u - 1) * dy))
        m = mx(p, q)
        return T.ink(g, T.streak(m, .16, True) if k == 1 else m, 'light', d)
    # "you", larger than the picture, on light green
    g = T.film(T.flat(S, T.FRESH * .78, .30, 1.15), d, 'flat')
    w = typ(S, 'you', cap=.92, y=.36)
    z = 1 + .05 * (k - 5)
    return T.ink(g, T.hit(S, w, 0, 'right', .28) if k == 5 else T.letters(S, w, z, pivot=(S[1] / 2, S[0] / 2)), 'dark', d)


def start(S, d):
    k = d - 20
    f = min(2 * k + 2, 22)                                  # the door is already moving on the hit
    g = sheet('door', f)
    g = g * (1 + .8 * V.man(f) * T.smooth(T.luma(g), .13, .28)[..., None])
    z = 1.03 + .004 * k + (.16 * T.slam(k - 5)[0] if k >= 5 else 0)
    g = T.film(T.grade(T.cover(g, S, z, focus=(.5, .5)), 'archive', contrast=.5, gain=1.1, gamma=1.08, keep=.04), d)
    w = typ(S, 'to start', fill=.92, y=.68)
    m = T.hit(S, w[:1], k, 'left')
    if k >= 5:
        m = mx(m, T.hit(S, w[1:], k - 5, 'below', 1.2))
    return T.ink(g, m, 'auto', d, wide=.012)


def business(S, d):
    k = d - 30
    p = tone(raw('business', k, S), .16)
    w = typ(S, 'a business.', fill=.95)
    pv = (S[1] / 2, S[0] / 2)
    if k < 5:                                               # cut in two by the pictures; the halves run apart
        gap = (.10, .40, .44, .48, .52)[k]
        m = T.sliced(T.letters(S, w, 1.35, pivot=pv), .5, gap, (.30, .10, .05, .02, 0)[k])
        b = np.zeros(S, f3)
        a = int(gap * S[0] / 2)
        b[S[0] // 2 - a:S[0] // 2 + a] = 1
        g = T.film(T.grade(T.over(black(S), p, b), 'archive'), d)
        return T.ink(g, m * (1 - b), 'light', d)
    j = k - 5                                               # closes to one word, last two drawings in heat
    g = T.film(T.grade(p, 'heat' if j >= 3 else 'archive'), d, 'heat' if j >= 3 else 'archive')
    m = T.sliced(T.letters(S, w, 1.04 + .015 * j, pivot=pv), .5, (.10, 0)[min(j, 1)], (-.10, 0)[min(j, 1)])
    return T.ink(g, m, 'light', d)


# ---------------------------------------------------------------- B  from nothing
def zero_word(S):
    return typ(S, '0', cap=1.02, y=.5)


def hall(S, k):
    """stand-in for the set: a dark hall, a 0 of light, a small man before it"""
    h, w = S
    x, y = T.grid(h, w)
    g = T.flat(S, T.rgb(30, 74, 58), .9, 1.1, (0, .25))
    m = T.letters(S, typ(S, '0', cap=.66, y=.44), 1 + .02 * k)
    g = T.over(g, T.rgb(214, 226, 208), m)
    g = g * (1 - .75 * T.smooth(y, .62, .66))[..., None] + T.streak(T.letters(S, typ(S, '0', cap=.66, y=1.24), 1 + .02 * k), .10, True)[..., None] * T.rgb(120, 150, 130) * .5
    i = sheet('door', 12)
    a = cv2.imread(OLD + '/sets/door/mask/00012.png')[..., 1]
    x0, y0, ww, hh = cv2.boundingRect(np.uint8(a > 128))
    man = np.dstack([i[y0:y0 + hh, x0:x0 + ww], a[y0:y0 + hh, x0:x0 + ww].astype(f3) / 255])
    return T.put(g, man, .889, .80, .34)[0]


def frm(S, d):
    k = d - 40
    w = typ(S, 'From', cap=.075)
    if k < 3:
        return T.ink(black(S), T.letters(S, w, T.push(k, .05)), 'light', d)
    return T.film(T.grade(black(S), 'archive'), d)


def zero(S, d):
    k = d - 45
    pv = (S[1] / 2, S[0] / 2)
    if k < 3:                                               # giant on the hit, pushed 30 % further; then only the ring, archive running inside it
        g = T.cover(sheet('zero', (14, 16, 18)[k]), S, (1.12, 1.30, 1.52)[k], focus=(.5, .54)) if find('sets', 'zero/0*.png') else hall(S, k)
        return T.film(T.grade(g, 'green', contrast=.35, gain=.92), d, 'green')
    z, w = (1.25, 4.2)[k - 3], typ(S, '0', cap=.80)
    m = T.letters(S, w, z, pivot=pv)
    o = T.holes(T.letters(S, w, 1., pivot=pv))              # its middle, enlarged with it: we fly through to the next picture
    o = cv2.warpAffine(o, f3([[z, 0, pv[0] * (1 - z)], [0, z, pv[1] * (1 - z)]]), S[::-1])
    if k == 4:
        m, o = T.zoom_blur(m, 1 / 1.35, pv), T.zoom_blur(o, 1 / 1.2, pv)
    inside = T.film(T.grade(tone(raw('zero', k, S), .26), 'green'), d, 'green')
    behind = row('customers', 0, S, d, push=0.) if k == 3 else T.cover(row('customers', 0, S, d), S, 1.12)
    return np.clip(T.over(T.over(black(S), behind, o), inside, m), 0, 1)


def no(S, d):
    k = d - 50
    A = 0 if k < 7 else 1 if k < 15 else 2
    j = k - (0, 7, 15)[A]
    g = row(('customers', 'team', 'money')[A], j, S, d, 'amber' if A == 2 else 'archive', push=.03)
    wd = ('customers.', 'team.', 'money.')[A]
    if A == 0:                                              # "No" stands; the lines come from three sides
        w = typ(S, ['No', wd], fill=.90, x=.05, align='l', y=.52)
        m = mx(T.hit(S, w[:1], j, 'above'), T.hit(S, w[1:], j - 1, 'right', 1.2))
    elif A == 1:
        w = typ(S, ['No', wd], cap=.36, x=.955, align='r', y=.60, lead=1.16)
        m = mx(T.hit(S, w[:1], j, 'below'), T.hit(S, w[1:], j - 1, 'left', 1.2))
    else:                                                   # cut by the frame
        w = typ(S, ['No', wd], cap=.50, x=-.03, align='l', y=.5, lead=1.12)
        m = T.hit(S, w, j, 'small')
    return T.ink(g, m, 'light', d)


def nono(S, d):
    k = d - 70                                              # four strokes into the silence
    z = (1., 1., 1.7, 3.0, 5.6)[k]
    w = typ(S, 'No', cap=.46)
    m = T.letters(S, w, z * T.push(k, .1), pivot=(S[1] * (.5 - .055 * (z > 2) - .05 * (z > 5)), S[0] * .5))
    if k == 0:
        m = T.hit(S, w, 0, 'above')
    return T.ink(black(S), m, 'light', d)


# ---------------------------------------------------------------- C D  the turn
def silence(S, d):
    k = d - 75
    return T.ink(black(S), T.letters(S, typ(S, 'Or', cap=.055), T.push(k, .05)), 'light', d) if 1 <= k < 4 else black(S)


def buy(S, d):
    k = d - 80
    w = typ(S, ['Buy', 'one.'], cap=.445, lead=1.10, y=.475)
    g = T.film(T.flat(S, T.rgb(6, 26, 19), .9, 1.6), d, 'green')
    if k < 7:
        return T.ink(g, T.hit(S, w, k, 'huge'), 'light', d)
    if k == 7:                                              # on the low stroke only a piece of it, cut by the frame, then black
        return T.ink(g, T.letters(S, w, 2.7, pivot=(S[1] * .52, S[0] * .86)), 'light', d)
    return black(S)


def board(S, d):
    k = d - 90
    p = T.cover(sheet('table', 48 + 2 * k if k < 3 else 60 + 2 * (k - 3)), S, (1., 1.12, 1.24)[k] if k < 3 else 1.75 + .03 * (k - 3), focus=(.5, .47 if k < 3 else .43))
    return T.film(T.grade(p, 'real', gain=1.10, gamma=.80 if k < 3 else .98, contrast=.10, tint=0., sat=1.25), d, 'amber', thr=.76, vig=.30)


def already(S, d):
    k = d - 95
    if k < 5 and find('sets', 'shops/0*.png'):              # a shutter goes up, light, and it is one of a whole street
        g = T.film(T.grade(T.cover(sheet('shops', (0, 4, 8, 11, 15)[k]), S, 1.), 'real', gain=.95, tint=.4, sat=1.1), d, 'amber', thr=.76)
    else:
        g = row('open' if k < 5 else 'running', k % 5, S, d, push=.07)
    w = typ(S, ['Already', 'open.'], cap=.30, x=.06, align='l', y=.5)
    v = typ(S, ['Already', 'running.'], cap=.30, x=.06, align='l', y=.5)
    a = T.hit(S, w[:1], k, 'left')
    if k < 5:                                               # one line above the street
        o = typ(S, 'Already open.', fill=.88, y=.19)
        return T.ink(g, mx(T.hit(S, o[:1], k, 'left', .8), T.hit(S, o[1:], k - 1, 'above', .6)), 'light', d)
    j = k - 5                                               # letter by letter on the tom strokes
    n = (3, 5, 6, 7, 8)[j]
    b = v[1]
    q = T.set_type(S, 'running.'[:n], cap=.30, x=.06, align='l', y=.5)
    for a_ in q:
        a_.y = b.y
    m = mx(a, T.letters(S, q))
    return T.ink(calm(g, m), m, 'light', d)


# ---------------------------------------------------------------- E  the engine: one layout, four verbs, always larger
VERBS = (('Find', 'find', 'below', .62), ('Fund', 'fund', 'above', .74), ('Sign', 'sign', 'small', .86))


def engine(S, d):
    k = d - 105
    i, j = divmod(k, 10)
    v, r, how, fill = VERBS[min(i, 2)]
    if d >= 135:                                            # the word itself, larger than the picture; back: the street; the shops light up; one step nearer
        j = d - 135
        z = (1.9, 1.47, 1.48, 1.49, 1.50)[j] if j < 5 else 1. + .01 * (j - 5) if j < 10 else 1.40 + .012 * (j - 10)
        p = T.cover(sheet('own', (8, 8, 8, 9, 9, 8, 10, 12, 14, 16, 18, 20, 22, 22, 22)[j]), S, z, focus=(.5, .66))
        p = T.zoom_blur(p, 1 / 1.3) if j == 0 else p
        return T.film(T.grade(p, 'real', gain=1.05, gamma=.86, contrast=.1, tint=0., sat=1.15), d, 'amber', thr=.76, vig=.3)
    heat = i == 2 and j == 9
    g = row(r, j, S, d, 'heat' if heat else 'archive', push=.08)
    w = T.set_type(S, v + ' it.', fill=fill, x=.05 if i < 3 else -.01, y=.5, align='l')
    pv = (S[1] * .05, S[0] * .5)
    if j == 5:                                              # second beat: one step larger, dead stop
        m = T.zoom_blur(T.letters(S, w, 1.05, pivot=pv), 1 / 1.12, pv)
    else:
        a = T.hit(S, w[:1], j, how, .9)
        b = T.hit(S, w[1:], j - 1, 'right' if i % 2 == 0 else 'below', .6)
        m = mx(a, b) if j < 5 else T.letters(S, w, 1.07 + .004 * (j - 5), pivot=pv)
    return T.ink(calm(g, m), m, 'light', d)


# ---------------------------------------------------------------- F  who
# drawing it starts, who, his picture, eyes x y, crown to chin, ground, light from
FACES = [(160, 'jacket', 0, .70, .36, .52, RUST, (.75, -.2)), (163, 'portrait_cafe', 3, 1.12, .40, .66, GREEN, (-.7, -.1)), (165, 'portrait_side', 3, .98, .38, .78, AMB, (-.8, -.1)),
         (167, 'think', 0, .72, .40, .90, DARK, (.8, -.2)), (169, 'street', 0, 1.15, .42, .98, RUST, (-.9, -.2)), (170, 'lens', 0, .80, .33, 1.05, GREEN, (.7, 0)),
         (171, 'portrait_cafe', 6, 1.05, .42, 1.25, AMB, (-.8, -.2)), (172, 'reveal', 5, .72, .42, 1.35, DARK, (.8, 0)), (173, 'portrait_side', 5, 1.02, .42, 1.65, RUST, (-.8, 0)), (174, 'up', 0, .85, .45, 1.8, GREEN, (.8, 0))]


def reveal(S, d):
    k = d - 150
    if k < 5:                                               # tiles in three drawings, the negative is there on the kick
        p, m = V.wall_scene(S, min(k, 7))
        p = T.film(T.grade(p, 'negative', mask=m), d, 'negative', grain_=.8)
        return T.tiles_open(black(S), p, k, starts=(0, 0, 0, 1, 1, 1, 2, 2, 2)) if k < 3 else T.cover(p, S, 1.0 if k == 3 else 1.24, focus=(.68, .38))
    if k < 7:
        p, m = V.wall_scene(S, 3)
        return T.film(T.cover(T.grade(p, 'heat', mask=m, contrast=.3), S, 1.5 + .04 * (k - 5), focus=(.68, .38)), d, 'heat', grain_=.8)
    if k < 10:
        g = T.flat(S, T.rgb(28, 104, 76), .72, 1.2, (-.55, -.1))
        _, m = V.person(g, 'reveal', *V.STAND, 1, 1 + k - 7)
        return V.face(S, d, 'reveal', *V.STAND, g * (1 - .62 * T.wall_shadow(S, m, .27))[..., None], 1, 1 + k - 7)
    if d < 175:
        s, who, n, ex, ey, hh, col, at = [f for f in FACES if f[0] <= d][-1]
        return portrait(S, d, who, n + d - s, ex, ey, hh * (1 + .035 * (d - s)), col, at)
    if d < 178:
        p = T.cover(cv2.imread(find('josh', 'eye/0*.png')[d - 175]), S, (1.7, 1.8, 2.5)[d - 175], focus=(.30, .55))
        return T.film(T.grade(p, 'real', gain=1.04, gamma=1.16, contrast=.3), d, 'real', grain_=.8, vig=.28)
    return black(S)


# ---------------------------------------------------------------- G  the name
def name(S, d):
    k = d - 180
    u = T.slam(k - 10, (.7, 1.))[0]
    z = 1 + .035 * u + .0014 * k
    g = T.flat(S, T.DEEP * 1.12, .42, 1.3, (.35, 0))
    p, m = V.person(g, 'reveal', 1.30, .03, 1.62, z, 1 + abs((k + 10) % 16 - 8), GR)
    p = T.film(p, d, 'flat', grain_=.75 if k < 15 else .6, move=.5 if k < 15 else .2)
    w = T.set_type(S, ['Josh', 'Li'], cap=.325, x=.052, y=.5, lead=1.2)
    pv = (S[1] * .30, S[0] * .45)
    if k < 2:                                               # bigger than the picture, back to its place in three drawings
        y = (3.6, 1.25)[k]
        t = T.zoom_blur(T.letters(S, w, y, pivot=pv), (1.35, 1.12)[k], pv)
        return T.ink(p, t * (1 - m * (k > 0)), 'light', d)
    return T.ink(p, T.letters(S, w, z, pivot=(S[1] * .5, S[0] * .5)) * (1 - m), 'light', d)


BEATS = ((10, everyone), (20, tells), (30, start), (40, business), (45, frm), (50, zero), (70, no), (75, nono), (80, silence), (90, buy), (95, board), (105, already),
         (150, engine), (180, reveal), (N, name))


def draw(S, d):
    return next(f for e, f in BEATS if d < e)(S, d)


def sheet_of(P, c):
    P = [cv2.copyMakeBorder(p, 0, 6, 0, 6, cv2.BORDER_CONSTANT, value=(40, 40, 40)) for p in P]
    P += [P[0] * 0] * (-len(P) % c)
    return np.vstack([np.hstack(P[i:i + c]) for i in range(0, len(P), c)])


def main(a):
    if a[0] == 'still':
        for d in map(int, a[1:]):
            t = time.time()
            cv2.imwrite(f'{LF}/stills/d{d:03d}.png', T.out8(draw((1080, 1920), d)))
            print(d, f'{time.time() - t:.2f} s', flush=True)
    elif a[0] in ('all', 'check'):
        lo, hi = (int(a[1]), int(a[2])) if len(a) > 2 else (0, N)
        s, P = T.Strobe(), []
        for d in range(lo, hi):
            p = T.out8(draw((270, 480), d))
            s.add(p)
            cv2.putText(p, str(d), (6, 18), 0, .5, (60, 160, 255), 1, cv2.LINE_AA)
            P.append(p)
        if a[0] == 'all':
            cv2.imwrite(f'{LF}/stills/all_{lo}.jpg', sheet_of(P, 8), [1, 88])
        r = s.report()
        r['at'] = [(i + lo, x) for i, x in r['at']]
        print(r)
    elif a[0] == 'film':
        h = int(a[2]) if len(a) > 2 else 1080
        S, t, s, P = (h, h * 16 // 9), time.time(), T.Strobe(), []
        rate = ('-b:v', '64M', '-maxrate', '90M', '-bufsize', '90M') if h > 1200 else ('-b:v', '22M', '-maxrate', '34M', '-bufsize', '34M')
        q = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{S[1]}x{S[0]}', '-r', '24', '-i', '-']
                             + (['-i', a[3], '-c:a', 'aac', '-b:a', '256k', '-ar', '48000'] if len(a) > 3 else [])
                             + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', *rate, '-threads', os.environ.get('OMP_NUM_THREADS', '2'),
                                '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-t', f'{N / 12:.4f}', a[1]], stdin=subprocess.PIPE)
        for d in range(N):
            p = T.out8(draw(S, d))
            s.add(p)
            P.append(cv2.resize(p, (480, 270), interpolation=cv2.INTER_AREA))
            for _ in range(T.TWO):
                q.stdin.write(p.tobytes())
        q.stdin.close()
        cv2.imwrite(f'{LF}/stills/sheet_{h}.jpg', sheet_of(P, 10), [1, 90])
        print('ffmpeg', q.wait(), f'{(time.time() - t) / N:.2f} s a drawing', s.report())


if __name__ == '__main__':
    main(sys.argv[1:])
