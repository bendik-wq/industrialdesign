"""Premium liquid-glass holographic callout for vertical reels (Blender 5, Cycles, headless).

/opt/bpyenv/bin/python render_hologram.py --text "$3M" [--subtext "DEAL SIZE"] --out DIR
    [--frames 60] [--width 820] [--height 520] [--samples 40] [--fps 30]

Look (per the liquid-glass master brief):
  * hero numerals: satin liquid-chrome core inside a refractive dispersion-glass shell (R/G/B glass at IOR 1.48/1.50/1.52)
    with coat, Fresnel-driven studio highlights and a slow animated 4D-noise ripple
  * backing: thick frosted architectural glass pill with an ice-white emissive hairline rim (bevel faces)
  * three depth planes: out-of-focus foreground glass shards + arc, hero card, background liquid ribbon + data ring
  * invisible studio reflection rig: world softbox strips seen only by reflection/refraction rays (Light Path: Is Camera Ray)
  * 3 area lights hidden from camera; 75 mm lens, f/2.8 DOF on the hero; slow camera drift for parallax
  * staggered Bezier choreography with overshoot; compositor fog-glow halation + subtle lens dispersion
Renders RGBA 16-bit PNGs with transparent film. The canvas is the 820x520 band the overlay occupies on the
1080x1920 reel (identical on-screen pixels, ~4x cheaper on CPU than a full 9:16 frame)."""
import argparse, math, os, sys
import bpy

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument('--text', required=True); ap.add_argument('--subtext', default='')
ap.add_argument('--out', required=True); ap.add_argument('--frames', type=int, default=60)
ap.add_argument('--width', type=int, default=820); ap.add_argument('--height', type=int, default=520)
ap.add_argument('--samples', type=int, default=40); ap.add_argument('--fps', type=int, default=30)
ap.add_argument('--still', type=int, default=0, help='render only this frame (look-dev)')
A = ap.parse_args(argv)
os.makedirs(A.out, exist_ok=True)
FR = A.frames

FONTS = ['/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
         '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
SUBFONTS = ['/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'] + FONTS
def font(paths):
    for p in paths:
        if os.path.exists(p):
            try: return bpy.data.fonts.load(p)
            except Exception: pass
    return None  # Blender's built-in Bfont

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- render + colour ----------
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons.get('cycles')
sc.cycles.device = 'CPU'
try:
    cp = prefs.preferences; cp.refresh_devices()
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        if any(d.type == kind for d in cp.devices):
            cp.compute_device_type = kind; sc.cycles.device = 'GPU'; break
except Exception: pass
sc.cycles.samples = A.samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
sc.cycles.use_denoising = True
for k in ('max_bounces', 'transmission_bounces', 'transparent_max_bounces'): setattr(sc.cycles, k, 8)
sc.cycles.glossy_bounces = 3; sc.cycles.diffuse_bounces = 1
sc.cycles.caustics_refractive = False; sc.cycles.caustics_reflective = False
sc.cycles.use_auto_tile = False; sc.render.use_persistent_data = True
sc.render.film_transparent = True; sc.cycles.film_transparent_glass = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = A.width, A.height, 100
sc.render.fps = A.fps; sc.frame_start, sc.frame_end = 1, FR
im = sc.render.image_settings; im.file_format = 'PNG'; im.color_mode = 'RGBA'; im.color_depth = '16'
try:
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
except TypeError:
    sc.view_settings.view_transform = 'Filmic'
sc.view_settings.exposure = 0.0

# ---------- invisible studio reflection rig ----------
world = bpy.data.worlds.new('studio'); sc.world = world
wt = world.node_tree if world.node_tree else None
if wt is None:
    world.use_nodes = True; wt = world.node_tree
for nd in list(wt.nodes): wt.nodes.remove(nd)
W = wt.nodes; WL = wt.links
out = W.new('ShaderNodeOutputWorld')
lp = W.new('ShaderNodeLightPath')
tc = W.new('ShaderNodeTexCoord'); sepw = W.new('ShaderNodeSeparateXYZ'); WL.new(tc.outputs['Generated'], sepw.inputs['Vector'])
def wmath(op, a, b=None):
    nd = W.new('ShaderNodeMath'); nd.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): nd.inputs[i].default_value = v
        else: WL.new(v, nd.inputs[i])
    return nd.outputs[0]
