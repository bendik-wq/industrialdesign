"""BLOCK WORDS: a row of steel blocks that reads one word from the front and another after a quarter turn. Nothing is swapped: every block = front letter pushed through in depth AND side letter pushed through in width.
    python3 block_words.py check [OUT.png]            the letters, both outlines of every solid, rows without material, pieces, room between neighbours during the turn -> $LF/tmp/blocks/shape.json
    $BPY    block_words.py render FRAMES SCALE SPP    0 = first word, TURN = second word stands            -> $LF/tmp/fig/blocks/FFFFF.exr
    python3 block_words.py develop FRAMES OUTDIR      8 bit png, tone of figures3d
WORDS=MONEY,OWNER   LF needs tmp/fig/study.npy and desk.npy (figures3d.py paint). Millimetres here, metres in Blender; the desk is z 0, the first word faces -y."""
import json, math, os, sys
import numpy as np
LF = os.environ['LF']; T = LF + '/tmp/blocks'; HERE = os.path.dirname(os.path.abspath(__file__)); FONT = HERE + '/../../remotion/public/fonts/Archivo-var.ttf'; os.makedirs(T, exist_ok=True)
A, B = os.environ.get('WORDS', 'MONEY,OWNER').split(','); N = len(A); W, H = 90., float(os.environ.get('HIGH', 134)); PITCH = float(os.environ.get('PITCH', 121)); WGHT = float(os.environ.get('WGHT', 660)); STEP, LONG = 6, 18; TURN = STEP * (N - 1) + LONG
sm5 = lambda t: (lambda t: t ** 3 * (t * (6 * t - 15) + 10))(min(1., max(0., t)))
def ease(t):
    """starts with weight, long way out, no bounce"""
    t = min(1., max(0., t)); return sm5(t ** .8)
def angle(i, f): return 90. * ease((f - STEP * i) / LONG)      # degrees block i has turned at frame f, left to right
# ------------------------------------------------ letters
def outline(c):
    """closed loops of a letter in a box W x H, the width axis of the font chosen so that the strokes keep their weight"""
    from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
    def at(wd):
        f = instantiateVariableFont(TTFont(FONT), dict(wght=WGHT, wdth=wd)); g = f.getGlyphSet(); p = DecomposingRecordingPen(g); g[f.getBestCmap()[ord(c)]].draw(p); L, q = [], []
        for op, a in p.value:
            if op == 'moveTo': q = [a[0]]
            elif op == 'lineTo': q.append(a[0])
            elif op == 'qCurveTo':
                P = [q[-1], *a]; on = [P[0]]
                for i in range(1, len(P) - 1):
                    e = P[i + 1] if i == len(P) - 2 else tuple((u + v) / 2 for u, v in zip(P[i], P[i + 1])); s = on[-1]; q += [tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * v + t * t * w for u, v, w in zip(s, P[i], e)) for t in np.linspace(0, 1, 13)[1:]]; on.append(e)
            elif op == 'curveTo': s = q[-1]; q += [tuple((1 - t) ** 3 * k + 3 * t * (1 - t) ** 2 * u + 3 * t * t * (1 - t) * v + t ** 3 * w for k, u, v, w in zip(s, *a)) for t in np.linspace(0, 1, 13)[1:]]
            elif op in ('closePath', 'endPath'): L.append(np.array(q)); q = []
        return L
    size = lambda L: np.ptp(np.concatenate(L), 0); lo, hi = 62., 125.
    for _ in range(9): m = (lo + hi) / 2; s = size(at(m)); lo, hi = (m, hi) if s[0] / s[1] < W / H else (lo, m)
    L = at((lo + hi) / 2); P = np.concatenate(L); a, b = P.min(0), P.max(0); k = (W / (b[0] - a[0])) / (H / (b[1] - a[1])); print(c, 'width axis %.0f, then x %.2f' % ((lo + hi) / 2, k)); return [((q - (a + b) / 2) * (W / (b[0] - a[0]), H / (b[1] - a[1])) + (0, H / 2)).round(3).tolist() for q in L]
def flat(L, r=10):
    """raster, r pixels a millimetre, row 0 = top"""
    import cv2; im = np.zeros((round(H * r), round(W * r)), np.uint8); cv2.fillPoly(im, [np.round((np.array([(x + W / 2, H - y) for x, y in q]) * r - .5) * 256).astype(np.int32) for q in L], 1, shift=8); return im > 0
