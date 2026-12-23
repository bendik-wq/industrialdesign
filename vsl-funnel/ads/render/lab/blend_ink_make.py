"""Build anything in Blender by script, hand it to the pen.  Run with Blender's python ($BPY my_models.py), draw with blend_ink.py.
    from blend_ink_make import *
    new(); w = box('wall', (4, 3, 2.6)); cut(w, box('hole', (1, 9, 2), (0, 0, -.3))); tube('rail', [(..),(..)], .05); export('shop')
Room units and axes as in motion.py (x right, y back into the room, z up). Every object is a PART: it keeps its name, its own pivot (object origin) and its own colour, so it can be moved, opened, exploded or coloured by the drawing code.
Part options (keyword arguments of every maker): col='w' | 'g' | 'r' ink colour, k=1. line weight, lod=0. how early its lines give way (higher = sooner), crease=32 degrees above which an edge is a line, fill=True paper on its faces.
export(name)                  one pose                 export(name, seconds=4)              whatever moves: per-part matrices each frame (rigs, physics, constraints, drivers)
export(name, seconds=4, deform=True)   every vertex each frame (cloth, armatures, shape keys, geometry nodes)      camera=True also saves the scene camera"""
import math, os, random
import bpy, bmesh, numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
FPS = 24000 / 1001; LF = os.environ['LF']; OUT = LF + '/sims'; FONT = os.path.dirname(os.path.abspath(__file__)) + '/../../remotion/public/fonts/CaveatBrush-Regular.ttf'
def new():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; s.render.fps_base = 1.001; return s
def put(o, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, **kw):
    bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4) if kw.pop('local', False) else parent.matrix_world.inverted()
    for k, v in kw.items(): o[k] = v
    bpy.context.view_layer.update(); return o
def mesh(name, V, Fc, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, **kw): m = bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in Fc]); m.update(); return put(bpy.data.objects.new(name, m), loc, rot, parent, **kw)
def box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, org=(0, 0, 0), **kw):
    """org moves the pivot: (-.5, 0, -.5) = pivot on the left bottom edge (hinges)"""
    sx, sy, sz = size; ox, oy, oz = (org[0] * sx, org[1] * sy, org[2] * sz); V = [(x * sx - ox, y * sy - oy, z * sz - oz) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]; return mesh(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], (loc[0] + ox, loc[1] + oy, loc[2] + oz), rot, parent, **kw)
def prism(name, poly, depth, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, **kw):
    """flat outline [(x, z)] given thickness along y, centred"""; n = len(poly); a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])); poly = poly if a > 0 else poly[::-1]; V = [(x, y, z) for y in (-depth / 2, depth / 2) for x, z in poly]; return mesh(name, V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, i + n, (i + 1) % n + n) for i in range(n)], loc, rot, parent, **kw)
def sheet(name, pts, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, **kw): """one flat face, open: paper"""; return mesh(name, pts, [tuple(range(len(pts)))], loc, rot, parent, **kw)
def lathe(name, prof, n=28, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, **kw):
    """turned on a lathe: prof = [(radius, height)] round z"""
    m = len(prof); V = [(r * math.cos(6.283185 * i / n), r * math.sin(6.283185 * i / n), z) for r, z in prof for i in range(n)]; Fc = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]; Fc += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]; o = mesh(name, V, Fc, loc, rot, parent, **kw); clean(o); return o
def ball(name, r, loc=(0, 0, 0), scale=(1, 1, 1), n=3, parent=None, **kw): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=r); [setattr(v, 'co', Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))) for v in bm.verts]; m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); return put(bpy.data.objects.new(name, m), loc, (0, 0, 0), parent, **kw)
def tube(name, pts, r=.05, cyclic=False, smooth=True, res=4, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, radii=None, **kw):
    """a pipe, wire, rope or limb along points (Blender curve with a bevel)"""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True; c.resolution_u = 6; s = c.splines.new('NURBS' if smooth and len(pts) > 2 else 'POLY'); s.points.add(len(pts) - 1)
    for i, (p, q) in enumerate(zip(s.points, pts)): p.co = (*q, 1); p.radius = radii[i] if radii else 1
    s.use_cyclic_u = cyclic; s.use_endpoint_u = not cyclic; s.order_u = min(4, len(pts)); return put(bpy.data.objects.new(name, c), loc, rot, parent, **{'crease': 62, **kw})
def wire(name, lines, parent=None, **kw):
    """single pen strokes in space, no thickness: chair legs, struts, whiskers. lines = [[points], [points], ...]"""
    V, E = [], []
    for L in lines: E += [(len(V) + i, len(V) + i + 1) for i in range(len(L) - 1)]; V += [tuple(q) for q in L]
    m = bpy.data.meshes.new(name); m.from_pydata(V, E, []); m.update(); return put(bpy.data.objects.new(name, m), parent=parent, **kw)
