"""Everything built for the reel `maths`:  $BPY blend_ink_maths.py [name ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../lab')
from blend_ink_make import *
from blend_ink_models import plus, W_, D_, H_, G_
MODELS = {}
def m_(f): MODELS[f.__name__] = f; return f
pi = math.pi; arc = lambda cx, cz, r, a, b, n=14: [(cx + r * math.cos(x), cz + r * math.sin(x)) for x in np.linspace(math.radians(a), math.radians(b), n)]
# ---- one kit of parts, three businesses: same part names, so each piece of one can turn into the same piece of the next
def kit(front, side_h, roof, door, window, sign):
    T = .12; f = prism('front', front, T, (0, T / 2, 0)); tools = []
    if door: x, w, h = door; tools.append(box('d', (w, 1, h), (x, 0, h / 2 + .06)))
    if window: x, z, w, h = window; tools.append(box('n', (w, 1, h), (x, 0, z)))
    cut(f, *tools); bpy.data.objects[f.name].name = 'front'
    for s, n in ((-1, 'left'), (1, 'right')): box(n, (T, D_ - 2 * T, side_h), (s * (W_ / 2 - T / 2), D_ / 2, side_h / 2))
    prism('back', front, T, (0, D_ - T / 2, 0)); box('floor', (W_, D_, .1), (0, D_ / 2, -.05), lod=.5); roof()
    if window: x, z, w, h = window; box('glass', (w - .05, .05, h - .05), (x, .05, z)); box('bar', (.05, .07, h), (x, .02, z), lod=.6)
    sign()
def gable():
    t = math.atan2(G_, W_ / 2); L = math.hypot(G_, W_ / 2) + .38
    for s, n in ((-1, 'roof_a'), (1, 'roof_b')): box(n, (L, D_ + .5, .12), (s * L / 2 * math.cos(t), D_ / 2, H_ + G_ + .1 - L / 2 * math.sin(t)), (0, s * t, 0))
def flat(h):
    def f():
        for s, n in ((-1, 'roof_a'), (1, 'roof_b')): box(n, (W_ / 2 + .1, D_ + .1, .12), (s * (W_ / 4 + .05), D_ / 2, h - .3))
    return f
@m_
def kit_clinic():
    kit([(-W_ / 2, 0), (W_ / 2, 0), (W_ / 2, H_), (0, H_ + G_), (-W_ / 2, H_)], H_, gable, (-.85, .95, 1.75), (.8, 1.3, 1.35, .95), lambda: plus('sign', .52, .32, .14, (0, -.1, H_ + .42), col='g', k=1.1)); box('door', (.93, .07, 1.73), (-.85, .06, .93), org=(-.5, 0, 0)); export('kit_clinic')
@m_
def kit_garage():
    h = 3.5; kit([(-W_ / 2, 0), (W_ / 2, 0), (W_ / 2, h), (-W_ / 2, h)], h - .3, flat(h), (-.55, 2.2, 1.95), (1.35, 1.35, .75, 1.1), lambda: wheel(2.62))
    d = box('door', (2.2, .07, 1.93), (-.55, .06, 1.03)); cuts = [box('s', (2.05, .03, .04), (-.55, .02, .1 + .32 * i)) for i in range(1, 6)]; join('slats', cuts, lod=.5); export('kit_garage')
def wheel(z, y=-.1, r=.46): return join('sign', [lathe('w', [(r * .5, -.07), (r, -.07), (r, .07), (r * .5, .07), (r * .5, -.069)], 26, (0, y, z), (pi / 2, 0, 0)), lathe('h', [(.09, -.07), (.09, .07)], 14, (0, y, z), (pi / 2, 0, 0))], col='g', k=1.1)
@m_
def kit_cafe():
    h = 3.1; kit([(-W_ / 2, 0), (W_ / 2, 0), (W_ / 2, h), (-W_ / 2, h)], h - .3, flat(h), (-1.2, .9, 1.9), (.55, 1.15, 2.1, 1.3), cupsign); box('door', (.88, .07, 1.88), (-1.2, .06, 1.0), org=(-.5, 0, 0)); a = [mesh('aw', [(x0, 0, .55), (x0 + .5, 0, .55), (x0 + .5, -.9, 0), (x0, -.9, 0), (x0, -.9, -.16), (x0 + .5, -.9, -.16)], [(0, 3, 2, 1), (3, 4, 5, 2)], (0, -.02, 2.0)) for x0 in np.arange(-2, 2, .5)]; join('awning', a); export('kit_cafe')
def cupsign():
    a = lathe('sign', [(.22, 0), (.36, .1), (.42, .6)], 20, (0, -.1, h_c), col='g', k=1.1); b = tube('hd', [(.38, 0, .48), (.66, 0, .5), (.66, 0, .16), (.34, 0, .14)], .05, loc=(0, -.1, h_c), col='g'); join('sign', [a, b], col='g', k=1.1)
h_c = 2.95
@m_
def garage_mid(): h = 3.5; box('walls', (W_, D_, h), (0, D_ / 2, h / 2)); q = lambda n, x, z, a, b, **k: sheet(n, [(x - a, -.02, z - b), (x + a, -.02, z - b), (x + a, -.02, z + b), (x - a, -.02, z + b)], **k); q('door', -.55, 1.0, 1.1, .97); q('window', 1.35, 1.35, .37, .55); wheel(2.62, -.08); export('garage_mid')
@m_
def cafe_mid(): h = 3.1; box('walls', (W_, D_, h), (0, D_ / 2, h / 2)); q = lambda n, x, z, a, b, **k: sheet(n, [(x - a, -.02, z - b), (x + a, -.02, z - b), (x + a, -.02, z + b), (x - a, -.02, z + b)], **k); q('door', -1.2, .97, .44, .94); q('window', .55, 1.15, 1.05, .65); mesh('awning', [(-2, 0, 2.55), (2, 0, 2.55), (2, -.9, 2.), (-2, -.9, 2.)], [(0, 3, 2, 1)]); export('cafe_mid')
@m_
def shop_far(): box('walls', (W_, D_, 3.2), (0, D_ / 2, 1.6)); export('shop_far')
@m_
def globe(): ball('globe', 1., n=5); export('globe')
# ---- the door
@m_
def bigdoor():
    w, h = 3.0, 5.0; wall = prism('wall', [(-5.4, 0), (5.4, 0), (5.4, 9.), (-5.4, 9.)], .5, (0, .25, 0)); cut(wall, box('d', (w, 2, h), (0, 0, h / 2 + .001)))
    join('frame', [box('f', (.28, .7, h + .28), (s * (w / 2 + .14), .1, h / 2 + .14)) for s in (-1, 1)] + [box('f', (w + .9, .8, .34), (0, .05, h + .33))])
    d = box('leaf', (w - .04, .16, h - .04), (0, .12, h / 2), org=(-.5, 0, 0)); [cut(d, box('p', (1.08, .12, b), (x, .04, z))) for x in (-.68, .68) for z, b in ((1.15, 1.5), (3.85, 1.7))]; bpy.data.objects[d.name].name = 'leaf'; L = bpy.data.objects['leaf']
    lathe('knob', [(.06, 0), (.07, .12), (.17, .2), (.2, .3), (.13, .4)], 18, (w / 2 - .3, .04, 2.35), (pi / 2, 0, 0)); box('slot', (.9, .06, .2), (0, .02, 2.42))
    ball('boss', .16, (0, -.02, 3.75), n=3); r = .42; tube('ring', [(r * math.sin(a), 0, -r + r * math.cos(a)) for a in np.linspace(0, 2 * pi, 24, endpoint=False)], .075, cyclic=True, loc=(0, -.16, 3.72), k=1.1, col='g')
    box('step', (w + 1.4, 1.1, .2), (0, -.45, -.1)); export('bigdoor')
# ---- a tall house with one owner on each floor
SW, SD, SH = 6.4, 3.4, 2.35
def person(name, J, E, R, head, hr=.27, **kw): b = skin(name + '_b', J, E, R, 2); h = ball(name + '_h', hr, head, (1, 1, 1.12), 3); return [b, h]
def seated(lean=0.):
    """someone sitting, looking along +x; hips at the origin"""
    J = [(0, 0, 0), (-.08, 0, .42), (-.12, 0, .82), (-.1, 0, 1.0), (.0, .17, .02), (.55, .19, .08), (.62, .19, -.42), (.8, .19, -.46), (.0, -.17, .02), (.55, -.19, .08), (.62, -.19, -.42), (.8, -.19, -.46), (-.12, .27, .78), (.02, .33, .42), (.38, .3, .36), (-.12, -.27, .78), (.02, -.33, .42), (.38, -.3, .36)]
    E = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6), (6, 7), (0, 8), (8, 9), (9, 10), (10, 11), (2, 12), (12, 13), (13, 14), (2, 15), (15, 16), (16, 17)]; R = [.2, .21, .2, .09, .13, .11, .085, .07, .13, .11, .085, .07, .1, .08, .065, .1, .08, .065]; return J, E, R, (-.05, 0, 1.3)
@m_
def rocker():
    """a rocking chair with its owner, facing +x; it touches the floor at the origin and rocks about y"""
    J, E, R, h = seated(); o = [tuple(np.array(p) + (0, 0, .74)) for p in J]; person('man', o, E, R, np.array(h) + (0, 0, .74)); A = []
    for y in (-.4, .4):
        rk = [(1.5 * math.sin(a), y, 1.5 - 1.5 * math.cos(a)) for a in np.linspace(-.72, .62, 14)]; A += [tube('c', rk, .045, res=2), tube('c', [(-.36, y, .05), (-.4, y, .62), (-.72, y, 1.95)], .045, smooth=False, res=2), tube('c', [(.5, y, .08), (.46, y, 1.02)], .045, smooth=False, res=2), tube('c', [(-.5, y, 1.0), (.62, y, 1.02)], .05, smooth=False, res=2)]
    A += [box('c', (.95, .84, .07), (.02, 0, .56)), tube('c', [(-.72, -.4, 1.95), (-.72, .4, 1.95)], .06, smooth=False, res=2)]; join('chair', A, crease=62); export('rocker')
@m_
def storey():
    T = .1; box('floor', (SW, SD, T), (0, SD / 2, -T / 2)); box('back', (SW, T, SH), (0, SD - T / 2, SH / 2)); [box(n, (T, SD - T, SH), (s * (SW / 2 - T / 2), (SD - T) / 2, SH / 2)) for s, n in ((-1, 'left'), (1, 'right'))]
    for g, n in ((-1, 'front_l'), (1, 'front_r')): f = box(n, (SW / 2 - .01, T, SH), (g * SW / 4, -T / 2, SH / 2), org=(g * .5, .5, 0)); cut(f, box('n', (1.1, 1, 1.1), (g * 2.1, 0, 1.3))); bpy.data.objects[f.name].name = n
    lathe('clock', [(.42, 0), (.42, .08)], 24, (1.9, SD - T, 1.55), (pi / 2, 0, 0)); export('storey')
@m_
def cap(): prism('roof', [(-SW / 2 - .35, 0), (SW / 2 + .35, 0), (0, 1.55)], SD + .5, (0, SD / 2 - .05, 0)); box('chimney', (.55, .55, 1.1), (1.75, SD * .6, 1.15)); export('cap')
# ---- the picture that is painted for them, and the easel
@m_
def easel():
    w, h = 7.2, 5.2; b = box('board', (w, .16, h), (0, .1, 0)); cut(b, box('q', (w - .5, .2, h - .5), (0, -.04, 0))); bpy.data.objects[b.name].name = 'board'; box('shelf', (w * .5, .34, .14), (0, -.05, -h / 2 - .07))
    for x0, y0, x1, y1, n in ((-.5, .34, -2.5, .4, 'leg1'), (.5, .34, 2.5, .4, 'leg2'), (0, .3, 0, 2.6, 'leg3')): tube(n, [(x0, y0, h / 2 + .7), (x1, y1, -h / 2 - 4.5)], .09, smooth=False, res=2)
    export('easel')
@m_
def brush(): lathe('tip', [(.02, 0), (.15, .16), (.19, .42), (.15, .62)], 16, col='g', k=1.1); lathe('metal', [(.16, .62), (.16, .98)], 16); lathe('handle', [(.13, .98), (.19, 1.5), (.13, 2.6), (.08, 3.9), (.1, 4.1), (.02, 4.2)], 16); export('brush')
@m_
def island(): ball('sand', 1., (0, 0, -1.02), (4.6, 2.6, 1.3), 4); export('island')
@m_
def sun(): lathe('sun', [(1.25, -.02), (1.25, .02)], 40, (0, 0, 0), (pi / 2, 0, 0), col='g', k=1.15); export('sun')
@m_
def palm():
    t = tube('trunk', [(0, 0, 0), (.12, 0, .9), (.38, 0, 1.8), (.8, 0, 2.7), (1.35, 0, 3.4)], .13, radii=[1.35, 1.1, .95, .85, .8]); P = np.array((1.35, 0, 3.45))
    for i, (a, u, l) in enumerate(((.15, .55, 1.7), (1.25, .75, 1.5), (2.2, .8, 1.5), (3.05, .5, 1.75), (4.1, .7, 1.5), (5.2, .75, 1.5))):
        d = np.array((math.cos(a), math.sin(a) * .8, 0)); n = 9; V = []; s = np.array((-d[1], d[0], 0))
        for k in range(n + 1): v = k / n; q = P + d * l * v + np.array((0, 0, u * math.sin(v * 2.1) - .75 * v * v * l * .7)); w = .3 * math.sin(math.pi * min(1, v * .93 + .06)) ** .8; V += [q - s * w + (0, 0, -.1 * w), q + (0, 0, .06), q + s * w + (0, 0, -.1 * w)]
        mesh('leaf%d' % i, V, [f for k in range(n) for f in ((3 * k, 3 * k + 1, 3 * k + 4, 3 * k + 3), (3 * k + 1, 3 * k + 2, 3 * k + 5, 3 * k + 4))], col='g', crease=20, lod=.4)
    [ball('nut%d' % i, .15, P + np.array((x, y, -.22)), n=3) for i, (x, y) in enumerate(((.12, -.2), (-.16, -.16)))]; export('palm')
@m_
def deckchair():
    """a deckchair with somebody in it who has stopped working, facing +x"""
    A = []
    for y in (-.42, .42): A += [tube('c', [(-.95, y, 1.35), (.75, y, .02)], .045, smooth=False, res=2), tube('c', [(-.6, y, .02), (.95, y, .85)], .045, smooth=False, res=2)]
    A += [tube('c', [(x, -.42, z), (x, .42, z)], .045, smooth=False, res=2) for x, z in ((-.95, 1.35), (.95, .85))]; join('frame', A, crease=62)
    pr = [(-.93, 1.33), (-.55, .82), (-.12, .5), (.3, .48), (.93, .84)]; mesh('sling', [(x, y, z) for x, z in pr for y in (-.38, .38)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], lod=.5, crease=60)
    J = [(-.05, 0, .72), (-.35, 0, .95), (-.62, 0, 1.22), (-.72, 0, 1.36), (.05, .15, .7), (.55, .17, .98), (1.0, .17, .72), (1.2, .17, .8), (.05, -.15, .7), (.55, -.17, .98), (1.05, -.17, .8), (1.25, -.17, .9), (-.6, .25, 1.2), (-.92, .42, 1.42), (-.92, .12, 1.66), (-.6, -.25, 1.2), (-.92, -.42, 1.42), (-.92, -.12, 1.66)]; E = seated()[1]; person('man', J, E, seated()[2], (-.8, 0, 1.62)); export('deckchair')
@m_
def strand():
    """a rope as a grid: 260 rings of 10 points, laid along any curve while drawing (B.along)"""
    n, m = 260, 10; mesh('strand', [(i / 20, .1 * math.cos(6.2832 * j / m), .1 * math.sin(6.2832 * j / m)) for i in range(n) for j in range(m)], [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)] + [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))], crease=62); export('strand')
@m_
def sign(): plus('sign', .52, .32, .14, (0, 0, 0), col='g'); export('sign')
@m_
def bar(): box('bar', (1.04, .14, .32), col='g'); export('bar')
@m_
def stander():
    """someone standing in a doorway, facing the lens; feet at the origin"""
    J = [(0, 0, .92), (0, 0, 1.3), (0, 0, 1.68), (0, 0, 1.86), (.15, 0, .86), (.17, 0, .46), (.18, 0, .06), (.2, -.16, .03), (-.15, 0, .86), (-.17, 0, .46), (-.18, 0, .06), (-.2, -.16, .03), (.29, 0, 1.64), (.42, 0, 1.28), (.4, -.1, .95), (-.29, 0, 1.64), (-.42, 0, 1.28), (-.4, -.1, .95)]
    person('man', J, seated()[1], [.2, .2, .2, .09, .13, .1, .08, .07, .13, .1, .08, .07, .1, .08, .065, .1, .08, .065], (0, 0, 2.16), .28); export('stander')
def cog(name, r, n, loc, d=.24, **kw):
    P = []
    for i in range(n):
        for a, q in ((-.30, .84), (-.17, 1.), (.17, 1.), (.30, .84)): t = (i + a) * 2 * pi / n; P.append((r * q * math.cos(t), r * q * math.sin(t)))
    g = prism(name, P, d, loc, **kw); cut(g, lathe('h', [(r * .24, -1), (r * .24, 1)], 20, loc, (pi / 2, 0, 0))); bpy.data.objects[g.name].name = name; return bpy.data.objects[name]
def smarts(sim=True):
    """far too much machinery on top of one simple sum. z = 0 is the top of the slab it stands on"""
    A = []; add = lambda o, n: (setattr(o, 'name', n), A.append(o))[1]
    c = box('calc', (1.7, 1.0, 1.5), (-1.45, 0, .75)); k = [box('k', (.26, .1, .2), (-1.45 + x * .42, -.52, .22 + z * .32)) for x in (-1, 0, 1) for z in range(3)] + [box('k', (1.25, .1, .3), (-1.45, -.52, 1.24))]; add(join('calc', [c] + k, lod=.3), 'calc')
    add(box('foot', (1.5, .9, .5), (1.35, 0, .25)), 'foot'); add(cog('cog1', .72, 10, (.95, -.7, 1.02), col='g'), 'cog1'); add(cog('cog2', .5, 7, (2.02, -.7, .92)), 'cog2'); add(box('post', (1.0, .9, 1.0), (1.5, 0, 1.01)), 'post')
    add(box('plank1', (5.0, 1.1, .16), (0, 0, 1.6)), 'plank1')
    b = lathe('boiler', [(.1, 0), (.62, 0), (.7, .12), (.7, 1.15), (.45, 1.42), (.2, 1.5), (.2, 1.72)], 28, (1.4, 0, 1.68)); g = lathe('g', [(.27, 0), (.27, .1)], 20, (1.4, -.66, 2.35), (pi / 2, 0, 0)); add(join('boiler', [b, g]), 'boiler')
    add(join('pipes', [tube('p', [(x, 0, 1.7), (x, 0, 2.5 + h), (x + .12, 0, 2.95 + h), (x + .5, 0, 3.0 + h), (.52, 0, 3.0 + h)], .11, smooth=False, res=3) for x, h in ((-2.0, .0), (-1.5, -.32), (-1.0, -.64))] + [box('pb', (1.5, .6, .3), (-1.5, 0, 1.83))]), 'pipes')
    add(box('plank2', (4.4, 1.1, .16), (.1, 0, 3.28)), 'plank2')
    n = box('n', (2.1, .16, 1.6), (-.85, 0, 4.2)); z = [(-1.7, 3.7), (-1.4, 4.1), (-1.15, 3.85), (-.8, 4.45), (-.5, 4.15), (-.05, 4.8)]; add(join('chart', [n, tube('l', [(x, -.12, y) for x, y in z], .045, smooth=False, res=2)], crease=50), 'chart')
    add(box('foot2', (1.3, .8, .28), (1.35, 0, 3.51)), 'foot2'); add(cog('cog3', .82, 11, (1.3, -.1, 4.5)), 'cog3')
    add(box('plank3', (3.4, 1.0, .15), (.1, 0, 5.16)), 'plank3'); add(lathe('funnel', [(.12, 0), (.12, .4), (.68, 1.0), (.68, 1.12)], 24, (-.75, 0, 5.24), col='g'), 'funnel')
    add(tube('spring', [(.75 + .3 * math.cos(a), .3 * math.sin(a), 5.3 + a * .035) for a in np.linspace(0, 2 * pi * 4, 60)], .05, res=2), 'spring'); add(ball('bulb', .34, (.75, 0, 6.5), n=3), 'bulb')
    A = [centre(o) for o in A]
    if sim:
        physics(-23); solid(box('slab', (5.4, 1.4, .6), (0, 0, -.301)), True, 'BOX', hide=True); [solid(o, mass=.4 if o.name in ('spring', 'bulb') else 1.) for o in A]
        for o in A: o.rigid_body.collision_collections = [o.name != 'cog2', o.name == 'cog2'] + [False] * 18
        p = solid(box('push', (.3, .8, .8), (.0, 0, .62)), True, 'BOX', hide=True); key(p, 'location', (0, (.05, 0, .62)), (.10, (.4, 0, .62)), (.34, (3.4, 0, .5)), (.6, (9, 0, .4)))      # one foot is knocked out from under it
        q = solid(box('push2', (.3, .8, .7), (0, 0, -9), ), True, 'BOX', hide=True); key(q, 'location', (0, (.3, 0, -9)), (.74, (.3, 0, -9)), (.76, (.3, 0, .7)), (1.25, (-7, 0, .5)))                # and what is left is swept off the other side
    return A
@m_
def slab(): box('slab', (5.6, 1.5, 1.05), (0, 0, -.525)); export('slab')
@m_
def billboard():
    """stands on the ridge of the clinic"""
    box('board', (4.7, .14, 1.55), (0, .5, H_ + G_ + 1.35)); join('struts', [tube('s', [(x, .5, H_ + G_ - .9), (x, .5, H_ + G_ + .6)], .05, smooth=False, res=2) for x in (-1.3, 1.3)] + [tube('s', [(x, 2.4, H_ + G_ - .7), (x, .58, H_ + G_ + 1.6)], .05, smooth=False, res=2) for x in (-1.3, 1.3)]); export('billboard')
@m_
def machine(): A = smarts(); export('machine', A, seconds=2.6)
if __name__ == '__main__':
    for n in sys.argv[1:] or MODELS: new(); MODELS[n]()
