"""ROOF PLATE: the empty place out of a handheld selfie. He covers half of every picture but never the same half, so every pixel of the place is free in some frame.
    python3 roof_plate.py OUT.png REF F,F,F...     frames of clean.mp4 (4K); REF = the frame whose lens the plate gets
Each frame is turned onto the reference by a homography of the far background (SIFT, he is masked out), brightness evened per channel, then the median of what he does not cover. Pixels he always covers stay black in OUT.mask.png."""
import os, subprocess as sp, sys
import cv2, numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../longform']; import pv
LF = os.environ['LF']; F = 24000 / 1001; cv2.setNumThreads(2)
def big(f): return np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, f / F - .004):.4f}', '-threads', '2', '-i', os.environ['SRC'], '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(2160, 3840, 3)
def matte(f): m = next(iter(pv.frames(f / F, 1)))[2].astype(np.float32); return cv2.resize(cv2.dilate(m, np.ones((int(os.environ.get("GROW", 21)),) * 2, np.uint8)), (3840, 2160), interpolation=cv2.INTER_LINEAR)
if __name__ == '__main__':
    out, ref = sys.argv[1], int(sys.argv[2]); L = [int(x) for x in sys.argv[3].split(',')]; sift = cv2.SIFT_create(4000, contrastThreshold=.01)
    def feat(im, m): g = cv2.createCLAHE(3., (8, 8)).apply(cv2.cvtColor(cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)); return sift.detectAndCompute(g, np.uint8(cv2.resize(m, (1920, 1080)) < .02) * 255)
    A = big(ref); mA = matte(ref); kA, dA = feat(A, mA); T = os.environ.get('TMP', LF + '/tmp'); S = []; D = np.diag([2., 2., 1.])
    for f in L:
        im, m = (A, mA) if f == ref else (big(f), matte(f)); H = np.eye(3)
        if f != ref:
            k, d = feat(im, m); g = [a for a, b in cv2.BFMatcher().knnMatch(d, dA, k=2) if a.distance < .72 * b.distance]; H, i = cv2.findHomography(np.float32([k[a.queryIdx].pt for a in g]), np.float32([kA[a.trainIdx].pt for a in g]), cv2.RANSAC, 2.5); print(f, len(g), int(i.sum()), 'shift', np.round(H[:2, 2], 1), flush=True); H = D @ H @ np.linalg.inv(D)
        w = cv2.warpPerspective(im, H, (3840, 2160), flags=cv2.INTER_CUBIC); q = cv2.warpPerspective(np.where(m > .01, 0, 255).astype(np.uint8), H, (3840, 2160), flags=cv2.INTER_NEAREST); np.save(f'{T}/pl_{f}.npy', np.dstack([w, q])); S.append(np.load(f'{T}/pl_{f}.npy', mmap_mode='r'))
    R = np.zeros((2160, 3840, 3), np.uint8); N = np.zeros((2160, 3840), np.uint8)
    for y in range(0, 2160, 120):
        X = np.stack([s[y:y + 120] for s in S]).astype(np.float32); v = X[..., 3] > 250; X = np.where(v[..., None], X[..., :3], np.nan); N[y:y + 120] = v.sum(0)
        with np.errstate(all='ignore'): import warnings; warnings.simplefilter('ignore'); R[y:y + 120] = np.nan_to_num(np.nanmedian(X, 0)).clip(0, 255)
    cv2.imwrite(out, R); cv2.imwrite(out.replace('.png', '.mask.png'), np.minimum(N, 10) * 25); [os.remove(f'{T}/pl_{f}.npy') for f in L]
