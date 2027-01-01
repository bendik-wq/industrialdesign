"""AURA SETS: five calm, dark pictures with one hard light each (Blender Cycles, true 24 fps, 48 frames, 16:9). How-to: aura_sets.md
    $BPY    aura_sets.py render NAME FRAMES [SCALE SPP]     -> $LF/tmp/aura/NAME/NNNNN.exr   SCALE 1 = 1920x1080, 2 = 3840x2160     FRAMES 0-47 or 2,24,46
    python3 aura_sets.py finish NAME FRAMES                 -> $LF/aura_sets/NAME/NNNNN.exr (linear, half) + NNNNN.jpg (as the film will look: glow, grain) + mask/NNNNN.png
    python3 aura_sets.py loop TODO                          -> everything in the file TODO ('king proxy' = 1080p, 'king final' = 4K), film numbers from 0 (TAKE); can be stopped and resumed
    python3 aura_sets.py sheet                              -> $LF/aura_sets/stills.jpg and the numbers of every still (median, share near black)
NAME = bust | lion | chair | king | car. Models: $LFX/lib3d (Poly Haven and Innerscene, CC0), data only."""
import math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import trailer_sets as S
from trailer_sets import N, sm, LF
LIB = os.environ.get('LIB3D', os.path.dirname(os.path.dirname(LF)) + '/lib3d'); T = LF + '/tmp/aura'; OUT = LF + '/aura_sets'; END = 48; STILLS = (2, 24, 46)
TAKE = dict(king=(34, 2., 47.), bust=(26, 0., 47.), lion=(14, 25., 46.), chair=(30, 0., 47. * 29 / 23), car=(10, 8., 44.))      # frames of the film, and which part of the written shot (0-47) they run through
NOW = [48, 0., 47.]
def tau(f): n, a, b = NOW; return a + (b - a) * f / (n - 1)
NAMES = ('bust', 'lion', 'chair', 'king', 'car'); COLD = (.86, .96, .93); BONE = (1., .95, .85)
def frames(s): return [f for p in s.split(',') for f in range(int(p.split('-')[0]), int(p.split('-')[-1]) + 1)]
mix = lambda a, b, p: tuple(x * (1 - p) + y * p for x, y in zip(a, b))
def path(f, *K):
    """(frame, tuple), ... -> a soft way through all of them (monotone cubic, no overshoot)"""
    x = np.array([q[0] for q in K], float); Y = np.array([q[1] for q in K], float); d = np.diff(Y, axis=0) / np.diff(x)[:, None]; m = np.zeros_like(Y)
    for i in range(1, len(x) - 1): m[i] = np.where(d[i - 1] * d[i] > 0, 2 * d[i - 1] * d[i] / (d[i - 1] + d[i] + 1e-12), 0)
    m[0], m[-1] = d[0] * .6, d[-1] * .4; f = min(max(f, x[0]), x[-1]); i = min(int(np.searchsorted(x, f, 'right')) - 1, len(x) - 2); h = x[i + 1] - x[i]; t = (f - x[i]) / h
    return tuple((2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (-2 * t ** 3 + 3 * t ** 2) * Y[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1])
# ---------------------------------------------------------------- tools
def model(k, p):
    """a glTF from the library, its meshes in world places, free of parents"""
    had = set(k.D.objects); k.b.ops.import_scene.gltf(filepath=f'{LIB}/{p}'); k.b.context.view_layer.update(); new = [o for o in k.D.objects if o not in had]; M = [(o, o.matrix_world.copy()) for o in new if o.type == 'MESH']
    for o, w in M: o.parent = None; o.matrix_world = w
    return [o for o, _ in M]
def tex(s, name, data=True):
    i = s.m.id_data if 0 else None; import bpy; i = bpy.data.images.load(f'{LIB}/{name}', check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return s.image(i, s.c.outputs['UV'])
def relief(s, name, strength=1.):
    n = s.n.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = strength; s.l.new(tex(s, name), n.inputs['Color']); return n.outputs[0]
def grey(s, c): g = s.n.new('ShaderNodeRGBToBW'); s.l.new(c, g.inputs[0]); return g.outputs[0]
def lamp(k, fn, n=None, kind='AREA', size=.05, col=COLD, spread=180., cone=40., blend=.3, seen=True):
    """one hard light. fn(frame) -> place, aim, watts; a key on every frame"""
    from mathutils import Vector; l = k.D.lights.new('key', kind); l.color = col; o = k.link(k.D.objects.new('key', l)); o.visible_camera = False; o.visible_glossy = seen
    if kind == 'AREA': l.shape = 'RECTANGLE' if isinstance(size, tuple) else 'DISK'; l.size = size[0] if isinstance(size, tuple) else size; l.spread = math.radians(spread)
    if kind == 'AREA' and isinstance(size, tuple): l.size_y = size[1]
    if kind == 'SPOT': l.spot_size = math.radians(cone); l.spot_blend = blend; l.shadow_soft_size = size
    for f in range(-1, NOW[0] + 1):
        p, a, e = fn(tau(f)); o.location = p; o.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler('XYZ', o.rotation_euler); l.energy = e; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); l.keyframe_insert('energy', frame=f)
    return o
def round_(c, r, az, el):
    """a place on a sphere round c. az from the lens: 0 = where the camera stands (-y), 90 = right of the picture, 180 = behind; el up"""
    a, e = math.radians(az), math.radians(el); return (c[0] + r * math.sin(a) * math.cos(e), c[1] - r * math.cos(a) * math.cos(e), c[2] + r * math.sin(e))
def lens(k, fn, mm, stop, blades=0): k.cam.data.lens = mm; k.cam.data.dof.aperture_fstop = stop; k.cam.data.dof.aperture_blades = blades; k.cam.data.clip_start = .005; k.sc.render.motion_blur_shutter = .5; S.track(k, lambda f: fn(tau(f)), NOW[0])
# ---------------------------------------------------------------- 1 the marble head
def bust(k):
    """profile, then it turns towards us. The lamp comes from behind his face, travels round it and sinks: the sockets stay black until it is low enough"""
    o = model(k, 'marble_bust_01/marble_bust_01_2k.gltf')[0]; s = N(k, 'marble'); d = 'marble_bust_01/textures/marble_bust_01_'; g = grey(s, tex(s, d + 'diff_2k.jpg', False)); P = s.c.outputs['Object']
    w = s.n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 16.; w.inputs['Detail'].default_value = 5; s.l.new(P, w.inputs['Vector']); v = s.n.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; s.l.new(w.outputs['Color'], v.inputs[0]); v.inputs[1].default_value = (.035,) * 3; s.l.new(P, v.inputs[2])
    def cracks(scale, wide, keep):
        q = s.n.new('ShaderNodeTexVoronoi'); q.feature = 'DISTANCE_TO_EDGE'; q.inputs['Scale'].default_value = scale; s.l.new(v.outputs[0], q.inputs['Vector']); return s.math('MULTIPLY', s.ramp(q.outputs[0], wide, 0.), s.ramp(s.noise(7., detail=3), keep, keep + .10))
    c = s.math('MAXIMUM', cracks(11., .0075, .53), s.math('MULTIPLY', cracks(37., .010, .56), .55)); pore = s.ramp(s.noise(420., detail=3), .30, .22); dirt = s.ramp(s.noise(22., detail=8, rough=.65), .42, .68)
    tone = s.math('MULTIPLY', s.ramp(g, .30, .72, .30, 1., False), s.ramp(dirt, 0, 1, 1., .74)); tone = s.math('MULTIPLY', tone, s.ramp(s.math('MAXIMUM', c, s.math('MULTIPLY', pore, .5)), 0, 1, 1., .22)); s.l.new(s.mix(tone, (.045, .046, .040), (.74, .72, .655)), s.I['Base Color'])
    s.l.new(s.ramp(s.math('ADD', s.math('MULTIPLY', grey(s, tex(s, d + 'rough_2k.jpg')), .6), s.math('MULTIPLY', dirt, .4)), .2, .8, .34, .62), s.I['Roughness']); s.I['Specular IOR Level'].default_value = .42; s.I['Subsurface Weight'].default_value = .08; s.I['Subsurface Scale'].default_value = .0022; s.I['Subsurface Radius'].default_value = (1., .9, .78)
    h = s.math('SUBTRACT', s.math('ADD', s.math('MULTIPLY', s.noise(900., detail=4), .10), s.math('MULTIPLY', s.noise(95., detail=6), .22)), s.math('ADD', c, s.math('MULTIPLY', pore, .35))); s.l.new(s.bump(h, .55, .0011, relief(s, d + 'nor_gl_2k.jpg')), s.I['Normal']); o.data.materials.clear(); o.data.materials.append(S.mark(s.m, S.FIGURE)); o.data.shade_smooth()
    q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1; c = (.0, -.005, .405)
    from mathutils import Matrix, Vector; piv = k.link(k.D.objects.new('piv', None)); piv.location = (.012, -.005, 0); k.b.context.view_layer.update(); o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()
    for f in range(-1, NOW[0] + 1): piv.rotation_euler[2] = math.radians(path(tau(f), (0, (-74.,)), (47, (-38.,)))[0]); piv.keyframe_insert('rotation_euler', frame=f)
    lamp(k, lambda f: (round_(c, 1.5, *path(f, (0, (-164., 26.)), (16, (-138., 46.)), (32, (-104., 50.)), (47, (-82., 21.)))), (c[0], c[1], c[2] - .005), path(f, (0, (9.,)), (20, (4.9,)), (47, (3.9,)))[0]), size=.055, spread=24.)
    lens(k, lambda f: (((.055 - .02 * f / 47), -2.02 + .10 * f / 47, .372), (.055 - .02 * f / 47, 0., .408), (0., -.055, .41)), 135., 4.)
# ---------------------------------------------------------------- 2 the lion
def lion(k):
    """blackened metal, dead centre, from below. The lamp stands behind the mane, climbs over the crown and looks down into the eyes at the end"""
    o = model(k, 'lion_head/lion_head_2k.gltf')[0]; s = N(k, 'iron'); d = 'lion_head/textures/lion_head_'; g = grey(s, tex(s, d + 'diff_2k.jpg', False)); a = s.n.new('ShaderNodeSeparateColor'); s.l.new(tex(s, d + 'arm_2k.jpg'), a.inputs[0]); wear = s.ramp(s.math('ADD', g, s.math('MULTIPLY', s.noise(60., detail=7), .25)), .36, .66)
    s.l.new(s.mix(s.math('MULTIPLY', wear, a.outputs[0]), (.010, .0115, .011), (.115, .122, .116)), s.I['Base Color']); s.I['Metallic'].default_value = .85; s.l.new(s.ramp(s.math('ADD', s.math('MULTIPLY', a.outputs[1], .6), s.math('MULTIPLY', s.noise(180., detail=6), .4)), .30, .70, .30, .58), s.I['Roughness'])
    s.l.new(s.bump(s.math('ADD', s.math('MULTIPLY', s.noise(700., detail=4), .35), s.noise(150., detail=7, rough=.6)), .30, .0008, relief(s, d + 'nor_gl_2k.jpg', 1.15)), s.I['Normal']); eyes(s); o.data.materials.clear(); o.data.materials.append(S.mark(s.m, S.FIGURE)); o.data.shade_smooth(); q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1
    c = (0., -.01, .275)
    lamp(k, lambda f: (round_(c, 1.25, *path(f, (0, (158., 38.)), (16, (150., 64.)), (30, (66., 72.)), (47, (42., 32.)))), (0, -.03, .28), path(f, (0, (80.,)), (16, (46.,)), (30, (23.,)), (47, (20.,)))[0]), size=.05, spread=32.)
    lens(k, lambda f: ((0., -1.72 + .10 * f / 47, .10), (0., 0., .272), (0., -.085, .29)), 108., 5.6)
EYES = ((-.0383, -.0295, .2990), (.0371, -.0292, .2989))                                                   # middles of the eyeballs, metres of the model
def eyes(s):
    """the cast has blank eyeballs: they become black glass that gives back nothing but the lamp, the sockets round them sink"""
    if not EYES: return
    P = s.n.new('ShaderNodeNewGeometry').outputs['Position']; ball = sock = 0.
    for e in EYES: d = s.n.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; s.l.new(P, d.inputs[0]); d.inputs[1].default_value = e; v = d.outputs['Value']; ball = s.math('MAXIMUM', ball, s.ramp(v, EYE_R + .0007, EYE_R + .0001)); sock = s.math('MAXIMUM', sock, s.ramp(v, EYE_R * 2.1, EYE_R * 1.08))
    for name, c0, c1 in (('Base Color', .30, .03), ('Roughness', None, .10), ('Metallic', .85, 0.)):
        i = s.I[name]; old = i.links[0].from_socket if i.links else None
        if name == 'Base Color': q = s.mix(sock, (1., 1., 1.), (.22, .22, .22)); m = s.n.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1.; C = [a for a in m.inputs if a.type == 'RGBA']; s.l.new(old, C[0]); s.l.new(q, C[1]); s.l.new(s.mix(ball, [a for a in m.outputs if a.type == 'RGBA'][0], (.0012, .0013, .0013)), i)
        else: a_ = old or i.default_value; s.l.new(s.math('ADD', s.math('MULTIPLY', a_, s.math('SUBTRACT', 1., ball)), s.math('MULTIPLY', ball, c1)), i)
    s.I['Coat Weight'].default_value = 0.; s.l.new(ball, s.I['Coat Weight']); s.I['Coat Roughness'].default_value = .05
EYE_R = .0117
# ---------------------------------------------------------------- 3 the seat
def chair(k):
    """the seat of the owner: one shaft from far above and behind, the tracery of the back falls towards us as a shadow. The floor on the right is free"""
    o = model(k, 'WoodenChair_01/WoodenChair_01_2k.gltf')[0]; s = N(k, 'oak'); d = 'WoodenChair_01/textures/WoodenChair_01_'; g = grey(s, tex(s, d + 'diff_2k.jpg', False)); a = s.n.new('ShaderNodeSeparateColor'); s.l.new(tex(s, d + 'arm_2k.jpg'), a.inputs[0]); s.l.new(s.mix(s.ramp(g, .08, .34), (.006, .0058, .0052), (.072, .060, .047)), s.I['Base Color']); s.l.new(s.ramp(a.outputs[1], .2, .8, .24, .5), s.I['Roughness']); s.l.new(s.bump(s.noise(260., (1, 1, .08), 5), .35, .0008, relief(s, d + 'nor_gl_2k.jpg')), s.I['Normal']); o.data.materials.clear(); o.data.materials.append(S.mark(s.m, S.FIGURE)); o.rotation_mode = 'XYZ'; o.location = (0., 0., 0.); o.rotation_euler[2] += math.radians(13.); seat = o
    s = N(k, 'slab'); G = s.n.new('ShaderNodeNewGeometry').outputs['Position']; x, y, z = s.xyz(G); L = [s.ramp(s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('ADD', s.math('DIVIDE', q, w), o_)), .5)), .4965, .4990) for q, w, o_ in ((x, 1.5, .5), (y, 1.5, .2))]; j = s.math('MAXIMUM', *L); v = s.ramp(s.noise(55., detail=8, rough=.7, src=G), .30, .70); s.l.new(s.mix(v, (.050, .051, .048), (.064, .065, .061)), s.I['Base Color']); s.l.new(s.ramp(s.noise(30., detail=8, src=G, rough=.6), .34, .66, .50, .60), s.I['Roughness']); s.I['Specular IOR Level'].default_value = .28
    s.l.new(s.bump(s.noise(38., detail=7, src=G), .35, .003, s.bump(j, -1., .006)), s.I['Normal']); k.box('floor', (0, 8, -.1), (70, 70, .2), s.m)
    st = k.pbr('pier', (.045, .047, .044), .8, bump=.5, scale=3., cvar=.25, dist=.02, detail=9.)
    for sx in (-1, 1):
        for y in np.arange(4., 46., 6.5): k.cyl('pier', .75, 24., st, (sx * 6.6, y, 12.), n=40); k.box('plinth', (sx * 6.6, y, .35), (2.1, 2.1, .7), st, .05)
    src, aim = SHAFT['src'], SHAFT['aim']; lamp(k, lambda f: (src, aim, SHAFT['watt']), kind='SPOT', size=.085, cone=SHAFT['cone'], blend=.42); h_ = math.radians(SHAFT['cone'] * .40); motes(k, src, aim, h_, 70, st=.55, size=(.0011, .0024)); motes(k, src, aim, h_, 70, seed=8, st=.085, size=(.007, .016), soft=True)
    c_ = k.D.collections.new('seat'); c_.objects.link(seat)                                                                 # the same light once more, for the chair alone: the edges of posts, arms and tracery
    for p_, e_ in (((2.3, 3.4, 3.4), 2300.), ((-2.6, 2.8, 2.6), 1500.)): k.area(p_, (0, 0, 1.25), .35, 2.2, e_, COLD, only='seat')
    k.area((-7., 22., 20.), (0, 20, 0), 4, 4, 60., COLD, glossy=False, spread=60)                                          # somewhere far back a breath of light: the hall has an end, but one does not see it
    lens(k, lambda f: ((.07, -11.6 + .50 * f / 47, 1.50), (-.03, 0., 1.07), (0., 0., 1.1)), 80., 5.6)
