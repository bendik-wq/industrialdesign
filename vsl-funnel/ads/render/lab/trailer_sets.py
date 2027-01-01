"""TRAILER SETS: two dark rooms for a 16:9 intro, photographed in Blender Cycles on twos (24 fps numbers of the film, only the even ones exist). How-to: trailer_sets.md
    python3 trailer_sets.py prep                                       once: the body in its pose, the contract
    $BPY    trailer_sets.py render SET[:VARIANT] [FRAMES SCALE SPP]    -> $LF/tmp/sets/SET/NNNNN.exr (raw, linear, with masks)
    python3 trailer_sets.py finish SET[:VARIANT] [FRAMES]              -> $LF/sets/SET/NNNNN.png, exr/NNNNN.exr (linear), mask/NNNNN.png
SET = door (0-23) | table (48-71) | zero | own | shops | vault | hundred (hundred:two = from the other side) | low (the table from close over the wood): these count from 0          VARIANT = a key of TEXT or the words themselves; also TEXT_='...'
Metres, z up, the lens looks along +y. mask: R letters, G man, B contract (zero: B the light seen round and through the 0)."""
import math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LF = os.environ['LF']; T = LF + '/tmp/sets'; OUT = LF + '/sets'; R_ = os.path.dirname(LF)
FIG = os.environ.get('FIG', R_ + '/pro_impossible/tmp/fig'); PAGE = os.environ.get('PAGE', R_ + '/pro_impossible/tmp/c3d/b4k/print.png'); INTER = os.environ.get('FACE_BLACK', '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf')
SPAN = dict(door='0-23', table='48-71', zero='0-19', own='0-23', shops='0-15', vault='0-11', low='0-11', hundred='0-19')
TEXT = dict(one='Buy one.', seen='never seen someone', impossible='impossible'); FIRST = dict(table='', door='', zero='', own='', shops='', vault='', low='', hundred='')
W, H = 1920, 1080
sm = lambda x, a=0., b=1.: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a))))
def frames(s): return [f for p in s.split(',') for f in range(int(p.split('-')[0]), int(p.split('-')[-1]) + 1) if f % 2 == 0]
def split(s): n, _, v = s.partition(':'); return n, v or FIRST[n]
def folder(n, v): return n + ('_' + v if v else '')
def words(v): return os.environ.get('TEXT_') or TEXT.get(v or 'one', v)
# ================================================================ prep (system python: cv2, numpy)
def people():
    """the body (shadow_people: MakeHuman, CC0) posed once: head, neck and hands as they are, and where the joints stand: the suit is cut round those (tailor) -> people.npz"""
    keep = os.environ['LF']; os.environ['LF'] = os.path.join(os.path.dirname(os.path.dirname(R_)), 'lf'); os.environ.setdefault('SRC', ''); sys.path[:0] = [HERE]; import shadow_people as SP; os.environ['LF'] = keep
    p = SP.pose(at=(0, 0), yaw=180., lean=-1., head=(-8., -1., -1.), L=('b', .272, -.150, .045), R=('b', -.268, -.145, .035), eL=(.55, -.1, -.8), eR=(-.55, -.1, -.8), footL=(.125, 0., .02), footR=(-.120, 0., -.03), toeL=12., toeR=-10.)
    v, f, (b, R, P, _) = SP.skinned('max', p); Q = lambda q: np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1); top = b.i[np.arange(len(b.i)), b.w.argmax(1)]; name = np.array([n for n, _ in sorted(b.b.items(), key=lambda q: q[1])])[top]
    keepv = np.array([n in ('head', 'neck') or n[:4] == 'hand' or (n[0] == 'f' and n[1].isdigit()) for n in name]); g = f[keepv[f].all(1)]; u = np.unique(g); re = np.full(len(v), -1); re[u] = np.arange(len(u))
    np.savez_compressed(T + '/people.npz', v=Q(v)[u], f=re[g], part=name[u], bones=np.array(list(b.b)), joints=np.array([Q(np.asarray(P[i])) for i in b.b.values()]), turn=Q(np.asarray(R[b.b['head']]).T)); print({n: np.round(Q(np.asarray(P[i])), 3).tolist() for n, i in b.b.items() if n[0] != 'f' or n in ('footL', 'farmL', 'farmR')})
def prep():
    import cv2; os.makedirs(T, exist_ok=True); people()
    p = cv2.imread(PAGE, 0); np.save(T + '/page.npy', cv2.resize(p, (1470, 2079), interpolation=cv2.INTER_AREA).astype(np.float16) / 255)
# ================================================================ Blender
def kit(spp, scale, lens=40., fstop=4.):
    sys.path.insert(0, HERE); import figures3d as G; G.T = FIG; k = G.Kit(spp, 1.); r = k.sc.render; r.resolution_x, r.resolution_y = W, H; r.resolution_percentage = int(round(100 * float(scale))); r.threads = int(os.environ.get('THR', 2)); r.fps, r.fps_base = 24, 1.
    q = k.cam.data; q.sensor_width = 36.; q.lens = lens; q.clip_end = 6000; q.dof.aperture_fstop = fstop; k.world.inputs[1].default_value = 0.; r.motion_blur_shutter = .5
    y = k.sc.cycles; y.use_light_tree = True; y.max_bounces, y.diffuse_bounces, y.glossy_bounces = 5, 2, 3; y.adaptive_threshold = .02; y.adaptive_min_samples = 12; y.sample_clamp_indirect = 2.; y.denoising_quality = 'HIGH'; y.denoising_prefilter = 'ACCURATE'
    vl = k.sc.view_layers[0]; a = vl.aovs.add(); a.name = 'mask'; a.type = 'COLOR'; q = r.image_settings
    if hasattr(q, 'media_type'): q.media_type = 'MULTI_LAYER_IMAGE'
    q.file_format = 'OPEN_EXR_MULTILAYER'; q.color_depth = '16'; q.exr_codec = 'ZIP'; return k
def mark(m, col):
    """this material counts in the mask"""
    n = m.node_tree.nodes; a = n.new('ShaderNodeOutputAOV'); a.aov_name = 'mask'; a.inputs['Color'].default_value = (*col, 1); return m
LETTER, FIGURE, SHEET = (1, 0, 0), (0, 1, 0), (0, 0, 1)
class N:
    """short hand for shader nodes"""
    def __init__(s, k, name): s.m, s.n, s.l, s.o = k.nodes(name); s.p = s.n.new('ShaderNodeBsdfPrincipled'); s.I = s.p.inputs; s.l.new(s.p.outputs[0], s.o.inputs[0]); s.c = s.n.new('ShaderNodeTexCoord')
    def put(s, a, i):
        if hasattr(a, 'is_output'): s.l.new(a, i)
        else: i.default_value = a
    def math(s, op, a, b=0., c=0.):
        q = s.n.new('ShaderNodeMath'); q.operation = op; [s.put(v, q.inputs[i]) for i, v in enumerate((a, b, c))]; return q.outputs[0]
    def noise(s, scale, stretch=(1, 1, 1), detail=2., src='Object', rough=.5):
        g = s.n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = stretch; s.l.new(s.c.outputs[src] if isinstance(src, str) else src, g.inputs[0]); t = s.n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; t.inputs['Roughness'].default_value = rough; s.l.new(g.outputs[0], t.inputs['Vector']); return t.outputs[0]
    def ramp(s, x, a, b, lo=0., hi=1., smooth=True):
        q = s.n.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'; [s.put(v, q.inputs[i]) for i, v in enumerate((x, a, b, lo, hi))]; return q.outputs[0]
    def bump(s, h, strength=1., dist=.001, normal=None):
        b = s.n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist; s.l.new(h, b.inputs['Height']); normal and s.l.new(normal, b.inputs['Normal']); return b.outputs[0]
    def mix(s, f, a, b):
        x = s.n.new('ShaderNodeMix'); x.data_type = 'RGBA'; s.put(f, x.inputs[0]); C = [q for q in x.inputs if q.type == 'RGBA']; [s.put(v if hasattr(v, 'is_output') else (*v, 1), C[i]) for i, v in enumerate((a, b))]; return [q for q in x.outputs if q.type == 'RGBA'][0]
    def xyz(s, src='Object'): x = s.n.new('ShaderNodeSeparateXYZ'); s.l.new(s.c.outputs[src] if isinstance(src, str) else src, x.inputs[0]); return x.outputs
    def image(s, im, vec, ext='REPEAT'): t = s.n.new('ShaderNodeTexImage'); t.image = im; t.extension = ext; s.l.new(vec, t.inputs[0]); return t.outputs[0]
def letters(k, text, cap, depth, m, side=None, bev=.007, space=.985, name='letters'):
    """heavy grotesk as solid blocks: width centred on 0, foot on z = 0, front at y = 0. cap = height of a capital in metres. Returns the object and its width"""
    cu = k.D.curves.new(name, 'FONT'); cu.body = text; cu.font = k.D.fonts.load(INTER, check_existing=True); cu.size = cap / .727; cu.space_character = space; cu.space_word = .85; cu.align_x = 'CENTER'; cu.extrude = depth / 2 - bev * cap; cu.bevel_depth = bev * cap; cu.bevel_resolution = 2; cu.offset = -bev * cap * .8; cu.resolution_u = 14; cu.space_line = .92
    o = k.link(k.D.objects.new(name, cu)); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, depth / 2, 0); cu.materials.append(m)
    for i, c in enumerate(text):
        if c == '.' and i: cu.body_format[i - 1].kerning = float(os.environ.get('KERN', 4.))      # a full stop keeps its distance: in depth the e would lean on it
    k.b.context.view_layer.update(); q = [tuple(v) for v in o.bound_box]; x = [a[0] for a in q]; o.location.x = -(min(x) + max(x)) / 2; return o, max(x) - min(x)
