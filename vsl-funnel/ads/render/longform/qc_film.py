"""Check a finished film frame by frame.  python3 qc_film.py scan FILM W FRAMES DIR  (W = 0..3, run all four in parallel)   then   python3 qc_film.py look FRAMES DIR
Lists black / white / frozen frames, single frames unlike both neighbours, and bright window blue showing through in dark scenes; writes DIR/odd.jpg to look at. A hand sweeping past the lens also shows up: always look before fixing."""
import sys, subprocess, numpy as np
F = 24000 / 1001; w, h = 160, 90
if sys.argv[1] == 'scan':
    f, k, T, Q = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; a, b = T * k // 4, T * (k + 1) // 4; r = []
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{max(0, (a - .5) / F):.5f}', '-i', f, '-frames:v', str(b - a), '-an', '-fps_mode', 'passthrough', '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while len(q := p.stdout.read(w * h * 3)) == w * h * 3: r.append(np.frombuffer(q, np.uint8))
    np.save(f'{Q}/fr{k}.npy', np.array(r)); print(k, len(r), 'of', b - a); sys.exit(len(r) != b - a)
import cv2
T, Q = int(sys.argv[2]), sys.argv[3]; R = np.concatenate([np.load(f'{Q}/fr{k}.npy') for k in range(4)]).astype(np.int16); assert len(R) == T, len(R)
m = R.mean(1); d1 = np.abs(R[1:] - R[:-1]).mean(1); d2 = np.abs(R[2:] - R[:-2]).mean(1); g = np.minimum(d1[:-1], d1[1:]) - d2; odd = [int(i + 1) for i in np.argsort(-g)[:14] if g[i] > 1]
print('black', np.where(m < 4)[0][:20], 'white', np.where(m > 235)[0][:20], 'frozen', np.where(d1 == 0)[0][:20], 'odd', odd)
V = R.reshape(T, h, w, 3); r, gg, b = V[..., 0], V[..., 1], V[..., 2]; dark = np.median(V[:, :60].mean(3).reshape(T, -1), 1) < 45; n = ((b > 165) & (b - r > 30) & (gg > r) & (b >= gg)).reshape(T, -1).sum(1); lk = np.where(dark & (n >= 6))[0]; print('window blue in dark scenes', len(lk), lk[:60])
if odd: cv2.imwrite(Q + '/odd.jpg', np.vstack([np.hstack([cv2.putText(cv2.resize(V[min(max(k, 0), T - 1)].astype(np.uint8)[..., ::-1], (272, 153)).copy(), str(k), (5, 15), 0, .45, (0, 255, 255), 1) for k in range(i - 3, i + 4)]) for i in odd]))
