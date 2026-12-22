import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_2_lib import *
import json
# three different tracks, one cup.  every ramp = (x0,z0,x1,z1) of its top edge; saved so the pen draws the same thing the marble rolls on
A = [(-9.5, 4.3, -7.7, 3.7), (-5.5, 2.75, -7.7, 2.05), (-10., 1.15, -7.1, -.15)]
B = [(9.5, 4.5, -1.7, 2.3)]
C = []        # the third one just bounces off his shoulder
CUP = (-6.7, -3.7, -2.95, -1.)      # left, right, floor, rim
S = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [0, .25, 2.7]
new(-9.); [seg_box(*r, th=.2, y=.5, d=3, friction=.5, bounce=.1) for r in A + B + C]; lane(-.05, 1.05); box((-2.5, .5, -1.95), (1.6, 3, .3), rot=(0, -.2, 0), passive=True, bounce=1.); x0, x1, z0, z1 = CUP
box(((x0 + x1) / 2, .5, z0 - .1), (x1 - x0, 3, .2), passive=True, bounce=.05); box((x0 - .1, .5, (z0 + z1) / 2), (.2, 3, z1 - z0), passive=True, bounce=.1); box((x1 + .1, .5, (z0 + z1) / 2), (.2, 3, z1 - z0), passive=True, bounce=.1); box((-9.9, .5, 1.6), (.2, 3, 2.4), passive=True, bounce=.2)
M = [ball((-9.1, .5, 5.0), .46, start=S[0] + .05, bounce=.3), ball((9., .5, 5.3), .46, start=S[1] + .05, bounce=.2), ball((-2.5, .5, 6.2), .46, start=S[2] + .05, bounce=.62)]
bake('a2_marbles', M, 8.2); d = np.load(LF + '/sims/a2_marbles.npz')['loc']
json.dump(dict(R=A + B + C, CUP=CUP), open(LF + '/sims/a2_marbles.json', 'w'))
for i in range(3): p = d[:, i]; k = np.nonzero((p[:, 2] < z1 - .3) & (p[:, 0] > x0) & (p[:, 0] < x1))[0]; print(i, 'in cup at', k[0] / FPS if len(k) else None, 'end', p[-1].round(2), 'path', p[::12, [0, 2]].round(1).tolist())
