"""THE COUNTER and THE BUSINESS: photographed-looking 3D shots (Blender Cycles) on the walnut desk of the study. How-to: figures3d.md
    python3 figures3d.py paint                          wheels, and the study as the picture behind (needs club_room.py paint + blend)
    $BPY    figures3d.py render SHOT FRAMES [SCALE SPP] SHOT = counter | shop_table | shop_g | shop_u | shop_n      -> $LF/tmp/fig/SHOT/FFFFF.exr (linear)
    python3 figures3d.py develop SHOT FRAMES [OUT]      -> $LF/hero/SHOT/FFFFF.png (16 bit), at scale 2 also $LF/hero4k/SHOT/FFFFF.jpg
Metres, 50 mm lens, frame numbers = reel frame numbers. The table is z = 0."""
import sys, os, math, time
import numpy as np
LF = os.environ['LF']; T = LF + '/tmp/fig'; HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = HERE + '/../../remotion/public/fonts'
W, H, PXM = 1080, 1920, 1742 * 1.6                          # pixels a metre covers at one metre
FPS = 24000 / 1001
def frames(s): return [int(v) for p in s.split(',') for v in (range(int(p.split('-')[0]), int(p.split('-')[-1]) + 1))]
sm = lambda x, a=0., b=1.: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a))))
sm5 = lambda x, a=0., b=1.: (lambda t: t ** 3 * (t * (6 * t - 15) + 10))(min(1., max(0., (x - a) / (b - a))))
lerp = lambda a, b, p: tuple(u * (1 - p) + v * p for u, v in zip(a, b)) if isinstance(a, tuple) else a * (1 - p) + b * p
# ---------------------------------------------------------------- counter: numbers
LOCK = (140, 144, 150, 159, 166, 174); SLOTS = 13; SLOT = .0375; PITCH = .0425; RD = SLOTS * SLOT / (2 * math.pi)
SPEED = (44., 38.5, 48., 41., 50., 37.)                     # degrees a frame; one digit is 27.7: nearly one digit passes while the shutter is open
def drum(i, f):
    """angle left to go, degrees: 0 = the black bar stands in the window. Runs, brakes over the last 3.8 frames, one degree too far and back like a detent"""
    t = f - LOCK[i]; V = SPEED[i]; v0 = 3.4; B = 3.8
    if t >= 0: return -v0 / 1.9 * math.exp(-t * .9) * math.sin(1.9 * t)
    if t > -B: return v0 * -t + (V - v0) * t * t / (2 * B)
    return v0 * B + (V - v0) * B / 2 + V * (-t - B)
