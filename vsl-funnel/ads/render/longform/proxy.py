"""Small copy of the footage with his cut-out, so scenes preview in a blink.  python3 proxy.py W/N  -> $LF/px/{rgb,a}_W.mp4 (960x540, every frame)   python3 proxy.py head -> $LF/head.npz (his head, every frame)"""
import os, subprocess as sp, sys, numpy as np
LF, SRC = os.environ['LF'], os.environ['SRC']; FPS = os.environ.get('FPS', '24000/1001'); F = int(FPS.split('/')[0]) / int(FPS.split('/')[1]); TOT = int(os.environ['TOTAL']); K = [round(float(x) * F) for x in open(LF + '/keys.txt').read().split()] + [TOT]; w, h = 960, 540
if sys.argv[1] == 'head':
    out = []
    for i in range(int(sys.argv[2])):
        p = sp.Popen(['ffmpeg', '-v', 'error', '-i', f'{LF}/px/a_{i}.mp4', '-vf', 'scale=240:135:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=sp.PIPE)
        while len(q := p.stdout.read(240 * 135)) == 240 * 135:
            m = np.frombuffer(q, np.uint8).reshape(135, 240) > 128; out.append(m)
    M = np.array(out); H = np.zeros((len(M), 4), np.float32); last = (120, 20, 90, 150)
    for f, m in enumerate(M):
        prof = m.sum(1); best = None
        lab = m[:, 60:190]; rows = np.nonzero(lab.sum(1) > 12)[0]          # his head sits in the middle half of the frame; hands come from the sides
        if len(rows):
            top = rows[0]; band = lab[top + 6:top + 26]; c = np.nonzero(band.mean(0) > .5)[0]
            if len(c) > 8 and len(c) < 70: best = (60 + (c[0] + c[-1]) / 2, top, 60 + c[0], 60 + c[-1])
        last = best or last; H[f] = last
    from scipy.ndimage import median_filter, gaussian_filter1d
    H = gaussian_filter1d(median_filter(H, (13, 1)), 2.5, axis=0) * 16; np.savez(LF + '/head.npz', h=H); print(H.shape, H.mean(0)); sys.exit()
import onnxruntime as ort
i, n = map(int, sys.argv[1].split('/')); C = [K[round((len(K) - 1) * j / n)] for j in range(n + 1)]; a, b = C[i], C[i + 1]; so = ort.SessionOptions(); so.intra_op_num_threads = 1; s = ort.InferenceSession(os.environ['RVM'], so, providers=['CPUExecutionProvider'])
rd = sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, a / F - .004):.4f}', '-threads', '1', '-i', SRC, '-frames:v', str(b - a), '-vf', f'scale={w}:{h}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], stdout=sp.PIPE)
enc = lambda f, pf, q: sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', pf, '-s', f'{w}x{h}', '-r', FPS, '-i', '-', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', q, '-g', '48', '-pix_fmt', 'yuv420p', '-threads', '1', f], stdin=sp.PIPE); A, B = enc(f'{LF}/px/rgb_{i}.mp4', 'rgb24', '17'), enc(f'{LF}/px/a_{i}.mp4', 'gray', '14'); z = [np.zeros((1, 1, 1, 1), np.float32)] * 4; c = 0
while len(q := rd.stdout.read(w * h * 3)) == w * h * 3:
    x = np.frombuffer(q, np.uint8).reshape(h, w, 3).astype(np.float32).transpose(2, 0, 1)[None] / 255; al, *z = s.run(['pha', 'r1o', 'r2o', 'r3o', 'r4o'], dict(src=x, r1i=z[0], r2i=z[1], r3i=z[2], r4i=z[3], downsample_ratio=np.array([.5], np.float32))); A.stdin.write(q); B.stdin.write((np.clip((al[0, 0] - .04) / .92, 0, 1) * 255).astype(np.uint8).tobytes()); c += 1
for p in (A, B): p.stdin.close(); p.wait()
open(f'{LF}/px/part_{i}', 'w').write(f'{a} {b}'); print(i, c, b - a)
