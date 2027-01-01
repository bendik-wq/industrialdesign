"""AURA GALLERY: old portraits in black carved frames, and a last frame that is empty. Two shots, true 24 fps, 16:9. How-to: aura_gallery.md
    python3 aura_gallery.py paint                          once: damask, canvas weave; portraits from $LF/portraits (none there: dark placeholders)
    $BPY    aura_gallery.py render walk|empty FRAMES [SCALE SPP]  ;  python3 aura_gallery.py finish walk|empty FRAMES      as in aura_sets.py
    python3 aura_gallery.py loop TODO                      'walk proxy', 'empty proxy', 'walk final 0-29' ...: resumable
    $BPY    aura_gallery.py light                          the lamp on the empty canvas, in canvas space, once and clean -> $LF/gallery/empty/light.exr
    python3 aura_gallery.py inside FRAMES [test]           -> $LF/gallery/empty/canvas: mask, gleam and light for every frame
    $BPY    aura_gallery.py corners                        -> $LF/gallery/empty/corners.json (4K and 1080p, every frame)
walk = the glide past the pictures (36), empty = up to the last frame and into it (54; the canvas is the picture on frame 40)."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import aura_sets as A, trailer_sets as S
from trailer_sets import N, sm, LF
A.__file__ = os.path.abspath(__file__); A.OUT = LF + '/gallery'; G = LF + '/tmp/gallery'; PORT = LF + '/portraits'; A.T = G
A.KIND.update(proxy=('_p', 1., 5, '/proxy')); A.TAKE.update(walk=(36, 0., 35.), empty=(54, 0., 53.)); A.BOX.clear(); A.STILLS = (0, 18, 35)
WARM, MOON = (1., .84, .64), (.70, .88, .84); LAST = dict(x=10.95, z=2.24, w=2.40, h=1.35, lip=.085); EYE_Z = 2.24
# portraits along the wall: middle, width and height of the canvas
HANG = ('p08', 'p04', 'p03', 'p02', 'p01')                   # who hangs where, left to right; the last head before the empty frame is the one of the 1870s
ROW = ((.10, .88, 1.12), (2.05, .94, 1.20), (4.00, .86, 1.10), (5.95, .92, 1.17), (7.92, .90, 1.14))
# ================================================================ paint (system python)
def damask(n=1536, seed=3):
    """a great old pattern: pointed ovals in offset rows, in each a closed flower with leaves; 1 = satin, 0 = ground. One repeat .62 x .93 m"""
    import cv2; h = int(n * 1.5); y, x = np.mgrid[0:h, 0:n].astype(np.float32); x, y = x / n, y / h; out = np.zeros((h, n), np.float32); st = lambda v, w=.004: np.clip(v / w + .5, 0, 1)
    for cx, cy in [(i * .5 + (j % 2) * .0, j * .5) for i in range(-1, 4) for j in range(-1, 4) if (i + j) % 2 == 0]:
        u, v = np.abs(x - cx) / .5, (y - cy) / .5; a = np.clip(1 - np.abs(v), 0, 1); rim = .98 * np.sin(a * np.pi / 2) ** 1.25
        band = st(.045 * (1.1 - .3 * np.abs(v)) - np.abs(u - rim * .93)) * (np.abs(v) < 1); out = np.maximum(out, band)
        r, t = np.hypot(u * .95, v * .62), np.arctan2(u, -v)                                                                  # flower: lobes of a palmette
        lob = .40 * (.62 + .38 * np.abs(np.cos(t * 4.5))) * (1 - .35 * (t / np.pi) ** 2); fl = st(lob - r) * (1 - st(.022 - np.abs(r - lob * .80))) * (1 - st(.013 - np.abs(np.sin(t * 4.5)) * r * .5) * (r > .08)); out = np.maximum(out, fl * (r > .05)); out = np.maximum(out, st(.035 - r))
        for s0, k in ((-.66, 1.), (.66, -1.)):                                                                                # leaves that lean on the oval
            du, dv = u - .30, v - s0 * .78; c, s = math.cos(.9 * k), math.sin(.9 * k); p, q = du * c - dv * s, du * s + dv * c; le = st(.105 * np.clip(1 - (p / .30) ** 2, 0, 1) ** .7 * (1 + .18 * np.cos(p * 62)) - np.abs(q)) * (1 - st(.008 - np.abs(q))); out = np.maximum(out, le)
        out = np.maximum(out, st(.016 - u) * ((np.abs(v) > .52) & (np.abs(v) < .95)))
    return cv2.GaussianBlur(out, (0, 0), 1.2)
def paint():
    import cv2, glob; os.makedirs(G, exist_ok=True); np.save(G + '/damask.npy', damask().astype(np.float16)); P = [q for h_ in HANG for q in sorted(glob.glob(f'{PORT}/{h_}*'))[:1]]; print(len(P), 'portraits')
    for i, (_, w, h) in enumerate(ROW):
        H = 1700; W = int(H * w / h)
        if i < len(P):                                       # fill the canvas, keep the head: cut from below and evenly from the sides
            a = cv2.imread(P[i]).astype(np.float32) / 255; s = max(W / a.shape[1], H / a.shape[0]); a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); x0 = (a.shape[1] - W) // 2; a = a[:H, x0:x0 + W]; g = a @ np.float32((.114, .587, .299)); a = g[..., None] + .40 * (a - g[..., None]); a = np.clip(a, 0, 1) ** 1.18 * np.float32((.62, .85, 1.))          # a hundred years of varnish: half the colour, warmer, deeper
        else:
            y, x = np.mgrid[0:H, 0:W].astype(np.float32); x, y = x / W - .5, y / H; b = lambda cx, cy, rx, ry: np.clip(1.25 - np.hypot((x - cx) / rx, (y - cy) / ry), 0, 1) ** .7; r = np.random.default_rng(i); cl = cv2.resize(r.random((12, 9)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); q = (.05 + .03 * cl)[..., None] * np.float32((.6, .8, 1.)); body = b(0, 1.02, .42, .50); q = q * (1 - .75 * body[..., None]); f = b(.02 * (i % 3 - 1), .30, .115, .125) * (.55 + .9 * (x + .1)); q += np.clip(f, 0, 1)[..., None] * np.float32((.16, .24, .36)); q += (b(.0, .475, .06, .05) * .25)[..., None]; a = np.clip(q, 0, 1)
        g = cv2.cvtColor(a.astype(np.float32), cv2.COLOR_BGR2GRAY); rl = np.clip(.5 + 2.2 * (g - cv2.GaussianBlur(g, (0, 0), 5)), 0, 1); lin = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); np.save(f'{G}/p{i}.npy', np.concatenate([lin[..., ::-1], rl[..., None]], -1).astype(np.float16))
# ================================================================ Blender
def ebony(k):
    """carved wood stained black: the relief of the scanned frame, its gilding gone"""
    s = N(k, 'ebony'); d = 'fancy_picture_frame_02/textures/fancy_picture_frame_02_'; g = A.grey(s, A.tex(s, d + 'diff_2k.jpg', False)); ro = A.grey(s, A.tex(s, d + 'rough_2k.jpg')); s.l.new(s.mix(s.ramp(g, .06, .46), (.0025, .0021, .0018), (.030, .0245, .0195)), s.I['Base Color']); s.l.new(s.ramp(s.math('ADD', s.math('MULTIPLY', ro, .5), s.math('MULTIPLY', s.noise(9., detail=7), .5)), .30, .75, .26, .52), s.I['Roughness']); s.I['Specular IOR Level'].default_value = .5; s.I['Coat Weight'].default_value = .35; s.I['Coat Roughness'].default_value = .22
    s.l.new(s.bump(s.noise(45., (1, 1, .2), 6), .18, .002, A.relief(s, d + 'nor_gl_2k.jpg', 1.1)), s.I['Normal']); return s.m
def frame(k, src, m, x, z, w, h, name, turn=False):
    """the scanned frame brought to any size: ornaments in corners and middles keep their shape, only the plain runs between them are drawn out. turn = lying, for wide canvases"""
    V, F, U = src; V = V.copy(); V[:, 2] += .004
    if turn: V = np.stack([V[:, 2], V[:, 1], -V[:, 0]], 1)
    ox, oz = (.2397, .1879) if turn else (.1879, .2397); g = (h / 2 / oz) if turn else min(w / 2 / ox, h / 2 / oz)
    for i, o, t in ((0, ox, w / 2 / g), (2, oz, h / 2 / g)): u = np.abs(V[:, i]); c, mi = o * .82, .065; V[:, i] = np.sign(V[:, i]) * np.where(u >= c, u + t - o, np.where(u <= mi, u, mi + (u - mi) * (c + t - o - mi) / (c - mi)))
    V *= g; o = k.mesh(name, [tuple(map(float, q)) for q in V], F, m, uv=U, smooth=True); o.location = (x, 0, z); return o, g
def canvas(k, i, x, z, w, h, g):
    """oil on canvas under old varnish: paint stands a little, fine cracks, a skin that mirrors"""
    a = np.load(f'{G}/p{i}.npy').astype(np.float32); s = N(k, f'oil{i}'); im = k.img(f'p{i}', a[..., :3]); re = k.img(f'r{i}', np.repeat(a[..., 3:], 3, -1)); uv = s.c.outputs['UV']; s.l.new(s.mix(.12, s.image(im, uv, 'EXTEND'), (.030, .020, .010)), s.I['Base Color']); s.I['Roughness'].default_value = .55; s.I['Specular IOR Level'].default_value = .2; varnish(s, A.grey(s, s.image(re, uv, 'EXTEND'))); y = -.030 * g
    return k.mesh(f'oil{i}', [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [(0, 1, 2, 3)], s.m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
def varnish(s, rel=None, k_=1.):
    G_ = s.n.new('ShaderNodeNewGeometry').outputs['Position']; c = s.n.new('ShaderNodeTexVoronoi'); c.feature = 'DISTANCE_TO_EDGE'; c.inputs['Scale'].default_value = 70.; w = s.n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 24.; s.l.new(G_, w.inputs['Vector']); v = s.n.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; s.l.new(w.outputs['Color'], v.inputs[0]); v.inputs[1].default_value = (.03,) * 3; s.l.new(G_, v.inputs[2]); s.l.new(v.outputs[0], c.inputs['Vector']); cr = s.math('MULTIPLY', s.ramp(c.outputs[0], .035, 0.), s.ramp(s.noise(3.5, detail=3, src=G_), .42, .62)); h = s.math('SUBTRACT', s.math('ADD', s.math('MULTIPLY', s.noise(150., (1, 1, .35), 5, G_), .5), s.math('MULTIPLY', rel, 1.3) if rel is not None else 0.), s.math('MULTIPLY', cr, .5)); s.I['Coat Weight'].default_value = k_; s.I['Coat IOR'].default_value = 1.52; s.l.new(s.ramp(s.noise(5., detail=6, src=G_), .3, .7, .06, .15), s.I['Coat Roughness']); b = s.bump(h, .30, .0016, s.bump(s.noise(2.6, detail=2, src=G_), .35, .006)); s.l.new(b, s.I['Coat Normal']); s.l.new(b, s.I['Normal'])
def picture_lamp(k, x, z, w, e, metal, aim=.62, h=1.3, side=0.):
    """a slim half round shade on two arms over the frame; its light falls on the picture from above and dies towards the floor"""
    L = w * .60; y = -.46; n = 20; P = [(.045 * math.cos(t), .045 * math.sin(t)) for t in np.linspace(math.radians(-25), math.radians(205), n)]; V = [(sx * L / 2, y + p, z + q) for sx in (-1, 1) for p, q in P]; F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]; o = k.mesh('shade', [tuple(map(float, q)) for q in V], F, metal, smooth=True); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .004; o.data.set_sharp_from_angle(angle=.8)
    for sx in (-.3, .3): k.tube_ = None; A_ = [(x + sx * L - x, y, z + .045)] + [(sx * L, y * (1 - t) - .02 * t, z + .045 + .07 * math.sin(t * math.pi)) for t in np.linspace(.1, 1, 9)]; cu = k.D.curves.new('arm', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .008; p = cu.splines.new('POLY'); p.points.add(len(A_) - 1); [setattr(p.points[i], 'co', (*map(float, a), 1)) for i, a in enumerate(A_)]; cu.materials.append(metal); k.link(k.D.objects.new('arm', cu)).location = (x, 0, 0)
    o.location = (x, 0, 0); gl, _ = k.emit('tube', WARM, 1.6 * e); t_ = k.cyl('tube', .011, L * .92, gl, (x, y, z - .002), (0, math.pi / 2, 0), n=12); t_.visible_diffuse = t_.visible_camera = False
    for nm, who, w_ in (('paint', True, 50.), ('wood', False, 15.)): l = k.area((x - (side * w if who else 0.), y, z - .012), (x + (.10 * w if who and side else 0.), -.05, z - h * aim), L * (.45 if who and side else .92), .03, w_ * e * L, WARM, spread=84, glossy=not who); l.light_linking.receiver_collection = coll(k, nm)
def coll(k, n): return k.D.collections.get(n) or k.D.collections.new(n)
def hall(k):
    """wall, panelling, floor; the last frame; what is beyond it is night"""
    metal = k.pbr('bronze', (.050, .042, .034), .34, 1., rvar=.1, scale=40.); s = N(k, 'damask'); G_ = s.n.new('ShaderNodeNewGeometry').outputs['Position']; mp = s.n.new('ShaderNodeMapping'); x, y, z = s.xyz(G_); c = s.n.new('ShaderNodeCombineXYZ'); s.l.new(s.math('DIVIDE', x, .62), c.inputs[0]); s.l.new(s.math('DIVIDE', z, .93), c.inputs[1]); d = A.grey(s, s.image(k.img('damask', np.repeat(np.load(G + '/damask.npy').astype(np.float32)[..., None], 3, -1)), c.outputs[0])); thr = s.noise(700., (1, 1, .12), 3, G_)
    s.l.new(s.mix(d, (.0085, .0105, .0090), (.0165, .0200, .0168)), s.I['Base Color']); s.l.new(s.ramp(d, 0, 1, .74, .36), s.I['Roughness']); s.I['Specular IOR Level'].default_value = .45; s.I['Sheen Weight'].default_value = .25; s.l.new(s.bump(s.math('ADD', s.math('MULTIPLY', d, .7), s.math('MULTIPLY', thr, .4)), .35, .0016), s.I['Normal']); k.box('wall', (4., .05, 2.9), (26, .10, 5.8), s.m)
    wal = S.walnut(k, 'z') if 0 else k.pbr('panel', (.012, .0075, .0050), .34, bump=.25, scale=24., stretch=(1, 1, .06), cvar=.35, rvar=.10, dist=.0012, detail=7., coat=.4)
    k.box('dado', (4., -.02, .52), (26, .06, 1.04), wal); k.box('rail', (4., -.055, 1.06), (26, .11, .055), wal, .018); k.box('rail2', (4., -.045, 1.005), (26, .07, .04), wal, .014); k.box('skirt', (4., -.050, .13), (26, .06, .26), wal, .014)
    for i in range(-10, 30): X = i * .74 - .3; k.box('pan', (X, -.055, .61), (.56, .035, .54), wal, .016, 4); k.box('pan2', (X, -.066, .61), (.44, .03, .42), wal, .012, 3)
    k.box('crown', (4., -.07, 4.75), (26, .16, .16), wal, .04); k.box('ceil', (4., -4., 5.1), (26, 12, .1), wal)
    o = A.model(k, 'herringbone_parquet/herringbone_parquet_2k.gltf'); [k.D.objects.remove(q) for q in o]; s = N(k, 'parquet'); G_ = s.n.new('ShaderNodeNewGeometry').outputs['Position']; v = s.n.new('ShaderNodeMapping'); v.inputs['Scale'].default_value = (1 / 1.7, 1 / 1.7, 1); s.l.new(G_, v.inputs[0])
    def t_(n, data=True): i = k.D.images.load(f'{A.LIB}/herringbone_parquet/textures/herringbone_parquet_{n}_2k.jpg', check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return s.image(i, v.outputs[0])
    a = s.n.new('ShaderNodeSeparateColor'); s.l.new(t_('arm'), a.inputs[0]); s.l.new(s.mix(s.ramp(A.grey(s, t_('diff', False)), .05, .45), (.004, .0026, .0018), (.040, .024, .0145)), s.I['Base Color']); s.l.new(s.ramp(s.math('ADD', s.math('MULTIPLY', a.outputs[1], .5), s.math('MULTIPLY', s.noise(2., detail=6, src=G_), .5)), .25, .7, .10, .26), s.I['Roughness']); s.l.new(s.bump(A.grey(s, t_('diff', False)), .12, .0012), s.I['Normal']); k.box('floor', (4., -5., -.05), (26, 10.2, .1), s.m)
    src = A.model(k, 'fancy_picture_frame_02/fancy_picture_frame_02_2k.gltf'); fr = max(src, key=lambda q: len(q.data.vertices)); me = fr.data; M = np.array(fr.matrix_world); V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; F = [tuple(p.vertices) for p in me.polygons]; U = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', U); tri = (V.astype(float), F, U.reshape(-1, 2)); [k.D.objects.remove(q) for q in src]; m = ebony(k)
    for i, (x, w, h) in enumerate(ROW): f, g = frame(k, tri, m, x, EYE_Z, w, h, f'frame{i}'); canvas(k, i, x, EYE_Z, w + .02, h + .02, g); picture_lamp(k, x, EYE_Z + h / 2 + .150 * g + .03, w, ROWLIGHT[i], metal, h=h + .3, side=.34)
    f, g = frame(k, tri, m, LAST['x'], LAST['z'], LAST['w'], LAST['h'], 'framelast', True); s = N(k, 'void'); s.l.new(s.mix(s.ramp(s.noise(260., (1, 1, 1), 2), .3, .7), (.0010, .0010, .0009), (.0021, .0020, .0018)), s.I['Base Color']); s.I['Roughness'].default_value = .8; s.I['Specular IOR Level'].default_value = .15; varnish(s, None, .55); S.mark(s.m, S.SHEET); x, z, w, h = (LAST[q] for q in 'xzwh'); y = -LAST['lip']; k.mesh('void', [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [(0, 1, 2, 3)], s.m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); print('last frame', g, flush=True)
    l = k.area((17.5, -3.2, 3.6), (7., -.2, .9), 1.6, 2.6, 10., (.46, .78, .66), spread=70); l2 = k.area((-6., -5.5, 3.6), (4., -.1, 1.1), 1.4, 2.4, 8., (.46, .78, .66), spread=70, glossy=False); [setattr(q.light_linking, 'receiver_collection', coll(k, 'wood')) for q in (l, l2)]          # the night of the hall: cold and green, only on wall, wood and floor, never on a face
    picture_lamp(k, x, z + h / 2 + .150 * g + .03, w, 1.7, metal, h=h + .5); [coll(k, 'paint' if o.name.startswith(('oil', 'void')) else 'wood').objects.link(o) for o in k.sc.collection.objects if o.type == 'MESH' and not o.name.startswith(('tube', 'shade', 'card'))]
ROWLIGHT = (.75, .85, .72, .50, .74)
def walk(k):
    """we go past them, a child's eye high; they look over us. At the end stands the one in which nobody is"""
    hall(k)
    for X, st in ((8.8, 1.5), (13.1, 1.1)): c = k.card((X, -5.5, 3.75), (X - 2.6, 0., 2.6), .34, 2.4, st, MOON, .7); c.visible_diffuse = False                      # two tall windows behind us that only the varnish sees. Mirrored in the row their shine crosses the fourth and the fifth picture as we pass
    def cam(f): p = .55 * f / 35 + .45 * sm(f, -14., 49.); x = 3.05 + 2.45 * p; d = 3.15 - .55 * p; return (x, -3.20, .98), (x + d, 0., 1.16), 4.5
    k.cam.data.shift_y = .118; A.lens(k, cam, 27., 4.)
