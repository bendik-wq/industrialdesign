"""spider: "You guys are absolutely crazy".  A little drawn man and a washing machine on one rope, in the real building where it happened.
One man is too light: the machine wins and he flies up the wall. The treadmill does not move at all. He goes up on the walls and lets the machine down into its real place. Two sit on the next one. In the end three hang on the rope and it goes up.
Tool: lab/climber.py (.md), acts baked by longform/sims/climber_spider.py"""
import math
import numpy as np
import motion as M, vert as V, world, flow, climber as K, climber_parts as P, climber_spider as G
from motion import shot, ease, lerp, seg, cl, keys, WH, GRN, RED
from vert import at, end, cam
from climber import V3, unit
W = world.get(); T0, TB, TC, TC2, TD, TE, TF = 0., at('This is'), at('I was'), at('pulling'), at('I said'), at('Because we'), at('my business partner says')
cut = lambda k: V.R['seg'][k][0] / M.F                                       # reel second at which piece k of the footage starts
# ---------------------------------------------------------------- framing: in the empty rooms the frame follows a point of the place, not a head
def px_(T, P_): return float(W.src(T, np.asarray(P_, float)[None])[0][0, 0])       # where a real point stands in the footage
def follow(t0, t1, fn, step=.45):
    """frame keys that keep a point of the place in the middle: fn(T) -> world point"""
    return [(T, float(np.clip(px_(T, fn(T)), 607, 3233))) for T in np.r_[np.arange(t0 + .001, t1 - .1, step), t1 - .06]]
bar_ = (G.BL + G.BR) / 2; mix3 = lambda T, *k: np.array(keys(T, *k))
AIM = [(0, 1560), (cut(1) - .001, 1600), (cut(1), 2130), (2.1, 2400), (2.75, 2500), (3.4, 2590), (3.95, 2800), (cut(2) - .001, 3020)] + \
      follow(cut(2), cut(3), lambda T: (float(np.interp(T, (4.4, 6.6, 9., 9.8, 10.5), (-5.3, -5.6, -6.0, -6.7, -7.7))), 28., -4.5)) + \
      [(cut(3), 1980), (12.4, 1930), (13.2, 2560), (13.8, 2960), (cut(4) - .001, 3100), (cut(4), 3230), (14.95, 3200), (15.5, 2600), (16., 2230), (16.6, 2120), (cut(5) - .001, 2090)] + \
      follow(cut(5), cut(6), lambda T: bar_ + V3(.5, 0, 0)) + follow(cut(6), cut(7), lambda T: bar_ + V3(.5, 0, 0))
_view = V.view
def aim(T):
    """source pixel that stands in the middle of the frame"""
    from scipy.interpolate import PchipInterpolator as Pc
    if 'f' not in _A:
        t = np.array([a for a, _ in AIM]); x = np.array([b for _, b in AIM], float); b = [cut(k) for k in range(8)]; _A['f'] = [(b[k], b[k + 1], Pc(t[q], x[q])) for k in range(7) for q in [(t >= b[k] - 1e-6) & (t < b[k + 1] - 1e-6)]]
    return next((float(f(min(T, b - .001))) for a, b, f in _A['f'] if a - 1e-6 <= T < b), None)
_A = {}
def view(T):
    T = V._i(T) / M.F; x = aim(T)                                           # one frame of footage has one framing, also inside the shutter
    if x is None: return _view(T)
    s = V.camera(T)[0]; return np.array([[s, 0, 1080 - x * s], [0, s, 3840 - 2160 * s], [0, 0, 1.]])
V.view = M.VIEW = view; M.VIEWR = V.viewr
cam(0, 1.78, d=0); cam(cut(2), 2.25, d=0); cam(6.6, 1.78, d=2.0); cam(cut(6), 2.2, d=0)
V.CAPY.append((cut(2), cut(3), 640.))
# ================================================================ the empty rooms
LAUNDRY = dict(faces=[G.BACK, G.LEFT], lamps=G.TUBE, solid=[G.PIPE.solid()])
def line2(a, b, n=20): u = np.linspace(0, 1, n)[:, None]; return np.asarray(a) * (1 - u) + np.asarray(b) * u
def too_light(c, t):
    """one man, one machine, one rope: the machine is heavier"""
    a = K.take('A1'); R = a.man(t); Mx = a.get('M', t); r1, r2 = a.get('r1', t), a.get('r2', t); K.scene(c, [(R, a.S, 'me')], [K.washer(Mx), K.rope(line2(*r1)), K.rope(np.vstack([line2(r2[0], r2[1]), line2(r2[1], r2[2])]), seed=61)], w=13, more=K.boxsticks(Mx), **LAUNDRY)