def skin(name, V, E, R, sub=2, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, **kw):
    """a soft body grown on a stick skeleton (skin + subdivision): people, animals, hands"""
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V], [tuple(e) for e in E], []); o = put(bpy.data.objects.new(name, m), loc, rot, parent, **kw); k = o.modifiers.new('s', 'SKIN'); k.use_smooth_shade = True; L = m.skin_vertices[0].data
    for i, r in enumerate(R): L[i].radius = r if isinstance(r, tuple) else (r, r)
    L[0].use_root = True; u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = sub; return o
def text(name, s, size=1., depth=.12, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), parent=None, **kw): c = bpy.data.curves.new(name, 'FONT'); c.body = s; c.font = bpy.data.fonts.load(os.path.abspath(FONT)); c.size = size; c.extrude = depth / 2; c.align_x = c.align_y = 'CENTER'; c.resolution_u = 4; return put(bpy.data.objects.new(name, c), loc, rot, parent, **{'crease': 50, **kw})
def mod(o, kind, **kw): m = o.modifiers.new(kind, kind); [setattr(m, k, v) for k, v in kw.items()]; return o
def cut(o, *tools):
    """carve the tools out of o (exact boolean), then throw the tools away"""
    for t in tools: m = o.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = t; m.solver = 'EXACT'
    apply(o); [bpy.data.objects.remove(t) for t in tools]; return o
def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); kw = {k: o[k] for k in o.keys()}; o.modifiers.clear()
    if o.type == 'MESH': o.data = m; return o
    q = bpy.data.objects.new(o.name, m); q.matrix_world = o.matrix_world; bpy.context.scene.collection.objects.link(q); [q.__setitem__(k, v) for k, v in kw.items()]; bpy.data.objects.remove(o); return q
def clean(o, d=1e-4): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=d); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def join(name, objs, **kw):
    """several objects become one part"""
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
    for o in objs: m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m.transform(o.matrix_world); bm.from_mesh(m)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); keep = {k: objs[0][k] for k in objs[0].keys()}; [bpy.data.objects.remove(o) for o in objs]; return put(bpy.data.objects.new(name, m), **{**keep, **kw})
def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None): return put(bpy.data.objects.new(name, None), loc, rot, parent)
def key(o, path, *kv, ease='BEZIER'):
    """key(o, 'rotation_euler', (0, (..)), (1.2, (..))) in seconds"""
    for t, v in kv: setattr(o, path, v); o.keyframe_insert(path, frame=t * FPS)
