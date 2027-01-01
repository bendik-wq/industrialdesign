"""r_yt_intro4: "Old money". 30 s, 720 frames, 24 fps, 16:9. Two worlds that answer each other: OLD film and the cold NEW one of version 3.
    . env.sh yt_intro4;  python3 r_yt_intro4.py still F .. | board | look | check | film OUT.mp4 [H] [WAV] | take [names] | missing
Everything of version 3 (him, lion, chair, chain, hands, stairs, eclipse) comes from r_yt_intro3.py, which stays as it is. Plan: yt_intro4.md
"""
import glob
import json
import os
import subprocess
import sys
import time
from functools import lru_cache
import cv2
import numpy as np
from PIL import ImageFont
import r_yt_intro3 as V
T = V.T

LF = os.environ['LF'].rstrip('/')
R = os.path.dirname(LF)
V.LF = R + '/yt_intro3'                                     # his cut frames and the stairs of version 3; frames that only this film needs lie in its own folder
_filmed = V.filmed
V.filmed = lru_cache(3)(lambda n, f: _filmed(n, f) if n != 'sit4' else (cv2.imread(f'{LF}/josh/{n}/{f:05d}.jpg'), json.load(open(f'{LF}/josh/{n}/origin.json'))))
N = 720
f3 = np.float32
OLD = LF + '/reel/'                                        # a copy of old/: the scout may be writing there while we render
AR, OA, AU = V.AR, V.OA, V.AU
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- letters: Bodoni Moda, low optical size (the thin lines hold), a little heavier than regular
SERIF = (640, 8)
INTER = T._font, T.CAP, T.SPACE, dict(T.PAIR)


@lru_cache(64)
def _serif(px):
    f = ImageFont.truetype(os.path.join(HERE, '..', 'fonts', 'BodoniModa.ttf'), px)
    f.set_variation_by_axes(list(SERIF))
    return f


def face(serif=True):
    """switch the letters of trailer_look: Bodoni Moda or InterDisplay"""
    T._font, T.CAP, T.SPACE, T.PAIR = (_serif, .751, 0., {}) if serif else INTER
    T._mask.cache_clear()
    words.cache_clear()


TR = .012                                                   # slightly open
LOW = dict(x=.5, y=.885, align='c')
# first frame, last, line, height of the capitals, place. None: the deal block
TYPE = [(50, 99, 'You were told to start a business.', .052, LOW), (104, 119, 'From zero.', .052, LOW), (124, 149, 'With your own savings.', .052, LOW), (156, 179, 'Old money knew another way.', .052, LOW),
        (230, 239, '1872.', .19, dict(x=.5, y=.5, align='c')), (250, 289, 'Rockefeller buys out his rivals.', .052, LOW),
        (292, 309, 'There are two types of people.', .052, LOW), (312, 329, 'The ones who start.', .052, LOW), (332, 349, 'The ones who own.', .052, LOW), (356, 379, ('You already know', 'which one you are.'), .052, dict(x=.10, y=.50, align='l', lead=1.9)),
        (382, 399, 'Find it.', .052, LOW), (401, 415, 'Fund it.', .052, LOW), (416, 429, 'Sign it.', .052, LOW), (446, 459, 'Own it.', .052, LOW), (461, 469, 'He did it.', .060, dict(x=.5, y=.5, align='c')), (471, 479, 'Twice.', .060, dict(x=.5, y=.5, align='c')),
        (488, 519, 'DEAL one', 0, None), (528, 559, 'DEAL two', 0, None), (668, 717, 'Josh Li', .110, dict(x=.5, y=.895, align='c'))]


def block(S, which):
    a = T.set_type(S, f'Deal {which}.', cap=.044, x=.915, y=.540, align='r', tr=TR)
    b = T.set_type(S, '100%', cap=.145, x=.918, y=.685, align='r', tr=0.)
    c = T.set_type(S, 'seller financed.', cap=.044, x=.915, y=.828, align='r', tr=TR)
    return np.maximum.reduce([T.letters(S, w) for w in (a, b, c)])


