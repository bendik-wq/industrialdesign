"""r_yt_intro3: "He lifts his head". 21.25 s, 510 frames, 24 fps, 16:9. About 30 shots, slow, dark, one man.
    . env.sh yt_intro3;  python3 r_yt_intro3.py take            cuts the needed frames of his takes out of the 4K files ($LF/josh)
                         python3 r_yt_intro3.py still F ..      | board | check | film OUT.mp4 [H] [WAV]
F = frame of the film. True 24 pictures a second; his filmed frames stand 2 film frames each (half speed, nothing interpolated).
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
# filmed frames chosen by looking: mouth shut or as good as shut, no blink in the middle, eyes not searching
JOSH = dict(
    bowed=dict(take='tsunami', f=(128, 142), back=True, hold=2, px=(1770, 905), at=(.56, .43), scale=.80, push=.05, world='archive', g=dict(gain=.90, gamma=2.2, contrast=.40), fall=((.57, .50), .33, .80, .90, .95)),
    waits=dict(take='unicorn', f=(1641, 1650), hold=2, px=(1745, 742), at=(.69, .48), scale=.80, push=.03, world='archive', g=dict(gain=.64, gamma=2.55, contrast=.30), fall=((.58, .50), .36, 1.15, .95, .72)),
    lifts=dict(take='tsunami', f=(160, 167), hold=2, px=(1790, 896), at=(.5, .455), scale=1.0, push=.012, world='real', g=dict(gain=.95, gamma=1.85, contrast=.40, sat=.66, tint=.5), fall=((.5, .44), .28, .92, .94, .95)),
    looks=dict(take='tsunami', f=(1635, 1641), hold=2, px=(1970, 821), at=(.5, .455), scale=1.50, push=.012, world='real', g=dict(gain=.95, gamma=1.85, contrast=.40, sat=.66, tint=.5), fall=((.5, .44), .36, 1.0, .94, .95)),
    below=dict(take='suit_up', f=(996, 1005), hold=2, px=(1845, 1030), at=(.50, .46), scale=1.02, push=.03, world='archive', g=dict(gain=.74, gamma=2.5, contrast=.35), fall=((.56, .36), .20, 1.05, .985, .85)),
    brow=dict(take='glory', f=(764, 773), hold=2, px=(1672, 838), at=(.5, .40), scale=.80, push=.03, world='archive', g=dict(gain=.86, gamma=2.1, contrast=.40), fall=((.5, .46), .30, .84, .97, 1.15)),
    veins=dict(take='wheel', f=(870, 879), hold=2, px=(1888, 866), at=(.56, .40), scale=.98, push=.03, world='archive', g=dict(gain=.86, gamma=2.3, contrast=.40), fall=((.44, .30), .36, .92, .96, .80)),
    sits=dict(take='tsunami', f=(449, 478), hold=2, px=(1957, 915), at=(.5, .34), scale=.74, push=.035, world='real', g=dict(gain=.94, gamma=1.90, contrast=.40, sat=.58, tint=.5), fall=((.5, .44), .24, .80, .96, .95)))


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
        hw, hh = 960 / s['scale'], 540 / s['scale']
        cx, cy = s['px'][0] + (.5 - s['at'][0]) * 2 * hw, s['px'][1] + (.5 - s['at'][1]) * 2 * hh
        x0, y0, x1, y1 = [int(v) for v in (max(0, cx - hw - 60), max(0, cy - hh - 60), min(3840, cx + hw + 60), min(2160, cy + hh + 60))]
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


def him(S, k, n, length):
    """k: film frame since the start of the shot"""
    s = JOSH[n]
    a, b = s['f']
    j = k // s['hold']
    if s.get('back'):                                       # there and back again: real pictures only, his mouth stays shut
        j = j if j <= b - a else max(0, 2 * (b - a) - j)
    i, (x0, y0) = filmed(n, min(a + j, b))
    z = s['scale'] * S[0] / 1080 * (1 + s['push'] * k / max(1, length - 1))
    if z < .98:                                             # fewer pixels than filmed: average first
        i = cv2.GaussianBlur(i, (0, 0), .42 * (1 / z - .6))
    M = f3([[z, 0, s['at'][0] * S[1] - z * (s['px'][0] - x0)], [0, z, s['at'][1] * S[0] - z * (s['px'][1] - y0)]])
    p = cv2.warpAffine(i.astype(f3) / 255, M, S[::-1], flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    p = np.clip(p, 0, 1) * fall(S, *s['fall']) ** (1 / s['g']['gamma'])           # before the grade: dark walls stay in the ink
    return T.grade(p, s['world'], **s['g']), s['world']


# ---------------------------------------------------------------- pictures that are not him
@lru_cache(6)
def clip(path, f):
    c = cv2.VideoCapture(path)
    c.set(cv2.CAP_PROP_POS_FRAMES, min(f, int(c.get(7)) - 1))
    return T.pic(c.read()[1])


@lru_cache(6)
def shot3d(name, f, n):
    """picture f of n of a 3D shot; until it is rendered the nearest still"""
    L = sorted(glob.glob(f'{V2}/aura_sets/{name}/0*.jpg'))
    if len(L) < 6:
        L = sorted(glob.glob(f'{V2}/aura_sets/{name}/stills/0*.jpg')) or L
        return T.pic(cv2.imread(L[min(len(L) - 1, int(len(L) * f / n))]))
    return T.pic(cv2.imread(L[min(f, len(L) - 1)]))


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
# the chain: (film frames, source, frame, middle, zoom). One movement, left to right or upward, one brightness
CHAIN = [(8, OA + 'buy_4_receiver_lift.mp4', 14, (.5, .5), 1.1), (6, AR + 'e7_find_cord.mp4', 6, (.6, .5), 1.1), (6, AR + 'e11_vault_key.mp4', 4, (.45, .45), 1.2), (4, 'SET vault', 2, (.5, .5), 1.05),
         (4, AR + 'e1_handwheel.mp4', 6, (.45, .5), 1.05), (4, AR + 'd1_switch.mp4', 8, (.5, .5), 1.05), (4, OA + 'hard_3_shutter_up.mp4', 10, (.5, .5), 1.05), (4, 'SET shops', 14, (.5, .55), 1.05)]


def chain(S, k, n):
    for m, src, f, fo, z in CHAIN:
        if k < m:
            break
        k -= m
    p = v2set(src[4:], f + 2 * k) if src.startswith('SET') else clip(src, f + k)
    return T.grade(tone(T.cover(p, S, z * (1 + .004 * k), focus=fo), .13), 'archive', contrast=.25), 'archive'


def crowd(S, k, n):
    p = clip(AR + 'a1_crowd_stream.mp4', k * 23 // n)
    return T.grade(tone(T.cover(p, S, 1.06 * (1 + .03 * k / n), focus=(.5, .45)), .115), 'archive', contrast=.2) * fall(S, (.5, .5), .35, 1.1, .7), 'archive'


def nought(S, k, n):
    return T.grade(T.cover(v2set('zero', 14 + 4 * k // n), S, 1.0 * (1 + .05 * k / n), focus=(.5, .54)), 'archive', contrast=.35, gain=.92, gamma=1.25), 'archive'


def made(name, world='archive', zoom=1., at=(.5, .5)):
    """one of the five pictures of light and stone; the render has its own glow"""
    def f(S, k, n):
        p = T.cover(shot3d(name, k, n), S, zoom * (1. + .02 * k / n), focus=at)
        return (T.grade(p, 'archive', gamma=1.06) if world == 'archive' else p), 'soft' if world == 'archive' else 'own'
    return f


LION = dict(px=(.497, .384), dist=.155)                     # middle between his eyes and their distance, parts of the rendered picture


def lion(S, k, n):
    """his eyes stand where Josh's eyes stood, at the same distance"""
    d = 226 * JOSH['lifts']['scale'] * S[0] / 1080
    p = shot3d('lion', k, n)
    x, y = T.grid(*p.shape[:2])
    p = p * (T.smooth(1 - np.abs(x) * p.shape[0] / p.shape[1], 0, .10) * T.smooth(1 - np.abs(y), 0, .05))[..., None]        # its black has no edge
    return T.grade(place(p, S, d / (LION['dist'] * p.shape[1]) * (1 + .012 * k / n), JOSH['lifts']['at'], LION['px']), 'archive', gamma=1.06), 'soft'


