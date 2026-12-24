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
def smv(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def on(T, a, b): """true on the frames of the clips between a and b (motion blur looks a third of a frame to either side: ask for the frame, not for the second)"""; return round(a * F) <= V._i(T) < round(b * F)
# ---------------------------------------------------------------- times, all from his words
C2, C3, C3b, C4, C4b, C5, C6, C7, C8, C9, C10 = CUT('the walls'), CUT('whole list'), CUT('things that people'), CUT('Conventionally speaking'), CUT('did all that'), CUT('to close the business'), CUT('So priority'), CUT('actually get you paid'), CUT('you focus'), CUT('please everyone'), CUT("If you're not pissing")
tYou, tPri, tConc, tCompl = at('You address'), at('priority concerns'), at('concerns and'), at('complaints and'); BLAH = [at('blah', i) for i in range(4)]; tNoise, tBut = at('all the noise'), at('But if we did')
# ---------------------------------------------------------------- camera
flow.rig()                                                                 # lets the picture rise (lift): below its lower edge the paper takes over
tHave = at('have written')                                                  # he leans back and lifts the pages: until then his hair is cut off by the photo, so we stay close
HF = .5 / F; S5, UP = .95, 3.2                                                           # buried: how large he is, how far his picture is lifted
for t_, s_, x_, d_ in ((-9., S1, .5, 0), (C2, 1.5, .41, 0), (C3, CLOSE, .5, 0), (C3b, CLOSE, .40, 0), (tHave - .12, .92, .32, .9), (at('down full pages'), .92, .45, 1.2), (C4, S1, .5, 0), (C5, S5, .5, 0), (C6, S1, .5, 0), (C8, CLOSE, .5, 0), (C9, S1, .5, 0)): cam(t_ - (0 if d_ else HF), s_, x_, d=d_)      # (motion blur looks a third of a frame to the left: the first key lies before 0, and every cut half a frame early, or its first picture shows both cameras)
flow.lift(C5 - HF, -UP, 0); flow.lift(C6 - HF, -1.1, 0); flow.lift(at('get your staff'), 0., 2.6)
# ---------------------------------------------------------------- 1  the coffee machine: it stands in the real office and eats money
tCof, tEnt, tAll, tThis, tThat, tId, tBroke = at('coffee machine'), at('we entertained'), at('all this and'), at('this and that'), at('that', 0, at('all this and')), at("I'd be broke"), at('broke')
MO, MK = A((.95, 8.7, ZF)), 1.04; MM = lambda p: MO + A(p, float) * MK       # where it stands, how big; a point of the model -> the room
_n = lambda r, cx=0., cy=0., k=22: [(cx + r[0] * math.cos(a), cy + r[1] * math.sin(a)) for a in np.linspace(0, 2 * math.pi, k)]
NOTE = PF.art([(_n((.13, .30)), .7, GRN), ([(.05, .13), (0, .19), (-.05, .12), (0, .0), (.05, -.12), (0, -.19), (-.05, -.13)], .7, GRN), ([(0, .24), (0, -.24)], .6, GRN), ([(-.40, .32), (-.30, .32)], .6, GRN), ([(.30, -.32), (.40, -.32)], .6, GRN)], 'note')
NB = 26; _g = np.random.default_rng(4); NT = np.sort(np.r_[np.linspace(-1.5, tThat - 1.0, NB)] + _g.uniform(-.05, .05, NB)); NP = _g.uniform(0, 6.28, (NB, 3)); FLY = 1.55      # when each note leaves his pocket; it is swallowed FLY seconds later
def chew(T):
    """the lower lip: it opens for every note and snaps shut behind it"""
    d = T - (NT + FLY); o = np.clip((d + .20) / .16, 0, 1) * np.clip(1 - (d - .01) / .07, 0, 1); return float(o.max()) if T < tBroke else 0.
def fed(T): """how full it is, 0..1"""; return float(np.clip((T - NT - FLY) / .18 + .5, 0, 1).sum() / NB)
def notes(T):
    u = (T - NT) / FLY; i = np.flatnonzero((u > 0) & (u < 1)); v = u[i]; e = v ** 1.35; a = -1.9 + 4.4 * e + .9 * np.sin(NP[i, 0]) * (1 - e); r = 4.6 * (1 - e) ** .55 + .1; m = MM((0, -3.05, 9.62)); z = -4.6 + (m[2] + 4.6) * e ** .85 + .35 * np.sin(NP[i, 1] + T * 5) * (1 - e); P = np.c_[m[0] + r * np.cos(a) * .92, m[1] + .5 - r * np.abs(np.sin(a)) * .55, z]; P = P * (1 - e[:, None] ** 6) + m * e[:, None] ** 6
    R = np.array([rot(yaw=.5 * math.sin(NP[j, 0] + T * 3.1) * (1 - q), pitch=.35 * math.sin(NP[j, 1] + T * 4.3) * (1 - q) - .25 * q, roll=(.7 * math.sin(NP[j, 2] + T * 2.6)) * (1 - q) + math.pi / 2 * q * 0) @ PF.FACE for j, q in zip(i, e)]).reshape(-1, 3, 3); k = np.clip((1 - v) / .12, .35, 1); return dict(P=P, R=R, S=np.c_[1.75 * k, .82 * k], bend=np.c_[.5 * np.sin(NP[i, 0] + T * 6), np.full(len(i), .3), np.full(len(i), 0)], ink=GRN, tone=mix(CARD, GRN, .10), arts=NOTE, seed=NP[i, 0], w=13, halo=5.)
def tower(c, T, **kw):
    """the machine at work: lips, needles, a body that swallows"""
    op, f = chew(T), fed(T); m = B.model('pf_machine'); piv = {n: m.piv[i] for i, n in enumerate(m.names)}; g = .045 * sum(math.exp(-9 * x) * math.sin(26 * x) for x in T - NT - FLY if 0 < x < .6); sh = .07 * f * math.sin(T * 47) * (T < tBroke); parts = dict(lip_dn=(0, 0, -.50 * op), teeth_dn=(0, 0, -.50 * op), lip_up=(0, 0, .10 * op), teeth_up=(0, 0, .10 * op))
    for k in 'lr': parts[f'needle_{k}'] = B.mat(rot=(0, -(math.radians(215) - math.radians(250) * min(1., .08 + .92 * f + sh)), 0), piv=piv[f'needle_{k}'])
    return B.item('pf_machine', pos=MO, scale=(MK * (1 - .5 * g), MK * (1 - .5 * g), MK * (1 + g)), parts=parts, **kw)
def steam(c, p, T, seed=0, k=1., a=.5):
    """a curl of steam that climbs and loosens"""
    for j in range(3):
        u = ((T * .55 + j / 3 + seed * .37) % 1.); z = np.linspace(0, 1, 22); h = u * 2.4 * k; q = np.stack([p[0] + (.10 + .55 * u) * k * np.sin(z * 5.2 + j * 2.1 + seed + u * 3) * (.3 + z), np.full(22, p[1]), p[2] + h + z * 1.15 * k], 1); al = a * math.sin(math.pi * u) ** 1.2; al > .03 and c.path(q, mix(CARD, WH, al), 11, 1, seed=seed * 7 + j)
FLAT_, FS, FY = tBroke - .03, (9.4, 14.6), 6.6                              # the moment it stops being a machine: from here on it is only drawn on a sheet of paper this big, this far away
FO = A((.45, FY, 1.75))
def _draw():
    c = M.Canvas(np.zeros((M.LH, M.LW, 3), np.uint8), FLAT_, .125, 0)
    with W.on(c): return PF.art_from(c, [tower(c, FLAT_)], (FO, PF.FACE), FS, 'machine')
MACH = _draw(); MACH_S = PF.art([(q, w * .62, k) for q, w, k in PF.ARTS[MACH] if np.hypot(*(np.ptp(q, axis=0) * (9.4, 14.6))) > .55], 'machine small')      # the same drawing for a small page: only its long strokes, thinner
def facade(T):
    """it was only paper: it stands there for a blink, then the whole front goes over backwards"""
    u = seg(T, FLAT_ + .10, C2 - FLAT_ + .06); th = -.045 * math.sin(math.pi * cl((T - FLAT_) / .16)) + 1.62 * into(u, 2.3); foot = FO - (0, 0, FS[1] / 2); R = rot(pitch=-th) @ PF.FACE; k = -.055 * math.sin(math.pi * cl(u * 1.05)) - .02 * th; return dict(P=(foot + R[:, 1] * FS[1] / 2)[None], R=R[None], S=A([FS]), bend=A([(k, math.pi / 2, 0)]), arts=MACH, w=15, shade=16, halo=0.)
@shot(-1., C2, dim=.62)
def machine(c, t):
    T = c.T
    if not on(T, -9, C2): return
    with W.on(c):
        steam(c, MM((0, 0, 16.4)), T, 1, 1.1)
        if T < FLAT_: B.draw(c, [tower(c, T)], w=15)
        else: PF.sheets(c, light=(.4, -.5, .8), **PF.join(facade(T)))
        n = PF.join(notes(T)); PF.sheets(c, light=(.4, -.5, .8), **n) if len(n['P']) else None
# ---------------------------------------------------------------- 2  the real treatment room, nobody in it. the page of the coffee machine lies down on the carpet; neighbours look over the real privacy screen
F0_ = -6.66; SC = A([(2.63, 6.0, 1.27), (6.25, 6.78, 1.24)]); SU = (SC[1] - SC[0]) / np.linalg.norm(SC[1] - SC[0]); SN = A((SU[1], -SU[0], 0)); SL = float(np.linalg.norm(SC[1] - SC[0]))      # its carpet; the upper edge of the screen, along it, towards us
tPeo, tComp, tAbout, tPriv = at('people are complaining'), at('complaining about'), at('about the privacy'), at('privacy'); POP = (tPeo - .06, tComp - .04, tAbout - .10); GO = 11.72; SIGN = tPriv - .20      # three heads; two let go of their pages, the one in the middle holds hers up
GO = tPriv + .24; PRIV, WALLS, COFF = PF.lettered(('PRIVACY!',), size=(1.5, 2.1), rest=2), PF.lettered(('WALLS!',), size=(1.5, 2.1)), PF.lettered(('COFFEE', 'MACHINE'), size=(1.5, 2.1))
def edge(u, z=0., off=0.): """a point on the upper edge of the screen: u units along it, z above it, off in front of it"""; u = np.asarray(u, float); return SC[0] + u[..., None] * SU + np.asarray(z, float)[..., None] * A((0, 0, 1.)) + off * SN
def neighbour(c, u, up, look=0., kind=0, seed=0, w=13, grip=(1, 1)):
    """somebody looks over the edge: hair, eyes, a nose that hangs over it, fingers that hold on"""
    if up <= .02: return
    r, h = .60, .66; zc = -h - .10 + (h + .56) * up; col = WH; L_ = lambda Q, off=-.14, wd=1., sd=0: c.path(edge(Q[:, 0], Q[:, 1], off), col, w * wd, 1, seed=seed + sd)
    def arc(cx, cz, rx, rz, a0, a1, n=20): a = np.linspace(a0, a1, n); return np.c_[u + cx + rx * np.cos(a), zc + cz + rz * np.sin(a)]
    def show(Q, **k):
        k_ = Q[:, 1] > .0
        if k_.sum() > 2: L_(Q[k_], **k)
    skull = arc(0, 0, r, h, -.9, math.pi + .9, 50); k = skull[:, 1] > 0
    if k.sum() > 2: q = skull[k]; q = np.r_[[(q[0, 0], 0.)], q, [(q[-1, 0], 0.)]]; back = {0: None, 1: arc(0, .06, r + .22, h + .20, -.55, math.pi + .55, 40), 2: None}[kind]
    else: return
    if back is not None:                                                    # long hair falls behind the face
        b_ = back[back[:, 1] > 0]; b_ = np.r_[[(b_[0, 0], 0.)], b_, [(b_[-1, 0], 0.)]]; c.fill(c.px(edge(b_[:, 0], b_[:, 1], -.10))); L_(b_, -.10, 1., 1)
    c.fill(c.px(edge(q[:, 0], q[:, 1], -.12))); L_(q, -.12, 1., 0)
    if kind == 0: [show(arc(0, .0, r * .96, h * 1.0, a, a + .34, 6) + (0, 0), sd=20 + j) for j, a in enumerate(())]; show(np.array([(u - .10, zc + h - .02), (u - .22, zc + h + .16), (u - .02, zc + h + .22), (u + .12, zc + h + .10)]), sd=3); [show(arc(s_ * (r + .05), -.10, .13, .19, -1.6 if s_ > 0 else 1.5, 1.6 if s_ > 0 else 4.7, 10), sd=4 + s_) for s_ in (-1, 1)]
    if kind == 1: show(arc(-.30, .30, .62, .42, -.55, 1.35, 14), sd=5); show(arc(.44, .34, .34, .40, 1.2, 3.0, 10), sd=6)
    if kind == 2: show(np.array([(u - .60, zc + .22), (u - .66, zc + .74), (u - .36, zc + .58), (u - .24, zc + .98), (u - .02, zc + .64), (u + .20, zc + .98), (u + .32, zc + .58), (u + .62, zc + .72), (u + .60, zc + .22)]), sd=7); show(np.array([(u - .58, zc + .30), (u - .30, zc + .40), (u, zc + .30), (u + .30, zc + .40), (u + .58, zc + .30)]), sd=8)
    ez = zc + .02
    for s_ in (-1, 1):
        if ez > .16: e = c.px(edge(A([u + s_ * .22, u + s_ * .22 + .10 * look]), A([ez, ez - .01]), -.16)); g = c.scale(edge(u, 0.)) * 200; c.pen([e[0], e[0] + (0, 3)], WH, .30 * g, 1, seed=seed + 9); c.pen([e[1], e[1] + (0, 3)], CARD, .15 * g, 1, seed=seed + 10)
        if ez > .10: show(np.array([(u + s_ * .44, ez + .36), (u + s_ * .10, ez + .19)]), wd=1.1, sd=11 + s_)
    if up > .55:
        n = ease((up - .55) / .4); a = np.linspace(0, math.pi, 14); P = np.r_[[(u - .11, .06)], np.c_[u - .13 * np.cos(a), -.22 * n - .13 * n * np.sin(a)], [(u + .11, .06)]]; Q = edge(P[:, 0], P[:, 1], .06); c.fill(c.px(Q)); c.path(Q, WH, w * .9, 1, seed=seed + 13)
        for s_, on in zip((-1, 1), grip):
            for j in range(3 * on): x = u + s_ * (.60 + .14 * j); P = np.r_[[(x - .06, .07)], np.c_[x - .06 * np.cos(a), -.17 * n - .06 * np.sin(a)], [(x + .06, .07)]]; Q = edge(P[:, 0], P[:, 1], .06); c.fill(c.px(Q)); c.path(Q, WH, w * .75, 1, seed=seed + 15 + j + 4 * s_)
def pop(T, a): x = T - a; return 0. if x < 0 else min(1.12, spring(x, .55, 11.))
bell_ = lambda x: 16 * cl(x) ** 2 * (1 - cl(x)) ** 2
ROOM = PF.take('pf_room')
@shot(C2 - .4, C3, dim=.38)
@flow.shutter(7)
def treatment(c, t):
    T = c.T
    if not on(T, C2, C3): return
    with W.on(c):
        P, R, Bn, _ = ROOM.at(T - C2 + .05); P3, R3, B3, _ = ROOM.at(max(0., T - GO)); P[1:], R[1:], Bn[1:] = P3[1:], R3[1:], B3[1:]; i = np.flatnonzero(A([True] + [T >= GO] * 2)); PF.shadows(c, P[i], R[i], ROOM.S[i], F0_, .6, (.10, .12, 1.))
        for j, (u, a, k_, g_) in enumerate(((.42, POP[0], 0, (1, 0)), (3.28, POP[1], 2, (0, 1)))): neighbour(c, u, pop(T, a), look=.6 * math.sin(T * 2.4 + j * 2), kind=k_, seed=30 + 20 * j, grip=g_)
        up = pop(T, POP[2]); neighbour(c, 1.85, up, look=.4 * math.sin(T * 2.2 + 1), kind=1, seed=70, grip=(0, 0))
        n = PF.join(dict(P=P[i], R=R[i], S=ROOM.S[i], bend=Bn[i], arts=A([MACH_S + 1000, WALLS, COFF])[i], seed=ROOM.seed[i], w=14, tone=(26, 21, 18))); n['dim'] = PF.hush(c, n['P'], n['dim'], half=2.6, k=.55); PF.sheets(c, light=(.3, -.4, .85), **n)
        if T > SIGN: e = spring(T - SIGN, .6, 10.); o = edge(1.85, lerp(1.6, -1.45, min(e, 1.04)) , .16 + .10 * math.sin(T * 7)); Rs = np.stack([SU, (0, 0, 1.), SN], 1) @ rot(roll=.05 * math.sin(T * 5.2)).T if False else np.stack([SU, A((0, 0, 1.)), SN], 1); PF.sheets(c, o[None], Rs[None], (1.75, 2.45), bend=A([(.10 + .04 * math.sin(T * 6), 0., 0.)]), arts=[PRIV], w=14, tone=(26, 21, 18), light=(.3, -.4, .85))
# ---------------------------------------------------------------- 3  he really holds up their pages: in his hand they are drawings. more come down behind him
GYM, GYM0, G_LINK = PF.take('pf_gym'), 16.2 - 2.6, PF.Link(W, 2); G_ART = PF.readable(GYM, GYM0, G_LINK, np.arange(C3b + .1, C4 - .1, .25), [COFF, PRIV, WALLS]); M.HOOKS['room'].append(PF.page_glow)
def still_(k, t, i, d):
    """a sheet that rushes past carries no writing: three moments of it in one picture would be a grid. 1 = calm"""
    v = np.linalg.norm(k.P[min(len(k.P) - 1, max(1, int(t * F)))][i] - k.P[min(len(k.P) - 2, max(0, int(t * F) - 1))][i], axis=1); return (v * 2352 / np.maximum(d, 1.) < 24).astype(float)
def flying(k, T, T0, link, near=5., write=.6, k_=1., arts=None):
    P, R, Bn, on = k.at(T - T0); P, R = link.here(T, P, R); e = W.ray(T, (1920, 1080))[0]; y = np.linalg.norm(P - e, axis=1); i = np.flatnonzero(on & (y > 1.6)); return dict(P=P[i], R=R[i], S=k.S[i], bend=Bn[i], dim=np.clip(1.2 - (y[i] - near) / 16, .42, 1) * k_, write=np.where((k.seed[i] % 1 < write) & (True if arts is None else arts[i] < 0), still_(k, T - T0, i, y[i]), 0.), seed=k.seed[i], w=14., arts=-1 if arts is None else arts[i])
@shot(tHave - .30, C4, dim=.55)
@flow.shutter(5)
def pages(c, t):
    T = c.T
    if not on(T, tHave - .30, C4): return
    with W.on(c): g = PF.join(flying(GYM, T, GYM0, G_LINK, arts=G_ART)); g['dim'] = PF.hush(c, g['P'], g['dim']); PF.sheets(c, light=(.3, -.5, .8), **g)
    with c.front(): PF.page(c)
# ---------------------------------------------------------------- 4  the wave: every "blah" lifts it
def view(yaw): """design coordinates (x right, y ahead of him) -> the room, for a lens that looks `yaw` degrees to the right of the door"""; a = math.radians(yaw); return A([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1.]])
YAWS = ((-99., 32.5), (C4b - HF, 20.))                                            # the way he looks while he says it: the wave is laid out for each clip, then nailed to the room
def yaw(T): return [y for t, y in YAWS if T >= t][-1]
SIZE = (1.3, 1.8); SWELL = PF.Swell(wid=9.5, length=46., da=1.12, dm=1.18, size=SIZE); UNDER = SWELL.under(); HEAP = PF.Heap(x=(-10., 14.), y=(1.7, 12.3), step=1.02, size=SIZE)
def surge(T, a):
    """one blah: it gathers, heaves up, sinks back a little"""
    x = T - a + .10; return spring(x, .52, 8.5) if x > 0 else 0.
