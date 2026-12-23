"""I'd be broke. Clients write pages of wishes: the coffee machine, the walls, the privacy. Every wish is only paper, and paper, all of it at once, is a wave.
Technique: ../lab/paper_flood.py (falling paper, the wave, the heap, the real page in his hand). Bakes: ../longform/sims/paper_flood_make.py (Blender), paper_flood_page.py (his page), paper_flood_falls.py (flights).
The office has one set of axes in all its takes (world.json): x along the glass front, y out of the door, z up, 0 = where the lens is, 1 unit = 25 cm. Glass front y = 12.52, x -5.1 .. 9.73, door leaves -1.6 .. 6.25, floor -5.26, top 4.35."""
import vert as V, motion as M, flow, world
from motion import *; from motion import _c, _r
from vert import at, end, cam                                              # (motion has an at() of its own)
import paper_flood as PF, blend_ink as B; from paper_flood import A
W = world.get(); YD, ZF, ZT, XL, XR, DL, DR = 12.52, -5.26, 4.35, -5.1, 9.73, -1.6, 6.25      # the real glass front: distance, floor, top, left, right, the two leaves of the door
S1, SW_, CLOSE = .84, 1., V.S0                                               # sizes of his picture
def CUT(phrase, after=0., nth=0): """start of the clip in which he says this: the only places where the picture may jump"""; t = at(phrase, nth, after); return max(n0 / F for n0, *_ in V.R['seg'] if n0 / F <= t + .1)
# ---------------------------------------------------------------- times, all from his words
C2, C3, C4, C4b, C5, C6, C7, C8, C9, C10 = CUT('the walls'), CUT('whole list'), CUT('Conventionally speaking'), CUT('did all that'), CUT('to close the business'), CUT('So priority'), CUT('actually get you paid'), CUT('you focus'), CUT('please everyone'), CUT("If you're not pissing")
tYou, tPri, tConc, tCompl = at('You address'), at('priority concerns'), at('concerns and'), at('complaints and'); BLAH = [at('blah', i) for i in range(4)]; tNoise, tBut = at('all the noise'), at('But if we did')
# ---------------------------------------------------------------- camera
for t_, s_, d_ in ((0., S1, 0), (C2, 1., 0), (C3, S1, 0), (C4, S1, 0)): cam(t_, s_, d=d_)
# ---------------------------------------------------------------- 4  the wave: every "blah" lifts it
def view(yaw): """design coordinates (x right, y ahead of him) -> the room, for a lens that looks `yaw` degrees to the right of the door"""; a = math.radians(yaw); return A([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1.]])
YAWS = ((-99., 32.5), (C4b, 20.))                                            # the way he looks while he says it: the wave is laid out for each clip, then nailed to the room
def yaw(T): return [y for t, y in YAWS if T >= t][-1]
SIZE = (1.3, 1.8); SWELL = PF.Swell(wid=9.5, length=46., da=1.0, dm=.95, size=SIZE); UNDER = SWELL.under(); HEAP = PF.Heap(x=(-10., 14.), y=(1.7, 12.3), step=1.02, size=SIZE)
def surge(T, a):
    """one blah: it gathers, heaves up, sinks back a little"""
    x = T - a + .10; return spring(x, .52, 8.5) if x > 0 else 0.
def level(T): return -7.4 + 5.5 * ease(seg(T, tYou - .3, tCompl - tYou + .3)) + .35 * sum(surge(T, a) for a in BLAH) / 4
def heap(x, y, T):
    """the flood in the room: low where he stands, higher towards the walls"""
    r = np.hypot(x, y); u = np.clip((r - 3.8) / 8.5, 0, 1); return level(T) + 2.9 * u * u * (3 - 2 * u) + .22 * np.sin(x * .9 + y * .5) + .16 * np.sin(y * 1.3 - x * .6 + 2) + .10 * np.sin(x * 1.1 - 2.2 * T) * np.clip((T - BLAH[0] + .5), 0, 1) * np.clip(BLAH[3] + 1.5 - T, 0, 1)
