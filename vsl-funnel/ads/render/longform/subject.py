"""Where is he? Low-res silhouette twice a second over the whole video, so drawings can be fitted beside his head.  python3 subject.py part W/N | merge   -> $LF/subject.npz (t, m[n,54,96])"""
import os, subprocess as sp, sys, glob, numpy as np, cv2, onnxruntime as ort
LF = os.environ['LF']; F = 24000 / 1001; T = int(os.environ['TOTAL']) / F
if sys.argv[1] == 'merge':
    d = [np.load(f) for f in sorted(glob.glob(LF + '/subj_*.npz'))]; t = np.concatenate([x['t'] for x in d]); o = np.argsort(t); np.savez_compressed(LF + '/subject.npz', t=t[o], m=np.concatenate([x['m'] for x in d])[o]); print(len(t)); sys.exit()
w, n = map(int, sys.argv[2].split('/')); a, b = T * w / n, T * (w + 1) / n; so = ort.SessionOptions(); so.intra_op_num_threads = 1; s = ort.InferenceSession(os.environ['RVM'], so, providers=['CPUExecutionProvider'])
p = sp.Popen(['ffmpeg', '-v', 'error', '-ss', str(a), '-skip_frame', 'noref', '-threads', '2', '-i', os.environ.get('SMALL', os.environ['SRC']), '-t', str(b - a), '-vf', 'fps=2,scale=640:360:flags=area,format=rgb24', '-f', 'rawvideo', '-'], stdout=sp.PIPE); ts, ms = [], []; z = [np.zeros((1, 1, 1, 1), np.float32)] * 4
while len(q := p.stdout.read(640 * 360 * 3)) == 640 * 360 * 3:
    x = np.frombuffer(q, np.uint8).reshape(360, 640, 3).astype(np.float32).transpose(2, 0, 1)[None] / 255; al = s.run(['pha'], dict(src=x, r1i=z[0], r2i=z[1], r3i=z[2], r4i=z[3], downsample_ratio=np.array([.8], np.float32)))[0][0, 0]; ms.append((cv2.resize(al, (96, 54), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)); ts.append(a + (len(ts) + .5) / 2)
np.savez_compressed(f'{LF}/subj_{w}.npz', t=np.array(ts), m=np.array(ms)); print(w, len(ts))
