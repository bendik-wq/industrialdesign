import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bake import *
# 5. a rope goes slack: chain of short rods, both ends held, his end lets go at 2.0 s (shot starts 824.4)
new(scale=1.6); n = 18; a, b = np.array((1.2, .4, .6)), np.array((5.3, .4, .7)); L = np.linalg.norm(b - a) / n; box((6, .4, -1.45), (12, 4, .5), passive=True, friction=.9)
R = [disc(tuple(a + (b - a) * (i + .5) / n), .07, L * .8, rot=(0, 0, math.pi / 2), mass=.3, n=8) for i in range(n)]
for o in R: o.rigid_body.linear_damping = .3; o.rigid_body.angular_damping = .5
R[0].rigid_body.kinematic = True; R[0].rigid_body.keyframe_insert('kinematic', frame=0); R[0].rigid_body.kinematic = False; R[0].rigid_body.keyframe_insert('kinematic', frame=round(2.0 * FPS))
A = box(tuple(b + (.1, 0, 0)), (.1, .1, .1), passive=True)
for i in range(n): h = hinge(R[i], R[i + 1] if i < n - 1 else A, tuple(a + (b - a) * (i + 1) / n)); h.rigid_body_constraint.type = 'POINT'
bake('a4_rope', R, 5)