SHAFT = dict(src=(1.9, 16.5, 12.6), aim=(0., -.75, .4), cone=9.6, watt=11000., st=.0058, size=1024)
def gobo(k):
    """what the lamp of the shaft sees: how far the light gets in every direction. With it the haze behind the tracery of the back is in shadow"""
    from mathutils import Vector; c = k.link(k.D.objects.new('eye', k.D.cameras.new('eye'))); c.location = SHAFT['src']; c.rotation_euler = (Vector(SHAFT['aim']) - Vector(SHAFT['src'])).to_track_quat('-Z', 'Y').to_euler(); c.data.sensor_fit = 'HORIZONTAL'; c.data.angle = math.radians(SHAFT['cone'] * 1.1); c.data.clip_end = 200; k.b.context.view_layer.update(); r, y, sc = k.sc.render, k.sc.cycles, k.sc; old = (sc.camera, r.resolution_x, r.resolution_y, r.resolution_percentage, y.samples, r.use_motion_blur, y.use_denoising); hid = [o for o in k.D.objects if o.name.startswith('motes')]
    sc.camera, r.resolution_x, r.resolution_y, r.resolution_percentage, y.samples, r.use_motion_blur, y.use_denoising = c, SHAFT['size'], SHAFT['size'], 100, 1, False, False; [setattr(o, 'hide_render', True) for o in hid]; r.filepath = T + '/gobo.exr'; r.use_file_extension = False; k.b.ops.render.render(write_still=True); np.save(T + '/gobo_cam.npy', np.array(c.matrix_world)); [setattr(o, 'hide_render', False) for o in hid]; sc.camera, r.resolution_x, r.resolution_y, r.resolution_percentage, y.samples, r.use_motion_blur, y.use_denoising = old