def running(i, f): return float(f < LOCK[i] - 3.4)          # the ring full of figures; swapped, while all is streaks, for the ring where the bar stands alone
# ---------------------------------------------------------------- textures
def paint():
    """wheel.npy: enamel ring unrolled, height = 13 slots. R while it stops: a black bar at 0, as in a file with a blacked-out figure, nothing beside it, figures from slot 3 to 10, G figures while it runs (no 1: so narrow that it reads even as a streak), B stains and wear"""
    import cv2; from PIL import Image, ImageDraw, ImageFont
    os.makedirs(T, exist_ok=True); s = 800; w = s; ft = ImageFont.truetype(FONTS + '/StudyWheel.ttf', int(s * .0300 / SLOT / .710)); r = np.random.default_rng(8)
    def ring(put):
        im = Image.new('L', (w, s * SLOTS), 0); d = ImageDraw.Draw(im)
        for k, c in put: b = ft.getbbox(c, features=['lnum']); y = k * s; [d.text((w / 2 - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2 + o), c, fill=255, font=ft, features=['lnum']) for o in ((0, s * SLOTS) if k < .5 else (0,))]
        a = np.asarray(im).astype(np.float32) / 255; h = min(1., .0290 / SLOT * s / max(1, np.ptp(np.nonzero(a.max(0))[0]))); return cv2.warpAffine(a, np.float32([[h, 0, w / 2 * (1 - h)], [0, 1, 0]]), (w, s * SLOTS), flags=cv2.INTER_AREA)
    stop = ring([(k + 3, c) for k, c in enumerate('78269246')]); run = ring([(k, c) for k, c in enumerate('5378269246583')]); n = lambda q: cv2.resize(r.standard_normal((max(2, int(s * SLOTS / q)), max(2, int(w / q)))).astype(np.float32), (w, s * SLOTS), interpolation=cv2.INTER_CUBIC)
    bw, bh = .0290 / SLOT * s, .0300 * .70 / SLOT * s; yy, xx = np.mgrid[0:s, 0:w].astype(np.float32); yy -= s / 2 - .5; xx -= w / 2 - .5; g = lambda L, q, a: a * cv2.GaussianBlur(r.standard_normal(L).astype(np.float32)[None], (0, 0), q)[0] * math.sqrt(q)      # the bar is pressed on with ink: its edges waver a little, its corners are not quite sharp
    ex = [bw / 2 + g(s, 26, 2.4) + g(s, 5, .7) for _ in range(2)]; ey = [bh / 2 + g(w, 34, 2.4) + g(w, 6, .7) for _ in range(2)]; e = np.minimum(np.minimum(ex[0][:, None] + xx, ex[1][:, None] - xx), np.minimum(ey[0][None] + yy, ey[1][None] - yy)); q = np.minimum(np.minimum(bw / 2 + xx, bw / 2 - xx) + np.minimum(bh / 2 + yy, bh / 2 - yy) - 7, e); bar = np.clip(np.minimum(e, q) + .5, 0, 1)
    stop[:s // 2] = np.maximum(stop[:s // 2], bar[s // 2:]); stop[-(s // 2):] = np.maximum(stop[-(s // 2):], bar[:s // 2])
    st = .5 + .10 * n(420) + .07 * n(110) + .03 * n(14); sp = np.zeros_like(st); [cv2.circle(sp, (int(r.integers(0, w)), int(r.integers(0, s * SLOTS))), int(r.integers(1, 3)), float(r.uniform(.2, .7)), -1, cv2.LINE_AA) for _ in range(150)]; np.save(T + '/wheel.npy', np.stack([stop, run, np.clip(st - .35 * cv2.GaussianBlur(sp, (0, 0), .8), 0, 1)], -1).astype(np.float16))
    sys.path.insert(0, HERE); import club_room as C; b = C.room(dict(lamp=.30, strip=1., city=1., win=1.)); np.save(T + '/study.npy', cv2.resize(b, (540, 960), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float16))
    v = np.load(C.OUT + '/veneer1_col.npy').astype(np.float32)[::2, ::2].mean(-1); np.save(T + '/desk.npy', np.rot90(v / v.mean()).copy().astype(np.float16))
# ---------------------------------------------------------------- Blender kit
class Kit:
    def __init__(s, spp=32, scale=1.):
        import bpy; s.b = bpy; bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = sc = bpy.context.scene; s.D = bpy.data; s.per = []
        sc.render.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(spp); y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_prefilter = 'FAST'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
        y.denoising_quality = 'BALANCED'; y.use_light_tree = False; y.max_bounces = 4; y.diffuse_bounces = 1; y.glossy_bounces = 3; y.transmission_bounces = 2; y.transparent_max_bounces = 8; y.sample_clamp_indirect = 3; y.sample_clamp_direct = 0; y.use_adaptive_sampling = True; y.adaptive_threshold = .02; y.adaptive_min_samples = 8; y.caustics_reflective = y.caustics_refractive = False; y.blur_glossy = .3
        r = sc.render; r.use_persistent_data = True; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THR', 4)); r.resolution_x, r.resolution_y = W, H; r.resolution_percentage = int(round(100 * float(scale))); sc.view_settings.view_transform = 'Raw'
        r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'; r.fps, r.fps_base = 24000, 1001; r.use_motion_blur = True; r.motion_blur_shutter = .72; q = r.motion_blur_shutter_curve; c = q.curves[0]; [setattr(c.points[i], 'location', v) for i, v in ((0, (0, 0)), (len(c.points) - 1, (1, 0)))]; [c.points.new(*v) for v in ((.28, .85), (.5, 1), (.72, .85))]; q.update(); sc.frame_start, sc.frame_end = 0, 900
        w = s.D.worlds.new('w'); sc.world = w; w.use_nodes = True; s.world = w.node_tree.nodes['Background']; s.world.inputs[0].default_value = (.35, .55, 1., 1); s.world.inputs[1].default_value = .004
        c = s.link(s.D.objects.new('cam', s.D.cameras.new('cam'))); sc.camera = c; s.cam = c; q = c.data; q.sensor_fit = 'HORIZONTAL'; q.lens = 50; q.sensor_width = 50 * W / PXM; q.clip_start = .01; q.clip_end = 100; q.dof.use_dof = True; q.dof.aperture_fstop = 2.8
    def link(s, o, parent=None):
        s.sc.collection.objects.link(o)
        if parent is not None: o.parent = parent
        return o
    def look(s, f, pos, at, focus, fstop=None, keys=True):
        """camera at reel frame f; keys on whole frames, straight in between: true motion blur"""
        from mathutils import Vector; c = s.cam; c.location = pos; d = Vector(at) - Vector(pos); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.data.dof.focus_distance = (Vector(focus) - Vector(pos)).dot(d.normalized())
        if fstop: c.data.dof.aperture_fstop = fstop
        if keys: c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f); c.data.dof.keyframe_insert('focus_distance', frame=f)
    # -- materials
    def nodes(s, name):
        m = s.D.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); return m, n, m.node_tree.links, n.new('ShaderNodeOutputMaterial')
    def img(s, name, a, repeat=False):
        h, w = a.shape[:2]; i = s.D.images.new(name, w, h, float_buffer=True, alpha=False); i.colorspace_settings.name = 'Linear Rec.709'; q = np.ones((h, w, 4), np.float32); q[..., :3] = a[::-1]; i.pixels.foreach_set(q.ravel()); i.update(); return i
    def pbr(s, name, base=(.5, .5, .5), rough=.5, metal=0., coat=0., bump=0., scale=1., stretch=(1, 1, 1), var=0., rvar=0., aniso=None, spec=.5, dist=.001, cvar=0., attr=None, detail=3.):
        """principled with the small flaws every real surface has: bump, uneven roughness, uneven colour (object coordinates in metres)"""
        m, n, l, o = s.nodes(name); p = n.new('ShaderNodeBsdfPrincipled'); I = p.inputs; I['Base Color'].default_value = (*base, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .04; I['Specular IOR Level'].default_value = spec; l.new(p.outputs[0], o.inputs[0]); m['p'] = 1
        if bump or rvar or cvar:
            c = n.new('ShaderNodeTexCoord'); q = n.new('ShaderNodeMapping'); q.inputs['Scale'].default_value = stretch; t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; l.new(c.outputs['Object'], q.inputs[0]); l.new(q.outputs[0], t.inputs['Vector'])
            if bump: b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = dist; l.new(t.outputs[0], b.inputs['Height']); l.new(b.outputs[0], I['Normal'])
            if rvar: r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = max(.02, rough - rvar); r.inputs[4].default_value = rough + rvar; l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], I['Roughness'])
        if cvar or attr:
            h = n.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value = (*base, 1); l.new(h.outputs[0], I['Base Color'])
            if cvar: r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = 1 - cvar; r.inputs[4].default_value = 1 + cvar; l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], h.inputs['Value'])
            if attr: a = n.new('ShaderNodeAttribute'); a.attribute_name = attr; l.new(a.outputs[0], h.inputs['Color'])
        if aniso: v = n.new('ShaderNodeCombineXYZ'); [setattr(v.inputs[i], 'default_value', aniso[i]) for i in range(3)]; I['Anisotropic'].default_value = .75; l.new(v.outputs[0], I['Tangent'])
        return m
    def emit(s, name, col=(1, 1, 1), st=1., sample=False):
        m, n, l, o = s.nodes(name); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = st; l.new(e.outputs[0], o.inputs[0])
        if not sample: m.cycles.emission_sampling = 'NONE'
        return m, e
    def glass(s, name, tint=(.5, .52, .55), rough=.0, k=1., sheen=0.):
        """thin sheet: tint through, fresnel mirror on top; no refraction, no noise"""
        m, n, l, o = s.nodes(name); x = n.new('ShaderNodeMixShader'); t = n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*tint, 1); g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = rough; f = n.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.5; u = n.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; u.inputs[1].default_value = k; l.new(f.outputs[0], u.inputs[0]); l.new(u.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
        if sheen:                                           # a tall window of light far behind the camera, found by the mirrored view direction: it wanders over the glass as the camera moves
            c = n.new('ShaderNodeTexCoord'); v = n.new('ShaderNodeVectorMath'); v.operation = 'DOT_PRODUCT'; v.inputs[1].default_value = (1, 0, .35); l.new(c.outputs['Reflection'], v.inputs[0]); a = x.outputs[0]
            for lo, hi, st in ((.015, .13, 1.), (.235, .33, .8)):
                r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; q = n.new('ShaderNodeMapRange'); q.inputs[1].default_value = lo; q.inputs[2].default_value = hi; l.new(v.outputs['Value'], q.inputs[0]); l.new(q.outputs[0], r.inputs[0]); e[0].position = 0.; e[0].color = (0, 0, 0, 1); e[1].position = 1.; e[1].color = (0, 0, 0, 1); z = e.new(.07); z.color = (st * sheen * .75, st * sheen * .88, st * sheen, 1); z = e.new(.40); z.color = (st * sheen * .35, st * sheen * .42, st * sheen * .5, 1)
                g = n.new('ShaderNodeEmission'); l.new(r.outputs[0], g.inputs[0]); d = n.new('ShaderNodeAddShader'); l.new(a, d.inputs[0]); l.new(g.outputs[0], d.inputs[1]); a = d.outputs[0]
            l.new(a, o.inputs[0]); m.cycles.emission_sampling = 'NONE'
        return m
    # -- shapes
    def mesh(s, name, v, f, m=None, parent=None, uv=None, smooth=False):
        me = s.D.meshes.new(name); me.from_pydata(v, [], f)
        if uv is not None: u = me.uv_layers.new(); u.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
        if smooth: me.shade_smooth()
        o = s.link(s.D.objects.new(name, me), parent); m and me.materials.append(m); return o
    def box(s, name, c, d, m, bev=0., seg=3, parent=None, rot=(0, 0, 0)):
        """centre, size; every edge gets a real bevel"""
        x, y, z = (q / 2 for q in d); v = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; o = s.mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, parent); o.location = c; o.rotation_euler = rot
        if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(d) * .45); b.segments = seg; b.limit_method = 'NONE'; o.data.shade_smooth(); q = o.modifiers.new('n', 'WEIGHTED_NORMAL'); q.keep_sharp = False
        return o
    def cyl(s, name, r, h, m, c=(0, 0, 0), rot=(0, 0, 0), n=64, bev=0., parent=None, r2=None):
        r2 = r if r2 is None else r2; b = min(bev, h * .4, r * .4); P = [(0, -h / 2), (r - b, -h / 2)] + ([(r - b + b * math.sin(a), -h / 2 + b - b * math.cos(a)) for a in np.linspace(.3, 1.57, 4)] if b else []) + ([(r2 - b + b * math.cos(a), h / 2 - b + b * math.sin(a)) for a in np.linspace(0, 1.3, 4)] if b else [(r2, h / 2)]) + [(r2 - b, h / 2), (0, h / 2)]
        return s.lathe(name, P, m, c, rot, n, parent)
    def lathe(s, name, P, m, c=(0, 0, 0), rot=(0, 0, 0), n=64, parent=None):
        v = [(r * math.cos(6.283185 * k / n), r * math.sin(6.283185 * k / n), z) for r, z in P for k in range(n)]; f = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(P) - 1) for k in range(n)]; o = s.mesh(name, v, f, m, parent, smooth=True); o.location = c; o.rotation_euler = rot; o.data.set_sharp_from_angle(angle=.7); return o
    def rrect(s, x0, x1, y0, y1, r, n=6):
        return [(cx + r * math.cos(a), cy + r * math.sin(a)) for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 1.5708), (x0 + r, y0 + r, 3.1416), (x1 - r, y0 + r, 4.7124)) for a in np.linspace(a0, a0 + 1.5708, n)]
    def plate(s, name, loops, depth, bev, m, parent=None, res=2, glyphs=()):
        """flat sheet with holes (first loop outside, the rest holes), thickness depth, rounded edges bev; drawn in x z, front to -y"""
        cu = s.D.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth / 2 - bev; cu.bevel_depth = bev; cu.bevel_resolution = res; cu.resolution_u = 8
        for L in loops: p = cu.splines.new('POLY'); p.points.add(len(L) - 1); p.points.foreach_set('co', np.array([(x, y, 0, 1) for x, y in L], np.float32).ravel()); p.use_cyclic_u = True
        o = s.link(s.D.objects.new(name, cu), parent); o.rotation_euler = (math.pi / 2, 0, 0); m and cu.materials.append(m); return o
    def glyph(s, text, size, font='Boardroom-Black.otf'):
        """outlines of a letter as closed loops (x, y), centred"""
        t = s.D.curves.new('t', 'FONT'); t.body = text; t.font = s.D.fonts.load(FONTS + '/' + font, check_existing=True); t.size = size; t.resolution_u = 6; o = s.link(s.D.objects.new('t', t)); s.b.context.view_layer.update(); me = o.to_mesh() ; e = {}
        from collections import defaultdict; cnt = defaultdict(int); V = [v.co[:2] for v in me.vertices]
        for p in me.polygons:
            for a, b in p.edge_keys: cnt[(a, b)] += 1
        adj = defaultdict(list); [(adj[a].append(b), adj[b].append(a)) for (a, b), c in cnt.items() if c == 1]; seen = set(); L = []
        for a in list(adj):
            if a in seen: continue
            q = [a]; seen.add(a)
            while True:
                nx = [b for b in adj[q[-1]] if b not in seen]
                if not nx: break
                q.append(nx[0]); seen.add(nx[0])
            L.append([tuple(V[i]) for i in q])
        o.to_mesh_clear(); s.D.objects.remove(o); P = np.concatenate([np.array(q) for q in L]); c = (P.max(0) + P.min(0)) / 2; return [[(x - c[0], y - c[1]) for x, y in q] for q in L]
    # -- light
    def area(s, pos, at, sx, sy, e, col=(1, 1, 1), glossy=True, spread=180, only=False):
        """one lamp, never seen itself; only = it lights the figure, not the table"""
        from mathutils import Vector; a = s.D.lights.new('a', 'AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y, a.energy, a.color = sx, sy, e, col; a.spread = math.radians(spread); o = s.link(s.D.objects.new('a', a)); o.location = pos; o.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = glossy
        if only: c = 'only' if only is True else only; c = s.D.collections.get(c) or s.D.collections.new(c); o.light_linking.receiver_collection = c
        return o
    def card(s, pos, at, sx, sy, st, col=(1, 1, 1), power=1.6):
        """soft box as an object with a gradient: only seen in reflections"""
        m, n, l, o = s.nodes('card'); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); c = n.new('ShaderNodeTexCoord'); x = n.new('ShaderNodeSeparateXYZ'); g = n.new('ShaderNodeMath'); g.operation = 'POWER'; g.inputs[1].default_value = power; k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = st; l.new(c.outputs['UV'], x.inputs[0]); l.new(x.outputs[1], g.inputs[0]); l.new(g.outputs[0], k.inputs[0]); l.new(k.outputs[0], e.inputs[1]); l.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
        from mathutils import Vector; q = s.mesh('card', [(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); q.location = pos; q.rotation_euler = (Vector(at) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); q.visible_camera = q.visible_shadow = q.visible_diffuse = False; return q
    def only(s, root, name='only', which=('',)):
        c = s.D.collections.get(name) or s.D.collections.new(name); [c.objects.link(o) for o in root.children_recursive if o.name not in c.objects and not o.name.startswith('pane') and o.name.startswith(which)]
    def study(s, y, z, w, st=1., x=0., cam=True):
        """the study out of club_room.py as a picture behind the desk"""
        m, n, l, o = s.nodes('study'); e = n.new('ShaderNodeEmission'); e.inputs[1].default_value = st; t = n.new('ShaderNodeTexImage'); t.extension = 'MIRROR'; t.interpolation = 'Cubic'; t.image = s.img('study', np.load(T + '/study.npy').astype(np.float32)); u = n.new('ShaderNodeTexCoord'); l.new(u.outputs['UV'], t.inputs[0]); l.new(t.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
        X, h = w * 1.5, w * 960 / 540; p = s.mesh('study', [(x - X, y, z - h / 2), (x + X, y, z - h / 2), (x + X, y, z + h / 2), (x - X, y, z + h / 2)], [(0, 1, 2, 3)], m, uv=[(-1, 0), (2, 0), (2, 1), (-1, 1)]); p.visible_shadow = False; p.visible_camera = cam; return e.inputs[1]
    def desk(s, y0=-1.5, y1=.95, x=1.6, rough=.09, spec=.30):
        """nearly black walnut, polished by hand: grain from side to side, a mirror that is not quite even"""
        m, n, l, o = s.nodes('desk'); p = n.new('ShaderNodeBsdfPrincipled'); I = p.inputs; I['Specular IOR Level'].default_value = spec; l.new(p.outputs[0], o.inputs[0]); c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = (1 / 1.8, 1 / .9, 1); l.new(c.outputs['Object'], g.inputs[0]); t = n.new('ShaderNodeTexImage'); t.image = s.img('grain', np.repeat(np.load(T + '/desk.npy').astype(np.float32)[..., None], 3, -1)); t.extension = 'MIRROR'; l.new(g.outputs[0], t.inputs[0]); q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1.; A = [a for a in q.inputs if a.type == 'RGBA']; A[0].default_value = (.0046, .0032, .0027, 1); l.new(t.outputs[0], A[1]); l.new([a for a in q.outputs if a.type == 'RGBA'][0], I['Base Color'])
        w = n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 11; w.inputs['Detail'].default_value = 6; l.new(c.outputs['Object'], w.inputs['Vector']); r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .35, .7, rough * .75, rough * 1.6; l.new(w.outputs[0], r.inputs[0]); l.new(r.outputs[0], I['Roughness']); b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .12; b.inputs['Distance'].default_value = .0002; l.new(t.outputs[0], b.inputs['Height']); l.new(b.outputs[0], I['Normal'])
        return s.box('table', (0, (y0 + y1) / 2, -.015), (2 * x, y1 - y0, .03), m, .003)
    def dust(s, n, x, y, r=(.00004, .00013), seed=3, z=0.):
        """real grains and a few fibres lying on the lacquer"""
        g = np.random.default_rng(seed); V, F = [], []
        for _ in range(n):
            a, b = g.uniform(*x), g.uniform(*y); q = g.uniform(*r) * (1 + 2 * (g.random() < .04)); k = len(V)
            for i in range(5): t = i * 1.2566 + g.uniform(-.3, .3); V.append((a + q * math.cos(t) * g.uniform(.6, 1.3), b + q * math.sin(t), z + q * .25))
            V.append((a, b, z + q)); F += [(k + i, k + (i + 1) % 5, k + 5) for i in range(5)]
        o = s.mesh('dust', V, F, s.pbr('dust', (.32, .33, .35), .9)); o.visible_shadow = False; return o
    def join(s, objs, name):
        """many still parts -> one mesh: the ray tracer walks one tree instead of a thousand"""
        b = s.b; bpy_ = b.ops.object; b.context.view_layer.update(); [o.select_set(False) for o in b.context.selected_objects]; [o.select_set(True) for o in objs]; b.context.view_layer.objects.active = objs[0]; bpy_.convert(target='MESH'); bpy_.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy_.transform_apply(location=True, rotation=True, scale=True); bpy_.join(); o = b.context.view_layer.objects.active; o.name = name; o.select_set(False); return o
    def render(s, shot, fr, update=None):
        d = f'{T}/{shot}' + os.environ.get('TAG', ''); os.makedirs(d, exist_ok=True)
        for f in fr:
            p = f'{d}/{f:05d}.exr'
            if os.path.exists(p) and not os.environ.get('FORCE'): continue
            s.sc.frame_set(f); update and update(f); s.sc.render.filepath = p + '.part'; s.sc.render.use_file_extension = False; t = time.time(); s.b.ops.render.render(write_still=True); os.replace(p + '.part', p); print(f'{shot} {f} {time.time() - t:.1f} s', flush=True)
# ---------------------------------------------------------------- 1 the counter
SWEEP = float(os.environ.get('SWEEP', 2.2)); STUDY = float(os.environ.get('STUDY', .55))
CW, CH, CD, FOOT, ROW = .420, .172, .176, .006, .092        # width, height, depth, feet, height of the row of windows
CAM = ((135, .240, -.093), (140, .289, -.093), (144, .334, -.075), (150, .417, -.052), (159, .581, -.026), (166, .751, -.010), (175, .920, 0.))      # frame, distance to the wheels, side
def counter_cam(f):
    """even in the logarithm of the distance, brakes into 175; side the same way -> (distance, x, height over the row, aperture)"""
    F = np.array([c[0] for c in CAM], float); q = np.log([c[1] for c in CAM]); f = float(f); g = f if f < 175 else 175.
    if f < 135: d = q[0] + (f - 135) * (q[1] - q[0]) / 5; x = CAM[0][2]
    else:                                                   # smooth curve through the places (monotone cubic)
        def pch(y):
            h = np.diff(F); m = np.diff(y) / h; s = np.zeros(len(F)); s[1:-1] = np.where(m[:-1] * m[1:] > 0, 2 / (1 / np.where(m[:-1] == 0, 1e-9, m[:-1]) + 1 / np.where(m[1:] == 0, 1e-9, m[1:])), 0); s[0] = m[0]; s[-1] = 0; i = min(len(F) - 2, max(0, int(np.searchsorted(F, g, 'right')) - 1)); t = (g - F[i]) / h[i]; return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * s[i] + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * s[i + 1]
        d = pch(q); x = pch(np.array([c[2] for c in CAM]))
    p = min(1., max(0., (d - math.log(.24)) / math.log(.92 / .24))); return math.exp(d), x, .02 + .09 * p, 11. * (4 / 11.) ** p
def counter_build(k):
    """a counting work as a maker of vault locks would build it: blackened steel, brushed, every edge polished bright; six enamel wheels with cut figures; no light in it. Front on y = 0"""
    root = k.link(k.D.objects.new('counter', None)); z0 = FOOT + CH / 2
    def steel(name, base, edge, rough, brush=(.010, 1, 1)):  # brushed face; where the surface turns away from the front the blackening is polished off
        m, n, l, o = k.nodes(name); c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = brush; l.new(c.outputs['Object'], g.inputs[0]); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1900; t.inputs['Detail'].default_value = 5; l.new(g.outputs[0], t.inputs['Vector']); w = n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 24; w.inputs['Detail'].default_value = 5; l.new(c.outputs['Object'], w.inputs['Vector']); b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .42; b.inputs['Distance'].default_value = .0001; l.new(t.outputs[0], b.inputs['Height']); S = []
        for col, ro, an in ((base, rough, .72), (edge, .17, 0.)):
            p = n.new('ShaderNodeBsdfPrincipled'); I = p.inputs; I['Metallic'].default_value = 1.; I['Base Color'].default_value = (*col, 1); r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .3, .7, ro * .93, ro * 1.08; l.new(w.outputs[0], r.inputs[0]); l.new(r.outputs[0], I['Roughness']); I['Anisotropic'].default_value = an
            if an: v = n.new('ShaderNodeCombineXYZ'); v.inputs[2].default_value = 1; l.new(v.outputs[0], I['Tangent']); l.new(b.outputs[0], I['Normal']); hb = n.new('ShaderNodeMapRange'); hb.inputs[1].default_value, hb.inputs[2].default_value, hb.inputs[3].default_value, hb.inputs[4].default_value = .34, .66, .66, 1.24; l.new(t.outputs[0], hb.inputs[0]); hv = n.new('ShaderNodeHueSaturation'); hv.inputs['Color'].default_value = (*col, 1); l.new(hb.outputs[0], hv.inputs['Value']); l.new(hv.outputs[0], I['Base Color'])      # the brushing in the colour too: there the denoiser sees it and leaves it alone
            S.append(p.outputs[0])
        q = n.new('ShaderNodeNewGeometry'); d = n.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = (0, -1, 0); l.new(q.outputs['Normal'], d.inputs[0]); f = n.new('ShaderNodeMapRange'); f.inputs[1].default_value, f.inputs[2].default_value = .55, .97; f.inputs[3].default_value, f.inputs[4].default_value = 1, 0; l.new(d.outputs['Value'], f.inputs[0]); x = n.new('ShaderNodeMixShader'); l.new(f.outputs[0], x.inputs[0]); l.new(S[0], x.inputs[1]); l.new(S[1], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m
    face = steel('blued', (.070, .071, .077), (.50, .50, .51), .30); frame = steel('polished', (.30, .30, .31), (.50, .50, .51), .20); body = k.pbr('body', (.045, .046, .050), .38, 1., bump=.16, scale=1500, stretch=(.012, 1, 1), rvar=.08, aniso=(1, 0, 0), dist=.0002, detail=4); black = k.pbr('black', (.004, .004, .0045), .55); rim = k.pbr('rim', (.34, .34, .35), .24, 1., rvar=.05); screw = k.pbr('screw', (.09, .095, .11), .16, 1., rvar=.04)
    ivory = k.pbr('ivory', (.80, .765, .69), .24, coat=.5, cvar=.05, bump=.05, scale=900, dist=.0001)
    pw, wh, gap, dz = .0372, .0560, .013, .040; tot = dz + 6 * PITCH + gap; x0 = -tot / 2; X = [x0 + dz + PITCH * (i + .5) + (gap if i > 2 else 0) for i in range(6)]; xs = x0 + dz / 2 - .0022; xc = x0 + dz + 3 * PITCH + gap / 2; dr = ROW - z0
    at = lambda L, x, z: [(a + x, b + z) for a, b in L]; win = [at(k.rrect(-pw / 2 - .0012, pw / 2 + .0012, -wh / 2 - .0012, wh / 2 + .0012, .0030, 7), x, dr) for x in X]; S = [at(L, xs, dr) for L in k.glyph('$', .0375, 'StudyWheel.ttf')]; C = [at(L, xc, dr - .0150) for L in k.glyph(',', .040, 'StudyWheel.ttf')]
    pl = k.plate('face', [k.rrect(-CW / 2, CW / 2, -CH / 2, CH / 2, .007, 8)] + win + S + C, .0050, .0006, face, root, 4); pl.location = (0, .0023, z0)
    sh = k.plate('shell', [k.rrect(-CW / 2 + .0008, CW / 2 - .0008, -CH / 2 + .0008, CH / 2 - .0008, .0065, 8), k.rrect(-CW / 2 + .006, CW / 2 - .006, -CH / 2 + .006, CH / 2 - .006, .003, 6)], CD - .008, .0012, body, root, 3); sh.location = (0, .0058 + (CD - .008) / 2, z0); k.box('rear', (0, CD - .012, z0), (CW - .013, .004, CH - .013), black, 0, parent=root)
    for x in X:                                             # a polished frame round every window, set in, standing a hair proud
        q = k.plate('frame', [k.rrect(-pw / 2 - .0011, pw / 2 + .0011, -wh / 2 - .0011, wh / 2 + .0011, .0029, 7), k.rrect(-pw / 2 + .0004, pw / 2 - .0004, -wh / 2 + .0004, wh / 2 - .0004, .0016, 7)], .0058, .00045, frame, root, 4); q.location = (x, .0021, ROW)
    for z in (ROW + .0455, ROW - .0455): k.box('line', (0, -.00021, z), (CW - .034, .0001, .00055), black, 0, parent=root); k.box('lip', (0, -.00022, z - .00036), (CW - .034, .0001, .00014), rim, 0, parent=root)      # an engraved line above and below the row
    for sx in (-1, 1):                                      # four slotted screws, blued black
        for sz in (-1, 1):
            c = (sx * .1660, -.0002, z0 + sz * .0745); k.cyl('screw', .0036, .0016, screw, (c[0], -.0006, c[2]), (math.pi / 2, 0, 0), 64, .0004, root); k.box('slot', (c[0], -.00143, c[2]), (.0062, .0001, .0007), black, 0, parent=root, rot=(0, .5 * sx * sz + .2, 0)); k.cyl('seat', .0042, .0002, black, (c[0], -.00022, c[2]), (math.pi / 2, 0, 0), 64, 0, root)
        for y in (.022, CD - .022): k.cyl('foot', .011, FOOT + .002, k.D.materials.get('rubber') or k.pbr('rubber', (.012, .012, .013), .8), (sx * (CW / 2 - .03), y, (FOOT + .002) / 2), bev=.001, parent=root)
    [k.mesh('inlay', [(x - r, .0004, z - q), (x + r, .0004, z - q), (x + r, .0004, z + q), (x - r, .0004, z + q)], [(0, 1, 2, 3)], ivory, root) for x, z, r, q in ((xs, ROW, .0165, .026), (xc, ROW - .0150, .0062, .012))]
    # wheels: ivory enamel, the figures cut in and filled with black
    tex = k.img('wheel', np.load(T + '/wheel.npy').astype(np.float32)); D_, L_ = [], []; n = 208; dw = .0350; cy = .0070 + RD
    for i, x in enumerate(X):
        m, N, l, o = k.nodes(f'wheel{i}'); p = N.new('ShaderNodeBsdfPrincipled'); I = p.inputs; I['Roughness'].default_value = .22; I['Coat Weight'].default_value = .5; I['Coat Roughness'].default_value = .05; l.new(p.outputs[0], o.inputs[0]); t = N.new('ShaderNodeTexImage'); t.image = tex; t.interpolation = 'Cubic'; c = N.new('ShaderNodeSeparateColor'); l.new(t.outputs[0], c.inputs[0]); ru = N.new('ShaderNodeValue'); fig = N.new('ShaderNodeMix'); fig.data_type = 'FLOAT'; l.new(ru.outputs[0], fig.inputs[0]); l.new(c.outputs[0], fig.inputs[2]); l.new(c.outputs[1], fig.inputs[3])
        h = N.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value = (.80, .765, .69, 1); r = N.new('ShaderNodeMapRange'); r.inputs[3].default_value, r.inputs[4].default_value = .86, 1.10; l.new(c.outputs[2], r.inputs[0]); l.new(r.outputs[0], h.inputs['Value']); q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; A = [a for a in q.inputs if a.type == 'RGBA']; l.new(fig.outputs[0], q.inputs[0]); l.new(h.outputs[0], A[0]); A[1].default_value = (.012, .0115, .011, 1); l.new([a for a in q.outputs if a.type == 'RGBA'][0], I['Base Color'])
        b = N.new('ShaderNodeBump'); b.invert = True; b.inputs['Strength'].default_value = 1.; b.inputs['Distance'].default_value = .00035; l.new(fig.outputs[0], b.inputs['Height']); l.new(b.outputs[0], I['Normal']); d = N.new('ShaderNodeMapRange'); d.inputs[3].default_value, d.inputs[4].default_value = .5, .12; l.new(fig.outputs[0], d.inputs[0]); l.new(d.outputs[0], I['Specular IOR Level']); l.new(d.outputs[0], I['Coat Weight'])      # the ink is duller than the enamel
        v, F, uv = [], [], []
        for j in range(n): t_ = 6.283185 * j / n; v += [(-dw / 2, -RD * math.cos(t_), RD * math.sin(t_)), (dw / 2, -RD * math.cos(t_), RD * math.sin(t_))]
        for j in range(n): q_ = (j + 1) % n; F.append((2 * j, 2 * j + 1, 2 * q_ + 1, 2 * q_)); u0, u1 = j / n, (j + 1) / n; e = (.5 - .5 * dw / SLOT, .5 + .5 * dw / SLOT); uv += [(e[0], u0), (e[1], u0), (e[1], u1), (e[0], u1)]
        o_ = k.mesh(f'wheel{i}', v, F, m, root, uv, True); o_.location = (x, cy, ROW); D_.append(o_); L_.append(ru.outputs[0])
        for sx in (-1, 1): k.lathe('rim', [(RD - .008, -.0004), (RD + .0001, -.0004), (RD + .0004, -.0002), (RD + .0004, .0002), (RD + .0001, .0004), (RD - .008, .0004)], rim, (x + sx * (dw / 2 + .0004), cy, ROW), (0, math.pi / 2, 0), 160, root)
        k.box('dark', (x + PITCH / 2, cy - .01, ROW), (.0006, 2 * RD - .02, .11), black, 0, parent=root)
    return root, D_, L_
def counter_anim(k, D_, f0, f1):
    for i, o in enumerate(D_):
        for j in range(2 * f0, 2 * f1 + 1): o.rotation_euler = (math.radians(drum(i, j / 2)), 0, 0); o.keyframe_insert('rotation_euler', frame=j / 2)
def counter(fr, scale, spp):
    """level camera, shifted lens: the row of windows stands at y 860 of the picture all the time"""
    k = Kit(spp, scale); k.sc.cycles.sample_clamp_indirect = .25; k.sc.render.motion_blur_shutter = .60; k.desk(-1.6, .75); root, D_, L_ = counter_build(k); counter_anim(k, D_, 126, 184); k.dust(1500, (-.3, .3), (-.40, .25)); k.study(6.5, 1.55, 3.9, STUDY); warm, cold = (1., .89, .77), (.60, .78, 1.)
    k.area((-.33, -.62, .36), (-.02, 0, ROW), .17, .065, 7.0, warm)                                # the lamp, front left, above
    k.area((-.70, -.30, .135), (0, 0, .09), .06, .30, 1.0, warm, only=True)                         # its light come back from the left: draws along the brushing
    sw = k.area((0, -1.05, .17), (0, 0, .10), .075, .42, SWEEP, warm, only='plate')                     # the lamp once more, only as its streak on the brushed plate: one slow way from the right to the left while the camera goes back
    k.area((.10, .50, .62), (0, .04, .16), 1.1, .13, 3.6, cold, only=True); k.area((.62, -.42, .30), (.1, 0, .10), .05, .5, .12, cold, only=True); k.only(root); k.only(root, 'plate', ('face', 'frame', 'lip', 'screw'))      # the window behind: a cold line on the upper edge
    k.world.inputs[1].default_value = .006
    for f in range(128, 184):
        d, x, h, N_ = counter_cam(f); y = -(d - .0070); k.look(f, (x, y, ROW + h), (x, y + 1, ROW + h), (x, .0070, ROW), N_); q = k.cam.data; q.shift_y = -(960 + PXM * h / d - 860) / W; q.keyframe_insert('shift_y', frame=f); q.dof.keyframe_insert('aperture_fstop', frame=f)
        u = lerp(.42, -.27, sm(f, 133, 179)); X = x + u * W / PXM * d; sw.location.x = (X * (1.05 + d) - x * 1.05) / d; sw.keyframe_insert('location', frame=f)      # where on the plate the eye sees it: u = place in the picture
    def up(f): [setattr(v, 'default_value', running(i, f)) for i, v in enumerate(L_)]
    k.render('counter', fr, up)
# ---------------------------------------------------------------- 2 the business: a high-street shop as an architectural model, about 1 : 50, front on y = 0, door in the middle
MM = .001; SZ = 5.                                          # millimetres of the model; height of the pavement
def bricks(k, name, openings, x0, x1, z0, z1, m, seed=1, bw=4.4, bh=1.42, gap=.24):
    """real single bricks with worn edges, running bond, cut at the openings; wall in the x z plane, face at y = 0"""
    r = np.random.default_rng(seed); V, F, C = [], [], []; row = 0; z = z0
    cols = np.array([(.30, .105, .060), (.25, .085, .052), (.34, .135, .080), (.20, .070, .048), (.28, .120, .085), (.155, .062, .050)]) * (.45 * .8, .45, .45)
    while z + bh <= z1 + .3:
        sp = [(x0, x1)]
        for a, b, c, d in openings:
            if z + bh * .6 > c and z + bh * .4 < d: sp = [q for u, v in sp for q in ((u, min(v, a)), (max(u, b), v)) if q[1] - q[0] > .3]
        for u, v in sp:
            g = math.floor((u - x0) / (bw + gap)) - 1; x = x0 + (g + (.5 if row % 2 else 0)) * (bw + gap)
            while x < v:
                a, b = max(x, u), min(x + bw, v); x += bw + gap
                if b - a < .5: continue
                j = r.normal(0, .035, 3); e = r.uniform(.07, .16); y = r.normal(0, .05); n = len(V)
                for q, yy in ((0, y + e), (e, y)): V += [(a + q + j[0], yy, z + q), (b - q + j[0], yy, z + q + j[1]), (b - q + j[0], yy, z + bh - q + j[1]), (a + q + j[0], yy, z + bh - q)]
                V += [(a + j[0], 1.2, z), (b + j[0], 1.2, z), (b + j[0], 1.2, z + bh), (a + j[0], 1.2, z + bh)]
                f = [(n + 4, n + 5, n + 6, n + 7)] + [(n + i, n + (i + 1) % 4, n + 4 + (i + 1) % 4, n + 4 + i) for i in range(4)] + [(n + 8 + i, n + 8 + (i + 1) % 4, n + (i + 1) % 4, n + i) for i in range(4)]; F += f
                c = cols[r.choice(6, p=(.26, .22, .16, .14, .14, .08))] * r.uniform(.72, 1.18); C += [(*c, 1)] * 12
        z += bh + gap; row += 1
    o = k.mesh(name, [tuple(q * MM for q in v) for v in V], F, m); a = o.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array(C, np.float32).ravel()); return o
def shop_build(k, door=25.):
    """returns the root and the lamps"""
    D = k.D; r = np.random.default_rng(7); root = k.link(D.objects.new('shop', None)); had = set(D.objects)
    paint_ = k.pbr('paint', (.010, .010, .011), .30, bump=.10, scale=1400, rvar=.06, cvar=.06, dist=.0002); paint2 = k.pbr('paint2', (.55, .51, .43), .42, bump=.10, scale=700, cvar=.08, dist=.0002)
    stone = k.pbr('stone', (.30, .29, .27), .86, bump=.8, scale=1500, cvar=.26, dist=.0003, detail=9); brick = k.pbr('brick', (.3, .1, .06), .88, bump=.5, scale=1600, attr='col', dist=.0002, detail=5); mortar = k.pbr('mortar', (.27, .25, .22), .95, bump=.5, scale=1500, dist=.0002)
    lead = k.pbr('lead', (.10, .105, .115), .5, .7, bump=.3, scale=400, rvar=.12); steel = k.pbr('st', (.5, .5, .52), .25, 1.); wood = k.pbr('wood', (.17, .085, .040), .45, bump=.2, scale=260, stretch=(.15, 1, 1), cvar=.3, dist=.0002); plaster = k.pbr('plaster', (.60, .50, .38), .8, bump=.2, scale=300); shade = k.pbr('shade', (.012, .016, .015), .3, .3); bulb, _ = k.emit('bulb', (1., .66, .34), 26.); black = k.pbr('blk', (.01, .01, .01), .7)
    def B(n, x0, x1, y0, y1, z0, z1, m, b=.18, rot=(0, 0, 0)): return k.box(n, ((x0 + x1) / 2 * MM, (y0 + y1) / 2 * MM, (z0 + z1) / 2 * MM), ((x1 - x0) * MM, (y1 - y0) * MM, (z1 - z0) * MM), m, b * MM, 2, rot=rot)
    def mould(n, P, x0, x1, m):                             # a profile (y, z) drawn along x, returned at both ends
        q = len(P); V = [(x * MM, y * MM, z * MM) for x in (x0, x1) for y, z in P]; o = k.mesh(n, V, [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)] + [tuple(range(q))[::-1], tuple(range(q, 2 * q))], m); b = o.modifiers.new('b', 'BEVEL'); b.width = .14 * MM; b.segments = 2; b.limit_method = 'ANGLE'; return o
    def pane(x0, x1, z0, z1, y, g=[0], rot=0.):             # every pane sits a hair differently in its frame, so the reflections break
        g[0] += 1; o = k.mesh('glass', [((x0 - x1) / 2 * MM, 0, (z0 - z1) / 2 * MM), ((x1 - x0) / 2 * MM, 0, (z0 - z1) / 2 * MM), ((x1 - x0) / 2 * MM, 0, (z1 - z0) / 2 * MM), ((x0 - x1) / 2 * MM, 0, (z1 - z0) / 2 * MM)], [(0, 1, 2, 3)], D.materials.get('pane') or k.glass('pane', (.93, .95, .93), .004)); o.location = ((x0 + x1) / 2 * MM, y * MM, (z0 + z1) / 2 * MM); o.rotation_euler = (r.normal(0, .006), 0, rot + r.normal(0, .008)); return o
    HW = 56.; G0 = SZ                                       # half width; ground
    # the ground it stands on: dark steel plate, kerb, single paving slabs, a step
    B('plate', -72, 72, -34, 92, 0, 2.2, k.pbr('base', (.05, .052, .056), .3, 1., rvar=.08, bump=.1, scale=500), .5); B('bed', -70.5, 70.5, -32.5, 90.5, 2.2, 4.3, mortar, .3)
    x = -70.4
    while x < 70: q = min(r.uniform(15, 18), 70.4 - x); B('kerb', x + .1, x + q - .1, -32.4, -29.2, 2.3, 4.9 + r.normal(0, .04), stone, .35); x += q
    pav = [k.pbr(f'pav{i}', tuple(np.array((.235, .230, .222)) * v), .72, bump=.4, scale=700, cvar=.14, rvar=.1, dist=.0003, detail=6) for i, v in enumerate((.8, 1., 1.16))]
    for j in range(4):
        x = -70.4 - r.uniform(0, 8)
        while x < 70.4:
            q = r.uniform(11, 16); a, b = max(x, -70.4) + .12, min(x + q, 70.4) - .12
            if b - a > 1: B('slab', a, b, -29 + j * 7.25 + .12, -29 + (j + 1) * 7.25 - .12, 3.6, G0 + r.normal(0, .06), pav[r.integers(3)], .22, (r.normal(0, .004), r.normal(0, .003), 0))
            x += q
    B('step', -9.6, 9.6, -2.2, 14, G0, G0 + 1.1, stone, .3)
    # shop front, painted timber: pilasters, stall risers with panels, glazing bars, recessed door
    for s in (-1, 1):
        x = s * 52.2; B('pl', x - 4.2, x + 4.2, -3.4, 4, G0, G0 + 6.5, paint_, .3); B('pi', x - 3.5, x + 3.5, -2.4, 4, G0 + 6.5, G0 + 45, paint_, .2)
        for a, b in ((x - 2.5, x - 2.0), (x + 2.0, x + 2.5)): B('pp', a, b, -2.9, -2.2, G0 + 9, G0 + 41, paint_, .12)
        for a, b in ((G0 + 9, G0 + 9.5), (G0 + 40.5, G0 + 41)): B('pp', x - 2.5, x + 2.5, -2.9, -2.2, a, b, paint_, .12)
        B('cap', x - 4.1, x + 4.1, -3.3, 4, G0 + 45, G0 + 46.4, paint_, .25); mould('corb', [(4, 0), (-3, 0), (-3.4, 2.2), (-5.0, 5), (-6.2, 8.6), (-6.4, 11.4), (4, 11.4)], x - 3.4, x + 3.4, paint_).location.z = (G0 + 46.4) * MM
    zr, zt, zh = G0 + 10.5, G0 + 36.5, G0 + 45.2            # riser, transom, head
    for s in (-1, 1):
        a, b = sorted((s * 14.2, s * 48.7)); B('rise', a, b, 0, 3.5, G0, zr - 1.2, paint_, .2); B('sill', a - .4, b + .4, -1.4, 4, zr - 1.2, zr, paint_, .25)
        for u0, u1 in ((a + 1.6, (a + b) / 2 - .8), ((a + b) / 2 + .8, b - 1.6)): B('pan', u0, u1, -.55, .4, G0 + 2.0, zr - 2.8, paint_, .3); B('pan2', u0 + 1.3, u1 - 1.3, -.95, 0, G0 + 3.2, zr - 4.0, paint_, .3)
        for u in (a + .7, b - .7): B('jamb', u - .7, u + .7, -.4, 2.6, zr, zh, paint_, .18)
        B('tran', a, b, -.6, 2.6, zt - .5, zt + .5, paint_, .18); B('head', a, b, -.4, 2.6, zh - .9, zh + 1.4, paint_, .18)
        for i in (1, 2): u = a + (b - a) * i / 3; B('bar', u - .35, u + .35, -.1, 1.8, zr, zt, paint_, .12)
        for i in range(1, 6): u = a + (b - a) * i / 6; B('bar', u - .25, u + .25, 0, 1.6, zt + .5, zh - .9, paint_, .1)
        for i in range(3): pane(a + (b - a) * i / 3 + .2, a + (b - a) * (i + 1) / 3 - .2, zr, zt, 1.1)
        for i in range(6): pane(a + (b - a) * i / 6 + .2, a + (b - a) * (i + 1) / 6 - .2, zt + .5, zh - .9, 1.1)
        # the glass returns to the door
        c = math.atan2(13., -s * 5.2); L = math.hypot(13., 5.2); mx, my = s * 11.6, 7.
        for z0, z1, w in ((G0 + 1, zr - 1.2, 2.), (zr - 1.2, zr, 2.6), (zt - .5, zt + .5, 1.6), (zh - .9, zh + 1.4, 1.6)): k.box('ret', (mx * MM, my * MM, (z0 + z1) / 2 * MM), (L * MM, w * MM, (z1 - z0) * MM), paint_, .18 * MM, 2, rot=(0, 0, c))
        for z0, z1 in ((zr, zt), (zt, zh)): pane(mx - L / 2, mx + L / 2, z0, z1, my, rot=c)
        B('dj', s * 9. - .8, s * 9. + .8, 12.6, 15, G0 + 1, zh, paint_, .18)
    B('dl', -8.4, 8.4, 13, 14.6, zt - .4, zt + .6, paint_, .15); pane(-8.2, 8.2, zt + .6, zh - .6, 13.8); B('ceil', -14.4, 14.4, -.2, 15, zh, zh + 1.4, paint2, .1)
    # the door, a little open
    dr = k.link(D.objects.new('door', None)); dr.location = (-8.1 * MM, 14 * MM, 0); dr.rotation_euler[2] = math.radians(door); dz = G0 + 1.3; dh = zt - .6 - dz
    P = [k.box('d', (x * MM, 0, z * MM), (w * MM, 1.3 * MM, h * MM), paint_, .16 * MM, 2, parent=dr) for x, z, w, h in ((1.1, dz + dh / 2, 2.2, dh), (15.1, dz + dh / 2, 2.2, dh), (8.1, dz + 1.8, 12, 3.6), (8.1, dz + 11.4, 12, 1.8), (8.1, dz + dh - 1.1, 12, 2.2))] + [k.box('dp', (8.1 * MM, 0, (dz + 7) * MM), (11.8 * MM, .6 * MM, 7.4 * MM), paint_, .1 * MM, 2, parent=dr), k.box('dp', (8.1 * MM, 0, (dz + 7) * MM), (8.6 * MM, 1.2 * MM, 4.6 * MM), paint_, .25 * MM, 2, parent=dr), k.box('push', (15.1 * MM, -1. * MM, (dz + 14.5) * MM), (.7 * MM, .6 * MM, 4.5 * MM), steel, .2 * MM, 3, parent=dr), k.box('slot', (8.1 * MM, -.7 * MM, (dz + 11.4) * MM), (3.4 * MM, .2 * MM, .9 * MM), steel, .08 * MM, 2, parent=dr)]
    g = pane(2.2, 14, dz + 12.3, dz + dh - 2.2, 0); g.parent = dr
    for u0, u1, v0, v1 in ((-9., -7.9, G0 + 1.1, zt), (7.9, 9., G0 + 1.1, zt), (-8, 8, zt - 1.6, zt)): B('stop', u0, u1, 14.8, 15.6, v0, v1, paint_, .1)      # the rebate the door shuts against
    # fascia without a name, cornice, three small lamps over it
    zf = zh + 1.4; B('fas', -48.8, 48.8, -1.2, 4, zf, zf + 10.6, paint_, .15); [B('fm', -48.6, 48.6, -1.9, -1., a, a + .6, paint_, .15) for a in (zf + .4, zf + 9.4)]
    zc = zf + 10.6; mould('corn', [(4, 0), (-2.2, 0), (-2.8, .9), (-4.6, 1.7), (-6.4, 1.9), (-6.6, 3.2), (-7.4, 3.5), (-7.4, 4.1), (4, 5.6)], -57.5, 57.5, paint_).location.z = zc * MM; B('flash', -57.4, 57.4, -7.2, 1, zc + 4.2, zc + 4.7, lead, .1, (.13, 0, 0)).location.z += .3 * MM
    lamps = []
    for x in (-32, 0, 32):
        cu = D.curves.new('arm', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .22 * MM; cu.bevel_resolution = 3; p = cu.splines.new('POLY'); A = [(-1.4, zf + 8.4)] + [(-5.4 - 3.4 * math.sin(t), zf + 8.9 + 1.6 - 1.6 * math.cos(t) * 1.) for t in np.linspace(0, 2.6, 12)]; p.points.add(len(A) - 1); [setattr(p.points[i], 'co', (x * MM, y * MM, z * MM, 1)) for i, (y, z) in enumerate(A)]; k.link(D.objects.new('arm', cu)); cu.materials.append(shade)
        c = (x * MM, (A[-1][0] + .2) * MM, (A[-1][1] - .8) * MM); k.lathe('sh', [(.25 * MM, 1.0 * MM), (.55 * MM, .9 * MM), (.8 * MM, .2 * MM), (1.9 * MM, -.8 * MM), (1.75 * MM, -.8 * MM), (.6 * MM, .1 * MM)], shade, c, (.45, 0, 0), 32); k.cyl('bu', .6 * MM, .8 * MM, bulb, (c[0], c[1] + .1 * MM, c[2] - .5 * MM), n=16)
        l = D.lights.new('sp', 'SPOT'); l.energy = .034; l.color = (1., .72, .46); l.spot_size = 1.9; l.spot_blend = .8; l.shadow_soft_size = .8 * MM; o = k.link(D.objects.new('sp', l)); o.location = (c[0], c[1], c[2] - .9 * MM); o.rotation_euler = (.62, 0, 0); lamps.append(o)
    # awnings over the two windows: striped cloth with a scalloped edge; light comes through
    m, n, l, o = k.nodes('cloth'); df, tr, mx = n.new('ShaderNodeBsdfDiffuse'), n.new('ShaderNodeBsdfTranslucent'), n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .42; at = n.new('ShaderNodeAttribute'); at.attribute_name = 'col'; [l.new(at.outputs[0], q.inputs[0]) for q in (df, tr)]; l.new(df.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); tc = n.new('ShaderNodeTexCoord'); wv = n.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 2600; l.new(tc.outputs['Object'], wv.inputs['Vector']); bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .0001; l.new(wv.outputs[0], bp.inputs['Height']); [l.new(bp.outputs[0], q.inputs['Normal']) for q in (df, tr)]; l.new(mx.outputs[0], o.inputs[0])
    for s in (-1, 1):
        a, b = sorted((s * 13.0, s * 49.2)); ns = 9; nu, nv = ns * 10, 26; V, F, C = [], [], []; y0, z0, y1, z1 = -2.0, zf + .6, -23.5, zf - 11.
        for j in range(nv + 1):
            for i in range(nu + 1):
                u = i / nu; fr = u * ns % 1; x = a + (b - a) * u
                if j <= 18: t = j / 18; sag = -.55 * math.sin(math.pi * t) - .16 * math.sin(math.pi * ((u * 3) % 1)) * math.sin(math.pi * t); y, z = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t + sag
                else: t = (j - 18) / 8; y = y1 - .25 - .5 * math.sin(t * 1.5) + .28 * math.sin(u * 40) * t; z = z1 - t * (2.7 + 1.35 * math.sqrt(max(0, 1 - (2 * fr - 1) ** 2)))
                V.append((x * MM, y * MM, z * MM)); C.append((*((.018, .018, .019)), 1))
        q = nu + 1; F = [(j * q + i, j * q + i + 1, (j + 1) * q + i + 1, (j + 1) * q + i) for j in range(nv) for i in range(nu)]; o = k.mesh('awning', V, F, m, smooth=True); at_ = o.data.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER'); cc = np.array([(.018, .018, .019, 1) for j in range(nv) for i in range(nu) for _ in range(4)], np.float32); at_.data.foreach_set('color', cc.ravel()); sd = o.modifiers.new('s', 'SOLIDIFY'); sd.thickness = .16 * MM
        B('rail', a - .2, b + .2, y1 - .5, y1 + .2, z1 - .6, z1 + .05, shade, .2)
        for x in (a + .8, b - .8): t_ = math.atan2(z0 - z1 - 8, y0 - y1); L = math.hypot(y0 - y1, z0 - z1 - 8); k.box('arm', (x * MM, (y0 + y1) / 2 * MM, (z1 - .4 + z0 - 8.4) / 2 * MM), (.45 * MM, L * MM, .45 * MM), shade, .1 * MM, 2, rot=(-t_ * -1 if 0 else math.atan2(z0 - 8 - z1, y0 - y1), 0, 0))
    # upper floor: brick, stone, two sash windows, string course, cornice with dentils, parapet, chimney
    zu = zc + 5.6; ztop = zu + 72; W_ = [(-34, -12), (12, 34)]; w0, w1 = zu + 14, zu + 50; op = [(a, b, w0, w1) for a, b in W_]
    B('mort', -HW, HW, .9, 3, zu, ztop, mortar, 0) if 0 else None
    for a, b, c, d in [(-HW, HW, zu, w0), (-HW, HW, w1, ztop), (-HW, -34, w0, w1), (-12, 12, w0, w1), (34, HW, w0, w1)]: B('mort', a, b, .24, 5, c, d, mortar, 0)
    bricks(k, 'front', op + [(-HW - 1, -HW + 4.6, zu, ztop), (HW - 4.6, HW + 1, zu, ztop)], -HW, HW, zu + .2, ztop, brick)
    for s in (-1, 1):
        z = zu + .1; i = 0
        while z < ztop - 5: w = 4.6 if i % 2 else 7.2; a, b = sorted((s * (HW + .3), s * (HW + .3 - w))); B('quoin', a, b, -.55, w, z, z + 4.75, stone, .28); z += 4.95; i += 1
        o = bricks(k, 'side', [], -84, 0, G0, ztop, brick, 3 + s); o.rotation_euler[2] = s * math.pi / 2; o.location = (s * HW * MM, 0 if s < 0 else 0, 0)
        if s > 0: o.location = (HW * MM, 84 * MM, 0); o.rotation_euler[2] = math.pi / 2
        else: o.rotation_euler[2] = -math.pi / 2; o.location = (-HW * MM, 0, 0)
        B('sm', *sorted((s * (HW - .6), s * (HW - 3))), 2, 84, G0, ztop, mortar, 0)
    for a, b in W_:
        B('lint', a - 2.6, b + 2.6, -.8, 3, w1, w1 + 5, stone, .3); B('key', (a + b) / 2 - 1.8, (a + b) / 2 + 1.8, -1.5, 3, w1 - .3, w1 + 5.8, stone, .3); B('sill2', a - 2.2, b + 2.2, -2.3, 3, w0 - 2.2, w0, stone, .3); [B('brk', x - .9, x + .9, -1.7, 2, w0 - 4.4, w0 - 2.2, stone, .3) for x in (a - .4, b + .4)]
        for u0, u1, v0, v1 in ((a, a + 1.5, w0, w1), (b - 1.5, b, w0, w1), (a + 1.5, b - 1.5, w1 - 1.6, w1), (a + 1.5, b - 1.5, w0, w0 + 1.4)): B('fr', u0, u1, 1.6, 4, v0, v1, paint2, .15)
        mz = (w0 + w1) / 2
        for y, v0, v1 in ((2.0, mz - .5, w1 - 1.6), (3.1, w0 + 1.4, mz + .5)):
            for u0, u1, q0, q1 in ((a + 1.5, a + 2.4, v0, v1), (b - 2.4, b - 1.5, v0, v1), (a + 2.4, b - 2.4, v0, v0 + 1.1), (a + 2.4, b - 2.4, v1 - 1.1, v1), ((a + b) / 2 - .25, (a + b) / 2 + .25, v0 + 1.1, v1 - 1.1)): B('sash', u0, u1, y - .5, y + .5, q0, q1, paint2, .12)
            pane(a + 2, (a + b) / 2, v0 + .6, v1 - .6, y); pane((a + b) / 2, b - 2, v0 + .6, v1 - .6, y)
        for u0, u1 in ((a + 1, a + 8.), (b - 8., b - 1)):   # curtains
            n_ = 50; V = [((u0 + (u1 - u0) * i / n_ * (1. if z_ > w0 + 12 else .8 + .2 * abs(1)) ) * MM, (6.2 + .9 * math.sin(i * .82 + u0) + .3 * math.sin(i * 2.1)) * MM, z_ * MM) for z_ in (w0, w1) for i in range(n_ + 1)]; k.mesh('curt', V, [(i, i + 1, n_ + 2 + i, n_ + 1 + i) for i in range(n_)], D.materials.get('curtain') or curtain(k), smooth=True)
        c = [(a - 4, 24), (b + 4, 24)]; k.mesh('rm', [((a - 6) * MM, 26 * MM, (w0 - 3) * MM), ((b + 6) * MM, 26 * MM, (w0 - 3) * MM), ((b + 6) * MM, 26 * MM, (w1 + 5) * MM), ((a - 6) * MM, 26 * MM, (w1 + 5) * MM)], [(0, 1, 2, 3)], plaster); l_ = k.area(((a + b) / 2 * MM, 15 * MM, (w1 + 1) * MM), ((a + b) / 2 * MM, 15 * MM, 0), 14 * MM, 14 * MM, .034 if a < 0 else .012, (1., .60, .28), glossy=False); lamps.append(l_)
    for x in (-54.5, -.6, 53.3): B('wall', x, x + 1.2, 5, 27, zu - 2, zu + 60, plaster, 0)
    B('flr', -HW + 3, HW - 3, 5, 27, w0 - 6, w0 - 4.5, wood, 0); B('cel', -HW + 3, HW - 3, 5, 27, w1 + 4, w1 + 5, plaster, 0)
    mould('string', [(3, 0), (-.8, 0), (-1.5, .8), (-1.5, 1.8), (-.6, 2.5), (3, 2.5)], -HW - .8, HW + .8, stone).location.z = (zu + .1) * MM
    zp = ztop; mould('corn2', [(4, -1), (-1.2, -1), (-1.6, .6), (-2.0, 2.6), (-4.4, 3.2), (-5.2, 4.4), (-5.4, 5.6), (-6.2, 6.0), (-6.2, 6.9), (4, 7.8)], -HW - 1.6, HW + 1.6, stone).location.z = zp * MM
    for i in range(37): x = -54 + i * 3.; B('dent', x - .75, x + .75, -3.4, -1, zp + .7, zp + 2.6, stone, .15)
    B('par', -HW, HW, .6, 5, zp + 7, zp + 17, mortar, 0); bricks(k, 'parb', [], -HW, HW, zp + 7.6, zp + 16.8, brick, 9); B('cope', -HW - 1.2, HW + 1.2, -1.2, 6, zp + 17, zp + 18.8, stone, .35)
    B('roof', -HW, HW, 4, 84, zp + 5, zp + 7, lead, .2); B('ch', 34, 50, 40, 56, zp + 5, zp + 34, mortar, 0); [setattr(bricks(k, 'chb', [], 34, 50, zp + 5, zp + 33, brick, 12), 'location', (0, 39.4 * MM, 0))]; B('chc', 33, 51, 38.4, 57, zp + 33.5, zp + 36, stone, .3); terr = k.pbr('terra', (.34, .13, .07), .8, bump=.3, scale=500, cvar=.2)
    for x in (38, 46): k.lathe('pot', [(2.3 * MM, 0), (2.1 * MM, 7 * MM), (2.6 * MM, 7.6 * MM), (2.6 * MM, 8.6 * MM), (1.8 * MM, 8.6 * MM), (1.8 * MM, 4 * MM)], terr, (x * MM, 47.5 * MM, (zp + 36) * MM), n=32)
    # inside: floor, walls, shelves full of small things, a counter, hanging lamps
    B('flo', -HW + 3, HW - 3, 3.4, 62, G0 + .2, G0 + 1.1, wood, .05); B('iback', -HW + 3, HW - 3, 60, 62, G0, zh + 10, plaster, 0); B('iceil', -HW + 3, HW - 3, 3.5, 62, zh + 1.5, zh + 2.2, plaster, 0); [B('iw', *sorted((s * (HW - 3), s * (HW - 4))), 3.5, 62, G0, zh + 2, k.pbr('green', (.12, .11, .10), .7), 0) for s in (-1, 1)]
    for s in (-1, 1): [B('pic', *sorted((s * (HW - 4), s * (HW - 4.6))), y, y + 9, G0 + 20, G0 + 32, wood, .15) for y in (12, 25, 38)]
    goods = [k.pbr(f'g{i}', c, .5, bump=.1, scale=500) for i, c in enumerate(((.50, .43, .32), (.045, .040, .036), (.20, .10, .055), (.58, .54, .46), (.020, .020, .022), (.24, .15, .08), (.10, .065, .042), (.44, .34, .22)))]; jar = k.pbr('jar', (.20, .13, .06), .12, spec=.8)
    def fill(x0, x1, y, z, hm, dens=.94):
        x = x0
        while x < x1 - 1:
            t = r.random(); g = goods[r.integers(8)]; w = r.uniform(1.4, 3.6)
            if x + w > x1: break
            if r.random() > dens: x += w; continue
            h = r.uniform(.45, .95) * hm
            if t < .42:                                     # a box, half of them with a lid or a label
                dp, tw = r.uniform(2, 3.4), r.normal(0, .06); B('bx', x, x + w, y, y + dp, z, z + h, g, .12, (0, 0, tw))
                if r.random() < .5: B('lid', x - .06, x + w + .06, y - .06, y + dp + .06, z + h * .78, z + h + .05, goods[r.integers(8)], .08, (0, 0, tw))
                elif h > 2.4: B('lab', x + w * .2, x + w * .8, y - .03, y + .2, z + h * .3, z + h * .62, goods[r.choice((0, 3, 7))], .01, (0, 0, tw))
            elif t < .74:
                R_ = min(w, 2.6) / 2; k.lathe('bt', [(0, 0), (R_ * MM, 0), (R_ * MM, h * .58 * MM), (R_ * .85 * MM, h * .68 * MM), (R_ * .35 * MM, h * .78 * MM), (R_ * .35 * MM, h * MM), (0, h * MM)], jar if t < .6 else g, ((x + R_) * MM, (y + 1.5) * MM, z * MM), n=20); w = R_ * 2
                k.cyl('lb', (R_ + .03) * MM, h * .26 * MM, goods[r.choice((0, 3, 3, 7))], ((x + R_) * MM, (y + 1.5) * MM, (z + h * .30) * MM), n=20); k.cyl('cap', R_ * .40 * MM, h * .12 * MM, goods[r.choice((1, 2, 4))], ((x + R_) * MM, (y + 1.5) * MM, (z + h * .97) * MM), n=12)
            else:                                           # a row of books
                e = x + w * 1.6
                while x < min(e, x1): q = r.uniform(.35, .8); B('bk', x, x + q - .05, y, y + 2.6, z, z + r.uniform(.6, .92) * hm, goods[r.integers(8)], .05); x += q
                w = 0
            x += w + r.uniform(.1, .7)
    for zz in (G0 + 9, G0 + 17, G0 + 25, G0 + 33): B('shelf', -50, 50, 55.4, 60, zz, zz + .8, wood, .1); fill(-49, 49, 56, zz + .8, 6.6)
    for x in (-50, -30, -10, 10, 30, 50): B('up', x - .5, x + .5, 55, 60, G0 + 1, G0 + 41, wood, .1)
    B('desk', -28, 30, 36, 45, G0 + 1.1, G0 + 13, wood, .3); B('top', -29, 31, 35, 46, G0 + 13, G0 + 14.2, stone, .2); fill(-22, 26, 38, G0 + 14.2, 5, .5)
    for s in (-1, 1):                                       # window displays
        a, b = sorted((s * 15.5, s * 47.5)); B('disp', a, b, 4, 16, zr - 2, zr - .6, wood, .1); fill(a + 1, b - 1, 5.5, zr - .6, 6.5, .85); B('stand', a + 4, b - 4, 10, 15, zr - .6, zr + 4.5, wood, .15); fill(a + 5, b - 5, 11, zr + 4.5, 8.5, .8); B('ishelf', a + 1, b - 1, 9, 13, zr + 17.2, zr + 17.8, wood, .08); fill(a + 2, b - 2, 9.6, zr + 17.8, 5.5, .8)
    for x, y in ((-36, 22), (-22, 22), (22, 22), (36, 22), (-8, 40), (8, 40)):
        z = zh - 9.5 + (0 if y < 30 else 2); k.cyl('wire', .1 * MM, (zh + 1.5 - z) * MM, black, (x * MM, y * MM, (zh + 1.5 + z) / 2 * MM), n=8); k.lathe('sh2', [(.3 * MM, 2.2 * MM), (.7 * MM, 2. * MM), (1. * MM, 1.2 * MM), (3.0 * MM, -.5 * MM), (2.8 * MM, -.5 * MM), (.8 * MM, 1. * MM)], shade, (x * MM, y * MM, z * MM), n=40); k.lathe('bu2', [(0, -.9 * MM), (.7 * MM, -.5 * MM), (.9 * MM, .1 * MM), (.5 * MM, .9 * MM), (0, 1. * MM)], bulb, (x * MM, y * MM, z * MM), n=20)
    lamps.append(k.area((0, 27 * MM, (zh - 2) * MM), (0, 24 * MM, 0), 92 * MM, 26 * MM, .085, (1., .70, .44), glossy=False))
    for x, y in ((-36, 22), (-22, 22), (22, 22), (36, 22), (-8, 40), (8, 40), (-30, 48), (30, 48)):      # every hanging lamp its own pool, the rest of the shop in the brown dark
        l = D.lights.new('hang', 'SPOT'); l.energy = .060; l.color = (1., .70, .44); l.spot_size = 2.3; l.spot_blend = .9; l.shadow_soft_size = .9 * MM; o = k.link(D.objects.new('hang', l)); o.location = (x * MM, y * MM, (zh - 10.6 + (0 if y < 30 else 2)) * MM); lamps.append(o)
    new = [o for o in D.objects if o not in had and o.type in ('MESH', 'CURVE')]; col = [o for o in new if o.name.split('.')[0] in ('front', 'side', 'parb', 'chb', 'leaves')]; aw = [o for o in new if o.name.startswith('awning')]; k.join(col, 'walls'); k.join([o for o in new if o not in col and o not in aw], 'house')
    for o in list(D.objects):
        if o not in had and o.parent is None and o is not root: o.parent = root
    return root, lamps, dr
def curtain(k):
    m, n, l, o = k.nodes('curtain'); a, b, x = n.new('ShaderNodeBsdfDiffuse'), n.new('ShaderNodeBsdfTranslucent'), n.new('ShaderNodeMixShader'); a.inputs[0].default_value = b.inputs[0].default_value = (.62, .56, .46, 1); x.inputs[0].default_value = .5; l.new(a.outputs[0], x.inputs[1]); l.new(b.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m
def shop_door(which, fr, scale, spp):
    """we stand before it: eye 1.6 m, twelve metres away in its own scale. One light a picture: g the shop, its lamps and bulbs; u the one window upstairs; n the street, a lamp from the left and a cold sky"""
    k = Kit(spp, scale); y = k.sc.cycles; y.max_bounces, y.diffuse_bounces, y.glossy_bounces = 6, 2, 4; root, lamps, dr = shop_build(k, 5.); D = k.D; em = next(n for n in D.materials['bulb'].node_tree.nodes if n.type == 'EMISSION')
    for i, o in enumerate(lamps): o.data.energy *= dict(g=float(i not in (3, 4)), u=float(i == 3), n=0.)[which]
    if which != 'g': em.inputs[1].default_value = 0.
    # the street: wet asphalt with its grain, a joint, a gully by the kerb; the pavement goes on past the picture
    m, n, l, o = k.nodes('road'); p = n.new('ShaderNodeBsdfPrincipled'); I = p.inputs; I['Base Color'].default_value = (.007, .007, .0075, 1); I['Specular IOR Level'].default_value = .52; l.new(p.outputs[0], o.inputs[0]); c = n.new('ShaderNodeTexCoord')
    def noise(scale, stretch, de=2):
        g = n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = stretch; l.new(c.outputs['Object'], g.inputs[0]); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = de; l.new(g.outputs[0], t.inputs['Vector']); return t.outputs[0]
    I['Anisotropic'].default_value = .6; v = n.new('ShaderNodeCombineXYZ'); v.inputs[0].default_value = 1; l.new(v.outputs[0], I['Tangent'])                                              # a film of water over rough stone draws every light out towards the eye ...
    r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .42, .62, .05, .17; l.new(noise(60, (1, 1, 1), 5), r.inputs[0]); l.new(r.outputs[0], I['Roughness'])
    b1 = n.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = 1; b1.inputs['Distance'].default_value = .00005; l.new(noise(1500, (.14, 1, 1), 2), b1.inputs['Height']); b2 = n.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = 1; b2.inputs['Distance'].default_value = .00017; l.new(noise(330, (.13, 1, 1), 2), b2.inputs['Height']); l.new(b1.outputs[0], b2.inputs['Normal']); l.new(b2.outputs[0], I['Normal'])
    def ramp(src, a, b, lo, hi): q = n.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = a, b, lo, hi; l.new(src, q.inputs[0]); return q.outputs[0]
    def mul(a, b): q = n.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; l.new(a, q.inputs[0]); l.new(b, q.inputs[1]); return q.outputs[0]
    stone = ramp(noise(1700, (1, .55, 1), 2), .44, .58, 1., .12); dry = ramp(noise(34, (.55, 1, 1), 5), .40, .56, .05, .58); l.new(mul(stone, dry), I['Specular IOR Level'])      # ... stones that stand out of the water and patches that have dried break it
    g = n.new('ShaderNodeCombineColor'); q = ramp(stone, 0, 1, .017, .0045); [l.new(q, a) for a in g.inputs]; l.new(g.outputs[0], I['Base Color'])
    k.box('road', (0, -.142, .0006), (.9, .2152, .0032), m, 0, parent=root); k.only(root, 'road', ('road',)); iron = k.pbr('iron', (.03, .03, .032), .35, .8, bump=.3, scale=900, rvar=.12); [k.box('gully', ((-13.2 + 1.1 * i) * MM, -36.6 * MM, 2.32 * MM), (.62 * MM, 3.6 * MM, .3 * MM), iron, .08 * MM, 2) for i in range(9)]; k.box('pit', (-8.8 * MM, -36.6 * MM, 2.23 * MM), (10.4 * MM, 4. * MM, .08 * MM), k.pbr('pit', (.002,) * 3, .9), 0)
    if which == 'g':                                        # the three lamps in the water: their mirror image lies below the picture, the film of water draws it up into it
        for o in lamps[:3]: a = k.area((o.location.x, -.034, .037), (o.location.x, -.15, 0), .0014, .034, .0006, (1., .70, .42), only='road')
    if which == 'n':
        k.area((-.30, -.17, .21), (0, 0, .055), .035, .035, .22, (1., .74, .48)); k.area((.05, -.55, .60), (0, 0, .07), 1.2, .5, .55, (.42, .60, 1.), glossy=False); k.card((.12, -.62, .30), (0, 0, .06), .9, .16, .05, (.45, .62, 1.)); k.world.inputs[1].default_value = .0012
    c = k.cam; k.look(0, (0, -.240, .037), (0, 0, .037), (0, 0, .037), 8., keys=False); c.data.dof.aperture_fstop = 26.; c.data.shift_y = .093; k.sc.render.use_motion_blur = False
    k.render('shop_' + which, fr)
def model_light(k, x=0.):
    """the lamp of the desk, from the left, on the dark model: edges and brick, no window lit"""
    k.area((x - .46, .0, .29), (x, 0, .09), .17, .065, 1.7, (1., .80, .58), only=True); k.area((x + .30, .40, .34), (x, .03, .14), .34, .06, .60, (.55, .74, 1.), glossy=False, only=True); k.area((x + .1, -.9, .5), (x, 0, .08), .5, .3, .05, (.6, .78, 1.), glossy=False, only=True)
# ---------------------------------------------------------------- the shop model standing on the desk before him
STAGE = dict(shop_table=1.33)                               # metres from the stage camera to the figure; he sits at 1.6
def table_layer(name, fr, scale, spp):
    """seen by the stage camera (eye 1.05 m, desk .795 m), room black. a.exr = its outline, m.exr = outline of its mirror image, NNNNN.exr = figure and mirror image"""
    k = Kit(spp, scale); d = STAGE[name]; tb = k.desk(-1.0, 1.6 - d, rough=.075, spec=.35); k.world.inputs[1].default_value = 0; r = k.sc.render; r.film_transparent = True; root, lamps, dr = shop_build(k, 22); root.location = (.147, .02, 0); root.rotation_euler[2] = math.radians(-24); k.b.context.view_layer.update(); at = (.155, .0, .05)
    for o in lamps: o.data.energy = 0.
    next(n for n in k.D.materials['bulb'].node_tree.nodes if n.type == 'EMISSION').inputs[1].default_value = 0.; model_light(k, .155); k.only(root)
    r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, 1, 0, .52; k.look(0, (0, -d, .255), (0, 0, .255), at, 2.8, keys=False); k.render(name, fr)
    if not os.path.exists(f'{T}/{name}/m.exr') or os.environ.get('FORCE'):
        tb.hide_render = True
        for n, z in (('a', .255), ('m', -.255)): k.look(0, (0, -d, z), (0, 0, z), at, keys=False); r.border_min_y, r.border_max_y = (0, .52) if n == 'a' else (.48, 1); k.sc.frame_set(190); r.filepath = f'{T}/{name}/{n}.exr'; r.use_file_extension = True; k.b.ops.render.render(write_still=True)
# ---------------------------------------------------------------- develop
def load_exr(p):
    import OpenEXR; c = OpenEXR.File(p).channels(); a = next(c[q] for q in ('RGBA', 'RGB', 'Combined') if q in c).pixels; return a.astype(np.float32)
def tone(x):
    """linear -> linear: straight in the shadows and middle, long shoulder; bright colours go towards white as on film"""
    m = np.maximum(x.max(-1, keepdims=True), 1e-6); y = np.where(m > .55, .55 + .45 * (1 - np.exp(-(m - .55) / .75)), m); r = x * (y / m); w = np.clip((m - .9) / 6, 0, 1) ** .8 * .75; return r * (1 - w) + y * w
def bloom(x):
    import cv2; h = x.shape[0] / 1920; hi = np.maximum(x - .55, 0); hi = np.minimum(hi, 6); q = cv2.resize(hi, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); b = sum(g * cv2.GaussianBlur(q, (0, 0), s * h / 4) for s, g in ((7, .060), (26, .040), (90, .030))); return cv2.resize(b, x.shape[1::-1], interpolation=cv2.INTER_CUBIC)
def enc(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def look(a, ex=1.):
    x = np.maximum(a[..., :3], 0) * ex; x = x + bloom(x); h, w = x.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); v = 1 - .22 * np.clip(np.hypot((xx / w - .5) * 1.5, (yy / h - .5) * 1.5) - .45, 0, 1) ** 1.4; return enc(tone(x * v[..., None]))
def steady(shot, f, r=2, tau=.030, cache={}):
    """the denoiser guesses anew in every frame and fine brick begins to crawl: neighbours, moved onto this frame along the picture's motion, are mixed in wherever they agree with it; what really changes stays"""
    import cv2; G = lambda a, q: cv2.GaussianBlur(a, (0, 0), q)
    def get(g):
        if (shot, g) not in cache:
            p = f'{T}/{shot}/{g:05d}.exr'
            if not os.path.exists(p): return None
            x = np.maximum(load_exr(p)[..., :3], 0); e = enc(tone(x)).astype(np.float32); cache[shot, g] = (x, e, np.uint8(np.clip(e.mean(-1) ** .8 * 255, 0, 255)))
        return cache[shot, g]
    [cache.pop(q) for q in list(cache) if q[0] != shot or abs(q[1] - f) > r]; x, e, u = get(f); h, w = u.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); S, W_ = x.copy(), np.ones((h, w, 1), np.float32); flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    for g in range(f - r, f + r + 1):
        q = get(g) if g != f else None
        if q is None: continue
        m = flow.calc(u, q[2], None); m = G(m, 2.); a, b = xx + m[..., 0], yy + m[..., 1]; warp = lambda i: cv2.remap(i, a, b, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(9, 9, 9)); d = G(np.abs(warp(q[1]) - e).max(-1), 1.2); k = (np.exp(-(d / tau) ** 2) * (.9 if abs(g - f) == 1 else .7))[..., None]; S += np.clip(warp(q[0]), 0, None) * k; W_ += k
    return S / W_
def door(f=700, g=None, grow=True):
    """the shop front at frame f: street + window upstairs + g x shop. The shop goes dark from 712 to 721; the picture grows by 1.5 % until then"""
    import cv2; N, U, G_ = (load_exr(f'{T}/shop_{q}/00684.exr')[..., :3] for q in 'nug'); g = 1 - sm(f, 712, 721) if g is None else g; a = np.maximum(N * DOOR['n'] + U * DOOR['u'] + G_ * (g * DOOR['g']), 0); h, w = a.shape[:2]; z = 1 + .015 * sm(f, 684, 722) if grow else 1.
    return a if z == 1 else cv2.warpAffine(a, np.float32([[z, 0, (1 - z) * w / 2], [0, z, (1 - z) * h * .56]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
DOOR = dict(n=1., u=1., g=1.35)
def desk_fade(shot, f, h, w):
    """the desk gives back at most a sixth of what stands on it, and nothing any more 250 pixels below"""
    if shot != 'counter': return 1.
    d = counter_cam(f)[0]; y0 = 860 + PXM * ROW / (d - .007); y = (np.arange(h, dtype=np.float32) + .5) * 1920 / h; t = np.clip((y - y0) / 250, 0, 1); m = 1 - t * t * (3 - 2 * t); return np.where(y < y0, 1., .60 * m + .10)[:, None, None].astype(np.float32)
def finish(shot, f):
    if shot == 'shop_door': return look(door(f))
    a = steady(shot, f); return look(a * desk_fade(shot, f, *a.shape[:2]))
def develop(shot, fr, out=None):
    """4K goes to hero4k as JPG (97, full colour, dithered), smaller pictures to hero as 16 bit PNG"""
    import cv2; o4 = f'{LF}/hero4k/{shot}'
    for f in fr:
        a = finish(shot, f)[..., ::-1]
        if a.shape[0] > H and not out: os.makedirs(o4, exist_ok=True); r = np.random.default_rng(f).random(a.shape, np.float32); cv2.imwrite(f'{o4}/{f:05d}.jpg', np.clip(a * 255 + r, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        else: o = out or f'{LF}/hero/{shot}'; os.makedirs(o, exist_ok=True); a = a if a.shape[0] <= H else cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{o}/{f:05d}.png', (np.clip(a, 0, 1) * 65535 + .5).astype(np.uint16))
def develop_table(name, fr, out=None):
    """NNNNN.png = RGBA 16 bit, premultiplied, display values: the counter and below it its mirror image (which covers what the table showed there). NNNNN_light.png = additive light: bloom and green on the lacquer"""
    import cv2; out = out or f'{LF}/hero/{name}'; os.makedirs(out, exist_ok=True); A = np.clip(load_exr(f'{T}/{name}/a.exr')[..., 3:], 0, 1); M = np.clip(load_exr(f'{T}/{name}/m.exr')[::-1, :, 3:], 0, 1); h = A.shape[0] / 1920; yy = np.arange(A.shape[0], dtype=np.float32)[:, None, None] / h; M = cv2.GaussianBlur(M, (0, 0), 2.5 * h)[..., None]; t = np.clip((yy - 960 - 711 / STAGE[name]) / 250, 0, 1); M = M * (1 - t * t * (3 - 2 * t)) * .9; K = A + (1 - A) * M
    for f in fr:
        x = np.maximum(load_exr(f'{T}/{name}/{f:05d}.exr')[..., :3], 0); x = x * (A + (1 - A) * .5); c = enc(tone(x / np.maximum(K, 1e-3)) * (K > 2e-3)) * K; g = enc(tone(x * (1 - K) + bloom(x))) - enc(0 * x)
        cv2.imwrite(f'{out}/{f:05d}.png', (np.clip(np.concatenate([c[..., ::-1], K], -1), 0, 1) * 65535 + .5).astype(np.uint16)); cv2.imwrite(f'{out}/{f:05d}_light.png', (np.clip(g[..., ::-1], 0, 1) * 65535 + .5).astype(np.uint16))
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'paint': paint()
    elif a[0] == 'develop' and a[1] in STAGE: develop_table(a[1], frames(a[2]), *a[3:])
    elif a[0] == 'develop': develop(a[1], frames(a[2]), *a[3:])
    else: dict(counter=counter, shop_table=lambda *q: table_layer('shop_table', *q), **{'shop_' + w: (lambda *q, w=w: shop_door(w, *q)) for w in 'gun'})[a[1]](frames(a[2]), float(a[3]) if len(a) > 3 else 1., int(a[4]) if len(a) > 4 else 24)
