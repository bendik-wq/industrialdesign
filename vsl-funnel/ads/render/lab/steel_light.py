"""STEEL LIGHT: the blocks of block_words.py with every lamp in a picture of its own, so that a light can wander, swing behind or die on a letter without a new render. How-to: steel_light.md
    $BPY    steel_light.py render VIEW FRAMES SCALE SPP    VIEW = see VIEWS, FRAMES as in block_words.py (0 = first word, 42 = second)  -> $LF/tmp/steel/VIEW/FFFFF.exr (noisy, one layer a lamp)
    python3 steel_light.py clean VIEW FRAMES               the denoiser on every lamp apart (library inside Blender's module)              -> $LF/tmp/steel/VIEW/FFFFF.npz (float16, linear, BGR; masks of the letters)
All lamps are white here; colour and strength belong to the edit."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LF = os.environ['LF']; T = LF + '/tmp/steel'; PXM = 1742 * 1.6
# view: eye above the desk, metres from the lens to the letters, side of the lens, where the feet stand in the picture (y), where the middle of the word stands (x), stretch of the picture that is rendered (y0, y1), aperture, paper on the desk, turned round
VIEWS = dict(front=dict(eye=.150, d=1.653, x=0., feet=1400., cx=540., y=(1130, 1800), f=9., paper=False), paper=dict(eye=.150, d=1.653, x=0., feet=1400., cx=540., y=(1130, 1800), f=9., paper=True),
             close=dict(eye=.175, d=.86, x=-.115, feet=1330., cx=540., y=(850, 1800), f=5.6, paper=True), macro=dict(eye=.100, d=.49, x=-.365, at=-.236, feet=1500., cx=400., y=(560, 1800), f=5.6, paper=False), back=dict(eye=.150, d=1.653, x=0., feet=1400., cx=540., y=(1130, 1800), f=9., paper=False, turn=180.))
BAND = (-.48, -.32, -.16, 0., .16, .32, .48)                # the wandering lamp stands at these places (metres to the side)
LAMPS = [f'band{i}' for i in range(len(BAND))] + ['key', 'side', 'right', 'lens', 'behind', 'rim', 'cold', 'top', 'env']
def rig(k):
    """every lamp in its own light group"""
    vl = k.sc.view_layers[0]; [vl.lightgroups.add(name=n) for n in LAMPS]
    def a(name, *q, **w): o = k.area(*q, (1, 1, 1), **w); o.lightgroup = name; return o
    for i, x in enumerate(BAND): a(f'band{i}', (x, -.34, .42), (x * .9, 0, .06), .05, .16, 1.6, only='steel')             # near and small: on brushed metal it draws one upright band, about a letter wide
    a('key', (-.62, -.62, .52), (-.05, 0, .07), .10, .20, 8., only='steel')                                              # the lamp of the desk, front left, above
    a('side', (-1.10, -.10, .15), (0, 0, .07), .05, .40, 6., only='steel'); a('right', (.95, -.38, .22), (.1, 0, .07), .05, .40, 4., only='steel')      # both graze: edges and the insides of the letters
    a('lens', (-.30, -1.45, .16), (0, 0, .07), .20, .30, 6., only='steel')
    a('behind', (-.30, .52, .36), (0, 0, .03), .05, .05, 7., glossy=False); a('rim', (-.46, .44, .30), (0, 0, .07), .06, .06, 5., only='steel'); a('cold', (.10, .62, .60), (0, .02, .10), 1.2, .14, 5., only='steel')      # behind lights everything: the letters throw their shadow at us
    if k.D.objects.get('paper'): c = k.D.collections.get('sheet') or k.D.collections.new('sheet'); c.objects.link(k.D.objects['paper']); a('top', (.20, -.75, .80), (0, -.2, 0), .30, .30, 9., only='sheet')          # the same light, for the sheet alone
    k.world.inputs[1].default_value = 0.; k.sc.world.lightgroup = 'env'
def steel(k):
    """brushed level all round; long scratches of three strengths, a plate that is not quite flat (the light bends on it), edges ground sharp"""
    m, n, l, o = k.nodes('steel'); c = n.new('ShaderNodeTexCoord'); P = 'Object'
    def noise(scale, det, st=(1, 1, 1)):
        g = n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = st; l.new(c.outputs[P], g.inputs[0]); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = det; l.new(g.outputs[0], t.inputs['Vector']); return t.outputs[0]
    def rng(src, a, b, lo, hi): r = n.new('ShaderNodeMapRange'); [setattr(r.inputs[i], 'default_value', q) for i, q in ((1, a), (2, b), (3, lo), (4, hi))]; l.new(src, r.inputs[0]); return r.outputs[0]
    def bump(src, s, d, nrm): b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = s; b.inputs['Distance'].default_value = d; l.new(src, b.inputs['Height']); l.new(nrm, b.inputs['Normal']); return b.outputs[0]
    fine, long_, wave, cloud = noise(1500, 5, (.012, .012, 1)), noise(420, 2, (.004, .004, 1)), noise(14, 1), noise(30, 5)
    bv = n.new('ShaderNodeBevel'); bv.samples = 8; bv.inputs[0].default_value = .0010; q = n.new('ShaderNodeNewGeometry'); d = n.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; l.new(q.outputs['Normal'], d.inputs[0]); l.new(bv.outputs[0], d.inputs[1]); worn = rng(d.outputs['Value'], .80, .985, 1, 0)
    nr = bump(fine, .30, .0001, bump(long_, .25, .0002, bump(wave, .12, .0015, bv.outputs[0]))); p = n.new('ShaderNodeBsdfPrincipled'); I = p.inputs; I['Metallic'].default_value = 1.; I['Anisotropic'].default_value = .78; v = n.new('ShaderNodeCombineXYZ'); v.inputs[2].default_value = 1; l.new(v.outputs[0], I['Tangent']); l.new(nr, I['Normal'])
    x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; C = [a for a in x.inputs if a.type == 'RGBA']; C[1].default_value = (.86, .86, .86, 1); hv = n.new('ShaderNodeHueSaturation'); hv.inputs['Color'].default_value = (.50, .50, .51, 1); mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l.new(rng(fine, .34, .66, .70, 1.25), mu.inputs[0]); l.new(rng(cloud, .3, .7, .86, 1.10), mu.inputs[1]); l.new(mu.outputs[0], hv.inputs['Value']); l.new(worn, x.inputs[0]); l.new(hv.outputs[0], C[0]); l.new([a for a in x.outputs if a.type == 'RGBA'][0], I['Base Color']); l.new(rng(cloud, .3, .7, .235, .315), I['Roughness']); l.new(p.outputs[0], o.inputs[0])
    oi = n.new('ShaderNodeObjectInfo')                       # which letter: five soft-edged masks
    for i in range(5): e = n.new('ShaderNodeMath'); e.operation = 'COMPARE'; e.inputs[1].default_value = i + 1; e.inputs[2].default_value = .4; l.new(oi.outputs['Object Index'], e.inputs[0]); a = n.new('ShaderNodeOutputAOV'); a.aov_name = f'L{i}'; l.new(e.outputs[0], a.inputs['Value'])
    return m
def sheet(k):
    """one sheet of heavy laid paper, its upper edge at the feet of the letters, a breath of curl, one ruled line"""
    m, n, l, o = k.nodes('paper'); p = n.new('ShaderNodeBsdfPrincipled'); I = p.inputs; I['Roughness'].default_value = .75; I['Specular IOR Level'].default_value = .25; u = n.new('ShaderNodeTexCoord'); a = np.full((594, 420, 3), (.80, .78, .73), np.float32); a[455:457, 60:250] = .10; t = n.new('ShaderNodeTexImage'); t.image = k.img('sheet', a); l.new(u.outputs['UV'], t.inputs[0]); l.new(t.outputs[0], I['Base Color']); s = n.new('ShaderNodeTexNoise'); s.inputs['Scale'].default_value = 900; s.inputs['Detail'].default_value = 4; l.new(u.outputs['Object'], s.inputs['Vector']); b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .25; b.inputs['Distance'].default_value = .0003; l.new(s.outputs[0], b.inputs['Height']); l.new(b.outputs[0], I['Normal']); l.new(p.outputs[0], o.inputs[0]); q = n.new('ShaderNodeOutputAOV'); q.aov_name = 'paper'; q.inputs['Value'].default_value = 1.
    nx, ny = 24, 34; w, h = .297, .420 * .75; r = math.radians(-3.5); V, F, U = [], [], []; X = lambda u_, v_: ((u_ - .5) * w, -v_ * h)
    for j in range(ny + 1):
        for i in range(nx + 1): a_, b_ = X(i / nx, j / ny); z = .0006 + .004 * max(0., (j / ny - .82) / .18) ** 2 + .0025 * max(0., abs(i / nx - .5) * 2 - .8) ** 2; V.append((a_ * math.cos(r) - b_ * math.sin(r) - .01, a_ * math.sin(r) + b_ * math.cos(r) - .066, z))
    for j in range(ny):
        for i in range(nx): q_ = j * (nx + 1) + i; F.append((q_ + nx + 1, q_ + nx + 2, q_ + 1, q_)); U += [(i / nx, 1 - (j + 1) / ny), ((i + 1) / nx, 1 - (j + 1) / ny), ((i + 1) / nx, 1 - j / ny), (i / nx, 1 - j / ny)]
    ob = k.mesh('paper', V, F, m, uv=U, smooth=True); so = ob.modifiers.new('s', 'SOLIDIFY'); so.thickness = .0004; return ob
def scene(view, fr, scale, spp):
    sys.path.insert(0, HERE); import block_words as B, figures3d as G; v = VIEWS[view]; k = G.Kit(spp, scale); sc = k.sc; vl = sc.view_layers[0]; y = sc.cycles; y.use_light_tree = True; y.sample_clamp_indirect = .6; y.diffuse_bounces = 1; y.use_denoising = False; y.adaptive_threshold = .012; y.adaptive_min_samples = 16
    vl.cycles.denoising_store_passes = True
    k.desk(-1.6, .75, rough=.080); k.dust(700, (-.45, .45), (-.30, .25)); v['paper'] and sheet(k)
    for i in range(5): a = vl.aovs.add(); a.name = f'L{i}'; a.type = 'VALUE'
    a = vl.aovs.add(); a.name = 'paper'; a.type = 'VALUE'
    O = B.build(k, steel(k)); D = 1.653; root = k.link(k.D.objects.new('word', None)); root.rotation_euler = (0, 0, math.radians(v.get('turn', 0.)))
    for i, o in enumerate(O):
        x = (i - (B.N - 1) / 2) * B.PITCH * .001; o.location = (x, 0, .0004); o.parent = root; o.pass_index = i + 1; aim = -math.degrees(math.atan2(x, D)) * (-1 if v.get('turn') else 1)
        for f in range(-1, B.TURN + 3): o.rotation_euler = (0, 0, math.radians(aim - B.angle(i, f))); o.keyframe_insert('rotation_euler', frame=f)
    k.only(root, 'steel', ('block',)); s = float(os.environ.get('STUDY', .5)); k.study(4.2, 1.25, 2.7, s); k.D.objects['study'].lightgroup = 'env'; rig(k)
    e, d = v['eye'], v['d']; s_ = v.get('at', v['x']) - v['x']; q = math.sqrt(d * d - s_ * s_); k.look(0, (v['x'], -q - .045, e), (v['x'] + s_ * (1 + .045 / q) if s_ else v['x'], 0 if s_ else 1, e), (v.get('at', v['x']), -.045, .07), v['f'], keys=False); k.cam.data.shift_y = -(960 + PXM * e / d - v['feet']) / 1080; k.cam.data.shift_x = -(v['cx'] - 540) / 1080
    r = sc.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x = 0, 1; r.border_min_y, r.border_max_y = 1 - v['y'][1] / 1920, 1 - v['y'][0] / 1920; q = r.image_settings
    if hasattr(q, 'media_type'): q.media_type = 'MULTI_LAYER_IMAGE'
    q.file_format = 'OPEN_EXR_MULTILAYER'; q.color_depth = '16'; q.exr_codec = 'ZIP'; G.T = T; k.render(view, fr)
# ---------------------------------------------------------------- the denoiser of Blender, called on every lamp
def oidn(col, alb, nrm, _c={}):
    import ctypes as C
    if 'l' not in _c:
        d = os.environ.get('OIDN') or os.path.dirname(os.path.dirname(os.environ['BPY'])) + '/lib/python3.13/site-packages/bpy/lib'; import glob; [C.CDLL(p, C.RTLD_GLOBAL) for p in sorted(glob.glob(d + '/libtbb.so*'))[:1]]; L = C.CDLL(d + '/libOpenImageDenoise.so.2'); p, z = C.c_void_p, C.c_size_t
        L.oidnNewDevice.restype = L.oidnNewFilter.restype = p; L.oidnNewDevice.argtypes = [C.c_int]; L.oidnCommitDevice.argtypes = [p]; L.oidnSetDeviceInt.argtypes = [p, C.c_char_p, C.c_int]; L.oidnNewFilter.argtypes = [p, C.c_char_p]; L.oidnSetSharedFilterImage.argtypes = [p, C.c_char_p, p, C.c_int, z, z, z, z, z]; L.oidnSetFilterBool.argtypes = [p, C.c_char_p, C.c_bool]; L.oidnCommitFilter.argtypes = L.oidnExecuteFilter.argtypes = L.oidnReleaseFilter.argtypes = [p]; L.oidnGetDeviceError.argtypes = [p, C.POINTER(C.c_char_p)]
        v = L.oidnNewDevice(1); L.oidnSetDeviceInt(v, b'numThreads', int(os.environ.get('THR', 1))); L.oidnCommitDevice(v); _c.update(l=L, d=v)
    L, v = _c['l'], _c['d']; A = [np.ascontiguousarray(a, np.float32) for a in (col, alb, nrm)]; out = np.zeros_like(A[0]); h, w = col.shape[:2]; f = L.oidnNewFilter(v, b'RT')
    for n, a in ((b'color', A[0]), (b'albedo', A[1]), (b'normal', A[2]), (b'output', out)): L.oidnSetSharedFilterImage(f, n, a.ctypes.data, 3, w, h, 0, 0, 0)
    L.oidnSetFilterBool(f, b'hdr', True); L.oidnCommitFilter(f); L.oidnExecuteFilter(f); e = C.c_char_p(); L.oidnGetDeviceError(v, C.byref(e)); L.oidnReleaseFilter(f); assert not e.value, e.value; return out
def layers(p):
    """multilayer EXR -> {name: picture}"""
    import OpenEXR; D = {}
    for n, q in (z for t in OpenEXR.File(p, separate_channels=True).parts for z in t.channels.items()): D.setdefault(n.rsplit('.', 1)[0], {})[n.rsplit('.', 1)[1]] = q.pixels.astype(np.float32)
    return D
KEEP = ('band1', 'band2', 'band3', 'band4', 'key', 'side', 'right', 'lens', 'cold')      # enough while the letters turn
def pack(a): m = max(1e-5, float(np.percentile(a.max(-1), 99.9)) * 1.5); return (np.clip(a / m, 0, 1) ** (1 / 2.4) * 255 + .5).astype(np.uint8), np.float32(m)
def unpack(z):
    """a file of clean() -> {lamp: linear float32, L0..4, paper: 0..1}"""
    return {k: (z[k].astype(np.float32) / 255) ** 2.4 * float(z['m_' + k]) if 'm_' + k in z.files else z[k].astype(np.float32) / (255 if z[k].dtype == np.uint8 else 1) for k in z.files if k[:2] != 'm_'}
def clean(view, fr):
    for f in fr:
        p = f'{T}/{view}/{f:05d}'; D = layers(p + '.exr'); g = lambda n, k='RGB': np.dstack([D[n][c] for c in k]); nm = {n.split('.')[-1]: n for n in D}; alb, nrm = np.clip(g(nm['Denoising Albedo']) + g(nm['Denoising Specular Albedo']), 0, 1), g(nm['Denoising Normal'], 'XYZ'); O = {}
        for l in LAMPS:
            if 'Combined_' + l in nm: O[l] = np.maximum(oidn(np.nan_to_num(g(nm['Combined_' + l])), alb, nrm), 0)[..., ::-1].astype(np.float16)
        if view == 'front' and 0 < f < 42:
            for l in LAMPS:
                if l not in KEEP: O.pop(l, None)
                else: O[l], O['m_' + l] = pack(O[l].astype(np.float32))
        for i in range(5): O[f'L{i}'] = (np.clip(next(iter(D[nm[f'L{i}']].values())), 0, 1) * 255 + .5).astype(np.uint8)
        O['paper'] = (np.clip(next(iter(D[nm['paper']].values())), 0, 1) * 255 + .5).astype(np.uint8); np.savez_compressed(p + '.npz', **O); print(view, f, round(os.path.getsize(p + '.npz') / 1e6, 1), 'MB', flush=True)
if __name__ == '__main__':
    fr = lambda s: [int(v) for p in s.split(',') for v in (range(int(p.split('-')[0]), int(p.split('-')[-1]) + 1))]
    if sys.argv[1] == 'render': scene(sys.argv[2], fr(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]))
    else: clean(sys.argv[2], fr(sys.argv[3]))