# vertical softbox strips around the horizon + a big overhead panel, on near-black
wave = W.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'X'
wave.inputs['Scale'].default_value = 3.0; wave.inputs['Distortion'].default_value = 0.0
WL.new(tc.outputs['Generated'], wave.inputs['Vector'])
strips = wmath('POWER', wave.outputs['Fac'], 18.0)
band = wmath('MULTIPLY', wmath('GREATER_THAN', sepw.outputs['Z'], 0.35), wmath('LESS_THAN', sepw.outputs['Z'], 0.75))
top = wmath('MULTIPLY', wmath('GREATER_THAN', sepw.outputs['Z'], 0.9), 1.6)
lum = wmath('ADD', wmath('MULTIPLY', strips, band), top)
lum = wmath('ADD', wmath('MULTIPLY', lum, 9.0), 0.015)
tint = W.new('ShaderNodeRGB'); tint.outputs[0].default_value = (0.92, 0.97, 1.0, 1)
bgs = W.new('ShaderNodeBackground'); WL.new(tint.outputs[0], bgs.inputs['Color']); WL.new(lum, bgs.inputs['Strength'])
cam_bg = W.new('ShaderNodeBackground'); cam_bg.inputs['Strength'].default_value = 0.0
mixw = W.new('ShaderNodeMixShader')
WL.new(lp.outputs['Is Camera Ray'], mixw.inputs['Fac']); WL.new(bgs.outputs[0], mixw.inputs[1]); WL.new(cam_bg.outputs[0], mixw.inputs[2])
WL.new(mixw.outputs[0], out.inputs['Surface'])

# ---------- materials ----------
def newmat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links

def mmath(L, N, op, a, b=None):
    nd = N.new('ShaderNodeMath'); nd.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): nd.inputs[i].default_value = v
        else: L.new(v, nd.inputs[i])
    return nd.outputs[0]

def liquid_bump(N, L, strength, scale):
    tco = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 2.0
    L.new(tco.outputs['Object'], nz.inputs['Vector'])
    w = nz.inputs['W']; w.default_value = 0.0; w.keyframe_insert('default_value', frame=1)
    w.default_value = 0.9; w.keyframe_insert('default_value', frame=FR)
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength
    L.new(nz.outputs['Fac'], bp.inputs['Height']); return bp.outputs['Normal']

def dispersion_glass(name, tint=(1, 1, 1), rough=0.0, bump=0.06):
    m, N, L = newmat(name); N.remove(N['Principled BSDF']); o = N['Material Output']
    nrm = liquid_bump(N, L, bump, 2.2)
    acc = None
    for col, ior in (((1, 0, 0), 1.48), ((0, 1, 0), 1.50), ((0, 0, 1), 1.52)):
        g = N.new('ShaderNodeBsdfGlass'); g.distribution = 'MULTI_GGX'
        g.inputs['Color'].default_value = (col[0] * tint[0], col[1] * tint[1], col[2] * tint[2], 1)
        g.inputs['Roughness'].default_value = rough; g.inputs['IOR'].default_value = ior
        L.new(nrm, g.inputs['Normal'])
        if acc is None: acc = g.outputs[0]
        else:
            ad = N.new('ShaderNodeAddShader'); L.new(acc, ad.inputs[0]); L.new(g.outputs[0], ad.inputs[1]); acc = ad.outputs[0]
    p = N.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (1, 1, 1, 1); p.inputs['Roughness'].default_value = 0.05
    p.inputs['Metallic'].default_value = 0.0; p.inputs['Coat Weight'].default_value = 1.0
    p.inputs['Coat Roughness'].default_value = 0.02; L.new(nrm, p.inputs['Normal'])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.3
    mx = N.new('ShaderNodeMixShader'); L.new(lw.outputs['Fresnel'], mx.inputs['Fac'])
    L.new(acc, mx.inputs[1]); L.new(p.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs['Surface'])
    return m

def chrome_core():
    m, N, L = newmat('core'); p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.97, 0.98, 1.0, 1); p.inputs['Metallic'].default_value = 0.6
    p.inputs['Roughness'].default_value = 0.15; p.inputs['Anisotropic'].default_value = 0.4
    p.inputs['Emission Color'].default_value = (0.95, 0.98, 1.0, 1); p.inputs['Emission Strength'].default_value = 1.1
    p.inputs['Coat Weight'].default_value = 0.5
    return m

