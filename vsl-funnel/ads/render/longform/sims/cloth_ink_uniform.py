"""Bakes for the reel `uniform` (../../lab/cloth_ink.py). python3 cloth_ink_uniform.py [name ...]   (env.sh uniform first). Every time comes from his words in ../../reels_motion/r_uniform.py"""
import os, sys
os.environ['VERT'] = '1'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../' + d for d in ('reels_motion', 'longform', 'lab')]
import numpy as np, vert as V
sys.modules['vert'] = V; V.load('uniform'); import r_uniform as U, cloth_ink as C; from vert import at, end; A = U.A
def on_pipe(a, root, T0, T1, S, reach=(1.02, 1.12), until=1e9):
    """it leans on the real pipe: belly against it, both cuffs holding on, hand over hand when he walks on"""
    hands = C.walk_hands(root, S, T0 - 1.6, T1); a.rod(U.pipe(-34), U.pipe(26), U.PR, until)
    def grip(g):
        def f(T): x, l = hands(T, g); x += g * (reach[g > 0] - 1) * S; return U.pipe(x) + A(0, -.06 * S, U.PR + (.05 + .30 * l) * S)
        return f
    a.aim['l'], a.aim['r'] = grip(-1), grip(1); return hands
ss = lambda x: float(C.ss(x))
class Rise(list):
    """how high the neck stands above the pipe: rises added up"""
    def __init__(s, h0): s.h0 = h0
    def __call__(s, T): return s.h0 + sum(k * ss((T - t) / d) for t, k, d in s)
def stand(a, S, root, H, back=.22): yaw = U.lens_yaw; a.face = yaw; a.stand(lambda T: (U.pipe(root(T)) + A(-np.sin(yaw(T)), np.cos(yaw(T)), 0) * back * S, H(T)))
def poke(T, L, up=.13, dn=.16): return max([0.] + [k * ss((T - t + up) / up) * (1 - .8 * ss((T - t - .05) / dn)) for t, k in L])
def over_head(L, depth, rest=300, px=(-60, 0)):
    """the cuff that points down at him from above; on every poke it comes down to his real hair"""
    def f(T): x, y = U.hair(T); return U.there(T, (x + px[0], y - 84 - rest * (1 - poke(T, L))), depth)
    return f
UP = dict(pole_r=(.55, -.30, 1.), finger_r=1., wrist_r=0.)
def boss_a(save=True, t1=None):
    """0 to 12 s: it points at him, looks him up and down, straightens its tie, waits, picks, picks, picks, shows its own cloth, shrugs, folds its arms, shakes its head"""
    S = U.SA; a = C.Act(S=S, at0=U.pipe(0.)); w = at; H = Rise(1.78); stand(a, S, U.boss_x, H); on_pipe(a, U.boss_x, 0, U.tB, S); grip = a.aim['r']
    jab = [(-.02, 1.), (w('job') + .04, 1.)]; pick = [(w('picking') + .04, 1.), (w('on', after=7.) + .05, 1.), (w('me', after=7.2) + .06, 1.)]; high = over_head(jab + pick, 13.)
    a.aim['r'] = lambda T: high(T) if T < 1.5 or w("he'd") - .3 < T < w('for', after=7.) + .1 else grip(T)
    a.pose(-9, to_l=1., to_r=1., nod=.26, lean=.05, breath=1.08, look=.42, chin=.42, shrug_r=.16, **UP)
    a.pose(1.12, d=.26, to_r=0., arm_r=(.74, -.34, -1.40), pole_r=(1., .05, .30), finger_r=0., wrist_r=.35, nod=.40, lean=.10, chin=.64, look=.46, shrug_r=.04)      # one cuff on the hip: it looks him up and down
    a.pose(1.50, d=.18, chin=.02).pose(1.84, d=.20, chin=.68)
    n = w('new') - .10; H.append((1.78, -.34, .50)); H.append((w('at', after=3.2) + .06, .34, .34)); a.pose(n, d=.24, to_l=0., arm_l=(-.05, -.50, -.34), pole_l=(-1., -.15, -.25), nod=.04, lean=0., look=0., chin=-.10, breath=1.28, shrug_l=.10, shrug_r=.06)      # the tie
    for i in range(4): a.pose(n + .30 + .12 * i, d=.09, arm_l=(-.05 + (.07 if i % 2 else -.05), -.50, -.34 + (.03 if i % 2 else -.02)), tilt=.07 if i % 2 else -.06)
    a.pose(w('at', after=3.2) + .06, d=.30, to_l=1., to_r=1., wrist_r=0., nod=.24, lean=.04, tilt=0., chin=.26, look=.28, breath=1.05, shrug_l=.03, shrug_r=.03)
    m = w('It', after=4.) - .05; H.append((m, -.28, .40)); a.pose(m, d=.35, nod=.42, chin=.50, look=.36, tilt=.16)                          # gets comfortable
    s = w("he'd") - .22; H.append((s, .32, .30)); a.pose(s, d=.22, to_r=1., nod=.28, lean=.06, chin=.44, look=.44, tilt=0., shrug_r=.16, breath=1.15, **UP)
    u = w('for', after=7.) + .02; a.pose(u, d=.18, to_r=0., finger_r=.5, pole_r=(1., -.1, -.2), arm_r=(.42, -.50, -.72), nod=.05, lean=-.04, chin=.05, look=.10, breath=1.25, shrug_r=.04)      # this. uniform.
    [a.pose(u + .24 + .12 * i, d=.08, arm_r=(.42, -.40 if i % 2 == 0 else -.52, -.70)) for i in range(4)]
    l = w('lack') - .16; a.pose(l, 'shrug', d=.22, to_l=0., to_r=0., finger_r=0., nod=.16, look=.36, chin=.20, tilt=.16, lean=.06, breath=1.0)
    f = w('uniform', nth=1) - .02; a.pose(f - .16, d=.10, breath=1.25, shrug_l=.16, shrug_r=.16).pose(f, 'fold', d=.26, to_l=0., to_r=0., nod=.02, lean=-.05, look=-.10, chin=-.06, tilt=0., breath=1.08)
    k = w('wore') - .04; [a.pose(k + .27 * i, d=.17, look=.46 if i % 2 else -.34, chin=.10) for i in range(4)]; a.pose(k + 1.08, d=.2, look=.30, chin=.18)
    return a.bake('ci_boss_a', 0, t1 or U.tB, save=save)