LAND = np.c_[P.rz(.5) @ P.ry(.35) * 2.45, V3(-1.9, 20.3, -13.3)]
def up_the_wall(c, t): a = K.take('A2'); R = a.man(t); K.scene(c, [(R, a.S, 'me')], [K.rope(a.get('rope', t)), K.washer(LAND)], w=13, at=R['J']['pel'] * a.S, more=K.boxsticks(LAND) if t < 1.6 else (), **LAUNDRY)
def treadmill(c, t):
    a = K.take('B'); R = a.man(t); I = [K.rope(a.get('rope', t)), K.rope(a.get('knot', t), seed=62)] + ([K.rope(a.get('tail', t), seed=63)] if a.get('off', t) < .5 else [])
    K.scene(c, [(R, a.S, 'me')], I, w=11.5, faces=[G.GFLOOR], lamps=G.GLAMP, solid=[G.POST.solid()], a=.42)
def crumbs(c, X, t):
    for i, x in enumerate(X): c.path([x, x + V3(.03, .02, .05)], (150, 160, 178), 9 + 5 * (i % 3), seed=90 + i)
def on_the_walls(c, t):
    a = K.take('C1'); R = a.man(t); K.scene(c, [(R, a.S, 'me')], [K.rope(a.get('rope', t))], w=14, at=R['J']['pel'] * a.S, **LAUNDRY); 2.62 < t < 3.3 and crumbs(c, a.get('crumbs', t), t)
def into_place(c, t):
    """the drawn machine comes down over the real one, and is it"""
    a = K.take('C2'); R = a.man(t); Mx = a.get('M', t); land = a.get('land', 0); q = K.washer(Mx); q['pa'] = 1 - ease((t - land - .10) / .34); q['dim'] = 1.; k = 1 - ease((t - land - .30) / .30)
    K.scene(c, [(R, a.S, 'me')], [K.rope(a.get('rope', t))] + ([q] if q['pa'] > .02 else []), w=14, at=R['J']['pel'] * a.S, more=K.boxsticks(Mx) if t < land else (), fat=1.25, **LAUNDRY)
    if t > land + .06 and k > .02: g = K.washer(Mx, paper=False); K.ink(c, [g], w=K.px(c, R['J']['pel'] * a.S, 14), a=k, wmax=1.25 * M.D * c.cf / c._p(R['J']['pel'] * a.S)[1][0])
def mug(R, S, k, seed):
    """a mug in his hand (k = 1 left, -1 right)"""
    n = 'l' if k > 0 else 'r'; H = R['J']['H' + n]; p = R['J']['wri_' + n] * S + H @ V3(0, .30, .62) * P.HAND * S - V3(0, 0, .030 * S); return K.B.item('cl_mug', pos=p, scale=S * 1.25, rot=P.rz(0 if k > 0 else math.pi), paper=K.WHITE, col=K.DARK, seed=seed)
def two(n1, n2): 
    def f(c, t):
        a, b = K.take(n1), K.take(n2); R, Q = a.man(t), b.man(t, cut='crew'); K.scene(c, [(R, a.S, 'me'), (Q, b.S, 'mate')], [mug(R, a.S, 1, 71), mug(Q, b.S, -1, 72)], w=13, at=G.BL, faces=[G.LID], lamps=G.SLAMP, solid=[], a=.35, ao=.3)
    return f
frame_ = lambda T: V._i(T) / M.F                                          # the second of the frame that T belongs to: inside the shutter nobody jumps over a cut
def rooms(c, t):
    T = c.T; q = frame_(T); k = next((i for i in range(6, -1, -1) if q >= cut(i) - 1e-6), 0)
    if q >= cut(7) - 1e-6 or k not in ROOMS: return
    with W.on(c): ROOMS[k][0](c, max(0., T - cut(ROOMS[k][1])))
rooms_fine = flow.shutter(4)(rooms); FALLS = ((.56, cut(1)), (cut(4) + 2.53, cut(4) + 2.76))            # the two moments in which something drops: four times as many pictures inside the shutter, or its lines show as a comb
@shot(-1, cut(7) - .03, dim=0)
def garage(c, t):
    """every empty room in one shot, so that ink never lingers over a cut"""
    (rooms_fine if any(a < c.T < b for a, b in FALLS) else rooms)(c, t)