def tailor(k, at):
    """a man in a suit from behind, cut at the chest by the picture: shoulders and sleeves are one clean outline, the armhole is a seam in it; collar, a finger of shirt, neck, ears, real hair"""
    d = np.load(T + '/people.npz'); root = k.link(k.D.objects.new('man', None)); root.location = at; suit = cloth(k); cy = .027
    def loft(name, rings, m, cap=True, p=2.5, n=160):
        """rings (centre, half width, half depth, tilt): superellipses lying flat"""
        V, F = [], []; t = np.arange(n) * 2 * math.pi / n; c, s_ = np.cos(t), np.sin(t)
        for (x, y, z), a, b, *q in rings: e = q[1] if len(q) > 1 else p; r = (np.abs(c) ** e + np.abs(s_) ** e) ** (-1 / e); V += [(x + a * r[i] * c[i], y + b * r[i] * s_[i], z + (q[0] * b * r[i] * s_[i] if q else 0.)) for i in range(n)]
        for j in range(len(rings) - 1): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        if cap: F += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]
        return k.mesh(name, [tuple(map(float, q)) for q in V], F, m, root, smooth=True)
    # outline: height, half width, half depth, middle. The shoulder falls 20 degrees from the collar, turns over a padded edge and hangs straight into the sleeve
    K = np.array([(1.00, .268, .118, .000), (1.15, .266, .122, .000), (1.28, .261, .126, -.004), (1.38, .254, .124, -.008), (1.44, .249, .116, -.011), (1.475, .245, .106, -.012), (1.497, .238, .097, -.012), (1.511, .222, .091, -.010), (1.524, .190, .086, -.006), (1.541, .146, .081, .001), (1.558, .108, .076, .010), (1.576, .080, .070, .020), (1.592, .066, .062, .030)])
    u = np.linspace(0, 1, len(K)); t = np.linspace(0, 1, 90); A = np.stack([np.interp(t, u, K[:, i]) for i in range(4)], 1)
    for _ in range(6): A[1:-1] = (A[:-2] + 2 * A[1:-1] + A[2:]) / 4
    o = loft('suit', [((0., cy + a[3], a[0]), a[1], a[2], 0., 2.35 if a[0] < 1.5 else 2.2) for a in A], suit); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .0035; q.use_smooth_shade = True; q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = 4
    k.b.context.view_layer.update(); dg = k.b.context.evaluated_depsgraph_get(); me = k.D.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; n = len(me.vertices); V, NN = np.zeros(n * 3, np.float32), np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', V); me.vertices.foreach_get('normal', NN); V, NN = V.reshape(-1, 3), NN.reshape(-1, 3); X, Z = np.abs(V[:, 0]), V[:, 2]; back = np.clip(-NN[:, 1] * 1.8 + .25, 0, 1); G = lambda e, w: np.exp(-(e / w) ** 2); st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    xa = .200 - .020 * st(1.50 - Z, 0., .16) + .004 * st(1.40 - Z, 0., .2); D_ = -.0030 * G(X - xa, .0028) * st(Z, 1.30, 1.36) * back + .0016 * G(X - xa - .011, .008) * st(Z, 1.38, 1.46)             # armhole: one seam, the sleeve head a breath prouder
    D_ -= .020 * G(X - xa + .004, .012) * st(1.40 - Z, 0., .10) * back                                                                                                              # below the arm sleeve and back part
    D_ -= .0022 * G(V[:, 0], .0022) * back                                                                                                                                          # the seam down the middle
    for sg in (-1, 1):
        for x0, z0, x1, z1, w, dp in ((.060, 1.470, .185, 1.415, .016, .0030), (.050, 1.400, .180, 1.335, .018, .0038), (.040, 1.300, .165, 1.250, .016, .0030)): L_ = math.hypot(x1 - x0, z1 - z0); a_ = V[:, 0] * sg; e = ((a_ - x0) * -(z1 - z0) + (Z - z0) * (x1 - x0)) / L_; q = np.clip(((a_ - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / L_ ** 2, 0, 1); D_ += back * dp * np.clip(np.sin(np.pi * q), 0, 1) ** 1.5 * (G(e, w) - .5 * G(e - 1.9 * w, 1.2 * w))       # cloth drawn from the blades to the arms
    for sg, K_ in ((-1, ((1.375, .0022, .016), (1.315, .0030, .020), (1.235, .0024, .018))), (1, ((1.392, .0026, .014), (1.340, .0032, .017), (1.262, .0028, .020), (1.205, .0020, .014)))):                                 # the sleeve hangs, it is not a tube: shallow breaks in its outer edge, not the same on both sides
        for z0, dp, w in K_: e = Z - z0 + .35 * (X - .25) + .25 * V[:, 1]; D_ += .45 * st(X, .215, .245) * (V[:, 0] * sg > 0) * dp * (G(e, w) - .8 * G(e + 1.6 * w, w))
    me.vertices.foreach_set('co', (V + NN * D_[:, None]).astype(np.float32).ravel()); me.update()
    # neck, collar, shirt: they lean forward with the neck
    v, f, part = d['v'].astype(float), d['f'], d['part']; nk = v[(np.abs(v[:, 2] - 1.60) < .02) & (part == 'neck')]; ny = float((nk[:, 1].min() + nk[:, 1].max()) / 2) - .004; linen = mark(k.pbr('linen', (.74, .75, .72), .8), FIGURE)
    def ring(name, a, b, m, P, lift, z_): return loft(name, [((0, ny + e, z_ + q), a + g, b + g, lift) for q, g, e in P], m, cap=False, p=2.1)
    ring('collar', .069, .068, suit, ((-.020, .020, -.004), (-.008, .0175, -.002), (.010, .0125, 0), (.022, .0085, .002), (.0265, .0055, .003), (.0275, .0025, .003), (.0255, 0, .003), (0, -.002, 0)), -.42, 1.586)
    ring('shirt', .0635, .0625, linen, ((0, .0030, 0), (.030, .0022, .002), (.0425, .0014, .004), (.0440, 0, .004), (.0425, -.0014, .004), (.010, -.002, 0)), -.38, 1.584)
    # head: a mesh of our own body, finer; the hair stands on it
    yw = math.radians(TURN); hd = np.isin(part, ('head', 'neck')); m_ = v[hd & (v[:, 2] > 1.74)]; m_ = (m_.max(0) + m_.min(0)) / 2; lx, ly, lz = (v - m_) @ (math.cos(yw), -math.sin(yw), 0), (v - m_) @ (math.sin(yw), math.cos(yw), 0), v[:, 2] - v[:, 2].max(); ear = hd * np.clip((np.abs(lx) - .070) / .010, 0, 1) * (lz > -.205) * (lz < -.105) * (ly > -.045) * (ly < .035); v += (ear * np.sign(lx) * .008)[:, None] * np.array((math.cos(yw), -math.sin(yw), 0)) - (ear * .004)[:, None] * np.array((math.sin(yw), math.cos(yw), 0)); g = f[hd[f].all(1)]; q = np.unique(g); re = np.full(len(v), -1); re[q] = np.arange(len(q)); skin = mark(k.pbr('skin', (.16, .092, .064), .48, bump=.2, scale=500, cvar=.1, dist=.0003), FIGURE); o = k.mesh('head', [tuple(map(float, a)) for a in v[q]], [tuple(map(int, a)) for a in re[g]], skin, root, smooth=True); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2; k.b.context.view_layer.update(); hair(k, o, root, d); return root
def hair(k, head, root, d, num=26000, seed=4):
    """cropped sides, longer on top, parted on his left: every hair a curve that lies on the skull, combed, a few that do not obey"""
    r = np.random.default_rng(seed); m = head.evaluated_get(k.b.context.evaluated_depsgraph_get()).to_mesh(); n = len(m.vertices); P, Q = np.zeros(n * 3, np.float32), np.zeros(n * 3, np.float32); m.vertices.foreach_get('co', P); m.vertices.foreach_get('normal', Q); P, Q = P.reshape(-1, 3), Q.reshape(-1, 3); F = np.array([p.vertices[:] for p in m.polygons if len(p.vertices) == 4]); M = d['turn'].reshape(3, 3); J = dict(zip(d['bones'], d['joints'])); c = J['head']
    yaw = math.radians(TURN); fw, sd = np.array((math.sin(yaw), math.cos(yaw), 0)), np.array((math.cos(yaw), -math.sin(yaw), 0)); top = P[:, 2].max(); sk = P[P[:, 2] > top - .10]; mid = (sk.max(0) + sk.min(0)) / 2; loc = lambda p: np.stack([(p - mid) @ sd, (p - mid) @ fw, p[:, 2] - top], 1); st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    L = loc(P); half = np.abs(L[L[:, 2] > -.09][:, 0]).max(); front = L[L[:, 2] > -.09][:, 1].max(); print('skull half', half, 'front', front, 'top', top)
    line = lambda l: np.interp(l[:, 1], (-.10, -.07, -.035, -.005, .020, .045, .060, front), (-.197, -.188, -.150, -.104, -.096, -.106, -.075, -.045)) + .004 * np.sin(l[:, 0] * 160)            # where hair begins: nape, behind and over the ear, temple, forehead
    A = P[F]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 3] - A[:, 0]), axis=1); ce = loc(A.mean(1)); ok = (ce[:, 2] > line(ce)) & (np.abs(ce[:, 0]) < half * np.sqrt(np.clip(1 - (np.minimum(ce[:, 2] + .085, 0) / .20) ** 2, 0, 1)) * 1.02); w = ar * ok; i = r.choice(len(F), num, p=w / w.sum()); a, b = r.random((2, num, 1)); p = (A[i, 0] * (1 - a) + A[i, 1] * a) * (1 - b) + (A[i, 3] * (1 - a) + A[i, 2] * a) * b
    l = loc(p); h = np.clip((l[:, 2] - line(l)) / .11, 0, 1); T_ = st(l[:, 2], -.060, -.022); ln = (.004 + .017 * h) * (1 - T_) + T_ * (.040 + .012 * st(l[:, 1], -.02, .07)); ln *= r.uniform(.75, 1.15, num); wild = r.random(num) < .035; ln[wild] *= 1.25; lift = (.0012 + .0045 * h) * (1 - T_) + T_ * .0125; lift = lift * r.uniform(.35, 1.1, num); lift[wild] *= 1.8; clump = lambda q: np.sin(q[:, 0] * 210 + 3 * np.sin(q[:, 1] * 90)) * .5 + np.sin(q[:, 1] * 170 + 2 * np.sin(q[:, 2] * 120)) * .5
    S = 7; C = np.zeros((num, S, 3)); q = p.copy(); part_x = -.030
    def near(q): return np.concatenate([((q[j:j + 1000, None] - Ps[None]) ** 2).sum(-1).argmin(1) for j in range(0, len(q), 1000)])
    use = np.nonzero(L[:, 2] > -.24)[0]; use = use if len(use) < 5000 else r.choice(use, 5000, replace=False); Ps, Qs = P[use], Q[use]
    for s in range(S):
        j = near(q); nn = Qs[j]; e = ((q - Ps[j]) * nn).sum(1, keepdims=True); t = s / (S - 1); H_ = lift * (np.sin(min(1., t * 1.25) * math.pi / 2) - .25 * T_ * t ** 2); q = q - nn * e + nn * H_[:, None]; C[:, s] = q; l = loc(q); tp = st(l[:, 2], -.060, -.022)[:, None]; sg = np.where(l[:, :1] > part_x, 1., -1.); over = sg * sd * .95 - fw * .42 + np.array((0, 0, .1)); down = np.array((0, 0, -1.)) - fw * .38; fl = over * tp + down * (1 - tp); an = (clump(l) * .30 + r.normal(0, .05, num) + wild * r.normal(0, .5, num))[:, None]; fl = fl + np.cross(nn, fl) * an; fl -= nn * (fl * nn).sum(1, keepdims=True); fl /= np.linalg.norm(fl, axis=1, keepdims=True) + 1e-9; q = q + fl * (ln / (S - 1))[:, None]
    cu = k.D.hair_curves.new('hair'); cu.add_curves([S] * num); cu.points.foreach_set('position', C.astype(np.float32).ravel()); rad = (np.linspace(1, .35, S)[None] * r.uniform(.00007, .00012, (num, 1))).astype(np.float32); (cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', rad.ravel()); o = k.link(k.D.objects.new('hair', cu), root); m_ = mark(k.pbr('hairs', (.012, .009, .007), .38, spec=.6), FIGURE); cu.materials.append(m_); k.sc.cycles_curves.shape = 'THICK'
    # the scalp under it is dark too
    at = head.data; dk = mark(k.pbr('scalp', (.012, .010, .008), .7), FIGURE); at.materials.append(dk); V = np.zeros(len(at.vertices) * 3, np.float32); at.vertices.foreach_get('co', V); V = V.reshape(-1, 3); ce = loc(np.array([V[list(p.vertices)].mean(0) for p in at.polygons])); at.polygons.foreach_set('material_index', ((ce[:, 2] > line(ce) + .006) & (np.abs(ce[:, 0]) < half * 1.02)).astype(np.int32))
TURN = 8.
def cloth(k, c=(.013, .0135, .015)):
    """dark worsted: a fine twill, a soft shine where light grazes"""
    s = N(k, 'suit'); s.I['Base Color'].default_value = (*c, 1); s.I['Roughness'].default_value = .62; s.I['Specular IOR Level'].default_value = .4; s.I['Sheen Weight'].default_value = .5; s.I['Sheen Roughness'].default_value = .3; s.I['Sheen Tint'].default_value = (.5, .55, .55, 1)
    s.l.new(s.bump(s.noise(1500, (1, 1, .5), 2), .35, .0004, s.bump(s.noise(7., (1, 1, .5), 3), .35, .010)), s.I['Normal']); return mark(s.m, FIGURE)
def track(k, fn, n, first=0):
    """camera from fn(frame) -> (eye, aim, focus metres or point); a key on every frame, straight between"""
    from mathutils import Vector; c = k.cam
    for f in range(first - 1, n + 2):
        e, a, fo = fn(f); d = (Vector(a) - Vector(e)).normalized(); c.location = e; c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.data.dof.focus_distance = fo if not isinstance(fo, tuple) else (Vector(fo) - Vector(e)).dot(d); [c.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]; c.data.dof.keyframe_insert('focus_distance', frame=f)
# ---------------------------------------------------------------- 1 the table
TOP = .74
def walnut(k, along='y'):
    """lacquered veneer: grain along the table, book-matched sheets, a coat that is a true mirror with a little haze and wiping marks"""
    s = N(k, 'walnut'); v = np.load(FIG + '/desk.npy').astype(np.float32); v = v / v.mean(); im = k.img('veneer', np.repeat(v[..., None], 3, -1)); x, y, z = s.xyz()
    if along == 'x': x, y = y, x
    c = s.n.new('ShaderNodeCombineXYZ'); sheet = s.math('PINGPONG', s.math('ADD', x, 40.), .425); s.l.new(s.math('MULTIPLY', y, 1 / 2.4), c.inputs[0]); s.l.new(s.math('MULTIPLY', sheet, 1 / .9), c.inputs[1]); t = s.image(im, c.outputs[0], 'MIRROR'); g = s.n.new('ShaderNodeRGBToBW'); s.l.new(t, g.inputs[0]); g = g.outputs[0]
    s.l.new(s.mix(s.ramp(g, .55, 1.5, 0, 1, False), (.012, .0055, .0032), (.105, .050, .027)), s.I['Base Color']); s.I['Roughness'].default_value = .42; s.I['Specular IOR Level'].default_value = .3; s.I['Coat Weight'].default_value = 1.; s.I['Coat IOR'].default_value = 1.65
    s.l.new(s.ramp(s.noise(2.2, (1, .35, 1), 5), .35, .70, .035, .115), s.I['Coat Roughness']); s.l.new(s.bump(s.noise(1.1, (1, .6, 1), 1), .5, .0012), s.I['Coat Normal']); return s.m
def hide(k):
    """dark leather with pores and creases"""
    s = N(k, 'leather'); s.I['Base Color'].default_value = (.016, .0125, .0110, 1); s.I['Specular IOR Level'].default_value = .5; s.l.new(s.ramp(s.noise(9, detail=5), .3, .7, .26, .46), s.I['Roughness']); v = s.n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 420; s.l.new(s.c.outputs['Object'], v.inputs['Vector'])
    s.l.new(s.bump(v.outputs[0], .35, .0008, s.bump(s.noise(14, (1, 1, 2.2), 4), .45, .012)), s.I['Normal']); return s.m
def armchair(k, leather, steel):
    """one boardroom chair, looks towards -y, origin on the floor: upholstered back with three upright channels, thick seat, closed arms, four-star foot; one mesh"""
    P = []
    def pad(name, w, h, d, nx=60, nz=60, channels=0, bend=0., r=.07, p=5.):
        """cushion standing in x z: soft edge, seams"""
        U, V = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, nz)); U, V = np.sign(U) * (1 - (1 - np.abs(U)) ** 1.6), np.sign(V) * (1 - (1 - np.abs(V)) ** 1.6); q = (np.abs(U) ** p + np.abs(V) ** p) ** (1 / p); sq = np.maximum(np.abs(U), np.abs(V)) / np.maximum(q, 1e-6); X, Z = U * sq * w / 2, V * sq * h / 2; e = np.minimum(w / 2 * (1 - np.maximum(np.abs(U), 1e-9)), h / 2 * (1 - np.abs(V))); roll = np.sqrt(np.clip(1 - (1 - np.clip(e / r, 0, 1)) ** 2, 0, 1)); seam = 0.
        if channels: c = (U * .5 + .5) * channels; seam = np.exp(-((c - np.round(c)) * w / channels / .011) ** 2) * .020 * np.clip(e / .05, 0, 1) - .012 * np.sin(np.pi * (c % 1)) * np.clip(e / .06, 0, 1)
        Y = lambda sg: sg * (d / 2 * roll) + (seam if sg < 0 else 0.) - bend * (X / (w / 2)) ** 2; f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]; vs = []; fs = []
        for sg in (-1, 1): n = len(vs); vs += list(zip(X.ravel(), np.asarray(Y(sg)).ravel(), Z.ravel())); fs += [tuple(n + i for i in (a if sg < 0 else a[::-1])) for a in f]
        o = k.mesh(name, [tuple(map(float, a)) for a in vs], fs, leather, smooth=True); P.append(o); return o
    b = pad('back', .60, .56, .120, 90, 70, 3, .055, .055); b.location = (0, .27, .80); b.rotation_euler = (math.radians(-9), 0, 0); s = pad('seat', .56, .56, .15, r=.06, channels=0); s.location = (0, -.03, .455); s.rotation_euler = (math.radians(92), 0, 0)
    for x in (-1, 1): a = pad('arm', .52, .10, .085, 50, 24, r=.045, p=4.); a.location = (x * .325, -.02, .675); a.rotation_euler = (0, 0, math.pi / 2); P.append(k.box('post', (x * .325, .13, .52), (.022, .05, .26), steel, .006)); P.append(k.box('post', (x * .30, .10, .40), (.09, .05, .022), steel, .006))
    P.append(k.cyl('stem', .032, .30, steel, (0, 0, .24), n=24, bev=.004))
    for a in range(4): P.append(k.box('foot', (.17 * math.cos(a * math.pi / 2 + .785), .17 * math.sin(a * math.pi / 2 + .785), .075), (.36, .048, .030), steel, .008, rot=(0, .10, a * math.pi / 2 + .785)))
    k.join(P, 'chair'); return k.b.context.view_layer.objects.active
