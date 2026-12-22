"""find frames where a hand was lost by the cut-out: skin in the footage that is dark in the render.  python3 misses.py W/N"""
import os, sys, subprocess as sp, contextlib, io
w, n = map(int, sys.argv[1].split('/')); sys.argv = ['x', 'plan']
with contextlib.redirect_stdout(io.StringIO()): import film_long as L
import cv2, numpy as np
C = [c for c in L.CH if c[3]]; rd = lambda a: sp.Popen(['ffmpeg', '-v', 'error', '-threads', '1', *a, '-vf', 'scale=480:270:flags=area,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE)
for i, a, b, _ in C[w::n]:
    P = rd(['-ss', f'{a / L.F - .004:.4f}', '-i', L.SRC, '-frames:v', str(b - a)]); Q = rd(['-i', f'{L.LF}/ch/{i:03d}.mp4']); bad = []
    for f in range(a, b):
        x, y = (np.frombuffer(p.stdout.read(480 * 270 * 3), np.uint8).reshape(270, 480, 3) for p in (P, Q)); s = L.skin(x) > 0; k = s & (y.max(2) < x.max(2) * .72); k = cv2.morphologyEx(k.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).sum()
        if k > 250: bad.append((f, int(k)))
    if bad: print(i, len(bad), bad[:6], flush=True)
print('done')
