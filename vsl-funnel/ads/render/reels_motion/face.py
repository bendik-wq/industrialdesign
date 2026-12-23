"""His head in every frame, for any framing (selfie or sit-down).  $MPV face.py I  -> $LF/face_I.npz (478 landmarks, 4K pixels)   python3 face.py join -> $LF/face.npz p[frame, 478, 2], $LF/head.npz h[frame] = x centre, top of his hair, left, right (4K pixels)"""
import os, sys, subprocess as sp, numpy as np
LF = os.environ['LF']; w, h = 960, 540
if sys.argv[1] != 'join':
    import mediapipe as mp; from mediapipe.tasks import python as T; from mediapipe.tasks.python import vision as V
    i = int(sys.argv[1]); d = V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=T.BaseOptions(model_asset_path=os.environ['FACE']), running_mode=V.RunningMode.VIDEO, num_faces=1, min_face_detection_confidence=.4, min_tracking_confidence=.4, min_face_presence_confidence=.4))
    r = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f'{LF}/px/rgb_{i}.mp4', '-vf', 'format=rgb24', '-f', 'rawvideo', '-'], stdout=sp.PIPE); o = []; n = 0
    while len(q := r.stdout.read(w * h * 3)) == w * h * 3:
        g = d.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(q, np.uint8).reshape(h, w, 3).copy()), n * 42); o.append(np.array([(p.x * 3840, p.y * 2160) for p in g.face_landmarks[0]], np.float32) if g.face_landmarks else np.full((478, 2), np.nan, np.float32)); n += 1
    np.savez_compressed(f'{LF}/face_{i}.npz', p=np.array(o)); print(i, n, 'seen', round(float(np.isfinite(np.array(o)[:, 0, 0]).mean()), 3)); sys.exit()
from scipy.ndimage import median_filter, gaussian_filter1d
P = np.concatenate([np.load(f'{LF}/face_{i}.npz')['p'] for i in range(4)]); N = len(P); ok = np.isfinite(P[:, 0, 0]); f = np.arange(N); assert ok.any(), 'no face at all'
for a in range(2): P[..., a] = np.stack([np.interp(f, f[ok], P[ok, k, a]) for k in range(478)], 1)
np.savez_compressed(LF + '/face.npz', p=P.astype(np.float32), ok=ok); fc = np.stack([P[:, [234, 454], 0].mean(1), P[:, 10, 1], np.ptp(P[:, [234, 454]], axis=1)[:, 0], P[:, 152, 1]], 1)     # centre x, forehead y, width, chin y
s, H, n = 4, np.zeros((N, 4), np.float32), 0
for i in range(4):
    p = sp.Popen(['ffmpeg', '-v', 'error', '-i', f'{LF}/px/a_{i}.mp4', '-vf', 'scale=480:270:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=sp.PIPE)
    while len(q := p.stdout.read(480 * 270)) == 480 * 270:
        m = np.frombuffer(q, np.uint8).reshape(270, 480) > 128; x, y, wd, ch = fc[n] / 8; fh = ch - y; wd = max(wd, fh * .62); a, b = int(max(0, x - wd * .42)), int(min(480, x + wd * .42) + 1); c = m[:int(max(1, min(270, y + 2))), a:b].mean(1) > .3 if b > a else np.zeros(1, bool); t = 0
        for r in range(len(c) - 1, -1, -1):                                 # walk up from the forehead through his hair
            if not c[r]: t = r + 1; break
        lo, hi = int(np.clip(t + .16 * (ch - t), 0, 269)), int(np.clip(t + .5 * (ch - t), 1, 270)); band = m[lo:max(hi, lo + 1)].mean(0) > .5; l = r_ = int(np.clip(x, 0, 479))
        while l > 0 and band[l - 1] and x - l < wd * .85: l -= 1
        while r_ < 479 and band[r_ + 1] and r_ - x < wd * .85: r_ += 1
        if r_ - l < wd * .7: l, r_ = x - wd * .58, x + wd * .58
        H[n] = ((l + r_) / 2 * 8, t * 8, l * 8, r_ * 8); n += 1
assert n == N, (n, N); H = gaussian_filter1d(median_filter(H, (9, 1)), 2.2, axis=0); np.savez(LF + '/head.npz', h=H.astype(np.float32)); print('head', N, 'frames, face seen in', f'{ok.mean():.1%}', 'median x, top, left, right', np.median(H, 0).round())