def table(k, v):
    r = np.random.default_rng(5); text = words(v); wood = walnut(k); woodx = walnut(k, 'x'); far = 7.6; WT = 2.3
    steel = k.pbr('steel', (.12, .12, .125), .26, 1., rvar=.08, scale=30); lac = k.pbr('lac', (.008, .008, .009), .22, coat=1., bump=.10, scale=200, rvar=.05, dist=.0003); white = k.pbr('white', (.80, .74, .62), .5)
    k.box('long', (0, (far - 7.) / 2, TOP - .03), (WT, far + 7., .06), wood, .010, 4); k.box('head', (0, far + .70, TOP - .03), (8.0, 1.396, .06), woodx, .010, 4)             # a T: the short arm carries the word
    for y in (-3., 1.2, 5.4): k.box('leg', (0, y, .34), (.9, .34, .68), lac, .01)
    for x in (-3., 3.): k.box('leg', (x, far + .70, .34), (.30, .8, .68), lac, .01)
    ch = armchair(k, hide(k), steel)
    for i, y in enumerate(np.arange(-3.65, 5.6, 1.30)):
        for sx in (-1, 1): o = k.link(k.D.objects.new('ch', ch.data)); o.location = (sx * (WT / 2 + .40 + r.normal(0, .03)), y + r.normal(0, .04), 0); o.rotation_euler[2] = -sx * math.pi / 2 + r.normal(0, .08) + (.45 if (i, sx) == (5, 1) else 0.)
    ch.hide_render = True
    # the room: dark ribbed timber behind the word, everything else falls into the night
    rib = k.pbr('rib', (.075, .042, .026), .36, bump=.3, scale=40, stretch=(1, 1, .04), cvar=.3, rvar=.08, dist=.0006); wall = k.pbr('wall', (.022, .024, .023), .7, bump=.2, scale=60, cvar=.1)
    R = [k.box('rib', (x, 10.9, 1.9), (.055, .07, 3.8), rib, .006, 2) for x in np.arange(-7.5, 7.5, .105)]; k.join(R, 'ribs'); k.box('back', (0, 11.0, 1.9), (16, .06, 3.9), wall)
    for s in (-1, 1):
        k.box('side', (s * 5.6, 2, 1.9), (.1, 20, 3.9), wall)
        for y in np.arange(-5, 11, 1.9): k.box('pan', (s * 5.53, y, 1.9), (.05, 1.86, 3.3), wall, .012)
    k.box('ceil', (0, 2, 3.8), (14, 20, .1), wall); k.box('floor', (0, 2, -.05), (14, 22, .1), k.pbr('carpet', (.016, .017, .017), .95, bump=.6, scale=300, cvar=.2))
    # the word: solid blocks on a low black step; a y hangs down before it and touches the table
    s = N(k, 'cream'); s.I['Base Color'].default_value = (.86, .83, .72, 1); s.l.new(s.ramp(s.noise(3, detail=4), .3, .7, .42, .60), s.I['Roughness']); s.I['Emission Color'].default_value = (.96, .92, .79, 1); g_ = s.n.new('ShaderNodeNewGeometry'); s.l.new(s.ramp(s.math('MULTIPLY', s.xyz(g_.outputs['Normal'])[1], -1.), .80, .98, .04, .56), s.I['Emission Strength']); mark(s.m, LETTER)
    o, w = letters(k, text, 1.0, .34, s.m); f = min(1.15, 5.7 / w); o.scale = (f, f, 1); o.location.x *= f; k.b.context.view_layer.update(); z0 = min((o.matrix_world @ __import__('mathutils').Vector(q)).z for q in o.bound_box); drop = max(.05, .002 - z0); y0 = far + .30; o.location.y = y0 + .17; o.location.z = TOP + drop
    k.box('step', (0, y0 + .10 + .30, TOP + drop / 2), (w * f + .16, .60, drop), lac, .006); k.b.context.view_layer.update(); print('word', w * f, 'step', drop, flush=True)
    lo = k.D.collections.new('word'); lo.objects.link(o); k.area((-1.2, far - 3.2, 3.6), (0, y0, 1.5), 4., .4, 150., (1., .92, .78), only='word')                             # its own light, from above: the faces get a fall
    # the lamp over the contract, low on a cord
    cy = 3.55; z = 2.13; k.lathe('shade', [(.028, .20), (.045, .20), (.06, .165), (.14, .14), (.235, .05), (.255, -.045), (.250, -.045), (.228, .045), (.13, .128), (.03, .15)], lac, (0, cy, z), n=96); k.lathe('inner', [(.249, -.040), (.226, .043), (.128, .124), (.0, .14)], white, (0, cy, z - .002), n=96); k.cyl('cord', .0045, 1.5, lac, (0, cy, z + .93), n=10)
    m, e = k.emit('bulb', (1., .80, .52), 26.); k.lathe('bulb', [(.055 * math.sin(t), -.055 * math.cos(t)) for t in np.linspace(0, math.pi, 14)], m, (0, cy, z + .045), n=32)
    l = k.D.lights.new('sp', 'SPOT'); l.energy = 170.; l.color = (1., .80, .54); l.spot_size = math.radians(88); l.spot_blend = .6; l.shadow_soft_size = .05; q = k.link(k.D.objects.new('sp', l)); q.location = (0, cy, z); q.visible_camera = q.visible_glossy = False
    if not os.environ.get('NOBEAM'): beam(k, (0, cy, z - .04), .245, 1.32, z - TOP - .12)
    # contract: a sheet in its open cover, a pen
    g = k.link(k.D.objects.new('deed', None)); g.location = (.02, cy - .10, TOP); g.rotation_euler[2] = math.radians(4.5); s = N(k, 'deed'); a = np.load(T + '/page.npy').astype(np.float32); a = np.clip(a * 1.6, 0, 1) ** .6; s.I['Roughness'].default_value = .8; s.I['Specular IOR Level'].default_value = .2; t = s.image(k.img('page', np.repeat(a[..., None], 3, -1)), s.c.outputs['UV'], 'EXTEND'); gr = s.n.new('ShaderNodeRGBToBW'); s.l.new(t, gr.inputs[0]); s.l.new(s.mix(gr.outputs[0], (.80, .765, .67), (.020, .020, .022)), s.I['Base Color']); s.l.new(s.bump(s.noise(500, detail=4), .25, .0004), s.I['Normal']); mark(s.m, SHEET)
    w_, h_ = .42, .594; nx = 20; X = np.linspace(-.5, .5, nx + 1); V = [(float(x * w_), float(y * h_), .006 + .012 * max(0, abs(x) * 2 - .7) ** 2 * (1 if y < 0 else .3)) for y in (-.5, .5) for x in X]; F = [(i, i + 1, nx + 2 + i, nx + 1 + i) for i in range(nx)]; U = [q for i in range(nx) for q in ((i / nx, 0), ((i + 1) / nx, 0), ((i + 1) / nx, 1), (i / nx, 1))]
    k.mesh('deed', V, F, s.m, g, uv=U, smooth=True); k.box('cover', (0, 0, .0025), (.47, .64, .005), k.pbr('calf', (.012, .012, .012), .5, bump=.4, scale=600, dist=.0004), .002, parent=g); k.cyl('pen', .0070, .150, k.pbr('ebonite', (.010, .010, .010), .5, spec=.25), (.31, -.06, .008), (math.pi / 2, 0, .35), n=24, bev=.002, parent=g); k.cyl('ring', .0074, .006, k.pbr('ring', (.20, .20, .20), .45, 1.), (.31, -.06, .008), (math.pi / 2, 0, .35), n=24, parent=g)
    # what keeps the dark from being empty: a cold light high on either side draws the shoulders of the chairs, a warm one climbs the timber behind the word
    for s_, e_ in ((-1, 120.), (1, 70.)): k.area((s_ * 4.6, 5.8, 3.3), (s_ * 1.2, 1.5, .8), .5, 3.5, e_, (.50, .82, .70), glossy=False)
    k.area((0, 10.35, .25), (0, 10.9, 1.9), 8., .10, 60., (1., .84, .62), glossy=False)
    def cam(f): t = f - 48.; p = .90 * (1 - math.exp(-max(0., t) / 4.4)) + .10 * t / 24; y = -3.3 + 3.75 * p; return (-.05 + .05 * p, y, 1.60 - .02 * p), (0, far, 1.49), min(4.4, 1.6 + .38 * (far - y))       # hard, then nearly still
    k.cam.data.dof.aperture_fstop = 9.; k.sc.render.motion_blur_shutter = .8; track(k, cam, 72, first=46); k.cam.data.shift_y = -.050
