"""Everything the reel "billy" needs from the footage, made once ($LF/room): the strokes he drew (ink.npz), the empty room with a clean board (plate.png, track.npz, stage.json), masks of all other writing (writing.npz), the real eraser as a thing of its own (eraser.npz).
    . env.sh billy; python3 ../../lab/marker.py track 0/1; python3 ../../lab/marker.py join; python3 marker_billy.py"""
import json, os, subprocess as sp, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../lab', HERE + '/..']; import marker as K, pv
LF, SRC = os.environ['LF'], os.environ['SRC']; F = pv.F; P = np.load(LF + '/room/board.npz')['P']; os.makedirs(LF + '/tmp/ff', exist_ok=True); W, H = 3840, 2160
def full(f):
    o = f'{LF}/tmp/ff/{f}.png'
    if not os.path.exists(o): sp.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{max(0, f / F - .004):.4f}', '-i', SRC, '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24', '-compression_level', '1', o], check=True)
    return cv2.imread(o)
def him(f): return cv2.resize(next(pv.frames(f / F, 1))[2], (W, H), interpolation=cv2.INTER_LINEAR)
def onto(im, f): """frame f -> the board where it stands in the reference frame"""; return cv2.warpAffine(im, np.float32(P[f]), (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
# ---- 1 the strokes, a few points along each in pixels of the reference frame 641
MAN = dict(head=[(2298, 364), (2262, 362), (2220, 380), (2180, 408), (2156, 442), (2150, 476), (2165, 495), (2195, 503), (2240, 496), (2300, 470), (2345, 440), (2363, 400), (2358, 373), (2336, 358), (2300, 353), (2276, 357)],
 hair=['dense', (2180, 385), (2187, 391), (2194, 395), (2199, 386), (2204, 370), (2208, 360), (2212, 357), (2217, 361), (2221, 371), (2226, 378), (2234, 374), (2241, 366), (2247, 356), (2253, 352), (2259, 355), (2264, 362), (2272, 361), (2284, 348), (2294, 339), (2305, 336), (2316, 341), (2324, 348), (2330, 357)],
 eyeL=[(2239, 423)], eyeR=[(2269, 412)], mouth=[(2191, 436), (2205, 462), (2225, 474), (2280, 447), (2333, 398)], body=[(2237, 487), (2243, 560), (2243, 650), (2240, 738)], arm=[(2151, 600), (2240, 588), (2349, 588)], legL=[(2241, 738), (2230, 752), (2162, 813)], legR=[(2232, 753), (2297, 817)])
MACHINE = dict(aL=[(2235, 843), (2180, 895), (2105, 985)], aR=[(2300, 865), (2350, 940), (2408, 1036)], ring=[(2153, 1013), (2130, 1008), (2060, 1012), (2000, 1050), (1970, 1110), (1985, 1163), (2045, 1182), (2110, 1160), (2152, 1100), (2160, 1066), (2156, 1038), (2140, 1019)],
 big=[(2066, 1040), (2050, 1075), (2033, 1108)], small=[(2033, 1108), (2078, 1137)], w1=[(2390, 1070), (2395, 1088), (2440, 1075), (2490, 1075), (2495, 1093)], w2=[(2383, 1126), (2386, 1152), (2425, 1137), (2478, 1137), (2482, 1158)], w3=[(2366, 1191), (2378, 1232), (2405, 1217), (2465, 1215), (2486, 1242)],
 bL=[(2122, 1229), (2180, 1300), (2234, 1363)], bR=[(2405, 1296), (2360, 1330), (2327, 1373)], tip=[(2207, 1381), (2240, 1450), (2262, 1463), (2354, 1427)], boxT=[(2151, 1515), (2280, 1508), (2400, 1518), (2473, 1536)], boxR=[(2473, 1540), (2443, 1640), (2434, 1745)],
 boxL=[(2140, 1527), (2135, 1650), (2145, 1745), (2170, 1752), (2310, 1741), (2430, 1748), (2469, 1757)], S=[(2324, 1546), (2280, 1541), (2243, 1549), (2290, 1600), (2316, 1635), (2290, 1658), (2252, 1655)], bar=[(2276, 1534), (2275, 1650), (2281, 1717)], name=('box', 2378, 214, 2712, 436))
WORDS = {1161: dict(k1=('box', 2560, 1290, 2990, 1520)), 2110: dict(zzz=('box', 2090, 950, 2366, 1030)), 2440: dict(hustler=('box', 2076, 380, 2560, 560))}
def ink():
    im = full(641); keep = np.ones((H, W), np.float32); keep[1750:, :2160] = 0; keep[:, :1660] = 0; I, _ = K.lift(im, {**MAN, **MACHINE}, keep); K.save(LF + '/room/ink.npz', I); print('strokes', len(I))
def words():
    I = {}
    for f, g in WORDS.items(): o, _ = K.lift(onto(full(f), f), g, cv2.warpAffine((cv2.dilate(him(f), np.ones((25, 25), np.uint8)) < .03).astype(np.float32), np.float32(P[f]), (W, H), flags=cv2.WARP_INVERSE_MAP)); I.update(o)
    K.save(LF + '/room/words.npz', I); print('words', list(I))
# ---- 2 all the other writing, take by take
TAKES = dict(a=((633, 1172), (825, 1161)), b=((1404, 1543), (1412, 1500)), c=((1592, 1800), (1680, 1888, 2110)), d=((1832, 2116), (1888, 2110)), e=((2148, 2390), (2200, 2300)), g=((2422, 2528), (2440, 2520)), h=((2560, 2652), (2440, 2632, 2650)))
def writing():
    o = {}
    for k, ((a, b), fs) in TAKES.items():
        m = np.zeros((1080, 1920), np.uint8)
        for f in fs: m = np.maximum(m, K.writing(full(f), P[f], him(f)))
        m[:, :800] = 0; m[:, 1530:] = 0; m[:52] = 0; o[k] = m; o[k + '_f'] = np.array((a, b))
    np.savez_compressed(LF + '/room/writing.npz', **o); print('writing', {k: round(float((v > 0).mean()), 3) for k, v in o.items() if k[-2:] != '_f'})
# ---- 3 the empty room: frame 223 shows nearly all of it
ERH = np.array([(2722, 1967), (2730, 1960), (2747, 1955), (2777, 1956), (2807, 1959), (2833, 1961), (2867, 1957), (2900, 1953), (2927, 1952), (2942, 1957), (2953, 1965), (2965, 1975), (2971, 1985), (2972, 1995), (2968, 2007), (2958, 2017), (2940, 2025), (2913, 2028), (2880, 2030), (2850, 2032), (2823, 2037), (2797, 2043), (2773, 2049), (2757, 2050), (2743, 2047), (2732, 2037), (2722, 2023), (2717, 2010), (2715, 1993), (2717, 1978)], float)      # the eraser in frame 1240
def plate():
    f = 223; im = onto(full(f), f).astype(np.float32); m = onto(np.repeat(him(f)[..., None], 3, 2), f)[..., 0]; other = onto(full(1240), 1240).astype(np.float32); g = lambda x0, y0, x1, y1, e: cv2.GaussianBlur(cv2.rectangle(np.zeros((H, W), np.float32), (x0 + e, y0 + e), (x1 - e, y1 - e), 1., -1), (0, 0), e / 2.2)
    w = g(2560, 1560, 3090, 1960, 40); q = cv2.resize(1 - np.minimum(1, w), (W // 8, H // 8)); fit = lambda a: cv2.GaussianBlur(cv2.resize(a, (W // 8, H // 8), interpolation=cv2.INTER_AREA) * q[..., None], (0, 0), 40) / (cv2.GaussianBlur(q, (0, 0), 40)[..., None] + 1e-4); r = cv2.resize(fit(im) / fit(other), (W, H)); im = im * (1 - w[..., None]) + other * r * w[..., None]        # the eraser goes: that corner comes from another take
    knob = onto(full(2440), 2440).astype(np.float32); w = g(1380, 1840, 1640, 2200, 24)[..., None]; im = im * (1 - w) + knob * w; m = m * (1 - w[..., 0])
    ink_ = np.zeros((1080, 1920), np.uint8); I = K.load(LF + '/room/ink.npz')
    for k in MAN: cv2.polylines(ink_, [np.round(I[k].c * 8).astype(np.int32)], False, 255, 12, cv2.LINE_AA, 4)
    ink_[205 // 2:445 // 2, 2370 // 2:2720 // 2] = 0; nm = K.writing(im.clip(0, 255).astype(np.uint8), np.eye(2, 3)); nm[:, :836] = 0; nm[:, 1506:] = 0; nm[:58] = 0; nm[1064:] = 0; ink_ = np.maximum(ink_, nm); hole = np.maximum(cv2.resize(ink_, (W, H)) / 255., (cv2.dilate(m, np.ones((31, 31), np.uint8)) > .02).astype(np.float32)); s = 8; wt = cv2.resize((cv2.dilate(hole, np.ones((9, 9), np.uint8)) < .05).astype(np.float32), (W // s, H // s), interpolation=cv2.INTER_AREA); wt[:, :60] *= 1; fs = cv2.resize(im * (cv2.dilate(hole, np.ones((9, 9), np.uint8)) < .05)[..., None], (W // s, H // s), interpolation=cv2.INTER_AREA); fl = np.zeros_like(fs); dn = np.zeros_like(wt)
    for sg in (1.4, 4, 12, 36, 110): b = cv2.GaussianBlur(wt, (0, 0), sg); c = cv2.GaussianBlur(fs, (0, 0), sg) / (b[..., None] + 1e-6); e = np.clip((b - .02) / .1, 0, 1) * (1 - dn); fl += c * e[..., None]; dn += e
    fl = cv2.resize(fl, (W, H), interpolation=cv2.INTER_CUBIC); a = cv2.GaussianBlur(hole, (0, 0), 1.5)[..., None]; im = (im * (1 - a) + fl * a).clip(0, 255).astype(np.uint8); cv2.imwrite(LF + '/room/board_clean.png', im)
    e = 40; cv2.imwrite(LF + '/room/plate.png', cv2.copyMakeBorder(im, e, e, e, e, cv2.BORDER_REPLICATE)); cv2.imwrite(LF + '/room/hole.png', np.zeros((H + 2 * e, W + 2 * e), np.uint8)); M = np.stack([np.linalg.inv(np.r_[p, [[0, 0, 1]]])[:2] for p in P]); M[:, :, 2] = (M[:, :, 2] + (M[:, :, :2] @ (1.5, 1.5)) - 1.5) / 4      # the room goes wherever the board goes, so nothing that is written on it ever slides
    np.savez(LF + '/room/track.npz', f=np.arange(len(P)), M=M, cut=np.array([0])); json.dump({'kind': 'plate', 'cw': W + 2 * e, 'ch': H + 2 * e, 'ox': e, 'oy': e, 'foc': 2900., 'lift': 1.}, open(LF + '/stage.json', 'w'), indent=1); print('plate')
    # the eraser: its picture, its outline, the shadow it throws on the board
    a = onto(full(1240), 1240); q = ERH @ np.linalg.inv(np.r_[P[1240], [[0, 0, 1]]])[:2, :2].T + np.linalg.inv(np.r_[P[1240], [[0, 0, 1]]])[:2, 2]; x0, y0, x1, y1 = 2540, 1850, 3040, 2150; al = np.zeros((y1 - y0, x1 - x0), np.uint8); d = q - q.mean(0); q = q + d / np.hypot(*d.T)[:, None] * .6; cv2.fillPoly(al, [np.round((q - (x0, y0)) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); c = a[y0:y1, x0:x1].astype(np.float32); T, bg = K.density(full(223)); b = onto(full(223), 223)[y0:y1, x0:x1].astype(np.float32); r = (c + 1) / (b + 1); far = cv2.GaussianBlur((cv2.dilate(al, np.ones((9, 9), np.uint8)) == 0).astype(np.float32), (0, 0), 3); base = np.median(r[:30].reshape(-1, 3), 0); sh = cv2.GaussianBlur((r / base) * far[..., None], (0, 0), 7) / (cv2.GaussianBlur(far, (0, 0), 7)[..., None] + 1e-3)
    e = np.minimum(1, np.minimum.reduce([*np.meshgrid(np.arange(x1 - x0), np.arange(y1 - y0)), *np.meshgrid(np.arange(x1 - x0)[::-1], np.arange(y1 - y0)[::-1])]) / 50.)[..., None]; sh = 1 - (1 - np.clip(sh, .3, 1.)) * e; np.savez_compressed(LF + '/room/eraser.npz', rgb=a[y0:y1, x0:x1], a=al, sh=np.round(sh * 250).astype(np.uint8), at=np.array(q.mean(0)), o=np.array((x0, y0))); print('eraser')
def top(n=1100):
    """the wall and the top edge of the board above the upper edge of the picture: the rail's own cross-section, seen complete at its left end, carried on along its straight edge"""
    im = cv2.imread(LF + '/room/board_clean.png').astype(np.float32); x = np.arange(W); wl, wr = im[2:14, 1480:1560].mean((0, 1)), im[20:60, 3180:3300].mean((0, 1)); u = np.clip((x - 1500) / 1700., 0, 1)[:, None]; wall = wl * (1 - u) + wr * u; col = np.repeat(cv2.GaussianBlur(im[2:10, :1540].mean(0)[None], (0, 0), 30), 1, 0)[0]; wall[:1540] = col; e = np.clip((x - 1400) / 140., 0, 1)[:, None]; wall[:1540] = col * (1 - e[:1540]) + wl * e[:1540]
    g = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); xs = np.arange(1640, 1900, 20); ys = [np.argmin(np.diff(cv2.GaussianBlur(g[:40, a:a + 12].mean(1)[:, None], (0, 0), 1.)[:, 0])) + .5 for a in xs]; k = np.polyfit(xs + 6, ys, 1); low = [np.argmin(np.diff(cv2.GaussianBlur(g[20:140, a:a + 12].mean(1)[:, None], (0, 0), 1.5)[:, 0])) + 20.5 for a in np.arange(1720, 3060, 40)]; kl = np.polyfit(np.arange(1720, 3060, 40) + 6, low, 1); print('rail: top edge', np.round(k, 4), 'at 2000 / 3100', np.round(np.polyval(k, (2000, 3100)), 1), 'lower edge', np.round(kl, 4), np.round(np.polyval(kl, (1600, 3100)), 1))
    ytop = np.polyval(kl, x) - (np.polyval(kl, 1700) - np.polyval(k, 1700)) * (1 + (x - 1700) * 1e-5); prof = im[:, 1660:1800].mean(1); y0 = np.polyval(k, 1730); out = np.repeat(wall[None], n, 0); yy = np.arange(-n, 0)[:, None] + .5; d = yy - ytop[None]; on = np.clip(d + .5, 0, 1) * ((x > 1588) & (x < 3122))[None]; row = np.stack([np.interp(np.clip(d, 0, 60), np.arange(0, 61), np.interp(np.arange(0, 61) + y0 + 1.5, np.arange(H), prof[:, c])) for c in range(3)], 2); seen = im[2:6].mean(0); want = np.stack([np.interp(np.clip(4 - ytop, 0, 60), np.arange(0, 61), np.interp(np.arange(0, 61) + y0 + 1.5, np.arange(H), prof[:, c])) for c in range(3)], 1); gain = cv2.GaussianBlur((seen / (want + 1))[None], (0, 0), 25)[0]; gain[:2000] = gain[2000]; row = row * np.clip(gain, .7, 1.3)[None]; out = out * (1 - on[..., None]) + row * on[..., None]; out[-1] = out[-1] * .5 + im[0] * .5; out += np.random.default_rng(3).normal(0, 1.2, out.shape[:2])[..., None]; cv2.imwrite(LF + '/room/top.png', out.clip(0, 255).astype(np.uint8)); np.save(LF + '/room/rail.npy', ytop)
def cap():
    """how low his real hand hangs over the board while he says "capped": for every frame 1204..1372 the lower edge of his cut-out in columns 40 px apart (NaN = nothing there)"""
    xs = np.arange(1960, 2520, 40); o = []
    for f, im, m in pv.frames(1204 / F, 168):
        row = []
        for x in xs: c = m[:470, x // 4 - 2:x // 4 + 3].mean(1) > .5; y = np.nonzero(c)[0]; row.append(4. * (y.max() + 1) if len(y) and y.max() < 466 else np.nan)
        o.append(row)
    np.savez(LF + '/room/cap.npz', x=xs, y=np.array(o), f0=1204); print('cap'); print(np.array(o)[::12, 3:10].round())
def pen(f0=1404, f1=1543):
    """where his white pen is in the first scene (cap, width, direction, length, in pixels of the footage). It has the colour of the board, so one frame alone often cannot tell. Every frame votes for every direction, then the smoothest way through all votes is taken: a pen turns slowly"""
    C0 = cv2.imread(LF + '/room/board_clean.png'); N = f1 - f0; TH = np.arange(0, 360, 4.); U = np.stack([np.cos(np.radians(TH)), np.sin(np.radians(TH))], 1); V = np.zeros((N, len(TH))); cap = np.full((N, 3), np.nan); Q = []
    for i, (f, im, m) in enumerate(pv.frames(f0 / F, N)):
        A = np.float32(P[f]).copy(); A[:, 2] /= 4; I = im.astype(np.float32); bd = cv2.warpAffine(cv2.resize(C0, (960, 540), interpolation=cv2.INTER_AREA), A, (960, 540), borderMode=cv2.BORDER_REPLICATE).astype(np.float32); free = cv2.dilate(m, np.ones((9, 9), np.uint8)) < .02; bd *= np.median(((I + 1) / (bd + 1))[free], 0); d = np.sqrt(((I - bd) ** 2).sum(2)); mx, mn = I.max(2), I.min(2); blue = cv2.morphologyEx(((I[..., 0] - I[..., 2] > 31) & (I[..., 0] > 80) & (mx - mn > 31)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); n, l, st, c = cv2.connectedComponentsWithStats(blue); k = [j for j in range(1, n) if 24 <= st[j, 4] <= 1500 and not (c[j][0] > 525 and c[j][1] < 180)]      # (not the blue drawing on the board)
        w = np.where((mx - mn < 40) & (mn > 128), np.where(d > 13, 1., np.where(m > .35, .55, 0.)), np.where(I[..., 2] - I[..., 0] > 24, .12, -.35)); Q.append(w)
        if k: j = max(k, key=lambda j: st[j, 4]); cap[i] = (*c[j], 1.16 * np.sqrt(st[j, 4]))
    ok = np.isfinite(cap[:, 0]); x = np.arange(N); from_ = cap.copy()
    for j in range(3): cap[:, j] = np.interp(x, x[ok], from_[ok, j])
    med = lambda v, r: np.array([np.median(v[max(0, i - r):i + r + 1]) for i in range(len(v))]); W = np.convolve(np.pad(med(cap[:, 2], 5), 4, 'edge'), np.ones(9) / 9, 'valid'); at = lambda w, x_, y_: w[np.clip(np.round(y_).astype(int), 0, 539), np.clip(np.round(x_).astype(int), 0, 959)]; r_, s_ = np.linspace(.6, 3.4, 15), np.linspace(-.3, .3, 5)
    for i in range(N):
        for t, u in enumerate(U): xx = cap[i, 0] + W[i] * (r_[:, None] * u[0] - s_[None] * u[1]); yy = cap[i, 1] + W[i] * (r_[:, None] * u[1] + s_[None] * u[0]); V[i, t] = at(Q[i], xx, yy).mean() if ok[i] else 0.
    D_ = np.abs((TH[:, None] - TH[None] + 180) % 360 - 180); cost = np.zeros_like(V); back = np.zeros(V.shape, int); cost[0] = -V[0]                       # the smoothest way through all votes
    for i in range(1, N): z = cost[i - 1][:, None] + .10 * (D_ / 12.) ** 2; back[i] = z.argmin(0); cost[i] = z.min(0) - V[i]
    way = np.zeros(N, int); way[-1] = cost[-1].argmin()
    for i in range(N - 1, 0, -1): way[i - 1] = back[i, way[i]]
    th = np.degrees(np.unwrap(np.radians(TH[way]))); th = np.convolve(np.pad(th, 2, 'edge'), np.ones(5) / 5, 'valid'); L = np.zeros(N); R_ = np.linspace(.6, 9., 85)
    for i in range(N): u = (np.cos(np.radians(th[i])), np.sin(np.radians(th[i]))); xx = cap[i, 0] + W[i] * (R_[:, None] * u[0] - s_[None] * u[1]); yy = cap[i, 1] + W[i] * (R_[:, None] * u[1] + s_[None] * u[0]); e = at(Q[i], xx, yy).mean(1) > .5; L[i] = R_[e].max() if e.any() else np.nan
    g = np.isfinite(L); L = np.interp(x, x[g], L[g]); L = med(np.minimum(L, 8.4), 4); L = np.convolve(np.pad(L, 2, 'edge'), np.ones(5) / 5, 'valid'); q = V[x, way]; np.savez(LF + '/room/pen.npz', f0=f0, x=cap[:, 0] * 4 + 1.5, y=cap[:, 1] * 4 + 1.5, w=W * 4, a=th, l=L * W * 4, sure=q, cap=ok)
    print('pen: cap seen in', int(ok.sum()), 'of', N, '| largest turn a frame', round(float(np.abs(np.diff(th)).max()), 1), '| votes', np.percentile(q, [5, 25, 50]).round(2)); O = []
    for i in range(0, N, 6):
        im = next(pv.frames((f0 + i) / F, 1))[1].copy(); u = np.array((np.cos(np.radians(th[i])), np.sin(np.radians(th[i])))); a_ = cap[i, :2]; b_ = a_ + u * L[i] * W[i]; v = np.array((-u[1], u[0])) * W[i] / 2; cv2.polylines(im, [np.round([a_ - v, b_ - v, b_ + v, a_ + v]).astype(np.int32)], True, (0, 0, 255) if ok[i] else (0, 160, 255), 1, cv2.LINE_AA); x0, y0 = int(np.clip(a_[0] - 120, 0, 720)), int(np.clip(a_[1] - 130, 0, 300)); z = im[y0:y0 + 240, x0:x0 + 240].copy(); cv2.putText(z, f'{i} {q[i]:.2f}', (4, 14), 0, .45, (0, 0, 255), 1); O.append(z)
    cv2.imwrite(LF + '/tmp/dh/pen.jpg', np.vstack([np.hstack(O[k:k + 12]) for k in range(0, 24, 12)]), [1, 90])
if __name__ == '__main__':
    for k in sys.argv[1:] or ('ink', 'words', 'writing', 'plate', 'top', 'cap', 'pen'): globals()[k]()
