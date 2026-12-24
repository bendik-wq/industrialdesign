"""A flat front is its own tracker. Mark the corners of its windows in a few frames; what is level and what is upright gives its true shape, and after that the picture itself tells where the camera stood in every single frame (far better than the solve of the whole street for one house far away).
    python3 real_door_pose.py NAME            -> $LF/sims/rd_cam_NAME.npz: f0, Q (n,3,3), q (n,3): front point (u, 0, v) -> camera (x right, y away, z up), us, vs = where the marked lines lie
    marks in real_door_walls.py FRONTS: name = dict(scale= , range=(a, b), marks={frame: {(column, row): (x, y)}}), columns and rows are names of upright and level lines on the front; free = {frame: [(column, (x, y))]} points of an upright line at unknown height
Frames in which he hides the front are bridged with the turns of the solved street."""
import os, sys
os.environ['VERT'] = '1'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/..', HERE + '/../../reels_motion', HERE + '/../../lab', HERE]
import cv2, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro, Slerp
import pv, world
from real_door_walls import FRONTS
LF = os.environ['LF']; W = world.get(); K = W.K[0]; FL, CX, CY, K1 = K[0], K[1], K[2], K[3]; J = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])      # (x right, y away, z up) -> OpenCV (x right, y down, z away)
def proj(P): u = np.stack([P[:, 0] / P[:, 1], -P[:, 2] / P[:, 1]], 1); u = u * (1 + K1 * (u ** 2).sum(1, keepdims=True)); return u * FL + (CX, CY)
def shape(p):
    M_ = p['marks']; cols = sorted({k[0] for m in M_.values() for k in m} | {c for m in p.get('free', {}).values() for c, _ in m}); rows = sorted({k[1] for m in M_.values() for k in m}); fs = sorted(M_); c0, r0 = p['zero']; ci = [c for c in cols if c != c0]; ri = [r for r in rows if r != r0]; fre = [(f, c, xy) for f, m in p.get('free', {}).items() for c, xy in m]
    def unpack(z): u = {c0: 0., **dict(zip(ci, z[:len(ci)]))}; v = {r0: 0., **dict(zip(ri, z[len(ci):len(ci) + len(ri)]))}; k = len(ci) + len(ri); P = {f: (Ro.from_rotvec(z[k + 6 * i:k + 6 * i + 3]).as_matrix(), z[k + 6 * i + 3:k + 6 * i + 6]) for i, f in enumerate(fs)}; return u, v, P, z[k + 6 * len(fs):]
    def res(z):
        u, v, P, h = unpack(z); e = []
        for f in fs: Q, q = P[f]; X = np.array([(u[c], 0, v[r]) for c, r in M_[f]]); e.append((proj(X @ Q.T + q) - np.array(list(M_[f].values())) / 4).ravel())
        for (f, c, xy), hh in zip(fre, h): Q, q = P[f]; e.append((proj((np.array([(u[c], 0, hh)]) @ Q.T + q)) - np.array([xy]) / 4).ravel())
        n = P[fs[0]][1]; return np.concatenate(e + [[(np.linalg.norm(n) - 1) * 50]])
    best = None
    for yaw in (-.6, 0., .5):
        for pit in (-.55, -.3):
            z0 = np.r_[[p['guess'][c] for c in ci], [p['guess'][r] for r in ri], np.concatenate([np.r_[pit, 0, yaw if f == fs[0] else 0., 0, 1., 0] for f in fs]), [.3] * len(fre)]; r = least_squares(res, z0, loss='soft_l1', f_scale=1., max_nfev=400)
            if best is None or r.cost < best.cost: best = r
    u, v, P, _ = unpack(best.x); s = p['scale']; print('marks fit to', np.round(np.sqrt((best.fun ** 2).mean()), 2), 'px of 960; columns', {c: round(x * s, 2) for c, x in u.items()}, 'rows', {c: round(x * s, 2) for c, x in v.items()}); return {c: x * s for c, x in u.items()}, {c: x * s for c, x in v.items()}, {f: (Q, q * s) for f, (Q, q) in P.items()}
