"""KNOWN CUT: his cut-out when the empty place behind him is known (roof_plate.py). Black hair against a bright sky: each edge pixel is a mix of hair and a background we can look up, so the mix can be solved instead of guessed.
    python3 known_cut.py F0 F1 [W/N]     frames F0..F1-1 of clean.mp4 -> $LF/cutk/00000.npz (rgb already free of the sky, alpha; 1920 x 1080)
    load(f) -> float BGR 0..255, alpha 0..1"""
import os, subprocess as sp, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../longform', HERE]
LF = os.environ['LF']; F = 24000 / 1001; cv2.setNumThreads(1); W, H = 1920, 1080
def box(x, r): return cv2.blur(x, (2 * r + 1,) * 2, borderType=cv2.BORDER_REPLICATE)
def guided(I, p, r, e): mi, mp = box(I, r), box(p, r); a = (box(I * p, r) - mi * mp) / (box(I * I, r) - mi * mi + e); return np.clip(box(a, r) * I + box(mp - a * mi, r), 0, 1)
def sm(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
class Place:
    def __init__(s):
        p = cv2.imread(LF + '/set/clean_plate.png'); s.p = cv2.resize(p, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); s.sift = cv2.SIFT_create(2500, contrastThreshold=.012); s.k, s.d = s.sift.detectAndCompute(s.g(s.p), None); s.last = np.eye(3)
    def g(s, im): return cv2.createCLAHE(3., (8, 8)).apply(cv2.cvtColor(im.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY))
    def to(s, im, a):
        """the empty place as this frame's lens saw it"""
        k, d = s.sift.detectAndCompute(s.g(im), np.uint8(cv2.dilate(a, np.ones((15, 15), np.uint8)) < .02) * 255); g = [m for m, n in cv2.BFMatcher().knnMatch(d, s.d, k=2) if m.distance < .72 * n.distance]
        if len(g) > 30:
            X, i = cv2.findHomography(np.float32([s.k[m.trainIdx].pt for m in g]), np.float32([k[m.queryIdx].pt for m in g]), cv2.RANSAC, 1.5)
            if X is not None and i.sum() > 25: s.last = X
        B = cv2.warpPerspective(s.p, s.last, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = (a < .01) & (B.max(2) < 235); r = np.array([np.median(im[m][:, c] / np.maximum(B[m][:, c], 8)) for c in range(3)]); return B * r.clip(.85, 1.18)
def tidy(a):
    """only what hangs on him: crumbs that float beside his hair go, strands that start in it stay"""
    n, L, st, _ = cv2.connectedComponentsWithStats(np.uint8(a > .5), connectivity=8); m = L == 1 + int(np.argmax(st[1:, 4])); d = cv2.distanceTransform(np.uint8(~m), cv2.DIST_L2, 5); n2, L2 = cv2.connectedComponents(np.uint8(a > .10), connectivity=8); on = np.zeros(n2, bool); on[np.unique(L2[m])] = True; on[0] = False; return np.where(on[L2], a, a * (a <= .10)) * (1 - sm(d, 9, 26))
def cut(P, im, a0, hair_y, face=None):
    """im float BGR 1920x1080, a0 = the net's matte at that size, hair_y = row of his mouth: only above it the edge is solved as hair"""
    B = P.to(im, a0); g = im @ np.float32((.114, .587, .299)) / 255; a = guided(g, a0, 5, 4e-4); sure = cv2.erode(np.uint8(a0 > .97), np.ones((13, 13), np.uint8)); near = cv2.dilate(np.uint8(a0 > .25), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (57, 57)))
    w = sure.astype(np.float32); fc = im * w[..., None]; Fg, n = cv2.GaussianBlur(fc, (0, 0), 9), cv2.GaussianBlur(w, (0, 0), 9); F2, n2 = cv2.GaussianBlur(fc, (0, 0), 30), cv2.GaussianBlur(w, (0, 0), 30); u = np.clip(n / .02, 0, 1)[..., None]; Fg = Fg / np.maximum(n, 1e-4)[..., None] * u + F2 / np.maximum(n2, 1e-5)[..., None] * (1 - u)
    d = Fg - B; q = (d * d).sum(2); s = np.clip(((im - B) * d).sum(2) / np.maximum(q, 60.), 0, 1); s = sm(s, .06, .97); sharp = np.abs(im - B).max(2); s = np.where(sharp < 9, 0, s); y = np.arange(H, dtype=np.float32)[:, None]; dark = 1 - sm(Fg @ np.float32((.114, .587, .299)), 62, 92); conf = dark * sm(np.sqrt(q), 45, 110) * sm(-y, -hair_y, -hair_y + 90) * near * (1 - sure)
    a = a * (1 - conf) + s * conf; a = np.maximum(a, sure); a = tidy(a); free = (im - (1 - a[..., None]) * B) / np.maximum(a, .12)[..., None]; lo, hi = Fg - 40, Fg + np.where(dark > .5, 22, 55)[..., None]; free = np.clip(free, np.maximum(lo, 0), hi); k = sm(a, .80, 1.)[..., None]; C = im * k + free * (1 - k)
    if face is not None:                                                    # his face (outline of the 478 points) is never touched; round it: what looks exactly like the place behind him is the place, seen between his strands
        f = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(f, cv2.convexHull(np.int32(face)), 1); chin = int(face[:, 1].max()); f = cv2.GaussianBlur(cv2.dilate(f, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.5); L = np.float32((.114, .587, .299)); lb, lc, lf = B @ L, C @ L, Fg @ L
        rim = cv2.dilate(np.uint8(a0 < .5), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (121, 121))).astype(np.float32); hair = sm(-y, -chin, -chin + 60) * (1 - f) * rim; same = (1 - sm(np.abs(cv2.GaussianBlur(im, (0, 0), 1) - B).max(2), 20, 48)) * sm(np.abs(lb - lf), 22, 50); a = a * (1 - same * hair * dark)
        skin = sm(C[..., 2] - C[..., 0], 22, 40) * (lc > 95); w = (hair * dark * (1 - skin) * sm(-a, -1.01, -.80 if False else -.93) + hair * dark * (1 - skin) * sm(lc, 62, 95)).clip(0, 1)[..., None]; g_ = np.minimum(lc, lf + 30)[..., None]; C = C * (1 - w) + (g_ + (C - lc[..., None]) * .30) * w      # strands in the sun: their own dark, no colour of the sky
        edge = cv2.dilate(np.uint8(a < .6), np.ones((61, 61), np.uint8)); sp_ = np.float32((lc > 78) & (np.abs(C[..., 0] - C[..., 2]) < 40) & (edge > 0) & (lf < 60)); sp_[:chin - 60] = 0; sp_ = cv2.GaussianBlur(cv2.dilate(sp_, np.ones((7, 7))), (0, 0), 1.5)[..., None].clip(0, 1); C = C * (1 - sp_) + Fg * sp_     # sun on the seam of the shirt reads as dirt once the sun behind it is gone
    return C.clip(0, 255), a.clip(0, 1)
def frames(f0, f1):
    p = sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, f0 / F - .004):.4f}', '-threads', '1', '-i', os.environ['SRC'], '-frames:v', str(f1 - f0), '-vf', f'scale={W}:{H}:flags=area+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE, bufsize=W * H * 3)
    for f in range(f0, f1):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield f, np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
def run(f0, f1):
    import pv; P = Place(); h = np.load(LF + '/head.npz')['h']; fp = np.load(LF + '/face.npz')['p'] / 2; os.makedirs(LF + '/cutk', exist_ok=True); M = (cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1) for _, _, m in pv.frames(f0 / F, f1 - f0))
    for (f, im), a in zip(frames(f0, f1), M):
        C, a = cut(P, im, a, h[f, 1] / 2 + 560, fp[f]); o = f'{LF}/cutk/{f:05d}.png'; cv2.imwrite(o + '.t.png', np.dstack([C, a * 255]).round().astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 3]); os.replace(o + '.t.png', o)
def load(f): q = cv2.imread(f'{LF}/cutk/{f:05d}.png', -1).astype(np.float32); return q[..., :3], q[..., 3] / 255
if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2]); w, n = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); run(a + (b - a) * w // n, a + (b - a) * (w + 1) // n)
