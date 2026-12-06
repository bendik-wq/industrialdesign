"""Holographic liquid-glass 3D text element, rendered with alpha in Blender (Cycles, CPU).
/opt/bpyenv/bin/python blender_holo.py "TEXT" OUT_DIR [frames=78] [width=1000] [samples=40]
Writes OUT_DIR/0001.png ... (RGBA). Animation: spins in with overshoot, floats, sinks out with a fade."""
import bpy, sys, math, os

TEXT = sys.argv[1]; OUT = sys.argv[2]
FR = int(sys.argv[3]) if len(sys.argv) > 3 else 78
W = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
SAMPLES = int(sys.argv[5]) if len(sys.argv) > 5 else 40
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.film_transparent = True; sc.cycles.film_transparent_glass = True
sc.render.resolution_x = W; sc.render.resolution_y = int(W * 0.5); sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.fps = 30; sc.frame_start = 1; sc.frame_end = FR
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -1.2
sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8

# world: soft studio gradient for reflections (hidden from camera by the transparent film)
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
nt = world.node_tree; bg = nt.nodes['Background']
grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'SPHERICAL'
mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (0.05, 0.02, 0.12, 1); ramp.color_ramp.elements[1].color = (1.0, 0.95, 0.85, 1)
for pos, c in ((0.3, (0.1, 0.7, 1.0)), (0.55, (0.9, 0.3, 1.0)), (0.8, (1.0, 0.75, 0.3))):
    e = ramp.color_ramp.elements.new(pos); e.color = (*c, 1)
mp.inputs['Scale'].default_value = (0.6, 0.6, 0.6)
nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])
nt.links.new(grad.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 0.5

# text
bpy.ops.object.text_add(location=(0, 0, 0)); txt = bpy.context.object
txt.data.body = TEXT; txt.data.font = bpy.data.fonts.load(FONT)
txt.data.align_x = 'CENTER'; txt.data.align_y = 'CENTER'
txt.data.extrude = 0.12; txt.data.bevel_depth = 0.035; txt.data.bevel_resolution = 6
txt.data.space_character = 1.04
txt.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.object.convert(target='MESH'); txt = bpy.context.object
bpy.ops.object.shade_smooth()
# fit text width to ~3.2 units
dims = txt.dimensions; s = 3.2 / max(dims.x, 0.01); txt.scale = (s, s, s)
bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS'); txt.location = (0, 0, 0)

# holographic liquid glass material: clear glass + thin-film iridescence + rainbow fresnel glow
mat = bpy.data.materials.new('holo'); mat.use_nodes = True; n = mat.node_tree.nodes; l = mat.node_tree.links
p = n['Principled BSDF']
p.inputs['Base Color'].default_value = (0.85, 0.92, 1.0, 1)
p.inputs['Roughness'].default_value = 0.04
p.inputs['IOR'].default_value = 1.45
p.inputs['Transmission Weight'].default_value = 0.7
for nm, v in (('Thin Film Thickness', 380.0), ('Thin Film IOR', 1.35)):
    if nm in p.inputs: p.inputs[nm].default_value = v
p.inputs['Coat Weight'].default_value = 0.6; p.inputs['Coat Roughness'].default_value = 0.02
lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
tco = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ')
l.new(tco.outputs['Object'], sep.inputs['Vector'])
def m(op, a, b):
    x = n.new('ShaderNodeMath'); x.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): x.inputs[i].default_value = v
        else: l.new(v, x.inputs[i])
    return x.outputs[0]
shimmer = n.new('ShaderNodeValue'); shimmer.outputs[0].default_value = 0.0
shimmer.outputs[0].keyframe_insert('default_value', frame=1)
shimmer.outputs[0].default_value = 1.6; shimmer.outputs[0].keyframe_insert('default_value', frame=FR)
fac = m('ADD', m('ADD', m('MULTIPLY', sep.outputs['X'], 0.32), m('MULTIPLY', sep.outputs['Z'], 0.55)),
        m('ADD', m('MULTIPLY', lw.outputs['Facing'], 0.6), shimmer.outputs[0]))
