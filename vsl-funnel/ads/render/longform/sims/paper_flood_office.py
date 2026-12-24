"""The office of the reel `feedback` has ONE set of axes in all the takes that show it, so a drawing stays in its place across cuts.
    python3 paper_flood_office.py joint     one 3D model out of the pictures of three takes (after solve.py all)            -> $LF/solve/joint/best
    then enter that folder in $LF/solve/sub.json for the takes from frame 1533 on and run  solve.py every  and  solve.py join
    python3 paper_flood_office.py align     how the long take (scene 5) lies in that model                                    -> $LF/tmp/align.npz
    python3 paper_flood_office.py office    axes on the real glass front, for scenes 5, 6, 7                                   -> $LF/world.json
Do not run `world.py fit` afterwards: it would write its own axes over these."""
import glob, json, os, shutil, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../reels_motion')
import numpy as np
LF = os.environ['LF']
def joint():
    import pycolmap
    S = LF + '/solve'; J = S + '/joint'; shutil.rmtree(J, ignore_errors=True); os.makedirs(J + '/im'); os.makedirs(J + '/mk'); N = []
    for r in (1, 2, 3):
        for p in sorted(glob.glob(f'{S}/im/{r}/*.jpg')):
            f = int(os.path.basename(p)[:5])
            if f < 656: continue
            shutil.copy(p, J + '/im'); shutil.copy(f'{S}/mk/{r}/{f:05d}.jpg.png', J + '/mk'); N.append(f)
    N = sorted(N); print(len(N), 'pictures'); t = time.time(); pycolmap.set_random_seed(3); db = J + '/db.db'; ro = pycolmap.ImageReaderOptions(); ro.mask_path = J + '/mk'; ro.camera_model = 'SIMPLE_RADIAL'; ro.camera_params = '617.296,480,270,-0.006'
    ex = pycolmap.FeatureExtractionOptions(); ex.num_threads = 3; ex.use_gpu = False; ex.sift.max_num_features = 3500; ex.sift.peak_threshold = .003; ex.sift.first_octave = -1
    pycolmap.extract_features(db, J + '/im', camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro, extraction_options=ex); print('features', round(time.time() - t)); t = time.time()
    P = set(); nm = lambda f: f'{f:05d}.jpg'
    for a, b in ((656, 1533), (1533, 1720), (1720, 1934)):
        q = [f for f in N if a <= f < b]
        for i in range(len(q)):
            for d in (1, 2, 3, 4, 5, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128):
                if i + d < len(q): P.add((q[i], q[i + d]))
    A, B, C = [f for f in N if 1000 <= f < 1533][::5], [f for f in N if 1533 <= f < 1720][::3], [f for f in N if f >= 1720][::3]
    for x, y in ((A, B), (A, C), (B, C)):
        for i in x:
            for j in y: P.add((i, j))
    open(J + '/pairs.txt', 'w').write('\n'.join(f'{nm(a)} {nm(b)}' for a, b in sorted(P))); print(len(P), 'pairs')
    ma = pycolmap.FeatureMatchingOptions(); ma.num_threads = 3; ma.use_gpu = False; po = pycolmap.ImportedPairingOptions(); po.match_list_path = J + '/pairs.txt'; pycolmap.match_image_pairs(db, matching_options=ma, pairing_options=po); print('matches', round(time.time() - t)); t = time.time()
    best = None
    for ang, inl in ((4., 60), (2., 40)):
        op = pycolmap.IncrementalPipelineOptions(); op.multiple_models = True; op.max_num_models = 4; op.max_model_overlap = 3; op.min_model_size = 10; op.num_threads = 3; op.ba_refine_principal_point = False; op.ba_refine_focal_length = op.ba_refine_extra_params = False; op.ba_global_frames_ratio = 1.25; op.ba_global_points_ratio = 1.25; op.ba_global_max_num_iterations = 25; op.ba_global_max_refinements = 2; op.ba_local_max_num_iterations = 15; op.mapper.init_min_tri_angle = ang; op.mapper.init_min_num_inliers = inl; op.mapper.abs_pose_min_num_inliers = 18; op.mapper.abs_pose_min_inlier_ratio = .15
        o = f'{J}/{ang}'; os.makedirs(o, exist_ok=True); M = pycolmap.incremental_mapping(db, J + '/im', o, op)
        for m in M.values():
            f = sorted(int(os.path.basename(i.name)[:5]) for i in m.images.values() if i.has_pose); print('model', ang, len(f), 'pictures', f[0], f[-1], m.num_points3D(), 'points, error', round(m.compute_mean_reprojection_error(), 2), 'takes', [sum(a <= x < b for x in f) for a, b in ((656, 1533), (1533, 1720), (1720, 1934))], flush=True)
            if best is None or len(f) > best[0]: best = (len(f), m)
        if best[0] > .9 * len(N): break
    os.makedirs(J + '/best', exist_ok=True); best[1].write(J + '/best'); print('done', best[0], round(time.time() - t))