def dist(f):
    """frame -> metres to the canvas: it grows evenly, fills the picture on 40, then only breathes"""
    full = LAST['w'] * 30. / 36.; far = 4.15
    return full * (far / full) ** (1 - sm(f, -6., 40.) * 1.0 if f < 40 else 0.) * (1 - .022 * sm(f, 40., 60.) if f >= 40 else 1.) if f < 40 else full * (1 - .03 * (f - 40) / 13 * .8)
def empty(k):
    """before the last frame, and into it"""
    hall(k); c = k.card((LAST['x'] - 3.4, -5.8, 3.3), (LAST['x'], 0, 2.2), .5, 3.4, .45, MOON, 1.); c.visible_diffuse = False
    k.cam.data.shift_y = 0.; x, z = LAST['x'], LAST['z']; A.lens(k, lambda f: ((x, -LAST['lip'] - dist(f), z - .55 * (1 - sm(f, 0., 38.))), (x, 0., z - .55 * (1 - sm(f, 0., 38.))), dist(f)), 30., 5.6); d = k.cam.data
    for f in range(-1, 56): d.shift_y = .55 * (1 - sm(f, 0., 38.)) / (dist(f) * 36 / 30.) * .82; d.keyframe_insert('shift_y', frame=f)                      # from below, yet its edges stay upright