@lru_cache(4)
def words(S, i):
    a, b, l, cap, at = TYPE[i]
    return block(S, l.split()[1]) if at is None else T.letters(S, T.set_type(S, l, cap=cap, tr=TR if cap < .1 else 0., **at))


# ---------------------------------------------------------------- OLD: 16 mm film that lay in a drawer. For archive pictures only, never for him
SEPIA = np.array([T.rgb(*c) for c in ((12, 10, 8), (36, 31, 26), (90, 80, 68), (150, 138, 120), (201, 190, 168), (228, 219, 198))], f3)      # brown-black .. faded ivory; no gold, no orange
STOPS = np.float32([0, .12, .35, .60, .84, 1.])
_SL = np.stack([np.interp(np.linspace(0, 1, 1024), STOPS, SEPIA[:, c]) for c in range(3)], 1).astype(f3)


def dust(S, n):
    """specks and a hair now and then; mostly dark (dirt on the print), some light (dirt on the negative). -> dark mask, light mask"""
    h, w = S
    r = np.random.default_rng(51000 + n)
    M = [np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8)]
    for _ in range(r.poisson(2.2)):
        x, y, s = r.integers(w), r.integers(h), r.uniform(.8, 2.6) * h / 1080
        cv2.ellipse(M[r.random() < .35], ((float(x), float(y)), (2 * s, 2 * s * r.uniform(.5, 1.)), float(r.uniform(0, 180))), int(r.uniform(110, 220)), -1, cv2.LINE_AA)
    if r.random() < .035:                                   # a hair, one picture in thirty
        p = np.cumsum(np.vstack([[r.uniform(.1, .9) * w, r.uniform(.1, .9) * h], r.normal(0, 7 * h / 1080, (14, 2)) + r.normal(0, 7 * h / 1080, 2)]), 0)
        cv2.polylines(M[0], [np.int32(p * 8)], False, 120, max(1, round(1.3 * h / 1080)), cv2.LINE_AA, 3)
    return [cv2.GaussianBlur(m, (0, 0), .8 * h / 1080).astype(f3)[..., None] / 255 for m in M]


def scratch(S, n, cut):
    """one fine upright scratch that runs for a part of some shots. cut: number that belongs to the shot"""
    r = np.random.default_rng(900 + cut)
    if r.random() > .30:
        return 0.
    h, w = S
    a, length, x = r.integers(0, 14), r.integers(12, 26), r.uniform(.12, .88)
    k = n - cut
    if not a <= k < a + length:
        return 0.
    y = np.arange(h, dtype=f3) / h
    c = x * w + (1.6 * np.sin(k * .7 + 3 * y) + .5 * k) * h / 1080
    d = np.abs(np.arange(w, dtype=f3)[None] - c[:, None]) * 1080 / h
    return (np.exp(-(d / .75) ** 2) * (.12 + .10 * np.sin(9 * y + k * 1.3) ** 2)[:, None])[..., None].astype(f3)


