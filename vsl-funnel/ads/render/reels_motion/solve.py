"""Where was the camera? A true 3D camera solve for handheld footage (After Effects' "3D Camera Tracker", but open, and it knows to ignore him).
    python3 solve.py all             everything below in a row
    python3 solve.py grab [step]     small pictures + "ignore him" masks, every step-th frame (4 = six a second)
    python3 solve.py solve           the scene in 3D from those pictures. A take may fall into several scenes (a corner, a fast swing): each is kept -> $LF/solve/sub.json
    python3 solve.py every W/N       every single frame placed in its scene, W/N workers
    python3 solve.py still           stretches in which the camera hardly travels (or could not be solved): its turns are followed instead; ink can stand anywhere in front of it, but there are no solved points
    python3 solve.py join            -> $LF/world.npz: R[f] t[f] (world -> camera), K per scene (960x540 pixels: focal, cx, cy, k1), run[f] = scene of a frame, ok[f], err[f] (pixels of 960), pts, rgb, pr = scene of a point
    python3 solve.py show OUT.jpg    every scene: solved points drawn back on the pictures (red near, blue far)
Works per continuous stretch of footage (story.json "src"), because a cut is a jump. Needs px/ from shoot.py px. Distances are only known up to a scale: world.py sets it."""
import glob, json, os, shutil, subprocess as sp, sys
import cv2, numpy as np
LF = os.environ['LF']; S = LF + '/solve'; F = (lambda a, b: int(a) / int(b))(*os.environ.get('FPS', '24000/1001').split('/')); w, h = 960, 540; os.makedirs(S, exist_ok=True); cv2.setNumThreads(1); ME = os.path.abspath(__file__)
sys.path[:0] = [os.path.dirname(ME) + '/../longform']; st = json.load(open(LF + '/story.json')); RUN = [(a + o, b + o) for a, b, o in st['src']]; N = st['total']           # stretches of clean.mp4 without a cut
mode = sys.argv[1]; subs = lambda: json.load(open(S + '/sub.json'))
def frames(f0, n): import pv; yield from pv.frames(f0 / F, n)
def rec(d): import pycolmap; return pycolmap.Reconstruction(d)
def placed(m): return sorted(int(os.path.basename(i.name)[:5]) for i in m.images.values() if i.has_pose)
if mode == 'all':
    q = lambda *a: sp.run([sys.executable, ME, *a], check=True, stderr=sp.DEVNULL); q('grab', *(sys.argv[2:3] or ['4'])); q('solve'); ps = [sp.Popen([sys.executable, ME, 'every', f'{i}/3'], stderr=sp.DEVNULL) for i in range(3)]; assert all(p.wait() == 0 for p in ps); q('still'); q('join'); sp.run([sys.executable, os.path.dirname(ME) + '/world.py', 'fit'], check=True)