def level(T): return -7.4 + 5.5 * ease(seg(T, tYou - .3, tCompl - tYou + .3)) + .35 * sum(surge(T, a) for a in BLAH) / 4
def heap(x, y, T):
    """the flood in the room: low where he stands, higher towards the walls"""
    r = np.hypot(x, y); u = np.clip((r - 3.8) / 8.5, 0, 1); return level(T) + 2.9 * u * u * (3 - 2 * u) + .22 * np.sin(x * .9 + y * .5) + .16 * np.sin(y * 1.3 - x * .6 + 2) + .10 * np.sin(x * 1.1 - 2.2 * T) * np.clip((T - BLAH[0] + .5), 0, 1) * np.clip(BLAH[3] + 1.5 - T, 0, 1)
def tall(T): return 1.5 + sum(k * surge(T, a) for a, k in zip((tPri, tConc, tCompl, *BLAH), (2.0, 3.7, 3.7, 1.3, 1.5, 1.8, 2.3))) + .5 * ease(seg(T, tNoise + .3, 1.6))      # a pile at 'priority', over his shoulder at 'concerns', over his head at 'complaints', and the four blahs lift it to the top edge of the picture
def curl(T): return .50 + .10 * ease(seg(T, tConc - .1, .8)) + .10 * ease(seg(T, tCompl - .1, .8)) + sum(k * ease(seg(T, a - .06, .62)) for a, k in zip(BLAH, (.10, .15, .22, .32))) + .05 * ease(seg(T, tNoise + .3, 1.4)) + .16 * into(seg(T, tBut + .2, C5 - tBut - .2), 2.2)
def drift(T): return .3 * max(0., T - tYou) + 2.2 * ease(seg(T, BLAH[0] - .1, 1.6)) + .35 * max(0., T - BLAH[3])
SW_K = []
def swell(T):
    V_ = view(yaw(T)); fall = into(seg(T, tBut + .1, C5 - tBut - .1), 2.4); k = dict(H=tall(T) * (1 - .10 * fall), foot=V_ @ A((lerp(.4, 1.5, ease((curl(T) - .6) / .8)) + 1.6 * fall, 8.6 - .8 * fall, 0)) + A((0, 0, ZF)), beta=lerp(-.75, -.30, ease((curl(T) - .6) / .8)) - math.radians(yaw(T)), turn=curl(T), flow=drift(T), env=lambda a: (1 - .14 * (a * .9 + .15) ** 2 + .05 * np.sin(a * 6 + 1) + .035 * np.sin(a * 13 + .5)))
    SW_K[:] = [k]; P, R, S, Bn, s, ok = SWELL.at(trem=1., t=T, **k); i = np.flatnonzero(ok); y = np.linalg.norm(P[i, :2], axis=1); g = np.cos(SWELL.a[i] * 22) ** 2; dm = np.clip(1.16 - (y - 4) / 15, .30, 1) * np.where(s[i] > .78, 1, .62 * (.62 + .38 * g)); wr = np.where((SWELL.u[i, 0] < .34) & (y < 9.5) & (s[i] > .45), .9, 0); o = dict(P=P[i], R=R[i], S=S[i], bend=Bn[i], dim=dm, write=np.where(SW_ART[i] < 0, wr, 0.), arts=SW_ART[i], seed=SWELL.seed[i])
    P, R, S, Bn, s, ok = UNDER.at(flare=0., **k); j = np.flatnonzero(ok & (s < .72)); return o, dict(P=P[j] - R[j, :, 2] * .55, R=R[j], S=S[j], bend=(0, 0, 0), dim=.03, halo=0.)