def old(p, n, cut=0, mean=.27, contrast=.12, shade=.72, lev=None):
    """whole picture -> OLD. p: picture 0..1, n: frame of the film (grain, weave), cut: first frame of the shot (scratch), shade: how dark the foot of the picture is"""
    S = p.shape[:2]
    h, w = S
    s = h / 1080
    r = np.random.default_rng(300 + n)
    g = T.luma(p)
    if lev:                                                 # a flat copy: black and white where they belong
        g = np.clip((g - lev[0]) / (lev[1] - lev[0]), 0, 1)
    g = np.repeat(g[..., None], 3, 2)
    g = T.luma(V.tone(g, mean))
    g = cv2.GaussianBlur(g, (0, 0), 1.25 * s)               # the lens of the time
    g = g + contrast * (g - .35) * (1 - np.abs(2 * g - 1))
    q = cv2.resize(np.clip(g - .55, 0, 1), (w // 4, h // 4), interpolation=cv2.INTER_AREA)          # halation: the light runs
    g = g + cv2.resize(.55 * cv2.GaussianBlur(q, (0, 0), 2.6 * s) + .50 * cv2.GaussianBlur(q, (0, 0), 11 * s), (w, h), interpolation=cv2.INTER_CUBIC)
    x, y = T.grid(h, w)
    u = np.clip(np.abs(x) * h / w, 0, 1) ** 4 + np.clip(np.abs(y), 0, 1) ** 4                      # darker to the edges of the gate, not an oval
    g = g * (1 - .30 * np.clip(u, 0, 1)) * (1 + .012 * np.sin(n * 1.9) + r.normal(0, .006))           # the crank was not even: under 2 %
    g = g * (1 - shade * T.smooth((y + 1) / 2, .64, .90))     # the lower part lies in the dark: the line stands there
    G = T._grain(h, w)
    a, b = G[int(r.integers(len(G)))], G[int(r.integers(len(G)))]
    i, j = r.integers(0, 64, 2)
    k = .034 * (.35 + 1.9 * np.sqrt(np.clip(g, 0, 1)) * (1 - .75 * np.clip(g, 0, 1)))
    fine, rough = a[i:i + h, j:j + w], cv2.resize(b[:h // 2 + 1, :w // 2 + 1], (w, h), interpolation=cv2.INTER_LINEAR)
    g = g + k * (.75 * fine + .65 * rough)
    d = np.clip(.45 * np.sin([n * .83, n * 1.13 + 1]) + r.normal(0, .28, 2), -1, 1) * s                # gate weave, at most one pixel
    g = cv2.warpAffine(g, f3([[1.004, 0, d[0] - .002 * w], [0, 1.004, d[1] - .002 * h]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
    c = _SL[np.clip(g * 1023, 0, 1023).astype(np.int32)]
    dark, light = dust(S, n)
    c = c * (1 - .55 * dark)
    return np.clip(c + (SEPIA[-1] - c) * np.clip(light * .6 + scratch(S, n, cut), 0, 1), 0, 1)


GONE = []


def reel(slot, f=0, z=1., fo=(.5, .5), mean=.24, step=1., rise=.03, lev=None, **more):
    """OLD shot from the scout's film `slot`. f: first picture, step: pictures a film frame, z, fo: crop"""
    return lambda S, k, n, F: (old(T.cover(V.clip(OLD + slot + '.mp4', int(f + step * k)), S, z * (1 + rise * k / max(1, n)), focus=fo), F, F - k, mean, lev=lev, **more), None)


@lru_cache(4)
def photo(slot, sky):
    """an old photograph with a white ground: the ground goes down, the people or the house stay. One picture, its own mask"""
    p = V.clip(OLD + slot + '.mp4', 36)
    h, w = p.shape[:2]
    a = cv2.resize(T.out8(p), (960, 540), interpolation=cv2.INTER_AREA)
    if slot == 'tophat':                                    # two men in front of a light street, outlined by hand
        m = np.zeros((540, 960), np.uint8)
        cv2.fillPoly(m, [np.int32(TWO) * 8], 255, cv2.LINE_AA, 3)
        ground = 1 - m.astype(f3) / 255
    else:                                                   # sky: what is light and hangs together with the upper edge; one pixel over the border, or the house gets a bright rim
        g = (cv2.cvtColor(a, cv2.COLOR_BGR2GRAY) > 255 * sky[1]).astype(np.uint8)
        g[int(sky[2] * 540):] = 0
        _, lab = cv2.connectedComponents(g)
        g = np.isin(lab, [q for q in np.unique(lab[0]) if q and g[0][lab[0] == q].any()]).astype(np.uint8)
        g = np.maximum(g, ((cv2.cvtColor(a, cv2.COLOR_BGR2GRAY) > 255 * .70) & (np.arange(540)[:, None] < .30 * 540)).astype(np.uint8))          # bits of sky between the branches
        ground = cv2.dilate(g, np.ones((3, 3), np.uint8)).astype(f3)
    M = cv2.resize(cv2.GaussianBlur(ground.astype(f3), (0, 0), 1.3), (w, h), interpolation=cv2.INTER_CUBIC)
    return p * (1 - (1 - sky[0]) * np.clip(M, 0, 1))[..., None]


def still(slot, sky, z=1., fo=(.5, .5), mean=.2, rise=.05, **more):
    return lambda S, k, n, F: (old(T.cover(photo(slot, sky), S, z * (1 + rise * k / max(1, n)), focus=fo), F, F - k, mean, **more), None)


# the two men in `tophat`, picture 36, in 960 x 540
TWO = [(28, 540), (40, 470), (56, 400), (60, 350), (80, 300), (100, 283), (165, 270), (172, 250), (170, 225), (180, 205), (193, 200), (192, 185), (203, 176), (204, 165), (185, 160), (169, 148), (178, 142), (210, 152), (208, 125), (203, 75), (190, 50),
       (205, 44), (270, 42), (324, 46), (320, 90), (318, 125), (322, 148), (350, 141), (353, 148), (326, 165), (322, 176), (329, 195), (322, 220), (315, 240), (308, 256), (330, 282), (375, 303), (405, 310), (432, 318), (430, 300), (445, 283), (452, 275),
       (465, 279), (480, 279), (491, 295), (494, 312), (502, 298), (492, 265), (490, 235), (488, 208), (464, 203), (461, 190), (475, 178), (490, 188), (488, 150), (482, 110), (473, 84), (500, 79), (609, 70), (612, 120), (616, 165), (640, 167), (644, 174), (621, 186),
       (622, 205), (625, 222), (616, 240), (608, 266), (630, 290), (655, 318), (720, 335), (745, 350), (790, 375), (806, 408), (812, 540)]


def new(fn):
    """a shot of version 3 in its new place"""
    return lambda S, k, n, F: fn(S, k, n)


def him(name):
    return new(lambda S, k, n: V.him(S, k, name, n))


# ---------------------------------------------------------------- pairs: the same shape at the same place, in the same size
def onto(p, S, c, r, C, RR, turn=0., free=False):
    """point c (parts of the picture) with the size r (parts of its height) -> C, RR (parts of the film). Never less than the whole frame, unless free: then it lies on black"""
    h, w = p.shape[:2]
    z = RR * S[0] / (r * h) if free else max(RR * S[0] / (r * h), C[0] * S[1] / (c[0] * w), (1 - C[0]) * S[1] / ((1 - c[0]) * w), C[1] * S[0] / (c[1] * h), (1 - C[1]) * S[0] / ((1 - c[1]) * h))
    M = cv2.getRotationMatrix2D((c[0] * w, c[1] * h), turn, z)
    M[:, 2] += (C[0] * S[1] - c[0] * w, C[1] * S[0] - c[1] * h)
    if z < .9:
        p = cv2.GaussianBlur(p, (0, 0), .42 * (1 / z - .6))
    return np.clip(cv2.warpAffine(p, M, S[::-1], flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT if free else cv2.BORDER_REFLECT_101), 0, 1)


# film frames, world, picture, first, step, (middle of the shape, its size) in the picture, the same on the film, brightness
EYE, TOWER, WHEEL, ARCH, LINE = ((.5, .47), .30), ((.5, .46), .52), ((.48, .44), .74), ((.5, .50), .5), ((.5, .5), .5)
# a source 'slot' is the scout's clip; until it is there the line after it stands in
CHAIN = [(5, 'NEW', AU + 'horse_eye.mp4', 12, 2, ((.525, .450), .125), ((.52, .44), .52), .11), (5, 'OLD', 'ticker', 20, 1, ((.5, .47), .385), ((.545, .45), .50), .15),
         (5, 'OLD', OLD + 'derrick_one.mp4', 20, 1, ((.43, .30), .36), TOWER, .22), (5, 'NEW', AU + 'tower_night.mp4', 30, 2, ((.381, .25), .205), TOWER, .08),                          # find it
         (4, 'NEW', AR + 'e1_handwheel.mp4', 0, 1, ((.45, .40), .74), WHEEL, .12), (4, 'OLD', 'locowheel', 10, 1, ((.49, .47), .665), WHEEL, .21),
         (4, 'NEW', AU + 'sun_arch.mp4', 96, 6, ((.60, .38), .42), ARCH, .12), (4, 'OLD', OLD + 'pour.mp4', 30, 1, ((.56, .50), .62), ARCH, .24),                                       # fund it, on the stroke at 400
         (6, 'NEW', 'PEN', 840, 1, ((.42, .66), .36), LINE, .13), (8, 'OLD', 'share', 20, 1, ((.692, .075), .5), ((.5, .35), .86), .26)]                                      # sign it
STAND = dict(ticker=(AR + 'e4_eye_lens.mp4', 4, ((.475, .505), .52)), locowheel=(OLD + 'locomotive.mp4', 38, ((.66, .33), .56)), share=(OA + 'buy_1_pen_on_paper.mp4', 6, ((.34, .60), .5)))


def foot(S, k=.60, a=.66, b=.90):
    """the foot of the picture lies in the dark where a line stands"""
    return (1 - k * T.smooth(np.arange(S[0], dtype=f3) / S[0], a, b))[:, None, None]


def chain(S, k, n, F):
    for m, world, src, f, st, (c, r), (C, RR), mean in CHAIN:
        if k < m:
            break
        k -= m
    if src in STAND:
        if os.path.exists(OLD + src + '.mp4'):
            src = OLD + src + '.mp4'
        else:
            GONE.append(src)
            src, f, (c, r) = STAND[src]
    p = T.pic(cv2.imread(f'{R}/pro_impossible/hero4k/finale/{f + st * k:05d}.jpg')[1490:2705]) if src == 'PEN' else V.clip(src, f + st * k)
    p = onto(p, S, c, r, C, RR * (1 + .006 * k), free='share' in src)                # the paper lies on a black table: its first line is the one to read
    if world == 'OLD':
        return old(p, F, F - k, mean, lev=(.22, .70) if 'derrick' in src else None, contrast=.35 if 'derrick' in src or 'share' in src else .12), None
    p = V.tone(p, mean) * (foot(S, 1., .62, .84) if 'tower' in src else foot(S))             # the tower: a hotel sign stands at its foot
    if 'sun_arch' in src:
        return T.grade(p, 'heat', gain=.62, contrast=.35), 'heat'
    return T.grade(np.repeat(T.luma(p)[..., None], 3, 2), 'archive', contrast=.28), 'archive'


def nought(S, k, n):
    """the hall a little further away, so that the man stands above the line"""
    p = V.v2set('zero', 14 + 4 * k // n)
    y = (np.arange(S[0], dtype=f3) / S[0])[:, None, None]
    p = V.place(p, S, .86 * S[1] / p.shape[1] * (1 + .05 * k / n), (.5, .44), (.5, .5)) * V.side(S, .07, .22, .78, .93) * (1 - T.smooth(y, .80, .865)) * T.smooth(y, .012, .07)
    return T.grade(p, 'archive', contrast=.45, gain=.66, gamma=1.15) * V.fall(S, (.5, .40), .24, .66, .94), 'archive'


def tower(S, k, n):
    p = V.tone(T.cover(V.clip(AU + 'tower_night.mp4', 20 + 2 * k), S, 2.55 * (1 + .03 * k / n), focus=(.345, .23)), .085) * foot(S, 1., .66, .86)
    return T.grade(np.repeat(T.luma(p)[..., None], 3, 2), 'archive', contrast=.28), 'archive'


def skyline(S, k, n, F):
    """old power: New York in 1903; its tower stands where the glass tower stands in the next picture"""
    p = onto(V.clip(OLD + 'skyline_old.mp4', 80 + k), S, (.742 + .0006 * (9 - k), .14), .09, (.565, .33), .09 * 2.36 * (1 + .01 * k / n))
    return old(p, F, F - k, .17, contrast=.3, lev=(.12, .80)), None


def chair(S, k, n):
    return V.chair(S, k, n)


def king(S, k, n):
    p, w = V.made('king', 'own')(S, k, n)
    return p * foot(S, .45), w


# ---------------------------------------------------------------- the gallery: old portraits, and the last frame
GAL = LF + '/gallery/'
WALK, INTO = 6, 54                                          # walk: pictures 6-35 on 560-589; empty: pictures 0-53 on 630-683, then the camera stands


@lru_cache(4)
def linear(p):
    """clean linear picture of the 3D people -> picture with the glow of the lens (as in version 3)"""
    import OpenEXR
    import trailer_sets as W
    c = {n: q.pixels for t in OpenEXR.File(p, separate_channels=True).parts for n, q in t.channels.items()}
    a = np.maximum(np.stack([c[x].astype(f3) for x in 'RGB'], -1), 0)
    h, w = a.shape[:2]
    q = cv2.resize(np.clip(a - .45, 0, 8.), (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    b = sum(g * cv2.GaussianBlur(q, (0, 0), r * w / 1920) for r, g in ((2.5, .10), (11, .06), (45, .035))) * f3((1.1, 1., .86))
    return np.ascontiguousarray(W.enc(W.tone(a + cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC)))[..., ::-1].astype(f3))


def still3d(shot, k):
    """finished > proxy > the nearest test picture"""
    for sub in ('', 'proxy/'):
        p = f'{GAL}{shot}/{sub}{k:05d}.exr'
        if os.path.exists(p) and (sub or len(glob.glob(f'{GAL}{shot}/0*.exr')) > 20):
            return linear(p)
    GONE.append('gallery ' + shot)
    L = glob.glob(f'{GAL}{shot}/0*.exr')
    return linear(min(L, key=lambda p: abs(int(os.path.basename(p)[:5]) - k)))


def gallery(S, k, n):
    return T.cover(still3d('walk', WALK + k), S), 'own'


@lru_cache(1)
def corners():
    return {int(k): np.float32(v) for k, v in json.load(open(GAL + 'empty/corners.json'))['p1080'].items()}


SIT = dict(take='tsunami', f=(449, 470), back=True, hold=2, px=(1957, 915), at=(.5, .36), push=0., world='real', g=dict(gain=1.03, gamma=1.86, contrast=.42, sat=.58, tint=.5), fall=((.5, .44), .06, .80, .985, .76), green=.62)
LAST = .76                                                  # filmed pixels -> film at 1080, when the camera stands


def framed(S, k, n):
    """he sits in the last frame. The camera goes straight at the wall, so the canvas is an upright rectangle on every picture: his footage is laid into it
    with the same crop all the way, only its size grows. Whole-picture grade as in version 3; the lamp of the gallery does not touch him"""
    C = corners()
    f = min(k, INTO - 1)
    q, z = C[f], S[0] / 1080
    full = (C[INTO - 1][1, 0] - C[INTO - 1][0, 0]) / 1920
    m = (q[1, 0] - q[0, 0]) / 1920
    u = 1 + .02 * max(0, k - f) / 36                        # the last breath of the push
    s = dict(SIT)
    c, r0, r1, a, kx = SIT['fall']
    s['scale'] = LAST / full * m * u
    at = lambda p: ((q[0, 0] + p[0] * m * 1920) / 1920, (q[0, 1] + p[1] * m * 1080) / 1080)
    s['at'], s['fall'] = at(SIT['at']), (at(c), r0 * m * u, r1 * m * u, a, kx)
    V.JOSH['sit4'] = s
    p, _ = V.him(S, k, 'sit4', n)
    if f >= 40:
        return p, 'real'
    room = T.cover(still3d('empty', f), S)
    room = T.luma(room)[..., None] * f3([.98, 1.03, .94]) * .72 + room * .28                  # the lamp is warm; on the wood it must not look like gold
    M = np.zeros(S, np.uint8)
    over = f3([[-2.5, -2.5], [2.5, -2.5], [2.5, 2.5], [-2.5, 2.5]])                            # his picture runs a little over the edge of the canvas
    cv2.fillConvexPoly(M, np.int32(np.round((q + over) * z * 16)), 255, cv2.LINE_AA, 4)
    M = cv2.GaussianBlur(M, (0, 0), .7 * z).astype(f3)[..., None] / 255
    d = cv2.GaussianBlur(M[..., 0], (0, 0), 9 * z)[..., None]                                  # the lip of the frame throws a narrow shadow on the picture
    return room * (1 - M) + p * M * T.smooth(d, .42, .92), 'own'


SHOTS = [(0, him('bowed')), (40, reel('gate', 2, 1.10, (.5, .50), .23, lev=(.06, .58))), (70, reel('crowd_old', 2, 1.25, (.62, .62), .22, lev=(.05, .60))), (100, new(nought)), (120, new(V.outline)),
         (150, reel('tophat_b', 10, 1.38, (.42, .36), .19, lev=(.10, .46), contrast=.35)), (180, new(V.black)), (190, him('lifts')), (206, new(V.lion)), (216, him('looks')), (230, new(V.black)),
         (240, reel('tanks', 6, 1.12, (.62, .40), .22)), (250, reel('locomotive', 19, 1.06, (.42, .5), .25, lev=(.06, .80))), (270, still('tophat', (.17,), 1.34, (.36, .42), .125)),
         (290, skyline), (300, new(tower)), (310, reel('hands', 4, 1.25, (.60, .45), .20)), (320, reel('steel', 11, 1.05, (.42, .48), .20)),
         (330, still('mansion', (.10, .42, .66), 1.0, (.5, .5), .13, .07)), (350, new(chair)), (380, chain), (430, new(king)), (460, new(V.black)), (480, new(V.shake)), (520, new(V.stairs)),
         (560, new(gallery)), (590, new(V.rome)), (600, new(V.strike)), (604, him('veins')), (610, new(V.iris)), (620, new(V.ring)), (626, new(V.black)), (630, new(framed)), (N, None)]


def draw(S, f):
    i = next(i for i in range(len(SHOTS)) if SHOTS[i + 1][0] > f)
    a, fn = SHOTS[i]
    p, world = fn(S, f - a, SHOTS[i + 1][0] - a, f)
    if world:
        p = T.film(np.ascontiguousarray(p.astype(f3)), f, dict(soft='archive', own='amber').get(world, world), glow=.15 if world in ('soft', 'own') else .75, vig=.10, grain_=.62, soft=.45, lens=0, move=0)
    if f < 10:
        p = p * float(T.smooth(np.array((f - 3) / 6.)))
    if f >= 700:
        u = (f - 699) / 18.
        p = p * V.fall(S, (.5, .40), .30 * (1 - .6 * u), 1.0 - .55 * u, min(1., 1.3 * u)) * float(1 - T.smooth(np.array(u), .35, 1.))
    for j, t in enumerate(TYPE):
        if t[0] <= f <= t[1]:
            m = words(S, j) * (float(1 - T.smooth(np.array((f - 699) / 18.), .25, .95)) if f >= 700 else 1)
            g = T.blur(m, .045 * S[0])
            dim = (np.clip(2.6 * g, 0, 1) * T.smooth(T.blur(T.luma(p), .012 * S[0]), .05, .35))[..., None]
            p = p * (1 - (f3([.82, .78, .90]) if world else .74) * dim)
            p = T.ink(p, m, IVORY if not world and p.mean() > .05 else 'light', f)
    if f >= 698:
        p = p + (np.random.default_rng(f).random(S + (1,), f3) - .5) * (1.6 / 255) * (p > .002)
    return np.clip(p, 0, 1)


IVORY = T.rgb(242, 236, 220)
face(True)


def look():
    """OLD beside NEW; the letters in both faces, at full size and at the size of a phone"""
    S, P = (1080, 1920), []
    for c, f, z, fo in ((AR + 'a1_crowd_stream.mp4', 6, 1.25, (.5, .45)), (AR + 'd9_shop_street.mp4', 8, 1.0, (.5, .5)), (AR + 'd5_chimneys.mp4', 10, 1.0, (.5, .5))):
        q = T.cover(V.clip(c, f), S, z, focus=fo)
        nw = T.grade(V.tone(q, .11), 'archive', contrast=.25)
        nw = T.film(np.ascontiguousarray(nw.astype(f3)), f, 'archive', glow=.75, vig=.10, grain_=.62, soft=.45, lens=0, move=0)
        P.append(np.hstack([cv2.resize(T.out8(x), (960, 540), interpolation=cv2.INTER_AREA) for x in (old(q, 40 + f, 40, .24), nw)]))
    cv2.imwrite(LF + '/look_old.jpg', np.vstack(P), [1, 94])
    def line(a, font=1.0):
        b = np.zeros((54, a.shape[1], 3), np.uint8) + np.uint8([10, 14, 12])
        return cv2.putText(b, line.t, (14, 37), 0, font, (150, 190, 200), 2, cv2.LINE_AA)
    W = 1920
    F = (60, 165, 265, 365, 500)
    full, phone = [], []
    for serif in (True, False):
        face(serif)
        D = {f: T.out8(draw(S, f)) for f in F}
        full.append(np.vstack([D[265][860:1040, 380:1340], D[365][440:660, 120:1080], D[500][500:950, 960:1920]]))
        phone.append(np.hstack([cv2.copyMakeBorder(cv2.resize(D[f], (360, 202), interpolation=cv2.INTER_AREA), 8, 8, 12, 12, 0) for f in F]))
    face(True)
    X = [np.vstack(P)]
    for t, a in (('FULL SIZE, 1:1   left Bodoni Moda, right InterDisplay', np.hstack(full)), ('PHONE, 360 px wide   above Bodoni Moda, below InterDisplay', np.vstack(phone))):
        line.t = t
        X += [line(np.zeros((1, W))), a]
    line.t = 'OLD film   |   NEW (version 3)'
    cv2.imwrite(LF + '/look.jpg', np.vstack([line(np.zeros((1, W)))] + X), [1, 94])


BOARD = [20, 45, 60, 85, 110, 135, 165, 195, 210, 220, 234, 245, 255, 265, 280, 295, 305, 315, 325, 340, 365] + [382, 387, 392, 397, 402, 406, 410, 414, 419, 426] + [450, 465, 475, 500, 540, 575, 595, 601, 607, 615, 622, 650, 690]


def main(a):
    os.makedirs(LF + '/stills', exist_ok=True)
    if a[0] == 'take':
        V.JOSH = dict(sit4=dict(SIT, scale=LAST / 1.35))    # the widest crop that the canvas can ask for
        V.LF = LF
        V.take_all()
    elif a[0] == 'still':
        for f in map(int, a[1:]):
            cv2.imwrite(f'{LF}/stills/f{f:03d}.png', T.out8(draw((1080, 1920), f)))
    elif a[0] == 'board':
        P = []
        for f in [int(x) for x in a[1:]] or BOARD:
            p = cv2.resize(T.out8(draw((1080, 1920), f)), (400, 225), interpolation=cv2.INTER_AREA)
            cv2.putText(p, str(f), (6, 16), 0, .42, (70, 170, 255), 1, cv2.LINE_AA)
            P.append(p)
        P += [P[0] * 0] * (-len(P) % 4)
        cv2.imwrite(f'{LF}/board.jpg', np.vstack([np.hstack(P[i:i + 4]) for i in range(0, len(P), 4)]), [1, 92])
    elif a[0] == 'look':
        look()
    elif a[0] == 'missing':
        print('stand-ins:', sorted(set([x for x in STAND if not os.path.exists(OLD + x + '.mp4')])))
    elif a[0] in ('film', 'check'):
        V.draw, V.N, V.SHOTS = draw, N, SHOTS               # the writer and the checks of version 3 on this film
        V.main(a)


if __name__ == '__main__':
    main(sys.argv[1:])
