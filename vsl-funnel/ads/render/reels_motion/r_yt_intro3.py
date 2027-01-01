"""r_yt_intro3: "He lifts his head". 21.25 s, 510 frames, 24 fps, 16:9. About 30 shots, slow, dark, one man.
    . env.sh yt_intro3;  python3 r_yt_intro3.py take            cuts the needed frames of his takes out of the 4K files ($LF/josh)
                         python3 r_yt_intro3.py still F ..      | board | check | film OUT.mp4 [H] [WAV]
F = frame of the film. True 24 pictures a second; his filmed frames stand 2 film frames each (half speed, nothing interpolated); the lift runs at true speed and then slows.
He is only cropped and graded as a whole picture. `fall` = the one vignette of the room, flat over him. Look: lab/trailer_look.py. Plan: yt_intro3.md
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
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lab'))
import trailer_look as T

LF = os.environ['LF'].rstrip('/')
R = os.path.dirname(LF)
V2, V1 = R + '/yt_intro2', R + '/yt_intro'
N, SF = 510, 24000 / 1001
f3 = np.float32

# ---------------------------------------------------------------- him
# name: take, filmed frames (first, last), film frames each stands, point of the 4K picture (px) that lies at `at` (parts of the frame),
# scale at 1080 (1 = one filmed pixel is one pixel of the film), push over the shot, world, grade, fall (centre, inner, outer radius in heights, strength, narrowness)
# side: light of the room from left to right, 0 at the first number, full between the second and third, 0 at the fourth (parts of the width; no oval round a head)
# green: how far the green glass of the room is held down (by its colour, whole picture)
# follow: the crop goes with his eyes (camera shake of the phone taken out, part 0-1)
# filmed frames chosen by looking: mouth shut or as good as shut, no blink in the middle, eyes not searching
JOSH = dict(
    bowed=dict(take='tsunami', f=(128, 142), back=True, hold=2, px=(1770, 905), at=(.56, .43), scale=.80, push=.05, world='archive', g=dict(gain=.90, gamma=2.2, contrast=.40), fall=((.57, .50), .33, .80, .90, .95)),
    waits=dict(take='unicorn', f=(1641, 1650), hold=2, px=(1745, 742), at=(.69, .48), scale=.80, push=.03, world='archive', g=dict(gain=.66, gamma=2.6, contrast=.32), side=(.12, .88, 2, 3), floor=.02),
    lifts=dict(take='tsunami', f=(161, 171), seq=(0, 1, 2, 3, 4, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10), px=(1793, 886), at=(.5, .455), scale=1.0, push=.012, world='real', g=dict(gain=.95, gamma=1.85, contrast=.40, sat=.66, tint=.5), fall=((.5, .46), .28, .92, .94, .95)),
    looks=dict(take='glory', f=(767, 773), hold=2, px=(1686, 833), at=(.5, .455), scale=.84, push=.014, follow=1., world='real', g=dict(gain=.92, gamma=1.80, contrast=.44, sat=.62, tint=.5), side=(.225, .36, .70, .86), floor=.01),
    below=dict(take='suit_up', f=(996, 1005), hold=2, px=(1845, 1030), at=(.50, .46), scale=1.02, push=.03, world='archive', g=dict(gain=.74, gamma=2.5, contrast=.35), side=(-.05, .42, .50, .90), floor=.02),
    veins=dict(take='wheel', f=(870, 879), hold=2, px=(1888, 866), at=(.56, .40), scale=.98, push=.03, world='archive', g=dict(gain=.86, gamma=2.3, contrast=.40), fall=((.44, .30), .36, .92, .96, .80)),
    sits=dict(take='tsunami', f=(449, 478), hold=2, px=(1957, 915), at=(.5, .34), scale=.74, push=.035, world='real', g=dict(gain=1.03, gamma=1.86, contrast=.42, sat=.58, tint=.5), fall=((.5, .42), .06, .80, .985, .76), green=.62))


def decode(take, a, b):
    """filmed frames a..b, full size, full range"""
    w, h = 3840, 2160
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', f'{max(0, a / SF - .004):.4f}', '-i', f'{R}/{take}/clean.mp4', '-frames:v', str(b - a + 1), '-vf',
                          'scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    for f in range(a, b + 1):
        d = p.stdout.read(w * h * 3)
        if len(d) == w * h * 3:
            yield f, np.frombuffer(d, np.uint8).reshape(h, w, 3)
    p.wait()


def take_all(names=None):
    """only the piece of each picture that the crop needs, with a margin"""
    for n, s in JOSH.items():
        if names and n not in names:
            continue
        d = f'{LF}/josh/{n}'
        os.makedirs(d, exist_ok=True)
        m = 140 if s.get('follow') else 60
        hw, hh = 960 / s['scale'], 540 / s['scale']
        cx, cy = s['px'][0] + (.5 - s['at'][0]) * 2 * hw, s['px'][1] + (.5 - s['at'][1]) * 2 * hh
        x0, y0, x1, y1 = [int(v) for v in (max(0, cx - hw - m), max(0, cy - hh - m), min(3840, cx + hw + m), min(2160, cy + hh + m))]
        for f, i in decode(s['take'], *s['f']):
            cv2.imwrite(f'{d}/{f:05d}.jpg', i[y0:y1, x0:x1], [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        json.dump([x0, y0], open(d + '/origin.json', 'w'))
        print(n, (x0, y0, x1, y1), flush=True)


@lru_cache(3)
def filmed(n, f):
    return cv2.imread(f'{LF}/josh/{n}/{f:05d}.jpg'), json.load(open(f'{LF}/josh/{n}/origin.json'))


def fall(S, at, inner, outer, k, kx=.8):
    """the light of the room falls off; flat (=1) inside `inner` (heights); kx > .8: a narrower oval"""
    x, y = T.grid(*S)
    a = S[1] / S[0]
    d = np.hypot((x - (2 * at[0] - 1) * a) * kx, y - (2 * at[1] - 1)) / 2
    return (1 - k * T.smooth(d, inner, outer))[..., None].astype(f3)


def side(S, a, b, c, d, floor=0.):
    x = (np.arange(S[1], dtype=f3) + .5) / S[1]
    return (floor + (1 - floor) * T.smooth(x, a, b) * (1 - T.smooth(x, c, d)))[None, :, None].astype(f3)


@lru_cache(8)
def eyes(take):
    """middle between his eyes, every filmed frame, smoothed over a third of a second"""
    p = np.load(f'{R}/{take}/face.npz')['p'][..., :2].astype(f3)
    return np.stack([np.convolve(np.pad((p[:, 33, c] + p[:, 263, c]) / 2, 6, 'edge'), GS, 'valid') for c in (0, 1)], 1)


GS = np.exp(-np.arange(-6, 7) ** 2 / (2 * 1.6 ** 2))
GS /= GS.sum()


def him(S, k, n, length):
    """k: film frame since the start of the shot"""
    s = JOSH[n]
    a, b = s['f']
    j = s['seq'][min(k, len(s['seq']) - 1)] if 'seq' in s else k // s['hold']
    if s.get('back'):                                       # there and back again: real pictures only, his mouth stays shut
        j = j if j <= b - a else max(0, 2 * (b - a) - j)
    i, (x0, y0) = filmed(n, min(a + j, b))
    px = s['px']
    if s.get('follow'):
        px = f3(px) * (1 - s['follow']) + eyes(s['take'])[min(a + j, b)] * s['follow']
    z = s['scale'] * S[0] / 1080 * (1 + s['push'] * k / max(1, length - 1))
    if z < .98:                                             # fewer pixels than filmed: average first
        i = cv2.GaussianBlur(i, (0, 0), .42 * (1 / z - .6))
    M = f3([[z, 0, s['at'][0] * S[1] - z * (px[0] - x0)], [0, z, s['at'][1] * S[0] - z * (px[1] - y0)]])
    p = cv2.warpAffine(i.astype(f3) / 255, M, S[::-1], flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    p = np.clip(p, 0, 1)
    if s.get('green'):
        m = T.smooth((p[..., 1] - .5 * (p[..., 0] + p[..., 2])) / (p[..., 1] + .05), .0, .10) * T.smooth(p[..., 1], .10, .30)
        p = p * (1 - s['green'] * T.blur(m, .004 * S[0]))[..., None]
    w = (fall(S, *s['fall']) if 'fall' in s else 1) * (side(S, *s['side'], s['floor']) if 'side' in s else 1)
    p = p * w ** (1 / s['g']['gamma'])                      # before the grade: dark walls stay in the ink
    return T.grade(p, s['world'], **s['g']), s['world']


# ---------------------------------------------------------------- pictures that are not him
@lru_cache(6)
def clip(path, f):
    c = cv2.VideoCapture(path)
    c.set(cv2.CAP_PROP_POS_FRAMES, min(f, int(c.get(7)) - 1))
    return T.pic(c.read()[1])


# film frame 0 of each shot = this picture of the render; 4K needs exactly first .. first + length - 1
FIRST = dict(bust=4, lion=4, chair=0, king=0)


@lru_cache(6)
def shot3d(name, k):
    """picture of a 3D shot, k = frames since its cut; the clean linear file, finished > proxy. Glow of the lens here, grain only once, at the end"""
    import OpenEXR
    import trailer_sets as W
    f = FIRST[name] + k
    p = next(q for q in (f'{V2}/aura_sets/{name}/{sub}{f:05d}.exr' for sub in ('', 'proxy/')) if os.path.exists(q))
    c = {n: q.pixels for t in OpenEXR.File(p, separate_channels=True).parts for n, q in t.channels.items()}
    a = np.maximum(np.stack([c[x].astype(f3) for x in 'RGB'], -1), 0)
    h, w = a.shape[:2]
    q = cv2.resize(np.clip(a - .45, 0, 8.), (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    b = sum(g * cv2.GaussianBlur(q, (0, 0), r * w / 1920) for r, g in ((2.5, .10), (11, .06), (45, .035))) * f3((1.1, 1., .86))
    a = a + cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC)
    return np.ascontiguousarray(W.enc(W.tone(a))[..., ::-1].astype(f3))


@lru_cache(6)
def v2set(kind, f):
    L = sorted(glob.glob(f'{V2}/sets/{kind}/0*.png')) or sorted(glob.glob(f'{V1}/sets/{kind}/0*.png'))
    q = [int(os.path.basename(p)[:5]) for p in L]
    return T.pic(cv2.imread(L[int(np.argmin([abs(a - f) for a in q]))]))


@lru_cache(6)
def deal(name, k):
    L = sorted(glob.glob(f'{V2}/deals/{name}/0*.jpg'))
    return T.pic(cv2.imread(L[min(k, len(L) - 1)]))


def tone(p, mean):
    p = T.curve(p, **T.level(p, mean))
    return p * min(1., mean / max(1e-3, float(T.luma(p).mean())))


def place(src, S, z, at, px):
    """source point px (parts of the source) lies at `at` (parts of the frame); black outside"""
    h, w = src.shape[:2]
    M = f3([[z, 0, at[0] * S[1] - z * px[0] * w], [0, z, at[1] * S[0] - z * px[1] * h]])
    if z < .9:
        src = cv2.GaussianBlur(src, (0, 0), .42 * (1 / z - .6))
    return np.clip(cv2.warpAffine(src, M, S[::-1], flags=cv2.INTER_CUBIC), 0, 1)


AR = V2 + '/archive/'
OA = V1 + '/archive/'
AU = V2 + '/aura/'
# the chain: (film frames, source, first picture, pictures a film frame, middle, zoom, light). One word = one thought. Left to right or upward, one brightness
CHAIN = [(8, AU + 'horse_eye.mp4', 8, 2, (.47, .45), 1.55, .125), (6, AU + 'tower_night.mp4', 30, 2, (.345, .2), 2.55, .075),              # find it
         (6, AR + 'e1_handwheel.mp4', 0, 1, (.40, .5), 1.12, .12), (4, AU + 'sun_arch.mp4', 96, 6, (.62, .42), 1.25, .12), (4, AU + 'rocket_lift.mp4', 172, 6, (.62, .42), 1.7, .13),     # fund it
         (4, 'PEN', 842, 1, (.45, .80), 1.38, .13), (4, AR + 'e11_vault_key.mp4', 4, 1, (.45, .45), 1.2, .13), (4, 'SET shops', 14, 2, (.5, .55), 1.05, .12)]       # sign it


def chain(S, k, n):
    for m, src, f, st, fo, z, mean in CHAIN:
        if k < m:
            break
        k -= m
    if src == 'PEN':                                        # the pen from our own film "impossible", without its words
        p = T.pic(cv2.imread(f'{R}/pro_impossible/hero4k/finale/{f + st * k:05d}.jpg')[1490:2705])
    else:
        p = v2set(src[4:], f + st * k) if src.startswith('SET') else clip(src, f + st * k)
    p = T.cover(p, S, z * (1 + .006 * k), focus=fo)
    if 'rocket' in src:                                     # day for night: the sun beside the flame is held down
        p = p ** 2 * side(S, .24, .44, .46, .86)
    p = tone(p, mean)
    if 'sun_arch' in src:                                   # the one dark ember among the green
        return T.grade(p, 'heat', gain=.62, contrast=.35), 'heat'
    return T.grade(np.repeat(T.luma(p)[..., None], 3, 2), 'archive', contrast=.28), 'archive'


def crowd(S, k, n):
    """everyone: a dark stream, no single face to look at; slower than it was filmed"""
    p = T.cover(clip(AR + 'a1_crowd_stream.mp4', k * 15 // n), S, 1.45 * (1 + .03 * k / n), focus=(.5, .40))
    return T.grade(tone(T.blur(p, .0035 * S[0]), .070), 'archive', contrast=.25) * fall(S, (.5, .36), .18, .85, .93), 'archive'


def nought(S, k, n):
    return T.grade(T.cover(v2set('zero', 14 + 4 * k // n), S, 1.0 * (1 + .05 * k / n), focus=(.5, .54)), 'archive', contrast=.45, gain=.66, gamma=1.15) * fall(S, (.5, .44), .24, .66, .94), 'archive'


def made(name, world='archive', zoom=1., at=(.5, .5)):
    """one of the five pictures of light and stone; the render has its own glow"""
    def f(S, k, n):
        p = T.cover(shot3d(name, k), S, zoom * (1. + .02 * k / n), focus=at)
        return (T.grade(p, 'archive', gamma=1.06) if world == 'archive' else p), 'soft' if world == 'archive' else 'own'
    return f


# middle between his eyes and their distance, parts of the rendered picture, pictures 0 and 13; eyes: distance on the film at 1080
LION = dict(first=(958 / 1920, 436 / 1080, 264 / 1920), last=(958 / 1920, 432.5 / 1080, 270 / 1920), eyes=310)


def lion(S, k, n):
    """his eyes stand where Josh's eyes stood and will stand: he fills the picture as Josh does; the light comes down his forehead, the cold point in the eyes comes in picture 11"""
    p = shot3d('lion', k)
    x, y, d = np.array(LION['first']) + (np.array(LION['last']) - LION['first']) * (FIRST['lion'] + k) / 13
    return T.grade(place(p, S, LION['eyes'] * S[0] / 1080 / (d * p.shape[1]) * (1 + .015 * k / n), JOSH['lifts']['at'], (x, y)), 'archive', gain=.86, gamma=1.55), 'soft'


