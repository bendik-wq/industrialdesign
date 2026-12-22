"""contact sheet of an act: every shot at N moments.  python3 review.py act_3 OUT.jpg [fractions=.22,.5,.82] [cols=6]"""
import sys, cv2, numpy as np, motion as M, pv
act, out = sys.argv[1:3]; fr = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '.22,.5,.82').split(',')]; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6; M.load(); S = sorted([s for s in M.SHOTS if act == 'all' or s['mod'] == act or s['name'] in act.split(',')], key=lambda s: s['t0']); I = []
for s in S:
    for k in fr:
        for f, im, m in pv.frames(s['t0'] + (s['t1'] - s['t0']) * k, 1): i = cv2.resize(M.compose(im, m, f / M.F, pv.K), (432, 243), interpolation=cv2.INTER_AREA); cv2.putText(i, f"{f / M.F:.1f} {s['name'][:22]}", (5, 238), cv2.FONT_HERSHEY_SIMPLEX, .4, (0, 220, 255), 1, cv2.LINE_AA); I.append(i)
I += [I[0] * 0] * (-len(I) % cols); cv2.imwrite(out, np.vstack([np.hstack(I[k:k + cols]) for k in range(0, len(I), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 86])