elif mode == 'grab':
    step = int(sys.argv[2]) if len(sys.argv) > 2 else 4; shutil.rmtree(S + '/im', ignore_errors=True); shutil.rmtree(S + '/mk', ignore_errors=True); n = 0
    for r, (a, b) in enumerate(RUN):
        os.makedirs(f'{S}/im/{r}', exist_ok=True); os.makedirs(f'{S}/mk/{r}', exist_ok=True)
        for f, im, m in frames(a, b - a):
            if (f - a) % step == 0 or f == b - 1:
                cv2.imwrite(f'{S}/im/{r}/{f:05d}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 96]); k = cv2.dilate(np.uint8(m > .03), np.ones((23, 23), np.uint8)); cv2.imwrite(f'{S}/mk/{r}/{f:05d}.jpg.png', 255 * (1 - k)); n += 1
    json.dump(dict(step=step), open(S + '/step.json', 'w')); print(n, 'pictures in', len(RUN), 'takes')
elif mode == 'solve':
    import pycolmap; pycolmap.set_random_seed(3); shutil.rmtree(S + '/sfm', ignore_errors=True); [os.remove(f) for f in glob.glob(S + '/ev_*.npz')]
    lens = [float(os.environ.get('FOCAL', '600')), w / 2, h / 2, 0.]; known = False; SUB = []       # the longest take is solved first and finds the lens, the others use it
    for r in sorted(range(len(RUN)), key=lambda r: RUN[r][0] - RUN[r][1]):
        d = f'{S}/sfm/{r}'; os.makedirs(d); db = d + '/db.db'; ro = pycolmap.ImageReaderOptions(); ro.mask_path = f'{S}/mk/{r}'; ro.camera_model = 'SIMPLE_RADIAL'; ro.camera_params = ','.join(map(str, lens)); tot = len(glob.glob(f'{S}/im/{r}/*.jpg'))
        ex = pycolmap.FeatureExtractionOptions(); ex.num_threads = 4; ex.use_gpu = False; ex.sift.max_num_features = 3000; ex.sift.peak_threshold = .004; ex.sift.first_octave = -1
        pycolmap.extract_features(db, f'{S}/im/{r}', camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro, extraction_options=ex)
        ma = pycolmap.FeatureMatchingOptions(); ma.num_threads = 4; ma.use_gpu = False; pa = pycolmap.SequentialPairingOptions(); pa.overlap = 12; pa.quadratic_overlap = True; pa.loop_detection = False; pycolmap.match_sequential(db, matching_options=ma, pairing_options=pa); best = (0, [])
        for ang, inl in ((4., 60), (1.5, 40), (.7, 30)):                      # a slow camera gives little parallax: accept thinner angles before giving up
            op = pycolmap.IncrementalPipelineOptions(); op.multiple_models = True; op.max_num_models = 6; op.max_model_overlap = 3; op.min_model_size = 10; op.num_threads = 4; op.ba_refine_principal_point = False; op.ba_refine_focal_length = op.ba_refine_extra_params = not known; op.max_extra_param = .3; op.min_focal_length_ratio, op.max_focal_length_ratio = .45, 2.
            op.ba_global_frames_ratio = 1.25; op.ba_global_points_ratio = 1.25; op.ba_global_max_num_iterations = 25; op.ba_global_max_refinements = 2; op.ba_local_max_num_iterations = 15; op.mapper.init_min_tri_angle = ang; op.mapper.init_min_num_inliers = inl; op.mapper.abs_pose_min_num_inliers = 18; op.mapper.abs_pose_min_inlier_ratio = .15
            o = f'{d}/{ang}'; os.makedirs(o); M = pycolmap.incremental_mapping(db, f'{S}/im/{r}', o, op); M = [m for m in M.values() if m.num_reg_images() >= 10 and m.num_points3D() > 60 and abs(list(m.cameras.values())[0].params[3]) < .25]; cov = len(set(sum((placed(m) for m in M), []))); best = max(best, (cov, M), key=lambda q: q[0])
            if best[0] > .92 * tot: break
        step = json.load(open(S + '/step.json'))['step']; own = {}
        for j, m in enumerate(sorted(best[1], key=lambda m: -m.num_reg_images())):
            f = placed(m); k = np.split(np.array(f), np.nonzero(np.diff(f) > 3 * step)[0] + 1); k = max(k, key=len)      # its longest stretch without a hole
            k = [x for x in k if not any(a <= x < b for a, b in own.values())]
            if len(k) < 8: continue
            p = f'{d}/m{j}'; os.makedirs(p); m.write(p); own[j] = (int(min(k)), int(max(k)) + 1); SUB.append(dict(r=r, dir=p, a=own[j][0], b=own[j][1])); c = list(m.cameras.values())[0]; print(f'take {r}: frames {own[j][0]}-{own[j][1]}', m.num_reg_images(), 'of', tot, 'pictures,', m.num_points3D(), 'points, error', round(m.compute_mean_reprojection_error(), 2), 'px, lens', np.round(c.params, 3), flush=True); lens, known = (lens, True) if known else ([float(x) for x in c.params], True)
    done = np.zeros(N, bool)
    for s in SUB: done[s['a']:s['b']] = True
    for r, (a, b) in enumerate(RUN):                                         # what is left is followed as a still camera
        f = a
        while f < b:
            if done[f]: f += 1; continue
            e = f
            while e < b and not done[e]: e += 1
            near = next((s for s in SUB if s['dir'] and s['r'] == r and (s['b'] == f or s['a'] == e) and e - f <= 6), None)
            if near: near['a'], near['b'] = min(near['a'], f), max(near['b'], e)
            else: SUB.append(dict(r=r, dir=None, a=f, b=e)); print(f'take {r}: frames {f}-{e} not solved, camera turns will be followed')
            f = e
    json.dump(dict(foc=lens[0], sub=sorted(SUB, key=lambda s: s['a'])), open(S + '/sub.json', 'w'), indent=1)
elif mode == 'every':
    import pycolmap; W, n_ = map(int, sys.argv[2].split('/'))
    for r, s in enumerate(subs()['sub']):
        if not s['dir']: continue
        a, b = s['a'], s['b']; m = rec(s['dir']); cam = list(m.cameras.values())[0]; KF = {}
        for im in m.images.values():
            f = int(os.path.basename(im.name)[:5])
            if not im.has_pose or not a <= f < b: continue
            p2 = [(p.xy, m.points3D[p.point3D_id].xyz) for p in im.points2D if p.has_point3D()]; KF[f] = (im.cam_from_world(), np.float32([q[0] for q in p2]), np.float64([q[1] for q in p2]))
        ks = sorted(KF); lo, hi = a + (b - a) * W // n_, a + (b - a) * (W + 1) // n_; o, P = {}, {}
        lk = dict(winSize=(21, 21), maxLevel=4, criteria=(3, 30, .01)); start = max([k for k in ks if k <= lo] or [ks[0]]); end = min([k for k in ks if k >= hi - 1] or [ks[-1]]); start, end = min(start, lo), max(end, hi - 1); G = {}
        for f, im, mk in frames(start, end - start + 1): G[f] = (cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.dilate(np.uint8(mk > .03), np.ones((9, 9), np.uint8)))
        for k0, k1 in zip([a - 1] + ks, ks + [b]):
            if k1 < start or k0 > end: continue
            tr = {}
            for k, seq in ((k0, range(k0 + 1, min(k1, end + 1))), (k1, range(k1 - 1, max(k0, start - 1), -1))):        # follow the known points forward from one solved picture and back from the next
                if k not in KF or k not in G: continue
                p, X = KF[k][1].reshape(-1, 1, 2) - .5, KF[k][2]; g = G[k][0]
                for f in seq:
                    q, s1, e = cv2.calcOpticalFlowPyrLK(g, G[f][0], p, None, **lk); back, s2, _ = cv2.calcOpticalFlowPyrLK(G[f][0], g, q, None, **lk); u = q[:, 0]; ok = (s1[:, 0] > 0) & (s2[:, 0] > 0) & (np.abs(back - p).max((1, 2)) < .5) & (u[:, 0] > 2) & (u[:, 0] < w - 3) & (u[:, 1] > 2) & (u[:, 1] < h - 3); ok[ok] &= G[f][1][u[ok, 1].astype(int), u[ok, 0].astype(int)] == 0; p, X = q[ok], X[ok]; g = G[f][0]; tr.setdefault(f, []).append((p[:, 0] + .5, X))
                    if len(p) < 6: break
            for f, L in tr.items():
                if lo <= f < hi: P[f] = (np.concatenate([l[0] for l in L]), np.concatenate([l[1] for l in L]))
        for k in ks:
            if lo <= k < hi: P[k] = KF[k][1:]
        for f, (p, X) in P.items():
            if len(p) < 10: continue
            eo = pycolmap.AbsolutePoseEstimationOptions(); eo.ransac.max_error = 2.; z = pycolmap.estimate_and_refine_absolute_pose(p.astype(np.float64), X, cam, eo)
            if z is None: continue
            T = z['cam_from_world']; inl = z['inlier_mask']; pr = [(cam.img_from_cam(T * x), q) for x, q in zip(X[inl], p[inl])]; e = [np.linalg.norm(u - q) for u, q in pr if u is not None]; o[f] = np.r_[T.rotation.quat, T.translation, inl.sum(), np.median(e) if e else 9.]
        np.savez(f'{S}/ev_{r}_{W}.npz', f=np.array(sorted(o)), v=np.array([o[k] for k in sorted(o)])); print('scene', r, 'part', W, len(o), 'frames placed, median error', round(float(np.median([v[-1] for v in o.values()])), 3) if o else '-', flush=True)
elif mode == 'still':
    from scipy.spatial.transform import Rotation as Q; J = subs(); foc = J['foc']; sift = cv2.SIFT_create(3000, contrastThreshold=.008); bf = cv2.BFMatcher()
    def feat(im, m): g = cv2.createCLAHE(3., (8, 8)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); return sift.detectAndCompute(g, np.uint8(cv2.dilate(np.uint8(m > .05), np.ones((15, 15), np.uint8)) == 0) * 255)
    for r, s in enumerate(J['sub']):
        if s['dir']: continue
        a, b = s['a'], s['b']; z = {f: feat(im, m) for f, im, m in frames(a, b - a) if (f - a) % 2 == 0 or f == b - 1}; ref = a + (b - a) // 2 // 2 * 2; kr, dr = z[ref]; o = {ref: np.r_[0, 0, 0, 1., 0, 0, 0, 99, 0]}; base = {ref: Q.identity()}
        for f in sorted(z, key=lambda f: abs(f - ref)):
            k, d = z[f]
            if f == ref or d is None or len(k) < 12: continue
            for kf in (ref, min(base, key=lambda q: abs(q - f))):             # against the middle picture, or through the nearest one already placed
                k2, d2 = z[kf]
                if d2 is None: continue
                g = [p for p, q in bf.knnMatch(d, d2, k=2) if p.distance < .75 * q.distance]
                if len(g) < 10: continue
                u, v = (np.c_[(np.float64([x[i].pt for i in j]) - (w / 2, h / 2)) / foc, np.ones(len(j))] for x, j in ((k, [p.queryIdx for p in g]), (k2, [p.trainIdx for p in g]))); u /= np.linalg.norm(u, axis=1)[:, None]; v /= np.linalg.norm(v, axis=1)[:, None]; i = np.ones(len(u), bool)
                for _ in range(6): R_, _e = Q.align_vectors(u[i], v[i]); e = np.linalg.norm(u - R_.apply(v), axis=1) * foc; i = e < max(1.2, np.median(e) * 2)
                if i.sum() >= 8: base[f] = R_ * base[kf]; o[f] = np.r_[base[f].as_quat(), 0, 0, 0, i.sum(), np.median(e[i])]; break
        np.savez(f'{S}/ev_{r}_still.npz', f=np.array(sorted(o)), v=np.array([o[k] for k in sorted(o)])); print('scene', r, f'frames {a}-{b}: still camera,', len(o), 'pictures followed, error', round(float(np.median([v[-1] for v in o.values()])), 2), 'px, turns at most', round(float(np.degrees(max(Q.from_quat(v[:4]).magnitude() for v in o.values()))), 1), 'degrees')
elif mode == 'join':
    from scipy.spatial.transform import Rotation as Q; from scipy.signal import savgol_filter; J = subs(); SB = J['sub']; R = np.tile(np.eye(3), (N, 1, 1)); t = np.zeros((N, 3)); ok = np.zeros(N, bool); err = np.full(N, 9.); run = np.zeros(N, int); K = np.tile((J['foc'], w / 2, h / 2, 0.), (len(SB), 1)); pts, rgb, pr = [], [], []
    for r, s in enumerate(SB):
        a, b = s['a'], s['b']; run[a:b] = r; fs = sorted(glob.glob(f'{S}/ev_{r}_*.npz'))
        z = [np.load(x) for x in fs]; f = np.concatenate([x['f'] for x in z if len(x['f'])]).astype(int); v = np.concatenate([x['v'] for x in z if len(x['f'])]); o = np.argsort(f); f, v = f[o], v[o]; good = v[:, 8] < (1.5 if s['dir'] else 9); f, v = f[good], v[good]; q = v[:, :4].copy()
        for i in range(1, len(q)): q[i] = -q[i] if q[i] @ q[i - 1] < 0 else q[i]
        al = np.arange(a, b); q = np.stack([np.interp(al, f, q[:, j]) for j in range(4)], 1); T = np.stack([np.interp(al, f, v[:, 4 + j]) for j in range(3)], 1); q /= np.linalg.norm(q, axis=1)[:, None]; rr = Q.from_quat(q).as_matrix(); C = -np.einsum('nji,nj->ni', rr, T)
        if b - a > 9: C = savgol_filter(C, 7, 2, axis=0); q = savgol_filter(q, 5, 2, axis=0); q /= np.linalg.norm(q, axis=1)[:, None]; rr = Q.from_quat(q).as_matrix()       # takes the last tenth of a pixel of tremble out, keeps every real shake
        R[a:b], t[a:b] = rr, -np.einsum('nij,nj->ni', rr, C); ok[f] = True; err[f] = v[:, 8]; tag = f'scene {r}: frames {a}-{b} ({a / F:.1f}-{b / F:.1f} s of clean.mp4)'
        if not s['dir']: print(tag, 'still camera'); continue
        m = rec(s['dir']); K[r] = list(m.cameras.values())[0].params; X = [(p.xyz, p.color) for p in m.points3D.values() if p.track.length() > 3 and p.error < 1.5]; pts += [x[0] for x in X]; rgb += [x[1] for x in X]; pr += [r] * len(X); print(tag, f'{len(f)} of {b - a} placed, median error {np.median(v[:, 8]):.2f} px, worst gap', int(np.max(np.diff(np.r_[a, f, b - 1]))), 'frames,', len(X), 'points')
    np.savez_compressed(LF + '/world.npz', R=R, t=t, K=K, ok=ok, err=err, run=run, pts=np.array(pts).reshape(-1, 3), rgb=np.array(rgb).reshape(-1, 3), pr=np.array(pr, int), sub=np.array([(s['a'], s['b']) for s in SB]))
elif mode == 'show':
    d = np.load(LF + '/world.npz'); I = []
    for r, (a, b) in enumerate(d['sub']):
        k = d['pr'] == r
        if not k.any(): continue
        X = d['pts'][k]; f_, cx, cy, k1 = d['K'][r]
        for f in np.linspace(a, b - 1, 4).astype(int):
            _, im, m = next(frames(int(f), 1)); im = im.copy(); Y = X @ d['R'][f].T + d['t'][f]; v = Y[:, 2] > .1; u = Y[v, :2] / Y[v, 2:]; r2 = (u ** 2).sum(1, keepdims=True); u = u * (1 + k1 * r2) * f_ + (cx, cy); z = Y[v, 2]; zz = np.clip((np.log(z) - np.log(np.percentile(z, 5))) / (np.log(np.percentile(z, 95)) - np.log(np.percentile(z, 5)) + 1e-6), 0, 1)
            for (x, y), q in zip(u, zz):
                if 0 <= x < w and 0 <= y < h: cv2.circle(im, (int(x), int(y)), 2, tuple(int(e) for e in cv2.applyColorMap(np.uint8([[int(255 * (1 - q))]]), cv2.COLORMAP_TURBO)[0, 0]), -1, cv2.LINE_AA)
            cv2.putText(im, f'scene {r}  frame {f}  err {d["err"][f]:.2f}', (8, 24), 0, .7, (255, 255, 255), 2); I.append(cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA))
    I += [I[0] * 0] * (-len(I) % 4); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[i:i + 4]) for i in range(0, len(I), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