CHAIR = dict(x=.495, at=.70, z=1.06, y=.5)                  # where the chair stands in the render, where it stands in the film


def chair(S, k, n):
    """the empty chair on the right third; the dark hall goes on to the left"""
    p = shot3d('chair', k)
    z = S[1] / p.shape[1] * CHAIR['z'] * (1 + .02 * k / n)
    edge = CHAIR['at'] - CHAIR['x'] * z * p.shape[1] / S[1]                                  # left border of the render in the film
    return T.grade(place(p, S, z, (CHAIR['at'], .5), (CHAIR['x'], CHAIR['y'])) * side(S, edge + .005, edge + .20, 2, 3), 'archive', gamma=1.06), 'soft'


def shake(S, k, n):
    """a photograph: two sizes of the same hands, both moving"""
    p = clip(OA + 'buy_5_handshake.mp4', 6)
    z, fo = (1.10 * (1 + .05 * k / 20), (.46, .55)) if k < 20 else (1.95 * (1 + .05 * (k - 20) / 20), (.56, .40))
    return T.grade(tone(T.cover(p, S, z, focus=fo), .10), 'archive', contrast=.3) * side(S, -.1, .18, .52, .86, .05), 'archive'


def stairs(S, k, n):
    """his own walk up the stairs, every filmed picture"""
    p = T.pic(cv2.imread(f'{LF}/deal/stairs/{min(k, 49):05d}.jpg'))
    return T.grade(T.cover(p, S, 1.03 * (1 + .03 * k / n)), 'archive', gain=.90, gamma=2.3, contrast=.35) * fall(S, (.66, .28), .28, 1.05, .88), 'archive'


