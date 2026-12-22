"""Fast preview on the small footage copy (needs proxy.py parts).  All times are edited-timeline seconds.
    python3 pv.py still act_3 T,T,T OUT.jpg [cols]      sheet of stills (960 wide each, scaled to 640)
    python3 pv.py strip act_3 T0 T1 N OUT.jpg [cols]    N evenly spaced frames: read the motion
    python3 pv.py clip act_3 T0 T1 OUT.mp4              960x540 video, no sound
    python3 pv.py check act_3                           per shot: speed, how much moves, longest freeze, strokes over his face, words off screen; plus gaps between shots
act may be 'all' or a comma list."""
import os, subprocess as sp, sys, time
import cv2, numpy as np
import motion as M
cv2.setNumThreads(1); LF, F = M.LF, M.F; w, h = 960, 540; K = w / 3840; PT = [tuple(map(int, open(f'{LF}/px/part_{i}').read().split())) for i in range(4)]
def frames(t0, n):
    f = min(round(t0 * F), PT[-1][1] - n); left = n
    while left > 0:
        i = next(i for i, (a, b) in enumerate(PT) if a <= f < b); k = min(left, PT[i][1] - f); P = [sp.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{max(0, (f - PT[i][0]) / F - .004):.4f}', '-i', f'{LF}/px/{c}_{i}.mp4', '-frames:v', str(k), '-vf', 'format=' + pf, '-f', 'rawvideo', '-'], stdout=sp.PIPE) for c, pf in (('rgb', 'bgr24'), ('a', 'gray'))]
        for j in range(k): yield f + j, np.frombuffer(P[0].stdout.read(w * h * 3), np.uint8).reshape(h, w, 3), np.frombuffer(P[1].stdout.read(w * h), np.uint8).reshape(h, w).astype(np.float32) / 255
        for p in P: p.stdout.close(); p.wait()
        f += k; left -= k
def sheet(I, out, cols): I = [cv2.resize(i, (640, 360), interpolation=cv2.INTER_AREA) for i in I]; I += [I[0] * 0] * (-len(I) % cols); cv2.imwrite(out, np.vstack([np.hstack(I[k:k + cols]) for k in range(0, len(I), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
def label(i, f): cv2.putText(i, f'{f / F:.2f}', (8, h - 10), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 220, 255), 2, cv2.LINE_AA); return i
if __name__ == '__main__':
    mode, act = sys.argv[1:3]; M.load(None if act == 'all' else act.split(','))
    if mode in ('still', 'strip'):
        if mode == 'still': T, o, c = [float(x) for x in sys.argv[3].split(',')], sys.argv[4], sys.argv[5:]
        else: T, o, c = list(np.linspace(float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]))), sys.argv[6], sys.argv[7:]
        sheet([label(M.compose(im, m, f / F, K).copy(), f) for t in T for f, im, m in frames(t, 1)], o, int(c[0]) if c else 4)
    elif mode == 'clip':
        a, b, o = float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]; e = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24000/1001', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-threads', '2', o], stdin=sp.PIPE)
        for f, im, m in frames(a, round((b - a) * F)): e.stdin.write(M.compose(im, m, f / F, K).tobytes())
        e.stdin.close(); e.wait()
    elif mode == 'check':
        S = sorted(M.SHOTS, key=lambda s: s['t0']); last = None
        for s in S:
            if act != 'all' and s['mod'] not in act.split(','): continue
            n = max(3, int((s['t1'] - s['t0']) * 6)); prev = None; mv = []; ms = []; face = 0; warn = []
            for i in range(n):
                T = s['t0'] + (s['t1'] - s['t0']) * (i + .5) / n; bg = np.zeros((h, w, 3), np.uint8); t = time.time()
                try: later = M.draw(bg, T, K)
                except Exception as e: warn.append(f'ERROR at {T:.2f}: {e!r}'); break
                fr = np.zeros_like(bg); M.over(fr, later); ms.append((time.time() - t) * 1000); hd = M.head(T); x0, x1, y0 = (int(v * K) for v in (hd['left'], hd['right'], hd['top'])); y1 = int(y0 + (x1 - x0) * 1.35); face = max(face, float((fr[max(0, y0):y1, x0:x1].max(2) > 40).mean())); g = cv2.GaussianBlur(np.maximum(bg, fr).max(2), (0, 0), 2)
                if prev is not None: mv.append(float((cv2.absdiff(g, prev) > 14).mean()))
                prev = g
            still = run = 0
            for v in mv: run = run + 1 if v < .0008 else 0; still = max(still, run)
            gap = '' if last is None or s['t0'] - last < 12 else f"  <-- {s['t0'] - last:.0f}s quiet before"; last = max(last or 0, s['t1'])
            if face > .02: warn.append(f'FRONT STROKES ON HIS FACE {face:.0%}')
            if ms and np.mean(ms) > 60: warn.append('slow')
            print(f"{s['t0']:7.1f}-{s['t1']:7.1f} {s['name'][:26]:26s} {np.mean(ms) if ms else 0:4.0f} ms  moving {np.mean([v > .0008 for v in mv]) if mv else 0:4.0%}  longest freeze {still / 6:4.1f}s{gap}", *warn)
