"""r_glory: upright reel in the trailer look, 740 frames = 370 drawings on twos, 23.976 fps, his voice only.
    . env.sh glory;  python3 r_glory.py list | still D D .. | board D D .. | part W/N H | join OUT.mp4 H | check
One wall, and who throws the shadow on it: strangers first, then only he. "success." = many pictures, none of him; "glory." = one picture, him, and from there he runs on ones.
Look and type: lab/trailer_look.py. Strangers: lab/cast_wall.py. Him: $LF/cut (3/4 of 4K). Archive: $LF/archive (sources.md there). Sound: $LF/voice/final.wav, made by glory_voice.py.
Numbers are drawings (2 frames); a frame between two drawings exists only where ONES says so."""
import json
import os
import subprocess
import sys
import time
from functools import lru_cache
import cv2
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lab'))
import trailer_look as T
import cast_wall as CW
import shadow_people as SP

LF = os.environ['LF']
F, N = 24000 / 1001, 370
f3 = np.float32
cv2.setNumThreads(int(os.environ.get('OMP_NUM_THREADS', 1)))
T.REF = 1920
ONES = (319, 357)                                           # from "glory." on every frame is a drawing of its own
PIECES = json.load(open(LF + '/voice/story.json'))['pieces']
RANGES = json.load(open(LF + '/story.json'))['src']

# start of every shot, in drawings
C = dict(find=25, success=40, study=53, what=79, join=91, way=107, like=128, crazy=138, red=151, amber=178, no=211, perfect=228,
         but=248, wisdom=278, within=289, find2=310, glory=319, hope=344, diff=357, loop=365)


# ---------------------------------------------------------------- him
def clean(t, piece=None):
    """second of the film -> frame of clean.mp4. A piece may run on into the silence after it"""
    p = next((q for q in PIECES if q[0] == piece), None) or [q for q in PIECES if q[1] <= t + 1e-6][-1]
    f = round((p[3] + t - p[1]) * F)
    return next(f + o for a, b, o in RANGES if a <= f < b)


def his(d):
    """drawing (may be a half one) -> his frame"""
    t = d * 2 / F
    if d >= C['loop'] - 4 and d < C['loop'] + 6:             # the first shot begins before the film does
        t2 = (d - N) * 2 / F
        return round((PIECES[0][3] + t2) * F) + next(o for a, b, o in RANGES if a <= round((PIECES[0][3] + t2) * F) < b) if d >= C['loop'] else clean(t, 'e')
    if d < C['success']:
        return clean(t, 'a1')
    if C['like'] <= d < C['amber']:
        return clean(t, 'b2')
    if C['but'] <= d < C['hope'] + 1:
        return clean(t, 'd')
    return clean(t)


@lru_cache(1)
def tracks():
    P = np.load(LF + '/face.npz')['p'][..., :2].astype(f3)
    return P


@lru_cache(64)
def where(a, b):
    """middle of the face and chin over a shot, smoothed: he moves, the camera breathes with him a little"""
    P = tracks()
    lo, hi = next((u + o, v + o) for u, v, o in RANGES if u + o <= a < v + o)      # never into the next take
    n = np.arange(max(lo, min(a, b) - 12), min(hi, max(a, b) + 12))
    x, y = P[n, :, 0].mean(1), P[n, 152, 1]
    ok = np.isfinite(x) & (x > 100)
    x, y = np.interp(n, n[ok], x[ok]), np.interp(n, n[ok], y[ok])
    g = lambda v: cv2.GaussianBlur(np.pad(v.astype(f3), 60, 'edge')[None], (0, 0), 5.5)[0][60:-60]
    return {int(i): (float(u), float(v)) for i, u, v in zip(n, g(x), g(y))}