IRIS = (.5, .5)
EYE = ((.3029, .4926), (.2966, .4852), (.2680, .4778), (.2779, .4759))                       # middle of his iris in the four pictures, measured; its radius is 88 of 1080


def iris(S, k, n):
    """one eye; its middle stands at IRIS, the ring of light takes its place"""
    L = sorted(glob.glob(V1 + '/josh/eye/0*.png'))
    j = min(k // 3, 3)
    return T.grade(place(T.pic(cv2.imread(L[j])), S, 2.0 * S[0] / 1080 * (1 + .05 * k / n), IRIS, EYE[j]), 'archive', gain=.95, gamma=2.3, contrast=.45) * fall(S, IRIS, .22, .78, .93), 'archive'


ECL = dict(name='ecl_ring', f=(176, 3), mid=(.4988, .5030), r=.4555)                                # the real one; middle and radius in parts of its height
IR = 88 / 1080 * 2.0 * 1.05                                                     # radius of his iris on the film, in heights, at the end of `iris`


def ring(S, k, n):
    """the real eclipse: its disc stands exactly on the iris"""
    p = clip(AU + ECL['name'] + '.mp4', ECL['f'][0] + ECL['f'][1] * k)
    h, w = p.shape[:2]
    z = IR * S[0] / (ECL['r'] * h) * (1 + .03 * k / n)
    x, y = T.grid(h, w)
    d = np.hypot(x - (2 * ECL['mid'][0] - 1) * w / h, y - (2 * ECL['mid'][1] - 1)) / 2
    p = np.clip(p - .05, 0, 1) * (1 - T.smooth(d, ECL['r'] + .004, .497))[..., None]        # the filmed picture ends here, the glow of the lens goes on
    p = place(p, S, z, IRIS, ECL['mid'])
    x, y = T.grid(*S)
    out = T.smooth(np.hypot(x, y) / 2 / IR, .985, 1.01)[..., None]                          # the moon stays black
    return T.grade(p * 1.1 + out * (1.2 * T.blur(p, .02 * S[0]) + 2.2 * T.blur(p, .07 * S[0])), 'archive', gain=1.1, gamma=1.2), 'archive'


def outline(S, k, n):
    """he waits in front of the wall; very faint smoke lies over the room (the only place)"""
    p, w = him(S, k, 'waits', n)
    m = T.luma(T.cover(clip(AU + 'smoke_roll.mp4', 20 + k), S, 1.1, focus=(.4, .5)))
    x = T.grid(*S)[0] * S[0] / S[1]
    return p + (m * .042 * (1 - T.smooth(x, -.15, .12)))[..., None] * f3([.80, 1.05, .72]), w


def black(S, k, n):
    g = np.empty(S + (3,), f3)
    g[:] = T.INK * .6
    return g, None


def J(name):
    return lambda S, k, n: him(S, k, name, n)


ROME = dict(x=(.5029, .5042, .5052), y=.463, d=(.1292, .1333, .1355))                         # middle between the stone eyes and their distance in pictures 24, 48, 72


def rome(S, k, n):
    """the Roman with the hard brow: his eyes stand where Josh's stood in the last picture before, same distance, the light arrives"""
    s = JOSH['below']
    m = (400 - 390) - 1
    q = np.load(f"{R}/{s['take']}/face.npz")['p'][s['f'][0] + m // s['hold'], :, :2]
    a, b = (q[33] + q[133]) / 2, (q[362] + q[263]) / 2
    z = s['scale'] * (1 + s['push']) * S[0] / 1080
    at = [s['at'][i] + z * ((a + b)[i] / 2 - s['px'][i]) / S[1 - i] for i in (0, 1)]
    f = 32 + 7 * k
    p = clip(AU + 'marble_man.mp4', f)
    x, d = [float(np.interp(f, (24, 48, 72), ROME[c])) for c in 'xd']
    return T.grade(place(p, S, z * float(np.hypot(*(a - b))) / (d * p.shape[1]) * (1 + .01 * k / n), at, (x, ROME['y'])), 'archive', gain=.95, gamma=1.15, contrast=.25), 'archive'


STRIKE = ((.500, .400), (.530, .880)), ((.155, .250), (.335, .745))                          # main line of the lightning in its picture -> strongest vein of the marble behind him at 410


def strike(S, k, n):
    """one strike, four pictures, dying; its line is the vein of the next shot"""
    p = clip(AU + 'lightning_one.mp4', 20 + k)
    h, w = p.shape[:2]
    a, b = [complex(x * w, y * h) for x, y in STRIKE[0]]
    c, d = [complex(x * S[1], y * S[0]) for x, y in STRIKE[1]]
    m = (d - c) / (b - a)
    t = c - m * a
    y = (np.arange(h, dtype=f3) / h)[:, None, None]
    p = np.clip(np.repeat(T.luma(p)[..., None], 3, 2) * 1.08 - .08, 0, 1) * (1 - T.smooth(y, .80, .915))      # without the ground
    p = np.clip(cv2.warpAffine(p, f3([[m.real, -m.imag, t.real], [m.imag, m.real, t.imag]]), S[::-1], flags=cv2.INTER_CUBIC), 0, 1)
    return T.grade(p * (1., .82, .60, .40)[min(k, 3)], 'archive', gain=1.0, gamma=1.05), 'archive'


# first frame, what
SHOTS = [(0, J('bowed')), (60, crowd), (90, nought), (110, made('bust')), (130, outline), (150, black), (160, J('lifts')), (176, lion), (186, J('looks')), (200, chair), (220, chain),
         (260, made('king', 'own')), (290, black), (300, shake), (340, stairs), (390, J('below')), (400, rome), (406, strike), (410, J('veins')), (430, iris), (440, ring), (446, black), (450, J('sits')), (N, None)]

# ---------------------------------------------------------------- letters: small, they stand. first frame, last, lines, height of the capitals, x, y, align
TR = -.022
LOW = dict(x=.5, y=.885, align='c')                         # one place and one size for every small line (but the chair stands there, so "Buy one." has the dark beside it)
TYPE = [(66, 89, 'Everyone tells you to start a business.', .050, LOW), (142, 149, 'Or', .050, LOW), (204, 219, 'Buy one.', .050, dict(x=.24, y=.50, align='c')),
        (222, 233, 'Find it.', .050, LOW), (234, 247, 'Fund it.', .050, LOW), (248, 259, 'Sign it.', .050, LOW), (280, 289, 'Own it.', .050, LOW), (294, 299, 'Twice.', .070, dict(x=.5, y=.5, align='c')),
        (310, 339, 'DEAL one', 0, None), (350, 389, 'DEAL two', 0, None), (460, 507, 'Josh Li', .100, dict(x=.5, y=.90, align='c'))]


def block(S, which):
    """Deal one. / 100% / seller financed.: one piece, same place both times"""
    a = T.set_type(S, f'Deal {which}.', cap=.042, x=.915, y=.545, align='r', tr=TR)
    b = T.set_type(S, '100%', cap=.140, x=.918, y=.685, align='r', tr=-.035)
    c = T.set_type(S, 'seller financed.', cap=.042, x=.915, y=.825, align='r', tr=TR)
    return np.maximum.reduce([T.letters(S, w) for w in (a, b, c)])


@lru_cache(4)
def words(S, i):
    a, b, l, cap, at = TYPE[i]
    return block(S, l.split()[1]) if at is None else T.letters(S, T.set_type(S, l, cap=cap, tr=TR if cap < .1 else -.035, **at))


def draw(S, f):
    i = next(i for i in range(len(SHOTS)) if SHOTS[i + 1][0] > f)
    a, fn = SHOTS[i]
    n = SHOTS[i + 1][0] - a
    p, world = fn(S, f - a, n)
    if world:
        p = T.film(np.ascontiguousarray(p.astype(f3)), f, dict(soft='archive', own='amber').get(world, world), glow=.15 if world in ('soft', 'own') else .75, vig=.10, grain_=.62, soft=.45, lens=0, move=0)
    if f < 10:                                              # out of black: four frames nothing, then six
        p = p * float(T.smooth(np.array((f - 3) / 6.)))
    if f >= 490:                                            # the picture sinks: first the room, then he
        u = (f - 489) / 18.
        p = p * fall(S, (.5, .40), .30 * (1 - .6 * u), 1.0 - .55 * u, min(1., 1.3 * u)) * float(1 - T.smooth(np.array(u), .35, 1.))
    for j, t in enumerate(TYPE):
        if t[0] <= f <= t[1]:
            m = words(S, j)
            if f >= 490:
                m = m * float(1 - T.smooth(np.array((f - 489) / 18.), .25, .95))
            g = T.blur(m, .045 * S[0])                      # the picture gives way under small letters: they read at once
            p = p * (1 - f3([.82, .78, .90]) * (np.clip(2.6 * g, 0, 1) * T.smooth(T.blur(T.luma(p), .012 * S[0]), .05, .35))[..., None])       # dimmed light stays green
            p = T.ink(p, m, 'light', f)
    if f >= 488:                                            # no steps in the last black
        p = p + (np.random.default_rng(f).random(S + (1,), f3) - .5) * (1.6 / 255) * (p > .002)
    return np.clip(p, 0, 1)


BOARD = [6, 40, 76, 100, 122, 132, 146, 155, 160, 168, 174, 178, 184, 188, 198, 208, 224, 231, 237, 241, 245, 249, 253, 258, 264, 284, 296, 322, 345, 365, 388, 392, 399, 400, 403, 405, 406, 408, 410, 425, 436, 443, 458, 470, 488]


def main(a):
    if a[0] == 'take':
        take_all(a[1:])
    elif a[0] == 'still':
        for f in map(int, a[1:]):
            t = time.time()
            cv2.imwrite(f'{LF}/stills/f{f:03d}.png', T.out8(draw((1080, 1920), f)))
            print(f, f'{time.time() - t:.2f} s', flush=True)
    elif a[0] == 'board':
        P = []
        for f in [int(x) for x in a[1:]] or BOARD:
            p = cv2.resize(T.out8(draw((1080, 1920), f)), (400, 225), interpolation=cv2.INTER_AREA)
            cv2.putText(p, str(f), (6, 16), 0, .42, (70, 170, 255), 1, cv2.LINE_AA)
            P.append(p)
        P += [P[0] * 0] * (-len(P) % 4)
        cv2.imwrite(f'{LF}/board.jpg', np.vstack([np.hstack(P[i:i + 4]) for i in range(0, len(P), 4)]), [1, 92])
    elif a[0] in ('film', 'check'):
        h = int(a[2]) if len(a) > 2 else 1080 if a[0] == 'film' else 270
        S, t, L, q = (h, h * 16 // 9), time.time(), [], None
        if a[0] == 'film':
            q = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{S[1]}x{S[0]}', '-r', '24', '-i', '-'] + (['-i', a[3], '-c:a', 'aac', '-b:a', '320k', '-ar', '48000'] if len(a) > 3 else [])
                                 + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '14', '-threads', '2', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                                    '-color_trc', 'bt709', '-movflags', '+faststart', '-t', f'{N / 24:.4f}', a[1]], stdin=subprocess.PIPE)
        s = T.Strobe()
        for f in range(N):
            p = T.out8(draw(S, f))
            s.add(p)
            L.append(float((cv2.cvtColor(cv2.resize(p, (160, 90), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) < 40).mean()))
            if q:
                q.stdin.write(p.tobytes())
        if q:
            q.stdin.close()
            print('ffmpeg', q.wait())
        c = [x for x in s.report()['at']]                   # frames, 24 a second
        fl = 0
        for i, _ in c:
            v = [x for j, x in c if i <= j < i + 24]
            fl = max(fl, (sum(x != y for x, y in zip(v, v[1:])) + 1) // 2)
        print(f'{(time.time() - t) / N:.2f} s a frame; large light changes {c}; flashes a second {fl}; shots with less than half near black:', [SHOTS[i][0] for i in range(len(SHOTS) - 1) if np.mean(L[SHOTS[i][0]:SHOTS[i + 1][0]]) < .5])


if __name__ == '__main__':
    main(sys.argv[1:])
