import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bake import *
# 7. sand in an hourglass, in the glass's own frame: the glass stands still and gravity turns over (shot starts 865.6; it flips at 868.9)
s = new(); K = []; random.seed(1); G = 9.81 * 1.0
lerp_ = lambda z: 1.12 - (z + 1.4) * .77
def wall(a, b): a, b = np.array(a), np.array(b); m = (a + b) / 2; d = b - a; l = float(np.hypot(*d)); n = np.array((d[1], -d[0])) / l * .15; m = m + n; K.append(box((m[0], 0, m[1]), (l + .1, 1, .3), rot=(0, -math.atan2(d[1], d[0]), 0), passive=True, friction=.05, bounce=0))
P = [(-1.25, -2), (-1.25, -1.35), (-.27, -.08), (-.27, .08), (-1.25, 1.35), (-1.25, 2), (1.25, 2), (1.25, 1.35), (.27, .08), (.27, -.08), (1.25, -1.35), (1.25, -2)]
for i in range(12): wall(P[i - 1][::1], P[i][::1])
[box((0, y, 0), (4, .2, 6), passive=True, friction=0) for y in (-.27, .27)]
B, z = [], -1.86
while len(B) < 84:
    hw = 1.12 if z < -1.4 else lerp_(z); n = int(2 * hw / .215) + 1; B += [ball(((i - (n - 1) / 2) * .213, random.uniform(-.05, .05), z), .1, friction=.05, bounce=.05, mass=.1) for i in range(n)]; z += .2
F0, F1 = round(3.3 * FPS), round(4.1 * FPS)
for o in K:                                                                       # the glass itself turns over
    x, z, a = o.location.x, o.location.z, o.rotation_euler.y; o.rigid_body.kinematic = True
    for f in range(F0, F1 + 1):
        u = (f - F0) / (F1 - F0); g = math.pi * u * u * (3 - 2 * u); o.location = (x * math.cos(g) + z * math.sin(g), 0, -x * math.sin(g) + z * math.cos(g)); o.rotation_euler = (0, a + g, 0); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
bake('a4_sand', B, 9)
