"""The dream unicorn buyer."""
import math, os, sys
import cv2, numpy as np
import vert as V, motion as M, years as Y
from motion import *
from vert import at, end, cam
from motion import F
A = Y.A; pi = math.pi; sn, cs = math.sin, math.cos; R = V.R; tEnd = R['len']
G = Y.Room((4750, 1200), (155, 1198), (2310, 436), (2400, 128), (2480, 370), (3255, 3423))
HS = -.30                                                                  # the shelf's top
WALLP = [(-900, -1600), (2395, -1600), (2395, 405), (2312, 437), (2312, 1700), (1400, 1650), (900, 1590), (700, 1530), (440, 1560), (330, 1530), (0, 1490), (-900, 1490)]
clock = lambda T: .42 + T * .06
def P(c, *p): """wall metres -> canvas pixels"""; q = cv2.perspectiveTransform(np.float64(np.atleast_2d(G.px(*p) if len(p) == 3 else G.px(p[0])))[None], c.X)[0]; return q
def shelf(c):
    s0, s1, d, th = -.0, 3.2, .30, .035; B = lambda *q: P(c, A(q))
    c.fill(B((s0, 0, HS), (s1, 0, HS), (s1, d, HS), (s0, d, HS))); f = B((s0, d, HS), (s1, d, HS), (s1, d, HS - th), (s0, d, HS - th)); c.fill(f); u = B((s0, 0, HS - th), (s1, 0, HS - th), (s1, d, HS - th), (s0, d, HS - th)); c.fill(u)
    c.pen(f[:2], w=9); c.pen(f[2:], w=9); c.pen(u[:2], w=6)
def shop(c):
    s0, s1, t0, t1, z0, z1 = .78, 1.12, .05, .24, HS, HS + .27; B = lambda *q: P(c, A(q))
    left = B((s1, t0, z0), (s1, t1, z0), (s1, t1, z1), (s1, t0, z1)); front = B((s1, t1, z0), (s0, t1, z0), (s0, t1, z1), (s1, t1, z1))
    for q in (left, front): c.fill(q); c.outline(q, w=10)
def tag(c):
    a, b = .80, 1.02; t = .12; B = lambda *q: P(c, A(q)); hc = G.hc
    cells = [B((b, t, z + .17), (a, t, z + .17), (a, t, z), (b, t, z)) for z in (HS + .33, HS + .50, HS + .67)] + [B((b, y + .2, hc - .01), (a, y + .2, hc - .01), (a, y, hc - .01), (b, y, hc - .01)) for y in (t, t + .2, t + .4, t + .6)]
    for q in cells: c.fill(q); c.outline(q, w=9); c.words('$', q, 1, fit=True)
def everything(c):
    c.X = Y.place(c.T); shelf(c); tag(c); shop(c)
@shot(0, 8, dim=0)
def main(c, t): everything(c)
cam(0, 1.2, .42, 0)
Y.install(G, clock, lambda T: 1. if T < 8 else 0., everything, (0, 3.2, HS - .035, HS, .30), wall=WALLP)