def _ev(o, dg): e = o.evaluated_get(dg); m = e.to_mesh(); return e, m
COL = {'w': 0, 'g': 1, 'r': 2, 'k': 3}
def export(name, objs=None, seconds=0, deform=False, camera=False, reverse=False):
    objs = objs or [o for o in bpy.context.scene.objects if o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE', 'META') and not o.hide_render]; s = bpy.context.scene; n = int(seconds * FPS) + 2 if seconds else 1; s.frame_start, s.frame_end = 0, n; w = s.rigidbody_world
    if w: w.point_cache.frame_start = 0; w.point_cache.frame_end = n
    s.frame_set(0); dg = bpy.context.evaluated_depsgraph_get(); V, CN, T, TP, PP, PC, E, EF, EM = [], [], [], [], [], [], [], [], []; meta = []; nv = np_ = 0; rest = []; piv = []
    for pi, o in enumerate(objs):
        cr = math.radians(o.get('crease', 32)); e, m = _ev(o, dg); M = np.array(e.matrix_world); rest.append(M); piv.append(M[:3, 3]); k = len(m.vertices); v = np.empty(k * 3, np.float32); m.vertices.foreach_get('co', v); V.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.set_sharp_from_angle(angle=cr); m.calc_loop_triangles(); lt = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', lt); ll = np.empty_like(lt); m.loop_triangles.foreach_get('loops', ll); tp = np.empty(len(m.loop_triangles), np.int32); m.loop_triangles.foreach_get('polygon_index', tp); cn = np.empty(len(m.loops) * 3, np.float32); m.corner_normals.foreach_get('vector', cn); R = np.linalg.inv(M[:3, :3]).T; cn = cn.reshape(-1, 3) @ R.T; cn /= np.linalg.norm(cn, axis=1, keepdims=True) + 1e-9
        ed = np.empty(len(m.edges) * 2, np.int32); m.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); lv = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', lv); le = np.empty(len(m.loops), np.int32); m.loops.foreach_get('edge_index', le); ls = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get('loop_total', ls); lp = np.repeat(np.arange(len(m.polygons)), ls); ef = np.full((len(ed), 2), -1, np.int32); cnt = np.zeros(len(ed), int)
        for a, b in zip(le, lp):
            if cnt[a] < 2: ef[a, cnt[a]] = b + np_
            cnt[a] += 1
        fn = np.empty(len(m.polygons) * 3, np.float32); m.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3) @ R.T; fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9; two = cnt == 2; an = np.zeros(len(ed)); an[two] = np.arccos(np.clip((fn[ef[two, 0] - np_] * fn[ef[two, 1] - np_]).sum(1), -1, 1)); mark = np.where(cnt == 1, 2, np.where((cnt != 2) & (cnt > 0) | (an > cr), 1, 0)); wire = cnt == 0; mark[wire] = 2
        T.append(lt.reshape(-1, 3) + nv); CN.append(cn[ll].reshape(-1, 3, 3)); TP.append(tp + np_); PP += [pi] * len(m.polygons); PC += [COL.get(o.get('pcol', 'k'), 3)] * len(m.polygons); E.append(ed + nv); EF.append(ef); EM.append(mark); meta.append((o.name, COL[o.get('col', 'w')], float(o.get('k', 1.)), float(o.get('lod', 0.)), int(o.get('fill', True)), int((cnt == 2).all()))); nv += k; np_ += len(m.polygons); e.to_mesh_clear()
    d = dict(V=np.concatenate(V).astype(np.float32), T=np.concatenate(T), CN=(np.concatenate(CN) * 127).round().astype(np.int8), TP=np.concatenate(TP), PP=np.array(PP, np.int32), E=np.concatenate(E), EF=np.concatenate(EF), EM=np.concatenate(EM).astype(np.int8), vp=np.concatenate([np.full(len(v), i, np.int32) for i, v in enumerate(V)]), piv=np.array(piv, np.float32), names=np.array([m[0] for m in meta]), pcol=np.array([m[1] for m in meta], np.int8), pk=np.array([m[2] for m in meta], np.float32), plod=np.array([m[3] for m in meta], np.float32), pfill=np.array([m[4] for m in meta], np.int8), pclosed=np.array([m[5] for m in meta], np.int8))
    if n > 1:
        A, C = [], []; I = [np.linalg.inv(r) for r in rest]
        for f in range(n):
            s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            if deform:
                v_ = []
                for o in objs: e, m = _ev(o, dg); v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); M = np.array(e.matrix_world); v_.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); e.to_mesh_clear()
                A.append(np.concatenate(v_))
            else: A.append([(np.array(o.evaluated_get(dg).matrix_world) @ i)[:3] for o, i in zip(objs, I)])
            if camera: M = np.array(s.camera.evaluated_get(dg).matrix_world); C.append([*M[:3, 3], *(-M[:3, 2]), s.camera.data.lens])
        A = np.array(A, np.float32); A = A[::-1] if reverse else A; d['VA' if deform else 'MA'] = A.astype(np.float16) if deform and np.abs(A).max() < 60 else A
        if camera: d['cam'] = np.array(C, np.float32)
    os.makedirs(OUT, exist_ok=True); np.savez_compressed(f'{OUT}/bi_{name}.npz', **d); print(f"bi_{name}: {len(objs)} parts, {nv} points, {np_} faces, {len(d['T'])} triangles, {n} frame(s), {os.path.getsize(f'{OUT}/bi_{name}.npz') // 1024} KB")
def physics(gravity=-9.81):
    """switch rigid bodies on; then solid(o) for things that fall, solid(o, still=True) for floors and pushers (which may be keyframed)"""
    s = bpy.context.scene; s.gravity = (0, 0, gravity); bpy.ops.rigidbody.world_add(); w = s.rigidbody_world; w.collection = bpy.data.collections.new('rb'); w.substeps_per_frame = 12; w.solver_iterations = 30
def solid(o, still=False, shape='CONVEX_HULL', mass=1., friction=.6, bounce=.1, hide=False):
    bpy.context.scene.rigidbody_world.collection.objects.link(o); r = o.rigid_body; r.type = 'PASSIVE' if still else 'ACTIVE'; r.collision_shape = shape; r.mass = mass; r.friction = friction; r.restitution = bounce; r.use_margin = True; r.collision_margin = .004; r.kinematic = still; o.hide_render = hide; return o
def centre(o):
    """pivot to the middle of the part (physics needs it)"""; o = o if o.type == 'MESH' else apply(o); m = o.data; n = len(m.vertices); v = np.empty(n * 3, np.float32); m.vertices.foreach_get('co', v); c = Vector(v.reshape(-1, 3).mean(0).tolist()); m.transform(Matrix.Translation(-c)); o.location = o.matrix_world @ c; bpy.context.view_layer.update(); return o
