import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bake import *
def seg_box(x0, z0, x1, z1, th=.5, y=.6, d=5., **k):
    """a slab whose TOP edge runs from (x0,z0) to (x1,z1)"""
    a = math.atan2(z1 - z0, x1 - x0); L = math.hypot(x1 - x0, z1 - z0); n = (-math.sin(a), math.cos(a)); return box(((x0 + x1) / 2 - n[0] * th / 2, y, (z0 + z1) / 2 - n[1] * th / 2), (L, d, th), rot=(0, -a, 0), passive=True, **k)
def josh(fr=.8, y=.6, d=5.):
    """his real outline in this act: head (centre x 1.3) and sloping shoulders"""
    P = [(-8.6, -5.6), (-7.2, -3.9), (-5.7, -3.), (-2.1, -1.8), (-.9, -1.6)]; Q = [(3.6, -1.6), (4.6, -1.9), (6., -2.7), (7.8, -3.9), (9., -5.6)]
    r = [seg_box(*a, *b, friction=fr, y=y, d=d) for S in (P, Q) for a, b in zip(S, S[1:])]; r.append(box((1.35, y, 1.2), (5.4, d, 7.2), passive=True, friction=.3)); return r
def lane(y0, y1):
    """two unseen walls that keep things between depth y0 and y1"""
    return [box((0, y0 - .5, 0), (60, 1, 60), passive=True, friction=.02, bounce=0), box((0, y1 + .5, 0), (60, 1, 60), passive=True, friction=.02, bounce=0)]
def launch(o, p, v, t, w=(0, 0, 0), pre=3):
    """thrown at second t from p with speed v (units/s) and spin w (rad/s)"""
    r = o.rigid_body; f = round(t * FPS); r.kinematic = True; r.keyframe_insert('kinematic', frame=0); r.kinematic = False; r.keyframe_insert('kinematic', frame=f + 1); e0 = tuple(o.rotation_euler)
    for g in (f - pre, f, f + 1): o.location = [a + b * (g - f) / FPS for a, b in zip(p, v)]; o.keyframe_insert('location', frame=g); o.rotation_euler = [a + b * (g - f) / FPS for a, b in zip(e0, w)]; o.keyframe_insert('rotation_euler', frame=g)
    for c in curves(o):
        if c.data_path != 'rigid_body.kinematic':
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
def curves(o):
    a = o.animation_data.action
    if hasattr(a, 'fcurves') and len(a.fcurves): return list(a.fcurves)
    return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
def vanish(o, t):
    """a passive helper drops out of the way at second t"""
    o.rigid_body.kinematic = True; f = round(t * FPS); z = o.location.copy(); o.keyframe_insert('location', frame=f); o.location = (z[0], z[1], z[2] - 40); o.keyframe_insert('location', frame=f + 1)
