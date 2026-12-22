"""Blender does the physics, the pen does the drawing. Run with Blender's python:  $BPY your_bake.py
    from bake import *
    new(); floor(z=-3)
    B = [box((x, 0, z), (1, 1, 1)) for ...]          # dynamic boxes; also ball(), disc() (coins), plank(); passive=True for walls, ramps, him
    bake('blocks_fall', B, seconds=4)                 # -> $LF/sims/blocks_fall.npz, read with motion.sim('blocks_fall').pose(i, t)
Same room coordinates as motion.py (x right, y back into the room, z up, 1 unit = 200 px at depth 0). Anything else in bpy works too (constraints, force fields, soft bodies via mesh vertices, geometry nodes): record objects, or call record(name, fn, seconds) with fn(frame) -> list of (loc, quat wxyz, scale)."""
import math, os, random
import bpy, numpy as np
from mathutils import Euler, Quaternion, Vector
FPS = 24000 / 1001; LF = os.environ['LF']
def new(gravity=-9.81, scale=1.):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; s.render.fps_base = 1.001; s.gravity = (0, 0, gravity * scale); bpy.ops.rigidbody.world_add(); c = bpy.data.collections.new('rb'); s.rigidbody_world.collection = c; s.rigidbody_world.substeps_per_frame = 12; s.rigidbody_world.solver_iterations = 30; return s
def _add(me, loc, rot, passive, mass, friction, bounce, shape, start):
    o = bpy.data.objects.new('o', me); o.location = loc; o.rotation_euler = rot; bpy.context.scene.collection.objects.link(o); bpy.context.scene.rigidbody_world.collection.objects.link(o); r = o.rigid_body; r.type = 'PASSIVE' if passive else 'ACTIVE'; r.collision_shape = shape; r.mass = mass; r.friction = friction; r.restitution = bounce; r.use_margin = True; r.collision_margin = .005; r.angular_damping = .15
    if start > 0:                                                             # held still until second `start`, then released
        r.kinematic = True; r.keyframe_insert('kinematic', frame=0); r.kinematic = False; r.keyframe_insert('kinematic', frame=round(start * FPS))
    return o
def _mesh(v, f): m = bpy.data.meshes.new('m'); m.from_pydata(v, [], f); m.update(); return m
def box(loc, size=(1, 1, 1), rot=(0, 0, 0), passive=False, mass=1., friction=.6, bounce=.15, start=0.): sx, sy, sz = (d / 2 for d in size); return _add(_mesh([(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]), loc, rot, passive, mass, friction, bounce, 'BOX', start)
plank = box
def disc(loc, r=.4, th=.1, rot=(0, 0, 0), passive=False, mass=.4, friction=.5, bounce=.3, start=0., n=20): v = [(r * math.cos(6.28319 * i / n), y, r * math.sin(6.28319 * i / n)) for y in (-th / 2, th / 2) for i in range(n)]; return _add(_mesh(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]), loc, rot, passive, mass, friction, bounce, 'CONVEX_HULL', start)
def ball(loc, r=.4, passive=False, mass=1., friction=.5, bounce=.4, start=0.): import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r); m = bpy.data.meshes.new('b'); bm.to_mesh(m); bm.free(); return _add(m, loc, (0, 0, 0), passive, mass, friction, bounce, 'SPHERE', start)
def floor(z=-3., y0=-4, y1=30, w=60): return box((0, (y0 + y1) / 2, z - .5), (w, y1 - y0, 1), passive=True, friction=.8)
def him(): """a stand-in for his head and shoulders so things bounce off him"""; return [ball((0, .3, .1), 1.5, passive=True), box((0, .3, -3.), (6.5, 1.6, 2.6), passive=True)]
def hinge(a, b, loc, axis=(0, 1, 0)): o = bpy.data.objects.new('h', None); o.location = loc; o.rotation_euler = Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_euler(); bpy.context.scene.collection.objects.link(o); w = bpy.context.scene.rigidbody_world; w.constraints = w.constraints or bpy.data.collections.new('rc'); w.constraints.objects.link(o); c = o.rigid_body_constraint; c.type = 'HINGE'; c.object1 = a; c.object2 = b; return o
def bake(name, objs, seconds, names=None, reverse=False):
    """run it and save every object's position, turn and size per frame. reverse=True saves it backwards (a collapse becomes an assembly)"""
    s = bpy.context.scene; n = int(seconds * FPS) + 2; s.frame_start = 0; s.frame_end = n; w = s.rigidbody_world
    if w: w.point_cache.frame_start = 0; w.point_cache.frame_end = n
    L, Q, S = [], [], []
    for f in range(n):
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); m = [o.evaluated_get(dg).matrix_world.decompose() for o in objs]; L.append([tuple(a) for a, _, _ in m]); Q.append([tuple(b) for _, b, _ in m]); S.append([tuple(c) for _, _, c in m])
    save(name, L, Q, S, names, reverse)
def record(name, fn, seconds, reverse=False): n = int(seconds * FPS) + 2; R = [fn(f) for f in range(n)]; save(name, *[[[tuple(o[k]) for o in r] for r in R] for k in range(3)], None, reverse)
def save(name, L, Q, S, names=None, reverse=False):
    L, Q, S = (np.array(a, np.float32) for a in (L, Q, S))
    if reverse: L, Q, S = L[::-1], Q[::-1], S[::-1]
    os.makedirs(LF + '/sims', exist_ok=True); np.savez_compressed(f'{LF}/sims/{name}.npz', loc=L, quat=Q, scale=S, names=np.array(names or [str(i) for i in range(L.shape[1])])); print('baked', name, L.shape, 'moved', float(np.abs(L[-1] - L[0]).max()))