def boss_b(save=True, t1=None, t0=None, name='ci_boss_b'):
    """12 s to the stare: listens, stands to attention for the one above it, holds the target higher and higher, is asked, has no answer, is a shirt on a hanger"""
    S = U.SB; w = at; H = Rise(1.52); back_ = [(U.tB - 9, -.9, .1), (w('CEO') + .10, -1.0, .30), (U.CEO[1] + .05, 1.7, .45), (U.tFace[1] - .9, -1.25, .2)]; root = lambda T: U.boss_x(T) + sum(k * ss((T - t) / d) for t, k, d in back_); a = C.Act(S=S, at0=U.pipe(-12.)); stand(a, S, root, H); on_pipe(a, root, U.tB, U.tS, S, until=w('answer.') + .5)
    grip = a.aim['l'], a.aim['r']; hold = lambda g: (lambda T: BO(T, g)); fr = {}
    def BO(T, g):                                                            # both cuffs carry the target
        yaw = U.lens_yaw(T); R = C.rotv((0, 0, 1), yaw); O = U.pipe(root(T)) + A(-np.sin(yaw), np.cos(yaw), 0) * .22 * S + A(0, 0, H(T) * S); return O + S * R @ (U.board(T) + A(g * .52, .02, -.06))
    b0, b1 = U.tBoard - .05, U.tFace[0] + .05; a.aim['l'] = lambda T: BO(T, -1) if b0 < T < b1 else grip[0](T); a.aim['r'] = lambda T: BO(T, 1) if b0 < T < b1 else grip[1](T)
    a.pose(-9, to_l=1., to_r=1., nod=.36, lean=.10, look=.52, chin=.34, tilt=.16, breath=1.05)                                                # it leans in: go on, say it
    e = w('was,') + .22; a.pose(e, d=.22, to_r=0., arm_r=(.60, -.20, .02), pole_r=(1., -.1, .1), wrist_r=0., shrug_r=.10, tilt=.26, lean=.16).pose(w('met') - .02, d=.24, to_r=1., tilt=.10, lean=.08)      # a cuff behind the ear it does not have
    c = w('CEO') + .06; H.append((c, .22, .18)); a.pose(c, d=.12, to_l=0., to_r=0., arm_l=(-1.02, -.02, -2.12), arm_r=(1.02, -.02, -2.12), look=.95, chin=-.05, tilt=0., nod=0., lean=-.06, breath=1.40, shrug_l=.16, shrug_r=.16, perk=.8, open=.5)      # attention!
    H.append((c + .40, -.50, .50)); a.pose(c + .42, d=.16, open=0., perk=.2, arm_l=(-.05, -.50, -.34), pole_l=(-1., -.15, -.25)); [a.pose(c + .62 + .10 * i, d=.07, arm_l=(.02 if i % 2 else -.10, -.50, -.34)) for i in range(3)]; a.pose(c + 1.0, d=.22, arm_l=(-1.02, -.02, -2.12), pole_l=(-.7, .25, -.5), breath=1.05, shrug_l=.04, shrug_r=.04, look=.9, chin=-.10)
    y = w('didn\'t', after=16.) + .1; [a.pose(y + .22 * i, d=.12, chin=.24 if i % 2 == 0 else -.10, nod=.07 if i % 2 == 0 else .0, look=.62) for i in range(6)]      # yes, yes, of course
    a.pose(U.CEO[1] + .10, d=.2, look=.75, chin=.1, tilt=.12, nod=.1); H.append((U.CEO[1] + .10, -.12, .4))
    t = U.tBoard; a.pose(t, d=.30, to_l=1., to_r=1., pole_l=(-1., -.1, -.35), pole_r=(1., -.1, -.35), look=.36, chin=.10, tilt=0., nod=.06, lean=0., breath=1.15)
    for i, h in enumerate(U.HIT): a.pose(h + .01, d=.05, chin=-.45 - .2 * i, nod=-.04, shrug_l=.10 + .10 * i, shrug_r=.10 + .10 * i, look=0.)
    q = U.tFace[1]; a.pose(q - .9, 'hips', d=.2, to_l=0., to_r=0., nod=.10, lean=.04, look=-.20, chin=-.12, breath=1.18, tilt=0., open=0., perk=0.); H.append((q - .9, .72, .2))
    a.pose(w('Why do') + .10, d=.16, look=.52, chin=.18)                                                                               # who, me?
    p = w('problem', nth=1) - .02; a.pose(p, d=.26, to_r=0., arm_r=(.86, -.42, .52), pole_r=(1., -.05, -.45), finger_r=1., wrist_r=0., breath=1.42, shrug_l=.12, shrug_r=.18, look=.40, chin=-.16, nod=-.02, lean=-.03)      # well!
    z = end('with it?') - .06; H.append((z - .1, .10, .25)); a.pose(z, d=.12, open=.50, perk=.60, breath=1.52)                                      # opens the collar to speak ...
    a.pose(w("couldn't") + .02, d=.10, open=.06).pose(w('give') - .02, d=.09, open=.46).pose(w('me an') + .02, d=.10, open=.04, arm_r=(.84, -.40, .26)).pose(w('an answer') + .02, d=.09, open=.34, finger_r=.5)
    o = w('answer.') + .05                                                   # nothing. One thing after the other, so the outline stays a shirt: the collar falls, the arm swings out and down, the air goes, and only then it drops
    a.pose(o, d=.16, open=0., perk=-.30, chin=.50, look=.10, nod=.14, lean=0., finger_r=0., shrug_l=.02, shrug_r=.02, wrist_l=0., wrist_r=0.); a.pose(o + .02, d=.15, arm_r=(1.52, -.14, -.62), pole_r=(.5, .1, .8)).pose(o + .17, d=.20, arm_r=(1.13, -.08, -1.96), pole_r=C.REST['pole_r']); a.pose(o + .06, d=.26, arm_l=(-1.13, -.08, -1.96), pole_l=C.REST['pole_l'])
    a.pose(o + .10, d=.30, breath=.62, shrug_l=-.10, shrug_r=-.10).pose(o + .38, d=.26, breath=.12, chin=.30, look=0., nod=0.); H.append((o + .12, -.20, .45)); d = o + .48; a.damp = .30; a.let_go(o, body=.38, arm_l=.40, arm_r=.44, sh_l=1e6, sh_r=1e6, neck=1e6)
    a.stand(a.stands, drop=d, catch=U.pipe(U.pipe_at(d + .3, 485.)) + A(0, 0, U.PR)); a.kick = [(d + .30, (.55, .12))]; a.thick = lambda T: 1.1 * ss((T - d - .30) / .3); a.air = lambda T: .55 - .43 * ss((T - o - .1) / .3); return a.bake(name, t0 or U.tB, t1 or U.tS + .1, save=save)