def beam(k, at, r0, r1, h, st=.10, col=(1., .80, .54)):
    """air in the light of a lamp: a cone that only glows, bright near the shade and in its middle"""
    m, n, l, o = k.nodes('beam'); s = N.__new__(N); s.m, s.n, s.l, s.o = m, n, l, o; s.c = n.new('ShaderNodeTexCoord'); x, y, z = s.xyz(); d = s.math('MULTIPLY', z, -1. / h); R = s.math('ADD', r0, s.math('MULTIPLY', d, r1 - r0)); q = s.math('DIVIDE', s.math('SQRT', s.math('ADD', s.math('MULTIPLY', x, x), s.math('MULTIPLY', y, y))), R); a = s.math('MULTIPLY', s.ramp(q, 1., .25), s.math('DIVIDE', st * r0 * r0, s.math('MULTIPLY', R, R)))
    e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); l.new(a, e.inputs[1]); l.new(e.outputs[0], o.inputs['Volume']); m.cycles.emission_sampling = 'NONE'; c = k.lathe('beam', [(0, -h), (r1, -h), (r0, 0), (0, 0)], m, at, n=48); c.visible_shadow = c.visible_diffuse = c.visible_glossy = False; k.sc.cycles.volume_biased = True; k.sc.cycles.volume_step_rate = 2.; k.sc.cycles.volume_bounces = 0; return c
# ---------------------------------------------------------------- 2 the door
def door(k, v):
    OW, OH = 5.7, 4.25; wood = k.pbr('timber', (.050, .030, .020), .34, bump=.25, scale=22, stretch=(1, 1, .05), cvar=.35, rvar=.10, dist=.0008, detail=6, coat=.4); wall = k.pbr('plaster', (.050, .053, .050), .75, bump=.25, scale=30, cvar=.12, detail=6); steel = k.pbr('steel', (.35, .35, .36), .25, 1., rvar=.08, scale=30)
    # this side
    for s in (-1, 1): k.box('wall', (s * (OW / 2 + 4), .20, 3.2), (8, .40, 6.4), wall)
    k.box('over', (0, .20, OH + 1.2), (OW + .1, .40, 2.4), wall)
    for s in (-1, 1): k.box('jamb', (s * (OW / 2 + .02), .16, OH / 2), (.10, .56, OH), wood, .008); k.box('arch', (s * (OW / 2 + .17), -.03, (OH + .3) / 2), (.26, .08, OH + .3), wood, .012); k.box('arch2', (s * (OW / 2 + .27), -.05, (OH + .3) / 2), (.07, .10, OH + .3), wood, .012)
    k.box('lintel', (0, .16, OH + .02), (OW + .2, .56, .10), wood, .008)
    for s in (-1, 1):
        for x in np.arange(OW / 2 + .75, 8, 1.35): k.box('panel', (s * (x + .55), -.012, 1.9), (1.15, .05, 3.2), wall, .014); k.box('panel', (s * (x + .55), -.012, 4.4), (1.15, .05, 1.4), wall, .014)
        k.box('skirt', (s * (OW / 2 + .32 + 4), -.02, .12), (8, .06, .24), wood, .01)
    s = N(k, 'stone'); s.I['Base Color'].default_value = (.020, .021, .021, 1); vein = s.ramp(s.noise(1.3, detail=9, rough=.65), .36, .66); s.l.new(s.mix(vein, (.018, .019, .019), (.024, .026, .025)), s.I['Base Color']); s.l.new(s.ramp(s.noise(3., detail=6), .3, .7, .09, .15), s.I['Roughness']); s.I['Specular IOR Level'].default_value = .5
    x, y, z = s.xyz(); jx, jy = (s.ramp(s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('DIVIDE', a, 1.2)), .5)), .4975, .4990) for a in (x, y)); s.l.new(s.bump(s.math('MAXIMUM', jx, jy), -1., .002, s.bump(s.noise(1.6, detail=1), .5, .002)), s.I['Normal'])
    k.box('floor', (0, -5, -.05), (24, 30, .1), s.m)
    # that side: no room, only light. A wall of it, even and calm, a breath darker towards the edges
    s = N(k, 'light'); e = s.n.new('ShaderNodeEmission'); x, y, z = s.xyz(); q = s.math('SQRT', s.math('ADD', s.math('POWER', s.math('DIVIDE', s.math('SUBTRACT', x, .9), 5.2), 2.), s.math('POWER', s.math('DIVIDE', s.math('SUBTRACT', z, 1.1), 4.2), 2.))); fog = s.ramp(q, .10, 1.15, 1.40, .34); s.l.new(s.math('MULTIPLY', fog, s.ramp(s.noise(.55, (1, 1, 1.6), 3), .25, .75, .985, 1.015)), e.inputs[1]); e.inputs[0].default_value = (.92, .98, .87, 1); s.l.new(e.outputs[0], s.o.inputs[0]); s.m.cycles.emission_sampling = 'NONE'
    k.mesh('light', [(-14, 9, -1), (14, 9, -1), (14, 9, 10), (-14, 9, 10)], [(0, 1, 2, 3)], s.m)                             # fog with the light in it, brightest low on the right, falling away to the edges
    s = N(k, 'ground'); e = s.n.new('ShaderNodeEmission'); g = s.n.new('ShaderNodeNewGeometry'); x, y, z = s.xyz(g.outputs['Position']); q = s.math('SQRT', s.math('ADD', s.math('POWER', s.math('DIVIDE', s.math('SUBTRACT', x, .9), 5.2), 2.), (1.1 / 4.2) ** 2)); s.l.new(s.math('MULTIPLY', s.ramp(q, .10, 1.15, 1.40, .34), s.ramp(y, .3, 7.5, .50, 1.)), e.inputs[1]); e.inputs[0].default_value = (.92, .98, .87, 1); s.l.new(e.outputs[0], s.o.inputs[0]); s.m.cycles.emission_sampling = 'NONE'
    k.mesh('ground', [(-14, .36, .003), (14, .36, .003), (14, 9.05, .003), (-14, 9.05, .003)], [(0, 1, 2, 3)], s.m)         # the ground out there drowns in the same fog: no horizon
    k.area((1.6, 7.6, 4.0), (0., -4., .2), 2.6, 1.6, 5200., (.93, 1., .88), glossy=False); k.area((.5, 3.6, 5.0), (0, 3.4, 0.), 5., 3., 60., (.93, 1., .88), glossy=False)
    # two leaves that swing away from us, hung at the jambs
    for s_ in (-1, 1):
        h = k.link(k.D.objects.new('hinge', None)); h.location = (s_ * (OW / 2 - .03), .16, 0); lw = OW / 2 - .035; c = -s_ * lw / 2; P = [k.box('leaf', (c, 0, OH / 2), (lw, .055, OH - .02), wood, .004)]
        for z0, z1 in ((.18, 1.05), (1.30, OH - .20)):
            for i in (0, 1): u = c + (i - .5) * lw * .46; P.append(k.box('field', (u, 0, (z0 + z1) / 2), (lw * .40, .085, z1 - z0), wood, .016, 4)); P.append(k.box('fieldi', (u, 0, (z0 + z1) / 2), (lw * .40 - .12, .105, z1 - z0 - .12), wood, .016, 4))
        P.append(k.cyl('bar', .014, 1.1, steel, (-s_ * (lw - .09), -.085, 1.25), n=20, bev=.004)); P += [k.box('lug', (-s_ * (lw - .09), -.055, z_), (.022, .06, .022), steel, .003) for z_ in (.78, 1.72)]
        for q in P: q.parent = h
        for f in range(-2, 26): h.rotation_euler[2] = -s_ * math.radians(swing(f)); h.keyframe_insert('rotation_euler', frame=f)
    who = (-.405, -9.0, 0.); tailor(k, who); k.area((1.9, -6.6, 2.5), (who[0], -9., 1.62), .5, 1.6, 34., (.70, .90, 1.), glossy=False); k.area((-2.2, -6.9, 2.2), (who[0], -9., 1.6), .4, 1.4, 9., (.70, .90, 1.), glossy=False)       # a thin cool edge on ear, neck and shoulder
    k.area((-2.5, -10.6, 3.6), (0, -1., 1.4), 3., 2., 60., (.74, .86, .80), glossy=False, only='room'); c = k.D.collections['room']; [c.objects.link(o) for o in k.sc.collection.objects if o.type == 'MESH' and o.parent is None or o.name.startswith(('leaf', 'field', 'bar', 'lug'))]                      # just enough to know the door before it opens; not on him
    k.area((.6, -12., 2.4), (who[0], -9., 1.55), 1., .6, 1.1, (.84, .90, .90), glossy=False)
    def cam(f): p = .5 * (1 - math.exp(-f / 5.)) + .5 * f / 24; return (.0, -11. + .16 * p, 1.70), (.0, 0., 1.70), (who[0], who[1], 1.65)
    k.cam.data.dof.aperture_fstop = 11.; k.sc.render.motion_blur_shutter = .7; track(k, cam, 24)