def run(name):
    p = FRONTS[name]; u, v, P = shape(p); a, b = p['range']; u0, v0, u1, v1 = p['area']; k = 14.; gu, gv = np.meshgrid(u0 + (np.arange(int((u1 - u0) * k)) + .5) / k, v1 - (np.arange(int((v1 - v0) * k)) + .5) / k); X = np.stack([gu, 0 * gu, gv], -1).reshape(-1, 3); IM = {f: (cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.dilate(np.uint8(m > .02), np.ones((9, 9), np.uint8))) for f, im, m in pv.frames(a / pv.F, b - a)}; T = {}
    def flat(f, Q, q): y = X @ Q.T + q; z = (proj(y) - .5).reshape(*gu.shape, 2).astype(np.float32); t = cv2.remap(IM[f][0], z[..., 0], z[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); m = cv2.remap(IM[f][1], z[..., 0], z[..., 1], cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=1); return t, m
    for f in P: t, m = flat(f, *P[f]); pt = cv2.goodFeaturesToTrack(t, 260, .02, 5, mask=np.uint8(cv2.erode(np.uint8(m == 0), np.ones((9, 9), np.uint8))) * 255); T[f] = (t, pt[:, 0]); print('mark frame', f, len(pt), 'points')
    KM = np.array([[FL, 0, CX - .5], [0, FL, CY - .5], [0, 0, 1.]]); D = np.array([K1, 0, 0, 0.]); out = dict(P); err = {}
    def place(f, r, Q, q):
        """the front as marked in frame r, laid into frame f with a first guess, then moved until it fits"""
        t, pt = T[r]; g, mk = IM[f]
        for it in range(4):
            Xp = np.stack([u0 + (pt[:, 0] + .5) / k, 0 * pt[:, 0], v1 - (pt[:, 1] + .5) / k], 1); y = Xp @ Q.T + q; z = np.float32(proj(y) - .5); ok = (y[:, 1] > .1) & (z[:, 0] > 9) & (z[:, 0] < 950) & (z[:, 1] > 3) & (z[:, 1] < 536)
            if ok.sum() < 8: return None
            H = cv2.findHomography(np.float32(pt[ok]), z[ok])[0]; w = cv2.warpPerspective(t, H, (960, 540), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); n, s1, _ = cv2.calcOpticalFlowPyrLK(w, g, z[ok][:, None], None, winSize=(19, 19) if it < 2 else (13, 13), maxLevel=3 if it == 0 else 1); bk, s2, _ = cv2.calcOpticalFlowPyrLK(g, w, n, None, winSize=(19, 19) if it < 2 else (13, 13), maxLevel=3 if it == 0 else 1); n = n[:, 0]; good = (s1[:, 0] > 0) & (s2[:, 0] > 0) & (np.abs(bk[:, 0] - z[ok]).max(1) < .7) & (n[:, 0] > 1) & (n[:, 0] < 958) & (n[:, 1] > 1) & (n[:, 1] < 538); good[good] &= mk[n[good, 1].astype(int), n[good, 0].astype(int)] == 0
            if good.sum() < 8: return None
            A, B_ = np.float64(Xp[ok][good]), np.float64(n[good]); rv, tv = cv2.Rodrigues(J @ Q)[0], (J @ q)[:, None]; r_ok, rv, tv, inl = cv2.solvePnPRansac(A, B_, KM, D, rv.copy(), tv.copy(), useExtrinsicGuess=True, reprojectionError=1.3, iterationsCount=300, flags=cv2.SOLVEPNP_ITERATIVE)
            if not r_ok or inl is None or len(inl) < 8: return None
            i = inl[:, 0]; rv, tv = cv2.solvePnPRefineLM(A[i], B_[i], KM, D, rv, tv); Q, q = J.T @ cv2.Rodrigues(rv)[0], (J.T @ tv)[:, 0]; e = np.linalg.norm(cv2.projectPoints(A[i], rv, tv, KM, D)[0][:, 0] - B_[i], axis=1)
        return Q, q, float(np.median(e)), len(i), A[i], B_[i] + .5
    ahead = lambda f, g, Q: W.cam(g)[0] @ W.cam(f)[0].T @ Q                    # how the solved street says the camera turned from frame f to g
    for r in sorted(P):
        for st in (1, -1):
            Q, q = P[r]; f = r if st == 1 else r - 1; miss = 0; prev = r; C_ = -Q.T @ q; vel = np.zeros(3)
            while a <= f < b and miss < 9:
                Qg = ahead(prev, f, Q) if f != prev else Q; Cg = C_ + vel * abs(f - prev); z = place(f, r, Qg, -Qg @ Cg)
                if z is None: miss += 1; f += st; continue
                miss = 0
                if f not in err or z[2] / max(8, z[3]) ** .5 < err[f][0] / max(8, err[f][1]) ** .5: out[f] = z[:2]; err[f] = z[2:]
                Cn = -z[0].T @ z[1]; vel = .6 * vel + .4 * (Cn - C_) / max(1, abs(f - prev)) if f != prev else vel; vel = vel * min(1., .9 / (np.linalg.norm(vel) + 1e-9)); Q, q, C_, prev = z[0], z[1], Cn, f; f += st
    F_ = sorted(err); print(len(F_), 'of', b - a, 'frames placed, median error', round(float(np.median([err[f][0] for f in F_])), 3), 'px; not seen:', [f for f in range(a, b) if f not in err][:40])
    # the walk is smooth: one calm path for his hand (robust cubic), then only the turn is measured again, frame by frame, against the picture. Hidden frames take the solved street's turn plus the slowly changing difference
    t = np.array(F_, float); Cs = np.stack([-out[f][0].T @ out[f][1] for f in F_]); wt = np.array([err[f][1] for f in F_], float) ** .5; tn = lambda x: (np.asarray(x, float) - (a + b) / 2) / ((b - a) / 2); V_ = lambda x: np.stack([tn(x) ** i for i in range(int(p.get('deg', 3)) + 1)], 1); w_ = wt.copy(); marks = np.array([f in P for f in F_]); w_[marks] *= 6
    for _ in range(12): cf = np.linalg.lstsq(V_(t) * w_[:, None], Cs * w_[:, None], rcond=None)[0]; e_ = np.linalg.norm(Cs - V_(t) @ cf, axis=1); w_ = wt * np.where(marks, 6, 1) / (1 + (e_ / (1.5 * np.median(e_) + .2)) ** 2)
    allf = np.arange(a, b); C = V_(allf) @ cf; print('path of the hand, off by', np.round(np.percentile(e_, (50, 90)), 2), 'units; ends', C[0].round(1), C[-1].round(1)); RQ = {}; er2 = {}
    for f in F_:
        Xp, y = err[f][2], err[f][3]; c = C[f - a]
        def res(z, Q0=out[f][0]): return (proj((Xp - c) @ (Ro.from_rotvec(z).as_matrix() @ Q0).T) - y).ravel()
        r = least_squares(res, np.zeros(3), loss='soft_l1', f_scale=.6); RQ[f] = Ro.from_rotvec(r.x).as_matrix() @ out[f][0]; er2[f] = float(np.median(np.linalg.norm(res(r.x).reshape(-1, 2), axis=1)))
    good = [f for f in F_ if er2[f] < 2.2]; print(len(good), 'frames with a measured turn, median error', round(float(np.median([er2[f] for f in good])), 2), 'px of 960'); A_ = Ro.from_matrix(np.stack([RQ[f].T @ W.cam(f)[0] for f in good])); ref = A_[len(good) // 2]; rvv = np.stack([(ref.inv() * A_[i]).as_rotvec() for i in range(len(good))]); g = np.array(good, float)
    keep_ = np.array([np.linalg.norm(rvv[i] - np.median(rvv[np.argsort(np.abs(g - g[i]))[:5]], 0)) < .0045 for i in range(len(g))]); good = [f for f, k in zip(good, keep_) if k]; g, rvv = g[keep_], rvv[keep_]
    rvv = np.stack([cv2.medianBlur(np.float32(rvv[:, i])[:, None], 5)[:, 0] for i in range(3)], 1); rvi = np.stack([np.interp(allf, g, rvv[:, i]) for i in range(3)], 1); k_ = np.exp(-np.arange(-6, 7) ** 2 / 8.); k_ /= k_.sum(); rvi = np.stack([np.convolve(np.pad(rvi[:, i], 6, 'edge'), k_, 'valid') for i in range(3)], 1)
    Qs = np.stack([((ref * Ro.from_rotvec(rvi[i])).as_matrix() @ W.cam(f)[0].T).T for i, f in enumerate(allf)]); q_ = np.stack([-Qs[i] @ C[i] for i in range(b - a)]); M0 = np.array([[(u0 + u1) / 2, 0, (v0 + v1) / 2]]); d = [np.linalg.norm(np.median(proj(err[f][2] @ Qs[f - a].T + q_[f - a]) - err[f][3], axis=0)) for f in good]; print('left between picture and front:', np.round(np.percentile(d, (50, 90, 100)), 2), 'px of 960, worst at', good[int(np.argmax(d))])
    np.savez(f'{LF}/sims/rd_cam_{name}.npz', f0=a, Q=Qs, q=q_, seen=np.array([f in good for f in allf]), us=np.array(list(u.values())), cols=np.array(list(u)), vs=np.array(list(v.values())), rows=np.array(list(v)))
if __name__ == '__main__': [run(n) for n in sys.argv[1:]]
