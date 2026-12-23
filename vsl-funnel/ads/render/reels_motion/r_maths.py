"""maths: "23,000 clinics. I only need 150."
The plus sign carries it. It hangs on one clinic, turns out to be one of 23,000, 150 of them turn green, it does the sum, and when everything else has been taken away it is all that is left (last picture = first picture, so it loops).
Drawn with ../lab/blend_ink.py. Models: $BPY ../lab/blend_ink_models.py; $BPY ../longform/sims/blend_ink_maths.py"""
import math, zlib
from vert import *
from motion import *
import motion as M, blend_ink as B
pi = math.pi; hump = lambda T, a, b: ease((T - a) / ((b - a) / 2)) * (1 - ease((T - (a + b) / 2) / ((b - a) / 2)))
def act(t0, t1, cut_in=False, **k):
    """a shot that may begin and end exactly on a cut: the room dims just before it, the ink is there from the first frame and gone with the last"""
    def d(f):
        g = lambda c, t: f(c, c.T) if t0 - 1e-3 <= c.T < t1 else None
        g.__name__ = f.__name__; shot(t0 - (.45 if cut_in else 0), t1, **k)(g); return f
    return d
# ---- the world: 23,000 clinics, 200 streets by 115 rows. One of them is ours
ry = np.random.default_rng(7); NX, NY, GX, GY = 200, 115, 6.6, 8.4; ME = 100
FLD = np.stack([(np.arange(NX)[None] - ME) * GX + ry.uniform(-.35, .35, (NY, NX)), np.arange(NY)[:, None] * GY + ry.uniform(-.8, .8, (NY, NX)), np.zeros((NY, NX))], -1).reshape(-1, 3); YAW = ry.uniform(-.05, .05, len(FLD)); FLD[ME] = 0; YAW[ME] = 0; LOD = ('clinic', 'clinic_mid', 'clinic_far')
FOG = (80, 480, .5); SIGN = (0, -.1, H_ := 2.92)
def cam_a(c, T): e = keys(T, (.25, 0.), (4.6, 1.)); q = e ** 1.5; B.aim(c, SIGN, 9.4 * math.exp(q * 2.), lerp(-.10, .47, ease(e * 1.05)), 0, lerp(4.9, -1.4, e)); return e
@act(-1, 5.84)
def one_to_all(c, T):
    e = cam_a(c, T); I, n = B.crowd(c, FLD, LOD, YAW, fog=FOG); B.draw(c, I, w=lerp(17, 15, e), fog=FOG); c.void(.85 * ease((T - .5) / 2))
# ---- 150 of them
PICK = {}
def cam_b(c, T): e = ease((T - 11.9) / 1.9); B.aim(c, (0, 0, 0), 62 * math.exp(.035 * (T - 8.4) + 1.5 * e), lerp(.52, .66, e), 0, lerp(-1.4, -.6, e)); return e
def pick():
    if 'k' not in PICK:
        c = Canvas(None, 0, 1); cam_b(c, 11.); q, y = c._p(FLD + (0, 0, 1.5)); ok = np.flatnonzero((q[:, 0] > 90) & (q[:, 0] < W - 90) & (q[:, 1] > 830) & (q[:, 1] < 2350) & (np.hypot(q[:, 0] - 1080, (q[:, 1] - 2500) * .9) > 700)); np.random.default_rng(3).shuffle(ok); sel = []; R = 150.
        while len(sel) < 150:                                              # spread evenly on screen, a little tighter toward the horizon
            for i in ok:
                r = R * (.55 + .45 * min(1, (q[i, 1] - 830) / 900))
                if len(sel) < 150 and all(np.hypot(q[i, 0] - q[j, 0], q[i, 1] - q[j, 1]) > r for j in sel): sel.append(i)
            R *= .93
        d = np.array(sel); PICK['k'] = d[np.argsort(q[d, 1])[::-1]]
    return PICK['k']
@act(8.3, 13.81)
def only_150(c, T):
    e = cam_b(c, T); k = pick(); n = len(k); r = np.random.default_rng(5).permutation(n); t0 = np.where(r < 100, 9.3 + .62 * r / 100, 10.45 + .3 * (r - 100) / 50); on = np.clip((T - t0) / .3, 0, 1); on = on * on * (3 - 2 * on); quiet = lerp(1, .5, ease((T - 8.9) / 1.0)) + .25 * e; dim = np.full(len(FLD), quiet); dim[k] = np.where(on > .02, 0, quiet)
    fg = (80 + 250 * e, 480 + 700 * e, .5 + .1 * e); I, _ = B.crowd(c, FLD, LOD, YAW, dim=dim, fog=fg); B.pools(c, FLD[k] + (0, -1., 0), 5.5, GRN, .5 * on)
    lit_ = on > .02; J, _ = B.crowd(c, FLD[k][lit_], LOD, YAW[k][lit_], near=(26., 90., 420.), col=GRN, tint=.45, mark=.45, wmark=60, w=1.35, fog=(1e4, 2e4, 1.), scale=1.12 + .35 * np.sin(np.pi * on[lit_])) if lit_.any() else ([], 0)
    B.draw(c, I, w=15, fog=fg); J and B.draw(c, J, w=15, wmin=6.5, key='lit'); c.void(.85)
def away(a, b, i=1.6, o=.5): M.ROOM.append((a - .1, b + o + .1, lambda T: dict(peel=ease((T - a) / i) * (1 - ease((T - b) / o)))))
away(.5, 14.6, 2.4, .1)
cam(0, 1., d=0); cam(1.2, .84, d=3.2); cam(5.84, S0, d=0); cam(8.3, .88, d=.7); cam(13.81, S0, d=0)