BLAH_ = PF.lettered(('BLAH', 'BLAH', 'BLAH'), name='blah3', size=SIZE, rest=0); SW_ART = np.full(SWELL.n, -1)
def _swords():
    T = 36.4 + C4 - 26.742; g, _ = swell(T); a = PF.seen(lambda X: W.canvas(T, X), g['P'], g['R'], g['S'], [BLAH_, COFF, PRIV, WALLS], both=True, apart=520., keep=(150, 420, 2000, 1750)); P, R, S, Bn, s_, ok = SWELL.at(trem=1., t=T, **SW_K[0]); SW_ART[np.flatnonzero(ok)] = a
def ground(T, h=heap, k=.62):
    P, R, S, Bn = HEAP.at(lambda x, y: h(x, y, T), t=T, trem=.6); y = np.linalg.norm(P[:, :2], axis=1); i = np.flatnonzero((P[:, 2] > ZF - .5) & (y > 1.9)); return dict(P=P[i], R=R[i], S=S[i], bend=Bn[i], dim=np.clip(1.12 - (y[i] - 3) / 9.5, .20, 1) * k * (.6 + .4 * HEAP.u[i, 2]), write=np.where((HEAP.u[i, 1] < .25) & (y[i] < 7), .8, 0), seed=HEAP.seed[i])
