"""Flat pictures of real walls for ../../lab/real_door.py: he is gone, twigs are gone, perspective is gone.
    python3 real_door_flat.py NAME ...           -> $LF/sims/rd_NAME.npz: tex (one clean picture), u0 v1 k (where it lies on the wall, pixels per unit), o x up n (the plane in the solved world), nudge (small step per frame that puts it exactly on the real thing)
    python3 real_door_flat.py show NAME OUT.jpg  the flat picture, and its outline drawn on 12 frames: it must sit still
Needs solve.py. The walls of this reel stand in real_door_walls.py ($LF/walls.json, same form, adds to them or replaces them while you try):
    ref = a frame, poly = outline of flat wall in it (source px), org = the source pixel that becomes (0, 0), box = (u0, v0, u1, v1) in units, k = pixels per unit, use = frames to collect from, range = frames it is needed in, up = True (wall) / False (ceiling, ground), q = which value of all frames wins (.5 middle, .7 = the brighter ones, twigs drop out), mirror = u about which the place is symmetric (fills what nobody saw)"""
import json, os, subprocess as sp, sys
os.environ['VERT'] = '1'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/..', HERE + '/../../reels_motion', HERE + '/../../lab', HERE]
import cv2, numpy as np
import pv, world
LF = os.environ['LF']; W = world.get(); F = pv.F
from real_door_walls import WALLS
if os.path.exists(LF + '/walls.json'): WALLS = {**WALLS, **json.load(open(LF + '/walls.json'))}
def full(f): return np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-ss', str((f - .3) / F if f > 0 else 0), '-i', LF + '/clean.mp4', '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(2160, 3840, 3)
def front_cam(name):
    """from here on the camera is the one measured on that front (real_door_pose.py): front point (u, 0, v)"""
    d = np.load(f'{LF}/sims/rd_cam_{name}.npz'); f0 = int(d['f0']); W.cam = lambda f: (d['Q'][int(np.clip(f - f0, 0, len(d['Q']) - 1))], d['q'][int(np.clip(f - f0, 0, len(d['Q']) - 1))], W.K[W.runs[f]])
def plane(p):
    if 'cam' in p: front_cam(p['cam']); return np.zeros(3), np.array((1., 0, 0)), np.array((0, 0, 1.)), np.array((0, -1., 0))
    pl = W.wall(0, p['poly'], f=p['ref'], tol=p.get('tol', .3), level=p.get('up', True)); o = W.pick(0, p['org'], pl, f=p['ref']); x = np.asarray(p['x'], float) if 'x' in p else pl.x
    if p.get('up', True) is False: x = pl.x if 'x' not in p else x; pl = world.Plane(o, pl.n, x)
    print(p['name'], f'{pl.count if hasattr(pl, "count") else "?"} solved points on it', 'normal', np.round(pl.n, 3)); return (o, -pl.x, -pl.up, pl.n) if p.get('flip') else (o, pl.x, pl.up, pl.n)