ROOMS = {0: (too_light, 0), 1: (up_the_wall, 1), 2: (treadmill, 2), 3: (on_the_walls, 3), 4: (into_place, 4), 5: (two('D1', 'D2'), 5), 6: (two('E1', 'E2'), 6)}
# ================================================================ his face: the machine on one end of the rope, the men on the other
# The set hangs from his camera, so it swings with every real turn of his hand (climber_spider.camera_way).
WHO = ('me', 'mate', 'new'); HAIR = dict(me='drop', mate='crew', new='crew')
NEAR = (cut(13) - 1.2, at('you need') - .15)                       # the one who says it comes closer (the drawn set does, not his face)
CORN = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (0, 1.42)])
def closer(c, T, k, t):
    """the drawn set grows by a quarter and comes down, so that the man on the machine stands clear of the phone's top bar; the two on the rope move in, and the picture follows the middle of the whole set. Returns how close (0..1)"""
    e = ease((T - NEAR[0]) / .9) * (1 - ease((T - NEAR[1]) / .9)); z = 1 + .24 * e; c.cf = z; c.pp = (200 * e * (-2.35 + 2.63 * z) + 45 * (1 - e), -200 * e * (4.2 - 5.9 * z) + 230 * (1 - e) * ease((T - COMES) / .8))
    if e > .001: Mx = k.get('M', t); l = c._p(CORN @ Mx[:, :3].T + Mx[:, 3])[0][:, 0].min(); r = max(c._p(k.get(f'm{j}_pel', t) - V3(IN * e, 0, 0))[0][0, 0] for j in (0, 1)) + 125; c.pp = (c.pp[0] + .85 * e * (1080 - (l + r) / 2), c.pp[1])
    return e
IN = 1.4; COMES = at('and he comes down') + .1                          # when somebody comes down from above, the picture looks up a little and stays there
def balance(c, T):
    k = K.take('BAL'); t = T - k.d['t0']; S = k.S; I = []; n = 2 if k.get('men', t) < 2.5 else 3; dx = V3(-IN * closer(c, T, k, t), 0, 0)
    for j in range(n):
        q = k.pose(t, f'm{j}_')
        if j < 2: q.update({v: q[v] + dx / S for v in ('pel', 'hl', 'hr', 'fl', 'fr')})
        I += K.body(P.man(cut=HAIR[WHO[j]], **q), S, seed=3 + 40 * j, look=WHO[j], cap=(k.get('capR', t, True), k.get('capP', t)) if j == 2 else None)
    K.ink(c, I + [K.washer(k.get('M', t)), K.rope(k.get('ropeM', t)), K.rope(k.get('ropeH', t) + dx, seed=61)], w=K.px(c, 14., 13))
DOING = at('what we\'re doing'); PULL = DOING - .50; SAY = cut(10); FACE = cut(12); RESP = cut(13)      # wide for "working with a psycho", his face alone for "after a couple of minutes, and he's like", cut: the man with the cap
@shot(PULL, cut(8), dim=.5)
def lunacy(c, t): frame_(c.T) < cut(8) - 1e-6 and balance(c, c.T)
@shot(SAY, FACE, dim=.5)
def one_rope(c, t): frame_(c.T) < FACE - 1e-6 and balance(c, c.T)
@shot(RESP, V.R['len'] + 1, dim=.5)
def respect(c, t): balance(c, min(c.T, V.R['len']))
for A_ in (SAY, RESP):
    @shot(A_ - .35, A_ + .4, dim=0)
    def on_the_cut(c, t, A_=A_):
        """the footage cuts hard here: the set is simply there, it does not fade in"""
        frame_(c.T) >= A_ - 1e-6 and balance(c, max(A_, c.T))
cam(cut(7), 1.78, .5, 0); cam(PULL, .85, .5, .62); cam(cut(8), 1.78, .5, 0); cam(SAY, .85, .5, 0); cam(FACE, 1.78, .5, 0); cam(RESP, .85, .5, 0)
V.CAPY.extend([(DOING - .06, cut(8), 1905.), (SAY, FACE, 1905.), (RESP, V.R['len'] + 1, 1905.)])
# a caption never changes its height while it stands: where the picture jumps, the old one goes with it (its words are long said)
V.MUTE.extend([(cut(2), at('This is') - .06), (cut(3), at('I was') - .06), (PULL + .06, DOING - .06), (cut(8), at('No one') - .06), (cut(10), at('working') - .06), (FACE, at('after he\'s') - .06), (at('with all due') - .06, RESP - .01)])
