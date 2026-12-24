"""What the reel `fund_asset` is built from (lab/xray.md):  $BPY xray_models.py [name ...]  -> $LF/sims/bi_xr_NAME.npz
lamp: it shines along -z, the middle of its rim is the origin. house: x from the outer wall, z = 0 is the lowest room's floor, y = 0 the cut, rooms behind it. The floors are hollow: the stream runs in them."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../lab')
from blend_ink_make import *
MODELS = {}
def m_(f): MODELS[f.__name__] = f; return f
def bell(out_, t=.05):
    """a shade with an inside: outline [(radius, height)] from the rim up"""
    i = [(max(.02, r - t), z + .02) for r, z in out_][::-1]; return [(.012, i[0][1])] + i + out_ + [(.012, out_[-1][1])]
@m_
def lamp():
    lathe('shade', bell([(1.12, 0), (1.09, .16), (.99, .42), (.80, .68), (.56, .88), (.36, 1.0)]), 88, crease=84); lathe('cap', [(.30, 1.0), (.36, 1.04), (.36, 1.34), (.27, 1.46), (.12, 1.50)], 28, crease=40); ball('bulb', .34, (0, 0, .20), n=4); export('xr_lamp')
@m_
def lamp2():
    """an investor's: a wide flat dish on a cord"""
    lathe('shade', bell([(1.30, 0), (1.18, .20), (.82, .40), (.40, .52), (.26, .56)]), 40, crease=84); lathe('cap', [(.22, .56), (.24, .60), (.24, .92), (.10, 1.0)], 24, crease=40); ball('bulb', .32, (0, 0, .10), n=3); export('xr_lamp2')
@m_
def lamp3():
    """a straight can, a stage lamp"""
    lathe('shade', bell([(.74, 0), (.74, .16), (.70, .20), (.70, 1.05), (.60, 1.18), (.34, 1.24)]), 36, crease=84); lathe('cap', [(.22, 1.24), (.22, 1.44), (.10, 1.48)], 24, crease=40); ball('bulb', .30, (0, 0, .16), n=3); export('xr_lamp3')
@m_
def lamp4():
    """a plain cone"""
    lathe('shade', bell([(1.02, 0), (.24, 1.02)]), 40, crease=84); lathe('cap', [(.20, 1.02), (.22, 1.06), (.22, 1.36), (.10, 1.42)], 24, crease=40); ball('bulb', .32, (0, 0, .16), n=3); export('xr_lamp4')
@m_
def rod(): lathe('rod', [(.075, 0), (.075, 1.)], 14, crease=60); export('xr_rod')
@m_
def joint(): lathe('joint', [(.19, -.12), (.19, .12)], 20, rot=(math.pi / 2, 0, 0), crease=60); lathe('pin', [(.06, -.14), (.06, .14)], 12, rot=(math.pi / 2, 0, 0), crease=60); export('xr_joint')
@m_
def clamp(): box('jaw', (.95, .5, .16), (0, 0, .08)); box('leg', (.16, .5, .9), (.42, 0, -.37)); box('foot', (.42, .3, .14), (.24, 0, -.78)); lathe('post', [(.15, .16), (.15, .62)], 16, crease=60); export('xr_clamp')
D_, FLOORS, FL, RF, BA = .10, (0., 1.3, 2.65, 4.1), .34, 5.6, -2.1            # depth of the rooms, tops of the hollow floors, their thickness, the roof, the cellar's floor
@m_
def house():
    """the clinic cut open where its real blocks begin: outer wall x 0 to .36, four rooms, a cellar. A flat section, as an architect draws it"""
    s = lambda n, x0, x1, z0, z1, y1=D_, y0=0., **k: box(n, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), **k)
    s('outer', 0, .36, BA - .3, 7.6)
    for i, z in enumerate(FLOORS + (RF + FL,)): s(f'floor{i}', .38, 7., z - FL, z)
    s('base', .38, 7., BA - .3, BA); export('xr_house')                      # (rooms with real depth were built first: seen from down here their back edges cross the people and the labels)
if __name__ == '__main__':
    for n in sys.argv[1:] or MODELS: new(); MODELS[n]()
