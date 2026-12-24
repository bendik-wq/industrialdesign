"""Cover of a finished reel: one full-quality frame without caption, and its line in the marker lettering of the reels.
    python3 cover.py NAME T "LINE ONE|LINE TWO" OUT.jpg [y=300] [size=150] [x=540] [dim=.0] [hot=WORD]
y = top of the first line, size = height of a line, both on the 1080x1920 picture. The profile grid shows the middle 1080x1440 (y 240 to 1680): keep the words between 260 and 1640. hot = a word written in red; ink=dark = near-black letters for a bright daylight picture; dim = how much the picture behind the words is held back."""
import os, sys
import vert as V, cv2, numpy as np
import matte as L
M, F = V.M, V.F
name, T, text, out = sys.argv[1:5]; o = dict(y=300., size=150., x=540., dim=0., hot='', col='WH', ink='chalk'); o.update(a.split('=', 1) for a in sys.argv[5:]); T = float(T)
V.load(name); V.MUTE.append((-9., 1e9)); mt = L.Matte(); i = V._i(T); n0 = V.R['seg'][V.R['cl'][i]][0]; k = min(6, i - n0); f0 = V.R['fr'][i]; rd = L.reader(f0 - k, k + 1)
for j in range(k + 1): q = np.frombuffer(rd.stdout.read(L.W * L.H * 3), np.uint8).reshape(L.H, L.W, 3); m = mt(q)
im = V.frame(q, m, i / F, .5).copy(); rd.wait()
def write(im, text, y, size, x):
    """marker letters, white, on a soft shadow of their own so that they read over any drawing"""
    for ln in text.split('|'):
        words = ln.split(' '); P = []
        for w in words: a, off = M.lettering(w.upper(), 180); r = size * 1.36 / a.shape[0]; P.append((w, cv2.resize(a, None, fx=r, fy=r, interpolation=cv2.INTER_AREA if r < 1 else cv2.INTER_CUBIC)))
        gap = size * .30; tot = sum(p.shape[1] for _, p in P) + gap * (len(P) - 1); s = min(1., 960 / tot); cx = x - tot * s / 2
        for w, p in P:
            if s < 1: p = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            A = np.zeros(im.shape[:2], np.float32); yy, xx = int(y), int(round(cx)); h = min(p.shape[0], im.shape[0] - yy); wd = min(p.shape[1], im.shape[1] - xx); A[yy:yy + h, xx:xx + wd] = p[:h, :wd].astype(np.float32) / (255. if p.max() > 1.5 else 1.)
            sh = np.clip(cv2.GaussianBlur(A, (0, 0), size * .10) * 1.5, 0, .85)[..., None]; dk = o['ink'] == 'dark'; im = im * (1 - sh * (.7 if dk else 1)) + np.array([238., 238., 238.] if dk else [18., 13., 12.]) * sh * (.7 if dk else 1); col = np.array(M.RED if w.strip('?!.,').upper() == o['hot'].upper() and o['hot'] else (34, 28, 26) if dk else M.WH, float)
            im = im * (1 - A[..., None]) + col * A[..., None]; cx += p.shape[1] + gap * s
        y += size * 1.22 * max(s, .8)
    return im
im = im.astype(np.float32); d = float(o['dim'])
if d: g = np.clip(1 - np.abs(np.arange(1920) - float(o['y']) - float(o['size']) * .8 * (text.count('|') + 1)) / (float(o['size']) * 2.4), 0, 1)[:, None, None]; im = im * (1 - d * g)
cv2.imwrite(out, write(im, text, float(o['y']), float(o['size']), float(o['x'])).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