@lru_cache(3)
def cutout(f):
    p = f'{LF}/cut/{f:05d}'
    if os.path.exists(p + '.png'):
        c, a = cv2.imread(p + '.jpg'), cv2.imread(p + '.png', 0)
    else:                                                   # only while the cut-outs are being made: SLACK = how far off a stand-in may be
        have = sorted(int(x[:5]) for x in os.listdir(LF + '/cut') if x.endswith('.png') and x[5] == '.')
        g = min(have, key=lambda q: abs(q - f))
        if abs(g - f) > int(os.environ.get('SLACK', 0)):
            raise SystemExit(f'cut-out {f} is missing')
        return cutout(g)
    return T.grade(warm(c), 'real', gain=1.07, gamma=1.09, contrast=.27, sat=.91).astype(f3), a.astype(f3) / 255, f


def warm(c):
    """grade of the whole picture: the blue of the windows leaves everything dark (hair, shirt); skin has none of it"""
    p = T.pic(c)
    b, g, r = cv2.split(p)
    cool = np.maximum(0, .5 * (b + np.maximum(b, g)) - r * 1.02)
    e = T.smooth(cv2.GaussianBlur(cool, (0, 0), 1.5), .008, .06)[..., None]
    L = np.minimum(T.luma(p), 1.15 * r + .02)[..., None]
    L = L * (1 - .5 * T.smooth(cv2.GaussianBlur(cool, (0, 0), 1.5), .03, .13))[..., None]       # sky between two strands of hair
    return p + (L * f3((.94, .98, 1.04)) - p) * e


def him(ground, d, span, s, cx=.5, chin=1470, z=1., follow=.95, fy=None, below=True, lightly=False):
    """him in front of a ground. span: first and last drawing of the shot (one calm framing for all of it), s: size against 4K at a
    height of 1920, chin: its height in px of 1920. -> picture, mask"""
    h, w = ground.shape[:2]
    k = h / 1920
    f = his(d)
    c, a, f_ = cutout(f)
    if a[3].max() > .3 and fy is None:                      # his hair touches the edge of the filmed picture: no straight cut on his head, it gets soft there
        a = a * T.smooth(np.arange(len(a), dtype=f3), 0, 44)[:, None]
    W = where(his(span[0]), his(span[1]))
    x0, y0 = np.mean([v for v in W.values()], 0)
    x, y = W.get(f, (x0, y0))
    if f_ != f:
        x0, y0 = x, y = where(f_, f_)[f_]
    x, y = x0 + (x - x0) * follow, y0 + (y - y0) * (follow if fy is None else fy)
    q = s * k * z / .75
    M = f3([[q, 0, (cx * w - w / 2) * z + w / 2 - x * .75 * q], [0, q, (chin * k - h / 2) * z + h / 2 - y * .75 * q]])
    if q < .62:                                             # half size first, or the hair flickers
        c, a, M = cv2.resize(c, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), M * f3([[2, 2, 1]])
    i = cv2.INTER_LINEAR if q < 1 else cv2.INTER_CUBIC
    him.top = float(M[1, 2]) / h                            # upper edge of the filmed picture, in heights
    C_ = cv2.warpAffine(c * a[..., None], M, (w, h), flags=i)
    A = cv2.warpAffine(a, M, (w, h), flags=i).clip(0, 1)
    if lightly:                                             # before a light wall the half-open strands of hair must stay dark
        A2 = T.smooth(A, .22, .92)
        C_ = C_ * (A2 / np.maximum(A, .02))[..., None]
        A = A2
    p = ground * (1 - A[..., None]) + C_.clip(0, 1)
    end = float(M[1, 1] * a.shape[0] + M[1, 2])             # lower edge of the filmed picture: his black shirt runs into the dark
    if below and end < h + 160 * k:
        v = T.smooth(np.arange(h, dtype=f3), end - 10 * k, end - 200 * k)[:, None]
        p = T.INK + (p - T.INK) * v[..., None]
        A = A * v
    return p, A


def window(p, top, bottom=2.):
    """a strip of the picture, dark above and below. Where his hair leaves the filmed picture the strip ends there, so it is a frame and no flat head"""
    y = (np.arange(p.shape[0], dtype=f3)[:, None] + .5) / p.shape[0]
    o = T.smooth(y, top, top + .0016) * T.smooth(y, bottom, bottom - .0016)
    return T.INK + (p - T.INK) * o[..., None]