def ceo(save=True):
    """the one above: comes up behind him, looks at what he is wearing, shrugs"""
    S = U.SB * 1.02; w = at; a0, a1 = U.CEO; cx = U.pipe_at; r_ = U._smooth(lambda t: U.pipe_at(t, 1500.), U.tB, U.tB + 7, .5); H = Rise(-1.7); H += [(a0, 3.62, .42), (a1, -3.7, .42)]; a = C.Act(S=S, at0=U.pipe(-6.)); stand(a, S, r_, H, back=.50); on_pipe(a, r_, U.tB + 1, a1 + .7, S, reach=(1.12, 1.12))
    a.pose(-9, to_l=0., to_r=0., arm_l=(-.9, -.1, -2.), arm_r=(.9, -.1, -2.), breath=1.2, nod=.05); a.pose(a0 + .30, d=.3, to_l=1., to_r=1., nod=.24, chin=.20, look=-.10)
    q = w('what I\'m wearing', after=15.) - .1; a.pose(q, d=.28, chin=.66, nod=.40, look=-.12, tilt=.10); a.pose(w('My manager', after=16.) - .02, d=.3, chin=.10, nod=.12, look=-.62, tilt=0.)      # what he is wearing; then the small boss
    p = w('problem', after=16.) - .10; a.pose(p, 'shrug', d=.22, to_l=0., to_r=0., arm_l=(-1.40, -.50, -.62), arm_r=(1.40, -.50, -.62), look=-.10, chin=.02, tilt=.14, nod=.05, breath=1.1); a.pose(w('wearing', after=17.5), d=.34, to_l=1., to_r=1., arm_l=C.REST['arm_l'], arm_r=C.REST['arm_r'], pole_l=(-1., .1, .1), pole_r=(1., .1, .1), wrist_l=0., wrist_r=0., shrug_l=.02, shrug_r=.02, perk=0., nod=.26, chin=.44, look=-.05, tilt=0.)
    return a.bake('ci_ceo', a0 - .1, a1 + .5, save=save)