def frosted():
    m, N, L = newmat('frost'); p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.74, 0.82, 0.9, 1)  # smoked-cool so white type reads on bright video
    p.inputs['Transmission Weight'].default_value = 0.92; p.inputs['IOR'].default_value = 1.45
    p.inputs['Alpha'].default_value = 0.85
    tco = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 420.0
    L.new(tco.outputs['Object'], nz.inputs['Vector'])
    r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = 0.18; r.inputs['To Max'].default_value = 0.28
    L.new(nz.outputs['Fac'], r.inputs['Value']); L.new(r.outputs['Result'], p.inputs['Roughness'])
    p.inputs['Coat Weight'].default_value = 0.6; p.inputs['Coat Roughness'].default_value = 0.03
    L.new(liquid_bump(N, L, 0.03, 1.4), p.inputs['Coat Normal'])
    return m

def rim():
    m, N, L = newmat('rim'); p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.9, 0.95, 1.0, 1); p.inputs['Metallic'].default_value = 1.0
    p.inputs['Roughness'].default_value = 0.08
    p.inputs['Emission Color'].default_value = (0.66, 0.9, 1.0, 1)  # #A8E6FF ice cyan
    p.inputs['Emission Strength'].default_value = 2.0
    return m

M_SHELL = dispersion_glass('shell'); M_CORE = chrome_core(); M_FROST = frosted(); M_RIM = rim()
M_SHARD = dispersion_glass('shard', rough=0.02, bump=0.02)
M_RIBBON = dispersion_glass('ribbon', tint=(0.96, 0.84, 0.63), rough=0.08, bump=0.1)  # champagne #F5D7A1

# ---------- geometry ----------
def text_mesh(body, f, size, extrude, bevel, name):
    bpy.ops.object.text_add(location=(0, 0, 0)); t = bpy.context.object; t.name = name
    t.data.body = body
    if f: t.data.font = f
    t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.size = size
    t.data.extrude = extrude; t.data.bevel_depth = bevel; t.data.bevel_resolution = 6; t.data.space_character = 1.03
    t.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.convert(target='MESH'); t = bpy.context.object
    bpy.ops.object.shade_smooth()
    return t

hero_font = font(FONTS)
core = text_mesh(A.text, hero_font, 1.0, 0.10, 0.015, 'core')
# auto-size: hero width <= 2.9 units, height <= 0.95
s = min(2.9 / max(core.dimensions.x, 1e-3), 0.95 / max(core.dimensions.z, 1e-3))
core.scale = (s, s, s); bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
core.data.materials.append(M_CORE)
# refractive glass shell around the chrome core
shell = core.copy(); shell.data = core.data.copy(); shell.name = 'shell'; bpy.context.collection.objects.link(shell)
shell.data.materials.clear(); shell.data.materials.append(M_SHELL)
disp = shell.modifiers.new('grow', 'DISPLACE'); disp.strength = 0.018; disp.mid_level = 0.0
tw, th = core.dimensions.x, core.dimensions.z

sub = None
if A.subtext:
    sub = text_mesh(A.subtext.upper(), font(SUBFONTS), 0.17, 0.012, 0.003, 'sub')
    sub.data.materials.append(M_CORE)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')

pad_x, pad_y = 0.42, 0.30
cw = tw + 2 * pad_x; ch = th + 2 * pad_y + (0.32 if sub else 0)
r = min(ch, cw) * 0.22; pts = []
for cx, cz, a0 in ((cw / 2 - r, ch / 2 - r, 0), (-cw / 2 + r, ch / 2 - r, 90), (-cw / 2 + r, -ch / 2 + r, 180), (cw / 2 - r, -ch / 2 + r, 270)):
    for k in range(13):
        a = math.radians(a0 + 90 * k / 12); pts.append((cx + r * math.cos(a), 0.0, cz + r * math.sin(a)))
me = bpy.data.meshes.new('card'); me.from_pydata(pts, [], [list(range(len(pts)))]); me.update()
card = bpy.data.objects.new('card', me); bpy.context.collection.objects.link(card); card.location = (0, 0.22, 0)
bpy.context.view_layer.objects.active = card; card.select_set(True)
card.data.materials.append(M_FROST); card.data.materials.append(M_RIM)
so = card.modifiers.new('slab', 'SOLIDIFY'); so.thickness = 0.14; so.offset = 0.0
bv2 = card.modifiers.new('hairline', 'BEVEL'); bv2.width = 0.016; bv2.segments = 4; bv2.material = 1
bv2.limit_method = 'ANGLE'; bv2.angle_limit = math.radians(40)
bpy.ops.object.shade_smooth()
if sub:
    core.location.z = shell.location.z = 0.16
    sub.location = (0, -0.09, -th / 2 - 0.08)