def air(a, D, f, path_):
    """light in the haze between lens and whatever stands behind, from the depth of the picture: no noise, no cost in the renderer"""
    import cv2; h, w = a.shape[:2]; M, mm = (lambda q: (q[:4], q[4, 0]))(np.load(path_)); g = 2 if w > 2000 else 1; W_, H_ = w // g, h // g; Z = next(v for n, v in D.items() if 'Depth' in n); Z = cv2.resize(np.minimum(Z, 90.), (W_, H_), interpolation=cv2.INTER_NEAREST) if g > 1 else np.minimum(Z, 90.)
    E = S.load(T + '/gobo.exr')[0]; far = cv2.erode(np.minimum(next(v for n, v in E.items() if 'Depth' in n), 90.).astype(np.float32), np.ones((1, 1))); Li = np.linalg.inv(np.load(T + '/gobo_cam.npy')); n = SHAFT['size']; kx = n / 2 / math.tan(math.radians(SHAFT['cone'] * 1.1 / 2)); tc = math.tan(math.radians(SHAFT['cone'] / 2)); y, x = np.mgrid[0:H_, 0:W_].astype(np.float32); d = np.stack([(x + .5 - W_ / 2) / (W_ * mm / 36), -(y + .5 - H_ / 2) / (W_ * mm / 36), -np.ones_like(x)], -1)
    A_ = (Li @ M).astype(np.float32); o = A_[:3, 3]; d = d @ A_[:3, :3].T; N_ = 76; z0, z1 = 5., 42.; r = np.random.default_rng(7); j = r.random((H_, W_)).astype(np.float32); vol = np.random.default_rng(2).random((24, 24, 24)).astype(np.float32); vol = np.stack([cv2.GaussianBlur(np.tile(v, (3, 3)), (0, 0), 1.1)[24:48, 24:48] for v in vol]); vol = (np.roll(vol, 1, 0) + 2 * vol + np.roll(vol, -1, 0)) / 4; vol = (vol - vol.mean()) / vol.std(); out = np.zeros((H_, W_), np.float32); L_ = np.linalg.norm(np.array(SHAFT['aim']) - np.array(SHAFT['src']))
    for i in range(N_):
        t = z0 * (z1 / z0) ** ((i + j) / N_); dt = t * math.log(z1 / z0) / N_; p = o + d * t[..., None]; q = -p[..., 2]; rr = np.hypot(p[..., 0], p[..., 1]) / np.maximum(q * tc, 1e-3); on = (rr < 1) & (t < Z) & (q > .5)
        if not on.any(): continue
        u, v = n / 2 + p[..., 0] / np.maximum(q, .1) * kx, n / 2 - p[..., 1] / np.maximum(q, .1) * kx; lit = cv2.remap((far > 0) * far, u.astype(np.float32), v.astype(np.float32), cv2.INTER_NEAREST) > q - .03; s_ = [p[..., 0] * 1.1 + f * .006, p[..., 1] * 1.1, p[..., 2] * .55 + f * .004]; c0 = np.floor(s_[2]).astype(int); fz = s_[2] - c0; smoke = sum(wz * cv2.remap(np.tile(vol.reshape(24 * 24, 24), (1, 1)), (s_[0] % 23).astype(np.float32), ((c0 + k_) % 24 * 24 + s_[1] % 23).astype(np.float32), cv2.INTER_LINEAR) for k_, wz in ((0, 1 - fz), (1, fz)))
        out += on * lit * dt * np.clip((1 - rr) / .55, 0, 1) * (.28 + .72 * np.clip((.62 - rr) / .50, 0, 1) ** 1.5) * (L_ / q) ** 2 * np.clip(1 + .30 * smoke, .2, 2.)
    out = cv2.GaussianBlur(out, (0, 0), 2.2 * W_ / 1920); out = cv2.resize(out, (w, h), interpolation=cv2.INTER_LINEAR) if g > 1 else out; return a + (out * SHAFT['st'])[..., None] * np.float32(COLD)
