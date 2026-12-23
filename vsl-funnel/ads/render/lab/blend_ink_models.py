"""The model library, built by script in Blender:  $BPY blend_ink_models.py [name name ...]   -> $LF/sims/bi_NAME.npz"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blend_ink_make import *
MODELS = {}
def m_(f): MODELS[f.__name__] = f; return f
def plus(name, r, t, d, loc, **kw): a, b = r, t / 2; return prism(name, [(-b, a), (b, a), (b, b), (a, b), (a, -b), (b, -b), (b, -a), (-b, -a), (-b, -b), (-a, -b), (-a, b), (-b, b)], d, loc, **kw)
W_, D_, H_, G_ = 4., 4.4, 2.5, 1.5                                          # the clinic: width, depth, wall height, gable height. Front wall at y = 0, floor at z = 0
def shell(name='walls'):
    w = prism(name, [(-W_ / 2, 0), (W_ / 2, 0), (W_ / 2, H_), (0, H_ + G_), (-W_ / 2, H_)], D_, (0, D_ / 2, 0)); return w
@m_
def clinic():
    w = shell(); i = prism('in', [(-W_ / 2 + .12, .12), (W_ / 2 - .12, .12), (W_ / 2 - .12, H_), (-W_ / 2 + .12, H_)], D_ - .24, (0, D_ / 2, 0)); cut(w, i, box('d', (.95, 1, 1.75), (-.85, 0, .95)), box('n', (1.35, 1, .95), (.8, 0, 1.3)))
    box('door', (.95, .08, 1.75), (-.85, .06, .95), org=(-.5, 0, 0)); ball('knob', .055, (-.5, -.03, .92), n=2, parent=bpy.data.objects['door'])
    f = [box('fr', (1.45, .1, .07), (.8, -.02, 1.3 + s * .5)) for s in (-1, 1)] + [box('fr', (.07, .1, 1.0), (.8 + s * .7, -.02, 1.3)) for s in (-1, 1)]; join('frame', f); join('bars', [box('b', (.05, .06, .95), (.8, .02, 1.3)), box('b', (1.35, .06, .05), (.8, .02, 1.42))], lod=1)
    t = math.atan2(G_, W_ / 2); L = math.hypot(G_, W_ / 2) + .38
    for s, n in ((-1, 'roof_l'), (1, 'roof_r')): box(n, (L, D_ + .5, .12), (s * L / 2 * math.cos(t) + s * .0, D_ / 2, H_ + G_ + .1 - L / 2 * math.sin(t)), (0, s * t, 0))
    plus('sign', .52, .32, .12, (0, -.1, H_ + .42), col='g', k=1.1); box('step', (1.35, .5, .14), (-.85, -.25, .07)); box('step2', (1.6, .85, .07), (-.85, -.42, .0), lod=1)
    export('clinic')
@m_
def clinic_mid():
    w = shell(); t = math.atan2(G_, W_ / 2); L = math.hypot(G_, W_ / 2) + .38
    for s, n in ((-1, 'roof_l'), (1, 'roof_r')): box(n, (L, D_ + .5, .12), (s * L / 2 * math.cos(t), D_ / 2, H_ + G_ + .1 - L / 2 * math.sin(t)), (0, s * t, 0))
    q = lambda n, x, z, a, b, **k: sheet(n, [(x - a, -.02, z - b), (x + a, -.02, z - b), (x + a, -.02, z + b), (x - a, -.02, z + b)], **k); q('door', -.85, .9, .48, .88); q('window', .8, 1.3, .68, .48); plus('sign', .52, .32, .06, (0, -.05, H_ + .42), col='g', k=1.1); export('clinic_mid')
@m_
def clinic_far(): prism('walls', [(-W_ / 2, 0), (W_ / 2, 0), (W_ / 2, H_), (0, H_ + G_), (-W_ / 2, H_)], D_, (0, D_ / 2, 0)); export('clinic_far')
@m_
def test():
    """round, sharp, soft and tangled things for checking the lines"""
    ball('ball', .9, (-3, 0, .9), n=4); lathe('vase', [(.5, 0), (.75, .4), (.7, .9), (.3, 1.4), (.28, 1.7), (.42, 1.85)], 32, (-.8, 0, 0)); c = box('nut', (1.4, 1.4, 1.4), (1.4, 0, .7)); mod(c, 'BEVEL', width=.12, segments=1); cut(c, lathe('h', [(.42, -2), (.42, 2)], 32, (1.4, 0, .7)))
    n = 180; k = [((2.1 + .8 * math.cos(3 * a)) * math.cos(2 * a) * .5 + 4.2, .8 * math.sin(3 * a) * .5, (2.1 + .8 * math.cos(3 * a)) * math.sin(2 * a) * .5 + 1.5) for a in np.linspace(0, 6.283185, n, endpoint=False)]; tube('knot', k, .14, cyclic=True); export('test')
if __name__ == '__main__':
    for n in sys.argv[1:] or MODELS: new(); MODELS[n]()