def tall(T): return 1.5 + 4.2 * ease(seg(T, tCompl - 1.1, BLAH[0] - tCompl + .9)) + sum(k * surge(T, a) for a, k in zip(BLAH, (1.7, 2.3, 2.6, 2.9))) + .5 * ease(seg(T, tNoise + .3, 1.6))
def curl(T): return .55 + .15 * ease(seg(T, tCompl - 1., 1.6)) + sum(k * surge(T, a) for a, k in zip(BLAH, (.10, .15, .22, .32))) + .05 * ease(seg(T, tNoise + .3, 1.4)) + .16 * into(seg(T, tBut + .2, C5 - tBut - .2), 2.2)
def drift(T): return .3 * max(0., T - tYou) + 2.2 * ease(seg(T, BLAH[0] - .1, 1.6)) + .35 * max(0., T - BLAH[3])
def swell(T):
    V_ = view(yaw(T)); fall = into(seg(T, tBut + .1, C5 - tBut - .1), 2.4); k = dict(H=tall(T) * (1 - .10 * fall), foot=V_ @ A((lerp(.4, 1.5, ease((curl(T) - .6) / .8)) + 1.6 * fall, 8.6 - .8 * fall, 0)) + A((0, 0, ZF)), beta=lerp(-.75, -.30, ease((curl(T) - .6) / .8)) - math.radians(yaw(T)), turn=curl(T), flow=drift(T), env=lambda a: (1 - .14 * (a * .9 + .15) ** 2 + .05 * np.sin(a * 6 + 1) + .035 * np.sin(a * 13 + .5)))
    P, R, S, Bn, s, ok = SWELL.at(trem=1., t=T, **k); i = np.flatnonzero(ok); y = np.linalg.norm(P[i, :2], axis=1); g = np.cos(SWELL.a[i] * 22) ** 2; dm = np.clip(1.16 - (y - 4) / 15, .30, 1) * np.where(s[i] > .78, 1, .62 * (.62 + .38 * g)); wr = np.where((SWELL.u[i, 0] < .34) & (y < 9.5) & (s[i] > .45), .9, 0); o = dict(P=P[i], R=R[i], S=S[i], bend=Bn[i], dim=dm, write=wr, seed=SWELL.seed[i])
    P, R, S, Bn, s, ok = UNDER.at(flare=0., **k); j = np.flatnonzero(ok & (s < .72)); return o, dict(P=P[j] - R[j, :, 2] * .55, R=R[j], S=S[j], bend=(0, 0, 0), dim=.03, halo=0.)
def ground(T, h=heap, k=.62):
    P, R, S, Bn = HEAP.at(lambda x, y: h(x, y, T), t=T, trem=.6); y = np.linalg.norm(P[:, :2], axis=1); i = np.flatnonzero((P[:, 2] > ZF - .5) & (y > 1.9)); return dict(P=P[i], R=R[i], S=S[i], bend=Bn[i], dim=np.clip(1.1 - (y[i] - 3) / 13, .22, 1) * k * (.55 + .45 * HEAP.u[i, 2]), write=np.where((HEAP.u[i, 1] < .25) & (y[i] < 7), .8, 0), seed=HEAP.seed[i])
RAIN = PF.Rain(PF.take('pf_rain'), tYou - 1.2, heap)
def rain(c, T, k=1.):
    P, R, S, Bn, on, a = RAIN.at(T); i = np.flatnonzero(on); return dict(P=P[i], R=R[i], S=S[i], bend=Bn[i], dim=np.where(a[i] > 0, 1 - .40 * np.clip(a[i] / 1., 0, 1), 1.) * np.clip(1.2 - (np.linalg.norm(P[i, :2], axis=1) - 4) / 18, .5, 1) * k, write=np.where(RAIN.k.seed[i] % 1 < .6, 1., 0.), seed=RAIN.k.seed[i])
@shot(tYou - .6, C5, dim=.86)
def wave(c, t):
    T = c.T
    if T >= C5: return
    with W.on(c): g = PF.join(ground(T), *(swell(T) if T > tCompl - 1.1 else ()), rain(c, T)); g['dim'] = PF.hush(c, g['P'], g['dim']); PF.sheets(c, light=view(yaw(T)) @ A((.5, .35, .8)), **g)
