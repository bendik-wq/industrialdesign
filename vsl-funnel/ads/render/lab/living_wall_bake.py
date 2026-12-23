"""living_wall, part 1: from footage to a flat, sharp wall and the road network that is already in it. Runs once per place (about 3 minutes); used by longform/sims/living_wall_NAME.py
    gather(ref, frames, zone)    the same wall out of many frames, laid on each other to half a pixel (a flat wall seen by a turning camera is one 3x3 matrix), middle value: no noise, nobody in front   -> $LF/room/wall.png, wall_n.png
    plane(hor, ver, o, c)        how the wall stands in space, from its own level and upright edges
    bake(name, ...)              the wall laid flat, slabs he hides filled from their mirror image, the lamps' veil taken off, lines found, cut into branches at the crossings   -> $LF/sims/lw_NAME.npz"""
import math, os, subprocess as sp, sys, warnings
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE + '/../longform',) if p not in sys.path]
import cv2, numpy as np
cv2.setNumThreads(1); LF, F = os.environ.get('LF', '.'), 24000 / 1001; PPU = 100      # atlas pixels per unit
PAD = (400, 200, 900, 200)                                                # how far the wall is continued left, above, right and below the reference frame
def gather(ref, frames, zone, most=7):
    """zone = outline of the wall in pixels of the reference frame of the plate (platebuild). Frames near the reference count first, the others only fill what is still missing"""
    import pv; M = np.load(LF + '/room/track.npz')['M']; SRC = os.environ['SRC']; W, H = 3840 + PAD[0] + PAD[2], 2160 + PAD[1] + PAD[3]; S = np.array([[1, 0, PAD[0]], [0, 1, PAD[1]], [0, 0, 1.]]); sift, bf = cv2.SIFT_create(6000, contrastThreshold=.006), cv2.BFMatcher()
    def grab(f): r = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{max(0, f / F - .004):.4f}', '-i', SRC, '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout; m = next(iter(pv.frames(f / F, 1)))[2]; him = np.uint8(cv2.dilate(np.uint8(m > .02), np.ones((21, 21), np.uint8)) == 0); him[:2] = him[-2:] = 0; him[:, :2] = him[:, -2:] = 0; return np.frombuffer(r, np.uint8).reshape(2160, 3840, 3), cv2.resize(him, (3840, 2160), interpolation=cv2.INTER_NEAREST) * 255
    def feat(im, ok, f): T = np.vstack([M[f], [0, 0, 1]]).copy(); T[:2, 2] *= 4; P = np.linalg.inv(T) @ np.c_[np.array(zone, float), np.ones(len(zone))].T; k = np.zeros(ok.shape, np.uint8); cv2.fillPoly(k, [np.int32((P[:2] / P[2]).T)], 255); g = cv2.createCLAHE(3., (8, 8)).apply(cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); q, d = sift.detectAndCompute(g, cv2.resize(k & ok, None, fx=.5, fy=.5, interpolation=cv2.INTER_NEAREST)); return np.float32([a.pt for a in q]) * 2 + .5, d
    im, ok = grab(ref); k0, d0 = feat(im, ok, ref); lay = lambda im, ok, X: np.dstack([cv2.warpPerspective(im, S @ X, (W, H), flags=cv2.INTER_CUBIC), cv2.warpPerspective(ok, S @ X, (W, H), flags=cv2.INTER_NEAREST)]); L = [(0., lay(im, ok, np.eye(3)))]
    for f in frames: im, ok = grab(f); k, d = feat(im, ok, f); g = [a for a, b in bf.knnMatch(d, d0, k=2) if a.distance < .75 * b.distance]; A, B = np.float32([k[z.queryIdx] for z in g]), np.float32([k0[z.trainIdx] for z in g]); X, i = cv2.findHomography(A, B, cv2.RANSAC, 3., maxIters=5000, confidence=.9999); e = np.hypot(*(cv2.perspectiveTransform(A[None], X)[0] - B).T)[i[:, 0] > 0]; L.append((float(np.median(e)), lay(im, ok, X))); print('frame', f, 'lies on the reference to', round(L[-1][0], 2), 'px', flush=True)
    L = [q for _, q in sorted(L, key=lambda z: z[0])]; b = L[0]; s = 8; lo = lambda z, k: (cv2.GaussianBlur(cv2.resize(z[..., :3].astype(np.float32) * k[..., None], (W // s, H // s), interpolation=cv2.INTER_AREA), (0, 0), 22), cv2.GaussianBlur(cv2.resize(k.astype(np.float32), (W // s, H // s), interpolation=cv2.INTER_AREA), (0, 0), 22)); G = []
    for z in L: k = (z[..., 3] > 0) & (b[..., 3] > 0) & (z[..., :3].max(2) < 235) & (b[..., :3].max(2) < 235); p, w = lo(b, k); q, _ = lo(z, k); m = float(np.median((p.sum(2) / (q.sum(2) + 1e-3))[w > .3])); G.append(np.clip(cv2.GaussianBlur(np.float32(np.where(w[..., None] > .02, p / (q + 1e-3), m)), (0, 0), 6), .7, 1.4))
    out, n = np.zeros((H, W, 3), np.uint8), np.zeros((H, W), np.uint8); warnings.simplefilter('ignore')
    for y in range(0, H, 100):
        yy = np.arange(y, min(H, y + 100)); mx, my = np.float32(np.tile(np.arange(W) / s, (len(yy), 1))), np.float32(np.tile(yy[:, None] / s, (1, W))); I = np.stack([z[y:y + 100, :, :3] * cv2.remap(g, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for z, g in zip(L, G)]); k = np.stack([z[y:y + 100, :, 3] > 0 for z in L]); k &= np.cumsum(k, 0) <= most; I[~k] = np.nan; n[y:y + 100] = k.sum(0); out[y:y + 100] = np.nan_to_num(np.nanmedian(I, 0)).clip(0, 255)
    cv2.imwrite(LF + '/room/wall.png', out); cv2.imwrite(LF + '/room/wall_n.png', n * 15); return out, n
def plane(hor, ver, o, c, foc=None):
    """hor, ver = straight edges that are level / upright in reality (also of other things in the room) [(x0, y0, x1, y1)], o = the pixel that becomes (0, 0), c = where the lens looked. returns foc and A, U, V, N: camera-space origin and unit vectors (x right, y down, z away), 1 unit = 100 pixels at o"""
    def vp(L):
        q = np.array([np.cross((l[0] - c[0], l[1] - c[1], 1000.), (l[2] - c[0], l[3] - c[1], 1000.)) for l in L]); q /= np.linalg.norm(q[:, :2], axis=1)[:, None]; e = np.linalg.svd(q)[2][-1]; return np.array((e[0] * 1000, e[1] * 1000, e[2]))
    h, v = vp(hor), vp(ver); f = foc or math.sqrt(max(1., -(h[0] * v[0] + h[1] * v[1]) / (h[2] * v[2]))); D = lambda p: (lambda d: d / np.linalg.norm(d))(np.array((p[0] / f, p[1] / f, p[2])))
    U = D(h); U = U * np.sign(U[0]); V = D(v); V = V - (V @ U) * U; V /= np.linalg.norm(V); V = V * -np.sign(V[1]); N = np.cross(U, V); N = N * -np.sign(N[2]); A = np.array(((o[0] - c[0]) / f, (o[1] - c[1]) / f, 1.)) * (f / 100.); return f, A, U, V, N
def _kern(sa, sl, th): r = int(np.ceil(2.6 * max(sa, sl))); y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); u = x * np.cos(th) + y * np.sin(th); v = -x * np.sin(th) + y * np.cos(th); g = np.exp(-u * u / (2 * sl * sl)) * (1 - v * v / (sa * sa)) * np.exp(-v * v / (2 * sa * sa)); g -= g.mean(); return g / np.abs(g).sum()
def ridges(L, known, sig=(2.2, 3.6, 6., 9.5), nt=20):
    """how much every pixel looks like part of a long light line: short pieces of line in 20 directions and 4 widths, so blotches in the stone do not count"""
    k = cv2.GaussianBlur(known.astype(np.float32), (0, 0), 24) + 1e-3; bg = cv2.GaussianBlur(cv2.min(L, 170) * known, (0, 0), 24) / k; n = np.clip((L - bg) / (bg + 26), -1, 2.2) * known; best = np.full(n.shape, -1., np.float32)
    for s in sig:
        for i in range(nt): best = np.maximum(best, cv2.filter2D(n, cv2.CV_32F, _kern(s, max(9., 2.6 * s), i * np.pi / nt)))
    return np.maximum(best, 0) * known, n
def _trace(sk, nl):
    """walk every line from crossing to crossing"""
    H, X = sk.shape; vis = np.zeros(sk.shape, bool); E = []; D8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]; ok = lambda z: 0 <= z[0] < H and 0 <= z[1] < X and sk[z]
    for y, x in map(tuple, np.argwhere(nl > 0)):
        for dy, dx in D8:
            z = (y + dy, x + dx)
            if not ok(z) or vis[z] or nl[z]: continue
            p = [(y, x), z]; vis[z] = True; e = 0
            while True:
                c = p[-1]; k = [(c[0] + a, c[1] + b) for a, b in D8]; k = [q for q in k if ok(q) and q != p[-2]]; j = [q for q in k if nl[q] and (nl[q] != nl[y, x] or len(p) > 4)]
                if j: p.append(j[0]); e = int(nl[j[0]]); break
                f = [q for q in k if not vis[q] and not nl[q]]
                if not f: break
                vis[f[0]] = True; p.append(f[0])
            if e: E.append((int(nl[y, x]), e, p))
    return E
def _smooth(z, s): j = min(int(3 * s), len(z) - 1); g = np.exp(-np.arange(-j, j + 1) ** 2 / (2. * s * s)); g /= g.sum(); e = np.concatenate([2 * z[0] - z[1:j + 1][::-1], z, 2 * z[-1] - z[-j - 1:-1][::-1]]) if j else z; return np.stack([np.convolve(e[:, i], g, 'valid') for i in range(z.shape[1])], 1)
def network(r, n, hi=.20, lo=.075, spur=26):
    """ridge picture -> crossings (x, y) and branches (crossing a, crossing b, points, width along the way, strength)"""
    from skimage.morphology import skeletonize; from scipy import ndimage as ndi; from scipy.signal import medfilt; K = np.ones((3, 3), int); lab, _ = ndi.label(r > lo, K); keep = np.unique(lab[r > hi]); sk = skeletonize(ndi.binary_closing(np.isin(lab, keep[keep > 0]), np.ones((3, 3))))
    for it in range(4):                                                    # hairs off, then thin again: what was two pieces beside a hair is one line now
        nb = ndi.convolve(sk.astype(int), K, mode='constant') - 1; nb[~sk] = 0; nl, nn = ndi.label(sk & (nb != 2), K); C = np.array(ndi.center_of_mass(sk, nl, np.arange(1, nn + 1)))[:, ::-1]; E = _trace(sk, nl); deg = np.bincount([e for a, b, _ in E for e in (a, b)], minlength=nn + 1); cut = [p for a, b, p in E if len(p) < spur * (.5 + .2 * it) and (deg[a] == 1 or deg[b] == 1)]
        if not cut or it == 3: break
        for p in cut: q = np.array(p[1:-1] if len(p) > 2 else p); sk[q[:, 0], q[:, 1]] = False
        sk = skeletonize(sk)
    o = []; h, w = r.shape
    for a, b, p in E:
        if a == b and len(p) < 60: continue
        q = np.array(p, float)[:, ::-1]; q[0], q[-1] = C[a - 1], C[b - 1]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        if L[-1] < 3: continue
        k = max(3, int(L[-1] / 4) + 1); u = np.linspace(0, L[-1], k); q = np.c_[np.interp(u, L, q[:, 0]), np.interp(u, L, q[:, 1])]; nrm = lambda q: (lambda t: np.c_[-t[:, 1], t[:, 0]] / (np.hypot(*t.T)[:, None] + 1e-6))(np.gradient(q, axis=0)); look = lambda im, X: cv2.remap(im, np.float32(X[..., 0]), np.float32(X[..., 1]), cv2.INTER_LINEAR)
        if len(q) > 6: N = nrm(_smooth(q, 2.5)); d = np.arange(-6, 6.1, 1.); z = look(r, q[:, None] + N[:, None] * d[None, :, None]) ** 2 + 1e-5; e = np.minimum(np.arange(len(q)), np.arange(len(q))[::-1]); q = _smooth(q + N * ((z * d).sum(1) / z.sum(1) * np.minimum(1, e / 4))[:, None], 1.6)      # onto the middle of the light
        N = nrm(q); d = np.arange(-18, 18.1, 1.); z = look(n, q[:, None] + N[:, None] * d[None, :, None]); pk = z[:, 15:22].max(1); wd = np.ones(len(q))
        for i in range(len(q)):                                             # width: where the light has fallen to half
            a_ = b_ = 15 + int(z[i, 15:22].argmax())
            while a_ > 0 and z[i, a_ - 1] > pk[i] * .5: a_ -= 1
            while b_ < 36 and z[i, b_ + 1] > pk[i] * .5: b_ += 1
            wd[i] = b_ - a_ + 1
        wd = _smooth(medfilt(wd, 9)[:, None], 3.)[:, 0] if len(wd) > 9 else np.full(len(wd), np.median(wd)); x, y = np.clip(q[:, 0], 0, w - 1).astype(int), np.clip(q[:, 1], 0, h - 1).astype(int); o.append((a - 1, b - 1, q, np.minimum(wd, 24), float(np.median(r[y, x]))))
    return C, o
def _quilt(im, x0, y0, x1, y1, bh=26, bd=16, reach=230):
    """closes an upright band with patches from beside it: each patch is the one whose edges fit best to what is already there"""
    w = x1 - x0; q = im.copy(); ramp = np.minimum(1, (np.arange(w + 2 * bd) + .5) / bd); ramp = np.minimum(ramp, ramp[::-1])[None, :, None]; y = y0 - bh // 2
    while y < y1:
        h = bh + 10; t = np.uint8(q[y:y + h, x0 - bd:x1 + bd].clip(0, 255)); m = np.zeros(t.shape[:2], np.uint8); m[:, :bd] = m[:, -bd:] = 1
        if y > y0: m[:10] = 1
        best = None
        for sx0, sx1 in ((x0 - bd - reach, x0 - 2), (x1 + 2, x1 + bd + reach)):
            a, b = max(0, y - 60), min(im.shape[0], y + h + 60); z = np.uint8(im[a:b, sx0:sx1].clip(0, 255))
            if z.shape[1] <= t.shape[1]: continue
            r = cv2.matchTemplate(z, t, cv2.TM_SQDIFF, mask=cv2.merge([m, m, m])); v, _, (i, j), _ = cv2.minMaxLoc(r)
            if best is None or v < best[0]: best = (v, im[a + j:a + j + h, sx0 + i:sx0 + i + t.shape[1]].copy())
        p = best[1]; k = np.broadcast_to(ramp, p.shape[:2] + (1,)).copy(); k[:10] *= np.linspace(0, 1, 10)[:, None, None] if y > y0 else 1.
        o = q[y:y + h, x0 - bd:x1 + bd]; q[y:y + h, x0 - bd:x1 + bd] = o * (1 - k) + p * k; y += bh
    return q
def bake(name, im, seen, hor, ver, o, c, win, stone, turn, floor=None, joints=(), lamps=(), stripes=(), haze=(), calm=(), foc=None, hi=.20, lo=.075):
    """im, seen = the sharp wall and where it is known. win = (u0, v0, u1, v1) how much wall is kept. stone = (u0, v0, u1, v1) the part that carries lines. turn = [(axis u, from u, to u, below v)] in this order: what is not known there is the slab mirrored at that joint;
    an axis of None continues every row past its own last known pixel, turned back on itself. joints = heights of level seams (no line is taken from there). lamps = [(u0, v0, u1, v1, du, dv)] mirror images of lamps and where to copy clean stone from; they go out with the light. stripes = boxes with
    mirror images of doors and windows: out for good; haze = boxes that lie in the pale light of such a window. calm = [(u0, v0, u1, v1, k)] places that stay too bright without the lamps. floor = below this height there is only darkness"""
    f, A, U, V, N = plane(hor, ver, o, c, foc); u0, v0, u1, v1 = win; w, h = round((u1 - u0) * PPU), round((v1 - v0) * PPU); T = np.array([[1 / PPU, 0, u0 + .5 / PPU], [0, -1 / PPU, v1 - .5 / PPU], [0, 0, 1]]); H = np.array([[f, 0, c[0]], [0, f, c[1]], [0, 0, 1.]]) @ np.c_[U, V, A] @ T
    day = cv2.warpPerspective(im, H, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP).astype(np.float32); seen = cv2.warpPerspective(np.uint8(seen > 0) * 255, H, (w, h), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP); seen = cv2.erode(cv2.morphologyEx(seen, cv2.MORPH_OPEN, np.ones((25, 25), np.uint8)), np.ones((15, 15), np.uint8)) > 0; X = lambda u: int(round((u - u0) * PPU)); Y = lambda v: int(round((v1 - v) * PPU))
    for a, b, d, e in stripes: day = _quilt(day, X(a), Y(e), X(d), Y(b))     # a narrow bar of light on the polish: patched with pieces of the same stone
    for a, b, d, e in stripes: z = day[Y(e) - 60:Y(b) + 60, X(a) - 30:X(d) + 30]; z[..., :2] = np.minimum(z[..., :2], z[..., 2:] * np.float32((.97, .99)) + 1)          # no blue left on the stone
    for a, b, d, e in haze:                                                 # the pale light of a window: take it off until inside and outside are equally dark
        x0, x1, y0, y1 = X(a), X(d), Y(e), Y(b); z = day[y0:y1, x0:x1]; o_ = np.concatenate([day[y0:y1, x0 - 90:x0 - 12], day[y0:y1, x1 + 12:x1 + 90]], 1); lo_ = lambda q: cv2.GaussianBlur(np.float32(np.percentile(q, 30, axis=1)), (1, 0), 0, sigmaY=40); off = np.maximum(0, lo_(z) - lo_(o_)); m = np.minimum(1, np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]) / 30.)[:, None, None]; day[y0:y1, x0:x1] = np.clip((z - off[:, None] * m) * (1 + off[:, None] / 255 * m), 0, 255)
    for a, *_ in turn: seen[:, X(max([t[0] for t in turn if t[0] is not None])):] = False          # the last slab always comes from its neighbour: one light, no step
    area = np.zeros((h, w), bool); area[Y(stone[3]):Y(stone[1]), X(stone[0]):X(stone[2])] = True; lamp = np.zeros((h, w), np.uint8)
    for a, b, d, e, du, dv in lamps: cv2.ellipse(lamp, ((X(a) + X(d)) // 2, (Y(b) + Y(e)) // 2), ((X(d) - X(a)) // 2, (Y(b) - Y(e)) // 2), 0, 0, 360, 1, -1)
    # the stone without the veil of the lamps: what is brighter than the darkest things around it is light, not stone
    lamp = lamp > 0; k = seen & area & ~lamp; s = 4; z = cv2.resize(np.where(k[..., None], day, 255).astype(np.uint8), (w // s, h // s), interpolation=cv2.INTER_AREA); low = cv2.GaussianBlur(cv2.erode(z, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 9); veil = np.minimum(cv2.resize(low, (w, h), interpolation=cv2.INTER_LINEAR), 150); night = np.clip((day - veil * .92) * (1 + veil / 255 * .9), 0, 255); far = cv2.GaussianBlur(np.where(k, night.max(2), 0).astype(np.float32), (0, 0), 90) / (cv2.GaussianBlur(k.astype(np.float32), (0, 0), 90) + .02); night = night * np.clip(np.median(far[k]) / (far + 4), .6, 1.7)[..., None] * area[..., None]
    for a, b, d, e, du, dv in lamps: x0, x1, y0, y1 = X(a) - 30, X(d) + 30, Y(e) - 30, Y(b) + 30; q = cv2.GaussianBlur(np.float32(cv2.dilate(np.uint8(lamp[y0:y1, x0:x1]), np.ones((21, 21), np.uint8))), (0, 0), 7)[..., None]; j, i = int(round(du * PPU)), -int(round(dv * PPU)); night[y0:y1, x0:x1] = night[y0:y1, x0:x1] * (1 - q) + night[y0 + i:y1 + i, x0 + j:x1 + j] * q
    for a, b, d, e, z in calm: m = np.zeros((h, w), np.float32); m[Y(e):Y(b), X(a):X(d)] = 1; night *= 1 - (1 - z) * cv2.GaussianBlur(m, (0, 0), 22)[..., None]
    k = seen & area
    for v in joints: k[Y(v) - 9:Y(v) + 9] = False
    y = np.arange(h); g = np.clip((y - Y(stone[1])) / 6. + .5, 0, 1)[:, None, None]; night = night * (1 - g) + np.clip(day - 12, 0, 255) * .8 * g      # below the stone: the ledge as it is
    r, n = ridges(night.max(2).astype(np.float32), k); S = np.dstack([day, night, r * 255, n * 80 + 90]).astype(np.float32)      # lines are looked for in what was really seen; the filled slabs get theirs by the same mirror
    for ax, a, b, below in turn:
        ok = np.zeros((h, w), bool); G = np.zeros_like(S); x0, x1 = max(0, X(a)), min(w, X(b)); y0 = max(0, Y(below))
        if ax is None:
            e = np.where(seen[:, x0 - 600:x1].any(1), x1 - 1 - seen[:, x0 - 600:x1][:, ::-1].argmax(1), -1).astype(float); good = e >= x0 - 400; e = np.interp(np.arange(h), np.nonzero(good)[0], e[good]); e = cv2.GaussianBlur(cv2.erode(np.float32(e)[:, None], np.ones((41, 1), np.uint8)), (1, 0), 0, sigmaY=14)[:, 0]; j = np.arange(x0, x1); mx = np.where(j[None] > e[:, None], 2 * e[:, None] - j[None], j[None]); G[:, x0:x1] = np.dstack([cv2.remap(S[..., q], np.float32(mx), np.float32(np.tile(np.arange(h)[:, None], (1, x1 - x0))), cv2.INTER_LINEAR) for q in range(S.shape[2])]); ok[y0:, x0:x1] = True
        else: j = np.arange(x0, x1); i = np.round(2 * X(ax) - j - 1).astype(int); g = (i >= 0) & (i < w); ok[y0:, j[g]] = seen[y0:, i[g]]; G[:, j[g]] = S[:, i[g]]
        soft = np.clip(cv2.GaussianBlur(np.float32(~seen), (0, 0), 34) * 2, 0, 1); soft = np.where(seen, soft, 1.) * np.float32(ok); q = soft[..., None]; hard = np.float32(~seen & ok)[..., None]; S = np.dstack([S[..., :6] * (1 - q) + G[..., :6] * q, S[..., 6:] * (1 - hard) + G[..., 6:] * hard]); seen = seen | ok
    if floor is not None: y = np.arange(h, dtype=np.float32); g = np.clip((Y(floor) - y) / 12 + .5, 0, 1)[:, None, None]; S[..., :6] = S[..., :6] * g + (np.float32((36, 31, 28) * 2) * np.exp(-np.maximum(0, y - Y(floor)) / (3.2 * PPU))[:, None, None] + np.float32((9, 7, 6) * 2)) * (1 - g)
    S[..., 6][~area] = 0; r, n = S[..., 6] / 255, (S[..., 7] - 90) / 80; C, E = network(r, n, hi, lo); uv = lambda q: np.c_[u0 + (q[:, 0] + .5) / PPU, v1 - (q[:, 1] + .5) / PPU]; u8 = lambda z: np.uint8(np.clip(z + .5, 0, 255)); m = np.zeros((h, w), np.uint8)
    for a, b, q, wd, pw in E:                                              # where light may run: on the found lines only, with the grain the camera saw there
        if pw > .15 and (len(q) > 11 or pw > .26): cv2.polylines(m, [np.int32(np.round(q * 16))], False, int(255 * min(1, .3 + pw * 1.6)), int(max(3, round(float(np.median(wd)) * 1.7))), cv2.LINE_AA, 4)
    vein = cv2.GaussianBlur(m, (0, 0), 1.6).astype(np.float32) / 255 * np.clip((n + .05) / .75, .12, 1)
    print(name, 'foc', round(f), 'atlas', w, h, '| crossings', len(C), 'branches', len(E), '| the wall is turned', round(math.degrees(math.acos(abs(N[2])))), 'degrees away from the lens'); os.makedirs(LF + '/sims', exist_ok=True)
    np.savez(f'{LF}/sims/lw_{name}.npz', foc=f, A=A, U=U, V=V, N=N, c=np.array(c, float), win=np.array(win, float), day=u8(S[..., :3]), night=u8(S[..., 3:6]), vein=u8(vein * 255), nodes=uv(C), ends=np.array([(e[0], e[1]) for e in E]), start=np.r_[0, np.cumsum([len(e[2]) for e in E])], pts=np.concatenate([uv(e[2]) for e in E]), width=np.concatenate([e[3] for e in E]) / PPU, power=np.array([e[4] for e in E]))