_swords(); RAIN0, O_LINK = 26.75 - 2.6, PF.Link(W, 5); RAIN = PF.Rain(PF.take('pf_rain'), RAIN0, heap)
def _rain():
    """which flights we keep: none right in front of the lens, none that would still be coming down once the wave stands. The ones that turn their face to us get his words"""
    k = RAIN.k; ok = np.ones(k.n, bool); n = np.zeros(k.n)
    for T in np.arange(C4 + .05, C5 - .05, .1):
        P, R, _, on_ = k.at(T - RAIN0); P = O_LINK.here(T, P); q, d = W.canvas(T, P); see = on_ & (d > .5) & (q[:, 1] > -300) & (q[:, 1] < 3000) & (np.abs(q[:, 0] - 1080) < 1300) & (T < RAIN.tl); ok &= ~(see & (d < 3.4)); ok &= ~(see & (T > BLAH[3] + .35))
    a = PF.readable(k, RAIN0, O_LINK, np.arange(C4 + .4, tCompl, .2), [COFF, WALLS, PRIV], taken=np.flatnonzero(~ok)); return ok, a
R_OK, R_ART = _rain()
def rain(c, T, k=1.):
    P, R, S, Bn, on, a = RAIN.at(T); P, R = O_LINK.here(T, P, R); e = W.ray(T, (1920, 1080))[0]; y = np.linalg.norm(P - e, axis=1); i = np.flatnonzero(on & R_OK & (y > 1.6) & (a < 2.5)); return dict(P=P[i], R=R[i], S=S[i], bend=Bn[i], dim=np.where(a[i] > 0, (1 - .45 * np.clip(a[i] / 1., 0, 1)) * np.clip((2.45 - a[i]) / .8, 0, 1), 1.) * np.clip(1.2 - (y[i] - 4) / 16, .42, 1) * k, write=np.where((RAIN.k.seed[i] % 1 < .6) & (R_ART[i] < 0), still_(RAIN.k, T - RAIN0, i, y[i]), 0.), arts=R_ART[i], seed=RAIN.k.seed[i])
