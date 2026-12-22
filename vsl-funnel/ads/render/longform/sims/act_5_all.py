"""Bakes for act 5: thrown paper, small-talk shelf, gathered pages, toppling tower, shop sign on two strings, dead tennis ball.  $BPY sims/act_5_all.py [name ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bake import *
R = math.radians; WANT = sys.argv[1:]
def body():
    """his real outline in this act: big head, sloping shoulders"""
    return [ball((.4, .3, 2.2), 2.2, passive=True), ball((.3, .3, .3), 1.8, passive=True), box((3.9, .3, -2.75), (3.6, 1.8, 1.2), rot=(0, R(27), 0), passive=True, bounce=.6), box((-3.7, .3, -2.75), (3.6, 1.8, 1.2), rot=(0, R(-27), 0), passive=True, bounce=.6)]
def linear(o):
    a = o.animation_data.action
    try: cs = a.fcurves
    except AttributeError: cs = [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
    for c in cs:
        if 'kinematic' not in c.data_path:
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
def throw(o, p, v, n=4, spin=(0, 0, 0), wait=False):
    """o is carried at speed v for n frames, then let go at p"""
    for f in range(n + 3): d = (max(f, n - 2) - n + 2 if wait else f - n) / FPS; o.location = [a + b * d for a, b in zip(p, v)]; o.rotation_euler = [s * d for s in spin]; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    r = o.rigid_body; r.kinematic = True; r.keyframe_insert('kinematic', frame=0); r.kinematic = False; r.keyframe_insert('kinematic', frame=n); linear(o)
def paper():
    new(scale=1.6); random.seed(1); box((3.9, 1.2, -2.75), (3.8, 5, 1.2), rot=(0, R(24), 0), passive=True, bounce=1.); box((0, 3, -7.2), (60, 14, 1), passive=True)
    b = ball((-6, 1.4, 1.8), .62, mass=.3, bounce=.8, friction=.3); throw(b, (-6, 1.4, 1.8), (6.6, 0, 9.0), spin=(3, 7, 2)); bake('a5_paper', [b], 3.2)
def talk():
    new(scale=1.8); random.seed(4); T = 6.55; bpy.context.scene.rigidbody_world.substeps_per_frame = 40
    sh = box((-6, 1, -.35), (6.2, 1.8, .26), passive=True, friction=.7); sh.rigid_body.kinematic = True
    # tips about its left end
    for f, a in ((0, 0), (round(T * FPS), 0), (round((T + .3) * FPS), 82)): r = R(a); sh.location = (-9.1 + 3.1 * math.cos(r), 1, -.35 - 3.1 * math.sin(r)); sh.rotation_euler = (0, r, 0); sh.keyframe_insert('location', frame=f); sh.keyframe_insert('rotation_euler', frame=f)
    B = [box((-6 + dx, 1, z), (w, 2., 1.35), rot=(0, a, 0), start=s, bounce=.05, friction=.9) for dx, w, a, s, z in ((-.3, 3.2, .05, .15, 7.2), (.12, 4.4, -.045, 1.2, 9.), (-.08, 5.4, .04, 2.2, 10.8))]
    bake('a5_talk', [sh] + B, 8.6)
def gather():
    new(scale=.36); random.seed(7); C = (-6, 1.2, 1.5)
    P = [box((C[0] + random.uniform(-.06, .06), C[1] + i * .16, C[2] + random.uniform(-.05, .05)), (2.3, .07, 3.), rot=(0, random.uniform(-.05, .05), 0), mass=.3, friction=.2, bounce=.3) for i in range(13)]
    bpy.ops.object.effector_add(type='TURBULENCE', location=(0, 2, 0)); bpy.context.object.field.strength = 9; bpy.context.object.field.size = 4
    for i, p in enumerate(P): p.rigid_body.collision_collections = [j == i + 1 for j in range(20)]
    for p in P: p.rigid_body.angular_damping = .3; p.rigid_body.linear_damping = .12
    for i, p in enumerate(P): d = i / 12; a = random.uniform(-.6, .9); throw(p, tuple(p.location), (random.uniform(3, 7.5) * (1 if i % 4 else -.3), .4 + d * 1.6, 2.4 + 2.6 * random.random()), n=3 + (12 - i) * 2, spin=(random.uniform(-2, 2), random.uniform(-2, 2), random.uniform(-2.5, 2.5)), wait=True)
    bake('a5_gather', P, 2.9, reverse=True)
def tower():
    new(scale=1.25); random.seed(2); floor(-4.2)
    B = [box((-5.6 + (.0, .12, -.1, .08, -.06, .1)[i], 1.8, -4.2 + .72 + i * 1.43), (2.9 - i * .14, 1.7, 1.42), friction=.75, bounce=.1, start=.02) for i in range(6)]
    k = box((-10.2, 1.8, -.2), (1, 1.2, 3.4), passive=True, friction=.2); k.rigid_body.kinematic = True            # an unseen shove from the left
    for f, x in ((0, -9.2), (14, -7.55), (30, -5.6), (44, -4.7), (60, -9)): k.location.x = x; k.keyframe_insert('location', frame=f)
    bake('a5_tower', B, 4.6)
def sign():
    new(scale=1.4); T1, T2 = 5.45, 6.35; bar = box((6.2, 1, 5.6), (6, .3, .3), passive=True); W = (4.6, .3, 2.1); a = R(24); L = 1.9
    o = Vector((6.2, 1, 5.4)); c, s = math.cos(a), math.sin(a); s0 = box((6.4, 1, 5.4 - L - 1.05), W, mass=1.); s0.rigid_body.linear_damping = .3; s0.rigid_body.angular_damping = .35
    s0.location.x -= 1.15; s0.location.z = 5.4 - 1.05 - math.sqrt(L * L - 1.15 ** 2); s0.rotation_euler = (0, R(1.5), 0)
    # two strings: stiff massless rods as thin bodies
    H = []
    for sx, off in ((-1.9, T1), (1.9, T2)):
        top = Vector((6.4 + sx, 1, 5.4)); bpy.context.view_layer.update(); bot = s0.matrix_world @ Vector((sx, 0, 1.05)); d = bot - top; r = box((top + bot) / 2, (.1, .1, d.length), rot=(0, math.atan2(d.x, d.z), 0), mass=.25); r.rigid_body.collision_collections = [False, True] + [False] * 18
        for (p, q, w) in ((bar, r, top), (r, s0, bot)):
            h = hinge(p, q, w); h.rigid_body_constraint.disable_collisions = True
            if q is s0: k = h.rigid_body_constraint; k.enabled = True; k.keyframe_insert('enabled', frame=0); k.enabled = False; k.keyframe_insert('enabled', frame=round(off * FPS))
        H.append(r)
    bake('a5_sign', [s0] + H, 7.6)
def drop():
    new(scale=1.5); box((0, 1, -1.3), (40, 6, 1), passive=True, bounce=1., friction=.5); b = ball((-3.4, 1, 3.), .55, bounce=1., friction=.4, mass=.5); b.rigid_body.angular_damping = .35; b.rigid_body.linear_damping = .1
    throw(b, (-3.2, 1, 3.1), (-1.5, 0, .6), spin=(0, -2, 0)); bake('a5_drop', [b], 4.5)
for f in (paper, talk, gather, tower, sign, drop):
    if not WANT or f.__name__ in WANT: f()