def grid(p, k): u0, v0, u1, v1 = p['box']; return np.meshgrid(u0 + (np.arange(int((u1 - u0) * k)) + .5) / k, v1 - (np.arange(int((v1 - v0) * k)) + .5) / k)
def look(im, m, f, X, sh, dx=(0, 0)):
    q, y = W.src(0, X, f); z = im.shape[1] / 3840; q = ((q + dx) * z - .5).reshape(*sh, 2).astype(np.float32); a = cv2.remap(im, q[..., 0], q[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); g = m.shape[1] / im.shape[1]; h, w = im.shape[:2]
    ok = (q[..., 0] > 4) & (q[..., 0] < w - 5) & (q[..., 1] > 4) & (q[..., 1] < h - 5) & (y.reshape(sh) > .3); return a, ok & (cv2.remap(m, q[..., 0] * g, q[..., 1] * g, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=1) < .02)
fat = lambda m, r=9: cv2.dilate(np.float32(m > .02), np.ones((r, r), np.uint8))
def shift(A, B, ok):
    """how far picture B lies from A (px), only where ok; both grey float"""
    if ok.sum() < 900: return None
    gx, gy = cv2.Sobel(A, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(A, cv2.CV_32F, 0, 1, ksize=3) / 8; d = np.zeros(2); h, w = A.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for _ in range(14):
        b = cv2.remap(B, xx + np.float32(d[0]), yy + np.float32(d[1]), cv2.INTER_LINEAR); e = b - A; e = e - np.median(e[ok]); s = 1.5 * np.median(np.abs(e[ok])) + .8; wt = ok / (1 + (e / s) ** 2); H = np.array([[(wt * gx * gx).sum(), (wt * gx * gy).sum()], [(wt * gx * gy).sum(), (wt * gy * gy).sum()]]); g = np.array([(wt * gx * e).sum(), (wt * gy * e).sum()])
        if np.linalg.cond(H) > 60: H += np.eye(2) * np.trace(H) * .02
        st = np.linalg.solve(H + 1e-3 * np.eye(2), g); d -= st
        if np.abs(st).max() < .01: break
    return d if np.abs(d).max() < 14 else None
def heal(t, cnt, k):
    """where a filled hole begins there must be no seam: a band along its edge gets the calm tone of its surroundings"""
    h = np.uint8(cnt == 0)
    if not h.any(): return t
    n = int(.36 * k) | 1; band = cv2.dilate(h, np.ones((n, n), np.uint8)) & (1 - cv2.erode(h, np.ones((n, n), np.uint8))); s = t.astype(np.float32); w = np.float32(1 - band); f = lambda a: cv2.GaussianBlur(a, (0, 0), .4 * k); c = f(s * w[..., None]) / np.maximum(f(w), 1e-3)[..., None]; g = cv2.GaussianBlur(np.float32(band), (0, 0), .08 * k)[..., None]; return (s * (1 - g) + c * g).clip(0, 255).astype(np.uint8)
def run(name):
    p = dict(WALLS[name], name=name); o, x, up, n = plane(p); k = float(p['k']); U, V = grid(p, k); X = o + U[..., None] * x + V[..., None] * up; X = X.reshape(-1, 3); L = []; gr = lambda a: cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (0, 0), 1.6).astype(np.float32); R0 = None
    for f in [p['ref']] + [f for f in p['use'] if f != p['ref']]:
        im = full(f); m = fat(next(pv.frames(f / F, 1))[2]); d = np.zeros(2)
        for it in range(3):                                                  # put each picture exactly on the first one
            a, ok = look(im, m, f, X, U.shape, d)
            if R0 is None: break
            both = ok & R0[1]
            if both.sum() < 4000: break
            z = max(1, int(max(both.shape) / 900)); s = shift(R0[0][::z, ::z], gr(a)[::z, ::z], both[::z, ::z])
            if s is None or np.abs(s).max() * z < .4: break
            Xc = X.reshape(*U.shape, 3); i, j = np.array(np.nonzero(both)).mean(1).astype(int); q, _ = W.src(0, np.stack([Xc[i, j], Xc[i, j] + x / k, Xc[i, j] - up / k]), f); d = d + (q[1] - q[0]) * s[0] * z + (q[2] - q[0]) * s[1] * z
        a = a.astype(np.float32)
        if R0 is None: R0 = [gr(a.astype(np.uint8)), ok]; mean = a[ok].mean(0)
        else:
            both = ok & R0[1]
            if both.sum() > 4000: a *= np.median(np.stack([R0[2][both]]), 1) / np.median(a[both], 0) if len(R0) > 2 else 1.
            new = ok & ~R0[1]; R0[0][new] = gr(a.clip(0, 255).astype(np.uint8))[new]; R0[1] = R0[1] | ok
        if len(R0) < 3: R0.append(a.copy())
        else: R0[2][new] = a[new]
        L.append(np.where(ok[..., None], a, np.nan).astype(np.float16)); print(f, 'seen', round(float(ok.mean()), 2), 'moved', np.round(d, 1), flush=True)
    L = np.stack(L); cnt = np.isfinite(L[..., 0]).sum(0); out = np.zeros((*U.shape, 3), np.float32)
    for r in range(0, len(out), 128): out[r:r + 128] = np.nan_to_num(np.nanquantile(L[:, r:r + 128].astype(np.float32), p.get('q', .5), axis=0))
    ok = cnt > 0
    if 'mirror' in p:                                                       # the place is built symmetric: what was hidden is taken from the other side
        c = p['mirror']; mx = np.float32((2 * c - U - p['box'][0]) * k - .5); my = np.float32((p['box'][3] - V) * k - .5); few = cnt < p.get('few', 1); r = cv2.remap(out, mx, my, cv2.INTER_LINEAR); rk = cv2.remap(np.float32(ok & ~few), mx, my, cv2.INTER_LINEAR) > .98; g = cv2.GaussianBlur(np.float32(few & rk), (0, 0), 6)[..., None]; g = np.where((few & rk)[..., None], 1., g); out = np.where((rk[..., None]), out * (1 - g) + r * g, out); ok = ok | rk
    if (~ok).any(): sm = cv2.resize(out, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA).clip(0, 255).astype(np.uint8); hole = cv2.dilate(np.uint8(cv2.resize(np.float32(~ok), sm.shape[1::-1], interpolation=cv2.INTER_AREA) > .01), np.ones((5, 5), np.uint8)); fl = cv2.resize(cv2.inpaint(sm, hole, 5, cv2.INPAINT_TELEA), out.shape[1::-1], interpolation=cv2.INTER_CUBIC).astype(np.float32); g = cv2.GaussianBlur(cv2.dilate(np.float32(~ok), np.ones((9, 9))), (0, 0), 4)[..., None]; out = out * (1 - g) + fl * g
    tex = heal(out.clip(0, 255).astype(np.uint8), cnt, k); a, b = p['range']; nd = np.full((b - a, 2), np.nan); z = max(1., k * max(p['box'][2] - p['box'][0], p['box'][3] - p['box'][1]) / 420); U2, V2 = grid(p, k / z); X2 = (o + U2[..., None] * x + V2[..., None] * up).reshape(-1, 3); T2 = gr(cv2.resize(tex, U2.shape[::-1], interpolation=cv2.INTER_AREA))
    for f, im, m in pv.frames(a / F, b - a):
        A, k_ = look(im, fat(m, 13), f, X2, U2.shape); s = shift(T2, gr(A), k_ & (np.arange(k_.shape[0])[:, None] > 3))
        if s is None: continue
        i, j = np.array(np.nonzero(k_)).mean(1).astype(int); Xc = X2.reshape(*U2.shape, 3)[i, j]; q, _ = W.src(0, np.stack([Xc, Xc + x * z / k, Xc - up * z / k]), f); nd[f - a] = (q[1] - q[0]) * s[0] + (q[2] - q[0]) * s[1]
    good = np.isfinite(nd[:, 0]); print(name, 'nudge known in', round(float(good.mean()), 2), 'of the frames, size', np.round(np.nanmedian(np.abs(nd), 0), 2), 'px of 3840')
    if good.any(): t = np.arange(b - a); nd = np.stack([np.interp(t, t[good], cv2.medianBlur(np.float32(nd[good, i])[:, None], 5)[:, 0]) for i in (0, 1)], 1); w_ = np.exp(-np.arange(-6, 7) ** 2 / 8.); w_ /= w_.sum(); nd = np.stack([np.convolve(np.pad(nd[:, i], 6, 'edge'), w_, 'valid') for i in (0, 1)], 1)
    else: nd = np.zeros((b - a, 2))
    np.savez_compressed(f'{LF}/sims/rd_{name}.npz', tex=tex, u0=p['box'][0], v1=p['box'][3], k=k, o=o, x=x, up=up, n=n, nudge=nd, f0=a, cnt=cnt.astype(np.uint8))
if __name__ == '__main__':
    if sys.argv[1] == 'show':
        name, out = sys.argv[2:4]; p = WALLS[name]; d = np.load(f'{LF}/sims/rd_{name}.npz'); u0, v0, u1, v1 = p.get('door', p['box']); I = []; a, b = p['range']
        for f in np.linspace(a, b - 1, 12).astype(int):
            im = next(pv.frames(int(f) / F, 1))[1].copy(); Q = lambda P_: ((W.src(0, d['o'] + np.array([u * d['x'] + v * d['up'] for u, v in P_]), int(f))[0] + d['nudge'][f - a]) / 4 * 16).astype(np.int32); cv2.polylines(im, [Q([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])], True, (0, 0, 255), 1, cv2.LINE_AA, 4); [cv2.polylines(im, [Q([(u, v0), (u, v1)])], False, (0, 200, 0), 1, cv2.LINE_AA, 4) for u in np.linspace(u0, u1, 5)[1:-1]]; cv2.putText(im, str(f), (6, 26), 0, .8, (0, 0, 255), 2); I.append(cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA))
        A = np.vstack([np.hstack(I[i:i + 4]) for i in range(0, 12, 4)]); t = d['tex']; t = cv2.resize(t, None, fx=A.shape[0] / t.shape[0], fy=A.shape[0] / t.shape[0], interpolation=cv2.INTER_AREA); cv2.imwrite(out, np.hstack([A, t]), [1, 88])
    else: [run(n) for n in sys.argv[1:]]
