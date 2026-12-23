"""Everything built for the reel `feedback`:  $BPY paper_flood_make.py [name ...]   -> $LF/sims/bi_pf_NAME.npz"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../lab')
from blend_ink_make import *
MODELS = {}
def m_(f): MODELS[f.__name__] = f; return f
pi = math.pi; ring = lambda r, z, a, b, n=16, y0=0.: [(r * math.cos(x), y0 + r * math.sin(x), z) for x in np.linspace(math.radians(a), math.radians(b), n)]
@m_
def machine():
    """the coffee machine everybody asks for: an old Italian tower, as big as a room. Face = two pressure gauges and a slot that eats money. Floor at z = 0, front at -y"""
    lathe('base', [(3.0, 0), (3.15, .2), (2.9, .7), (2.2, .95), (1.75, 1.1), (1.62, 2.9)], 40); lathe('tray', [(1.7, 2.85), (3.05, 2.95), (3.2, 3.05), (3.2, 3.3), (3.05, 3.4), (1.6, 3.42)], 44); join('grille', [tube('g', [(x, -math.sqrt(max(.01, 2.9 ** 2 - x * x)), 3.45), (x, -1.62 if abs(x) < .1 else -math.sqrt(max(.01, 1.7 ** 2 - x * x)) if abs(x) < 1.7 else -.1, 3.45)], .018, smooth=False) for x in np.arange(-2.4, 2.5, .6)], lod=2)
    lathe('neck', [(1.5, 3.4), (1.42, 5.0)], 32); lathe('collar', [(1.5, 4.95), (2.3, 5.1), (2.42, 5.25), (2.42, 5.75), (2.3, 5.9), (2.1, 6.0)], 44)
    lathe('boiler', [(2.2, 5.98), (2.52, 6.12), (2.6, 6.3), (2.6, 6.42), (2.5, 6.5), (2.5, 9.92), (2.6, 10.0), (2.6, 10.12), (2.45, 10.25), (2.2, 10.35)], 48)
    lathe('dome', [(2.3, 10.33), (2.42, 10.5), (2.36, 10.95), (2.1, 11.5), (1.65, 12.0), (1.05, 12.35), (.62, 12.5), (.5, 12.62)], 40); lathe('finial', [(.5, 12.6), (.72, 12.72), (.72, 12.86), (.34, 13.0), (.26, 13.35), (.46, 13.5), (.5, 13.72), (.3, 13.98), (.05, 14.1)], 26)
    for s, n in ((-1, 'l'), (1, 'r')):                                      # eyes: gauges. needles turn about their own middle
        x, y, z = s * 1.12, -2.36, 8.95; lathe('eye_' + n, [(.80, 0), (.94, .06), (.98, .26), (.90, .36), (.80, .36), (.78, .30)], 36, (x, y, z), (pi / 2, 0, 0), k=1.05); wire('tick_' + n, [[(x + r0 * math.cos(a), y - .32, z + r0 * math.sin(a)), (x + r1 * math.cos(a), y - .32, z + r1 * math.sin(a))] for a in np.linspace(math.radians(215), math.radians(-35), 9) for r0, r1 in ((.54, .69),)], k=.7, lod=.5)
        prism('needle_' + n, [(-.10, -.085), (.56, -.03), (.60, 0), (.56, .03), (-.10, .085)], .05, (x, y - .36, z), col='r', k=1.1); lathe('hub_' + n, [(.12, 0), (.12, .06), (.06, .09)], 14, (x, y - .38, z), (pi / 2, 0, 0))
    # mouth: two lips on the curved wall, teeth on the lower one
    a0, a1 = 236, 304; up = ring(2.62, 7.86, a0, a1, 14); lo = ring(2.62, 6.86, a0, a1, 14)
    band = lambda name, z0, z1, r0, r1, **k: mesh(name, [p for x in np.linspace(math.radians(a0), math.radians(a1), 15) for p in ((r0 * math.cos(x), r0 * math.sin(x), z0), (r1 * math.cos(x), r1 * math.sin(x), z0), (r1 * math.cos(x), r1 * math.sin(x), z1), (r0 * math.cos(x), r0 * math.sin(x), z1))], [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(14) for j in range(4)] + [(0, 1, 2, 3), (59, 58, 57, 56)], **k)
    band('hole', 6.84, 7.88, 2.515, 2.53, lod=9); band('lip_up', 7.80, 8.04, 2.5, 2.86); band('lip_dn', 6.62, 6.88, 2.5, 2.92)
    for nm, zt, zb in (('teeth_up', 7.80, 7.52), ('teeth_dn', 6.88, 7.14)):
        T = []
        for a in np.linspace(a0 + 5, a1 - 5, 8)[:-1]:
            b = a + 6.6; T.append(sheet('t', [(2.80 * math.cos(math.radians(q)), 2.80 * math.sin(math.radians(q)), z) for q, z in ((a, zt), (b, zt), (b, zb), (a, zb))]))
        join(nm, T, k=.8)
    # three groups with their handles, a spout under each
    for i, a in enumerate((205, 270, 335)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); r = 2.15; lathe(f'head{i}', [(.52, 0), (.58, .1), (.58, .42), (.46, .55)], 22, (r * c, r * s, 4.45)); tube(f'handle{i}', [((r + .5) * c, (r + .5) * s, 4.62), ((r + 1.0) * c, (r + 1.0) * s, 4.58), ((r + 2.1) * c, (r + 2.1) * s, 4.40)], .15, smooth=False, radii=[.55, 1., 1.25]); tube(f'spout{i}', [(r * c, r * s, 4.45), (r * c, r * s, 4.15), (r * c * 1.06, r * s * 1.06, 4.0)], .11, smooth=False)
    # pipes like ears, steam wands like arms
    for s, n in ((-1, 'l'), (1, 'r')):
        tube('pipe_' + n, [(s * 2.2, 0, 11.1), (s * 2.9, 0, 11.25), (s * 3.35, 0, 10.7), (s * 3.35, 0, 9.0), (s * 3.35, 0, 7.2), (s * 3.2, 0, 6.6), (s * 2.5, 0, 6.35)], .16); lathe('valve_' + n, [(.42, -.06), (.48, 0), (.42, .06), (.30, .06), (.30, -.06)], 20, (s * 3.35, -.36, 8.8), (pi / 2, 0, 0), lod=.6); wire('spoke_' + n, [[(s * 3.35 + .32 * math.cos(q), -.38, 8.8 + .32 * math.sin(q)), (s * 3.35 - .32 * math.cos(q), -.38, 8.8 - .32 * math.sin(q))] for q in (0, 1.05, 2.09)], k=.6, lod=1.)
        tube('wand_' + n, [(s * 2.35, -.5, 5.5), (s * 3.3, -.8, 5.75), (s * 3.75, -1.0, 5.3), (s * 3.7, -1.1, 4.2), (s * 3.55, -1.15, 3.75)], .10)
    export('pf_machine')
@m_
def cup():
    """one tiny cup, dry"""
    lathe('cup', [(.20, 0), (.30, .05), (.42, .30), (.46, .55), (.42, .55), (.36, .28)], 24); tube('ear', [(.42, 0, .46), (.66, 0, .44), (.64, 0, .20), (.36, 0, .16)], .045); lathe('saucer', [(.25, -.02), (.62, .03), (.66, .07), (.3, .05)], 24, (0, 0, -.05)); export('pf_cup')
if __name__ == '__main__':
    for n in sys.argv[1:] or MODELS: new(); MODELS[n]()
