"""Two things for his desk: a black bakelite telephone with a finger wheel, and a cheap white plastic chair. Every lamp is a picture of its own, so the same render stands in the library at night and in the cafe by day. How-to: props_office.md
    $BPY    props_office.py render VIEW LAYER [SCALE SPP]   -> $PROPS/VIEW_LAYER.exr    VIEW = phone, phone_near, chair ; LAYER = body, mirror (seen in the table top), floor, bare (table with and without its shadow)
    python3 props_office.py clean VIEW                      -> $PROPS/VIEW.npz          linear BGR a lamp, alpha, shadow a lamp
    D = load(VIEW) ; draw(P, D, w, ...)                     see props_office.md
Metres, camera of club_room.py: (0, 0, 1.05) along +y, 2787 layout pixels a metre at one metre. No name, no sign on either."""
import math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LF = os.environ['LF']; PROPS = os.environ.get('PROPS', LF + '/tmp/props'); PXM = 1742 * 1.6
LAMPS = ('lamp', 'cold', 'key', 'rim', 'day', 'win', 'env')
# at = place on the floor, turn = degrees, eye/aim = camera, box = part of the picture that is rendered (layout pixels), size = made smaller by, top = height of the table
VIEWS = dict(phone=dict(at=(.128, 1.30), turn=-24., top=.817, size=.90, box=(480, 1080, 1160, 1640)),
             phone_near=dict(at=(.050, .80), turn=-22., top=.880, size=.90, box=(160, 960, 1260, 1860)),
             chair=dict(at=(-.555, 3.2), turn=16., top=0., size=1., box=(-300, 1000, 460, 1700)))
def rr(a, b, r, n=10):
    """rounded rectangle, half sides a, b -> loop of points, always the same number"""
    r = min(r, a * .999, b * .999); return [(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, t0 in ((a - r, b - r, 0), (-a + r, b - r, .5), (-a + r, -b + r, 1.), (a - r, -b + r, 1.5)) for t in np.linspace(t0 * math.pi, (t0 + .5) * math.pi, n)]
def loft(k, name, S, m, cap=True, parent=None):
    """skin over a row of loops"""
    n = len(S[0]); V = [p for s in S for p in s]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(S) - 1) for i in range(n)]
    if cap: F += [tuple(range(n))[::-1], tuple((len(S) - 1) * n + i for i in range(n))]
    return k.mesh(name, V, F, m, parent, smooth=True)
def tube(k, name, P, r, m, parent=None, n=10):
    """round wire along a row of points"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross(T[0], (0, 0, 1.)); N = N if np.linalg.norm(N) > 1e-3 else np.array((1., 0, 0)); S = []
    for p, t in zip(P, T): N = N - t * (N @ t); N /= np.linalg.norm(N); B = np.cross(t, N); S.append([tuple(p + r * (math.cos(a) * N + math.sin(a) * B)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    return loft(k, name, S, m, True, parent)
def curve(x, Y, u, mono=False):
    """smooth line through points, without scipy (Blender's Python has none): cubic pieces with slopes from the neighbours; mono = it never swings beyond its points"""
    x, Y, u = np.asarray(x, float), np.asarray(Y, float), np.atleast_1d(np.asarray(u, float)); Y = Y.reshape(len(x), -1); h = np.diff(x)[:, None]; d = np.diff(Y, axis=0) / h; m = np.concatenate([d[:1], (d[:-1] * h[1:] + d[1:] * h[:-1]) / (h[1:] + h[:-1]), d[-1:]])
    if mono: m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] * d[1:] > 0, d[:-1] + d[1:], 1.), 0.)
    i = np.clip(np.searchsorted(x, u, 'right') - 1, 0, len(x) - 2); t = ((u - x[i]) / h[i, 0])[:, None]; return (2 * t ** 3 - 3 * t * t + 1) * Y[i] + (t ** 3 - 2 * t * t + t) * h[i] * m[i] + (3 * t * t - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t * t) * h[i] * m[i + 1]