def beams(k, B, box, col):
    """two lamps in one piece of haze (two volumes that cross each other break): returns the socket of its strength"""
    from mathutils import Vector; m, n, l, o = k.nodes('haze'); s = N.__new__(N); s.m, s.n, s.l, s.o = m, n, l, o; s.c = n.new('ShaderNodeTexCoord'); G = n.new('ShaderNodeNewGeometry').outputs['Position']; tot = 0.
    def vec(op, a, b): q = n.new('ShaderNodeVectorMath'); q.operation = op; [s.l.new(v, q.inputs[i]) if hasattr(v, 'is_output') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return q.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH') else 'Vector']
    for p, a, half in B:
        u = (Vector(a) - Vector(p)).normalized(); d = vec('SUBTRACT', G, p); t = vec('DOT_PRODUCT', d, tuple(u)); r = s.math('SQRT', s.math('MAXIMUM', 0., s.math('SUBTRACT', vec('DOT_PRODUCT', d, d), s.math('MULTIPLY', t, t)))); q = s.math('DIVIDE', r, s.math('ADD', s.math('MULTIPLY', s.math('MAXIMUM', t, 0.), math.tan(half)), .055)); f = s.math('DIVIDE', .10, s.math('POWER', s.math('ADD', s.math('MAXIMUM', t, 0.), .32), 1.6)); tot = s.math('ADD', tot, s.math('MULTIPLY', s.math('MULTIPLY', s.math('POWER', s.ramp(q, 1.35, 0.), 1.6), f), s.ramp(t, -.05, .05)))
    v = n.new('ShaderNodeValue').outputs[0]; e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); l.new(s.math('MULTIPLY', s.math('MULTIPLY', tot, s.ramp(s.noise(1.4, detail=4, src=G), .28, .74, .45, 1.4)), v), e.inputs[1]); l.new(e.outputs[0], o.inputs['Volume']); m.cycles.emission_sampling = 'NONE'
    x0, x1, y0, y1, z0, z1 = box; c = k.box('haze', ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m); c.visible_shadow = c.visible_diffuse = c.visible_glossy = False; y_ = k.sc.cycles; y_.volume_biased = True; y_.volume_step_rate = .6; y_.volume_bounces = 0; return v
