"""Everything built for the reel `feedback`:  $BPY paper_flood_make.py [name ...]   -> $LF/sims/bi_pf_NAME.npz"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../lab')
from blend_ink_make import *
MODELS = {}
def m_(f): MODELS[f.__name__] = f; return f
pi = math.pi; ring = lambda r, z, a, b, n=16, y0=0.: [(r * math.cos(x), y0 + r * math.sin(x), z) for x in np.linspace(math.radians(a), math.radians(b), n)]
@m_
def machine():
    """the coffee machine everybody asks for: an old Italian tower, as big as a room. Face = two pressure gauges and a slot that eats money. Floor at z = 0, front at -y. The neck is long: his real head stands in front of it"""
    U = 2.3; lathe('base', [(3.0, 0), (3.15, .2), (2.9, .7), (2.2, .95), (1.75, 1.1), (1.62, 2.9)], 40); lathe('tray', [(1.7, 2.85), (3.45, 2.95), (3.6, 3.05), (3.6, 3.3), (3.45, 3.4), (1.6, 3.42)], 44)
    lathe('neck', [(1.5, 3.4), (1.38, 5.0 + U)], 32); lathe('collar', [(1.5, 4.95 + U), (2.45, 5.1 + U), (2.6, 5.25 + U), (2.6, 5.75 + U), (2.45, 5.9 + U), (2.1, 6.0 + U)], 44)
    lathe('boiler', [(r, z + U) for r, z in ((2.2, 5.98), (2.52, 6.12), (2.6, 6.3), (2.6, 6.42), (2.5, 6.5), (2.5, 9.92), (2.6, 10.0), (2.6, 10.12), (2.45, 10.25), (2.2, 10.35))], 48)
    lathe('dome', [(r, z + U) for r, z in ((2.3, 10.33), (2.42, 10.5), (2.36, 10.95), (2.1, 11.5), (1.65, 12.0), (1.05, 12.35), (.62, 12.5), (.5, 12.62))], 40); lathe('finial', [(r, z + U) for r, z in ((.5, 12.6), (.72, 12.72), (.72, 12.86), (.34, 13.0), (.26, 13.35), (.46, 13.5), (.5, 13.72), (.3, 13.98), (.05, 14.1))], 26)
    for s, n in ((-1, 'l'), (1, 'r')):                                      # eyes: gauges. needles turn about their own middle
        x, y, z = s * 1.12, -2.36, 8.95 + U; lathe('eye_' + n, [(.80, 0), (.94, .06), (.98, .26), (.90, .36), (.80, .36), (.78, .30)], 36, (x, y, z), (pi / 2, 0, 0), k=1.05); wire('tick_' + n, [[(x + r0 * math.cos(a), y - .32, z + r0 * math.sin(a)), (x + r1 * math.cos(a), y - .32, z + r1 * math.sin(a))] for a in np.linspace(math.radians(215), math.radians(-35), 9) for r0, r1 in ((.54, .69),)], k=.7, lod=.5)
        prism('needle_' + n, [(-.10, -.085), (.56, -.03), (.60, 0), (.56, .03), (-.10, .085)], .05, (x, y - .36, z), col='r', k=1.1); lathe('hub_' + n, [(.12, 0), (.12, .06), (.06, .09)], 14, (x, y - .38, z), (pi / 2, 0, 0))
    # mouth: two lips on the curved wall, teeth on both
    a0, a1 = 236, 304
    band = lambda name, z0, z1, r0, r1, **k: mesh(name, [p for x in np.linspace(math.radians(a0), math.radians(a1), 15) for p in ((r0 * math.cos(x), r0 * math.sin(x), z0 + U), (r1 * math.cos(x), r1 * math.sin(x), z0 + U), (r1 * math.cos(x), r1 * math.sin(x), z1 + U), (r0 * math.cos(x), r0 * math.sin(x), z1 + U))], [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(14) for j in range(4)] + [(0, 1, 2, 3), (59, 58, 57, 56)], **k)
    band('hole', 6.84, 7.88, 2.515, 2.53, lod=9); band('lip_up', 7.80, 8.04, 2.5, 2.86); band('lip_dn', 6.62, 6.88, 2.5, 2.92)
    for nm, zt, zb in (('teeth_up', 7.80, 7.52), ('teeth_dn', 6.88, 7.14)):
        T = []
        for a in np.linspace(a0 + 5, a1 - 5, 8)[:-1]:
            b = a + 6.6; T.append(sheet('t', [(2.80 * math.cos(math.radians(q)), 2.80 * math.sin(math.radians(q)), z + U) for q, z in ((a, zt), (b, zt), (b, zb), (a, zb))]))
        join(nm, T, k=.8)
    # two groups with their handles, left and right of his head, a spout under each
    for i, a in enumerate((206, 334)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); r = 2.75; lathe(f'head{i}', [(.52, 0), (.60, .1), (.60, .46), (.46, .60)], 22, (r * c, r * s, 4.35 + U)); tube(f'handle{i}', [((r + .5) * c, (r + .5) * s, 4.56 + U), ((r + 1.0) * c, (r + 1.0) * s, 4.52 + U), ((r + 1.9) * c, (r + 1.9) * s, 4.36 + U)], .16, smooth=False, radii=[.55, 1., 1.25]); tube(f'spout{i}', [(r * c, r * s, 4.35 + U), (r * c, r * s, 4.05 + U), (r * c * 1.05, r * s * 1.05, 3.88 + U)], .12, smooth=False)
    # pipes like ears
    for s, n in ((-1, 'l'), (1, 'r')):
        tube('pipe_' + n, [(s * 2.2, 0, 11.1 + U), (s * 2.9, 0, 11.25 + U), (s * 3.35, 0, 10.7 + U), (s * 3.35, 0, 9.0 + U), (s * 3.35, 0, 7.2 + U), (s * 3.2, 0, 6.6 + U), (s * 2.5, 0, 6.35 + U)], .16); lathe('valve_' + n, [(.42, -.06), (.48, 0), (.42, .06), (.30, .06), (.30, -.06)], 20, (s * 3.35, -.36, 8.8 + U), (pi / 2, 0, 0), lod=.6); wire('spoke_' + n, [[(s * 3.35 + .32 * math.cos(q), -.38, 8.8 + U + .32 * math.sin(q)), (s * 3.35 - .32 * math.cos(q), -.38, 8.8 + U - .32 * math.sin(q))] for q in (0, 1.05, 2.09)], k=.6, lod=1.)
    export('pf_machine')
@m_
def cup():
    """one tiny cup, dry"""
    lathe('cup', [(.20, 0), (.30, .05), (.42, .30), (.46, .55), (.42, .55), (.36, .28)], 24); tube('ear', [(.42, 0, .46), (.66, 0, .44), (.64, 0, .20), (.36, 0, .16)], .045); lathe('saucer', [(.25, -.02), (.62, .03), (.66, .07), (.3, .05)], 24, (0, 0, -.05)); export('pf_cup')
E_ = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6), (6, 7), (0, 8), (8, 9), (9, 10), (10, 11), (2, 12), (12, 13), (13, 14), (2, 15), (15, 16), (16, 17)]
@m_
def treat():
    """the thing that pays everybody: somebody on a treatment table, somebody who treats them. x along the table, front at -y, floor at z = 0"""
    box('top', (2.55, .74, .13), (.30, 0, .95)); box('pad', (.52, .60, .12), (-1.28, 0, .955)); box('foot', (2.1, .62, .10), (.05, 0, .16)); wire('struts', [[(-.70, -.24, .22), (.60, -.24, .88)], [(.70, -.24, .22), (-.60, -.24, .88)]], k=1.2); join('wheels', [lathe('w', [(.09, -.04), (.09, .04)], 14, (x, -.24, .07), (pi / 2, 0, 0)) for x in (-.85, .95)], lod=.6)
    J = [(.30, 0, 1.14), (-.05, 0, 1.20), (-.52, 0, 1.18), (-.80, 0, 1.16), (.42, .13, 1.12), (.92, .14, 1.12), (1.38, .14, 1.10), (1.52, .14, 1.04), (.42, -.13, 1.12), (.92, -.14, 1.12), (1.38, -.14, 1.10), (1.52, -.14, 1.04), (-.55, .25, 1.12), (-.42, .40, .96), (-.24, .40, .84), (-.55, -.25, 1.12), (-.42, -.40, .96), (-.24, -.40, .84)]
    skin('patient', J, E_, [.17, .19, .18, .09, .12, .10, .08, .065, .12, .10, .08, .065, .09, .075, .06, .09, .075, .06], 2); ball('patient_h', .215, (-1.10, 0, 1.18), (1.08, 1, 1), 3)
    x = -.02; B_ = [(x, .74, .98), (x, .70, 1.36), (x, .56, 1.74), (x, .50, 1.92), (x + .15, .76, .92), (x + .17, .76, .48), (x + .18, .78, .06), (x + .19, .62, .03), (x - .15, .76, .92), (x - .17, .76, .48), (x - .18, .78, .06), (x - .19, .62, .03), (x + .28, .54, 1.70), (x + .46, .34, 1.50), (x + .20, .04, 1.36), (x - .28, .54, 1.70), (x - .46, .34, 1.50), (x - .20, .04, 1.36)]
    skin('staff', B_, E_, [.19, .19, .19, .085, .13, .1, .08, .07, .13, .1, .08, .07, .095, .078, .068, .095, .078, .068], 2); ball('staff_h', .255, (x, .40, 2.22), (1, 1, 1.12), 3); export('pf_treat')
if __name__ == '__main__':
    for n in sys.argv[1:] or MODELS: new(); MODELS[n]()