def spline(P, n): P = np.asarray(P, float); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); return curve(t, P, np.linspace(0, t[-1], n))
def phone(k, root):
    """body like a low desk, wheel on its slope, two saddles, the receiver across them, a coiled cord that goes round the back"""
    bk = k.pbr('bakelite', (.0065, .0062, .0064), .15, 0., coat=.5, bump=.05, scale=26, rvar=.045, spec=.5, dist=.002, detail=2.); bk2 = k.pbr('bakelite2', (.010, .0095, .0095), .24, 0., bump=.05, scale=60, rvar=.05, dist=.001); met = k.pbr('nickel', (.55, .54, .52), .16, 1., rvar=.05, scale=500, bump=.03, dist=.0002); pl = k.pbr('plate', (.012, .012, .013), .35); iv = k.pbr('figures', (.62, .60, .54), .6); cardm = k.pbr('card', (.50, .47, .40), .6, coat=.6); rub = k.pbr('cord', (.010, .010, .0105), .42)
    prof = [(0., .094, -.112, .110, .030), (.004, .0985, -.1165, .1145, .034), (.012, .0995, -.1175, .1150, .035), (.020, .0985, -.1140, .1135, .035), (.030, .0965, -.1010, .1105, .036), (.042, .0935, -.0850, .1070, .036), (.056, .0905, -.0670, .1035, .036), (.070, .0875, -.0490, .1000, .034), (.082, .0850, -.0335, .0965, .032), (.092, .0825, -.0205, .0930, .030), (.099, .0790, -.0105, .0885, .027), (.1035, .0735, -.0040, .0830, .023), (.1055, .0650, .0050, .0740, .018), (.1060, .0400, .0200, .0600, .012)]
    q = np.array(prof); s = lambda z: curve(q[:, 0], q[:, 1:], z, True)[0]; Z = np.unique(np.concatenate([np.linspace(0, .012, 7), np.linspace(.012, .092, 40), np.linspace(.092, .106, 16)])); S = []
    for z in Z: a, y0, y1, r = s(z); S.append([(x, y + (y0 + y1) / 2, z) for x, y in rr(a, (y1 - y0) / 2, r, 14)])
    loft(k, 'body', S, bk, parent=root)
    # the wheel: centre on the slope, axis square to it
    sl = math.atan2(.0205 - .1010 + .1615, .062); c = np.array((0., -.0625, .0610)); w = k.link(k.D.objects.new('wheel', None), root); w.location = c; ang = math.atan2(.092 - .030, .1010 - .0205); w.rotation_euler = (math.pi / 2 - (math.pi / 2 - ang), 0, 0)
    k.lathe('well', [(0, -.012), (.056, -.012), (.0565, .0035), (.0555, .0050), (.0535, .0050), (.0525, .0022), (0, .0022)], bk, parent=w, n=128); k.lathe('plate', [(0, .0024), (.0522, .0024)], pl, parent=w, n=96)
    A = [math.radians(62 + 30 * i) for i in range(10)]; hole = lambda x, y, r: [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]; loops = [hole(0, 0, .0500)] + [hole(.0385 * math.cos(a), .0385 * math.sin(a), .0074) for a in A]; o = k.plate('finger', loops, .0022, .0008, bk2, w, 3); o.rotation_euler = (0, 0, 0); o.location = (0, 0, .0072)
    k.lathe('hub', [(0, .0104), (.0165, .0104), (.0178, .0098), (.0182, .0084), (.0182, .0060), (0, .0060)], met, parent=w, n=96); k.lathe('card', [(0, .01065), (.0150, .01065)], cardm, parent=w, n=64)
    for i, a in enumerate(A):                               # the figure lies in the hole
        t = k.D.curves.new('t', 'FONT'); t.body = str((i + 1) % 10); t.size = .0092; t.align_x, t.align_y = 'CENTER', 'CENTER'; t.extrude = .00005; t.materials.append(iv); g = k.link(k.D.objects.new('t', t), w); g.location = (.0385 * math.cos(a), .0385 * math.sin(a), .0026)
    a = math.radians(-14); st = k.mesh('stop', [(r * math.cos(a) - e * math.sin(a), r * math.sin(a) + e * math.cos(a), z) for r, z in ((.0325, .0098), (.044, .0104), (.0545, .0090), (.0560, .0045)) for e in (-.0024, .0024)], [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], met, w); so = st.modifiers.new('s', 'SOLIDIFY'); so.thickness = .0011; so = st.modifiers.new('b', 'BEVEL'); so.width = .0004
    # saddles
    for sx in (-1, 1):
        for yy in (.0265, .0665): o = loft(k, 'horn', [[(sx * .0560 + x * f, yy + y * f, z) for x, y in rr(.0125, .0060, .005, 6)] for z, f in ((.100, 1.25), (.108, 1.05), (.118, .95), (.1265, .85), (.1285, .55))], bk, parent=root)
        k.box('sad', (sx * .0560, .0465, .1065), (.024, .036, .008), bk, .003, 4, root); k.cyl('pl', .0042, .010, met, (sx * .0560, .0465, .1125), n=24, bev=.001, parent=root)
    # receiver: a bowed grip and two cups that look down
    y0 = .0465; X = np.linspace(-1, 1, 49); S = []
    for u in X: z = .1420 - .0165 * abs(u) ** 2.6 + .004; h = .0112 + .0030 * abs(u) ** 3 - .006 * np.clip((abs(u) - .92) / .08, 0, 1) ** 2; b = .0140 + .0045 * abs(u) ** 4 - .006 * np.clip((abs(u) - .92) / .08, 0, 1) ** 2; d = math.atan(-.0165 * 2.6 * abs(u) ** 1.6 * np.sign(u) / .090); S.append([(u * .090 - py * math.sin(d), y0 + px, z + py * math.cos(d)) for px, py in rr(b, h, .0085, 8)])
    loft(k, 'grip', S, bk, parent=root)
    for sx in (-1, 1):
        P = [(0, .0135), (.012, .0132), (.0205, .0110), (.0262, .0060), (.0290, -.0010), (.0296, -.0070), (.0296, -.0140), (.0290, -.0152), (.0296, -.0164), (.0296, -.0225), (.0280, -.0262), (.0240, -.0275), (0, -.0265)]; o = k.lathe('cup', P[::-1], bk, (sx * .0965, y0, .1235), (0, sx * math.radians(-7), 0), 96, root)
    # cord: from the left cup down, a coil on the table, round the back
    C = spline([(-.108, y0 + .002, .097), (-.122, y0 + .004, .070), (-.136, y0 - .004, .030), (-.150, y0 - .020, .0078), (-.168, y0 - .010, .0074), (-.176, y0 + .030, .0074), (-.160, y0 + .068, .0074), (-.120, y0 + .088, .0074), (-.070, y0 + .080, .0074), (-.030, y0 + .064, .0090)], 2600); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); N = np.cross(T, (0, 0, 1.)); N /= np.linalg.norm(N, axis=1, keepdims=True); B = np.cross(T, N); ph = L / .0043 * 2 * math.pi; e = np.clip(L / .012, 0, 1)[:, None] * .0054; tube(k, 'coil', C + e * (np.cos(ph)[:, None] * N + np.sin(ph)[:, None] * B), .00165, rub, root, 8)