def swing(f):
    """degrees: a crack of light on the first drawing, open on the fourth, then dead still"""
    K = ((-2, 0.), (0, 3.), (2, 34.), (4, 78.), (6, 116.)); return float(np.interp(f, *zip(*K)))
# ---------------------------------------------------------------- 3 the zero
def fog(k, y, c, r, hi, lo, box, col=(.92, .98, .87), keys=None, name='fog', band=(.10, 1.15), m_=None, power=1., wide=None):
    """a wall of light that is not a wall: a middle, a fall to the edges. keys = ((frame, factor), ...) lets it grow"""
    s = N(k, name); e = s.n.new('ShaderNodeEmission'); x, _, z = s.xyz(); W_ = s.n.new('ShaderNodeValue'); W_.outputs[0].default_value = r[0]; q = s.math('SQRT', s.math('ADD', s.math('POWER', s.math('DIVIDE', s.math('SUBTRACT', x, c[0]), W_.outputs[0]), 2.), s.math('POWER', s.math('DIVIDE', s.math('SUBTRACT', z, c[1]), r[1]), 2.))); g = s.n.new('ShaderNodeValue'); g.outputs[0].default_value = 1.; s.l.new(s.math('MULTIPLY', s.math('ADD', s.math('MULTIPLY', s.math('POWER', s.ramp(q, *band, 1., 0.), power), hi - lo), lo), g.outputs[0]), e.inputs[1]); e.inputs[0].default_value = (*col, 1); s.l.new(e.outputs[0], s.o.inputs[0]); s.m.cycles.emission_sampling = 'NONE'
    for f, v in keys or (): g.outputs[0].default_value = v; g.outputs[0].keyframe_insert('default_value', frame=f)
    for f, v in wide or (): W_.outputs[0].default_value = v; W_.outputs[0].keyframe_insert('default_value', frame=f)
    m_ and mark(s.m, m_); x0, x1, z0, z1 = box; k.mesh(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], s.m)
def grow(l, keys):
    e = l.data.energy
    for f, v in keys: l.data.energy = e * v; l.data.keyframe_insert('energy', frame=f)
def wet(k, name='wet', c=(.012, .0125, .013), lo=.03, hi=.16, size=.35, rip=.0015):
    """polished stone with a film of water: dry islands, slow ripples"""
    s = N(k, name); g = s.n.new('ShaderNodeNewGeometry').outputs['Position']; s.I['Base Color'].default_value = (*c, 1); s.l.new(s.ramp(s.noise(size, (1, 1.8, 1), 6, g), .40, .62, lo, hi), s.I['Roughness']); s.I['Specular IOR Level'].default_value = .62; s.l.new(s.bump(s.noise(size * 9, (1, .5, 1), 2, g), .5, rip), s.I['Normal']); return s.m
def figure(k, at):
    """the same man whole, for a picture in which he is small: jacket with its hem, sleeves, trousers, shoes, head"""
    d = np.load(T + '/people.npz'); J = dict(zip(d['bones'], d['joints'])); root = k.link(k.D.objects.new('fig', None)); root.location = at; suit = cloth(k); P = []; n = 48; t = np.arange(n) * 2 * math.pi / n; c, s_ = np.cos(t), np.sin(t); r = (np.abs(c) ** 2.3 + np.abs(s_) ** 2.3) ** (-1 / 2.3)
    def loft(name, rings, m):
        V = [(x + a * r[i] * c[i], y + b * r[i] * s_[i], z) for (x, y, z), a, b in rings for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]; o = k.mesh(name, [tuple(map(float, q)) for q in V], F, m, root, smooth=True); P.append(o)
    y = .027; loft('coat', [((0, y + e, z), a, b) for z, a, b, e in ((.77, .212, .134, 0), (.86, .208, .134, 0), (.95, .200, .130, 0), (1.10, .180, .116, .006), (1.24, .186, .121, 0), (1.38, .204, .124, -.008), (1.45, .212, .110, -.012), (1.488, .206, .096, -.012), (1.512, .178, .085, -.006), (1.545, .125, .077, .004), (1.59, .072, .064, .03), (1.625, .069, .066, .05))], suit)
    for q in 'LR':
        sg = np.sign(J['uarm' + q][0]); E_, W_ = J['farm' + q], J['hand' + q]; H, K_, F_ = J['thigh' + q], J['shin' + q], J['foot' + q]; S = np.array((sg * .196, y - .012, 1.430)); E_, W_ = E_ - np.array((sg * .012, 0, 0)), W_ - np.array((sg * .022, 0, 0)); H, K_, F_ = H - np.array((sg * .010, 0, 0)), K_ - np.array((sg * .022, 0, 0)), F_ - np.array((sg * .022, 0, 0)); w = lambda a, b, p: tuple(np.array(a) * (1 - p) + np.array(b) * p)
        loft('sleeve', [(S + np.array((-sg * .012, 0, .050)), .034, .046), (S + np.array((0, 0, .018)), .056, .068), (w(S, E_, .3), .062, .070), (w(S, E_, .7), .060, .065), (E_, .057, .061), (w(E_, W_, .5), .054, .057), (w(E_, W_, .97), .049, .052)][::-1], suit); loft('leg', [(H + np.array((-sg * .006, 0, .05)), .108, .118), (w(H, K_, .5), .094, .102), (K_, .084, .090), (w(K_, F_, .55), .084, .090), (F_ + np.array((0, 0, -.045)), .092, .104)][::-1], suit)
        o = k.cyl('shoe', 1., 1., k.pbr('shoe', (.01, .01, .01), .25), tuple(F_ + np.array((sg * .008, .055, -.045))), n=32, parent=root); o.scale = (.050, .145, .070); H_ = d['part']; u = np.array([p[:4] == 'hand' and p[-1] == q or (p[0] == 'f' and p[-1] == q) for p in H_])
    k.join([q for q in P if q.name.split('.')[0] in ('coat', 'sleeve', 'leg')], 'fig'); o = k.b.context.view_layer.objects.active; q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .008; q.use_smooth_shade = True; q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = 9
    v, f, part = d['v'], d['f'], d['part']; skin = mark(k.pbr('skin2', (.14, .08, .055), .5), FIGURE); hr = mark(k.pbr('hr2', (.010, .008, .007), .5), FIGURE)
    o = k.mesh('head', [tuple(map(float, q)) for q in v], [tuple(map(int, q)) for q in f], skin, root, smooth=True); o.data.materials.append(hr); ce = v[f].mean(1); hd = np.isin(part, ('head', 'neck'))[f].all(1); o.data.polygons.foreach_set('material_index', (hd & (ce[:, 2] > np.interp(ce[:, 1], (.02, .10, .20), (1.66, 1.735, 1.80)))).astype(np.int32)); return root
def stone(k):
    """pale cast stone; only its front counts in the mask, so that pictures can run inside a numeral and its sides stay stone"""
    s = N(k, 'mono'); g = s.n.new('ShaderNodeNewGeometry'); s.l.new(s.mix(s.noise(.9, detail=8), (.36, .355, .32), (.46, .45, .405)), s.I['Base Color']); s.l.new(s.ramp(s.noise(3., detail=6), .3, .7, .45, .62), s.I['Roughness']); s.l.new(s.bump(s.noise(5., detail=8), .35, .02), s.I['Normal']); a = s.n.new('ShaderNodeOutputAOV'); a.aov_name = 'mask'; q = s.n.new('ShaderNodeCombineXYZ'); s.l.new(s.ramp(s.math('MULTIPLY', s.xyz(g.outputs['Normal'])[1], -1.), .90, .97), q.inputs[0]); s.l.new(q.outputs[0], a.inputs['Color'])
    return s
