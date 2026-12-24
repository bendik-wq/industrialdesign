"""Everything the reel "estate" needs from the footage, made once ($LF/room): his strokes (ink.npz), the empty board and room (board_clean.png, plate.png, track.npz, stage.json, top.png), masks of the writing that has to go (writing.npz).
    . env.sh estate; track the board (lab/marker.py track() with ref=440, then join); python3 popup_estate.py"""
import json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]; import marker_billy as Y                       # the same room: the same helpers (full, him, onto, top)
K, P, LF, W, H, full, him, onto = Y.K, Y.P, Y.LF, Y.W, Y.H, Y.full, Y.him, Y.onto
REF = 440
ST = dict(roofL=[(2252, 957), (2216, 990), (2180, 1022)], roofR=[(2252, 957), (2290, 992), (2330, 1026)], eave=[(2170, 1022), (2250, 1023), (2332, 1027)], wallL=[(2180, 1036), (2183, 1085), (2185, 1128)], wallR=[(2320, 1034), (2308, 1085), (2297, 1130)], base=[(2156, 1135), (2230, 1131), (2308, 1134)], down=[(2246, 1175), (2236, 1260), (2221, 1347)], under=[(2352, 1212), (2500, 1194), (2640, 1200), (2780, 1224), (2890, 1257)],
 arc=[(2078, 1448), (1900, 1400), (1780, 1290), (1800, 1180), (1900, 1110), (2080, 1076)], word=('box', 2366, 1096, 2890, 1200))
def hold(f, g=25): return onto(np.repeat((cv2.dilate(him(f), np.ones((g, g), np.uint8)) < .03).astype(np.float32)[..., None], 3, 2), f)[..., 0]
def ink(): I, _ = K.lift(onto(full(REF), REF), ST, hold(REF)); I.update(K.lift(onto(full(895), 895), dict(cf=('box', 2446, 1262, 2686, 1350), plus=('box', 2520, 1388, 2640, 1466), e=('box', 2462, 1498, 2638, 1632)), hold(895))[0]); K.save(LF + '/room/ink.npz', I); print('strokes', {k: round(v.L) for k, v in I.items()})
KEEP = dict(home=(2330, 1096, 2950, 1236), word=(2336, 1092, 2910, 1280), cfe=(2440, 1262, 2780, 1640)); ER = dict(up=(2560, 440, 3060, 1060), mid=(2560, 560, 3060, 1160), left=(1720, 110, 2120, 460), low=(2560, 1780, 3080, 2160))
TAKES = dict(c0=((1905, 2264), (2044, 2206, 2251), (), ('left',)), c1=((12, 286), (90, 160), ('home',), ('up',)), c2=((312, 669), (440, 480, 609), ('word',), ('mid',)), c3=((695, 919), (790, 860, 895), (), ('mid',)), c4=((945, 1088), (1032, 1068), (), ('mid',)), c5=((1124, 1342), (1239, 1295, 1339), (), ('mid',)), c6=((1368, 1726), (1372, 1470, 1500, 1596, 1640, 1722), (), ('low',)), c7=((1752, 1880), (1798, 1845, 1877), (), ('low',)))
def writing():
    o = {}
    for k, ((a, b), fs, keep, er) in TAKES.items():
        m = np.zeros((1080, 1920), np.uint8)
        for f in fs: m = np.maximum(m, K.writing(full(f), P[f], him(f), *((.962, 9) if k in ('c3', 'c4', 'c5') else (.945, 8) if k in ('c6', 'c7') else (.93, 7))))
        m[:, :812] = 0; m[:, 1530:] = 0; m[:52] = 0
        for z in keep: x0, y0, x1, y1 = KEEP[z]; m[y0 // 2:y1 // 2, x0 // 2:x1 // 2] = 0
        if er: e = np.zeros_like(m); x0, y0, x1, y1 = ER[er[0]]; f = fs[0] if k != 'c6' else 1372; im = onto(full(f), f); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1]; d = (g < 92).astype(np.uint8); n, l, s, _ = cv2.connectedComponentsWithStats(d); j = 1 + int(np.argmax(s[1:, 4])) if n > 1 else 0; bx = s[j]; o[k + '_er'] = np.array((x0 + bx[0], y0 + bx[1], x0 + bx[0] + bx[2], y0 + bx[1] + bx[3])); print(k, 'eraser', o[k + '_er']); z = o[k + '_er'] / 2; cv2.rectangle(e, (int(z[0]) - 48, int(z[1]) - 26), (int(z[2]) + 48, int(z[3]) + 60), 255, -1); m = np.maximum(m, e)
        o[k] = m; o[k + '_f'] = np.array((a, b))
    for k in ('c3', 'c4', 'c5'): cv2.ellipse(o[k], (1300, 725), (119, 120), 0, 0, 360, 255, 22); cv2.ellipse(o[k], (1290, 660), (112, 52), 0, 195, 350, 255, 20)      # the thin ring round his letters
    o['c6'] = o['c7'] = np.maximum(o['c6'], o['c7']); np.savez_compressed(LF + '/room/writing.npz', **o); print('writing', {k: round(float((v > 0).mean()), 3) for k, v in o.items() if '_' not in k})
