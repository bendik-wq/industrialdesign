"""The real red pipes of the garage, frame by frame, as straight lines in source pixels: y = a x + b. Red pixels outside him, lines voted by all of them, steadied over time -> $LF/sims/if_pipes.npz: P = exit sign x, y, thin pipe's y at the sign, its slope, seen; D = the thick diagonal pipe (slope, y at 0, votes); C = left edge of the white pillar (from 900 to 950); E = the pipe of the last scene (its y at x = 298 and at x = 1548).
    python3 inflate_pipes.py [show OUT.jpg]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/..']
import cv2, numpy as np, pv
LF = os.environ['LF']; A0, A1 = 884, 1706
PILLAR = {900: 3210, 908: 3020, 916: 2843, 924: 2680, 932: 2621, 941: 2611}         # source frame: where the pillar's left edge stands, read off the pictures
def red(im): x = im.astype(np.float32); d = x[..., 2] - np.maximum(x[..., 0], x[..., 1]); return np.clip((d - 16) / 16, 0, 1) * np.clip((x[..., 2] - 46) / 20, 0, 1)
def lines(k, lo, hi, xm):
    """the straight line with the most red on it, slope between lo and hi, looked for left of xm"""
    y, x = np.nonzero(k[:, :xm] > .5); best = (0, 0, 0)
    if len(x) < 40: return best
    if len(x) > 5000: i = np.random.default_rng(1).choice(len(x), 5000, replace=False); x, y = x[i], y[i]
    for a in np.linspace(lo, hi, 61):
        b = y - a * x; h = np.bincount(np.clip(np.round(b / 3).astype(int) + 200, 0, 899), minlength=900).astype(float); h = np.convolve(h, (1, 1, 1), 'same'); j = int(h.argmax()); s = h[j] * (1 + .0 * a); best = max(best, (s, a, (j - 200) * 3.))
    s, a, b = best
    for w in (7, 4, 3): i = np.abs(y - a * x - b) < w; a, b = np.polyfit(x[i], y[i], 1) if i.sum() > 30 else (a, b)
    i = np.abs(y - a * x - b) < 12; return float(i.sum()), float(a), float(b)
def sign(im, m):
    """the green exit sign: the one thing in this garage that can be found in every picture -> its middle and width, source pixels"""
    x = im.astype(np.float32); g = np.minimum(x[..., 1], x[..., 0] + 25) - x[..., 2]; k = np.uint8((g > 45) & (x[..., 1] > 110) & (cv2.dilate(m, np.ones((5, 5))) < .05)); k[330:] = 0; n, lb, st, ce = cv2.connectedComponentsWithStats(k); j = [i for i in range(1, n) if 60 < st[i, 4] < 1800 and 1.2 < st[i, 2] / max(1, st[i, 3]) < 4.5]
    if not j: return (np.nan,) * 3
    i = max(j, key=lambda i: st[i, 4]); return ce[i][0] * 4, ce[i][1] * 4, st[i, 2] * 4.
LAST = {1609: (-300, 640, 420), 1630: (298, 640, 398), 1637: (298, 693, 398), 1644: (298, 483, 420), 1651: (298, 372, 510), 1656: (298, 315, 494), 1661: (298, 348, 568), 1668: (298, 336, 672), 1678: (298, 305, 766), 1690: (298, 320, 800)}      # the pipe he walks home on, read off the pictures: source frame -> (x, y there, y 1250 px further right)
THIN = {1478: (0, 575, 775), 1484: (298, 587, 784), 1505: (298, 588, 788), 1520: (298, 595, 764), 1535: (298, 650, 821), 1550: (298, 705, 868), 1562: (298, 754, 920), 1574: (298, 838, 966), 1586: (298, 870, 959), 1598: (298, 921, 971)}      # the thin pipe while he lands on it, read off the pictures in the same way
def last_pipe(k, f, KEY):
    fk = sorted(KEY); y0, y1 = (float(np.interp(f, fk, [KEY[q][j] for q in fk])) / 4 for j in (1, 2)); x = np.arange(75, 380, 3); best = (0., y0, y1)
    for st, rg in ((6, 24), (2, 8), (1, 3)):
        _, a0, b0 = best
        for a in np.arange(a0 - rg, a0 + rg + .1, st):
            for b in np.arange(b0 - rg, b0 + rg + .1, st): y = np.round(a + (b - a) * (x - 74.5) / 312.5).astype(int); ok = (y > 1) & (y < 538); v = float((k[y[ok], x[ok]] + .5 * k[y[ok] - 1, x[ok]] + .5 * k[y[ok] + 1, x[ok]]).sum()) - .02 * (abs(a - y0) + abs(b - y1)); best = max(best, (v, a, b))
    return (best[1] * 4, best[2] * 4) if best[0] > 14 else (np.nan, np.nan)
def steady(v, sg=1.1):
    v = np.array(v, float); x = np.arange(len(v)); ok = np.isfinite(v)
    if ok.sum() < 4: return v
    v = np.interp(x, x[ok], v[ok]); m = np.array([np.median(v[max(0, i - 3):i + 4]) for i in x]); v = np.where(np.abs(v - m) > 30, m, v); k = np.exp(-.5 * (np.arange(-5, 6) / sg) ** 2); return np.convolve(np.pad(v, 5, 'edge'), k / k.sum(), 'valid')
if __name__ == '__main__':
    n = A1 - A0; S = np.full((n, 3), np.nan); L = np.full((n, 3), np.nan); D = np.full((n, 4), np.nan); E = np.full((n, 2), np.nan); G = np.full((n, 2), np.nan); I = []; vis = {}
    for f, im, m in pv.frames(A0 / pv.F, n):
        q = f - A0; S[q] = sign(im, m); k = red(im) * (cv2.dilate(m, np.ones((9, 9))) < .05); k[420:] = 0
        if np.isfinite(S[q, 0]) and f < 1590:                                # the thin pipe runs a good arm above the sign
            sx, sy = S[q, :2] / 4; y, x = np.nonzero(k > .4); best = (0,)
            for a in np.linspace(.06, .26, 41): b = y - a * (x - sx); far = 236 if f < 960 else 170; i = (b > sy - far) & (b < sy - 84); h = np.convolve(np.bincount(np.round((b[i] - sy + far) / 2).astype(int), minlength=80), (1, 1, 1), 'same') if i.any() else np.zeros(80); j = int(h.argmax()); best = max(best, (int(h[j]), a, sy - far + 2 * j))
            if best[0] > 60: _, a, b0 = best; i = np.abs(y - a * (x - sx) - b0) < 6; a, b0 = np.polyfit(x[i] - sx, y[i], 1); L[q] = (b0 * 4, a, best[0])
        s, a, b = lines(k, -.62, -.10, 960); D[q] = (a, b * 4, s, 0)
        if f >= 1625 or 1478 <= f <= 1600: x_ = im.astype(np.float32); e_ = last_pipe(np.clip((x_[..., 2] - np.maximum(x_[..., 0], x_[..., 1]) - 8) / 14, 0, 1) * (m < .1), f, LAST if f >= 1625 else THIN); (E if f >= 1625 else G)[q] = e_
        if q % 17 == 0 and f > 985: vis[f] = im.copy()
    i = np.arange(1478 - A0, 1601 - A0); g0, g1 = steady(G[i, 0], 1.4), steady(G[i, 1], 1.4); sx = steady(S[:, 0])[i]; sl = (g1 - g0) / 1250; w = np.clip((np.arange(len(i)) - 0) / 8, 0, 1); L0, L1 = steady(L[:, 0]), steady(L[:, 1], 2.); L[i, 0] = (1 - w) * L0[i] + w * (g0 + sl * (sx - 298)); L[i, 1] = (1 - w) * L1[i] + w * sl; print('landing pipe seen in', int(np.isfinite(G[i, 0]).sum()), 'of', len(i))
    fk, xk = zip(*PILLAR.items()); C = np.full(n, np.nan)                     # the left edge of the white pillar: dark to bright, looked for next to the marks
    for f, im, m in pv.frames(896 / pv.F, 60):
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); g[cv2.dilate(m, np.ones((9, 9))) > .05] = np.nan; x0 = float(np.interp(f, fk, xk)) / 4
        with np.errstate(all='ignore'): r = np.nanmean(g[165:225], 0)
        a, b = int(x0 - 16), int(min(950, x0 + 17)); d = np.array([np.nanmean(r[x + 1:x + 6]) - np.nanmean(r[x - 5:x]) if a > 6 else np.nan for x in range(a, b)]); C[f - A0] = (a + int(np.nanargmax(d))) * 4 if np.isfinite(d).any() and np.nanmax(d) > 14 else np.nan
    C[0], C[-1] = PILLAR[900] + 200, PILLAR[941]; C = steady(C, 1.6); print('pillar', [int(C[f - A0]) for f in PILLAR])
    P = np.c_[steady(S[:, 0]), steady(S[:, 1]), steady(L[:, 0]), steady(L[:, 1], 2.), np.isfinite(S[:, 0]) & np.isfinite(L[:, 0])]; np.savez_compressed(LF + '/sims/if_pipes.npz', P=P, D=D, C=C, E=np.c_[steady(E[:, 0], 1.6), steady(E[:, 1], 1.6)], a0=A0); print('last pipe seen in', int(np.isfinite(E[:, 0]).sum())); print('sign and thin pipe seen in', int(P[:, 4].sum()), 'pictures')
    if len(sys.argv) > 2:
        for f, im in vis.items():
            sx, sy, b, a, ok = P[f - A0]; [cv2.line(im, (0, int((b - a * sx) / 4) + d), (959, int((b + a * (3836 - sx)) / 4) + d), (0, 255, 255), 1, cv2.LINE_AA) for d in (0,)]; cv2.circle(im, (int(sx / 4), int(sy / 4)), 6, (0, 255, 0), 1); a, b, s_, _ = D[f - A0]; cv2.line(im, (0, int(b / 4)), (959, int(a * 959 + b / 4)), (255, 200, 0), 1, cv2.LINE_AA); f >= 1625 and cv2.line(im, (75, int(E[f - A0, 0] / 4) if np.isfinite(E[f - A0, 0]) else 0), (387, int(E[f - A0, 1] / 4) if np.isfinite(E[f - A0, 0]) else 0), (0, 255, 0), 1, cv2.LINE_AA); cv2.putText(im, f'{f} {int(ok)}', (8, 30), 0, .9, (0, 255, 0), 2); I.append(cv2.resize(im, (384, 216)))
        I += [I[0] * 0] * (-len(I) % 7); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[i:i + 7]) for i in range(0, len(I), 7)]))
