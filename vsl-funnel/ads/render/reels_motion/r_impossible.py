"""impossible: "They said it was impossible." One object, two places to stand.
Everybody who teaches this looks at 100% vendor finance from the same spot, and from there it is the triangle that cannot exist. Then we step to his side, and the very same three beams are an open door, with daylight in it."""
import math
import numpy as np, cv2
import vert as V, motion as M, impossible as I, flow
from motion import *
from vert import at, end, cam, CAPY, MUTE
R = V.R; END = R['len']; A = lambda *v: np.array(v[0] if len(v) == 1 else v, float)
def cut(t): return min((q[0] / F for q in R['seg']), key=lambda q: abs(q - t)) - .0205       # the cut in his footage nearest to second t, half a frame early
CB, CB2, CC, CC2, CD, CE, CF, CF2, CF3, CG = map(cut, (12.35, 17.89, 19.39, 28.45, 31.36, 47.09, 48.51, 51.43, 54.10, 57.18))
DOOR = I.Door(n=6, th=40, wd=5.6); TH = 40.; U1, Z1 = 6.7 / (I.S * 8), 2.6; U2, Z2 = 1.55, -.02
tTurn = at('never seen something') - .35
def hero(T):
    """where the object is and from where we look at it: yaw, x, z, u"""
    a = ease((T - tTurn) / 2.1); b = ease((T - tTurn - .25) / 1.85); return a * TH, 0., lerp(Z1, Z2, b), U1 * (U2 / U1) ** b
def light(T): return 1.
M.lit = light
def day(T): return ease((hero(T)[0] / TH - .12) / .6)
def room_yaw(T): return -math.radians(hero(T)[0]) * .30
def daylight(bg, ctx):
    T = ctx['T']; a = day(T)
    if a < .004: return bg
    w, h = ctx['size']; O = M.office(); im = O.view(M.SRCF(T), buf=False, size=(w, h), V=ctx['view'], yaw=room_yaw(T))[0]; q = DOOR.hole(*hero(T)) * ctx['K']; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], int(255 * a), cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; return cv2.blendLinear(im, bg, m, 1 - m)
M.HOOKS['room'].append(daylight)
def stand(c, T): flow.still(c); c.oy = room_yaw(T) / .34; c.op_ = 0.; c.cam()
def words(c, T, a=1.):
    y, x, z, u = hero(T); d = -.85 * ease((y - 14) / 24); c.words('100% VENDOR FINANCE', DOOR.quad('sign', -1.85 + d, 3.55 + d, y, x, z, u, lo=.2, hi=.86), 1, WH)
    if y < TH - 3: c.words('IMPOSSIBLE', DOOR.quad('left', 1.9, 5.7, y, x, z, u, lo=.18, hi=.86), 1, RED); c.words('SCAM', DOOR.quad('right', 1.6, 3.8, y, x, z, u, lo=.14, hi=.82), 1, RED)
cam(0, 1.0, d=0); CAPY.append((0, 999, 590))
@shot(CC, CE)
def turn(c, t):
    T = c.T; stand(c, T); y, x, z, u = hero(T); DOOR.draw(c, y, x, z, u, w=15 + 3 * day(T)); words(c, T)
    if day(T) > 0: c.glow((0, 1., 0), 3.5, WH, .5 * day(T))