def bare():
    """the empty room out of eight frames: wherever he is not, without ink, light matched to the first"""
    F_ = (440, 2044, 90, 1032, 2251, 1798, 2150, 1720); acc = np.zeros((H, W, 3), np.float32); wt = np.zeros((H, W), np.float32); first = None
    for f in F_:
        im = onto(full(f), f); k = hold(f, 41); T, bg = K.density(im, k); inn = np.zeros((H, W), np.float32); inn[70:, 1640:3050] = 1; ink_ = cv2.dilate(((T[..., 2] < .95) | (cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) < 95)).astype(np.uint8), np.ones((17, 17), np.uint8)).astype(np.float32) * inn; ink_ = cv2.GaussianBlur(ink_, (0, 0), 3)[..., None]; q = im * (1 - ink_) + bg * ink_; w = cv2.GaussianBlur(cv2.erode(k, np.ones((25, 25), np.uint8)), (0, 0), 14) * (k > .5)
        for t, v in zip(('left', 'mid', 'up', 'low'), (2044, 440, 90, 1720)):
            if f == v or (t == 'left' and f in (2251, 2150)) or (t == 'mid' and f == 1032) or (t == 'low' and f == 1798): x0, y0, x1, y1 = ER[t]; e = np.zeros((H, W), np.float32); cv2.rectangle(e, (x0, y0), (x1, y1), 1., -1); w = w * (1 - .97 * cv2.GaussianBlur(e, (0, 0), 30))
        if first is None: first = (q, w); g = np.ones(3)
        else: c = (first[1] > .8) & (w > .8); g = np.median(first[0][c][::97], 0) / np.median(q[c][::97], 0) if c.sum() > 4000 else np.ones(3)
        p = 1. if f == 440 else .06; acc += q * g * (w * p)[..., None]; wt += w * p
    s = 8; hole = wt < .01; fs = cv2.resize(acc, (W // s, H // s), interpolation=cv2.INTER_AREA); ws = cv2.resize(wt, (W // s, H // s), interpolation=cv2.INTER_AREA); fl = np.zeros_like(fs); dn = np.zeros_like(ws)
    for sg in (2, 6, 18, 50, 140): b = cv2.GaussianBlur(ws, (0, 0), sg); c = cv2.GaussianBlur(fs, (0, 0), sg) / (b[..., None] + 1e-6); e = np.clip((b - .001) / .01, 0, 1) * (1 - dn); fl += c * e[..., None]; dn += e
    fl = cv2.resize(fl, (W, H), interpolation=cv2.INTER_CUBIC); a = cv2.GaussianBlur((wt < .03).astype(np.float32), (0, 0), 6)[..., None]; im = acc / (wt[..., None] + 1e-6); im = (np.where(hole[..., None], fl, im) * (1 - a) + fl * a).clip(0, 255).astype(np.uint8); cv2.imwrite(LF + '/room/board_clean.png', im); print('never seen', round(float(hole.mean()), 3))
    x, y = np.meshgrid(np.linspace(0, 1, W // 8), np.linspace(0, 1, H // 8)); q = cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA).astype(np.float32); ok = (x < 1500 / W) & ~((x > 1380 / W) & (y > 1880 / H)); X = np.stack([x * 0 + 1, x, y, x * y, x * x, y * y, x ** 3], 2)             # the wall where he stood in front of it: smooth
    for _ in range(4): co = np.linalg.lstsq(X[ok], q[ok], rcond=None)[0]; r = (q - X @ co).mean(2); ok = ok & (r > np.percentile(r[ok], 25))
    fit = cv2.resize((X @ co).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) + np.random.default_rng(2).normal(0, 1.4, (H, W, 1)).astype(np.float32); k = np.clip((1552 - np.arange(W)) / 60., 0, 1)[None] * np.ones((H, 1)); k[1860:, 1370:] = 0; k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 12)[..., None]; im = (im * (1 - k) + fit * k).clip(0, 255).astype(np.uint8); cv2.imwrite(LF + '/room/board_clean.png', im)
    e = 40; cv2.imwrite(LF + '/room/plate.png', cv2.copyMakeBorder(im, e, e, e, e, cv2.BORDER_REPLICATE)); cv2.imwrite(LF + '/room/hole.png', np.zeros((H + 2 * e, W + 2 * e), np.uint8)); M = np.stack([np.linalg.inv(np.r_[p, [[0, 0, 1]]])[:2] for p in P]); M[:, :, 2] = (M[:, :, 2] + (M[:, :, :2] @ (1.5, 1.5)) - 1.5) / 4
    np.savez(LF + '/room/track.npz', f=np.arange(len(P)), M=M, cut=np.array([0])); json.dump({'kind': 'plate', 'cw': W + 2 * e, 'ch': H + 2 * e, 'ox': e, 'oy': e, 'foc': 2900., 'lift': 1.}, open(LF + '/stage.json', 'w'), indent=1)
def top():
    """the wall above his picture (from the neighbour's recipe), its colour matched column by column to the top edge of the picture"""
    Y.top(); im = cv2.imread(LF + '/room/board_clean.png').astype(np.float32); t = cv2.imread(LF + '/room/top.png').astype(np.float32); x = np.arange(W); ok = (x < 1540) | (x > 3150); want, have = im[3:16].mean(0), t[-26:-6].mean(0); d = want - have; d = np.stack([np.interp(x, x[ok], d[ok, k]) for k in range(3)], 1); d = cv2.GaussianBlur(d[None], (0, 0), 22)[0]; y = np.arange(len(t))[:, None]; rail = np.abs(t - np.median(t[:200], 0)).max(2) > 16; rail[:-60] = False; t = t + d[None] * (1 - cv2.GaussianBlur(rail.astype(np.float32), (0, 0), 1.2))[..., None]; cv2.imwrite(LF + '/room/top.png', t.clip(0, 255).astype(np.uint8)); print('wall matched', np.round(np.abs(d).max(0), 1))
def seam():
    """for every take: the colour of the wall at the upper edge of the live picture against the wall drawn above it, column by column, nothing of him in it"""
    import pv; t = cv2.resize(cv2.imread(LF + '/room/top.png')[-40:-4].astype(np.float32).mean(0)[None], (240, 1), interpolation=cv2.INTER_AREA)[0]; o = []; cx = np.arange(240) * 16 + 8
    for a, b in ((1909, 2261), (16, 283), (315, 666), (698, 791), (803, 916), (948, 1085), (1127, 1339), (1371, 1723), (1755, 1877)):
        A, M_ = [], []
        for f in np.linspace(a + 2, b - 3, 9).astype(int): _, im, m = next(pv.frames(f / pv.F, 1)); A.append(cv2.resize(im[1:6].astype(np.float32).mean(0)[None], (240, 1), interpolation=cv2.INTER_AREA)[0]); M_.append(cv2.resize(cv2.dilate(m[:14], np.ones((1, 41), np.uint8)).max(0)[None], (240, 1), interpolation=cv2.INTER_AREA)[0])
        A, M_ = np.array(A), np.array(M_); A[M_ > .03] = np.nan; import warnings; warnings.simplefilter('ignore'); q = np.nanmedian(A, 0); r = q / (t + 1e-3); ok = np.isfinite(q[:, 0]) & ((cx < 1530) | (cx > 3170)) & (np.abs(r - 1).max(1) < .22); r = np.stack([np.interp(cx, cx[ok], r[ok, k]) for k in range(3)], 1); r = cv2.GaussianBlur(np.pad(r, ((40, 40), (0, 0)), 'edge')[None], (0, 0), 9)[0][40:-40]; o.append(r); print(a, 'wall x', np.round(r[[20, 120, 220]].mean(1), 3))
    np.savez(LF + '/room/seam.npz', r=np.array(o, np.float32))
if __name__ == '__main__':
    for k in sys.argv[1:] or ('ink', 'writing', 'bare', 'top', 'seam'): globals()[k](); print(k, 'done', flush=True)