def check(out=None):
    import cv2; from scipy.ndimage import label; S = {}; pic = []
    for a, b in zip(A, B):
        S[a + b] = [outline(a), outline(b)]; F, Q = flat(S[a + b][0]), flat(S[a + b][1]); rF, rQ = F & Q.any(1)[:, None], Q & F.any(1)[:, None]      # what the solid shows from the front and from the side
        f, q = (z[5::10, 5::10] for z in (F, Q)); V = f[:, :, None] & q[:, None, :]; n = label(V)[1]; u = V.sum((1, 2)); print(f'{a}/{b}: wrong pixels front {int((rF != F).sum())}, side {int((rQ != Q).sum())} of {F.size} | pieces {n} | thinnest row {u.min()} mm2 | {V.sum() * 7.85e-6:.2f} kg'); pic.append(np.hstack([np.where(z, 235, 30).astype(np.uint8) for z in (F, Q)]))
    json.dump(dict(S=S, W=W, H=H), open(T + '/shape.json', 'w')); out and cv2.imwrite(out, cv2.resize(np.vstack([np.pad(p, 20) for p in pic]), None, fx=.35, fy=.35, interpolation=cv2.INTER_AREA))
    # neighbours while they turn: real cross-sections, every 6 mm of height
    P = []
    for a, b in zip(A, B): f, q = (flat(z, 1) for z in S[a + b]); P.append([np.argwhere(f[y][:, None] & q[y][None]) - W / 2 + .5 for y in range(2, int(H), 6)])
    g = 1e9
    for f in np.arange(0, TURN + .1, .5):
        for i in range(N - 1):
            r = [math.radians(-angle(j, f)) for j in (i, i + 1)]
            for p, q in zip(P[i], P[i + 1]): d = PITCH + (q[:, 0] * math.cos(r[1]) - q[:, 1] * math.sin(r[1])).min() - (p[:, 0] * math.cos(r[0]) - p[:, 1] * math.sin(r[0])).max() - 1; g, w = min((g, w if g < 1e9 else None), (d, (A[i:i + 2], float(f)))) if g < 1e9 else (d, (A[i:i + 2], float(f)))
    print(f'narrowest gap during the turn {g:.1f} mm at {w}; word {PITCH * (N - 1) + W:.0f} mm wide, {TURN} frames')
