"""Bakes for act 3.  $BPY sims/act_3_bakes.py NAME [NAME ...]     (names = the functions below)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bake import *
def key(o, f, loc=None, rot=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
def linear(o):
    a = o.animation_data.action; cs = a.fcurves if hasattr(a, 'fcurves') else [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
    for c in cs:
        for k in c.keyframe_points: k.interpolation = 'CONSTANT' if 'kinematic' in c.data_path else 'LINEAR'
def throw(o, t, vel, spin=(0, 0, 0)):
    """held still until second t, then let go with a velocity (units/s) and spin (rad/s)"""
    r = o.rigid_body; f = max(1, round(t * FPS)); p, e = Vector(o.location), Vector(o.rotation_euler); n = 3
    key(o, 0, p, e); key(o, f, p, e); key(o, f + n, p + Vector(vel) * n / FPS, Euler(e + Vector(spin) * n / FPS))
    r.kinematic = True; r.keyframe_insert('kinematic', frame=0); r.kinematic = False; r.keyframe_insert('kinematic', frame=f + n); linear(o)

def ten():
    """ten phones land standing in a long diagonal row; at 9.1 s the first is pushed and they go over like dominoes"""
    new(scale=1.9); floor(-2.2); random.seed(2); a, b = Vector((-14.2, 13, 0)), Vector((-5.3, 4, 0)); B = []
    for i in range(10): p = a.lerp(b, i / 9); B.append(box((p.x, p.y, 7.5), (1.15, .3, 2.05), rot=(0, 0, math.radians(45)), start=.1 + .13 * i, bounce=.1, friction=.9, mass=1))
    d = (b - a).normalized(); k = box(a - d * 3 + Vector((0, 0, -1.4)), (1, .2, .3), rot=(0, 0, math.radians(45)), passive=True); k.rigid_body.kinematic = True; z = Vector((0, 0, -.6))
    key(k, 0, a - d * 3 + z); key(k, round(8.8 * FPS), a - d * 3 + z); key(k, round(9.25 * FPS), a + d * .7 + z); key(k, round(9.6 * FPS), a - d * 3 + z); linear(k)
    bake('a3_ten', B, 11.6)

def storm():
    """a thousand phones come down the slope at the far end of the room, break round him and run on toward the lens"""
    new(scale=1.7); bpy.context.scene.rigidbody_world.substeps_per_frame = 6; bpy.context.scene.rigidbody_world.solver_iterations = 10; random.seed(5); floor(-2.8, -14, 6); him()
    y0, z0, y1, z1 = 4., -2.8, 30., 9.; L = math.hypot(y1 - y0, z1 - z0); a = math.atan2(z1 - z0, y1 - y0); box((0, (y0 + y1) / 2 + .5 * math.sin(a), (z0 + z1) / 2 - .5 * math.cos(a)), (70, L, 1), rot=(a, 0, 0), passive=True, friction=.12); B = []
    for i in range(1000):
        y = random.uniform(15, 34); x = random.uniform(-1, 1) * (8 + y * .62); z = z0 + (y - y0) * math.tan(a) + random.uniform(1, 5.5); o = box((x, y, z), (.8, .16, 1.42), rot=[random.uniform(-3, 3) for _ in range(3)], friction=.25, bounce=.3); throw(o, 0, (0, -13, -3.5), [random.uniform(-4, 4) for _ in range(3)]); B.append(o)
    bake('a3_storm', B, 4.6)

def pan():
    """sixteen phones pour into a flat pan"""
    new(scale=1.6); random.seed(8); box((0, 0, -.15), (3.9, 2.4, .3), passive=True, friction=.9)
    for x, y, w, d in ((-2, 0, .2, 2.6), (2, 0, .2, 2.6), (0, -1.25, 4, .2), (0, 1.25, 4, .2)): box((x, y, 10), (w, d, 20), passive=True, friction=.2)
    bake('a3_pan', [box((random.uniform(-1.1, 1.1), random.uniform(-.5, .5), 3.4 + i * 1.35), (.62, .14, 1.1), rot=[random.uniform(-1, 1) for _ in range(3)], bounce=.1, friction=.7) for i in range(14)], 5)

def stack():
    """calls, emails, texts land on one another, then 'more, more, more' drops three loads"""
    new(scale=2.2); random.seed(4); floor(-2.3, -6, 20); g = 9.81 * 2.2; B = []
    park = {}
    def land(x, y, zt, t, s=1.55, r=.05): c = 0 if x < 0 else (round((x - 5.6) / 1.9 - .13), round(y)); z = park[c] = max(park.get(c, 0) + 1.75, 8.); B.append(box((x, y, z), (s * 1.12, s, s), rot=(0, 0, random.uniform(-r, r) - .22 * (1 if x < 0 else -1)), start=max(0, t - math.sqrt(2 * (z - zt) / g)), friction=.95, bounce=.02, mass=2))
    for k, t in enumerate((2.3, 2.95, 3.65)): land(-6.7 + (.12, -.1, .06)[k], 1.5, -2.3 + 1.55 * (k + .5), t)                       # t = 0 at 535.6
    for w, t in enumerate((6.4, 6.8, 7.2)):
        land(-6.7 + (-.05, .1, 0)[w], 1.5, -2.3 + 1.55 * (w + 3.5), t)
        for j in range(4): land(5.6 + 1.9 * (j % 2) + (w % 2) * .5, 1.2 + 2.0 * (j // 2), -2.3 + 1.55 * (w + .5), t + .05 * j, r=.25)
    bake('a3_stack', B, 10)

def cloth():
    """six sheets of paper torn off a wall and carried away by the wind: real cloth, saved as vertex grids"""
    nx, ny = 5, 6; out = []
    for v in range(6):
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; s.render.fps_base = 1.001; s.gravity = (0, 0, -2.5); random.seed(v); X = [(-1.3 + 2.6 * i / nx, 0, 1.3 - 2.6 * j / ny) for j in range(ny + 1) for i in range(nx + 1)]; Fc = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
        o = bpy.data.objects.new('p', _mesh_(X, Fc)); s.collection.objects.link(o); m = o.modifiers.new('c', 'CLOTH'); c = m.settings; c.quality = 8; c.mass = .15; c.bending_stiffness = 6; c.tension_stiffness = 60; c.compression_stiffness = 60; c.shear_stiffness = 40; c.air_damping = 1.2; m.collision_settings.use_collision = False; m.point_cache.frame_start = 0; m.point_cache.frame_end = 60
        g = o.vertex_groups.new(name='pin'); g.add([random.choice([0, nx])], 1, 'REPLACE'); c.vertex_group_mass = 'pin'; c.pin_stiffness = 1
        o.location = (0, 0, 0)
        # the pinned corner is what the wind drags off the wall: it follows a curving path
        p = [Vector((0, 0, 0)), Vector((-.5, -.5, .5 + .3 * random.random())), Vector((-5, -1.5 + random.uniform(-1, 1), 1.6 + random.uniform(-.6, .8))), Vector((-12, random.uniform(-3, 1), .8 + random.uniform(-1.2, 1.2))), Vector((-21, random.uniform(-4, 0), random.uniform(-1.5, 2)))]
        for q, f in zip(p, (0, 5, 17, 31, 48)): key(o, f, q)
        for kind, st in (('WIND', 6.), ('TURBULENCE', 14.)):
            bpy.ops.object.effector_add(type=kind); e = bpy.context.object; e.rotation_euler = (0, -math.pi / 2, 0); e.field.strength = st
            if kind == 'TURBULENCE': e.field.size = 1.5; e.field.noise = 1; e.field.seed = v + 1
        fr = []
        for f in range(50): s.frame_set(f); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); fr.append([tuple(ev.matrix_world @ w.co) for w in ev.data.vertices])
        out.append(fr)
    np.savez_compressed(f'{LF}/sims/a3_cloth.npz', v=np.array(out, np.float32)); print('cloth', np.array(out).shape, np.array(out)[:, -1].mean(1))
def _mesh_(v, f): m = bpy.data.meshes.new('m'); m.from_pydata(v, [], f); m.update(); return m

def cells(w, h, n, seed):
    """voronoi pieces of a w x h slab: list of convex polygons (u, v), anticlockwise"""
    r = np.random.RandomState(seed); P = []
    while len(P) < n:
        q = r.uniform((-w / 2, -h / 2), (w / 2, h / 2))
        if all(np.hypot(*(q - k)) > .62 * math.sqrt(w * h / n) for k in P): P.append(q)
    out = []
    for a in P:
        C = np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], float)
        for b in P:
            if b is a: continue
            m, d = (a + b) / 2, b - a; s = (C - m) @ d; N = []
            for i in range(len(C)):
                j = (i + 1) % len(C)
                if s[i] <= 0: N.append(C[i])
                if s[i] * s[j] < 0: N.append(C[i] + (C[j] - C[i]) * s[i] / (s[i] - s[j]))
            C = np.array(N)
        out.append(C)
    return out
def rock():
    """a block of stone in voronoi pieces that bursts at t = 0"""
    new(scale=1.7); floor(-2.4, -10, 20); box((0, .3, -3.), (6.5, 1.6, 2.6), passive=True); random.seed(1); ctr = Vector((6.4, 1.2, .55)); C = cells(4.4, 4.4, 17, 11); B = []; sh = []; dp = 1.3
    for q in C:
        m = q.mean(0); z = q - m; n = len(z); v = [(x, y, k) for y in (-dp / 2, dp / 2) for x, k in z]; f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, i + n, (i + 1) % n + n) for i in range(n)]
        o = __import__('bake')._add(_mesh_(v, f), ctr + Vector((m[0], 0, m[1])), (0, 0, 0), False, 1., .6, .25, 'CONVEX_HULL', 0); throw(o, 0, (m[0] * 4.2 + random.uniform(-1, 1), random.uniform(-6, -1.5), m[1] * 3 + 4.5), [random.uniform(-5, 5) for _ in range(3)]); B.append(o); sh.append(z)
    bake('a3_rock', B, 3.5); k = max(map(len, sh)); np.savez(f'{LF}/sims/a3_rock_shape.npz', v=np.array([np.pad(z, ((0, k - len(z)), (0, 0))) for z in sh]), n=np.array([len(z) for z in sh]), c=np.array([q.mean(0) for q in C]), d=dp)

def rope():
    """a thread hung between two points that snaps in the middle: verlet points through bake.record"""
    a, b = np.array((-7.4, 3., .8)), np.array((7.4, 3., .8)); n = 44; st = {}
    P = np.array([a + (b - a) * i / (n - 1) for i in range(n)]); P[:, 2] -= .9 * np.sin(np.linspace(0, math.pi, n)); L = np.linalg.norm(np.diff(P, axis=0), axis=1); O = P.copy(); cut = 25; h = 1 / (FPS * 10); O[cut - 5:cut, 0] += .05; O[cut:cut + 6, 0] -= .05
    def fn(f):
        nonlocal P, O
        for _ in range(0 if f == 0 else 10):
            V = (P - O) * .9985; O = P.copy(); P = P + V + np.array((0, 0, -26.)) * h * h
            for _ in range(40):
                d = P[1:] - P[:-1]; l = np.linalg.norm(d, axis=1); c = d * ((l - L) / (l + 1e-9) / 2)[:, None]; c[cut - 1] = 0
                for s in (0, 1): P[:-1][s::2] += c[s::2] ; P[1:][s::2] -= c[s::2]; d = P[1:] - P[:-1]; l = np.linalg.norm(d, axis=1); c = d * ((l - L) / (l + 1e-9) / 2)[:, None]; c[cut - 1] = 0
                P[0], P[-1] = a, b
        return [(p, (1, 0, 0, 0), (1, 1, 1)) for p in P]
    record('a3_rope', fn, 3)

def mail():
    """calls, then letters, thrown past him at a shut door: they bounce and pile up until the door goes over (t = 0 at 653.4)"""
    new(scale=1.); random.seed(6); floor(-2.4, -6, 24); g = 9.81; dx = 6.4; box((dx - 1, .2, .5), (9, .2, 6), passive=True, friction=0); dr = box((dx + .9, 3.2, .25), (.3, 3.4, 5.3), rot=(0, 0, math.radians(38)), mass=14, friction=.9, bounce=.1); r = dr.rigid_body; td = 5.35; f = round(td * FPS)
    r.kinematic = True; r.keyframe_insert('kinematic', frame=0); r.keyframe_insert('kinematic', frame=f + 5); r.kinematic = False; r.keyframe_insert('kinematic', frame=f + 6)
    p = Vector(dr.location); q = Euler((0, 0, math.radians(38))); ax = Vector((-math.sin(math.radians(38)), math.cos(math.radians(38)), 0)); foot = p + Vector((0, 0, -2.65)) + Vector((math.cos(math.radians(38)), math.sin(math.radians(38)), 0)) * .15; key(dr, 0, p, q); dr.rotation_mode = 'QUATERNION'; dr.keyframe_insert('rotation_quaternion', frame=0)
    for k in range(7): a = .016 * k * k * .6; R = Quaternion(ax, a); dr.location = foot + R @ (p - foot); dr.rotation_quaternion = R @ q.to_quaternion(); [dr.keyframe_insert(c, frame=f + k) for c in ('location', 'rotation_quaternion')]
    linear(dr); B = [dr]; T = [.55, 1.15, 1.6] + [2.35, 2.75, 3.1, 3.7, 4.0, 4.25, 4.5, 4.7, 4.9, 5.05, 5.2, 5.35]; names = ['door']
    for i, t in enumerate(T):                                        # t = the moment it hits
        ph = i < 3; fl = 1.05; s = Vector((-12.5, (4.6, 6.6, 8.6)[i % 3], (-1.2, .6, 2.4, 4.2, 6.)[i // 3])); e = Vector((dx + .2, 2.9 + random.uniform(-.8, .5), random.uniform(.2, 1.9))); v = (e - s) / fl; v.z += g * fl / 2; o = box(s, (.85, .16, 1.5) if ph else (1.5, .1, 1.02), rot=(random.uniform(-.3, .3), random.uniform(-.4, .4), random.uniform(-.3, .3)), mass=.5, friction=.9, bounce=0)
        throw(o, max(.05, t - fl) if t > 1.05 else .05, v, (random.uniform(-2, 2), random.uniform(-3, 3), random.uniform(-1, 1))); B.append(o); names.append('phone' if ph else 'mail')
    bake('a3_mail', B, 7.4, names)
for n in sys.argv[1:]: globals()[n]()
