"""Pins: a real thing (a roof edge, the collar of a lamp post) followed to the pixel through the shot. The solved camera (world.py) is right for the street as a whole but 5 to 60 px off on things a few steps away; whatever a drawn hand holds on to is measured in the picture itself.
    python3 giant_ink_track.py NAME ...        -> $LF/sims/gi_pin_NAME.npz: f0, H (n,3,3) = source pixels of the reference frame -> source pixels of frame f0 + i, cc = how well it fits (1 = perfect)
    python3 giant_ink_track.py show NAME OUT.jpg     the marked points of the reference carried through 24 frames: they must sit still on the thing
Each pin is a flat piece of the place: an outline in one reference frame, aligned with every other frame (ECC, first guess from the solved camera, then from the neighbour)."""
import json, os, sys
os.environ['VERT'] = '1'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/..', HERE + '/../../reels_motion']
import cv2, numpy as np
import pv
LF = os.environ['LF']; SC = 4.
from giant_ink_pins import PINS                                             # this reel's outlines; $LF/pins.json (same form) adds to them or replaces them while you try things out
PINS = {**PINS, **(json.load(open(LF + '/pins.json')) if os.path.exists(LF + '/pins.json') else {})}
grey = lambda im: cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), .8).astype(np.float32)
def crop(q, pad=0): x0, y0 = np.floor(np.min(q, 0)).astype(int) - pad; x1, y1 = np.ceil(np.max(q, 0)).astype(int) + pad; return max(0, x0), max(0, y0), min(960, x1), min(540, y1)
def run(name):
    p = PINS[name]; ref, a, b = p['ref'], *p['range']; Q0 = np.float32(p['poly']) / SC; mode = dict(affine=cv2.MOTION_AFFINE, homography=cv2.MOTION_HOMOGRAPHY, euclid=cv2.MOTION_EUCLIDEAN)[p.get('model', 'affine')]; keep = p.get('keep', .985); G, Mk = {}, {}
    for f, im, m in pv.frames(a / pv.F, b - a): G[f] = grey(im); Mk[f] = np.uint8(cv2.dilate(np.uint8(m > .02), np.ones((7, 7), np.uint8)) == 0) * 255
    def template(f, H):
        """the outline as it lies in frame f, cut out as the new reference"""
        Q = cv2.perspectiveTransform(Q0[None], H.astype(np.float64))[0]; x0, y0, x1, y1 = crop(Q, 4); pm = np.zeros((540, 960), np.uint8); cv2.fillPoly(pm, [np.int32(Q)], 255); return G[f][y0:y1, x0:x1], (pm & Mk[f])[y0:y1, x0:x1], np.float32([[1, 0, x0], [0, 1, y0], [0, 0, 1]])
    if 'x3' in p:                                                           # a rough 3D place of the thing: the solved camera tells where it will be in the next frame
        import world; Wd = world.get(); X3 = np.array(p['x3'], float)
        def sim(f): q, _ = Wd.src(0, np.stack([X3, X3 + (0, 0, 2.)]), f); z = complex(*(q[1] - q[0])) / SC; o = q[0] / SC; return np.array([[z.real, -z.imag, o[0]], [z.imag, z.real, o[1]], [0, 0, 1.]])
        ahead = lambda f, g: sim(g) @ np.linalg.inv(sim(f))
    else: ahead = lambda f, g: np.eye(3)
    H = {ref: np.eye(3)}; cc = {ref: 1.}; new = 0; cr = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5)
    for step in (1, -1):
        r0 = ref; T, tm, S0 = template(r0, H[r0]); W = S0.copy(); V = np.zeros((3, 3), np.float32); f = ref + step
        while a <= f < b:
            best = (-1, None)
            for again in (0, 1):                                            # first against the kept template; if the thing has changed too much, against the frame before
                if again:
                    if r0 == f - step: break
                    r0 = f - step; T, tm, S0 = template(r0, H[r0]); W = S0.copy(); V *= 0; new += 1; best = (-1, None)
                if tm.any() and min(tm.shape) > 6:
                    for guess in (np.float32((lambda m: m / m[2, 2])(ahead(f - step, f) @ W)), W + V, W):
                        try: c, w = ecc(T, tm, G[f], Mk[f], np.float32(guess if mode == cv2.MOTION_HOMOGRAPHY else guess[:2]).copy(), mode, cr)
                        except cv2.error: continue
                        if c > best[0]: best = (c, w)
                        if c > keep: break
                if best[0] > keep: break
            c, w = best; N = W if w is None or c < .5 else np.float32(w if w.shape[0] == 3 else np.vstack([w, [0, 0, 1]])); V = .7 * (N - W); W = N; H[f] = N.astype(np.float64) @ np.linalg.inv(S0.astype(np.float64)) @ H[r0]; cc[f] = max(0., c); f += step
    D = np.diag([SC, SC, 1.]); o = np.array([D @ H[f] @ np.linalg.inv(D) for f in range(a, b)]); o /= o[:, 2:, 2:]; np.savez(f'{LF}/sims/gi_pin_{name}.npz', f0=a, H=o, cc=np.array([cc[f] for f in range(a, b)]), ref=ref); q = np.array([cc[f] for f in range(a, b)]); print(name, b - a, 'frames,', new, 'templates, fit', q.mean().round(4), 'worst', q.min().round(3), 'at', a + int(q.argmin()), flush=True)
