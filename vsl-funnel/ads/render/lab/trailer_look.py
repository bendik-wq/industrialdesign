"""trailer_look: look and type of the hard channel intro, on twos. numpy, OpenCV, Pillow.

A picture is float32 BGR 0..1 of any size; lengths are parts of the frame height or "px at 1080"
(times H / 1080). Order of work: grade -> compose -> film -> ink. See trailer_look.md.
"""
import os
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'InterDisplay-Black.ttf')
FPS, TWO = 24, 2
REF = 1080                                                  # height that all "px at 1080" belong to; an upright film sets it to 1920


def rgb(*c):
    c = tuple(int(c[0][i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c[0], str) else c
    return np.array(c[::-1], np.float32) / 255


CREAM, INK = rgb('#F2F4E4'), rgb(2, 8, 6)
DEEP, FRESH, WINE, ORANGE, AMBER = rgb('#0B3A2C'), rgb('#7FE0A8'), rgb('#4A0D1C'), rgb('#FF7A2E'), rgb('#F2B25A')


def drawing(frame):
    """frame of the film -> number of the drawing (a new one every 2nd frame)"""
    return int(frame) // TWO


def pic(p):
    p = np.asarray(p)
    if p.ndim == 2:
        p = np.dstack([p] * 3)
    p = p[..., :3]
    return p.astype(np.float32) / 255 if p.dtype == np.uint8 else p.astype(np.float32)


def out8(p):
    return cv2.convertScaleAbs(np.clip(p, 0, 1), alpha=255)


def luma(p):
    return cv2.cvtColor(p, cv2.COLOR_BGR2GRAY)


def smooth(x, a=0., b=1.):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def over(p, col, m):
    m = m[..., None] if m.ndim == 2 else m
    return p + (col - p) * m


def blur(p, s):
    """gaussian of any width, large ones on a small copy"""
    if s < .2:
        return p
    k = int(min(16, max(1, s // 3)))
    if k == 1:
        return cv2.GaussianBlur(p, (0, 0), s)
    h, w = p.shape[:2]
    q = cv2.resize(p, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / k), (w, h), interpolation=cv2.INTER_LINEAR)


@lru_cache(6)
def grid(h, w):
    """x -aspect..aspect, y -1..1 (half heights from the middle)"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return (x - w / 2 + .5) / (h / 2), (y - h / 2 + .5) / (h / 2)


# ------------------------------------------------------------------ worlds: luminance -> ink
WORLDS = dict(
    archive=[(0, 0, 5, 4), (12, 2, 8, 6), (36, 16, 42, 34), (60, 37, 70, 56), (108, 86, 118, 101), (156, 141, 165, 146),
             (204, 199, 211, 193), (228, 238, 240, 224), (255, 246, 247, 236)],
    green=[(0, 1, 7, 5), (16, 3, 20, 14), (44, 11, 58, 44), (84, 32, 102, 75), (124, 62, 152, 110), (164, 94, 192, 142),
           (196, 127, 224, 168), (226, 190, 238, 204), (255, 242, 244, 228)],
    heat=[(0, 12, 2, 7), (30, 58, 9, 22), (52, 96, 16, 30), (78, 158, 40, 36), (104, 208, 78, 38), (136, 250, 116, 44),
          (170, 253, 166, 74), (205, 252, 214, 136), (232, 247, 240, 212), (255, 246, 247, 232)],
    amber=[(0, 9, 7, 6), (24, 26, 20, 17), (52, 66, 38, 27), (90, 134, 78, 42), (132, 186, 126, 66), (176, 226, 178, 106),
           (212, 242, 216, 158), (255, 247, 244, 226)],
    negative=[(0, 0, 5, 4), (24, 5, 27, 20), (60, 20, 68, 50), (108, 58, 117, 88), (156, 104, 160, 127), (196, 142, 191, 158),
              (228, 172, 212, 182), (255, 196, 226, 200)])
HALO = dict(archive=(.86, 1., .92), green=(.62, 1., .8), heat=(1., .52, .2), amber=(1., .72, .4), negative=(.92, 1., .93),
            real=(1., .8, .58), flat=(.7, 1., .85))
GLOW = dict(archive=.8, green=1., heat=1.3, amber=1., negative=.6, real=.8, flat=.3)
FALL = dict(archive=.42, green=.42, heat=.42, amber=.42, negative=.16, real=.34, flat=.13)


@lru_cache(16)
def _lut(world):
    a = np.array(WORLDS[world], np.float32)
    x = np.linspace(0, 255, 2048)
    c = np.stack([np.interp(x, a[:, 0], a[:, i]) for i in (3, 2, 1)], 1).astype(np.float32) / 255
    return cv2.GaussianBlur(c[:, None], (1, 61), 14, borderType=cv2.BORDER_REPLICATE)[:, 0]


def curve(p, gain=1., gamma=1., contrast=0.):
    p = np.clip(p * gain, 0, 1)
    p = cv2.pow(p, gamma) if gamma != 1 else p
    return p + contrast * (p * p * (3 - 2 * p) - p) if contrast else p


def level(p, mean, white=.985):
    """gain and gamma that give a picture the wanted mean luminance (pictures that change fast must match)"""
    q = cv2.resize(luma(pic(p)), (96, 54), interpolation=cv2.INTER_AREA)
    g = 1 / max(.05, float(np.percentile(q, 99.5)) / white)
    q = np.clip(q * g, 1e-4, 1)
    lo, hi = .25, 4.
    for _ in range(24):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if (q ** m).mean() > mean else (lo, m)
    return dict(gain=g, gamma=(lo + hi) / 2)


def grade(p, world='archive', keep=None, mask=None, gain=1., gamma=1., contrast=0., tint=1., sat=1.):
    """any picture -> one world; always the whole picture. keep: share of its own colour that stays.
    tint, sat (only 'real'): green in the shadows, strength of its own colours. mask: outline of a person; heat then burns the body before the wine red, negative keeps him pale"""
    p = curve(pic(p), gain, gamma, contrast)
    if world == 'real':                                     # own colour, toe and white point of the film
        b = np.maximum(p[..., 0] - np.maximum(p[..., 1], p[..., 2]), 0) * .75       # no blue cast in the dark cloth
        p = np.dstack([p[..., 0] - b, p[..., 1], p[..., 2]])
        L = luma(p)[..., None]
        p = L + (p - L) * sat if sat != 1 else p
        q = INK + p * (CREAM * 1.01 - INK)
        return q + (1 - np.clip(L * 3.2, 0, 1)) ** 2 * (rgb(2, 14, 10) - rgb(4, 4, 4)) * .8 * tint
    L = luma(p)
    if world == 'heat':
        L = .06 + .94 * L if mask is None else lerp(.07 + .17 * L, .21 + .88 * cv2.pow(L, .85), mask)
    elif world == 'negative':
        L = 1 - L if mask is None else lerp(1.12 * cv2.pow(np.clip(1 - L, 0, 1), 1.7), .44 + .56 * (1 - L), mask)
    q = np.take(_lut(world), (np.clip(L, 0, 1) * 2047).astype(np.uint16), axis=0)
    keep = dict(archive=.10, green=.14, amber=.35).get(world, 0) if keep is None else keep
    return q + keep * (p - luma(p)[..., None]) if keep else q


def flat(size, colour=DEEP, fall=.35, light=1.25, at=(0., 0.)):
    """empty ground of one colour: brighter in the middle, soft fall of the light"""
    x, y = grid(*size)
    r = np.clip(((x - at[0]) ** 2 / 3.16 + (y - at[1]) ** 2) / 2, 0, 1)
    return (colour * (light - (light - 1 + fall) * r[..., None] ** .8)).astype(np.float32)


# ------------------------------------------------------------------ film
@lru_cache(4)
def _grain(h, w, n=5):
    s, G = h / REF, []
    for i in range(n):
        g = np.random.default_rng(900 + i).standard_normal((h + 64, w + 64), dtype=np.float32)
        a, b = cv2.GaussianBlur(g, (0, 0), max(.35, .92 * s)), cv2.GaussianBlur(np.roll(g, 31, 0), (0, 0), max(.6, 2.3 * s))
        a = a / a.std() + .33 * b / b.std()
        G.append(a / a.std())
    return G


# strongest in the middle tones, almost nothing in black and in the light
_GL = np.interp(np.arange(256), [0, 16, 48, 80, 118, 144, 176, 208, 240, 255], [.5, .9, 1.9, 3.9, 6., 5.2, 3., 1.5, .7, .5]).astype(np.float32) / 255


def grain(p, n, amount=1.):
    h, w = p.shape[:2]
    G, r = _grain(h, w), np.random.default_rng(7000 + int(n))
    g = G[int(r.integers(len(G)))]
    y, x = r.integers(0, 64, 2)
    g = g[y:y + h, x:x + w][::(-1 if r.integers(2) else 1), ::(-1 if r.integers(2) else 1)]
    return p + (cv2.LUT(out8(luma(p)), _GL) * g * amount)[..., None] * np.float32((.92, 1., 1.05))


def halation(p, world='archive', amount=1., thr=.62):
    """light runs into the film round everything bright: tight rim, glow, wide veil"""
    h, w = p.shape[:2]
    s, k = h / REF, max(1, round(h / REF * 4))
    c = np.float32(HALO[world][::-1])
    q = cv2.resize(p, (w // k, h // k), interpolation=cv2.INTER_AREA)
    q = q * smooth(luma(q), thr, 1.02)[..., None]
    q = .5 * q + .5 * q.max(2, keepdims=True) * c
    g = .30 * cv2.GaussianBlur(q, (0, 0), max(.3, 7 * s / k)) + (.20 * blur(q, 24 * s / k) + .13 * blur(q, 95 * s / k)) * c
    g = cv2.resize(np.clip(g * GLOW[world] * amount, 0, .95), (w, h), interpolation=cv2.INTER_LINEAR)
    return p + g * (1 - np.clip(p, 0, 1))


@lru_cache(12)
def _vig(h, w, amount):
    x, y = grid(h, w)
    return (1 - amount * np.clip((x * x / 3.0 + y * y * .95) / 2, 0, 1.2))[..., None].astype(np.float32)


def gate(size, margin=(0, 0, 0, 0), radius=.075, soft=.012):
    """window of the projector: soft rounded rectangle. margin l t r b in heights, negative = outside"""
    h, w = size
    x, y = grid(h, w)
    l, t, r, b = [2 * m for m in margin]
    R = 2 * radius
    qx, qy = np.abs(x - (l - r) / 2) - (w / h - (l + r) / 2) + R, np.abs(y - (t - b) / 2) - (1 - (t + b) / 2) + R
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - R
    return smooth(-d, -2 * soft, 2 * soft)


def film(p, n, world='archive', glow=1., vig=None, grain_=1., soft=.7, lens=.0011, move=.5, thr=.62):
    """the finished ground under the letters. n: number of the drawing"""
    h, w = p.shape[:2]
    s = h / REF
    if soft:
        p = cv2.GaussianBlur(p, (0, 0), max(.3, soft * s))
    if glow:
        p = halation(p, world, glow, thr)
    d = np.random.default_rng(300 + int(n)).normal(0, move * s, 2).clip(-1.1 * s, 1.1 * s) if move else (0, 0)
    if lens or move:                                        # red a little larger, blue a little smaller; tiny weave
        c = list(cv2.split(p))
        for i, z in enumerate((1 - lens, 1, 1 + lens)):
            c[i] = cv2.warpAffine(c[i], np.float32([[z, 0, (1 - z) * w / 2 + d[0]], [0, z, (1 - z) * h / 2 + d[1]]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
        p = cv2.merge(c)
    p = p * _vig(h, w, FALL[world] if vig is None else vig)
    return np.clip(grain(p, n, grain_) if grain_ else p, 0, 1)


# ------------------------------------------------------------------ camera
def cover(src, size, zoom=1., x=0., y=0., rot=0., focus=(.5, .5)):
    """picture of any size fills the frame. zoom >= 1, x y drift in heights, focus: point of the source
    (0..1) that is brought to the middle as far as the picture reaches"""
    h, w = size
    H, W = src.shape[:2]
    z = max(h / H, w / W) * zoom
    if z < .6:
        k = 1.4 * z
        src = cv2.resize(src, (round(W * k), round(H * k)), interpolation=cv2.INTER_AREA)
        H, W = src.shape[:2]
        z = max(h / H, w / W) * zoom
    hw, hh = w / 2 / z / W, h / 2 / z / H
    fx, fy = (float(np.clip(f, a, 1 - a)) if a < .5 else .5 for f, a in zip(focus, (hw, hh)))
    M = cv2.getRotationMatrix2D((fx * W, fy * H), rot, z)
    M[:, 2] += (w / 2 - fx * W + x * h, h / 2 - fy * H + y * h)
    return cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR if z < 1.05 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def put(p, rgba, cx, cy, height, rot=0.):
    """cut-out on a picture: middle and height in frame heights. -> picture, mask"""
    h, w = p.shape[:2]
    H, W = rgba.shape[:2]
    z = height * h / H
    f = rgba.astype(np.float32) / (255 if rgba.dtype == np.uint8 else 1)
    f = np.dstack([f[..., :3] * f[..., 3:], f[..., 3]])
    if z < .6:
        k = 1.4 * z
        f = cv2.resize(f, (round(W * k), round(H * k)), interpolation=cv2.INTER_AREA)
        H, W = f.shape[:2]
        z = height * h / H
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, z)
    M[:, 2] += (cx * h - W / 2, cy * h - H / 2)
    q = np.clip(cv2.warpAffine(f, M, (w, h), flags=cv2.INTER_LINEAR if z < 1.05 else cv2.INTER_CUBIC), 0, 1)
    return p * (1 - q[..., 3:]) + q[..., :3], q[..., 3]


# hard moves: nearly all of the travel in 2 to 3 drawings, then a dead stop, then only a tiny slow growth
SLAM = (.36, .90, 1.)


def slam(k, table=SLAM):
    """k drawings after the start -> (part of the travel done, length of the blur as a part of the travel)"""
    if k < 0:
        return 0., 0.
    if k >= len(table):
        return 1., 0.
    return table[k], (table[k] - (table[k - 1] if k else 0.)) * (.62 if k < len(table) - 1 else .28)


def push(k, rate=.013):
    """slow growth after the stop: 1.3 % a second"""
    return 1 + rate * max(0, k) * TWO / FPS


def streak(p, length, vertical=False):
    """blur along the travel, length in heights"""
    n = int(abs(length) * p.shape[0]) | 1
    if n < 3:
        return p
    return cv2.blur(cv2.blur(p, (1, n) if vertical else (n, 1)), (1, n // 3 | 1) if vertical else (n // 3 | 1, 1))


# ------------------------------------------------------------------ type
CAP = .727                                                  # cap height in em
TRACK, SPACE = -.044, .035                                  # by hand, in em: letters almost touch
PAIR = {'Th': -.012, 'Li': .014, 'n’': .012, '’t': .014, 'ff': .006, 'tt': .008, 'rt': .008, 'Bu': .004, 'uy': .0, 'y ': 0, 'Jo': .0, 'os': .002, 'e.': .004, 's.': .004}


@lru_cache(64)
def _font(px):
    return ImageFont.truetype(FONT, px)


class Word:
    """left end x, base line y, cap height, width in px of the frame"""
    __slots__ = ('text', 'x', 'y', 'cap', 'w', 'tr')

    def __init__(s, *a):
        s.text, s.x, s.y, s.cap, s.w, s.tr = a


def _pens(text, em, tr):
    f, x, r = _font(1000), 0., []
    for i, c in enumerate(text):
        r.append(x)
        if i + 1 < len(text):
            x += ((f.getlength(text[i:i + 2]) - f.getlength(text[i + 1])) / 1000 + tr + PAIR.get(text[i:i + 2], 0)) * em
        else:
            x += f.getlength(c) / 1000 * em
    return r, x


@lru_cache(24)
def _mask(text, cap, tr):
    """letters of one word drawn with capitals of `cap` px, with a margin (uint8)"""
    em = cap / CAP
    pens, w = _pens(text, em, tr)
    pad = int(em * .12) + 4
    im = Image.new('L', (int(w + 2 * pad), int(em * 1.32)), 0)
    d, f = ImageDraw.Draw(im), _font(em)
    for c, x in zip(text, pens):
        d.text((pad + x, em * .98), c, font=f, fill=255, anchor='ls')
    return np.asarray(im), pad, em * .98


def _space(em, tr):
    return (_font(1000).getlength(' ') / 1000 + SPACE + tr) * em


def width(text, cap, tr=TRACK):
    em, ws = cap / CAP, text.split(' ')
    return sum(_pens(t, em, tr)[1] for t in ws) + _space(em, tr) * (len(ws) - 1)


def set_type(size, lines, cap=None, fill=None, x=.073, y=.5, align='l', lead=1.24, tr=TRACK):
    """cap: capitals in frame heights, or fill: widest line as a part of the frame width. x: left, middle
    or right end (align l c r) as a part of the width; y: middle of the block. -> list of Word"""
    h, w = size
    lines = [lines] if isinstance(lines, str) else list(lines)
    c = cap * h if cap else fill * w / max(width(l, 1., tr) for l in lines)
    em = c / CAP
    top, r = y * h - c * (1 + lead * (len(lines) - 1)) / 2, []
    for i, l in enumerate(lines):
        px = x * w - dict(l=0, c=.5, r=1)[align] * width(l, c, tr)
        for t in l.split(' '):
            ww = _pens(t, em, tr)[1]
            r.append(Word(t, px, top + c + i * lead * c, c, ww, tr))
            px += ww + _space(em, tr)
    return r


def letters(size, words, grow=1., shift=(0, 0), pivot=None, soft=.55):
    """mask of the letters. grow about the middle of the block (or pivot in px), shift in heights"""
    h, w = size
    M = np.zeros((h, w), np.float32)
    if not words:
        return M
    if pivot is None:
        pivot = ((min(a.x for a in words) + max(a.x + a.w for a in words)) / 2, (min(a.y - a.cap for a in words) + max(a.y for a in words)) / 2)
    for a in words:
        # drawn at twice the size it is seen at; very large words a little smaller, or they eat the memory
        rc = round(float(min(2 * a.cap * max(1., grow), max(15000 / len(a.text), 900.), 7000.)), 1)
        m, pad, base = _mask(a.text, rc, a.tr)
        z = a.cap * grow / rc
        X, Y = pivot[0] + (a.x - pivot[0]) * grow - pad * z + shift[0] * h, pivot[1] + (a.y - pivot[1]) * grow - base * z + shift[1] * h
        x0, y0 = max(0, int(X) - 1), max(0, int(Y) - 1)
        x1, y1 = min(w, int(X + m.shape[1] * z) + 3), min(h, int(Y + m.shape[0] * z) + 3)
        if x1 <= x0 or y1 <= y0:
            continue
        o = z / 2 - .5
        v = cv2.warpAffine(m if z > .4 else cv2.GaussianBlur(m, (0, 0), .35 / z), np.float32([[z, 0, X - x0 + o], [0, z, Y - y0 + o]]), (x1 - x0, y1 - y0)).astype(np.float32) / 255
        np.maximum(M[y0:y1, x0:x1], v, out=M[y0:y1, x0:x1])
    return cv2.GaussianBlur(M, (0, 0), max(.25, soft * h / REF)) if soft else M


def zoom_blur(m, ratio, pivot=None):
    """blur of a mask or picture that is flying at us: average over the sizes 1 .. ratio, in 5 steps"""
    h, w = m.shape[:2]
    c = pivot if pivot is not None else (w / 2, h / 2)
    for i in range(1, 6):
        z = ratio ** (1 / 2 ** i)
        m = .5 * m + .5 * cv2.warpAffine(m, np.float32([[z, 0, c[0] * (1 - z)], [0, z, c[1] * (1 - z)]]), (w, h))
    return m


HOW = dict(left=(-1, 0), right=(1, 0), above=(0, -1), below=(0, 1))


def hit(size, words, k, how='below', far=.5, grow=.013, pivot=None):
    """hard landing in two drawings: k = 0 nearly there and blurred, k = 1 dead in its place, then slow growth.
    how: left right above below, 'huge' (falls back from far beyond the frame), 'small' (jumps up from small)"""
    if k < 0:
        return None
    if k:
        return letters(size, words, push(k - 1, grow), pivot=pivot)
    if how in HOW:
        x, y = HOW[how]
        return streak(letters(size, words, 1., (.12 * far * x, .12 * far * y), pivot, soft=1.), .42 * far, y != 0)
    if pivot is None:
        pivot = (size[1] / 2, size[0] / 2)
    z, r = (1.22, 1.5) if how == 'huge' else (.80, 1 / 1.6)
    return zoom_blur(letters(size, words, z, pivot=pivot, soft=1.), r, pivot)


def sliced(m, y, gap=0., slip=0.):
    """letters cut along a horizontal line y (0..1): halves apart by gap, slipped sideways by slip (heights)"""
    h, w = m.shape
    c, g, s = int(y * h), int(gap * h / 2), int(slip * h)
    o = np.zeros_like(m)
    up, lo = np.roll(m[:c], -s, 1), np.roll(m[c:], s, 1)
    if s > 0:
        up[:, -s:] = 0
        lo[:, :s] = 0
    elif s < 0:
        up[:, :-s] = 0
        lo[:, s:] = 0
    if g < c:
        o[:c - g] = up[g:]
    if c + g < h:
        o[c + g:] = lo[:h - c - g]
    return o


def holes(m):
    """the closed white inside of letters (the middle of a 0)"""
    q = cv2.copyMakeBorder(np.uint8(m > .5), 1, 1, 1, 1, cv2.BORDER_CONSTANT)
    f = q.copy()
    cv2.floodFill(f, None, (0, 0), 1)
    return blur(np.float32(1 - f[1:-1, 1:-1]), .7 * m.shape[0] / 1080)


def slam_type(size, words, k, way='l', travel=None, small=.2, rate=.013, table=SLAM, pivot=None):
    """letters that slam in: way l r (from that side), u d (from above, below) or 'z' (from small to full).
    k: drawings since the start; before it None"""
    if k < 0:
        return None
    u, b = slam(k, table)
    g = push(k - len(table) + 1, rate)
    if way == 'z':
        a, c = small + (1 - small) * u, small + (1 - small) * max(0., u - b)
        if a - c < .01:
            return letters(size, words, a * g, pivot=pivot)
        px = abs(a - c) * (max(q.x + q.w for q in words) - min(q.x for q in words)) / 2      # way of the outer edge
        n = int(np.clip(px / 5, 7, 40))
        return sum(letters(size, words, lerp(c, a, (i + .5) / n), pivot=pivot, soft=max(1.2, .45 * px / n * REF / size[0])) for i in range(n)) / n
    d = travel if travel else .55
    s = (1 - u) * d * dict(l=-1, r=1, u=-1, d=1)[way]
    m = letters(size, words, g, (s, 0) if way in 'lr' else (0, s), pivot)
    return streak(m, b * d, way in 'ud') if b else m


def invert_map(p, thr=.5, wide=.006, hard=.05):
    """1 where the ground is light: there the letters turn dark. wide in heights: smaller spots are ignored"""
    return smooth(blur(luma(p), wide * p.shape[0]), thr - hard, thr + hard)


def ink(p, m, colour='light', n=None, thr=.5, wide=.006):
    """letters on the finished ground: 'light', 'dark', 'auto' (inverted where they cross light) or a colour"""
    if m is None:
        return p
    c = colour if not isinstance(colour, str) else CREAM if colour == 'light' else INK if colour == 'dark' else over(np.broadcast_to(CREAM, p.shape), INK, invert_map(p, thr, wide))
    q = over(p, c, np.clip(m, 0, 1))
    return np.clip(q if n is None else lerp(q, grain(q, n, .5), np.clip(m, 0, 1)[..., None]), 0, 1)


# ------------------------------------------------------------------ the person before a wall
def wall_shadow(size, mask, dx=.24, dy=0., scale=1.06, soft=.006):
    """his own shadow: his own outline, a little larger, to the side, soft"""
    h, w = size
    return blur(cv2.warpAffine(mask, np.float32([[scale, 0, (1 - scale) * w / 2 + dx * h], [0, scale, (1 - scale) * h + dy * h]]), (w, h)), soft * h)


def lit_wall(size, warm=rgb(226, 230, 214), cool=rgb(9, 82, 56), edge=.70, soft=.44, margin=(.06, -.2, -.3, -.2)):
    """pale lit wall that falls into green on the right, edge of the light window on the left"""
    h, w = size
    x, y = grid(h, w)
    u = (x / (w / h) + 1) / 2
    c = warm + (cool - warm) * smooth(u + .025 * y, edge - soft / 2, edge + soft / 2)[..., None] ** .8
    c = c * (1 - .22 * np.clip(((x + .5) / 2.2) ** 2 + (y / 1.6) ** 2, 0, 1) - .5 * smooth(u, .72, 1.02))[..., None]
    return over(np.broadcast_to(rgb(3, 34, 22), c.shape), c, gate(size, margin, .10, .03)).astype(np.float32)


# ------------------------------------------------------------------ tiles
ORDER = ((2, 2), (0, 1), (1, 2), (2, 0), (1, 1), (0, 0), (0, 2), (1, 0), (2, 1))        # row, column


def tiles_open(base, target, k, order=ORDER, starts=None, shape=(3, 3), way=True):
    """picture slams open in tiles on `base`: each comes in from its nearest edge in 2 drawings and stops dead.
    starts: drawing in which each tile starts (default one after the other)"""
    h, w = target.shape[:2]
    R, C = shape
    p = base.copy()
    for i, (a, b) in enumerate(order):
        age = k - (starts[i] if starts is not None else i)
        if age < 0:
            continue
        y0, y1, x0, x1 = round(a * h / R), round((a + 1) * h / R), round(b * w / C), round((b + 1) * w / C)
        t, u = target[y0:y1, x0:x1], 1.
        if age == 0 and way:
            u = .72
            t = streak(t, .10, True)
        n = int(round((y1 - y0) * u))
        if a < R / 2:
            p[y0:y0 + n, x0:x1] = t[-n:]
        else:
            p[y1 - n:y1, x0:x1] = t[:n]
    return p


# ------------------------------------------------------------------ strobing
class Strobe:
    """feed the finished drawings. A large change = relative luminance moves by 10 % or more, the same way,
    on a quarter of the picture, darker side below .8 (the measure of WCAG 2.3.1). Our limit is 3 in any second"""

    def __init__(s, area=.25, step=.10):
        s.area, s.step, s.L = area, step, []

    def add(s, p):
        q = cv2.resize(pic(p), (64, 36), interpolation=cv2.INTER_AREA)
        s.L.append(np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4) @ np.float32((.0722, .7152, .2126)))

    def _moves(s):
        for a, b in zip(s.L, s.L[1:]):
            ok = np.minimum(a, b) < .8
            yield ((b - a >= s.step) & ok).mean(), ((a - b >= s.step) & ok).mean()

    def shares(s, least=.15):
        """{drawing: signed share of the picture that moves}: shows how near a cut is to the limit"""
        return {i + 1: round(float(u if u >= v else -v), 2) for i, (u, v) in enumerate(s._moves()) if max(u, v) >= least}

    def report(s):
        c = [0 if max(u, v) < s.area else 1 if u >= v else -1 for u, v in s._moves()]
        n, worst, flashes = FPS // TWO, 0, 0
        for i in range(max(1, len(c) - n + 1)):
            v = [x for x in c[i:i + n] if x]
            worst = max(worst, len(v))
            flashes = max(flashes, sum(x != y for x, y in zip(v, v[1:])) // 2 + (1 if sum(x != y for x, y in zip(v, v[1:])) % 2 else 0))
        return dict(changes_per_s=worst, flashes_per_s=flashes, at=[(i + 1, x) for i, x in enumerate(c) if x], ok=worst <= 3, calm=flashes < 3)