@shot(C4 - .4, C5, dim=.86)
@flow.shutter(3)
def wave(c, t):
    T = c.T
    if not on(T, C4, C5): return
    with W.on(c): g = PF.join(ground(T) if T > tYou - .5 else None, *(swell(T) if T > tPri - .2 else ()), rain(c, T)); g['dim'] = PF.hush(c, g['P'], g['dim']); PF.sheets(c, light=view(yaw(T)) @ A((.5, .35, .8)), **g)
# ---------------------------------------------------------------- 5  only his head is above the paper. The sign over him turns to CLOSED, the lamp goes out
tClose, tShut, tKeep, tDoors, tLights, tOnE = at('close the business'), at('shut down'), at('keep the doors'), at('doors open'), at('lights on'), end('lights on')
HILL = PF.Heap(x=(-13., 15.), y=(2.6, 12.4), step=.98, size=SIZE, seed=12, tilt=.20)
def hill(x, y, T):
    """the mountain the wave has left behind him"""
    u = np.clip((y - 2.9 + .05 * np.abs(x - 1.5) ** 1.5 * 0) / 8.6, 0, 1); a = .85 + .20 * np.sin(x * .45 + 2.4) + .10 * np.sin(x * 1.05); return -1.5 + 10.4 * (u * u * (3 - 2 * u)) * a + .25 * np.sin(x * .9 + y * .7) + .2 * np.sin(y * 1.4 - x * .5)
HL_ART = np.full(HILL.n, -1)
def mountain(T, h=hill, k=.5, dark=1.):
    P, R, S, Bn = HILL.at(lambda x, y: h(x, y, T), t=T, trem=0.); e = W.ray(T, (1920, 1080))[0]; y = np.linalg.norm(P - e, axis=1); return dict(P=P, R=R, S=S, bend=Bn, dim=np.clip(1.15 - (y - 3) / 14, .20, 1) * k * np.where(HL_ART < 0, .5 + .5 * HILL.u[:, 2], 1.7), write=np.where((HILL.u[:, 1] < .28) & (y < 11) & (HL_ART < 0), .9, 0), arts=HL_ART, seed=HILL.seed)
_g = mountain(C5 + 2.); HL_ART[:] = PF.seen(lambda X: W.canvas(C5 + 2., X), _g['P'], _g['R'], _g['S'], [WALLS, COFF, PRIV], apart=700., least=12000., keep=(130, 420, 2030, 2500), avoid=(120, 1180, 2040, 4000), clear=.35)
_f = np.random.default_rng(31); NF = 30; FRONT = dict(x=np.r_[_f.uniform(-6.6, 6.6, NF)], v=np.linspace(0, 1, NF) ** 1.0, rz=_f.normal(0, .55, NF), rx=_f.uniform(-.95, -.15, NF), ry=_f.normal(0, .30, NF), b=np.c_[_f.normal(.05, .05, NF), _f.uniform(0, 3.1, NF), _f.normal(0, .01, NF)], seed=_f.uniform(0, 60, NF), u=_f.random(NF))
FO_ = np.argsort(FRONT['v'])
def pile(T, sink=0.):
    """the paper in front of him, up to his chin. It lies on his shoulders: when he moves it moves with him"""
    ch = PF.face(T, 14)[18]; x0, z0 = (ch[0] - 1080) / 200, (1920 - ch[1]) / 200; f, o = FRONT, FO_; x = f['x'][o]; v = f['v'][o]; rim = -.55 + 1.9 * np.clip((np.abs(x) - 2.3) / 3.4, 0, 1) ** 1.2 + .25 * np.sin(x * 2.1); zt = rim - 5.8 * v - sink; sz = A((3.3, 4.6)); P = np.c_[x0 * .75 + x, 1.6 - 2.6 * v, z0 + zt - sz[1] * .30 * np.cos(f['rx'][o])]; R = np.einsum('ij,njk->nik', PF.FACE, PF.euler(f['rz'][o], f['rx'][o], f['ry'][o])); return ch, P, R, sz
