"""r_yt_intro: hard channel intro, 5.5 s, 16:9, 24 fps on twos (132 frames = 66 drawings), cuts on a grid of 12 frames.
    . env.sh yt_intro;  python3 r_yt_intro.py board | still D D .. | film OUT.mp4 [H] [WAV] | check
H = height (1080 draft, 2160 master). Look and type: lab/trailer_look.py. Pictures: $LF/sets (3D, numbered in film frames),
$LF/archive (public domain), $LF/josh (cut-outs). Everything slams so that it LANDS on the grid: start two drawings before it.

 drawing  0-11  door bursts open; "Don't" stands from the start, "start" lands on frame 12; letters turn dark in the light
         12-17  "a business." stands still, four archive pictures of one brightness change behind it
         18-23  black; "Buy" small; slams to full size on frame 44
         24-35  "Buy one." as letters in the boardroom, hard push; last three drawings: hands that close a deal
         36-47  Josh opens in tiles as a pale negative, one red drawing, real; portraits; eye
         48-65  "Josh Li", small push on frame 108, then calm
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

LF = os.environ['LF']
SETS = os.environ.get('SETS', LF + '/sets')                # another folder for stand-ins
N = 66
cv2.setNumThreads(int(os.environ.get('OMP_NUM_THREADS', 1)))
f3 = np.float32

# archive: clip, its frame, drawings it stands, point of the picture that stays in the middle, zoom
ARCH = [('hard_3_shutter_up', 16, 2, (.5, .5), 1.05), ('hard_1_lamp_alone', 30, 1, (.5, .5), 1.05), ('hard_5_desk_worker', 20, 1, (.5, .55), 1.05), ('hard_6_girder_climb', 22, 2, (.58, .42), 1.4)]
HANDS = [('buy_2_dial_finger', 29, 1, (.55, .5), 1.05), ('buy_5_handshake', 20, 1, (.5, .5), 1.2), ('buy_6_key', 30, 1, (.5, .5), 1.05)]
STAND = (1.12, .04, 1.48)                                   # him before the wall: middle, crown, height (the microphone stays below the frame)
BRAND = dict(reveal=(1779, 1580, 1856, 1632))                  # x0 y0 x1 y1 in the 4K picture: maker's mark on the clip microphone, in case it is ever seen


# ---------------------------------------------------------------- pictures
@lru_cache(4)
def sheet(kind, f):
    """picture of a set at film frame f, the nearest one there is"""
    L = sorted(glob.glob(f'{SETS}/{kind}/0*.png'))
    n = [int(os.path.basename(p)[:5]) for p in L]
    return T.pic(cv2.imread(L[int(np.argmin([abs(a - f) for a in n]))]))


@lru_cache(2)
def man(f):
    p = f'{SETS}/door/mask/{f:05d}.png'
    if not os.path.exists(p):
        return np.float32(0)
    m = cv2.imread(p)[..., 1]
    n = 2 * round(m.shape[0] / 180) + 1                      # a little inside, or his outline would shine
    return T.blur(cv2.erode(m, np.ones((n, n), np.uint8)).astype(f3) / 255, m.shape[0] / 540)[..., None]


def arch(table, k, size, world, mean, **kw):
    """drawing k of a quick row of archive pictures, all brought to the same mean luminance"""
    i = 0
    while k >= table[i][2]:
        k -= table[i][2]
        i += 1
    clip, f, _, focus, zoom = table[i]
    c = cv2.VideoCapture(f'{LF}/archive/{clip}.mp4')
    c.set(cv2.CAP_PROP_POS_FRAMES, f + 2 * k)
    p = T.cover(T.pic(c.read()[1]), size, zoom * (1 + .02 * k), focus=focus)
    p = T.curve(p, **T.level(p, mean))
    return T.grade(p * min(1., mean / float(T.luma(p).mean())), world, **kw)


@lru_cache(8)
def josh(who, k=0):
    """cut-out, cropped to him (the crop of the first picture, so that he does not jump)"""
    L = sorted(glob.glob(f'{LF}/josh/{who}/0*.png'))
    a = cv2.imread(L[0], -1)[..., 3]
    x, y, w, h = cv2.boundingRect(np.uint8(a > 20))
    y = max(0, y - 20)
    i = cv2.imread(L[min(k, len(L) - 1)], -1)[:-30]           # the lowest rows of the cut-outs are not clean
    if who in BRAND:                                   # no brands in the picture: only the mark goes, the microphone stays
        a, b, c, d = BRAND[who]
        q = np.ascontiguousarray(i[b:d, a:c, :3])
        i[b:d, a:c, :3] = cv2.inpaint(q, cv2.dilate(np.uint8(q.min(2) > 58), np.ones((7, 7), np.uint8)), 4, cv2.INPAINT_TELEA)
    i = i[y:, max(0, x - 40):x + w + 40]
    return i[:np.nonzero(i[..., 3].max(1) > 128)[0].max() - 3]


def person(ground, who, cx, top, height, z=1., k=0, grade_=None):
    """him before a ground. cx: middle of the cut-out, top: crown of his head, height of the cut-out, all in frame
    heights; z: growth about the middle of the frame"""
    j = josh(who, k)
    if grade_:
        j = np.dstack([T.grade(j[..., :3], 'real', **grade_), j[..., 3].astype(f3) / 255]).astype(f3)
    return T.put(ground, j, .889 + (cx - .889) * z, .5 + (top + height / 2 - .5) * z, height * z)


# ---------------------------------------------------------------- the six beats: drawing d -> finished picture
def door(S, d):
    g = sheet('door', 2 * d)
    g = g * (1 + .8 * man(2 * d) * T.smooth(T.luma(g), .13, .28)[..., None])        # only the edge of light on the collar, he stays a silhouette
    g = T.cover(g, S, 1.03 + .003 * d, focus=(.50, .5))
    g = T.film(T.grade(g, 'archive', contrast=.5, gain=1.10, gamma=1.08, keep=.04), d)
    w = T.set_type(S, "Don’t start", fill=.86, x=.5, y=.68, align='c')
    pv = (S[1] * .5, S[0] * .68)
    a = T.slam_type(S, w[:1], d + 2, 'l', travel=.5, pivot=pv)
    b = T.slam_type(S, w[1:], d - 4, 'r', travel=.5, pivot=pv)
    return T.ink(g, a if b is None else np.maximum(a, b), 'auto', d, wide=.012)


def business(S, d):
    g = T.film(arch(ARCH, d - 12, S, 'archive', .15 if d < 16 else .13), d)
    return T.ink(g, T.letters(S, T.set_type(S, 'a business.', fill=.86, x=.5, y=.40, align='c')), 'light', d)


def buy(S, d):
    k = d - 18
    g = np.empty(S + (3,), f3)
    g[:] = T.INK
    big = T.set_type(S, 'Buy', fill=.90, x=.5, y=.46, align='c')
    pv = (S[1] * .5, S[0] * .5)
    if k < 3:
        m = T.letters(S, big, .125 * T.push(k, .05), pivot=pv)
    else:
        m = T.slam_type(S, big, k - 3, 'z', small=.125, pivot=pv, table=(.42, 1.))
    return T.ink(g, m, 'light', d)


def room(S, d):
    k = d - 24
    if k >= 9:
        return T.film(arch(HANDS, k - 9, S, 'archive', .28 if k == 9 else .20), d)          # cold: a warm key would look like gold
    p = T.cover(sheet('table', 2 * d), S, 1. if k < 6 else 1.32, focus=(.5, .47 if k < 6 else .56))          # frame 60: one hard step nearer
    return T.film(T.grade(p, 'real', gain=1.10, gamma=.80 if k < 6 else .96, contrast=.10, tint=0., sat=1.25), d, 'amber', thr=.76, vig=.30)


def wall_scene(S, k):
    """him before the wall with his own shadow, as it would be photographed"""
    h, w = S
    z = T.push(k, .05)
    wall = T.lit_wall(S)
    _, m = person(np.zeros((h, w, 3), f3), 'reveal', *STAND, z, 1 + k)
    p = T.over(wall, wall * f3((.30, .42, .22)), T.wall_shadow(S, m, .27) * .9)
    return person(p, 'reveal', *STAND, z, 1 + k)


def face(S, d, who, cx, top, height, ground, z=1., k=0):
    p, _ = person(ground, who, cx, top, height, z, k, dict(gain=.95, gamma=1.2, contrast=.35))
    return T.film(p, d, 'real', grain_=.75)


def reveal(S, d):
    k = d - 36
    black = np.empty(S + (3,), f3)
    black[:] = T.INK
    if k < 5:
        p, m = wall_scene(S, k)
        p = T.film(T.grade(p, 'negative', mask=m), d, 'negative', grain_=.8)
        return T.tiles_open(black, p, k, starts=(0, 0, 1, 1, 1, 2, 2, 2, 2)) if k < 4 else p
    if k == 5:
        p, m = wall_scene(S, k)
        return T.film(T.grade(p, 'heat', mask=m, contrast=.3), d, 'heat', grain_=.8)
    if k == 6:
        g = T.flat(S, T.rgb(28, 104, 76), .72, 1.2, (-.55, -.1))
        _, m = person(g, 'reveal', *STAND, 1, 1 + k)
        g = g * (1 - .62 * T.wall_shadow(S, m, .27))[..., None]
        return face(S, d, 'reveal', *STAND, g, 1, 1 + k)
    if k == 7:                                              # nearer with every picture
        return face(S, d, 'portrait_cafe', .74, .14, 1.12, T.flat(S, T.rgb(112, 38, 22), .85, 1.25, (.75, -.2)), 1, 3)
    if k == 8:
        return face(S, d, 'portrait_side', 1.05, -.02, 1.42, T.flat(S, T.rgb(12, 60, 45), .7, 1.2, (-.8, -.1)), 1, 3)
    if k == 9:
        return face(S, d, 'portrait_side', 1.022, -.345, 2.7, T.flat(S, T.rgb(122, 68, 26), .85, 1.25, (-.9, -.2)), 1, 5)
    raw = cv2.imread(sorted(glob.glob(f'{LF}/josh/eye/0*.png'))[k - 10])
    p = T.cover(raw, S, 1.14 * (1 + .012 * (k - 10)), focus=(.45, .5))
    return T.film(T.grade(p, 'real', gain=1.04, gamma=1.16, contrast=.3), d, 'real', grain_=.8, vig=.28)


def name(S, d):
    k = d - 48
    z = 1 + .030 * T.slam(k - 6, (.7, 1.))[0] + .0016 * max(0, k - 7) / 2
    g = T.flat(S, T.DEEP * 1.12, .42, 1.3, (.35, 0))
    p, m = person(g, 'reveal', 1.30, .03, 1.62, z, 1 + abs((k + 10) % 16 - 8), dict(gain=.95, gamma=1.2, contrast=.35))
    p = T.film(p, d, 'flat', grain_=.75 if k < 8 else .6, move=.5 if k < 8 else .2)
    w = T.set_type(S, ['Josh', 'Li'], cap=.325, x=.052, y=.5, lead=1.2)
    t = T.slam_type(S, w, k, 'l', travel=.24, table=(.8, 1.), rate=0., pivot=(S[1] * .5, S[0] * .5))
    if z > 1 and k > 1:
        t = T.letters(S, w, z, pivot=(S[1] * .5, S[0] * .5))
    return T.ink(p, t * (1 - m), 'light', d)


BEATS = ((12, door), (18, business), (24, buy), (36, room), (48, reveal), (N, name))


def draw(S, d):
    return next(f for e, f in BEATS if d < e)(S, d)


def main(a):
    if a[0] == 'still':
        for d in map(int, a[1:]):
            t = time.time()
            cv2.imwrite(f'{LF}/stills/d{d:02d}.png', T.out8(draw((1080, 1920), d)))
            print(d, f'{time.time() - t:.2f} s', flush=True)
    elif a[0] in ('board', 'all'):
        D = [int(x) for x in a[1:]] or ([1, 4, 11, 14, 19, 23, 28, 34, 37, 41, 44, 60] if a[0] == 'board' else range(N))
        P = [cv2.resize(T.out8(draw((540, 960), d)), (640, 360), interpolation=cv2.INTER_AREA) for d in D]
        c = 3 if a[0] == 'board' else 6
        P = [cv2.copyMakeBorder(p, 0, 8, 0, 8, cv2.BORDER_CONSTANT, value=(40, 40, 40)) for p in P]
        while len(P) % c:
            P.append(P[0] * 0)
        cv2.imwrite(f'{LF}/stills/{a[0]}.jpg', np.vstack([np.hstack(P[i:i + c]) for i in range(0, len(P), c)]), [1, 92])
    elif a[0] == 'check':
        s = T.Strobe()
        for d in range(N):
            s.add(T.out8(draw((270, 480), d)))
        print(s.report(), 'share of the picture that changes:', s.shares())
    elif a[0] == 'film':
        h = int(a[2]) if len(a) > 2 else 1080
        S, t, s = (h, h * 16 // 9), time.time(), T.Strobe()
        q = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{S[1]}x{S[0]}', '-r', '24', '-i', '-']
                             + (['-i', a[3], '-c:a', 'aac', '-b:a', '256k', '-ar', '48000'] if len(a) > 3 else [])
                             + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', *(('-b:v', '64M', '-maxrate', '90M', '-bufsize', '90M') if h > 1200 else ('-b:v', '22M', '-maxrate', '34M', '-bufsize', '34M')), '-threads', os.environ.get('OMP_NUM_THREADS', '2'), '-pix_fmt', 'yuv420p',
                                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-t', '5.5', a[1]], stdin=subprocess.PIPE)
        for d in range(N):
            p = T.out8(draw(S, d))
            s.add(p)
            for _ in range(T.TWO):
                q.stdin.write(p.tobytes())
        q.stdin.close()
        print('ffmpeg', q.wait(), f'{(time.time() - t) / N:.2f} s a drawing', s.report())


if __name__ == '__main__':
    main(sys.argv[1:])