def align():
    import pycolmap; from scipy.spatial.transform import Rotation as Q
    d = np.load(LF + '/world.npz'); R, t, run = d['R'], d['t'], d['run']; m = pycolmap.Reconstruction(LF + '/solve/joint/best'); P = {}
    for im in m.images.values():
        if im.has_pose: f = int(os.path.basename(im.name)[:5]); T = im.cam_from_world(); P[f] = (T.rotation.matrix(), np.array(T.translation))
    fs = sorted(f for f in P if 656 <= f < 1533); C5 = np.array([-R[f].T @ t[f] for f in fs]); Cj = np.array([-P[f][0].T @ P[f][1] for f in fs]); print(len(fs), 'common', fs[0], fs[-1], 'spread', np.ptp(C5, 0).round(2), np.ptp(Cj, 0).round(2))
    # rotation: R5 = Rj @ X  ->  world_j = X @ world_5
    X = Q.from_matrix(np.array([P[f][0].T @ R[f] for f in fs])).mean().as_matrix(); e = [np.degrees(Q.from_matrix(P[f][0] @ X @ R[f].T).magnitude()) for f in fs]; print('turn residual deg', np.percentile(e, [50, 90, 100]).round(2)); A5 = (C5 - C5.mean(0)) @ X.T; B = Cj - Cj.mean(0); s = (A5 * B).sum() / (A5 * A5).sum(); print('scale joint/scene5', s, 'residual of centres', np.sqrt(((A5 * s - B) ** 2).sum(1).mean()), 'of', np.sqrt((B ** 2).sum(1).mean()))
    np.savez(LF + '/tmp/align.npz', X=X, s=s, o=Cj.mean(0) - s * X @ C5.mean(0))      # joint = s X p5 + o
def office():
    import vert as V, motion as M, world
    V.load('feedback', design=False); W = world.get(); d = np.load(LF + '/world.npz'); T = 1.0; f = M.SRCF(T); r = 6; X, _ = W.cloud(r); u, y = W.src(T, X, f); u = u * 1440 / 3840
    B = [(296, 80, 365, 790), (572, 80, 616, 610), (1138, 80, 1178, 566), (1388, 80, 1436, 650), (320, 72, 1436, 106)]; Q_ = []
    for a, b, c, e in B[:4]:
        k = (u[:, 0] > a) & (u[:, 0] < c) & (u[:, 1] > b) & (u[:, 1] < e) & (y > 20) & (y < 31); P = X[k][:, :2]; m = np.median(P, 0); P = P[np.hypot(*(P - m).T) < 1.2]; Q_.append(P.mean(0)); print('strip', k.sum(), P.mean(0).round(2), P.std(0).round(2))
    Q_ = np.array(Q_); n = np.linalg.svd(Q_ - Q_.mean(0))[2][1]; n = n if n[1] > 0 else -n; dist = Q_.mean(0) @ n; print('off the line', ((Q_ - Q_.mean(0)) @ n).round(2), 'normal', n.round(3), 'turn', np.degrees(np.arctan2(n[0], n[1])).round(2), 'distance', dist.round(2))
    A, o, s = W.ax(r); K = 1.84; yv = A @ np.array((n[0], n[1], 0)); xv = A @ np.array((n[1], -n[0], 0)); zv = A[:, 2]; A2 = np.stack([xv, yv, zv], 1); C = np.mean([-d['R'][i].T @ d['t'][i] for i in range(1549, 1700)], 0); s2 = s * K; print('door plane in office units', (dist * s - (C - o) @ yv) / s2 if True else 0)
    al = np.load(LF + '/tmp/align.npz'); J = json.load(open(LF + '/world.json')); X_, k_, o_ = al['X'], float(al['s']), al['o']
    for sc in ('6', '7'): J[sc] = dict(A=A2.tolist(), o=C.tolist(), s=float(s2))
    J['5'] = dict(A=(X_.T @ A2).tolist(), o=(X_.T @ ((C - o_) / k_)).tolist(), s=float(s2 / k_)); json.dump(J, open(LF + '/world.json', 'w'), indent=1); print({a: round(b['s'], 3) for a, b in J.items()})
if __name__ == '__main__': dict(joint=joint, align=align, office=office)[sys.argv[1]]()
