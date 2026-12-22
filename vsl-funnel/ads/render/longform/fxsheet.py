"""two frames of every shot with all effects on.  python3 fxsheet.py W/N OUT.jpg [fr=.35,.72]"""
import sys, cv2, numpy as np, motion as M, pv
w, n = map(int, sys.argv[1].split('/')); M.load(); S = sorted([s for s in M.SHOTS], key=lambda s: s['t0']); S = S[len(S) * w // n:len(S) * (w + 1) // n]; I = []; fr = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '.35,.72').split(',')]
for s in S:
    for k in ([.5] if s['name'].startswith('morph_') else fr):
        for f, im, m in pv.frames(s['t0'] + (s['t1'] - s['t0']) * k, 1): i = cv2.resize(M.compose(im, m, f / M.F, pv.K), (432, 243), interpolation=cv2.INTER_AREA); cv2.putText(i, f"{f / M.F:.1f} {s['name'][:26]}", (5, 238), 0, .38, (0, 220, 255), 1, cv2.LINE_AA); I.append(i)
c = 7; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 88])
