"""Lock every frame's background to one reference frame (similarity: scale, turn, shift) from the small copy.  python3 track.py I [step]  -> $LF/room/tr_I.npz f, M (2x3 frame->reference, in 960x540 pixels), err"""
import os, sys, numpy as np, cv2, pv
i = int(sys.argv[1]); step = int(sys.argv[2]) if len(sys.argv) > 2 else 12; LF = os.environ['LF']; cv2.setNumThreads(1); sift = cv2.SIFT_create(3000, contrastThreshold=.012); bf = cv2.BFMatcher()
def feat(im, a): g = cv2.createCLAHE(3., (8, 8)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); return sift.detectAndCompute(g, np.uint8(cv2.dilate(np.uint8(a > .05), np.ones((13, 13), np.uint8)) == 0) * 255)
R = next(pv.frames(float(os.environ.get('REF', '28')), 1)); kr, dr = feat(R[1], R[2]); a, b = pv.PT[i]; F, MM, E = [], [], []
import subprocess as sp
P = [sp.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f'{LF}/px/{c}_{i}.mp4', '-vf', f"select='not(mod(n\\,{step}))',format=" + pf, '-vsync', '0', '-f', 'rawvideo', '-'], stdout=sp.PIPE) for c, pf in (('rgb', 'bgr24'), ('a', 'gray'))]; n = 0
while len(q := P[0].stdout.read(960 * 540 * 3)) == 960 * 540 * 3:
    im = np.frombuffer(q, np.uint8).reshape(540, 960, 3); m = np.frombuffer(P[1].stdout.read(960 * 540), np.uint8).reshape(540, 960) / 255.; k, d = feat(im, m); M, e = np.full((2, 3), np.nan), 0
    if d is not None and len(k) > 20:
        g = [p for p, q2 in bf.knnMatch(d, dr, k=2) if p.distance < .78 * q2.distance]
        if len(g) > 12: X, inl = cv2.estimateAffinePartial2D(np.float32([k[z.queryIdx].pt for z in g]), np.float32([kr[z.trainIdx].pt for z in g]), ransacReprojThreshold=1.5, maxIters=4000, confidence=.999); (X is not None) and (M := X) is not None; e = int(inl.sum()) if inl is not None else 0
    F.append(a + n * step); MM.append(M); E.append(e); n += 1
np.savez(f'{LF}/room/tr_{i}.npz', f=np.array(F), M=np.array(MM), n=np.array(E)); print(i, n, 'bad', int(np.isnan(np.array(MM)[:, 0, 0]).sum()), 'median inliers', np.median(E))
