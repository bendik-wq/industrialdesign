"""4K render of the motion acts (acts/act_*.py through motion.py). Resumable; stretches with nothing drawn are copied losslessly.
    python3 film_motion.py plan | time | render W/N | join   (join writes $LF/list_m.txt for stitch.py; HEAD/HEADN = finished intro piece)"""
import os, subprocess as sp, sys, time
import cv2, numpy as np
A = sys.argv[1:]; sys.argv = ['film_long', 'none']; import film_long as L; import motion as M
M.load(); W, H, F = L.W, L.H, L.F; OUT = L.LF + '/chx'; os.makedirs(OUT, exist_ok=True); CH = []
for i, (a, b) in enumerate(zip(L.K, L.K[1:])):
    if b > L.START: CH.append((i, max(a, L.START), b, any(M.live(f / F) for f in range(a, b, 6)) or M.live((b - 1) / F)))
def matte(im, mt):
    m = mt(im); sk = L.skin(im); miss = (sk > 0) & (cv2.resize(m, (480, 270), interpolation=cv2.INTER_AREA) < .6)
    if cv2.morphologyEx(miss.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).sum() > 250: q = cv2.GaussianBlur(cv2.dilate(sk, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.6); m = np.maximum(m, cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1))
    return m
def one(im, t, mt):
    if not M.live(t): mt.reset(); return im
    drawn = M.lit(t) > .004 or any(s['t0'] <= t <= s['t1'] + .45 for s in M.SHOTS)
    return M.compose(im, matte(im, mt) if drawn else None, t, 1.)
if A[0] == 'plan': d = [c for c in CH if c[3]]; print(len(M.SHOTS), 'shots', round(sum(s['t1'] - s['t0'] for s in M.SHOTS) / 60, 1), 'min; render', len(d), 'of', len(CH), 'chunks,', sum(c[2] - c[1] for c in d), 'frames')
elif A[0] == 'time':
    mt = L.Matte()
    for s in M.SHOTS[::max(1, len(M.SHOTS) // 10)]:
        t = (s['t0'] + s['t1']) / 2; f = round(t * F); r = L.reader(f, 2); q = [np.frombuffer(r.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3) for _ in (0, 1)]; one(q[0], f / F, mt); a = time.time(); one(q[1], (f + 1) / F, mt); print(s['name'], round(time.time() - a, 2), 's')
elif A[0] == 'render':
    w, n = map(int, A[1].split('/')); mt = L.Matte()
    for i, a, b, r in [c for c in CH if c[3] and not os.path.exists(f"{OUT}/{c[0]:03d}.mp4")][w::n]:
        o = f'{OUT}/{i:03d}.mp4'
        if os.path.exists(o): continue
        rd = L.reader(a, b - a); mt.reset(); c = 0; e = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-framerate', '24000/1001', '-i', '-', '-vf', f'scale=out_range=tv:out_color_matrix=bt709:flags={L.FL},format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-threads', '2', '-x264-params', 'zones=0,99999,b=1.5:chromaloc=0', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '24000', o + '.tmp.mp4'], stdin=sp.PIPE)
        for f in range(a, b): e.stdin.write(one(np.frombuffer(rd.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3), f / F, mt).tobytes()); c += 1
        e.stdin.close(); assert e.wait() == 0; rd.wait(); os.rename(o + '.tmp.mp4', o); print(i, c, flush=True)
elif A[0] == 'join':
    P = [(os.environ['HEAD'], 0)] if 'HEAD' in os.environ else []; run = []
    def flush():
        if run: a, b = run[0][1], run[-1][2]; o = f'{OUT}/copy_{run[0][0]:03d}.mp4'; sp.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{a / F + .004:.4f}', '-i', L.SRC, '-map', '0:v:0', '-c', 'copy', '-frames:v', str(b - a), '-video_track_timescale', '24000', '-avoid_negative_ts', 'make_zero', o], check=True); P.append(o); run.clear()
    for c in CH:
        if c[3]: flush(); P.append(f'{OUT}/{c[0]:03d}.mp4')
        else: run.append(c)
    flush(); open(L.LF + '/list_m.txt', 'w').write(''.join(f"file '{p[0] if isinstance(p, tuple) else p}'\n" for p in P)); print(len(P), 'pieces')
