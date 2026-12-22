"""Three 3D hero shots for the sellers video, as see-through PNG frames that sit in the room behind him. Matte paper and marker lettering, one soft key light, locked camera.
    blender -b --python hero.py -- SHOT OUTDIR [w=1920 spp=24 frames=a,b,c | step=N] [blend=FILE]      SHOT: tag | sum | field        (python hero.py ... works with the bpy module)
100 px of the 1920 frame = 1 unit at depth 0; +y goes back into the room. T = seconds since the shot's first frame."""
import bpy, math, os, random, sys
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; SHOT, OUT = A[:2]; O = dict(a.split('=') for a in A[2:]); HERE = os.path.dirname(os.path.abspath(__file__)); F = 24000 / 1001
FONT = next(p for p in (HERE + '/CaveatBrush-Regular.ttf', HERE + '/../../../remotion/public/fonts/CaveatBrush-Regular.ttf') if os.path.exists(p))
D = 14.; cl = lambda x: min(1., max(0., x)); ease = lambda x: cl(x) ** 3 * (cl(x) * (6 * cl(x) - 15) + 10); out = lambda x: 1 - (1 - cl(x)) ** 3
def spring(x, z=.62, w=9.): return 0. if x <= 0 else 1 - math.exp(-z * w * x) * (math.cos(w * math.sqrt(1 - z * z) * x) + z / math.sqrt(1 - z * z) * math.sin(w * math.sqrt(1 - z * z) * x))
mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b)); at = lambda sx, sy, y: (sx * (D + y) / D, y, sy * (D + y) / D)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
WHITE, GREEN, DARK = (.80, .80, .78), (.035, .50, .13), (.02, .025, .03)
def mat(name, col, to=None):
    """matte card; the object's own colour (r) drives white -> green, so every piece can change on its own beat"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n.get('Principled BSDF') or next(x for x in n if x.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .25
    oi = n.new('ShaderNodeObjectInfo'); sp = n.new('ShaderNodeSeparateColor'); l.new(oi.outputs['Color'], sp.inputs[0]); mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(sp.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (*(to or GREEN), 1); fd = n.new('ShaderNodeMix'); fd.data_type = 'RGBA'; l.new(sp.outputs[1], fd.inputs[0]); l.new(mx.outputs[2], fd.inputs[6]); fd.inputs[7].default_value = (.004, .006, .009, 1); l.new(fd.outputs[2], b.inputs['Base Color']); return m
def poly(name, pts, th, m, bevel=.035):
    n = len(pts); v = [(x, -th / 2, z) for x, z in pts] + [(x, th / 2, z) for x, z in pts]; f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); C.objects.link(o); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = .9
    o.color = (0, 0, 0, 1); return o
def text(s, size, m, depth=.035):
    c = bpy.data.curves.new(s, 'FONT'); c.body = s; c.font = bpy.data.fonts.load(FONT, check_existing=True); c.size = size; c.extrude = depth; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(m); o = bpy.data.objects.new(s, c); C.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); o.color = (0, 0, 0, 1); return o
def area(loc, tgt, size, e, col=(1, 1, 1)):
    d = bpy.data.lights.new('a', 'AREA'); d.size = size; d.energy = e; d.color = col; o = bpy.data.objects.new('a', d); C.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def camera(loc, tgt, fov=2 * math.atan(9.6 / D)):
    d = bpy.data.cameras.new('c'); d.angle = fov; d.clip_end = 2000; o = bpy.data.objects.new('c', d); C.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.camera = o; return o
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .85, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .22
def key(o, f):
    for p in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(p, frame=f)
if SHOT == 'tag':                                   # T0 = 1381.6 "I might buy it"; cut 1385.2; pays 1389.0
    DUR = 13.; CUT, PAY = 3.6, 7.4; camera((0, -D, 0), (0, 0, 0)); area((-7, -9, 9), (-3, 2, 0), 6, 1500); area((9, -5, 5), (4, 3, 0), 5, 700, (.8, .9, 1)); w, h, n = 5.4, 2.7, 10; mw, mg = mat('card', WHITE), mat('ink', GREEN); mk = mat('w', (.85, .85, .83)); md = mat('d', DARK); P = []; TO = []
    top = lambda x: h / 2 if x > -w / 2 + .9 else h / 2 - .62 * (1 - (x + w / 2) / .9)
    piv = bpy.data.objects.new('pivot', None); C.objects.link(piv); whole = text('$10M', 2.15, mg, .05); whole.parent = piv; whole.location = (.45, -.2, -.05); whole.data.space_character = 1.02
    cu = bpy.data.curves.new('string', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .035; cu.materials.append(mw); sp = cu.splines.new('NURBS'); q = [(-w / 2 + .5, -.1, 0), (-w / 2 + .2, -.3, .9), (-w / 2 - .1, 0, 2.2), (-w / 2 + .3, .1, 6.5)]; sp.points.add(3); [setattr(p, 'co', (*c, 1)) for p, c in zip(sp.points, q)]; sp.use_endpoint_u = True; st = bpy.data.objects.new('string', cu); C.objects.link(st); st.parent = piv; st.color = (0, 0, 0, 1); dot = poly('hole', [(.17 * math.cos(a * .3927), .17 * math.sin(a * .3927)) for a in range(16)], .02, md, 0); dot.parent = piv; dot.location = (-w / 2 + .5, -.185, 0)
    for i in range(n):
        a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; xs = [a, b] if a >= -w / 2 + .9 or b <= -w / 2 + .9 else [a, -w / 2 + .9, b]; c = (a + b) / 2; o = poly(f's{i}', [(x - c, -top(x)) for x in xs] + [(x - c, top(x)) for x in xs[::-1]], .34, mw, .03); k = text('$1M', .5, mk, .02); k.parent = o; k.location = (0, -.19, 0); P.append((o, k, c))
    full = poly('full', [(-w / 2, -top(-w / 2)), (-w / 2 + .9, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2 + .9, h / 2), (-w / 2, top(-w / 2))], .345, mw, .03); full.parent = piv
    SX = [-8.55, -7.1, -5.75, -4.55, -3.5, 3.5, 4.55, 5.75, 7.1, 8.55]; DY = [0, 1.6, 3.4, 5.4, 7.6]
    for f in range(round(DUR * F) + 1):
        t = f / F; g = out(t / 1.1); sw = .5 * math.exp(-1.9 * t) * math.cos(4.2 * t) if t < CUT else 0; base = (-6.1, 0, .95 + (1 - g) * 7); piv.location = (base[0], 0, base[2] + 3.); piv.rotation_euler = (0, sw * .5, sw * .35)
        piv.location = base; key(piv, f); gone = ease((t - CUT) / .5)
        for q, s in ((whole, 1 - gone), (st, 1 - gone), (dot, 1 - gone)): q.scale = (max(s, .0001),) * 3 if q is not st else (1, 1, 1); key(q, f)
        st.location = (0, 0, 7 * ease((t - CUT) / .8)); key(st, f); full.hide_render = t > CUT + .02; full.keyframe_insert('hide_render', frame=f)
        for i, (o, k, c) in enumerate(P):
            r = piv.rotation_euler.to_matrix(); p0 = Vector(base) + r @ Vector((c, 0, 0)); gap = ease((t - CUT) / .55); p0 = p0 + Vector(((i - 4.5) * .075 * gap, 0, 0)); u = ease((t - CUT - .55 - .11 * (9 - i)) / 1.5); dy = DY[min(i, 9 - i)]
            p1 = Vector(at(SX[i], .75, dy)); pm = Vector((p1.x * .5 + p0.x * .5, max(p0.y, p1.y) + 5.5, 1.6)); v = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * pm + u * u * p1; pay = t - PAY - .3 * i; hop = math.sin(cl(pay / .45) * math.pi) * .28
            o.location = v + Vector((0, 0, hop)); face = (.42 if i < 5 else -.42); e = Vector(piv.rotation_euler); o.rotation_euler = (0, e.y * (1 - u), e.z * (1 - u) + face * u); o.scale = (1.55 * u + 1 - u, 1, 1.06 * u + 1 - u); key(o, f)
            o.color = (ease(pay / .35), 0, 0, 1); o.keyframe_insert('color', frame=f); z = max(.0001, spring(pay - .1)); k.scale = (z / 1.55, z, z); key(k, f)
            o.hide_render = t <= CUT + .02; o.keyframe_insert('hide_render', frame=f); k.hide_render = pay < 0; k.keyframe_insert('hide_render', frame=f)
elif SHOT == 'sum':                                 # T0 = 1491.4; "a million dollars out of" 1495.7; "only left with" 1501.4
    DUR = 14.; OUTT, LEFT = 4.3, 10.; camera((0, -D, 0), (0, 0, 0)); area((-7, -9, 9), (-3, 1, 0), 6, 1500); area((9, -5, 5), (4, 1, 0), 5, 900, (.85, .92, 1)); mw = mat('card', WHITE); mk = mat('ink', GREEN, (.85, .85, .83)); s = 1.; q = 1.08; B = []
    for i in range(15):
        r, c = divmod(i, 5); o = poly(f'b{i}', [(-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s / 2), (-s / 2, s / 2)], s, mw, .09); k = text('$100K', .4, mk, .02); k.parent = o; k.location = (0, -s / 2 - .01, 0); B.append((o, k, r, c))
    for f in range(round(DUR * F) + 1):
        t = f / F
        for i, (o, k, r, c) in enumerate(B):
            g = spring(t - .1 - .05 * (c + (2 - r) * 5), .7, 8); a = Vector((-8.2 + c * q, 0, -1. + (2 - r) * q))
            if r < 2: j = r * 5 + c; u = ease((t - OUTT - .13 * (4 - c) - .5 * r) / 1.7); b = Vector((3.88 + c * q, 0, -1. + r * q)); m = Vector((0, 9., 2.2))
            p = a if r == 2 else (1 - u) ** 2 * a + 2 * u * (1 - u) * m + u * u * b; o.location = p; o.rotation_euler = (0, 0, 0) if r == 2 else (0, 0, u * math.pi * 2); o.scale = (max(g, .0001),) * 3; key(o, f)
            o.color = (ease((t - OUTT - 1.2 - .13 * (4 - c) - .5 * r) / .5) if r < 2 else 0, 0, 0, 1); o.keyframe_insert('color', frame=f); k.color = o.color; k.keyframe_insert('color', frame=f)
else:                                               # field: T0 = 1575.3; "over 23,000 clinics" 1576.9; "150" 1585.5
    DUR = 18.; PICK = 10.2; random.seed(7); camera((0, -11, 5.4), (0, 14, 1.9), 2 * math.atan(9.6 / D)); area((-22, -14, 26), (0, 20, 0), 16, 26000); area((30, 10, 16), (0, 30, 0), 14, 9000, (.8, .9, 1)); mw = mat('roof', (.42, .43, .44))
    v = [(-.5, -.4, 0), (.5, -.4, 0), (.5, .4, 0), (-.5, .4, 0), (-.5, -.4, .55), (.5, -.4, .55), (.5, .4, .55), (-.5, .4, .55), (-.6, 0, 1.), (.6, 0, 1.)]; fc = [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 9, 5), (3, 0, 4, 8, 7), (4, 5, 9, 8), (6, 7, 8, 9)]; me = bpy.data.meshes.new('clinic'); me.from_pydata(v, [], fc); me.materials.append(mw)
    NX, NY = 230, 100; pts = [((i - 114.5) * .5 + random.uniform(-.05, .05), -5.5 + j * .62 + random.uniform(-.05, .05)) for j in range(NY) for i in range(NX)]; vis = [q for q, (x, y) in enumerate(pts) if abs(x) < (y + 11) * .64 and abs(x) > (y + 11) * .16 and 0 < y < 32]; pick = set(random.sample(vis, 150)); rows = {}
    for q, (x, y) in enumerate(pts): rows.setdefault(('p', q) if q in pick else ('r', int(y / 1.2)), []).append((x, y))
    for (kind, a), ps in rows.items():
        if kind == 'r':
            vv, ff = [], []
            for x, y in ps: b = len(vv); s = .34; vv += [(x + p[0] * s, y + p[1] * s, p[2] * s) for p in v]; ff += [tuple(b + z for z in g) for g in fc]
            m2 = bpy.data.meshes.new(f'r{a}'); m2.from_pydata(vv, [], ff); m2.materials.append(mw); o = bpy.data.objects.new(f'r{a}', m2); y = a * 1.2
        else: o = bpy.data.objects.new(f'p{a}', me); y = ps[0][1]; o.location = (*ps[0], 0)
        C.objects.link(o); o.color = (0, cl((y - 4) / 48) ** .8, 0, 1); late = random.uniform(0, 1.6)
        for f in range(round(DUR * F) + 1):
            t = f / F; g = max(.0001, spring(t - .3 - max(0, y + 5) * .04, .75, 7)); 
            if kind == 'r':
                if t < 5 or f % 12 == 0: o.scale = (1, 1, g); o.keyframe_insert('scale', frame=f)
            else:
                e = spring(t - PICK - late, .6, 8); z = .34 * (1 + .8 * e); o.scale = (z, z, max(.0001, .34 * g * (1 + 1.3 * e)))
                if t < 5 or PICK - .1 < t < PICK + 4: o.keyframe_insert('scale', frame=f); o.color = (ease((t - PICK - late) / .3), 0, 0, 1) if e > 0 else (0, cl((y - 4) / 48) ** .8, 0, 1); o.keyframe_insert('color', frame=f)
S.render.engine = O.get('engine', 'CYCLES'); S.render.film_transparent = True; S.view_settings.view_transform = 'Standard'; S.render.resolution_x = int(O.get('w', 1920)); S.render.resolution_y = S.render.resolution_x * 9 // 16; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.use_motion_blur = SHOT != 'field'; S.render.motion_blur_shutter = .4; S.render.fps = 24; S.render.fps_base = 1.001; S.frame_start = 0; S.frame_end = round(DUR * F); S.render.use_overwrite = False; S.render.use_persistent_data = True
if S.render.engine == 'CYCLES': S.cycles.samples = int(O.get('spp', 24)); S.cycles.use_denoising = True; S.cycles.max_bounces = 4
os.makedirs(OUT, exist_ok=True)
if 'blend' in O: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(O['blend']))
if 'frames' in O:
    for t in O['frames'].split(','): S.frame_set(round(float(t) * F)); S.render.filepath = f'{os.path.abspath(OUT)}/{SHOT}_{float(t):05.1f}'; bpy.ops.render.render(write_still=True)
elif 'all' in O:                                     # every frame where something moves; held frames reuse the one before (film_long.hero)
    MOVE = dict(tag=[(0, 11.2)], sum=[(0, 2.1), (4.2, 7.4)], field=[(0, 4.9), (10.1, 14.2)])[SHOT]; os.makedirs(OUT, exist_ok=True); n = 0; todo = [f for a, b in MOVE for f in range(round(a * F), round(b * F) + 1)]; e8 = [f for f in todo if f % 8 == 0]
    for f in e8 + [f for f in todo if f % 8]:
        p = f'{os.path.abspath(OUT)}/f_{f:04d}.png'; n += 1
        if os.path.exists(p): continue
        S.frame_set(f); S.render.filepath = p + '.tmp.png'; bpy.ops.render.render(write_still=True); os.rename(p + '.tmp.png', p); print('FRAME', SHOT, n, len(todo), flush=True)
    open(OUT + '/done', 'w').write(str(len(todo)))
elif 'step' in O: S.frame_step = int(O['step']); S.render.filepath = os.path.abspath(OUT) + '/f_'; bpy.ops.render.render(animation=True)