def zero(k, v):
    """a hall as high as its 0. The light stands behind it, grows, and comes through it to us over the wet floor; one man in its way"""
    HH, HW_ = 14.6, 12.6; on = ((0, .16), (4, .40), (8, .78), (12, .96), (18, 1.06)); wall = k.pbr('concrete', (.034, .036, .034), .70, bump=.5, scale=2.4, cvar=.22, rvar=.12, dist=.02, detail=9.)
    s = stone(k)
    o, w = letters(k, words(v or 'nought'), 13.7, 3.0, s.m, bev=.006); o.data.resolution_u = 48; k.b.context.view_layer.update(); q = [(o.matrix_world @ __import__('mathutils').Vector(q)).z for q in o.bound_box]; f = 13.7 / (max(q) - min(q)); o.scale = (f, f, 1); o.location.x *= f; w *= f; k.b.context.view_layer.update(); o.location.z -= min((o.matrix_world @ __import__('mathutils').Vector(q)).z for q in o.bound_box) + .02; print('0 is', w, 'wide', flush=True)
    for s_ in (-1, 1):
        k.box('side', (s_ * (HW_ + .5), -10, HH / 2), (1, 130, HH), wall)
        for y in np.arange(-70.4, 9, 6.2): k.box('pier', (s_ * (HW_ - .45), y, HH / 2), (1.3, 1.5, HH), wall, .05); k.box('base', (s_ * (HW_ - .55), y, .5), (1.6, 1.8, 1.), wall, .04)
    k.box('ceil', (0, -10, HH + .5), (28, 130, 1), wall); [k.box('beam', (0, y, HH - .35), (26, 1.2, .9), wall, .04) for y in np.arange(-70.4, 9, 6.2)]
    k.box('floor', (0, -10, -.5), (28, 130, 1), wet(k, size=.16, lo=.035, hi=.13, rip=.004))
    fog(k, 15, (0, 5.0), (14.5, 13.0), 2.1, .012, (-14, 14, -1, 16), keys=on, m_=SHEET, band=(.0, 1.05), power=1.7)
    grow(k.area((0, 13.5, 8.), (0, -16, 0.), 9, 8, 17000., (.93, 1., .88), glossy=False, spread=110), on); grow(k.area((0, 9, 13.8), (0, 4, 2.), 14, 3, 1100., (.93, 1., .88), glossy=False), on)
    c = k.D.collections.new('mono'); c.objects.link(o); k.area((-9, -24, 4.), (0, 0, 2.5), 6, 5, 2700., (.90, .95, .84), only='mono'); k.area((-7, -46, 12.5), (0, 0, 6.), 6, 4, 350., (.78, .92, .84), glossy=False)      # the stone of the 0 has a light of its own, low from the left: he stays black before it, the hall stays dark
    figure(k, (0., -4.6, 0.))
    def cam(f): p = .93 * (1 - math.exp(-f / 3.6)) + .07 * f / 20; y = -66. + 32.4 * p; return (0., y, 1.70), (0., 0., 1.70), -y - 2.
    k.cam.data.shift_y = .165; k.cam.data.dof.aperture_fstop = 8.; k.sc.render.motion_blur_shutter = .8; track(k, cam, 20)
def hundred(k, v):
    """100% taller than the picture. The lens runs along it, low over the wet floor, from the 1 to the % (two: from the % back to the 1), while the dark behind opens from one side to the other"""
    sg = -1. if v == 'two' else 1.; HC = 7.2; s = stone(k); o, w = letters(k, '100%', HC, 2.2, s.m, bev=.006, space=.955); o.data.resolution_u = 40; k.b.context.view_layer.update(); q = [(o.matrix_world @ __import__('mathutils').Vector(q)).z for q in o.bound_box]; f = HC / (max(q) - min(q)); o.scale = (f, f, 1); o.location.x *= f; w *= f; k.b.context.view_layer.update(); o.location.z -= min((o.matrix_world @ __import__('mathutils').Vector(q)).z for q in o.bound_box) + .02; print('100% is', w, 'wide', flush=True)
    dark = k.pbr('concrete', (.030, .032, .030), .70, bump=.5, scale=2.4, cvar=.22, rvar=.12, dist=.02, detail=9.); k.box('floor', (0, -10, -.5), (90, 60, 1), wet(k, size=.22, lo=.035, hi=.12, rip=.003)); k.box('back', (0, 14.2, 17), (120, .5, 36), dark)          # nothing else: no pillars, no ceiling, they stood in the holes of the noughts
    on = ((0, .30), (4, .66), (8, .92), (12, 1.), (18, 1.05)); fog(k, 13, (-sg * 7., 3.0), (9., 9.5), 2.1, .010, (-60, 60, -1, 34), keys=on, m_=SHEET, band=(.0, 1.05), power=1.5, wide=((0, 7.), (4, 15.), (8, 22.), (12, 25.), (18, 26.)))
    grow(k.area((-sg * 3., 11.8, 6.), (sg * 2., -12, 0.), 22, 6, 12500., (.93, 1., .88), glossy=False), on)
    c = k.D.collections.new('mono'); c.objects.link(o); k.area((-sg * 15., -15, 3.2), (0, 0, 2.2), 5, 5, 2100., (.90, .95, .84), only='mono'); k.area((sg * 16., -12, 9.), (sg * 4., 0, 4.), 5, 3, 900., (.86, .95, .90), only='mono')
    def cam(f): p = .94 * (1 - math.exp(-f / 4.4)) + .06 * f / 20; return (sg * (-w * .60 + (w * .60 + 4.6) * p), -6.6 - 11.4 * p, .75 + .25 * p), (sg * (-w * .27 + (w * .27 + 1.6) * p), 0., 2.9 + .5 * p), 7. + 11. * p
    k.cam.data.lens = 24.; k.cam.data.shift_y = .03; k.cam.data.dof.aperture_fstop = 5.6; k.sc.render.motion_blur_shutter = .45; track(k, cam, 20)
TEXT['nought'] = '0'; TEXT['own'] = 'Own it.'
# ---------------------------------------------------------------- 4, 5 the street
SC = 70.                                                    # the shop of figures3d.py is a model 112 mm wide; here it is 7.8 m
class Shop:
    """one shop, built once; every house of the street is the same mesh with its own light switch, brick, width and height"""
    def __init__(s, k):
        import figures3d as G; s.k = k; had = set(k.D.objects); s.root, lamps, dr = G.shop_build(k, 4.); k.b.context.view_layer.update(); s.parts = [(o, o.matrix_world.copy()) for o in k.D.objects if o not in had and o.type in ('MESH', 'CURVE')]; s.lamps = [(lamps[i], lamps[i].matrix_world.copy()) for i in range(len(lamps)) if i < 3 or lamps[i].data.type == 'AREA']; s.new = [o for o in k.D.objects if o not in had]
        for o in s.new: o.hide_render = True
        m = k.D.materials['bulb'].node_tree; e = next(n for n in m.nodes if n.type == 'EMISSION'); q = m.nodes.new('ShaderNodeObjectInfo'); u = m.nodes.new('ShaderNodeVectorMath'); u.operation = 'MULTIPLY'; m.links.new(q.outputs['Color'], u.inputs[0]); u.inputs[1].default_value = e.inputs[0].default_value[:3]; m.links.new(u.outputs[0], e.inputs[0])
        m = k.D.materials['brick'].node_tree; h = next(n for n in m.nodes if n.type == 'HUE_SAT'); q = m.nodes.new('ShaderNodeObjectInfo'); m.links.new(q.outputs['Alpha'], h.inputs['Value'])
    def put(s, at, turn=0., on=((0, 1.),), up=1., wide=1., high=1., brick=1., inside=1., flip=False):
        """a house. on = ((frame, 0..1), ...) steps of its light, up = the rooms above"""
        from mathutils import Matrix; k = s.k; M = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Diagonal((SC * wide * (-1 if flip else 1), SC, SC * high, 1.))
        for o, w in s.parts:
            q = k.link(o.copy()); q.parent = None; q.matrix_world = M @ w; q.hide_render = False
            for f, v in on: q.color = (v, v, v, brick); q.keyframe_insert('color', frame=f)
            hold(q)
        for i, (o, w) in enumerate(s.lamps):
            q = k.link(o.copy()); q.data = o.data.copy(); q.parent = None; q.matrix_world = M @ w; q.hide_render = False; room = 3 <= i < len(s.lamps) - 1; e = o.data.energy * SC * SC * (up if room else inside)
            if q.data.type == 'SPOT': q.data.shadow_soft_size = .05
            for f, v in on: q.data.energy = e * v; q.data.keyframe_insert('energy', frame=f)
            hold(q.data)
def hold(x):
    """a switch, not a fade"""
    a = x.animation_data and x.animation_data.action
    if not a: return
    cs = getattr(a, 'fcurves', None) or [c for L in a.layers for st in L.strips for b in st.channelbags for c in b.fcurves]
    for c in cs:
        for p in c.keyframe_points: p.interpolation = 'CONSTANT'
def asphalt(k, puddle=.5, rough=.15, size=.30):
    """a road after rain: water in the hollows gives everything back, the stones between draw it long"""
    s = N(k, 'road'); g = s.n.new('ShaderNodeNewGeometry').outputs['Position']; dry = s.ramp(s.noise(size, (1.6, .7, 1), 6, g), puddle - .22, puddle + .24); s.l.new(s.mix(dry, (.0045, .0048, .0052), (.012, .0122, .0125)), s.I['Base Color']); s.l.new(s.ramp(dry, 0, 1, .045, rough), s.I['Roughness']); s.I['Specular IOR Level'].default_value = .65
    st = s.math('MULTIPLY', s.noise(70., (1.3, .6, 1), 3, g), s.ramp(dry, 0., 1., .06, 1.)); s.l.new(s.bump(st, .55, .010, s.bump(s.noise(2.2, (1, .5, 1), 2, g), .35, .006)), s.I['Normal']); return s.m