def motes(k, src, aim, half, n, seed=3, near=.45, st=2.2, size=(.0016, .0042), soft=False):
    """dust that hangs in the light and sinks"""
    from mathutils import Vector; r = np.random.default_rng(seed); a = Vector(aim) - Vector(src); L = a.length; u = a.normalized(); p = u.orthogonal().normalized(); q = u.cross(p); V, F = [], []
    for _ in range(n):
        t = L * (near + (1.02 - near) * r.random() ** .8); R = t * math.tan(half) * math.sqrt(r.random()); w = r.uniform(0, 6.283); c = Vector(src) + u * t + p * (R * math.cos(w)) + q * (R * math.sin(w)); e = r.uniform(*size) * (1 + (r.random() < .05)); i = len(V)
        V += [tuple(c + Vector(d) * e) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; F += [(i + a_, i + b_, i + c_) for a_, b_, c_ in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    m, e_ = k.emit('mote', COLD, st)
    if soft:                                                # out of focus: a round breath of light without an edge
        s = N.__new__(N); s.m, s.n, s.l, s.o = m, m.node_tree.nodes, m.node_tree.links, next(q for q in m.node_tree.nodes if q.type == 'OUTPUT_MATERIAL'); w = s.n.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; s.l.new(s.math('MULTIPLY', s.math('POWER', s.math('SUBTRACT', 1., w.outputs['Facing']), 2.2), st), e_.inputs[1]); t_, a_ = s.n.new('ShaderNodeBsdfTransparent'), s.n.new('ShaderNodeAddShader'); s.l.new(e_.outputs[0], a_.inputs[0]); s.l.new(t_.outputs[0], a_.inputs[1]); s.l.new(a_.outputs[0], s.o.inputs[0])
    o = k.mesh('motes', V, F, m, smooth=True)
    if soft: q_ = o.modifiers.new('s', 'SUBSURF'); q_.levels = q_.render_levels = 2
    o.visible_shadow = o.visible_glossy = o.visible_diffuse = False
    for f, z, x in ((-1, 0., 0.), (NOW[0], -.0011 * NOW[0], .0006 * NOW[0])): o.location = (x, 0, z); o.keyframe_insert('location', frame=f)
    S.straight_(o) if hasattr(S, 'straight_') else None; return o
# ---------------------------------------------------------------- 4 the king
def king(k):
    """the white king lies, the black one stands. The focus walks from one to the other; the light is warm and low, from behind"""
    from mathutils import Vector, Matrix; M = {o.name.split('.')[0]: o for o in model(k, 'chess_set/chess_set_2k.gltf')}; B, Wt = M['piece_king_black'], M['piece_king_white']
    for n_, o in M.items():
        if o not in (B, Wt): k.D.objects.remove(o)
    def turned(name, c0, c1, r0, r1, spec):
        s = N(k, name); rings = s.noise(70., (.08, .08, 1.), 5); g = s.noise(240., (1, 1, .07), 6); s.l.new(s.mix(s.ramp(g, .35, .65), c0, c1), s.I['Base Color']); s.l.new(s.ramp(s.noise(130., detail=7), .32, .68, r0, r1), s.I['Roughness']); s.I['Specular IOR Level'].default_value = spec; s.I['Coat Weight'].default_value = .5; s.I['Coat Roughness'].default_value = .16
        s.l.new(s.bump(s.math('ADD', s.math('MULTIPLY', g, .5), s.math('ADD', s.math('MULTIPLY', rings, .5), s.math('MULTIPLY', s.noise(1500., detail=3), .25))), .22, .00022), s.I['Normal']); return s.m
    eb = S.mark(turned('ebony', (.0035, .0032, .0030), (.012, .0095, .0075), .24, .42, .5), S.FIGURE); box = S.mark(turned('boxwood', (.46, .37, .26), (.62, .53, .40), .34, .52, .45), S.LETTER)
    for o, m in ((B, eb), (Wt, box)): o.data.materials.clear(); o.data.materials.append(m); q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 2; o.data.shade_smooth()
    k.b.context.view_layer.update(); bb = lambda o: [Vector(c) for c in o.bound_box]; h = max(c.z for c in bb(B)) - min(c.z for c in bb(B)); R = (max(c.x for c in bb(Wt)) - min(c.x for c in bb(Wt))) / 2; print('king', h, R, flush=True)
    # the board: single squares of wood, grain of each its own, seams
    q = .0585
    for i in range(-9, 10):
        for j in range(-7, 16):
            dark = (i + j) % 2; m = k.D.materials.get(f'w{dark}{(i * 7 + j * 3) % 4}')
            if not m:
                t = (i * 7 + j * 3) % 4; s = N(k, f'w{dark}{t}'); G = s.n.new('ShaderNodeNewGeometry').outputs['Position']; st = (1.1 + .3 * t, 14., 1) if t % 2 else (14., 1.1 + .3 * t, 1); g = s.noise(26., st, 7, G, .6); f_ = s.noise(150., st, 4, G); c0, c1 = ((.0035, .0024, .0018), (.012, .0075, .0048)) if dark else ((.040, .024, .014), (.085, .055, .034)); s.l.new(s.mix(s.ramp(s.math('ADD', s.math('MULTIPLY', g, .7), s.math('MULTIPLY', f_, .3)), .36, .64), c0, c1), s.I['Base Color']); s.l.new(s.ramp(s.noise(60., detail=6, src=G), .32, .68, .30, .46), s.I['Roughness']); s.I['Specular IOR Level'].default_value = .5; s.l.new(s.bump(s.math('ADD', f_, s.math('MULTIPLY', s.noise(900., detail=3, src=G), .3)), .16, .00015), s.I['Normal']); m = s.m
            k.box('sq', (i * q, j * q, -.004), (q - .00010, q - .00010, .008), m, .00016, 2)
    k.box('bed', (0, .2, -.010), (1.4, 1.6, .006), k.pbr('bed', (.002, .0015, .001), .9)); k.join([o for o in k.D.objects if o.name.startswith('sq')], 'board')
    B.matrix_world = Matrix.Translation((.0195, 4 * q - .004, 0)) @ Matrix.Rotation(math.radians(24), 4, 'Z'); B.location.z = -min((B.matrix_world @ c).z for c in bb(B)) if 0 else 0.
    Wt.matrix_world = Matrix.Translation((-.094, 1.75 * q, 0)) @ Matrix.Rotation(math.radians(61), 4, 'Z') @ Matrix.Rotation(math.radians(93.), 4, 'X'); k.b.context.view_layer.update(); dg = k.b.context.evaluated_depsgraph_get()
    for o in (B, Wt): e = o.evaluated_get(dg).to_mesh(); z = min((o.matrix_world @ v.co).z for v in e.vertices); o.location.z -= z
    k.dust(260, (-.16, .16), (-.05, .40), r=(.00003, .00010), z=.0001)
    c = (.0, .2, .03); way = lambda f: round_(c, .95, *path(f, (0, (154., 14.)), (47, (136., 17.))))
    for nm, e, who in (('kings', 5.2, [B, Wt]), ('wood', 2.6, [k.D.objects['board']])): l = lamp(k, lambda f: (way(f), (.0, .17, .035), e), size=.030, seen=nm == 'kings', spread=34., col=(1., .83, .64)); q_ = k.D.collections.new(nm); [q_.objects.link(o) for o in who]; l.light_linking.receiver_collection = q_       # one lamp; the wood gets half of it and does not mirror it: its glare was the brightest thing in the picture
    q_ = k.D.collections.new('white'); q_.objects.link(Wt); k.area((-.45, -.30, .22), (-.03, .09, .01), .30, .22, .16, (1., .90, .78)).light_linking.receiver_collection = q_       # what a wall gives back: the fallen one is white
    F0, F1 = (-.028, .95 * q, .018), (.0195, 4 * q - .012, h * .80)
    lens(k, lambda f: ((-.030 + .012 * f / 47, -.235 + .012 * f / 47, .050), (-.004, .2, .0445), mix(F0, F1, sm(f, 4., 2. + 45. * 18 / 33))), 62., 2.)
# ---------------------------------------------------------------- 5 the car
def car(k):
    """black on black, wet ground. A line of light grows along the body from tail to nose, then two lamps open in the haze"""
    M = model(k, 'black_supercar/black-supercar/black-supercar.glb'); D = k.D.materials
    def mat(name, c, r, metal=0., coat=0., spec=.5): m = k.pbr(name, c, r, metal, coat=coat, spec=spec); return m
    new = {'paint': mat('lack', (.0022, .0024, .0025), .20, 0., 1.), 'black': mat('blk', (.004, .004, .004), .42), 'red': mat('cal', (.010, .010, .010), .4), 'glass': mat('gls', (.0015, .0018, .0018), .04, 0., 1.), 'chrome': mat('chr', (.10, .105, .105), .22, 1.), 'rubber': mat('rub', (.006, .006, .006), .72), 'steel': mat('ste', (.06, .063, .064), .32, 1.), 'redlens': mat('rl', (.012, .002, .002), .15, 0., 1.), 'interior': mat('int', (.003, .003, .003), .8), 'seat': mat('sea', (.003, .003, .003), .8), 'white': mat('wht', (.004, .004, .004), .6), 'clearlens': mat('cl', (.004, .0045, .0045), .03, 0., 1.)}
    for m in new.values(): S.mark(m, S.FIGURE)
    blade, be = k.emit('drl', (.90, .97, 1.), 0.); S.mark(blade, S.LETTER)
    for o in M:
        for s_ in o.material_slots: s_.material = new.get(s_.material.name.split('.')[0], new['black']) if s_.material else new['black']
        if 'light blade' in o.name: o.data.materials.clear(); o.data.materials.append(blade)
        if 'body shell' in o.name or 'hood' in o.name.lower() or 'glass' in o.name.lower(): o.data.shade_smooth()
    for f in range(-1, NOW[0] + 1): be.inputs[1].default_value = 70. * sm(tau(f), 33., 38.); be.inputs[1].keyframe_insert('default_value', frame=f)
    m = S.asphalt(k, .72, .13, .55); k.box('ground', (0, 0, -.1), (80, 80, .2), m)
    # the line: a long thin lamp above the near shoulder of the car; its far end stands at the tail, its near end runs to the nose
    l = k.D.lights.new('line', 'AREA'); l.shape = 'RECTANGLE'; l.size_y = .10; l.color = COLD; o = k.link(k.D.objects.new('line', l)); o.visible_camera = False
    for f in range(-1, NOW[0] + 1): x1 = 3.1; x0 = x1 - .25 - 6.1 * sm(tau(f), 1., 31.); o.location = ((x0 + x1) / 2, -1.15, 2.35); o.rotation_euler = (math.radians(-22), 0, 0); l.size = x1 - x0; l.energy = 24. * (x1 - x0); [q.keyframe_insert(p, frame=f) for q, p in ((o, 'location'), (l, 'size'), (l, 'energy'))]
    c_ = k.D.collections.new('car'); [c_.objects.link(q) for q in M]; o.light_linking.receiver_collection = c_
    e_ = k.area((3.5, 5.5, 2.6), (0, .4, .9), 7., .25, 46., COLD, only='car'); [setattr(e_.data, 'energy', 2.5 + 52. * sm(tau(f), 6., 34.)) or e_.data.keyframe_insert('energy', frame=f) for f in range(-1, NOW[0] + 1)]                                                                  # a faint edge from behind: the roof has an end
    for y in (-.72, .72):
        p = (-2.25, y, .535); a = (-9.5, y * 1.2 + .5, .0); lamp(k, lambda f: (p, a, 260. * sm(f, 33., 37.)), kind='SPOT', size=.05, cone=34., blend=.9, col=(.90, .97, 1.))
    g = beams(k, [((-2.22, y, .535), (-9.5, y * 1.2 + .5, .0), math.radians(6.5)) for y in (-.72, .72)], (-13., -2.18, -3.2, 3.2, .03, 2.2), (.90, .97, 1.))
    for f in range(-1, NOW[0] + 1): g.default_value = .95 * sm(tau(f), 33., 38.); g.keyframe_insert('default_value', frame=f)
    lens(k, lambda f: ((-9.6 + .25 * f / 47, -7.0 + .2 * f / 47, .50), (-.75, -.1, .78), (-1.9, -.9, .6)), 92., 4.)
# ----------------------------------------------------------------
BOX = dict(king=(0., 1., 0., .93), lion=(.18, .81, 0., 1.), bust=(.09, .66, 0., .91))          # left, right, bottom, top: where there is anything at all
def render(name, fr, scale=1., spp=48):
    if not os.environ.get('WRITTEN'): NOW[:] = TAKE[name]
    k = S.kit(spp, scale); y = k.sc.cycles; y.denoising_quality = 'HIGH'; y.adaptive_min_samples = int(os.environ.get('AMIN', 0)) or max(4, int(spp) // 2); y.adaptive_threshold = float(os.environ.get('ATHR', .02)); globals()[name](k); d = f'{T}/{name}' + os.environ.get('TAG', ''); os.makedirs(d, exist_ok=True); k.sc.render.use_persistent_data = False; k.sc.view_layers[0].use_pass_z = True; print('built', flush=True)
    if name == 'chair': k.sc.frame_set(0); gobo(k)
    if os.environ.get('QUICK'): y.denoising_quality, y.denoising_prefilter, y.adaptive_min_samples = 'BALANCED', 'FAST', 4
    if scale >= 2: y.denoising_quality, y.denoising_prefilter, y.adaptive_min_samples = 'BALANCED', 'FAST', 4; b = BOX.get(name); r = k.sc.render; r.use_border = bool(b); r.use_crop_to_border = False; b and [setattr(r, 'border_' + q, v) for q, v in zip(('min_x', 'max_x', 'min_y', 'max_y'), b)]          # outside is nothing but black
    if os.environ.get('CROP'): r = k.sc.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (float(q) for q in os.environ['CROP'].split(','))
    for f in fr:
        p = f'{d}/{f:05d}.exr'
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        k.sc.frame_set(f); np.save(p[:-4] + '.npy', np.vstack([np.array(k.cam.matrix_world), [k.cam.data.lens, 0, 0, 0]])); k.sc.render.filepath = p + '.part'; k.sc.render.use_file_extension = False; t = time.time(); k.b.ops.render.render(write_still=True); os.replace(p + '.part', p); print(f'{name} {f} {time.time() - t:.0f} s', flush=True)
def film(a, f):
    """as the film will look: halation round the lights, soft corners, grain. Only for judging, the EXR stays clean"""
    import cv2; h, w = a.shape[:2]; q = cv2.resize(np.minimum(np.maximum(a - .45, 0), 8.), (w // 4, h // 4), interpolation=cv2.INTER_AREA); b = sum(g * cv2.GaussianBlur(q, (0, 0), s * w / 1920) for s, g in ((2.5, .10), (11, .06), (45, .035))) * np.float32((1.1, 1., .86)); a = a + cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC); y, x = np.mgrid[0:h, 0:w].astype(np.float32); a = a * (1 - .30 * np.clip(np.hypot((x / w - .5) * 1.5, (y / h - .5) * 1.3) - .35, 0, 1) ** 1.3)[..., None]
    e = S.enc(S.tone(a)); r = np.random.default_rng(f); g = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), .75 * w / 1920); return np.clip(e + (g * (.010 + .030 * np.sqrt(np.clip(e.mean(-1), 0, 1)) * (1 - e.mean(-1))))[..., None], 0, 1)
def finish(name, fr, d=None, o=None):
    import cv2; d = d or f'{T}/{name}' + os.environ.get('TAG', ''); o = o or f'{OUT}/{name}' + os.environ.get('TAG', ''); os.makedirs(o + '/mask', exist_ok=True)
    for f in fr:
        D, get = S.load(f'{d}/{f:05d}.exr'); a = np.maximum(get('Combined', 'RGB'), 0); a = air(a, D, f, f'{d}/{f:05d}.npy') if name == 'chair' else a; S.save_exr(f'{o}/{f:05d}.exr', a); cv2.imwrite(f'{o}/mask/{f:05d}.png', (np.clip(get('mask', 'RGB'), 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1]); cv2.imwrite(f'{o}/{f:05d}.jpg', (film(a, f) * 255 + .5).astype(np.uint8)[..., ::-1], [1, 95])
KIND = dict(proxy=('_p', 1., 8, '/proxy'), final=('_f', 2., 5, ''))           # raw folder, scale, samples, where it goes
def missing(todo):
    """what is still to do: a line is 'king final' or 'king final 4-33' (only these film frames)"""
    J = []
    for l in open(todo):
        w = l.split('#')[0].split()
        if len(w) < 2: continue
        tag, sc, spp, sub = KIND[w[1]]; o = f'{OUT}/{w[0]}{sub}'; fr = [f for f in (frames(w[2]) if len(w) > 2 else range(TAKE[w[0]][0])) if 0 <= f < TAKE[w[0]][0] and not os.path.exists(f'{o}/{f:05d}.jpg')]
        if fr: J.append((w[0], fr, tag, sc, spp, o))
    return J
def loop(todo):
    """one worker for everything, can be stopped and started again: `todo` is a file with lines 'king proxy', read anew before every chunk; threads from the file beside it. Raw files go as soon as their picture is done"""
    import subprocess as sp
    while True:
        J = missing(todo); job = J[0][:1] + (J[0][1][:6],) + J[0][2:] if J else None
        if not job: print('ALLDONE', flush=True); return
        n, fr, tag, sc, spp, o = job; p = os.path.join(os.path.dirname(todo), 'threads'); thr = open(p).read().strip() if os.path.exists(p) else '2'; t = time.time()
        r = sp.run(['nice', os.environ['BPY'], os.path.abspath(__file__), 'render', n, ','.join(map(str, fr)), str(sc), str(spp)], env={**os.environ, 'TAG': tag, 'THR': thr, 'FORCE': ''}, capture_output=True, text=True); d = f'{T}/{n}{tag}'; ok = [f for f in fr if os.path.exists(f'{d}/{f:05d}.exr')]
        if not ok: print('FAILED', n, r.stdout[-600:], r.stderr[-1500:], flush=True); return
        for f in ok: finish(n, [f], d, o); os.remove(f'{d}/{f:05d}.exr'); os.remove(f'{d}/{f:05d}.npy')
        print(f'{n} {tag} {ok[0]}-{ok[-1]} {(time.time() - t) / len(ok):.0f} s a picture, {thr} threads', time.strftime('%H:%M'), flush=True)
def sheet(names=NAMES):
    import cv2; rows = []
    for n in names:
        I = [cv2.imread(f'{OUT}/{n}/stills/{f:05d}.jpg') for f in STILLS]; rows.append(np.hstack([cv2.resize(i, (960, 540), interpolation=cv2.INTER_AREA) for i in I]))
        for f, i in zip(STILLS, I): y = i.astype(np.float32) @ np.float32((.114, .587, .299)) / 255; print(f'{n:6s} {f:2d}  median {np.median(y) * 100:4.1f} %   under 10 %: {(y < .10).mean() * 100:3.0f} %   over 50 %: {(y > .5).mean() * 100:4.1f} %')
    cv2.imwrite(f'{OUT}/stills.jpg', np.vstack(rows), [1, 93])
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'render': render(a[1], frames(a[2]), *(float(q) for q in a[3:5]))
    elif a[0] == 'finish': finish(a[1], frames(a[2]))
    elif a[0] == 'sheet': sheet(a[1:] or NAMES)
    elif a[0] == 'loop': loop(a[1])