FR_ART = PF.seen(M.Canvas(np.zeros((M.LH, M.LW, 3), np.uint8), C5 + 2., .125, 0)._p, *pile(C5 + 2.)[1:], [COFF, PRIV, WALLS], apart=560., least=30000., keep=(150, 2700, 2010, 3900), clear=.15)
def breast(c, T, k=1., sink=0.):
    ch, P, R, sz = pile(T, sink); f, o = FRONT, FO_
    c.fill([(0, ch[1] + 260 + sink * 200), (2160, ch[1] + 260 + sink * 200), (2160, 3900), (0, 3900)], (14, 11, 9)) if sink < 4 else None
    PF.sheets(c, P, R, sz, f['b'][o], dim=(.62 + .38 * f['u'][o]) * k, write=np.where((f['u'][o] < .6) & (FR_ART < 0), 1., 0.), arts=FR_ART, seed=f['seed'][o], w=15, halo=9., shade=30, light=(.2, -.5, .85), order=np.arange(NF))
tMake, tMoney, tM2 = at('make the money'), at('money'), at('Make money'); tPaid1, tPaid2, tKeepW, tLove = at('paid'), at('staff paid') + .30, at('keep working'), at('what they love')
def seat(yaw_, x, y, z): return view(yaw_) @ A((x, y, z))
SK = .82; SGN5, SGN7 = seat(10.5, 1.45, 9., 5.78), seat(8., .0, 9., 8.9)                 # where the sign hangs while he is buried, and in the next clip
def lamp_on(T):
    """the lamp over the sign: on, gone on `lights on`, back when the money comes"""
    if T < tLights: return 1.
    if T < C6: x = T - tLights - .06; return 1. if x < 0 else math.exp(-x / .10) * (1 - .0)
    return float(ease(seg(T, tPaid1 + .02, .28)))
def turn(T):
    """how the sign hangs: 0 = OPEN, pi = CLOSED, 2 pi = OPEN again"""
    if T >= C6: return math.pi + math.pi * spring(T - tPaid1 - .02, .42, 7.) if T > tPaid1 + .02 else math.pi + .03 * math.sin(T * 1.9)
    a = .10 * math.exp(-1.6 * (T - C5)) * math.sin(6 * (T - C5)); x = T - tClose + .06; a += math.pi * spring(x, .36, 6.5) if x > 0 else 0.; y = T - tDoors + .30; a -= 1.15 * math.sin(math.pi * cl(y / .8)) ** 1.0 * (1 if y > 0 else 0); z = y - .8; a += .32 * math.exp(-2.6 * z) * math.sin(8 * z) if z > 0 else 0.; return a
def sign(c, T, pos, k=1., base=0.):
    """a board on two cords, OPEN on one side, CLOSED on the other, and a small lamp that lights it"""
    ph = turn(T); on_ = lamp_on(T); w, h = 3.9 * k, 1.45 * k; R = rot(yaw=base + ph); pos = np.asarray(pos, float); f = lambda x, z, y=0.: pos + R @ A((x, y, z)); hook = pos + (0, 0, 2.35 * k); a = .16 + .84 * on_; col = mix(CARD, WH, a); face_ = math.cos(ph) >= 0
    for s_ in (-1, 1): c.path([f(s_ * w * .40, h / 2), hook], col, 10, 1, seed=3 + s_)
    c.path([hook, hook + (0, 0, 9)], col, 12, 1, seed=6); c.fill(c.px([f(-w / 2, h / 2), f(w / 2, h / 2), f(w / 2, -h / 2), f(-w / 2, -h / 2)]), mix(CARD, WH, .05 * on_)); q = c.px([f(-w / 2, h / 2), f(w / 2, h / 2), f(w / 2, -h / 2), f(-w / 2, -h / 2)]); ink = GRN if face_ else RED; e = abs(math.cos(ph)); c.outline(q, mix(CARD, WH, a), 16, 1, seed=11)
    if e > .12: g = 1 if face_ else -1; P = [f(-g * w * .43, h * .34, -.02 * g), f(g * w * .43, h * .34, -.02 * g), f(g * w * .43, -h * .34, -.02 * g), f(-g * w * .43, -h * .34, -.02 * g)]; c.words('OPEN' if face_ else 'CLOSED', c.px(P), 1, mix(CARD, ink, .20 + .80 * on_), fit=True)
    # the lamp: a shade on an arm over the board, a short cone of light
    L = pos + (0, -1.0 * k, 1.42 * k); s_ = np.array([(-.24, .34), (.24, .34), (.62, -.12), (-.62, -.12)]) * k; Q = [L + (x, 0, z) for x, z in s_]; c.path([L + (0, 0, .34 * k), L + (0, .5 * k, .9 * k), hook + (0, 0, .2)], col, 11, 1, seed=14)
    if on_ > .02: c.fill(c.px([Q[3], Q[2], pos + (w * .62, 0, -h * .5), pos + (-w * .62, 0, -h * .5)]), WH if T < C6 else GRN, .10 * on_); c.path([L + (.34 * k * math.cos(u), 0, -.12 * k - .22 * k * math.sin(u)) for u in np.linspace(0, math.pi, 12)], mix(CARD, WH if T < C6 else GRN, on_), 15, 1, seed=15); c.glow(L + (0, 0, -.6), 5., (225, 240, 255) if T < C6 else GRN, .55 * on_)
    c.fill(c.px(Q)); c.outline(c.px(Q), col, 13, 1, seed=16); return L