def light():
    """white canvas, looked at straight: how the lamp, its fall and the shadow of the frame lie on it"""
    k = S.kit(160, .5); A.NOW[:] = A.TAKE['empty']; hall(k); o = k.D.objects['void']; m = k.pbr('white', (.8, .8, .8), 1., spec=0.); o.data.materials.clear(); o.data.materials.append(m); c = k.cam; k.sc.frame_set(0); c.data.type = 'ORTHO'; c.data.ortho_scale = LAST['w']; c.location = (LAST['x'], -.6 if 0 else -LAST['lip'] - .05, LAST['z']); c.rotation_euler = (math.pi / 2, 0, 0); c.data.dof.use_dof = False; k.sc.render.use_motion_blur = False; k.sc.render.filepath = G + '/light.exr'; k.sc.render.use_file_extension = False; k.b.ops.render.render(write_still=True)
def corners():
    """where the canvas lies: top left, top right, bottom right, bottom left; x right, y down, edge of the picture = 0"""
    k = S.kit(1, 1.); from mathutils import Vector; A.NOW[:] = A.TAKE['empty']; k.D.objects.new('o', None); card = k.card; globals()['hall'] = lambda k: None; empty(k); x, z, w, h = (LAST[q] for q in 'xzwh'); R = {}; c = k.cam
    for f in range(54):
        k.sc.frame_set(f); M = c.matrix_world.inverted(); g = c.data.lens / 36; L = []
        for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1)): p = M @ Vector((x + sx * w / 2, -LAST['lip'], z + sz * h / 2)); L.append((round(1920 * (.5 + g * p.x / -p.z - c.data.shift_x), 3), round(1080 / 2 - 1920 * (g * p.y / -p.z - c.data.shift_y), 3)))
        R[f] = L
    os.makedirs(A.OUT + '/empty', exist_ok=True); json.dump(dict(order='top left, top right, bottom right, bottom left', p1080={f: L for f, L in R.items()}, p2160={f: [(round(2 * a, 2), round(2 * b, 2)) for a, b in L] for f, L in R.items()}), open(A.OUT + '/empty/corners.json', 'w')); print('CORNERS', R[0], R[40], R[53])