# ---------------------------------------------------------------- grounds
@lru_cache(2)
def plaster(h, w):
    r = np.random.default_rng(5).standard_normal((h // 4 + 2, w // 4 + 2)).astype(f3)
    q = sum(cv2.GaussianBlur(r, (0, 0), s * h / 1920) * s for s in (3, 9, 34))
    return cv2.resize(q / q.std(), (w, h), interpolation=cv2.INTER_LINEAR)[..., None]


def wall(S, colour, at=(0, .1), rx=.62, ry=.62, dark=.05, power=1.25, tex=.02):
    """wall with a pool of light on it. at, rx, ry in half heights"""
    x, y = T.grid(*S)
    r = np.sqrt(((x - at[0]) / rx) ** 2 + ((y - at[1]) / ry) ** 2)
    v = dark + (1 - dark) * np.exp(-(r ** 2) * power * .7)
    return (colour * (v[..., None] * (1 + tex * plaster(*S)))).astype(f3)


def black(S):
    p = np.empty(S + (3,), f3)
    p[:] = T.INK
    return p


P_ = SP.pose
FINGER = dict(R=('c', -.12, .30, .42), dR=((0, 1, .1), (1, 0, 0)), fR=(.8, .02, .9, .9, .9), eR=(-1, -.6, 0))
TALK = dict(L=('c', .10, .02, .46), dL=((-.1, .5, 1), (0, 1, -.4)), fL=(.1, .1, .12, .15, .2), eL=(.7, -.8, 0))


def strangers(S, T_, near=0., away=(0., 0.)):
    """two people between the lamp and the wall. near 0..1: they come closer to him; away: 0..1 for each, he turns and walks out"""
    b = lambda s, f, a: a * np.sin(T_ * f + s)
    L = []

    def add(i, name, x, z, yaw, h=0., **q):
        e = float(np.clip(away[i], 0, 1))
        if e >= 1:
            return
        s = -1 if x < 0 else 1
        yaw += (s * 90 - yaw) * min(1, e * 3.)
        L.append((name, SP.but(P_(at=(x * (1 - .10 * near) + s * 1.6 * e ** 1.7, z), yaw=yaw, h=h, **q), walk=(e * 3.2 if e else None)), 1.))
    wag = b(0, 5.2, .03)
    add(0, 'max', -.60, 1.75, 84, .02, lean=9 + 3 * near + b(0, 2.1, 1), head=(0, 10 + b(1, 3.3, 3), 0), R=('c', -.10, .40 + wag + .04 * near, .36), dR=((0, 1, .30 + 3 * wag), (1, 0, 0)), fR=FINGER['fR'], eR=(-1, -.8, 0))
    add(1, 'ada', .62, 1.80, -84, .13, lean=11 + 5 * near + b(2, 1.7, 1), head=(0, 12 + b(4, 2.9, 3), 0), L=('c', .10, .10 + b(3, 4.1, .03), .44), dL=TALK['dL'], fL=TALK['fL'], eL=TALK['eL'])
    return CW.cast(S, L, view=(0., 1.62, 3.35))


GREEN = T.rgb(104, 190, 146)


def crowd_wall(S, d, near, away=(0, 0), light=1.):
    g = wall(S, GREEN * light, at=(0, -.10), rx=.66, ry=.70, dark=.035)
    m = strangers(S, d * 2 / F, near, away)
    return g * (1 - .90 * m)[..., None] + T.INK * (.9 * m)[..., None]


# ---------------------------------------------------------------- archive
@lru_cache(8)
def reel(clip, f):
    c = cv2.VideoCapture(f'{LF}/archive/{clip}.mp4')
    n = int(c.get(cv2.CAP_PROP_FRAME_COUNT))
    c.set(cv2.CAP_PROP_POS_FRAMES, int(np.clip(f, 0, n - 1)))
    return T.pic(c.read()[1])[14:-14, 20:-20]


def arch(S, clip, f, focus=(.5, .5), zoom=1.03, mean=.17, world='archive', d=0, vig=None, **kw):
    p = T.cover(reel(clip, f), S, zoom, focus=focus)
    v = T.level(p, mean)
    v['gamma'] = min(v['gamma'], 2.1)                       # not every grey may turn black
    p = T.curve(p, **v)
    p = p * min(1., mean / float(T.luma(p).mean()))
    x, y = T.grid(*S)
    p = p * (1 - .55 * T.smooth(y, .35, 1.))[..., None]     # calm and dark where the post text of the app stands
    return T.film(T.grade(p, world, **kw), d, world, vig=vig)


# ---------------------------------------------------------------- type
def block(S, lines, fill=.87, cap=.078, top=.137, lead=1.22, y=None, x=.065, align='l'):
    """words with their upper edge at `top` (or their middle at y), as wide as `fill` but never taller than `cap`"""
    lines = [lines] if isinstance(lines, str) else lines
    c = min(cap, fill * S[1] / max(T.width(l, 1., T.TRACK) for l in lines) / S[0])
    y = top + c * (1 + lead * (len(lines) - 1)) / 2 if y is None else y
    return T.set_type(S, lines, cap=c, x=x, y=y, align=align, lead=lead)


def say(p, S, d, words, start, shown=None, mode='light', way='l', rate=.010, hit=False, mask=None, calm=0.):
    """words stand; hit: the group slams in and lands on `start`. shown: how many words are there"""
    w = words if shown is None else words[:shown]
    k = d - start
    m = T.slam_type(S, w, int(k) + 1, way, travel=.10, table=(.7, 1.), rate=rate) if hit and k < 1 else T.letters(S, w, T.push(max(0, k), rate))
    if m is None:
        return p
    if calm:                                                # a busy picture gets darker round the letters, wide enough not to be seen
        p = T.INK + (p - T.INK) * (1 - calm * np.clip(1.7 * T.blur(m, .022 * S[0]), 0, 1))[..., None]
    return T.ink(p, m if mask is None else m * (1 - mask), mode, int(d), wide=.008)


# ---------------------------------------------------------------- the shots: drawing d -> finished picture
def first(S, d, k, near, away=(0, 0), light=1.):
    p, _ = him(crowd_wall(S, k, near, away, light), d, (0, 24) if d < 200 or d >= C['loop'] else (C['but'], C['wisdom'] - 1), .405, chin=1480, z=1 + .0012 * (d % 100 if d < 200 else d - C['but'] if d < 300 else 0))
    return T.film(p, int(d), 'real', grain_=.75, vig=.12)


def s_first(S, d):
    near = float(T.smooth(d, 12, 17))
    p = first(S, d, d, near)
    if d < 13:
        return say(p, S, d, block(S, ['Every time', 'I follow']), 0)
    return say(p, S, d, block(S, ['the advice', 'of others,']), 13)


def s_find(S, d):
    k = d - C['find']
    p, _ = him(black(S), d, (C['find'], C['success'] - 1), .56, chin=1490, z=1 + .0022 * k)
    return say(T.film(p, d, 'real', grain_=.75, vig=.12), S, d, block(S, 'I find', cap=.062), C['find'])


WINS = [('vault', 60, 3, (.60, .42), 1.05), ('hall', 10, 2, (.15, .6), 1.3), ('hurdles', 32, 3, (.64, .40), 1.05), ('horse', 4, 2, (.35, .5), 1.04), ('highjump', 36, 3, (.42, .40), 1.25)]


def wins(S, k, d, focus=None, mean=.21):
    i = 0
    k = k % sum(w[2] for w in WINS)
    while k >= WINS[i][2]:
        k -= WINS[i][2]
        i += 1
    c, f, _, fo, z = WINS[i]
    return arch(S, c, f + 2 * k, fo if focus is None else (fo[0], focus), z, mean, d=d)


def s_success(S, d):
    p = wins(S, d - C['success'], d)
    return say(p, S, d, block(S, 'success.', fill=.865, cap=.12, y=.60), C['success'], rate=.02, calm=.62, hit=True)


def s_study(S, d):
    k = d - C['study']
    p = arch(S, 'study', 4 + 2 * k, (.45, .5), 1.05 + .003 * k, .15, d=d)
    w = block(S, ['If you were', 'to kind of', 'study'])
    return say(p, S, d, w, C['study'], 6 if d < 59 else None, calm=.4)


def close(S, d, a, b, s, ground, chin=1480, rate=.002, cx=.5):
    p, m = him(ground, d, (a, b), s, cx, chin, 1 + rate * (d - a))
    return T.film(p, int(d), 'real', grain_=.75, vig=.12), m


def s_what(S, d):
    p, _ = close(S, d, C['what'], C['join'] - 1, .50, wall(S, T.rgb(22, 92, 68), (.0, .0), .6, .55))
    return say(p, S, d, block(S, ['what happened', 'here']), C['what'])


def s_join(S, d):
    k = d - C['join']
    p = arch(S, 'splice2', 1 + 1.3 * k, (.56, .5), 1.05 + .004 * k, .16, d=d)
    return say(p, S, d, block(S, ['with this', 'acquisition']), C['join'], calm=.55)


def s_way(S, d):
    k = d - C['way']
    p = arch(S, 'nohands', 2 + 2 * k, (.52, .5), 1.04, .19, d=d)
    return say(p, S, d, block(S, ['the way we’ve', 'been doing it,']), C['way'], calm=.4)


def s_like(S, d):
    p, _ = close(S, d, C['like'], C['crazy'] - 1, .50, wall(S, T.rgb(22, 92, 68), (.0, .0), .6, .55), cx=.44)
    return say(p, S, d, block(S, ['you’d be', 'like,']), C['like'])


def s_crazy(S, d):
    k = d - C['crazy'] + 4                                  # the picture comes first, the last words still stand
    p = arch(S, 'wallriders', 1 + 1.05 * k, (.42, .5), 1.05, .19, d=d)
    if k < 4:
        return say(p, S, d, block(S, ['you’d be', 'like,']), C['like'], calm=.3)
    return say(p, S, d, block(S, ['these guys', 'are crazy.']), C['crazy'], 3 if d < 142 else None, calm=.3)


def s_red(S, d):
    g = wall(S, T.rgb(168, 30, 40), (.0, .02), .60, .58, .06)
    p, m = close(S, d, C['red'], C['amber'] - 1, .50, g, cx=.43)
    if d < 160:
        return say(p, S, d, block(S, 'In fact,'), C['red'])
    c = block(S, 'psycho.', fill=.865, cap=.12, top=.205)
    p = say(p, S, d, block(S, 'we are', cap=.045, top=.142), 160)
    return p if d < 164 else say(p, S, d, c, 165, hit=True)


def s_amber(S, d):
    g = wall(S, T.rgb(150, 84, 34), (.0, .02), .60, .58, .06)
    step = d >= C['no']
    a, b = (C['no'], C['perfect'] - 1) if step else (C['amber'], C['no'] - 1)
    p, _ = him(g, d, (a, b), .60 if step else .50, .46 if step else .5, 1500 if step else 1478, 1 + .0012 * (d - a), fy=0)
    p = T.film(window(p, him.top + .003), d, 'real', grain_=.75, vig=.12)
    if not step:
        return say(p, S, d, block(S, ['But would', 'I have changed', 'anything?'], top=.095, lead=1.18), C['amber'], 4 if d < 189 else None)
    return say(p, S, d, block(S, 'Well, no.', top=.125), C['no'], 1 if d < 220 else None)


def s_perfect(S, d):
    k = d - C['perfect']
    p = arch(S, 'hoop2', 8 + 1.55 * k, (.47, .43), 1.16, .42, d=d, vig=.25)
    return say(p, S, d, block(S, ['This is', 'perfect.']), C['perfect'], 2 if d < 239 else None, mode='dark')


def s_but(S, d):
    out = lambda a: float(np.clip((d - a) / 9., 0, 1))
    p = first(S, d, d, 0., (out(260), out(251)), 1.)
    w = block(S, ['But every time', 'I follow', 'the intuition'], lead=1.16, top=.125)
    return say(p, S, d, w, C['but'], 5 if d < 260 else None)


def s_wisdom(S, d):
    p, _ = close(S, d, C['wisdom'], C['within'] - 1, .56, wall(S, GREEN * .8, (0, -.1), .60, .62, .04), 1490)
    return say(p, S, d, block(S, ['and the', 'wisdom']), C['wisdom'])


def s_within(S, d):
    """only his eyes: a slit, everything else is dark"""
    h, w = S
    k = d - C['within']
    p, _ = him(black(S), d, (C['within'], C['find2'] - 1), 1.22, .5, 2085, 1 + .0016 * k, below=False)
    p = T.film(window(p, .405, .74), d, 'real', grain_=.8, vig=.12)
    return say(p, S, d, block(S, ['from', 'within,'] if d < 298 else ['from', 'myself,']), C['within'])


def s_find2(S, d):
    k = d - C['find2']
    p, _ = him(black(S), d, (C['find2'], C['glory'] - 1), .56, chin=1490, z=1 + .0022 * k)
    return say(T.film(p, d, 'real', grain_=.75, vig=.12), S, d, block(S, 'I find', cap=.062), C['find2'])


def light_wall(S):
    """the only light wall of the film"""
    h, w = S
    x, y = T.grid(h, w)
    u = x / (w / h)
    c = T.rgb(242, 244, 229) + (T.rgb(120, 178, 146) - T.rgb(242, 244, 229)) * T.smooth(u + .22 * y, .1, 1.5)[..., None]
    return (c * (1 - .15 * np.clip((x + .15) ** 2 + (y + .25) ** 2, 0, 1.4))[..., None] * (1 + .006 * plaster(h, w))).astype(f3)


def glory(S, d, size=.50, chin=1478, cx=.47, rate=.0009):
    h, w = S
    span, z = (C['glory'], C['diff'] - 1), 1 + rate * (d - C['glory'])
    _, m = him(black(S), d, span, size, cx, chin, z)
    k = size / .5                                           # his shadow is larger than he is now, as theirs were
    sc, X, Y = 1.34, cx * w, chin / 1920 * h
    sh = cv2.warpAffine(m, f3([[sc, 0, (1 - sc) * X + .112 * h * k], [0, sc, (1 - sc) * Y + .026 * h * k]]), (w, h))
    sh = T.blur(sh, .0055 * h)
    g = light_wall(S)
    p, m = him(g * (1 - sh[..., None] * f3((.66, .52, .74))), d, span, size, cx, chin, z, lightly=True)
    return T.film(p, int(d * 2), 'negative', glow=.5, grain_=.6, vig=.10), m


def s_glory(S, d):
    p, m = glory(S, d)
    if d < C['hope']:
        return say(p, S, d, block(S, 'glory.', fill=.90, cap=.14, top=.115), C['glory'], mode='auto', mask=m, rate=.006)
    return say(p, S, d, block(S, ['I hope you', 'can appreciate'], top=.092), C['hope'], mode='auto', mask=m)


def s_diff(S, d):
    """the difference: many pictures above, one below"""
    h, w = S
    half = int(h * .385)
    up = wins((h, w), d - C['diff'], d)[int(h * .15):int(h * .15) + half]
    p, m = glory(S, d, .335, 1486, .55, 0)
    q = p.copy()
    q[:half] = up
    kw = dict(cap=.085, fill=.80, x=.065)
    q = say(q, S, d, block(S, 'success.', y=.250, **kw), C['diff'], rate=0, calm=.6)
    return say(q, S, d, block(S, 'glory.', y=.452, **kw), C['diff'], rate=0, mode='auto', mask=m)


def s_loop(S, d):
    p = first(S, d, d - N, 0.)
    return say(p, S, d, block(S, ['Every time', 'I follow']), 0, rate=0)


SHOTS = [(C['find'], s_first), (C['success'], s_find), (C['study'], s_success), (C['what'], s_study), (C['join'], s_what), (C['way'], s_join), (C['like'], s_way), (C['crazy'] - 4, s_like), (C['red'], s_crazy),
         (C['amber'], s_red), (C['perfect'], s_amber), (C['but'], s_perfect), (C['wisdom'], s_but), (C['within'], s_wisdom), (C['find2'], s_within), (C['glory'], s_find2), (C['diff'], s_glory), (C['loop'], s_diff), (N, s_loop)]
HIM = [(0, 40), (79, 91), (128, 134), (151, 228), (248, 370)]


def draw(S, d):
    return next(f for e, f in SHOTS if d < e)(S, d)


def frames():
    """every picture that has to be made: half drawings only where he runs on ones"""
    return [f / 2 for f in range(2 * N) if f % 2 == 0 or 2 * ONES[0] <= f < 2 * ONES[1]]


def main(a):
    if a[0] == 'list':
        print(' '.join(str(x) for x in sorted({his(d) for d in frames() if any(u <= d < v for u, v in HIM)})))
    elif a[0] == 'still':
        for d in map(float, a[1:]):
            t = time.time()
            cv2.imwrite(f'{LF}/stills/d{d:05.1f}.png', T.out8(draw((1920, 1080), d if d % 1 else int(d))))
            print(d, f'{time.time() - t:.1f} s', flush=True)
    elif a[0] == 'board':
        o, D = a[1], [int(x) for x in a[2:]]
        P = [cv2.copyMakeBorder(cv2.resize(T.out8(draw((960, 540), d)), (324, 576), interpolation=cv2.INTER_AREA), 0, 6, 0, 6, cv2.BORDER_CONSTANT, value=(60, 60, 60)) for d in D]
        c = int(os.environ.get('COLS', 6))
        while len(P) % c:
            P.append(P[0] * 0)
        cv2.imwrite(o, np.vstack([np.hstack(P[i:i + c]) for i in range(0, len(P), c)]), [1, 90])
    elif a[0] == 'part':
        w, n = map(int, a[1].split('/'))
        h = int(a[2])
        D = f'{LF}/part{h}'
        os.makedirs(D, exist_ok=True)
        for d in frames()[w::n]:
            p = f'{D}/{int(d * 2):05d}.png'
            if not os.path.exists(p):
                cv2.imwrite(p + '.t.png', T.out8(draw((h, h * 9 // 16), d if d % 1 else int(d))), [cv2.IMWRITE_PNG_COMPRESSION, 2])
                os.replace(p + '.t.png', p)
        print('part', a[1], 'done', flush=True)
    elif a[0] in ('join', 'check'):
        h = int(a[2] if a[0] == 'join' else a[1])
        s = T.Strobe()
        q = None
        if a[0] == 'join':
            q = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{h * 9 // 16}x{h}', '-r', '24000/1001', '-i', '-', '-i', LF + '/voice/final.wav', '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
                                  '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', '17' if h > 1000 else '20', '-threads', '2', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                  '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-shortest', a[1]], stdin=subprocess.PIPE)
        for f in range(2 * N):
            g = f if os.path.exists(f'{LF}/part{h}/{f:05d}.png') else f - 1
            if g == f or q:
                p = cv2.imread(f'{LF}/part{h}/{g:05d}.png')
            if f % 2 == 0:
                s.add(p)
            if q:
                q.stdin.write(p.tobytes())
        if q:
            q.stdin.close()
            print('ffmpeg', q.wait())
        print(s.report(), s.shares())


if __name__ == '__main__':
    main(sys.argv[1:])
