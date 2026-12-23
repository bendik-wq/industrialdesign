"""Bakes for the reel `uniform` (../../lab/cloth_ink.py). python3 cloth_ink_uniform.py [name ...]   (env.sh uniform first). Every time comes from his words in ../../reels_motion/r_uniform.py"""
import os, sys
os.environ['VERT'] = '1'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../' + d for d in ('reels_motion', 'longform', 'lab')]
import numpy as np, vert as V
sys.modules['vert'] = V; V.load('uniform'); import r_uniform as U, cloth_ink as C; from vert import at, end; A = U.A
def on_pipe(a, T0, T1, S, reach=1.22):
    """it leans on the real pipe: belly against it, both cuffs holding on, hand over hand when he walks on"""
    hands = C.walk_hands(U.boss_x, reach * S, T0 - 1.6, T1); a.rod(U.pipe(-34), U.pipe(26), U.PR)
    def grip(g):
        def f(T): x, l = hands(T, g); return U.pipe(x) + A(0, -.06 * S, U.PR + (.05 + .30 * l) * S)
        return f
    a.aim['l'], a.aim['r'] = grip(-1), grip(1); return hands
def boss_a(save=True, t1=None):
    """0 to 12 s: it points at him, looks him up and down, straightens its tie, waits, picks, picks, picks, shows its own cloth, shrugs, folds its arms, shakes its head"""
    S = U.SA; a = C.Act(S=S, at0=U.pipe(0.)); w = at; yaw = U.lens_yaw; a.face = yaw; fwd = lambda T: A(-np.sin(yaw(T)), np.cos(yaw(T)), 0); rise = []; H = lambda T: 1.78 + sum(k * float(C.ss((T - t) / d)) for t, k, d in rise)
    a.stand(lambda T: (U.pipe(U.boss_x(T)) + fwd(T) * .22 * S, H(T))); on_pipe(a, 0, U.tB, S); grip = a.aim['l']
    jab = [(-.22, 1.), (w('quit') + .02, 1.), (w('job') + .02, 1.)]; pick = [(w('picking') + .02, .92), (w('on', after=7.) + .03, .96), (w('me', after=7.2) + .03, 1.05)]
    def poke(T): return max([0.] + [k * float(C.ss((T - t + .13) / .13) * (1 - .55 * C.ss((T - t - .05) / .16))) for t, k in jab + pick])
    def finger(T):                                                          # the cuff on the line from its shoulder to his jacket collar, stretched out on every poke
        sh = U.pipe(U.boss_x(T)) + A(0, 0, (H(T) - .28) * S) - .9 * S * A(np.cos(yaw(T)), np.sin(yaw(T)), 0); to = U.there(T, (V.view(T)[0, 0] * V.R['md'][V._i(T)] + V.view(T)[0, 2] - 420, 3480), 10.5); d = to - sh; return sh + d / np.linalg.norm(d) * S * (1.18 + .80 * poke(T))
    a.aim['l'] = lambda T: finger(T) if T < 1.35 or w('he\'d') - .1 < T < w('for', after=7.) + .05 else grip(T)
    a.pose(-9, to_l=1., to_r=1., nod=.26, lean=.08, breath=1.08, look=.30, chin=.34, finger_l=1., pole_l=(-.8, -.2, .3), pole_r=(1., .1, .1), shrug_l=.05)
    a.pose(1.12, d=.22, to_l=0., finger_l=0., nod=.40, lean=.14, chin=.62, look=.42, arm_l=(-.72, -.35, -1.34), pole_l=(-1., .05, .30), wrist_l=.35)      # one cuff on the hip: up and down it looks him
    a.pose(1.52, d=.20, chin=.05).pose(1.86, d=.22, chin=.66)
    n = w('new') - .10; a.pose(n, d=.24, to_l=0., arm_l=(-.05, -.50, -.34), pole_l=(-1., -.15, -.25), wrist_l=0., nod=.04, lean=0., look=0., chin=-.10, breath=1.28, shrug_l=.10, shrug_r=.06)      # the tie
    for i in range(4): a.pose(n + .30 + .12 * i, d=.09, arm_l=(-.05 + (.07 if i % 2 else -.05), -.50, -.34 + (.03 if i % 2 else -.02)), tilt=.07 if i % 2 else -.06)
    a.pose(w('at', after=3.2) + .06, d=.30, to_l=1., nod=.24, lean=.04, tilt=0., chin=.26, look=.28, breath=1.05, shrug_l=.03, shrug_r=.03)
    m = w('It', after=4.) - .05; rise.append((m, -.30, .40)); a.pose(m, d=.35, nod=.44, chin=.50, look=.36, tilt=.16)                          # gets comfortable
    s = w("he'd") - .16; rise.append((s, .34, .30)); a.pose(s, d=.22, to_l=1., finger_l=1., nod=.32, lean=.12, chin=.44, look=.36, tilt=0., shrug_l=.10, breath=1.15)
    u = w('for', after=7.) + .02; a.pose(u, d=.18, to_l=0., arm_l=(.34, -.52, -.78), pole_l=(-1., -.2, -.3), finger_l=.7, nod=.05, lean=-.04, chin=.05, look=.10, breath=1.25).pose(u + .24, d=.08, arm_l=(.30, -.42, -.74)).pose(u + .36, d=.08, arm_l=(.36, -.54, -.80)).pose(u + .48, d=.08, arm_l=(.30, -.42, -.74))
    l = w('lack') - .16; a.pose(l, 'shrug', d=.22, to_l=0., to_r=0., finger_l=0., nod=.16, look=.36, chin=.20, tilt=.16, lean=.06, breath=1.0)
    f = w('uniform', nth=1) - .02; a.pose(f - .16, d=.10, breath=1.25, shrug_l=.16, shrug_r=.16).pose(f, 'fold', d=.26, to_l=0., to_r=0., nod=.02, lean=-.05, look=-.10, chin=-.06, tilt=0., breath=1.08)
    k = w('wore') - .04; [a.pose(k + .27 * i, d=.17, look=.46 if i % 2 else -.34, chin=.10) for i in range(4)]; a.pose(k + 1.08, d=.2, look=.30, chin=.18); a.taps = []
    [a.pose(k + .12 + .30 * i, d=.08, hem_r=.8 if i % 2 == 0 else 0.) for i in range(4)]
    return a.bake('ci_boss_a', 0, t1 or U.tB, save=save)
ALL = dict(boss_a=boss_a)
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n]()