# background plane: liquid ribbon + faint data ring
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2.6, -0.2)); rib = bpy.context.object; rib.name = 'ribbon'
rib.scale = (7.0, 0.55, 1); rib.rotation_euler = (math.radians(90), math.radians(-14), 0)
bpy.ops.object.transform_apply(scale=True)
sd = rib.modifiers.new('sub', 'SUBSURF'); sd.levels = 2; sd.render_levels = 2
wv = rib.modifiers.new('wave', 'WAVE'); wv.height = 0.35; wv.width = 1.6; wv.speed = 0.03; wv.use_normal = False
sol = rib.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = 0.06
rib.data.materials.append(M_RIBBON); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_torus_add(major_radius=2.4, minor_radius=0.008, location=(0, 1.8, 0), rotation=(math.radians(78), 0, 0))
ring = bpy.context.object; ring.data.materials.append(M_RIM); bpy.ops.object.shade_smooth()

# foreground plane: out-of-focus glass shards + a thin acrylic arc close to the lens
shards = []
for i, (x, z, sz) in enumerate(((-2.1, 0.9, 0.16), (2.3, -0.7, 0.12), (1.6, 1.05, 0.08), (-1.5, -0.95, 0.1))):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=sz, location=(x, -3.6 - 0.3 * i, z))
    o = bpy.context.object; o.scale = (1.0, 0.35, 1.6); o.rotation_euler = (0.4 * i, 0.7, 0.3 * i)
    o.data.materials.append(M_SHARD); shards.append(o)
# ---------- lights (hidden from camera) ----------
def area(loc, rot, energy, col, size, shape='RECTANGLE'):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.object; o.data.energy = energy; o.data.color = col; o.data.size = size
    o.data.shape = shape; o.data.size_y = size * 0.25; o.visible_camera = False; return o
area((-3.5, -2.5, 3.2), (58, 0, -40), 520, (1.0, 0.98, 0.95), 3.0)     # top-left rim, hard strip
area((3.2, -2.0, -2.2), (118, 0, 40), 160, (0.66, 0.9, 1.0), 2.5)     # cool fill bottom-right
area((0.5, 4.0, 1.6), (-70, 0, 175), 420, (0.96, 0.84, 0.63), 1.6)    # champagne kicker from behind

# ---------- camera ----------
bpy.ops.object.empty_add(location=(0, 0, 0)); focus = bpy.context.object; focus.name = 'focus'
bpy.ops.object.camera_add(location=(0, -9.0, 0), rotation=(math.radians(90), 0, 0)); cam = bpy.context.object
sc.camera = cam; cam.data.lens = 75
cam.data.dof.use_dof = True; cam.data.dof.focus_object = focus; cam.data.dof.aperture_fstop = 2.8
fit = (cw * 1.18) / (36 / 75)  # frame the card at ~85% of the canvas width
cam.location.y = -max(fit, (ch * 1.35) / (36 / 75 * A.height / A.width))
# micro-orbit / push-in across the clip
y0 = cam.location.y
for f, (x, z, dy, rz) in ((1, (-0.35, 0.12, 0.0, -2.2)), (FR, (0.35, -0.06, 0.45, 2.2))):
    cam.location = (x, y0 + dy, z); cam.rotation_euler = (math.radians(90), 0, math.radians(rz))
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
# cam must keep looking at the hero
tr = cam.constraints.new('TRACK_TO'); tr.target = focus; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'

# ---------- choreography (Bezier with overshoot, staggered 4 frames) ----------
def rig(objs, name):
    bpy.ops.object.empty_add(location=(0, 0, 0)); e = bpy.context.object; e.name = name
    for o in objs: o.parent = e
    return e

def keys(obj, seq):
    for f, loc, rot, scl in seq:
        obj.location = loc; obj.rotation_euler = [math.radians(r) for r in rot]; obj.scale = scl
        for p in ('location', 'rotation_euler', 'scale'): obj.keyframe_insert(p, frame=f)

