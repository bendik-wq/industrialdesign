"""track his hands over the whole film (MediaPipe landmarks on the small footage copy).  $MPV hands.py I -> $LF/hands_I.npz: p[frame, 2, 21, 2] in 4K pixels, nan = no hand"""
import os, sys, subprocess as sp, numpy as np, mediapipe as mp
from mediapipe.tasks import python as T; from mediapipe.tasks.python import vision as V
i = int(sys.argv[1]); LF = os.environ['LF']; w, h = 960, 540; d = V.HandLandmarker.create_from_options(V.HandLandmarkerOptions(base_options=T.BaseOptions(model_asset_path=os.environ['HANDS']), running_mode=V.RunningMode.VIDEO, num_hands=2, min_hand_detection_confidence=.45, min_tracking_confidence=.45, min_hand_presence_confidence=.45))
r = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f'{LF}/px/rgb_{i}.mp4', '-vf', 'format=rgb24', '-f', 'rawvideo', '-'], stdout=sp.PIPE); out = []; n = 0
while len(q := r.stdout.read(w * h * 3)) == w * h * 3:
    P = np.full((2, 21, 2), np.nan, np.float32); g = d.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(q, np.uint8).reshape(h, w, 3).copy()), n * 42)
    for k, l in enumerate(g.hand_landmarks[:2]): P[k] = [(p.x * 3840, p.y * 2160) for p in l]
    out.append(P); n += 1
np.savez_compressed(f'{LF}/hands_{i}.npz', p=np.array(out)); print(i, n, float(np.isfinite(np.array(out)[:, 0, 0, 0]).mean()))