def ecc(T, tm, g, mk, w, mode, cr):
    """ECC with a mask on the template: what lies outside the outline (or is hidden by him) gets the picture's own value, so it pulls nowhere"""
    c = -1.
    for _ in range(3):
        sz = T.shape[::-1]; I = cv2.warpPerspective(g, w, sz, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) if w.shape[0] == 3 else cv2.warpAffine(g, w, sz, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); k = (cv2.warpPerspective(mk, w, sz, flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) if w.shape[0] == 3 else cv2.warpAffine(mk, w, sz, flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)) & tm; ok = k > 0
        if ok.sum() < 400: raise cv2.error('hidden')
        t = T.copy(); al = np.polyfit(T[ok], I[ok], 1) if T[ok].std() > 1 else (1., 0.); t = T * al[0] + al[1]; t[~ok] = I[~ok]; c, w = cv2.findTransformECC(np.float32(t), g, w, mode, cr, None, 1)
    I = cv2.warpPerspective(g, w, T.shape[::-1], flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) if w.shape[0] == 3 else cv2.warpAffine(g, w, T.shape[::-1], flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); return float(np.corrcoef(T[ok], I[ok])[0, 1]), w
if sys.argv[1] == 'show':
    name, out = sys.argv[2:4]; p = PINS[name]; d = np.load(f'{LF}/sims/gi_pin_{name}.npz'); a, b = p['range']; I = []; P = np.float32(p.get('marks', p['poly'])); L = p.get('lines', []); R = p.get('win', 260)
    for f in np.linspace(a, b - 1, 24).astype(int):
        _, im, m = next(pv.frames(int(f) / pv.F, 1)); im = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); q = cv2.perspectiveTransform(P[None], d['H'][f - int(d['f0'])])[0] / 2
        for l in L: k = cv2.perspectiveTransform(np.float32([l]), d['H'][f - int(d['f0'])])[0] / 2; cv2.line(im, tuple(int(v * 16) for v in k[0]), tuple(int(v * 16) for v in k[1]), (80, 80, 255), 1, cv2.LINE_AA, 4)
        for x, y in q: cv2.circle(im, (int(x * 16), int(y * 16)), 5 * 16, (60, 255, 60), 1, cv2.LINE_AA, 4)
        cx, cy = q.mean(0); x0, y0 = int(np.clip(cx - R, 0, 1920 - 2 * R)), int(np.clip(cy - R * .75, 0, 1080 - 1.5 * R)); q = im[y0:y0 + int(1.5 * R), x0:x0 + 2 * R].copy(); q = cv2.resize(q, (400, 300)); cv2.putText(q, f"{f} {d['cc'][f - int(d['f0'])]:.3f}", (6, 20), 0, .55, (0, 0, 255), 2); I.append(q)
    cv2.imwrite(out, np.vstack([np.hstack(I[i:i + 6]) for i in range(0, 24, 6)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
else: [run(n) for n in sys.argv[1:]]
