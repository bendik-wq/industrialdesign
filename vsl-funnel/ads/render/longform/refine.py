"""polish the track: line the rebuilt office up with the live picture itself, sample by sample.  python3 refine.py W/N -> $LF/room/ref_W.npz"""
import sys, os, numpy as np, cv2, pv, room
cv2.setNumThreads(1); w, n = map(int, sys.argv[1].split('/')); R = room.Room(); LF = os.environ['LF']; ix = np.arange(len(R.f)); ix = np.array_split(ix, n)[w]; F, X, C = [], [], []; last = None
g = lambda x: cv2.GaussianBlur(cv2.createCLAHE(2., (6, 6)).apply(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)), (0, 0), 1.2)
def one(im, m, M, init):
    R.M[0], R.f[0] = M, -5; v = V(M); a = np.uint8(cv2.dilate(np.uint8(cv2.resize(m, (480, 270), interpolation=cv2.INTER_AREA) > .04), np.ones((13, 13), np.uint8)) == 0) * 255; a[:4] = a[-4:] = 0; a[:, :4] = a[:, -4:] = 0; A = init.copy(); A[:, 2] /= 2
    try: e, A = cv2.findTransformECC(g(cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA)), g(v), np.float32(A), cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 40, 1e-5), a, 5)
    except cv2.error: return None, 0
    A = A.astype(float); A[:, 2] *= 2; return A, e
def V(M):
    P = np.linalg.inv(np.vstack([M, [0, 0, 1]])) @ np.array([[.25, 0, -room.OX / 4], [0, .25, -room.OY / 4], [0, 0, 1]]); old = R.pose; R.pose = lambda f: P; o = R.view(0, buf=False, size=(480, 270))[0]; R.pose = old; return o
I2 = np.float32([[1, 0, 0], [0, 1, 0]]); big = {}
fs, Ms = R.f.copy(), R.M.copy()
for j in ix:
    f, im, m = next(pv.frames(fs[j] / pv.F, 1)); M = Ms[j]; k = round(float(np.hypot(M[0, 0], M[1, 0])), 1); A, e = one(im, m, M, big.get(k, I2))
    if A is not None and e > .5 and np.abs(A - I2)[:, :2].max() < .05 and np.abs(A[:, 2]).max() < 24: big[k] = np.float32(A)
    else: A = big.get(k, I2)
    F.append(j); X.append(M @ np.vstack([A, [0, 0, 1]])); C.append([A[0, 2], A[1, 2], e])
C = np.array(C); np.savez(f'{LF}/room/ref_{w}.npz', j=np.array(F), M=np.array(X), c=C); print(w, len(F), 'shift median', np.median(np.abs(C[:, :2]), 0).round(1), 'max', np.abs(C[:, :2]).max(0).round(1), 'fit', C[:, 2].mean().round(2))