def lamplit(g, L, a, r=5.5, base=.20, col=None, tint=0.):
    """how much of the lamp each sheet gets"""
    d = np.linalg.norm(g['P'] - np.asarray(L, float), axis=1); l = a / (1 + (d / r) ** 2) ** 1.4; g = dict(g); g['dim'] = np.minimum(1.15, g['dim'] * (base + 2.1 * l)); g['shade'] = 26 * base + 90 * l
    if tint: k = np.clip(l * 1.5 * tint, 0, 1)[:, None]; g['ink'] = A(WH, float) * (1 - k) + A(col, float) * k; g['tone'] = A(CARD, float) + A(col, float) * (.16 * k)
    return g
@shot(C5 - .4, C6, dim=1.)
def buried(c, t):
    T = c.T
    if not on(T, C5, C6): return
    l = lamp_on(T)
    with W.on(c): g = PF.join(lamplit(mountain(T, k=.62), SGN5 + (0, -1.5, 1.), l, base=.10 + .22 * l)); g['dim'] = PF.hush(c, g['P'], g['dim']); PF.sheets(c, light=(.3, -.5, .8), **g); sign(c, T, SGN5, SK, base=-math.radians(10.5))
    with c.front():
        with PF.tucked(c): breast(c, T, k=.30 + .70 * l)
# ---------------------------------------------------------------- 6 / 7  under all that paper one small green light still burns: somebody is being treated. That pays the lamp, and the people, and round again
CAVE = seat(8., .0, 8.2, 6.15); TK = 1.44; TO = seat(8., .02, 8.4, 4.42)    # the middle of the hollow; the table: size, where it stands
TILT = math.radians(30); TX = A([[1, 0, 0], [0, math.cos(TILT), -math.sin(TILT)], [0, math.sin(TILT), math.cos(TILT)]])
def TP(x, y, z): """a point of the table model in the room"""; return TO + view(8.) @ TX @ (A((x, y, z)) * TK)
def cave(T):
    """how far the paper has slid away from the light"""
    return .55 * ease(seg(T, tMake, .7)) + 2.75 * ease(seg(T, tMoney + .28, tM2 - tMoney - .30))
def sink(T): return into(seg(T, tKeepW - .25, C8 - tKeepW + .1), 1.7)
def hollow(g, T):
    """sheets are pushed aside around the light, along the face of the hill"""
    R0 = cave(T)
    if R0 <= .01: return g
    V_ = view(8.); q = (g['P'] - CAVE) @ V_; x, z = q[:, 0] / 1.22, q[:, 2]; r = np.hypot(x, z) + 1e-6; n = 3.2; r2 = (r ** n + R0 ** n) ** (1 / n); q[:, 0] *= r2 / r; q[:, 2] *= r2 / r; q[:, 1] -= .5 * np.exp(-((r - R0) / 1.2) ** 2) * min(1., R0); g = dict(g); g['P'] = q @ V_.T + CAVE; return g
def ember(T): return .10 + .55 * ease(seg(T, C6 + .15, 1.3)) + .35 * ease(seg(T, tMake - .05, .35)) + .06 * math.sin(T * 3.1)
POPC = tM2 - .02; COINS = ((POPC, at('you paid') + .02, .50, 'you'), (at('get your staff') + .06, tPaid2 + .02, .42, 'staff'))      # (leaves the hands, sets off, flight, for whom)
HANDS = TP(-.02, -.10, 1.62); HANG = TP(.98, -.35, 2.36)
def press(T): """the hands work: down, hold, up"""; return max(0., math.sin(T * 3.3)) ** 1.6
def coins(c, T):
    """what the treatment earns: up out of the hands, then to whom it belongs"""
    for i, (t0, t1, d, who) in enumerate(COINS):
        if not t0 <= T < t1 + d: continue
        big = .62 if i < 2 else .40; e = spring(T - t0, .50, 10.); p = HANDS * (1 - min(1, e)) + (HANG if i < 2 else TP(-.02, -.2, 2.0)) * min(1, e) + (0, 0, .25 * max(0, e - 1) + .05 * math.sin(T * 2.4)); u = seg(T, t1, d)
        if u > 0:
            q = W.canvas(T, p)[0][0]; to = (W.pick(T, tuple((A((PF.face(T)[0][0] + 20, PF.face(T)[0][1] - 40)) - M.VIEW(T)[:2, 2]) / M.VIEW(T)[0, 0]), world.Plane(p, A((0, -1., 0)))) if who == 'you' else TP(-.02, .30, 1.62)); v = u ** 1.6; p = p + (to - p) * v + A((0, 0, 1.)) * (1.25 if who == 'you' else .9) * 4 * v * (1 - v) * .5
        sp = 2.2 * T + 5.5 * math.exp(-3.2 * (T - t0)) + 7 * u; c.coin(p, big * min(1., e) * (1 - .35 * u), .13, rot(yaw=-math.radians(8) + .75 * math.sin(sp)), GRN, 14, 1, seed=4 + i); c.glow(p + (0, -.6, 0), 2.6, GRN, .32 * min(1, e))
def staff_paid(T): return ease(seg(T, COINS[1][1] + COINS[1][2] - .06, .22))
def treating(c, T, a):
    """the table, the one who lies on it, the one who treats"""
    k = press(T); g = staff_paid(T); up = (0, 0, -.045 * k); B.draw(c, [B.item('pf_treat', pos=TO, rot=view(8.) @ TX, scale=TK, dim=a, hide=('struts', 'foot', 'wheels'), parts=dict(staff=up, staff_h=up), pc=dict(staff=mix(WH, GRN, g), staff_h=mix(WH, GRN, g)))], w=15); col = mix(CARD, mix(WH, GRN, g), a); h = lambda x, z: TP(-.02 + x, .40 - .30, 2.22 + z - .045 * k); sm = ease(seg(T, tLove - .05, .3))
    for s_ in (-1, 1): e = c.px(h(s_ * .085, .05))[0]; c.pen([e, e + (0, 3)], col, 17 * a, 1, seed=50 + s_)
    c.path([h(.10 * math.cos(u), -.075 - (.015 + .055 * sm) * math.sin(u) + .02 * sm) for u in np.linspace(math.pi, 0, 10)], col, 11 * a, 1, seed=53)