def towers(k, y0, y1, n, seed, x=(-90, 90), h=(18, 60), lit=.22, gap=0.):
    """the town behind: boxes with rooms in which light is on"""
    r = np.random.default_rng(seed); s = N(k, 'town'); s.I['Base Color'].default_value = (.010, .012, .013, 1); s.I['Roughness'].default_value = .6; u, v_, _ = s.xyz('UV'); cu, cv = s.math('DIVIDE', u, 1.55), s.math('DIVIDE', v_, 2.9); fu, fv = s.math('FRACT', cu), s.math('FRACT', cv); c = s.n.new('ShaderNodeCombineXYZ'); s.l.new(s.math('FLOOR', cu), c.inputs[0]); s.l.new(s.math('FLOOR', cv), c.inputs[1]); w = s.n.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '2D'; s.l.new(c.outputs[0], w.inputs['Vector']); on = s.math('LESS_THAN', w.outputs['Value'], lit)
    ins = s.math('MULTIPLY', s.math('MULTIPLY', s.math('GREATER_THAN', fu, .24), s.math('LESS_THAN', fu, .80)), s.math('MULTIPLY', s.math('GREATER_THAN', fv, .30), s.math('LESS_THAN', fv, .80))); s.l.new(s.math('MULTIPLY', s.math('MULTIPLY', on, ins), s.ramp(w.outputs['Value'], 0., lit, .08, .75, False)), s.I['Emission Strength']); s.I['Emission Color'].default_value = (1., .70, .38, 1); s.m.cycles.emission_sampling = 'NONE'; V, F, U = [], [], []
    for i in range(n):
        while True:
            X, Y = r.uniform(*x), r.uniform(y0, y1)
            if abs(X) > gap: break
        a, b, H_ = r.uniform(7, 15), r.uniform(7, 14), r.uniform(*h) * (.6 + .4 * r.random()); o = r.integers(0, 4000) * 1.55; q = len(V); V += [(X + sx * a, Y + sy * b, z) for z in (0, H_) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j in range(4): j2 = (j + 1) % 4; L_ = 2 * (a if j % 2 == 0 else b); F.append((q + j, q + j2, q + 4 + j2, q + 4 + j)); U += [(o + j * 40, 0), (o + j * 40 + L_, 0), (o + j * 40 + L_, H_), (o + j * 40, H_)]
        F.append((q + 4, q + 5, q + 6, q + 7)); U += [(0, .1)] * 4
    k.mesh('town', V, F, s.m, uv=U)
def night(k, st=.010, col=(.30, .62, .72)):
    """sky after rain: darker overhead, a breath of the town above the roofs"""
    k.world.inputs[0].default_value = (*col, 1); k.world.inputs[1].default_value = st
def lamppost(k, x, y, m, e=0., side=1):
    """an old iron street lamp with one arm; e = its light"""
    P = [k.cyl('post', .065, 5.2, m, (x, y, 2.6), n=20, bev=.01, r2=.045), k.cyl('foot', .13, .8, m, (x, y, .4), n=20, bev=.03, r2=.09), k.box('arm', (x + side * .55, y, 5.15), (1.15, .05, .06), m, .01), k.cyl('hood', .24, .20, m, (x + side * 1.08, y, 5.08), n=28, bev=.02, r2=.07)]
    if e: b, _ = k.emit('lampglow', (1., .80, .56), 16.); k.cyl('glow', .15, .05, b, (x + side * 1.08, y, 4.965), n=24); l = k.D.lights.new('lp', 'SPOT'); l.energy = e; l.color = (1., .80, .56); l.spot_size = 2.4; l.spot_blend = .8; l.shadow_soft_size = .12; q = k.link(k.D.objects.new('lp', l)); q.location = (x + side * 1.08, y, 4.92); q.visible_camera = q.visible_glossy = False
def own(k, v):
    """a street of small shops after rain. The word stands across the road, taller than a man; behind it the shops switch on, pair by pair, towards us"""
    r = np.random.default_rng(21); S = Shop(k); fx = 7.7; iron = k.pbr('iron', (.012, .013, .013), .4, .6, bump=.2, scale=60); n = 9; night(k, .018)
    for i in range(n):                                      # i = 0 stands beside the word, the last at the end of the street
        for sg in (-1, 1):
            t = max(0, 2 * ((4 - i) * 2 + (sg < 0))) + 2 if i < 5 else 0; on = ((-2, 0.), (t, 1.)) if t else ((-2, 1.),)          # far ones burn already, then one after another towards us, right, left, right
            S.put((sg * (fx + r.uniform(-.05, .10)), 1.0 + 8.05 * i + (0. if sg > 0 else -2.6), -.20), -sg * math.pi / 2, on, up=float(r.choice((0., 0., .8, 1.3))), wide=1.02, high=float(r.uniform(.92, 1.16)), brick=float(r.uniform(.45, 1.25)), inside=float(r.uniform(1.9, 2.8)), flip=bool(r.random() < .5))
    k.box('ground', (0, 60, -.1), (60, 220, .2), asphalt(k, .64)); [k.box('walk', (s_ * 9.8, -16, .06), (9.2, 24, .24), k.pbr('walk', (.05, .05, .05), .5, bump=.4, scale=20, rvar=.15), .03) for s_ in (-1, 1)]
    for y, sg in ((12., -1), (29., 1), (46., -1), (62., 1)): lamppost(k, sg * 5.35, y, iron, 800., -sg)
    towers(k, 230, 520, 70, 4, x=(-150, 150), h=(45, 150), lit=.26); fog(k, 92, (0, 5), (46, 26), .075, .0, (-60, 60, -1, 50), col=(1., .74, .48), band=(.0, 1.2)); f_ = k.D.objects['fog']; f_.visible_diffuse = False; m = f_.data.materials[0].node_tree; o_ = next(q for q in m.nodes if q.type == 'OUTPUT_MATERIAL'); e = next(q for q in m.nodes if q.type == 'EMISSION'); ad, tr = m.nodes.new('ShaderNodeAddShader'), m.nodes.new('ShaderNodeBsdfTransparent'); m.links.new(e.outputs[0], ad.inputs[0]); m.links.new(tr.outputs[0], ad.inputs[1]); m.links.new(ad.outputs[0], o_.inputs[0])
    s = N(k, 'cream'); s.I['Base Color'].default_value = (.86, .83, .72, 1); s.l.new(s.ramp(s.noise(1.2, detail=5), .3, .7, .28, .46), s.I['Roughness']); s.I['Emission Color'].default_value = (.97, .92, .79, 1); g_ = s.n.new('ShaderNodeNewGeometry'); s.l.new(s.ramp(s.math('MULTIPLY', s.xyz(g_.outputs['Normal'])[1], -1.), .80, .98, .02, .50), s.I['Emission Strength']); mark(s.m, LETTER)
    o, w = letters(k, words(v or 'own'), 2.35, .80, s.m, bev=.006); f = min(1.25, 8.7 / w); o.scale = (f, f, 1); o.location.x *= f; o.location.z = .02; print('word', w * f, flush=True)
    c = k.D.collections.new('word'); c.objects.link(o); k.area((-2.4, -8.5, 7.5), (0, 0, 1.2), 7., 1., 900., (1., .92, .78), only='word')
    for y in (-15., -7.): k.area((0, y, 9.), (0, y + 6, 0), 10, 4, 130., (.40, .72, .80), glossy=False)
    def cam(q): p = .86 * (1 - math.exp(-q / 3.4)) + .14 * q / 24; y = -26. + 13.2 * p; return (-.35 + .35 * p, y, .92 + .1 * p), (0., 0., 1.50), -y + .5
    k.cam.data.shift_y = .035; k.cam.data.dof.aperture_fstop = 5.6; k.sc.render.motion_blur_shutter = .8; track(k, cam, 24)
def shops(k, v):
    """a shutter goes up, light; the lens flies back and it is one of a whole row"""
    r = np.random.default_rng(5); S = Shop(k); iron = k.pbr('iron', (.012, .013, .013), .4, .6, bump=.2, scale=60); night(k, .016); order = {1: 6, -1: 6, 2: 8, -2: 8, 3: 10, -3: 10, 4: 10, -4: 12, 5: 12, -5: 12}
    for i in range(-5, 6): S.put((i * 8.05, r.uniform(-.05, .05) * abs(i), -.20), 0., ((-2, .85), (4, 1.)) if i == 0 else ((-2, 0.), (order[i], 1.)), up=0. if i == 0 else float(r.choice((0., .8, 1.2))), wide=1.02, high=1. if i == 0 else float(r.uniform(.90, 1.18)), brick=1. if i == 0 else float(r.uniform(.45, 1.25)), inside=2.4 if i == 0 else float(r.uniform(1.9, 2.9)), flip=bool(i % 2))
    k.box('ground', (0, -30, -.1), (140, 75, .2), asphalt(k, .56, .11, .55)); towers(k, 110, 330, 90, 8, x=(-210, 210), h=(34, 100), lit=.24)
    for x in (-20.2, -4.2, 12., 28.): lamppost(k, x, -2.75, iron, 900. if x != -4.2 else 500., 1)
    # roller shutter: narrow steel slats, rising on the first drawings
    st = k.pbr('slat', (.10, .105, .105), .42, .8, bump=.2, scale=30, rvar=.1, cvar=.15); z0, z1 = .16, 3.62; x0 = 48.4 * SC / 1000 * 1.02; nz = 46; V, F = [], []; h = (z1 - z0) / nz
    for j in range(nz):
        for a in range(6): t = a / 5; V += [(sx * x0, -.030 * math.sin(math.pi * t) - .004 * (a in (0, 5)), z0 + h * (j + t)) for sx in (-1, 1)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(nz * 6 - 1)]; o = k.mesh('shutter', V, F, st); b = k.box('bar', (0, -.02, z0 + .03), (2 * x0, .07, .09), st, .012)
    for f, u in ((-2, 0.), (0, .10), (2, .62), (4, .985), (6, .985)):                 # it rolls up: the curtain grows short under its box, too fast to count slats
        o.scale = (1, 1, 1 - u); o.location = (0, -.10, z1 * u); b.location = (0, -.12, z0 + (z1 - z0) * u + .03); o.keyframe_insert('scale', frame=f); [q.keyframe_insert('location', frame=f) for q in (o, b)]
    straight(k); k.box('coil', (0, .02, 3.80), (2 * x0, .30, .42), st, .02)
    k.area((0, -11, 8), (0, -1, 2), 40, 3, 800., (.52, .72, .78), glossy=False)
    def cam(q): p = 1 - (1 - sm(q, -3.5, 12.)) ** 1.0; p = .95 * p + .05 * q / 16; d = 6.6 * math.exp(p * math.log(38. / 6.6)); return (.6 * (1 - p) - 2.2 * p, -d, 1.55 + 4.6 * p ** 1.5), (.0 - 2.2 * p * .6, 0., 2.05 + 2.1 * p), d
    k.cam.data.lens = 32.; k.cam.data.dof.aperture_fstop = 8.; k.sc.render.motion_blur_shutter = .6; track(k, cam, 16)
# ---------------------------------------------------------------- 6 steel doors
def vault(k, v):
    """two leaves of steel as thick as a wall. They slam open towards us, light stands behind them"""
    OW, OH, TH = 4.4, 4.7, .42
    s = N(k, 'plate'); g = s.noise(900., (.010, 1, 1), 4); big = s.noise(1.6, detail=7); s.I['Metallic'].default_value = 1.; s.l.new(s.mix(big, (.20, .205, .205), (.34, .345, .34)), s.I['Base Color']); s.l.new(s.ramp(s.math('ADD', s.math('MULTIPLY', g, .5), s.math('MULTIPLY', big, .5)), .35, .65, .22, .42), s.I['Roughness']); s.l.new(s.bump(g, .22, .0006, s.bump(s.noise(2.5, detail=2), .25, .006)), s.I['Normal']); plate = s.m
    dark = k.pbr('dark', (.05, .052, .052), .38, .9, bump=.3, scale=50, rvar=.1); bolt = k.pbr('bolt', (.55, .55, .54), .16, 1., rvar=.05, scale=30); wall = k.pbr('wall', (.035, .037, .036), .75, bump=.5, scale=6, cvar=.2, dist=.006, detail=8)
    for s_ in (-1, 1): k.box('wall', (s_ * (OW / 2 + 4), .6, 4), (8, 1.2, 8), wall, .02); k.box('frame', (s_ * (OW / 2 + .14), -.05, OH / 2), (.34, .34, OH + .3), dark, .02); [k.cyl('fb', .035, .05, bolt, (s_ * (OW / 2 + .15), -.235, z), (math.pi / 2, 0, 0), n=20, bev=.012) for z in np.arange(.3, OH, .42)]
    k.box('over', (0, .6, OH + 1.7), (OW, 1.2, 3.4), wall, .02); k.box('frame', (0, -.05, OH + .14), (OW + .62, .34, .34), dark, .02); k.box('sill', (0, .3, -.02), (OW, 1.4, .06), dark, .01); k.box('floor', (0, -8, -.55), (24, 18, 1.1), wet(k, size=.4, lo=.05, hi=.22))
    fog(k, 9., (.3, 2.), (5.5, 4.6), 1.6, .30, (-14, 14, -1, 10))
    s = N(k, 'g2'); e = s.n.new('ShaderNodeEmission'); e.inputs[0].default_value = (.92, .98, .87, 1); x, y, z = s.xyz(); q = s.math('SQRT', s.math('ADD', s.math('POWER', s.math('DIVIDE', s.math('SUBTRACT', x, .3), 5.5), 2.), (2. / 4.6) ** 2)); s.l.new(s.math('MULTIPLY', s.ramp(q, .10, 1.15, 1.6, .30), s.ramp(y, 1., 8., .42, 1.)), e.inputs[1]); s.l.new(e.outputs[0], s.o.inputs[0]); s.m.cycles.emission_sampling = 'NONE'; k.mesh('g2', [(-14, 1., .01), (14, 1., .01), (14, 9.05, .01), (-14, 9.05, .01)], [(0, 1, 2, 3)], s.m)
    k.area((.6, 7.4, 4.4), (0, -4, 0.), 3., 2., 5200., (.93, 1., .88), glossy=False); k.area((0, 2.6, 5.), (0, -.4, 1.5), 4, 1, 300., (.93, 1., .88), glossy=False)
    k.area((-3.4, -6., 4.6), (0, 0, 2.2), .5, 3.4, 190., (.72, .90, .92)); k.area((3.8, -5., 3.), (0, 0, 2.), .35, 4., 85., (.86, .92, .90)); k.area((0, -8., 5.6), (0, 0, 2.4), 5., .4, 120., (.80, .92, .90))
    for s_ in (-1, 1):
        h = k.link(k.D.objects.new('hinge', None)); h.location = (s_ * (OW / 2 - .02), -.05, 0); lw = OW / 2 - .03; c = -s_ * lw / 2; B = lambda n_, x, y, z, a, b, d_, m, bv=.01: k.box(n_, (x, y, z), (a, b, d_), m, bv, parent=h); y = TH / 2 - .02
        B('leaf', c, y, OH / 2, lw, TH, OH - .02, plate, .018); B('step', c, y + TH / 2 + .05, OH / 2, lw - .16, .12, OH - .20, plate, .014)
        for x in (c - lw * .46, c + lw * .46): B('rail', x, y - TH / 2 - .02, OH / 2, .14, .05, OH - .06, dark)
        for z in (.10, 1.25, 2.45, 3.60, OH - .10): B('bar', c, y - TH / 2 - .02, z, lw * .98, .05, .15, dark); [k.cyl('rv', .026, .035, bolt, (c + u * lw * .46, y - TH / 2 - .055, z), (math.pi / 2, 0, 0), n=18, bev=.010, parent=h) for u in np.linspace(-1, 1, 9)]
        for z in np.arange(.55, OH - .3, .62): k.cyl('lock', .062, .30, bolt, (-s_ * (lw - .02 + .06), y, z), (0, math.pi / 2, 0), n=32, bev=.012, parent=h); k.cyl('ring', .085, .04, dark, (-s_ * (lw + .012), y, z), (0, math.pi / 2, 0), n=32, bev=.006, parent=h)
        k.cyl('grip', .030, 1.5, bolt, (-s_ * (lw - .30), y - TH / 2 - .15, 1.85), n=24, bev=.01, parent=h); [k.cyl('gf', .022, .13, bolt, (-s_ * (lw - .30), y - TH / 2 - .085, z), (math.pi / 2, 0, 0), n=16, parent=h) for z in (1.25, 2.45)]
        for z in (.7, OH / 2, OH - .7): k.cyl('pin', .085, .55, bolt, (s_ * .06, -.16, z), n=32, bev=.015, parent=h)
        for f, a in ((-2, 0.), (0, 2.6), (2, 42.), (4, 88.), (6, 97.), (8, 97.)): h.rotation_euler[2] = s_ * math.radians(a); h.keyframe_insert('rotation_euler', frame=f)
    straight(k); k.sc.render.use_persistent_data = False      # with the scene kept between pictures the steel once mirrored the lamps of another moment
    def cam(f): p = .7 * (1 - math.exp(-f / 3.)) + .3 * f / 12; return (.25 - .15 * p, -9.4 + .9 * p, 1.35), (.1, 0., 1.9), 8.6 - .9 * p
    k.cam.data.dof.aperture_fstop = 8.; k.cam.data.lens = 34.; k.sc.render.motion_blur_shutter = .7; track(k, cam, 12)
def straight(k):
    """keys of things that slam: straight between, dead stop"""
    for o in k.D.objects:
        a = o.animation_data and o.animation_data.action
        if a and o.name.startswith(('hinge', 'shutter', 'bar')):
            for c in (getattr(a, 'fcurves', None) or [c for L in a.layers for st in L.strips for b in st.channelbags for c in b.fcurves]):
                for p in c.keyframe_points: p.interpolation = 'LINEAR'
def low(k, v):
    """the boardroom once more, a hand above the wood"""
    table(k, v); c = k.cam; c.animation_data_clear(); c.data.animation_data_clear()
    def cam(f): p = .8 * (1 - math.exp(-f / 2.8)) + .2 * f / 12; y = .9 + 3.1 * p; return (.55 - .40 * p, y, .93), (.10, 7.9, 1.28), 7.9 - y
    k.cam.data.lens = 30.; k.cam.data.shift_y = .02; k.cam.data.dof.aperture_fstop = 2.8; track(k, cam, 12)
# ----------------------------------------------------------------
def render(name, v, fr, scale=1., spp=32):
    k = kit(spp, scale); globals()[name](k, v); d = T + '/' + folder(name, v) + os.environ.get('TAG', ''); os.makedirs(d, exist_ok=True); print('built', flush=True)
    for f in fr:
        p = f'{d}/{f:05d}.exr'
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        k.sc.frame_set(f); k.sc.render.filepath = p + '.part'; k.sc.render.use_file_extension = False; t = time.time(); k.b.ops.render.render(write_still=True); os.replace(p + '.part', p); print(f'{name} {f} {time.time() - t:.0f} s', flush=True)
# ================================================================ finish (system python)
def load(p):
    import OpenEXR; D = {}
    for n, q in (z for t in OpenEXR.File(p, separate_channels=True).parts for z in t.channels.items()): D[n] = q.pixels.astype(np.float32)
    get = lambda tag, ch: np.stack([next(v for n, v in D.items() if tag in n and n.endswith('.' + c)) for c in ch], -1)
    return D, get
def save_exr(p, a):
    import OpenEXR; OpenEXR.File({'compression': OpenEXR.DWAA_COMPRESSION, 'type': OpenEXR.scanlineimage}, {'RGBA' if a.shape[2] == 4 else 'RGB': np.ascontiguousarray(a, np.float16)}).write(p)
def tone(x):
    """linear -> linear: straight up to .5, then a long shoulder, the brightest go towards white as on film"""
    m = np.maximum(x.max(-1, keepdims=True), 1e-6); y = np.where(m > .5, .5 + .5 * (1 - np.exp(-(m - .5) / .9)), m); r = x * (y / m); w = np.clip((m - .9) / 7, 0, 1) ** .8 * .7; return r * (1 - w) + y * w
def enc(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def rays(a, m, D, f, c=(.51, .43), st=.015, wide_=.007, tint=(.92, 1., .90)):
    """the light in the air of the dark room: the bright opening drawn out from its middle, soft, and only so much that black stays black"""
    import cv2; h, w = a.shape[:2]; q = cv2.resize(np.minimum(a, 1.5), (w // 4, h // 4), interpolation=cv2.INTER_AREA); c = (w / 4 * c[0], h / 4 * c[1]); acc = q * 0; n = 28
    for i in range(n): z = 1 + 1.1 * (i / n) ** 1.2; acc += (1 - i / n) * cv2.warpAffine(q, np.float32([[z, 0, c[0] * (1 - z)], [0, z, c[1] * (1 - z)]]), (w // 4, h // 4), flags=cv2.INTER_LINEAR)
    acc = cv2.GaussianBlur(acc / (n / 2), (0, 0), 5 * w / 1920); wide = cv2.GaussianBlur(q, (0, 0), 60 * w / 1920); g = cv2.resize(st * acc + wide_ * wide, (w, h), interpolation=cv2.INTER_CUBIC); return a + g * np.float32(tint)
part_ = lambda **q: lambda a, m, D, f: rays(a, m, D, f, **q)
EXTRA = dict(door=rays, zero=part_(c=(.5, .50), st=.050, wide_=.012), own=part_(c=(.5, .52), st=.012, wide_=.016, tint=(1., .94, .82)), shops=part_(c=(.5, .5), st=.006, wide_=.014, tint=(1., .92, .80)), hundred=part_(c=(.5, .55), st=.040, wide_=.012), vault=part_(c=(.5, .5), st=.035, wide_=.010))
def finish(name, v, fr):
    import cv2; d = T + '/' + folder(name, v) + os.environ.get('TAG', ''); o = OUT + '/' + folder(name, v) + os.environ.get('TAG', ''); [os.makedirs(o + q, exist_ok=True) for q in ('', '/exr', '/mask')]
    for f in fr:
        D, get = load(f'{d}/{f:05d}.exr'); a = np.maximum(get('Combined', 'RGB'), 0); m = get('mask', 'RGB'); a = EXTRA.get(name, lambda a, *q: a)(a, m, D, f); save_exr(f'{o}/exr/{f:05d}.exr', a); r = np.random.default_rng(f)
        q = enc(tone(a)) * 255; cv2.imwrite(f'{o}/{f:05d}.png', np.clip(q + r.random(q.shape[:2])[..., None], 0, 255).astype(np.uint8)[..., ::-1]); cv2.imwrite(f'{o}/mask/{f:05d}.png', (np.clip(m, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'prep': prep()
    elif a[0] == 'people': people()
    elif a[0] == 'render': render(*split(a[1]), frames(a[2] if len(a) > 2 else SPAN[split(a[1])[0]]), *(float(q) for q in a[3:5]))
    elif a[0] == 'finish': finish(*split(a[1]), frames(a[2] if len(a) > 2 else SPAN[split(a[1])[0]]))