def chair(k, root):
    """one piece of white polypropylene out of a mould: arched back with six slots, arms, seat, four legs; a little yellow, a little scratched"""
    m = k.pbr('poly', (.60, .595, .57), .38, 0., bump=.10, scale=220, rvar=.08, cvar=.05, dist=.0004, detail=5.); nx, nz = 260, 230; W, z0, z1 = .235, .40, .86
    U, V = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, nz)); half = W * (.86 + .14 * np.clip(V * 1.6, 0, 1) - .10 * np.clip((V - .80) / .2, 0, 1) ** 2.2); arch = .055 * (1 - np.abs(U) ** 2.4) * V; X = U * half; Z = z0 + (z1 - .055 - z0) * V + arch; Y = .20 + .10 * V - .085 * (np.abs(X) / W) ** 2
    cx = np.clip(np.round(X / .054 - .5) + .5, -2.5, 2.5) * .054 * 1.; dx = np.abs(X - cx); lo, hi = .475, .765 + .040 * (1 - (np.abs(cx) / .16) ** 2); r = .0135; dz = np.maximum(np.maximum(lo + r - Z, Z - (hi - r)), 0); slot = (np.hypot(np.maximum(dx - 0, 0), dz) < r) & (np.abs(X) < .155)
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1) if not (slot[j, i] and slot[j, i + 1] and slot[j + 1, i] and slot[j + 1, i + 1])]; o = k.mesh('back', list(zip(X.ravel(), Y.ravel(), Z.ravel())), F, m, root, smooth=True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .009; s.offset = 0
    for sx in (-1, 1):                                      # rim of the back, arm, front leg in one sweep
        P = spline([(sx * .232, .205, .42), (sx * .236, .215, .56), (sx * .240, .175, .640), (sx * .262, .06, .655), (sx * .272, -.10, .650), (sx * .268, -.205, .625), (sx * .262, -.235, .56), (sx * .255, -.245, .40), (sx * .262, -.262, .02)], 60); S = []
        for i, p in enumerate(P): t = P[min(i + 1, 59)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); side = np.array((1., 0, 0)); up = np.cross(side, t); up /= np.linalg.norm(up); S.append([tuple(p + a * side + b * up) for a, b in rr(.026, .0065, .006, 5)])
        loft(k, 'arm', S, m, parent=root); k.box('leg', (sx * .225, .25, .21), (.045, .030, .42), m, .008, 3, root, rot=(math.radians(-7), 0, 0))
    e = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; loft(k, 'top', [[(x * 1.0, y, z) for x, y in rr(.0 + .225 * f, .225 * f, .06, 8)] for z, f in ((.395, .97), (.405, 1.), (.418, 1.), (.424, .98))], m, parent=root)
def lights(k, v):
    vl = k.sc.view_layers[0]; [vl.lightgroups.add(name=n) for n in LAMPS]; x, d = v['at']; at = (x, d, v['top'] + (.08 if v['top'] else .7))
    def a(g, *q, **w): o = k.area(*q, (1, 1, 1), **w); o.lightgroup = g; return o
    l = k.D.lights.new('bl', 'POINT'); l.energy = 5.; l.shadow_soft_size = .045; q = k.link(k.D.objects.new('bl', l)); q.location = (-.363, 2.28, 1.37); q.visible_camera = False; q.lightgroup = 'lamp'
    for sx in (-.42, .0, .42): a('cold', (1.05 + sx, 4.4, 1.9), at, .30, 2.6, 16.)               # the tall window behind him, three panes
    a('rim', (-.35, d + 1.15, 1.95), at, 1.7, .16, 14.); a('key', (-1.05, -.10, 2.0), at, .55, .75, 12.); k.world.inputs[1].default_value = .30; k.world.inputs[0].default_value = (1, 1, 1, 1); k.sc.world.lightgroup = 'env'
    for y in (.3, 1.7, 3.1):                                # by day: a white ceiling with rows of lamps in it, and the bright slit of the window behind on the right
        a('day', (-.2, y, 2.75), (-.2, y, 0), 5., 1.25, 40.)
        for x_ in (-1.2, 0., 1.2): a('day', (x_, y, 2.70), (x_, y, 0), .09, .09, 1.6)
    a('win', (1.05, 3.2, 2.1), at, .45, 1.5, 30.)
def scene(view, layer, scale, spp):
    sys.path.insert(0, HERE); import figures3d as G; v = VIEWS[view]; k = G.Kit(spp, scale); sc = k.sc; vl = sc.view_layers[0]; y = sc.cycles; y.use_light_tree = True; y.use_denoising = False; vl.cycles.denoising_store_passes = True; y.sample_clamp_indirect = 1.; y.diffuse_bounces = 2; y.adaptive_threshold = .012; y.adaptive_min_samples = 16; sc.render.film_transparent = True; sc.render.use_motion_blur = False
    root = k.link(k.D.objects.new('root', None)); (chair if view == 'chair' else phone)(k, root); root.location = (*v['at'], v['top']); root.rotation_euler = (0, 0, math.radians(v['turn'])); root.scale = (v['size'],) * 3
    lights(k, v); parts = [o for o in root.children_recursive if o.type != 'EMPTY']
    if layer == 'mirror': root.scale = (v['size'], v['size'], -v['size'])
    if layer in ('floor', 'bare'):
        k.box('table', (0, v['at'][1], v['top'] - .01), (4, 2.6, .02), k.pbr('white', (.8, .8, .8), .9, spec=0.))
        for o in parts: o.visible_camera = False; o.hide_render = layer == 'bare'
    if layer == 'mirror':                                   # what the table gives back is lit from above: the lamps are mirrored too
        for o in list(k.D.objects):
            if o.type == 'LIGHT': o.location.z = 2 * v['top'] - o.location.z; o.rotation_mode = 'QUATERNION'; from_ = o.rotation_euler.to_quaternion(); from_.x, from_.y = -from_.x, -from_.y; o.rotation_quaternion = from_
    e = v.get('eye', (0, 0, 1.05)); k.look(0, e, (e[0], e[1] + 1, e[2]), (e[0], v['at'][1], e[2]), 8., keys=False); k.cam.data.dof.use_dof = False
    r = sc.render; x0, y0, x1, y1 = v['box']; W, H = x1 - x0, y1 - y0; r.resolution_x, r.resolution_y = W, H; k.cam.data.sensor_width = 50 * W / PXM; k.cam.data.shift_x = ((x0 + x1) / 2 - 540) / W; k.cam.data.shift_y = -((y0 + y1) / 2 - 960) / W; q = r.image_settings
    if hasattr(q, 'media_type'): q.media_type = 'MULTI_LAYER_IMAGE'
    q.file_format = 'OPEN_EXR_MULTILAYER'; q.color_depth = '16'; q.exr_codec = 'ZIP'; os.makedirs(PROPS, exist_ok=True); r.filepath = f'{PROPS}/{view}_{layer}.exr'; t = time.time(); k.b.ops.render.render(write_still=True); print(f'## {view} {layer} {time.time() - t:.0f} s', flush=True)
def clean(view):
    sys.path.insert(0, HERE); import steel_light as SL; O = {}
    for layer in ('body', 'mirror', 'floor', 'bare'):
        p = f'{PROPS}/{view}_{layer}.exr'
        if not os.path.exists(p): continue
        D = SL.layers(p); nm = {n.split('.')[-1]: n for n in D}; g = lambda n, k='RGB': np.nan_to_num(np.dstack([D[nm[n]][c] for c in k])); alb, nrm = np.clip(g('Denoising Albedo') + (g('Denoising Specular Albedo') if 'Denoising Specular Albedo' in nm else 0), 0, 1), g('Denoising Normal', 'XYZ')
        for l in LAMPS: O[layer, l] = np.maximum(SL.oidn(g('Combined_' + l), alb, nrm), 0)[..., ::-1]
        O[layer, 'a'] = np.clip(D[nm['Combined']]['A'], 0, 1)
    R = dict(a=np.uint8(O['body', 'a'] * 255 + .5))
    for l in LAMPS: R[l] = O['body', l].astype(np.float16)
    if ('mirror', 'a') in O:
        R['ma'] = np.uint8(O['mirror', 'a'] * 255 + .5)
        for l in LAMPS: R['m_' + l] = O['mirror', l].astype(np.float16)
    if ('floor', 'a') in O:
        for l in LAMPS: s = O['floor', l].mean(-1) / np.maximum(O['bare', l].mean(-1), 1e-5); R['s_' + l] = np.uint8(np.clip(s, 0, 1) * 255 + .5)
    np.savez_compressed(f'{PROPS}/{view}.npz', **R); print(view, round(os.path.getsize(f'{PROPS}/{view}.npz') / 1e6, 1), 'MB')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'render': scene(a[1], a[2], float(a[3]) if len(a) > 3 else 1., int(a[4]) if len(a) > 4 else 128)
    if a[0] == 'clean': clean(a[1])