# ------------------------------------------------ Blender
def build(k, m):
    b = k.b; J = json.load(open(T + '/shape.json')); O = []; M = .001
    def solid(L, rot):
        cu = k.D.curves.new('l', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = 60 * M
        for q in L: p = cu.splines.new('POLY'); p.points.add(len(q) - 1); p.points.foreach_set('co', np.array([(x * M, y * M, 0, 1) for x, y in q], np.float32).ravel()); p.use_cyclic_u = True
        o = k.link(k.D.objects.new('l', cu)); o.rotation_euler = rot; b.context.view_layer.update(); me = k.D.meshes.new_from_object(o.evaluated_get(b.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); k.D.objects.remove(o); import bmesh; z = bmesh.new(); z.from_mesh(me); bmesh.ops.remove_doubles(z, verts=z.verts, dist=1e-6); bmesh.ops.recalc_face_normals(z, faces=z.faces); z.to_mesh(me); z.free(); return k.link(k.D.objects.new('l', me))
    for i, (a, c) in enumerate(zip(A, B)):
        f, s = J['S'][a + c]; u, v = solid(f, (math.pi / 2, 0, 0)), solid(s, (math.pi / 2, 0, math.pi / 2)); q = u.modifiers.new('i', 'BOOLEAN'); q.operation = 'INTERSECT'; q.solver = 'EXACT'; q.object = v; b.context.view_layer.update(); me = k.D.meshes.new_from_object(u.evaluated_get(b.context.evaluated_depsgraph_get())); k.D.objects.remove(u); k.D.objects.remove(v)
        import bmesh; z = bmesh.new(); z.from_mesh(me); print(a, c, len(me.vertices), 'points, open edges', sum(not e.is_manifold for e in z.edges), 'volume %.0f cm3' % (abs(z.calc_volume()) * 1e6)); z.free(); me.materials.clear(); me.materials.append(m); me.shade_smooth(); me.set_sharp_from_angle(angle=.45); O.append(k.link(k.D.objects.new(f'block{i}', me)))
    return O
def steel(k, name='steel', base=(.36, .365, .38), edge=(.74, .74, .75), rough=.33):
    """brushed level all round, every edge rubbed bright (the shader rounds it: .8 mm), a faint mill skin"""
    m, n, l, o = k.nodes(name); c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = (.012, .012, 1); l.new(c.outputs['Object'], g.inputs[0]); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1500; t.inputs['Detail'].default_value = 5; l.new(g.outputs[0], t.inputs['Vector']); w = n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 26; w.inputs['Detail'].default_value = 6; l.new(c.outputs['Object'], w.inputs['Vector'])
    def rng(src, a, b, lo, hi): r = n.new('ShaderNodeMapRange'); [setattr(r.inputs[i], 'default_value', q) for i, q in ((1, a), (2, b), (3, lo), (4, hi))]; l.new(src, r.inputs[0]); return r.outputs[0]
    bv = n.new('ShaderNodeBevel'); bv.samples = 6; bv.inputs[0].default_value = .0011; bu = n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .30; bu.inputs['Distance'].default_value = .0001; l.new(t.outputs[0], bu.inputs['Height']); l.new(bv.outputs[0], bu.inputs['Normal']); q = n.new('ShaderNodeNewGeometry'); d = n.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; l.new(q.outputs['Normal'], d.inputs[0]); l.new(bv.outputs[0], d.inputs[1]); worn = rng(d.outputs['Value'], .80, .985, 1, 0)
    p = n.new('ShaderNodeBsdfPrincipled'); I = p.inputs; I['Metallic'].default_value = 1.; I['Anisotropic'].default_value = .6; v = n.new('ShaderNodeCombineXYZ'); v.inputs[2].default_value = 1; l.new(v.outputs[0], I['Tangent']); l.new(bu.outputs[0], I['Normal']); x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; C = [a for a in x.inputs if a.type == 'RGBA']; C[1].default_value = (*edge, 1); hv = n.new('ShaderNodeHueSaturation'); hv.inputs['Color'].default_value = (*base, 1); mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l.new(rng(t.outputs[0], .34, .66, .78, 1.18), mu.inputs[0]); l.new(rng(w.outputs[0], .3, .7, .84, 1.12), mu.inputs[1]); l.new(mu.outputs[0], hv.inputs['Value']); l.new(worn, x.inputs[0]); l.new(hv.outputs[0], C[0]); l.new([a for a in x.outputs if a.type == 'RGBA'][0], I['Base Color']); l.new(rng(w.outputs[0], .3, .7, rough * .86, rough * 1.16), I['Roughness']); l.new(p.outputs[0], o.inputs[0]); return m
PXM = 1742 * 1.6; EYE = .150; WIDE = 968.; FLOOR = 1300            # eye above the desk; pixels the word is wide; where the feet of the word stand in the picture
def scene(fr, scale, spp):
    sys.path.insert(0, HERE); import figures3d as G; k = G.Kit(spp, scale); k.sc.cycles.sample_clamp_indirect = .4; k.sc.cycles.diffuse_bounces = 1; k.desk(-1.6, .75, rough=.085); k.dust(900, (-.45, .45), (-.35, .25)); k.study(4.2, 1.25, 2.7, float(os.environ.get('STUDY', .5))); O = build(k, steel(k)); D = (PITCH * (N - 1) + W) * .001 * PXM / WIDE; warm, cold = (1., .89, .77), (.60, .78, 1.); root = k.link(k.D.objects.new('word', None))
    for i, o in enumerate(O):
        x = (i - (N - 1) / 2) * PITCH * .001; o.location = (x, 0, .0004); o.parent = root; aim = -math.degrees(math.atan2(x, D)) * float(os.environ.get('AIM', 1))      # every block looks at the lens
        for f in range(-1, TURN + 3): o.rotation_euler = (0, 0, math.radians(aim - angle(i, f))); o.keyframe_insert('rotation_euler', frame=f)
    if os.environ.get('FIGURE'):                                # him as a picture 1.05 m behind the word (F uint8 BGR, a uint8, face), for stills: desk and steel mirror him by themselves
        z = np.load(os.environ['FIGURE']); r0, r1 = 380, int(os.environ.get('LOWER', 1610)); a = z['a'][r0:r1, :, None].astype(np.float32) / 255; c = (z['F'][r0:r1, :, ::-1].astype(np.float32) / 255) ** 2.2 * float(os.environ.get('HIMX', .62)); y = 1.05; mx = float(z['face'][:, 0].mean()); s_ = float(os.environ.get('HIMS', .64)) / PXM * (D + y)       # metres a source pixel
        im = k.img('him', np.concatenate([c * a, np.repeat(a, 3, 2)], 1)); m, n, l, o = k.nodes('him'); e = n.new('ShaderNodeEmission'); t = [n.new('ShaderNodeTexImage') for _ in 'ca']; u = n.new('ShaderNodeTexCoord'); g = [n.new('ShaderNodeMapping') for _ in 'ca']
        for i in (0, 1): t[i].image = im; g[i].inputs['Scale'].default_value = (.5, 1, 1); g[i].inputs['Location'].default_value = (.5 * i, 0, 0); l.new(u.outputs['UV'], g[i].inputs[0]); l.new(g[i].outputs[0], t[i].inputs[0])
        l.new(t[0].outputs[0], e.inputs[0]); tr = n.new('ShaderNodeBsdfTransparent'); iv = n.new('ShaderNodeInvert'); l.new(t[1].outputs[0], iv.inputs['Color']); l.new(iv.outputs[0], tr.inputs[0]); ad = n.new('ShaderNodeAddShader'); l.new(e.outputs[0], ad.inputs[0]); l.new(tr.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
        x0, x1, h = (0 - mx) * s_, (3840 - mx) * s_, (r1 - r0) * s_; q = k.mesh('him', [(x0, y, 0), (x1, y, 0), (x1, y, h), (x0, y, h)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); q.visible_shadow = q.visible_diffuse = False
    k.only(root, 'steel', ('block',)); K = float(os.environ.get('KEY', 1))
    k.area((-.80, -.90, .46), (-.05, 0, .07), .30, .22, 17. * K, warm)                                                    # the lamp, front left, above
    k.area((-.42, -1.35, .11), (0, 0, .07), .34, .34, 7.5 * K, (1., .95, .88), only='steel')                                      # beside the lens: the faces far back stay in the word
    k.area((-1.15, -.35, .20), (0, 0, .08), .10, .60, 6.0 * K, warm, only='steel')                                                # from the side: finds the slanted strokes and every edge
    k.area((.55, -1.20, .30), (.16, 0, .08), .16, .50, 2.4 * K, (.80, .90, 1.), only='steel')                                      # cool and low on the right, so that no letter falls into black
    k.area((.10, .62, .60), (0, .02, .10), 1.2, .14, 6.0, cold, only='steel'); k.area((.95, -.10, .30), (.1, 0, .08), .06, .5, .8, cold, only='steel'); k.world.inputs[1].default_value = .006
    k.look(0, (0, -D - .045, EYE), (0, 1, EYE), (0, -.030, .07), 7.1, keys=False); k.cam.data.shift_y = -(960 + PXM * EYE / D - FLOOR) / 1080; print('camera %.2f m, letters %d px high' % (D, PXM * H * .001 / D)); k.render('blocks', fr)
if __name__ == '__main__':
    m = sys.argv[1]; fr = lambda s: [int(v) for p in s.split(',') for v in (range(int(p.split('-')[0]), int(p.split('-')[-1]) + 1))]
    if m == 'check': check(*sys.argv[2:])
    elif m == 'render': scene(fr(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]))
    elif m == 'develop':
        import cv2; sys.path.insert(0, HERE); import figures3d as G; os.makedirs(sys.argv[3], exist_ok=True)
        for f in fr(sys.argv[2]):
            a = G.load_exr(f'{G.T}/blocks{os.environ.get("TAG", "")}/{f:05d}.exr'); y = (np.arange(len(a), dtype=np.float32) + .5) * 1920 / len(a); t = np.clip((y - FLOOR - 40) / 300, 0, 1); a = a * (1 - .88 * t * t * (3 - 2 * t))[:, None, None]      # the desk gives back the word, his face in it dies away
            cv2.imwrite(f'{sys.argv[3]}/blocks_{f:03d}.png', np.clip(G.look(a)[..., ::-1] * 255 + .5, 0, 255).astype(np.uint8))
