"""They ghosted me for 3 months. One line runs from his hand, over a squeaky wheel, to an owner's shop. Calls, texts and emails sit on it as real weight. It hangs dead for three months; then the owner picks up and it snaps taut.
Physics: ../lab/physics.py, baked by ../longform/sims/physics_ghosted.py (python3 physics_ghosted.py [name])."""
import vert as V; from vert import at, end, cam
from motion import *; from motion import _c, _r
from vert import at                                                        # (motion has an at() of its own)
import physics as P; from physics import A, flock, take, rope_ink, wheel_ink
G = (110, 116, 116)                                                        # a thing that has gone quiet
WC, WR = A((-3.75, .6, 5.35)), .95                                         # the wheel
SHOP = A((4.05, .6, 4.55)); TIE = A((3.0, .6, 5.95))                        # the owner's place, and where the line is tied to it
HANDP = A((-3.6, .6, -6.5))                                                # his end, down behind his shoulder
# ---------------------------------------------------------------- times, all from his words
t10 = at('10'); tSpoke, tThree, tAway = at('spoke'), at('three owners'), at('told me')
CUT1 = 8.30
# ---------------------------------------------------------------- props
def shop(c, pos=SHOP, s=1., col=WH, lit=0., w=14, door=0., p=1., kick=0.):
    """the owner's place: awning, door, window. lit 0..1 = the light goes on inside"""
    pos = A(pos) + (kick, 0, 0); q = lambda x, z: pos + A((x * s, 0, z * s)); W_ = 1.0; body = [q(-W_, 0), q(-W_, 1.5), q(W_, 1.5), q(W_, 0)]
    c.fill(c.px(body)); c.path([q(-W_ - .35, 0), q(W_ + .35, 0)], col, w, p, seed=21); c.path(body[::1], col, w, p, seed=22)
    win = [q(-.78, .55), q(-.78, 1.22), q(.12, 1.22), q(.12, .55), q(-.78, .55)]; dr = [q(.36, 0), q(.36, 1.2), q(.82, 1.2), q(.82, 0)]
    if lit > 0: c.fill(c.px(win[:4]), mix(CARD, GRN, .5 * lit)); c.fill(c.px(dr), mix(CARD, GRN, .5 * lit))
    c.path(win, mix(col, GRN, lit), w * .75, p, seed=23); c.path(dr, mix(col, GRN, lit), w * .75, p, seed=24)
    aw = [q(-W_ - .22, 1.5), q(-W_ + .02, 2.1), q(W_ - .02, 2.1), q(W_ + .22, 1.5)]; n = 5; sc = [q(-W_ - .22 + (2 * W_ + .44) * (i + u) / n, 1.5 - .2 * math.sin(math.pi * u)) for i in range(n) for u in np.linspace(0, 1, 6)[:-1]] + [aw[3]]; c.fill(c.px(aw + sc[::-1])); c.path(aw[:], col, w, p, seed=25); c.path(sc, col, w * .85, p, seed=26)
    for i in range(1, n): c.path([q(-W_ + .02 + (2 * W_ - .04) * i / n, 2.1), q(-W_ - .22 + (2 * W_ + .44) * i / n, 1.5)], col, w * .6, p, seed=26 + i)
def bracket(c, pos=WC, w=13, col=WH, top=8.6):
    c.path([A(pos) + (0, .05, 0), A(pos) + (0, .05, top - pos[2])], col, w, seed=41)
# ---------------------------------------------------------------- 1  "how many calls did you make? ... like 10"   2  "three owners ... told me to go away"
FALL = [0., 0., .30, .72, 1.12, 1.50, 1.86, 2.20, 2.52, t10 - .22]         # ten calls come down and sit on the line like birds
@shot(-1, CUT1 - .02)                                                      # (starts before the reel, so the very first frame is already full)
def ten_calls(c, t):
    t -= 1
    k = take('ph_ten'); X = k.at(t); pz = k.pose(t); no = ease(seg(t, tAway - .12, .12)); bad = [9, 8, 7]
    bracket(c); wheel_ink(c, WC, WR, float(k.more['turn'][k._u(t)[0]])); col = [WH] * 10
    for j, i in enumerate(bad): e = ease(seg(t, tThree + j * .22, .25)); col[i] = mix(mix(WH, GRN, e), RED, ease(seg(t, tAway + .02 + .1 * j, .12)))
    shop(c, col=mix(WH, RED, no), door=no); rope_ink(c, X[k.rope(0)], WH); flock(c, pz, k.kind, k.size, col, 16)
    n = 2 + sum(t > a + .24 for a in FALL[2:]); b = 1 + .16 * math.exp(-9 * max(0, t - [a + .24 for a in FALL][n - 1])) * (n > 2)
    c.say(str(n), (0, .5, 3.15), 1.75 * b, 1, e=ease(seg(t, 4.35, .4)))
# ---------------------------------------------------------------- the camera
cam(0, 1.0, d=0); cam(CUT1, V.S0, d=0)