@shot(C6 - .4, C8, dim=1.)
@flow.shutter(2)
def light(c, t):
    T = c.T
    if not on(T, C6, C8): return
    e = ember(T); dn = sink(T); yd = A((math.sin(math.radians(8)), math.cos(math.radians(8)), 0))
    with W.on(c):
        g = mountain(T, h=lambda x, y, T: hill(x, y, T) + 5.2 * smv((y - 4.) / 5.) + 1.0 - 19. * dn, k=.62); g = hollow(g, T); g = lamplit(g, CAVE + (0, -.6, 0), e * (1 - dn) * 1.15, r=3.7, base=.085, col=GRN, tint=1.); g = PF.join(g); g['dim'] = PF.hush(c, g['P'], g['dim'])
        op = ease(seg(cave(T), .5, 1.0)); c.glow(CAVE + (0, -1.2, .4), 3.4, GRN, .5 * e * (1 - .7 * dn)); d = (g['P'] - W.ray(T, (1920, 1080))[0]) @ yd; back_ = d > 9.2; PF.sheets(c, light=(.3, -.5, .8), **{k: v[back_] for k, v in g.items()})
        if op > .01: treating(c, T, op)
        PF.sheets(c, light=(.3, -.5, .8), **{k: v[~back_] for k, v in g.items()}); coins(c, T)
    with c.front():
        with PF.tucked(c): breast(c, T, k=.30, sink=8.5 * into(seg(T, tPaid2, C8 - tPaid2 - .5), 1.8))
# ---------------------------------------------------------------- 8  the heap confesses: a light in the paper throws the shadow of all their wishes on the wall, and the shadow is his place, door open, light on. The last page closes the roof
HC = np.load(LF + '/sims/pf_heap.npz'); HP, HR, HS, LAMP, HX, HB = HC['P'], HC['R'], HC['S'], HC['L'], float(HC['house'][0]), float(HC['house'][1]); LASTP = PF.take('pf_last'); LAND = at('off', 0, at('pissing anyone')) + .10; tEvery = C9 + .40; tHome = LAND + .30
MOUND = PF.Heap(x=(-9., 1.2), y=(4.6, 9.3), step=1.0, size=SIZE, seed=21, tilt=.22)
def left(x, y, T=0.):
    """what is left of the flood: a heap against the glass front, high on the left. It never rises into the light that must reach the wall"""
    top = LAMP[2] + (HB - LAMP[2]) * (y - LAMP[1]) / (12.52 - LAMP[1]) - .55; return np.where(y > LAMP[1], top, LAMP[2] - .55 - .75 * (LAMP[1] - y)) - 8. * smv((x + .9) / 4.2) + .16 * np.sin(x * 1.7 + y) + .12 * np.sin(y * 2.3 - x)
def _hill():
    """the shadow of the heap itself: a dark hill of paper corners the house stands on"""
    g = np.random.default_rng(6); O = [np.array([(-30., HB - .5), (40., HB - .5), (40., -9.), (-30., -9.)])]
    for x in HX + np.linspace(-9.5, 9.5, 46):
        x += g.uniform(-.2, .2); d = abs(x - HX); t = HB + (g.uniform(-.40, -.02) if d < 4.6 else g.uniform(-.5, .35) - .10 * (d - 4.6)); w, h, a = g.uniform(1.6, 2.6), g.uniform(2.4, 3.6), g.uniform(-.6, .6); q = np.array([(-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2), (-w / 2, -h / 2)]) @ np.array([(math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))]); O.append(q + (x, t - q[:, 1].max()))
    return O
HILL_ = _hill()
HA = PF.seen(lambda X: W.canvas(LAND + .8, X), HP, HR, HS, [WALLS, PRIV], apart=200., least=4000.)
def lit8(T): """the light in the heap"""; return ease(seg(T, tEvery - .10, .55)) * (1 + .02 * math.sin(T * 9))
@shot(C9 - .4, V.R['len'] + .5, dim=1.)
@flow.shutter(5)
def confess(c, t):
    T = c.T
    if not on(T, C9, V.R['len'] + 1): return
    l = lit8(T); u = T - (LAND - LASTP.land[0]); P, R, Bn, _ = LASTP.at(max(0., u)); there = u > 0; g8 = ease(seg(T, tHome, .35))
    with W.on(c):
        x0, x1, z0, z1 = HC['door']; wx0, wx1, wz0, wz1 = HC['win']; PF.confess(c, np.r_[HP, P] if there else HP, np.r_[HR, R] if there else HR, np.r_[HS, LASTP.S] if there else HS, LAMP, 12.52, (HX, HB + 3.4, 5.75), a=.72 * l, ground=HILL_, tint=[((x0 - .1, x1 + .1, z0 - .4, z1 + .1), GRN, g8), ((wx0 - .1, wx1 + .1, wz0 - .1, wz1 + .1), GRN, g8)])
        P_, R_, S_, B_ = MOUND.at(lambda x, y: left(x, y, T)); e = W.ray(T, (1920, 1080))[0]; y = np.linalg.norm(P_ - e, axis=1); m = dict(P=P_, R=R_, S=S_, bend=B_, dim=np.clip(1.15 - (y - 3) / 14, .20, 1) * (.5 + .5 * MOUND.u[:, 2]), write=np.where((MOUND.u[:, 1] < .3) & (y < 11), .9, 0), seed=MOUND.seed)
        h = dict(P=HP, R=HR, S=HS, bend=(0, 0, 0), dim=1., write=np.where(HA < 0, 1., 0.), seed=np.arange(len(HP)) * 1.7, arts=HA, w=14.); g = lamplit(PF.join(m, h), LAMP + (0, 0, .6), l, r=5.2, base=.30); g['shade'] = np.minimum(g['shade'], 40)
        if there: g = PF.join(g, dict(P=P, R=R, S=LASTP.S, bend=Bn, dim=.78 + .22 * l, arts=MACH_S + 1000, seed=5., w=16., halo=8.))
        g['dim'] = PF.hush(c, g['P'], g['dim']); PF.sheets(c, light=(-.3, -.5, .8), **g)
