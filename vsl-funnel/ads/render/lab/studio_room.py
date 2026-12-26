"""The living room at night behind him, built in Blender (Cycles, true lens blur), one linear picture per light.
    python3 studio_room.py paint OUTDIR                 the city as HDR pictures (numpy)
    $BPY studio_room.py room OUTDIR PASS SCALE SPP LAYER   one depth alone with alpha: back (sky, far city) | near (tower) | frame (window) | room (sofas, floor)  -> OUTDIR/LAYER_PASS.exr (1890 x 2160)
    $BPY studio_room.py room OUTDIR PASS [SCALE SPP]    PASS = city | sky | warm | lamp | glow | soft | wall   -> OUTDIR/PASS.exr (1350 x 2400)
Metres. Camera at (0, 0, 1.05) looking along +y, he sits at y = 1.6, window at 6, near tower at 38, the rest of the city to 600 m. All own drawing: no real building."""
import sys, os, math
import numpy as np
PXM = 1742 * 1.6                                            # pixels a metre covers at one metre distance (frame 1080 wide)
W, H = 1350, 2400                                           # 1.25 x the frame
def paint(out):
    import cv2; r = np.random.default_rng(11); G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
    warm = [np.float32(c) for c in ((1., .50, .16), (1., .58, .24), (1., .42, .11), (1., .66, .36), (1., .74, .52))]; cool = [np.float32(c) for c in ((.72, .85, 1.), (.95, .95, .9))]
    # near tower, 110 px a metre; 34 m wide, 38 m high
    k = 90; w, h = 46 * k, 52 * k; I = np.zeros((h, w, 3), np.float32); fl, bay = 3.05, 3.7
    n = cv2.resize(r.random((h // 220 + 1, w // 220 + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)[..., None]
    I[:] = np.float32((.010, .019, .034)) * (.7 + .6 * n)
    def interior(ww, hh):
        c = warm[r.choice(5, p=(.3, .3, .12, .18, .1))]; y, x = np.mgrid[0:hh, 0:ww].astype(np.float32); y /= hh; x /= ww
        lx, ly = r.uniform(.12, .88), r.uniform(.05, .55); d = np.hypot((x - lx) * ww / hh, y - ly); g = .16 + 1.0 / (1 + (d / .28) ** 2); g *= 1 - .55 * np.clip((y - .55) / .45, 0, 1)
        a = g[..., None] * c * np.array(r.uniform(.5, 1.25), np.float32)
        for _ in range(r.integers(1, 4)):                   # furniture, doors, pictures: darker blocks
            x0 = r.uniform(0, .85); w_ = r.uniform(.05, .3); y0 = r.uniform(.45, .8) if r.random() < .7 else r.uniform(.12, .4); y1 = 1 if y0 > .44 else y0 + r.uniform(.1, .25); a[int(y0 * hh):int(y1 * hh), int(x0 * ww):int((x0 + w_) * ww)] *= r.uniform(.12, .5)
        a[:int(.05 * hh)] *= .5
        for s in range(2):                                  # curtains, gathered at the sides, light shines through the folds
            if r.random() < .62:
                cw = int(r.uniform(.12, .42) * ww); q = .55 + .45 * np.sin(np.arange(cw) * 2 * np.pi / r.uniform(9, 17) + r.random() * 6) ** 2; cl = q[None, :, None] * c * r.uniform(.22, .7) * (1.15 - .5 * y[:, :1, None]); a[:, slice(0, cw) if s == 0 else slice(ww - cw, ww)] = cl
        for _ in range(r.integers(1, 3)):                   # the lamps themselves
            px, py = int(np.clip(lx + r.normal(0, .16), .06, .94) * ww), int(np.clip(ly + r.normal(0, .12), .05, .7) * hh); rr = int(r.uniform(6, 12)); cv2.ellipse(a, (px, py), (rr, int(rr * r.uniform(.5, 1.1))), 0, 0, 360, tuple(float(v) for v in (c * .5 + np.float32((1, .82, .55)) * .5) * r.uniform(7, 16)), -1, cv2.LINE_AA)
        return a
    for f in range(int(52 / fl) + 1):
        y0 = int(f * fl * k); cv2.rectangle(I, (0, y0), (w, y0 + int(.42 * k)), tuple(float(v) for v in np.float32((.030, .040, .058)) * r.uniform(.8, 1.2)), -1)      # slab edge
        b = 0
        while b * bay < 46:
            x0 = int((b * bay + .28) * k); ww = int((bay - .34) * k); yy, hh = y0 + int(.42 * k), int((fl - .42) * k)
            if yy + hh >= h or x0 + ww >= w: break
            lit = r.random() < .30; cell = I[yy:yy + hh, x0:x0 + ww]
            if lit:
                part = r.random(); a = interior(ww, hh)
                if part < .45: m = int(ww * r.uniform(.4, .65)); s = slice(0, m) if r.random() < .5 else slice(ww - m, ww); cell[:, s] = a[:, s] * .9
                else: cell[:] = a
            else:
                cell[:] = cell * r.uniform(.7, 1.6) + np.float32((.012, .024, .042)) * r.random() * np.linspace(1, .3, hh)[:, None, None]
                if r.random() < .35: a = interior(ww, hh); cell[:] += a * r.uniform(.012, .06)                                       # a light deep inside
                if r.random() < .10: cv2.circle(I, (x0 + int(r.uniform(.1, .9) * ww), yy + int(r.uniform(.1, .5) * hh)), int(r.uniform(5, 9)), tuple(float(v) for v in (warm + cool)[r.integers(0, 7)] * r.uniform(4, 9)), -1, cv2.LINE_AA)
            for q in range(1, 4): cv2.rectangle(I, (x0 + ww * q // 4 - 4, yy), (x0 + ww * q // 4 + 4, yy + hh), (.008, .011, .016), -1)
            cv2.rectangle(I, (x0, yy + int(hh * .62)), (x0 + ww, yy + int(hh * .62) + 6), (.02, .026, .036), -1)
            if r.random() < .55: q = I[yy + int(hh * .64):yy + hh, x0:x0 + ww]; q *= .55; q += np.float32((.010, .018, .028))        # glass balustrade
            cv2.rectangle(I, (x0 - int(.28 * k), yy), (x0, yy + hh), tuple(float(v) for v in np.float32((.022, .030, .044)) * r.uniform(.7, 1.3)), -1); b += 1
    np.save(out + '/near.npy', I); np.save(out + '/side.npy', np.roll(I, int(17 * k), 1)[:, int(9.4 * k):int(24.4 * k)] * np.float32((.62, .62, .66)))
    # towers further out: 24 px a metre, small windows
    for i in range(7):
        k = 22; w, h = (26 + 4 * i) * k, 150 * k; I = np.zeros((h, w, 3), np.float32) + np.float32((.010, .018, .034)) * r.uniform(.7, 1.3); f, b = 3.3, r.uniform(1.7, 3.1)
        for y in range(int(150 / f)):
            for x in range(int(w / k / b)):
                x0, y0 = int((x * b + .3) * k), int((y * f + .7) * k); q = (slice(y0, y0 + int(1.9 * k)), slice(x0, x0 + int((b - .5) * k)))
                I[q] = np.float32((.012, .022, .040)) * r.uniform(.5, 2.)
                if r.random() < .15: c = (warm + cool)[r.choice(7, p=(.24, .24, .08, .2, .1, .07, .07))] * r.uniform(.4, 1.6); I[q] = c * np.linspace(1.2, .5, I[q].shape[0])[:, None, None]; r.random() < .4 and cv2.circle(I, (x0 + int(r.uniform(.2, .8) * b * k * .8), y0 + 9), 6, tuple(float(v) for v in c * r.uniform(5, 14)), -1)
        if i == 2: cv2.circle(I, (w // 3, int(20 * k)), 16, (4., .15, 1.6), -1); cv2.circle(I, (w // 3 + 30, int(21.6 * k)), 14, (3., .1, .6), -1)
        np.save(f'{out}/far{i}.npy', I)
    # carpet of lights under the horizon, 1 px = .5 m at 700 m
    h, w = 700, 2600; I = np.zeros((h, w, 3), np.float32) + np.float32((.006, .010, .018))
    for _ in range(2600):
        y = int(abs(r.normal(0, .28)) * h); x = r.integers(0, w)
        if y < h: cv2.circle(I, (int(x), y + 3), int(r.integers(1, 3)), tuple(float(v) for v in (warm + cool)[r.choice(7, p=(.26, .26, .14, .12, .08, .07, .07))] * r.lognormal(1.1, .8)), -1)
    np.save(out + '/carpet.npy', I)
def finish(sc, out, which, scale, spp):
    import bpy
    sc.render.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(spp); y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.max_bounces = 6; y.transparent_max_bounces = 8; y.sample_clamp_indirect = 6; y.use_adaptive_sampling = True; y.adaptive_threshold = .012; y.caustics_reflective = False
    sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THR', 2)); sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = int(100 * float(scale)); sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.filepath = f'{out}/{which}.exr'; bpy.ops.render.render(write_still=True)
def room(out, which, scale=1., spp=64, layer=None):
    global W, H
    if layer: W, H = 1890, 2160                               # one depth only, with a clear edge round it, wider for sideways travels
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data; r = np.random.default_rng(4)
    on = lambda k: which in k.split('+')
    def link(o): sc.collection.objects.link(o); return o
    def mat(name, base=(.5, .5, .5), rough=.5, metal=0., emit=None, tex=None, st=1., bump=0., scale_=1., cast=True):
        m = D.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; n.clear(); o = n.new('ShaderNodeOutputMaterial')
        if tex is not None:
            t = n.new('ShaderNodeTexImage'); t.image = tex; t.interpolation = 'Cubic'; t.extension = 'EXTEND'; e = n.new('ShaderNodeEmission'); e.inputs[1].default_value = st; l.new(t.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
        if emit is not None: e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*emit, 1); e.inputs[1].default_value = st; l.new(e.outputs[0], o.inputs[0]); return m
        p = n.new('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value = (*base, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; l.new(p.outputs[0], o.inputs[0])
        if bump: t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale_; b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .02; l.new(t.outputs[0], b.inputs['Height']); l.new(b.outputs[0], p.inputs['Normal'])
        return m
    def quad(name, p, m):                                   # four corners, top left, top right, bottom right, bottom left
        me = D.meshes.new(name); me.from_pydata(p, [], [(3, 2, 1, 0)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o = link(D.objects.new(name, me)); me.materials.append(m); return o
    def box(name, x0, x1, y0, y1, z0, z1, m, bev=0., seg=4, rot=0.):
        import bmesh; b = bmesh.new(); bmesh.ops.create_cube(b, size=1); me = D.meshes.new(name); b.to_mesh(me); b.free(); o = link(D.objects.new(name, me)); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); o.scale = (x1 - x0, y1 - y0, z1 - z0); o.rotation_euler[2] = rot; me.materials.append(m)
        if bev: bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.select_set(False); q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = seg; [setattr(f, 'use_smooth', True) for f in me.polygons]
        return o
    def img(n):
        a = np.load(f'{out}/{n}.npy')[::-1]; h, w = a.shape[:2]; i = D.images.new(n, w, h, float_buffer=True, alpha=False); i.colorspace_settings.name = 'Linear Rec.709'; b = np.ones((h, w, 4), np.float32); b[..., :3] = a; i.pixels.foreach_set(b.ravel()); i.update(); return i
    c = link(D.objects.new('cam', D.cameras.new('cam'))); sc.camera = c; c.location = (0, 0, 1.05); c.rotation_euler = (math.pi / 2, 0, 0); c.data.sensor_fit = 'HORIZONTAL'; c.data.lens = 50; c.data.sensor_width = 50 * W / PXM; c.data.clip_end = 3000; c.data.dof.use_dof = True; c.data.dof.focus_distance = 1.6; c.data.dof.aperture_fstop = 2.1; c.data.dof.aperture_blades = 0
    x_at = lambda px, y: (px - 540) / PXM * y               # frame column -> metres at distance y
    city, sky = on('city'), on('sky')
    if city or sky:
        s = 1. if city else 0.
        near = mat('near', tex=img('near'), st=1.) if city else mat('neard', (.05, .07, .1), .25)
        y0 = 47.; xl = x_at(492, y0); a = math.radians(14); u = np.array((math.cos(a), math.sin(a))); p = lambda t, z: (xl + u[0] * t, y0 + u[1] * t, z); quad('near', [p(0, 27.), p(46, 27.), p(46, -25.), p(0, -25.)], near); v = np.array((-u[1], u[0])); q = lambda t, z: (xl + v[0] * t, y0 + v[1] * t, z); quad('nearside', [q(16, 27.), q(0, 27.), q(0, -25.), q(16, -25.)], mat('sd', (.03, .04, .06), .4) if sky else mat('sd', tex=img('side'), st=1.))
        for i, (px, d, top, wd) in enumerate(((150, 170, 17, 26), (330, 330, 34, 30), (-60, 240, 40, 34), (20, 420, 12, 38), (250, 520, 60, 42), (420, 460, 22, 46), (-170, 300, 8, 50))):
            x = x_at(px, d); quad(f'far{i}', [(x - wd / 2, d, top + 1), (x + wd / 2, d, top + 1), (x + wd / 2, d, top - 149), (x - wd / 2, d, top - 149)], mat(f'far{i}', tex=img(f'far{i}'), st=(1.3, .9, 1.1, .8, .7, .7, .9)[i]) if city else mat(f'farm{i}', (.035, .045, .06), .5))
        if city: quad('carpet', [(-650, 700, -8), (650, 700, -8), (650, 700, -358), (-650, 700, -358)], mat('carpet', tex=img('carpet'), st=1.6))
        else:
            n = 512; z = np.linspace(1, 0, n)[:, None, None] ** 1.; a_ = np.float32((.012, .030, .095)) * z + np.float32((.060, .085, .150)) * (1 - z); a_ = a_ + np.exp(-((1 - z) - .97) ** 2 / .02) * np.float32((.10, .055, .050)); a_ = np.repeat(a_, 64, 1).astype(np.float32); np.save(out + '/skyg.npy', a_)
            quad('sky', [(-1500, 1500, 640), (1500, 1500, 640), (1500, 1500, -30), (-1500, 1500, -30)], mat('sky', tex=img('skyg'), st=1.))
    if which == 'wall':
        ww = mat('ww', (.16, .16, .17), .75, bump=.25, scale_=14); box('w', -4, 4, 3.6, 3.8, -.5, 5, ww); [box('rib', x, x + .012, 3.585, 3.6, -.5, 5, mat('rb', (.03, .03, .03), .6)) for x in np.arange(-3.72, 4, .93)]; box('tv', -.335, .335, 3.42, 3.46, .90, 1.36, mat('tv', (.006, .006, .007), .22), .008)
        from mathutils import Vector
        for x, z, sx, d in ((0, 1.30, .56, (0, .75, .66)), (0, .96, .56, (0, .75, -.66)), (.28, 1.13, .38, (.66, .75, 0)), (-.28, 1.13, .38, (-.66, .75, 0))):
            l_ = D.lights.new('a', 'AREA'); l_.shape = 'RECTANGLE'; l_.size, l_.size_y, l_.energy = (sx, .04, 5.) if d[2] else (.04, sx, 5.); o = link(D.objects.new('a', l_)); o.location = (x, 3.475, z); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Z' if not d[2] else 'Y').to_euler(); o.visible_camera = False
        box('shelf', -4, -.95, 3.2, 3.55, .55, .60, blk_ := mat('bk2', (.02, .02, .022), .3)); box('shelf', .95, 4, 3.2, 3.55, .55, .60, blk_)
        for i in range(9): x = r.choice((-1, 1)) * r.uniform(.78, 1.2); h_ = r.uniform(.12, .3); box('b', x, x + r.uniform(.03, .1), 3.25, 3.4, .6, .6 + h_, mat(f'b{i}', tuple(r.uniform(.05, .4, 3)), .5), .004)
        return finish(sc, out, which, scale, spp)
    # the room
    blk = mat('blk', (.012, .013, .015), .35, .6); wall = mat('wall', (.10, .10, .11), .7); Y = 6.
    for px, wd in ((-860, .10), (-500, .085), (-120, .10), (28, .095), (486, .085), (928, .10), (1200, .085), (1500, .10), (1800, .085)): x = x_at(px, Y); box('mul', x - wd / 2, x + wd / 2, Y - .10, Y + .08, -.2, 6., blk)
    box('sill', -4, 4, Y - .16, Y + .1, -.1, .16, blk); box('trans', x_at(165, Y), x_at(905, Y), Y - .05, Y + .05, .40, .455, blk) if 0 else None
    box('floor', -5, 5, -1, Y + .2, -.12, -.02, mat('fl', (.10, .085, .075), .28)); box('ceil', -5, 5, -3, Y + .2, 5.6, 5.7, wall); box('backwall', -5, 5, -3.1, -3., 0, 5.6, wall)
    fab = mat('fab', (.42, .40, .385), .95, bump=.5, scale_=90); fabd = mat('fabd', (.30, .29, .285), .95, bump=.5, scale_=90)
    def sofa(x0, x1, y0, y1, z=.41, back=.79, arm=None, f=fab):
        box('seat', x0, x1, y0, y1, .1, z, f, .06); n = max(1, round((x1 - x0) / .85))
        for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; box('cu', a + .01, b - .01, y1 - .34, y1 - .08, z - .02, back + r.uniform(-.01, .02), f, .09, 6); box('se', a + .01, b - .01, y0 - .02, y1 - .3, z - .04, z + .12, f, .06, 5)
        box('bk', x0, x1, y1 - .12, y1 + .08, .1, back - .08, fabd, .05)
        if arm: box('ar', *arm, y0, y1, .1, .60, f, .07, 6)
    sofa(x_at(700, 4.7), 2.6, 3.9, 4.9, arm=(x_at(690, 4.4), x_at(690, 4.4) + .2)); sofa(-2.8, x_at(330, 4.9), 4.3, 5.25, back=.72, f=fabd)
    box('pillow', x_at(905, 4.5), x_at(905, 4.5) + .44, 4.40, 4.54, .52, .92, mat('pil', (.20, .16, .13), .95), .06, 6, .25)
    wood = mat('wood', (.22, .12, .06), .4); bpy.ops.mesh.primitive_cylinder_add(radius=.36, depth=.045, location=(x_at(1010, 3.3), 3.3, .56), vertices=96); bpy.context.object.data.materials.append(wood); bpy.ops.mesh.primitive_cylinder_add(radius=.05, depth=.55, location=(x_at(1010, 3.3), 3.3, .28)); bpy.context.object.data.materials.append(blk)
    if not layer:
     # glass: a thin mirror, five per cent
     g = D.materials.new('glass'); g.use_nodes = True; n = g.node_tree.nodes; l = g.node_tree.links; n.clear(); o = n.new('ShaderNodeOutputMaterial'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .055; t = n.new('ShaderNodeBsdfTransparent'); gl = n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .015; l.new(t.outputs[0], mx.inputs[1]); l.new(gl.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0]); quad('glass', [(-5, Y, 6), (5, Y, 6), (5, Y, 0), (-5, Y, 0)], g)
    def area(loc, rot, sx, sy, e, col):
        a = D.lights.new('a', 'AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y, a.energy, a.color = sx, sy, e, col; o = link(D.objects.new('a', a)); o.location = loc; o.rotation_euler = [math.radians(q) for q in rot]; o.visible_camera = False; return o
    if on('lamp'):
        n_ = np.linspace(.35, 1.25, 64)[:, None, None] * np.float32((1., .56, .24)) * 1.7; i_ = D.images.new('sh', 4, 64, float_buffer=True); i_.colorspace_settings.name = 'Linear Rec.709'; q_ = np.ones((64, 4, 4), np.float32); q_[..., :3] = n_[::-1]; i_.pixels.foreach_set(q_.ravel()); x, y, z = x_at(120, 5.5), 5.5, 1.02
        me = D.meshes.new('shade'); n = 48; me.from_pydata([(rr * math.cos(6.2832 * t / n), rr * math.sin(6.2832 * t / n), zz) for rr, zz in ((.11, .20), (.155, 0.)) for t in range(n)], [], [(t, (t + 1) % n, n + (t + 1) % n, n + t) for t in range(n)]); uv = me.uv_layers.new(); [setattr(uv.data[4 * t + j], 'uv', (.5, (1, 1, 0, 0)[j])) for t in range(n) for j in range(4)]; o = link(D.objects.new('shade', me)); o.location = (x, y, z); me.materials.append(mat('shade', tex=i_)); box('st', x - .012, x + .012, y - .012, y + .012, 0, z + .1, blk)
        area((x, y, z + .02), (0, 0, 0), .16, .16, 3., (1., .60, .30)); area((x, y, z + .2), (180, 0, 0), .16, .16, 2., (1., .60, .30))
    if on('warm'):                                          # practicals: a lamp on the low table side, strips in the ceiling (they show in the glass), a floor lamp left
        W_ = mat('strip', emit=(1., .60, .28), st=5.); box('strip', -2.2, -.2, 1.19, 1.21, 3.3, 3.32, W_, rot=.16)
        [setattr(q, 'visible_glossy', False) for q in (area((1.6, 3.2, 2.6), (0, 0, 0), .5, .5, 9, (1., .62, .34)), area((-1.9, 4.2, 2.5), (0, 0, 0), .4, .4, 5, (1., .58, .30)))]
    if on('glow'):                                          # hidden colour strip under the sill and behind the sofas, white here, tinted later
        area((0, Y - .22, .2), (100, 0, 0), 7, .06, 26, (1, 1, 1)); area((0, 5.45, .45), (180, 0, 0), 7, .1, 22, (1, 1, 1)); area((-2.6, 3.4, 2.4), (0, -38, 0), .3, 2.6, 26, (1, 1, 1)); area((2.6, 3.4, 2.4), (0, 38, 0), .3, 2.6, 26, (1, 1, 1))
    if on('soft'): area((0, .6, 2.7), (25, 0, 0), 2.4, 1.2, 26, (.80, .90, 1.)).visible_glossy = False
    if sky: w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.035, .06, .13, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.
    if layer:
        IN = dict(back=('sky', 'far', 'carpet'), near=('near',), frame=('mul', 'sill'), room=('seat', 'cu', 'se', 'bk', 'ar', 'pillow', 'floor', 'Cylinder', 'shade', 'st'))[layer]
        for o in sc.objects:
            if o.type == 'MESH': o.visible_camera = o.name.split('.')[0].startswith(IN) and not (layer != 'back' and o.name.startswith('strip')); o.hide_render = layer in ('back', 'near') and not o.visible_camera and not o.name.startswith(('mul',)) or (layer == 'back' and o.name.startswith(('near', 'mul')))
        sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; finish(sc, out, f'{layer}_{which}', scale, spp); return
    finish(sc, out, which, scale, spp)
if __name__ == '__main__':
    if sys.argv[1] == 'paint': os.makedirs(sys.argv[2], exist_ok=True); paint(sys.argv[2])
    else: room(*sys.argv[2:])