def inside(fr, sub='/proxy', size=(1920, 1080), test=False):
    """what the editor needs to put a picture into the canvas: footage (linear) warped with the corners x light + plate. Files in $LF/gallery/empty/canvas: NNNNN_mask.png, NNNNN_gleam.exr (what the varnish mirrors, already in the plate), NNNNN_light.exr (soft, fades to 1 as he fills the picture); light.exr = the same light unwarped, 1 in the middle"""
    import cv2; o = A.OUT + '/empty'; os.makedirs(o + '/canvas', exist_ok=True); D, g = S.load(G + '/light.exr'); y = g('Combined', 'RGB') @ np.float32((.2126, .7152, .0722)); y = cv2.GaussianBlur(cv2.resize(y, (1920, 1080), interpolation=cv2.INTER_CUBIC), (0, 0), 6); y = y / y[500:580, 920:1000].mean(); S.save_exr(o + '/light.exr', np.repeat(y[..., None], 3, -1).astype(np.float32)); C = json.load(open(o + '/corners.json'))['p1080' if size[0] == 1920 else 'p2160']; src = np.float32([(0, 0), (1920, 0), (1920, 1080), (0, 1080)])
    for f in fr:
        H = cv2.getPerspectiveTransform(src, np.float32(C[str(f)])); m = cv2.imread(f'{o}{sub}/mask/{f:05d}.png')[..., 0]; k_ = 1 - S.sm(f, 18., 38.); L = cv2.warpPerspective((np.clip(y, .05, 4) ** .45 * 1.) ** k_, H, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (m.astype(np.float32) / 255); cv2.imwrite(f'{o}/canvas/{f:05d}_mask.png', m); S.save_exr(f'{o}/canvas/{f:05d}_light.exr', np.repeat(L[..., None], 3, -1)); D, g = S.load(f'{o}{sub}/{f:05d}.exr'); pl = np.stack([next(v for n, v in D.items() if n.endswith(c)) for c in 'RGB'], -1); S.save_exr(f'{o}/canvas/{f:05d}_gleam.exr', pl * (m[..., None].astype(np.float32) / 255))
        if test:                                             # a chart, to see that corners, mask and light sit
            c = np.full((1080, 1920, 3), .10, np.float32); c[::108] = c[:, ::120] = .55; c[:10] = c[-10:] = c[:, :10] = c[:, -10:] = (.8, .1, .1); cv2.circle(c, (960, 430), 190, (.35, .30, .26), -1); w = cv2.warpPerspective(c, H, size, flags=cv2.INTER_AREA); cv2.imwrite(f'{o}/canvas/test_{f:05d}.jpg', (A.film(pl + w * L[..., None], f) * 255).astype(np.uint8)[..., ::-1], [1, 92])
A.walk, A.empty = walk, empty
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'paint': paint()
    elif a[0] == 'render': A.render(a[1], A.frames(a[2]), *(float(q) for q in a[3:5]))
    elif a[0] == 'finish': A.finish(a[1], A.frames(a[2]))
    elif a[0] == 'loop': A.loop(a[1])
    elif a[0] == 'light': light()
    elif a[0] == 'inside': inside(A.frames(a[1]), test='test' in a)
    elif a[0] == 'corners': corners()