def kite(save=True):
    """the empty shirt on two strings in his real fingers: his hand steers it"""
    a = C.Act(S=U.S2, hook=lambda T: U.kite_top(T) + A(0, 0, .62 * U.S2), g=9., at0=(0, 0, 0)); a.roll = U.kite_roll; a.canopy(U.kite_hands, U.kite_open); a.wind = lambda T: (1.2, 0, 9.); a.gust = .55; a.pose(-9, look=-.12, chin=.10, perk=.15); a.stem = .62; return a.bake('ci_kite', U.tKite, U.tLeap, save=save)
def chute(save=True):
    """the same shirt floats above him; the small man leaps for its sleeves, hangs on, it loses its air on 'nothing', and is full again once the first old head sits in its collar"""
    a = C.Act(S=U.S3, hook=lambda T: U.shirt_top(T) + A(0, 0, .62 * U.S3), g=12., at0=(0, 0, 0)); a.roll = U.shirt_roll; a.canopy(U.cuffs, U.air); a.wind = lambda T: (.8 * np.sin(T * 1.7), 0, 7.); a.gust = .5; a.pose(-9, chin=.06, perk=.1); return a.bake('ci_chute', U.tLeap + 1., U.tEnd, save=save)
def giant(save=True):
    """the same shirt with a head in it: comes up behind him and holds up his two clinics, one on each cuff"""
    S = U.S4; H = Rise(-1.9); H += [(U.tOwn + .02, 3.68, .50)]; a = C.Act(S=S, at0=(0, 0, 0)); x0 = -1.08; a.stand(lambda T: (A(x0, 1.0, 1.32 - 1.78 * S), H(T) + sum(-.10 * np.exp(-6 * (T - t)) * np.sin(13 * (T - t)) for t in (U.tMore,) if T > t))); w = at
    a.pose(-9, arm_l=(-1.0, -.12, -1.95), arm_r=(1.0, -.12, -1.95), breath=1.15, nod=.03)
    L = lambda t, z, d=.22: a.pose(t, d=d, arm_l=(-1.02, -.42, z), pole_l=(-.55, .05, -1.)); Rr = lambda t, z, d=.22: a.pose(t, d=d, arm_r=(1.34, -.42, z), pole_r=(.45, .05, -1.))
    L(U.tOne - .22, -.10); a.pose(U.tOne - .10, look=-.35, lean=-.03); Rr(U.tTwo - .22, .22); a.pose(U.tTwo - .10, look=.35, lean=.03); a.pose(w('clinics,') + .15, d=.3, look=.22, chin=.22, lean=0.)
    for i, t in enumerate(np.arange(U.tTwo + .8, U.tMore - .4, .85)): s_ = 1 if i % 2 else -1; L(t, -.10 + .07 * s_, .7); Rr(t, .22 - .07 * s_, .7)
    a.pose(U.tSmile[1] + .1, d=.3, look=-.28, chin=.10); a.pose(U.tMore - .3, d=.25, look=0., chin=-.05, shrug_l=.06, shrug_r=.06); [a.pose(U.tMore + .25 + .36 * i, d=.30, tilt=.07 if i % 2 == 0 else -.06, lean=.025 if i % 2 else -.025) for i in range(4)]
    return a.bake('ci_giant', U.tOwn, V.R['len'], save=save)
ALL = dict(giant=giant, titles=lambda: U.fit_titles(), boss_a=boss_a, boss_b=boss_b, ceo=ceo, kite=kite, chute=chute)
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