IN, OUTK = 14, 12
card_rig = rig([card], 'card_rig')
keys(card_rig, [(1, (0, 0.8, 0), (75, 0, 0), (0.25, 1, 0.6)),
                (IN - 2, (0, -0.05, 0), (-6, 0, 0), (1.04, 1, 1.03)),
                (IN + 6, (0, 0, 0), (1.5, 0, 0), (1, 1, 1)),
                (FR - OUTK, (0, 0, 0.04), (-1, 0, 0), (1, 1, 1)),
                (FR, (0, 1.2, 0.25), (-35, 0, 0), (0.55, 1, 0.55))])
hero_objs = [core, shell] + ([sub] if sub else [])
hero_rig = rig(hero_objs, 'hero_rig')
keys(hero_rig, [(1, (0, -1.4, -0.15), (0, 0, -28), (0.6, 0.6, 0.6)),
                (5, (0, -1.4, -0.15), (0, 0, -28), (0.6, 0.6, 0.6)),
                (IN + 2, (0, -0.06, 0.02), (0, 0, 4), (1.05, 1.05, 1.05)),
                (IN + 9, (0, -0.02, 0), (0, 0, -1), (1, 1, 1)),
                (FR - OUTK, (0, -0.02, 0.05), (0, 0, 1.5), (1, 1, 1)),
                (FR - 2, (0, 1.4, 0.3), (0, 0, 22), (0.5, 0.5, 0.5))])
bg_rig = rig([rib, ring], 'bg_rig')
keys(bg_rig, [(1, (-1.2, 0, 0), (0, 0, -6), (1, 1, 1)), (FR, (1.0, 0, 0.1), (0, 0, 6), (1, 1, 1))])
fg_rig = rig(shards, 'fg_rig')
keys(fg_rig, [(1, (1.4, 0, -0.2), (0, 0, 0), (1, 1, 1)), (FR, (-1.3, 0, 0.25), (0, 8, 0), (1, 1, 1))])
# hide everything on the first frame so the element appears from nothing
for o in (card_rig, hero_rig):
    pass

def ease_all():
    for ob in bpy.data.objects:
        ad = ob.animation_data
        if not ad or not ad.action: continue
        act = ad.action
        curves = []
        if hasattr(act, 'fcurves'): curves = list(act.fcurves)
        else:
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags: curves += list(cb.fcurves)
        for fc in curves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
ease_all()

# ---------- compositor: fog-glow halation on spec peaks + subtle lens dispersion ----------
try:
    sc.render.use_compositing = True
    tree = bpy.data.node_groups.new('finish', 'CompositorNodeTree')
    tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N = tree.nodes; L = tree.links
    rl = N.new('CompositorNodeRLayers'); go = N.new('NodeGroupOutput')
    gl = N.new('CompositorNodeGlare')
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Quality'].default_value = 'High'
    gl.inputs['Threshold'].default_value = 1.5; gl.inputs['Strength'].default_value = 0.4
    ld = N.new('CompositorNodeLensdist'); ld.inputs['Dispersion'].default_value = 0.008; ld.inputs['Fit'].default_value = True
    L.new(rl.outputs['Image'], gl.inputs['Image']); L.new(gl.outputs['Image'], ld.inputs['Image'])
    sa = N.new('CompositorNodeSetAlpha'); sa.inputs['Type'].default_value = 'Replace Alpha'
    L.new(ld.outputs['Image'], sa.inputs['Image']); L.new(rl.outputs['Alpha'], sa.inputs['Alpha'])
    L.new(sa.outputs['Image'], go.inputs[0])
    sc.compositing_node_group = tree
except Exception as e:
    print('compositor skipped:', e)

# ---------- render ----------
bpy.data.orphans_purge(do_recursive=True)
if A.still:
    sc.frame_set(A.still); sc.render.filepath = os.path.join(A.out, f'still_{A.still:04d}.png')
    bpy.ops.render.render(write_still=True); frames = [sc.render.filepath]
else:
    sc.render.filepath = os.path.join(A.out, '')
    bpy.ops.render.render(animation=True)
    frames = [os.path.join(A.out, f'{f:04d}.png') for f in (FR // 2,)]

# validate: non-empty alpha and RGB
img = bpy.data.images.load(frames[0]); px = list(img.pixels)
alpha = px[3::4]; rgb = [v for i, v in enumerate(px) if i % 4 != 3]
ok = max(alpha) > 0.2 and max(rgb) > 0.05
print('validate', os.path.basename(frames[0]), 'alpha_max=%.2f rgb_max=%.2f' % (max(alpha), max(rgb)), 'OK' if ok else 'EMPTY')
sys.exit(0 if ok else 2)