frac = m('FRACT', fac, 0.0)
rb = n.new('ShaderNodeValToRGB'); cr = rb.color_ramp; cr.interpolation = 'B_SPLINE'
cols = [(0.0, (0.2, 0.9, 1.0)), (0.25, (0.55, 0.4, 1.0)), (0.5, (1.0, 0.45, 0.85)), (0.75, (1.0, 0.85, 0.4)), (1.0, (0.2, 0.9, 1.0))]
cr.elements[0].position, cr.elements[0].color = cols[0][0], (*cols[0][1], 1)
cr.elements[1].position, cr.elements[1].color = cols[-1][0], (*cols[-1][1], 1)
for pos, c in cols[1:-1]:
    e = cr.elements.new(pos); e.color = (*c, 1)
l.new(frac, rb.inputs['Fac'])
l.new(rb.outputs['Color'], p.inputs['Emission Color'])
l.new(m('ADD', 0.35, m('MULTIPLY', lw.outputs['Fresnel'], 2.0)), p.inputs['Emission Strength'])
l.new(rb.outputs['Color'], p.inputs['Base Color'])
txt.data.materials.append(mat)

# holographic ring orbiting behind the text
bpy.ops.mesh.primitive_torus_add(major_radius=1.25, minor_radius=0.022, location=(0, 0.6, 0), rotation=(math.radians(72), 0, 0))
ring = bpy.context.object; bpy.ops.object.shade_smooth(); ring.data.materials.append(mat)
ring.scale = (1.55, 1.0, 1.0)

# lights: cool key, magenta and cyan rims for the hologram sheen
def area(name, loc, rot, energy, col, size):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.object; o.data.energy = energy; o.data.color = col; o.data.size = size; return o
area('key', (0, -4, 3), (55, 0, 0), 120, (0.9, 0.95, 1.0), 4)
area('rimL', (-4, 1.5, 1), (80, 0, -70), 160, (1.0, 0.35, 0.85), 2)
area('rimR', (4, 1.5, -0.5), (95, 0, 70), 160, (0.25, 0.85, 1.0), 2)

# camera
bpy.ops.object.camera_add(location=(0, -7.2, 0), rotation=(math.radians(90), 0, 0))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 70

# animation on an empty parent: spin in with overshoot, float, sink out
bpy.ops.object.empty_add(location=(0, 0, 0)); rig = bpy.context.object
txt.parent = rig; ring.parent = rig
IN, OUTF = 16, 14
def key(f, rz, sc_, z, rx=0):
    rig.rotation_euler = (math.radians(rx), 0, math.radians(rz)); rig.scale = (sc_,) * 3; rig.location.z = z
    rig.keyframe_insert('rotation_euler', frame=f); rig.keyframe_insert('scale', frame=f); rig.keyframe_insert('location', frame=f)
key(1, -60, 0.6, -0.25, 12)
key(IN, 8, 1.04, 0.02, -3)
key(IN + 6, -2, 0.99, 0.0, 1)
key(FR - OUTF, 6, 1.0, 0.06, -2)
key(FR, 40, 0.75, 0.55, -14)
for fc in rig.animation_data.action.fcurves if hasattr(rig.animation_data.action, 'fcurves') else []:
    for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'
# ring keeps spinning
ring.rotation_mode = 'XYZ'
ring.rotation_euler = (math.radians(72), 0, 0); ring.keyframe_insert('rotation_euler', frame=1)
ring.rotation_euler = (math.radians(80), math.radians(10), math.radians(6)); ring.keyframe_insert('rotation_euler', frame=FR)

sc.render.filepath = os.path.join(OUT, '')
bpy.ops.render.render(animation=True)
print('rendered', FR, 'frames to', OUT)