def shake(S, k, n):
    p = clip(OA + 'buy_5_handshake.mp4', 6)
    return T.grade(tone(T.cover(p, S, 1.10 * (1 + .05 * k / n), focus=(.40, .55)), .10), 'archive', contrast=.3) * fall(S, (.40, .5), .45, 1.1, .6), 'archive'


def stairs(S, k, n):
    return T.grade(T.cover(deal('deal2_stairs_up', k * 11 // n), S, 1.03 * (1 + .03 * k / n)), 'archive', gain=.90, gamma=2.3, contrast=.35) * fall(S, (.72, .30), .30, 1.1, .85), 'archive'


def glass(S, k, n):
    """his figure in the glass; the frame goes with him, so that he stands and the room passes"""
    q = 6 * k / max(1, n - 1)                               # the first seven pictures on disc (every second filmed one)
    x = float(np.interp(round(q), [0, 4, 6], [.587, .421, .354]))
    p = place(deal('deal2_through_glass', round(q)), S, 1.30 * S[0] / 1080 * (1 + .03 * k / n), (.34, .44), (x, .42))
    return T.grade(p * fall(S, (.36, .42), .26, 1.0, .9) ** .5, 'archive', gain=1.15, gamma=1.75, contrast=.35), 'archive'


IRIS = (.5, .5)


def iris(S, k, n):
    """one eye; its middle stands at IRIS, the ring of light takes its place"""
    L = sorted(glob.glob(V1 + '/josh/eye/0*.png'))
    p = T.pic(cv2.imread(L[min(k // 4, len(L) - 1)]))
    return T.grade(place(p, S, 2.0 * S[0] / 1080 * (1 + .05 * k / n), IRIS, EYE), 'archive', gain=.95, gamma=2.3, contrast=.45) * fall(S, IRIS, .22, .78, .93), 'archive'


EYE = (.2955, .4925)


def ring(S, k, n):
    """stand-in for the eclipse: black disc, thin ring of light where the iris was"""
    h, w = S
    x, y = T.grid(h, w)
    a = w / h
    d = np.hypot(x - (2 * IRIS[0] - 1) * a, y - (2 * IRIS[1] - 1)) - .35
    g = np.where(d > 0, np.exp(-np.maximum(d, 0) / .016) * .95 + .16 * np.exp(-np.maximum(d, 0) / .16), 0) * (.55 + .45 * np.clip((x - y) / 1.2, -1, 1))
    return T.grade(np.repeat(g[..., None].astype(f3), 3, 2), 'archive'), 'archive'


def black(S, k, n):
    g = np.empty(S + (3,), f3)
    g[:] = T.INK * .6
    return g, None


def J(name):
    return lambda S, k, n: him(S, k, name, n)


# first frame, what
SHOTS = [(0, J('bowed')), (60, crowd), (90, nought), (110, made('bust')), (130, J('waits')), (150, black), (160, J('lifts')), (176, lion), (186, J('looks')), (200, made('chair')), (220, chain),
         (260, made('king', 'own')), (290, black), (300, shake), (340, stairs), (370, glass), (390, J('below')), (410, J('veins')), (430, iris), (440, ring), (446, black), (450, J('sits')), (N, None)]

# ---------------------------------------------------------------- letters: small, they stand. first frame, last, lines, height of the capitals, x, y, align
TR = -.022
LOW = dict(x=.5, y=.885, align='c')
DEAL = dict(x=.90, align='r')
TYPE = [(66, 89, 'Everyone tells you to start a business.', .050, LOW), (142, 149, 'Or', .050, dict(x=.16, y=.885, align='l')), (204, 219, 'Buy one.', .055, dict(x=.70, y=.50, align='c')),
        (222, 231, 'Find it.', .055, LOW), (232, 249, 'Fund it.', .055, LOW), (250, 259, 'Sign it.', .055, LOW), (280, 289, 'Own it.', .055, dict(x=.28, y=.30, align='c')), (294, 299, 'Twice.', .070, dict(x=.5, y=.5, align='c')),
        (310, 339, 'DEAL one', 0, None), (350, 389, 'DEAL two', 0, None), (460, 507, 'Josh Li', .120, dict(x=.5, y=.80, align='c'))]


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
            p = p * (1 - .80 * np.clip(2.6 * g, 0, 1) * T.smooth(T.blur(T.luma(p), .012 * S[0]), .05, .35))[..., None]
            p = T.ink(p, m, 'light', f)
    return np.clip(p, 0, 1)


BOARD = [6, 40, 76, 100, 122, 132, 146, 155, 160, 174, 182, 192, 208, 224, 231, 237, 241, 245, 249, 253, 258, 264, 284, 296, 322, 345, 380, 400, 420, 436, 443, 470]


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
