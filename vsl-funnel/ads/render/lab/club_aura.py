"""The great room behind the walnut panels: more planes of true depth for club_room.py / study.py. How-to: club_aura.md
    $BPY    club_aura.py blend LAYER [SCALE SPP]      -> $AURA/LAYER.exr      LAYER = see LAYERS
    python3 club_aura.py paint                        the city in five distances -> $AURA
    R = room(st, cam, n, tower)                       everything behind him, linear, in place of study.room
    P = front(P, st, cam, n, move)                     what passes between him and the lens
Metres, camera of club_room.py: (0, 0, 1.05) along +y, 2787 layout pixels a metre at one metre."""
import sys, os, math, time
import numpy as np
LF = os.environ['LF']; HERE = os.path.dirname(os.path.abspath(__file__)); AURA = os.environ.get('AURA', LF + '/tmp/aura'); PXM = 1742 * 1.6; HE = 1.6
sys.path.insert(0, HERE)
FW, FH = 1890, 2160                                         # a layer in layout pixels, x -405 .. 1485, y -120 .. 2040
YE, YG = 8.5, 7.75                                          # end wall of the library, front of its gallery
GZ = 2.95                                                   # under side of the gallery
def X_(px, d): return (px - 540) / PXM * d
def Z_(py, d): return 1.05 + (960 - py) / PXM * d
WARM, COOL = (1., .60, .29), (.42, .62, 1.)
# ---------------------------------------------------------------- Blender: the library, two storeys high
def library(k, C, strip):
    r = np.random.default_rng(31); V = C.wood(k, 'v', 1.), k.pbr('backw', (.0045, .0032, .0024), .85); H_ = C.wood(k, 'h', up=False); steel = k.pbr('steel', (.030, .031, .033), .38, 1., rvar=.08, scale=300); plast = k.pbr('plaster', (.05, .045, .040), .9)
    cl = [(.013, .0135, .016), (.022, .022, .024), (.024, .0095, .009), (.030, .012, .010), (.010, .014, .025), (.013, .018, .030), (.026, .020, .016), (.017, .0145, .0135), (.011, .019, .016), (.030, .026, .022)]
    cloth = [k.pbr(f'c{i}{q}', tuple(v * q_ for v in c), .80, cvar=.35, scale=38, bump=.4, dist=.0006) for i, c in enumerate(cl) for q, q_ in enumerate((.62, 1.))]; label = k.pbr('label', (.040, .031, .024), .7); O = []
    def row(x0, x1, y, z, top, dens=.95):
        """no two alike: thin and thick, tall and short, a set now and then, holes, some that lean into them, some that lie"""
        x = x0
        while x < x1 - .014:
            u = r.random()
            if u < .055: x += r.uniform(.03, .12); continue
            if u < .085 and x < x1 - .24:
                zz = z
                for _ in range(r.integers(2, 5)): h, w = r.uniform(.020, .046), r.uniform(.17, .23); O.append(k.box('f', (x + w / 2 + r.uniform(0, .012), y + .09, zz + h / 2), (w, .18, h - .001), cloth[r.integers(20)], .004, 2, rot=(0, 0, r.normal(0, .03)))); zz += h
                x += .245; continue
            run = int(r.integers(2, 7)) if r.random() < .30 else 1; m = cloth[r.integers(20)]; w0, h0 = float(np.clip(r.lognormal(-3.45, .38), .014, .066)), r.uniform(.56, .965) * top; lb = r.random() < .30; zl = r.uniform(.60, .82); le = r.uniform(.07, .19) * (1 if r.random() < .3 else -1) if run == 1 and u > .90 and w0 < .04 else 0.
            for _ in range(run):
                w = w0 * r.uniform(.86, 1.16) if run > 1 else w0; h = min(top * .975, h0 + (r.normal(0, .0025) if run > 1 else 0)); e = abs(h * math.sin(le))
                if x + w + e > x1 - .003: x = 9; break
                O.append(k.box('b', (x + (w + e) / 2, y + .09 + r.normal(0, .0075), z + h / 2 * math.cos(le) + w / 2 * abs(math.sin(le))), (w - r.uniform(.0008, .003), .18, h), m, .005, 2, rot=(0, le, 0)))
                if lb and not le: O.append(k.box('l', (x + w / 2, y - .0002, z + h * zl), (w * .84, .016, h * .09), label))
                x += w + e
    pil = [(-1.62, -1.50), (-.62, -.50), (.055, .165)]       # uprights: the last one is the jamb of the window
    lo = [.10 + .355 * i for i in range(9)]; hi = [GZ + .13 + .02 + .355 * i for i in range(4)]
    for s, (Zs, yb) in enumerate(((lo, YE), (hi, YE))):
        for a, b in ((-1.50, -.62), (-.50, .055)):
            k.box('back', ((a + b) / 2, yb + .33, (Zs[0] + Zs[-1]) / 2), (b - a, .02, Zs[-1] - Zs[0] + .8), V[1])
            for i, z in enumerate(Zs):
                if s == 0 and i == 8: continue
                k.box('board', ((a + b) / 2, yb + .165, z), (b - a, .32, .024), H_, .002); k.box('lip', ((a + b) / 2, yb + .004, z - .020), (b - a, .014, .042), H_, .002)
                if strip and i:                             # a thin graze from above: the lamp sits a finger before the backs of the books, uneven along the board
                    g = (.42 if s == 0 else .26) * r.uniform(.62, 1.2) * (1. if s or z > 1.2 else .6); ns = max(2, round((b - a) / .22))
                    for q in range(ns): xa = a + (b - a) * (q + .5) / ns; k.area((xa, yb + .021, z - .018), (xa, yb + .027, z - .5), (b - a) / ns * .97, .005, g / ns * r.uniform(.45, 1.35), (1., .66, .38))
                row(a + .006, b - .004, yb + .035, z + .012, .355 - .024 - .035)
    for a, b in pil:                                        # fluted uprights that run out of the picture
        k.box('pil', ((a + b) / 2, YE + .13, 2.6), (b - a, .36, 5.4), V[0], .004); w = b - a
        for i in range(3): k.box('fl', (a + w * (i + 1) / 4, YE - .052, 2.6), (.012, .012, 5.4), V[0], .004)
        k.box('cap', ((a + b) / 2, YE + .10, GZ - .10), (w + .05, .42, .07), V[0], .012); k.box('foot', ((a + b) / 2, YE + .10, .09), (w + .05, .42, .18), V[0], .01)
    # the gallery: along the end wall, and back towards us on the left
    ex = -.85
    k.box('slab', ((-1.9 + .165) / 2, (YG + YE) / 2 + .02, GZ + .065), (2.065, YE - YG + .04, .13), H_, .003); k.box('slabl', (ex - .5, (YG + 2.7) / 2, GZ + .065), (1.0, YG - 2.7 + .06, .13), V[1], .003)
    for q, (dz, dy, h) in enumerate(((.015, -.030, .030), (.070, -.018, .060), (.122, -.034, .024))):      # its moulded edge
        k.box('m', ((ex + .165) / 2, YG + dy / 2, GZ + dz), (.165 - ex + .06, .04 - dy, h), H_, .008); k.box('ml', (ex - dy / 2, (YG + 2.7) / 2, GZ + dz), (.04 - dy, YG - 2.7, h), H_, .008)
    for i in range(16):                                     # beams under it
        yb = YG - .15 - i * .34; k.box('beam', (ex - .5, yb, GZ - .03), (1.0, .07, .06), V[0], .006)
    for x in np.arange(ex, .165, .105): O.append(k.cyl('bal', .0075, .95, steel, (x, YG + .02, GZ + .13 + .475), n=12))
    for y in np.arange(YG, 3., -.105): O.append(k.cyl('bal', .0075, .95, steel, (ex, y, GZ + .13 + .475), n=12))
    for z in (.10, .86): k.box('r', ((ex + .165) / 2, YG + .02, GZ + .13 + z), (.165 - ex, .012, .024), steel, .003); k.box('rl', (ex, (YG + 3) / 2, GZ + .13 + z), (.012, YG - 3, .024), steel, .003)
    k.box('ceil', (0, 6., 5.6), (6, 7, .1), plast); k.box('floor', (0, 5.8, -.01), (7, 7, .02), V[0])
    k.box('sidel', (-1.9, 5.6, 2.8), (.05, 6, 5.6), V[1]); k.box('sider', (2.85, 5.6, 2.8), (.05, 6, 5.6), V[1])
    k.join(O, 'many')
def window(k, C):
    """steel sashes from floor to ceiling, a heavy curtain at their right end"""
    st = k.pbr('sash', (.012, .012, .013), .42, .6, rvar=.08, scale=200); y = YE + .22
    for x in (X_(665, YE), X_(1084, YE), X_(1429, YE)): k.box('bar', (x, y, 2.8), (.034, .075, 5.6), st, .005); k.box('bead', (x, y - .045, 2.8), (.018, .02, 5.6), st, .004)
    k.box('jamb', (.180, y, 2.8), (.03, .10, 5.6), st, .004); k.box('sill', (1.4, y, .42), (2.6, .14, .84), st, .006)
    v = k.pbr('velvet', (.018, .040, .034), .95, bump=.2, scale=900, dist=.0004); [q.inputs[i].__setattr__('default_value', x) for q in v.node_tree.nodes if q.type == 'BSDF_PRINCIPLED' for i, x in (('Sheen Weight', .8), ('Sheen Roughness', .35))]; n = 420; X = np.linspace(1.68, 2.8, n); r = np.random.default_rng(4); ph = np.cumsum(r.uniform(.6, 1.4, n)) * 2 * np.pi / n * 9; P, F = [], []; zz = np.linspace(.02, 5.4, 14)
    for j, z in enumerate(zz): P += [(x + .012 * math.sin(p * .5 + z * .4), YE - .02 + .055 * math.sin(p + .10 * math.sin(z * 1.3)) + .016 * math.sin(2.3 * p + 1), z) for x, p in zip(X, ph)]
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(zz) - 1) for i in range(n - 1)]; k.mesh('curtain', P, F, v, smooth=True)
def night(k, C):
    """the cold light of the city, through the window"""
    k.area((1.45, YE + .75, 2.6), (.2, 6., 2.0), 2.4, 4.6, 60., COOL); k.area((1.0, 3.2, 4.6), (-.2, 8.5, 2.0), 2.5, 1.0, 7., (.60, .72, 1.)); k.area((-1.2, 5.6, 1.9), (1.8, 8.4, 2.0), .5, 1.6, 14., (.75, .84, 1.))
CH = 1.86                                                   # his chair stands so far away; its layer is drawn for a face at y FY0
FY0 = 600.
def cushion(k, name, c, W, zb, zt, T, m, nail=None, a=.118, b=.105, amp=.020, crest=.030, Rc=.12, back=None, rot=0.):
    """the back of a leather chair: rolled edge, deep buttoned front (towards -y), a row of small steel nails; c = place of its middle"""
    nx, nz = 460, 330; X, Z = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, nz)); X = np.sign(X) * (1 - (1 - np.abs(X)) ** 1.35) * W; Z = zb + (zt - zb) * (1 - (1 - Z) ** 1.35)
    qx, qz = np.maximum(np.abs(X) - (W - Rc), 0), np.maximum(Z - (zt - Rc), 0); q = np.hypot(qx, qz); s = np.where((q > Rc) & (qz > 0) & (qx > 0), Rc / np.maximum(q, 1e-9), 1.); X = np.where(s < 1, np.sign(X) * (W - Rc + qx * s), X); Z = np.where(s < 1, zt - Rc + qz * s, Z); d = np.where((qx > 0) & (qz > 0), Rc - q * s, np.minimum(W - np.abs(X), zt - Z)); d = np.maximum(d, 0)
    roll = np.sqrt(np.clip(1 - (1 - np.clip(d / .055, 0, 1)) ** 2, 0, 1)); u, v = X / a + (zt - .115 - Z) / b, X / a - (zt - .115 - Z) / b; u, v = u / 2, v / 2; e = np.clip((d - .035) / .035, 0, 1); e = e * e * (3 - 2 * e); pil = (np.abs(np.sin(np.pi * u)) * np.abs(np.sin(np.pi * v)) + 1e-9) ** .36; du, dv = u - np.round(u), v - np.round(v); pin = np.exp(-(du ** 2 + dv ** 2) / .010) * .010; groove = np.exp(-((d - .030) / .006) ** 2) * .007
    fold = np.zeros_like(X)                                 # creases where a back has leaned for years: soft, crooked, running out
    if nail:
        for x0, z0, x1, z1, bow, dp in ((-.235, -.100, -.120, -.052, .010, .0042), (-.250, -.150, -.165, -.105, -.008, .0034), (.110, -.050, .232, -.098, .012, .0046), (.150, -.108, .246, -.158, -.009, .0032), (.205, -.060, .250, -.105, .004, .0026)):
            ux, uz = x1 - x0, z1 - z0; L = math.hypot(ux, uz); t = ((X - x0) * ux + (Z - zt - z0) * uz) / L ** 2; v_ = ((X - x0) * -uz + (Z - zt - z0) * ux) / L - bow * np.sin(np.clip(t, 0, 1) * np.pi) - .0016 * np.sin(t * 17 + 3 * x0); en = np.clip(t / .3, 0, 1) * np.clip((1 - t) / .3, 0, 1); fold += en * dp * .6 * (np.exp(-(v_ / .0030) ** 2) - .45 * np.exp(-((v_ - .0085) / .0060) ** 2))
    zz = Z + crest * (1 - (X / W) ** 2); cr, sr = math.cos(rot), math.sin(rot)
    def put(y): return [(c[0] + x * cr - w * sr, c[1] + x * sr + w * cr, z) for x, w, z in zip(X.ravel(), y.ravel(), zz.ravel())]
    f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]; front_ = k.mesh(name, put(-T * roll - e * (amp * pil - pin) + groove + fold + .10 * (X / W) ** 2 * -.35), f, m, smooth=True)
    if nail:                                                # wear: the rolled edge is rubbed paler and duller, in patches
        n_ = np.random.default_rng(9).standard_normal((10, 26)); sm_ = lambda m, n: (lambda t: (t.astype(int), (t % 1) ** 2 * (3 - 2 * (t % 1))))(np.linspace(0, m - 1.001, n)); (i0, f0), (i1, f1) = sm_(10, nz), sm_(26, nx); n_ = n_[i0] * (1 - f0[:, None]) + n_[i0 + 1] * f0[:, None]; n_ = n_[:, i1] * (1 - f1) + n_[:, i1 + 1] * f1; we = np.exp(-(d / .012) ** 2) * np.clip(.35 + .55 * n_, 0, 1) + .35 * np.exp(-((d - .038) / .006) ** 2) * np.clip(.2 + .5 * n_, 0, 1); col = np.float32((.030, .0098, .0086)) * (1 - we[..., None]) + np.float32((.105, .058, .044)) * we[..., None]; at = front_.data.color_attributes.new('wear', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([col, np.ones(col.shape[:2] + (1,))], -1).astype(np.float32).ravel())
    k.mesh(name + 'b', put(T * .7 * roll + .10 * (X / W) ** 2 * -.35), [q[::-1] for q in f], back or m, smooth=True)
    if nail:
        per = [(-W + .030, z) for z in np.arange(zb, zt - Rc, .0155)] + [(-W + Rc - (Rc - .030) * math.cos(t), zt - Rc + (Rc - .030) * math.sin(t)) for t in np.arange(0, math.pi / 2, .0155 / (Rc - .030))]; per += [(x, zt - .030) for x in np.arange(-W + Rc, W - Rc, .0155)]; per += [(-x, z) for x, z in per if x < -W + Rc]; q_ = np.random.default_rng(6); o = []
        for x, z in per:
            g = q_.uniform(.88, 1.10); x, z = x + q_.normal(0, .0011), z + q_.normal(0, .0011)
            if q_.random() < .02: continue
            o.append(k.lathe('nail', [(.0052 * g * math.cos(t), .0036 * q_.uniform(.85, 1.1) * math.sin(t)) for t in np.linspace(0, math.pi / 2, 6)], nail[q_.integers(len(nail))], (c[0] + x * cr + (T + .004) * sr, c[1] + x * sr - (T - .002) * cr - .035 * (x / W) ** 2, z + crest * (1 - (x / W) ** 2)), (math.pi / 2 + q_.normal(0, .10), q_.normal(0, .10), 0), n=14))
        k.join(o, 'nails')
def leather(k, name='hide', c=(.030, .0098, .0086), attr=None): return k.pbr(name, c, .40, attr=attr, bump=.5, scale=1100, cvar=.22, rvar=.09, dist=.0005, detail=6.)
def throne(k):
    zt = Z_(702, CH); cushion(k, 'back', (0, CH, 0), .292, zt - .62, zt, .045, leather(k, 'worn', attr='wear'), [k.pbr(f'nail{i}', (v, v, v * 1.05), q, 1.) for i, (v, q) in enumerate(((.045, .38), (.028, .50), (.060, .30), (.036, .44), (.018, .58)))], back=leather(k))
def fore_chair(k):
    """the shoulder of the visitor's chair, close to the lens: seen from behind, it leaves when the camera travels"""
    d = .72; cushion(k, 'fc', (X_(950, d) + .33, d, 0), .33, Z_(1500, d) - .5, Z_(1500, d), .040, leather(k), None, rot=math.pi, amp=.0, crest=.012, Rc=.10)
def blend(layer, scale=1., spp=96):
    import club_room as C, figures3d as F; os.makedirs(AURA, exist_ok=True); k = F.Kit(int(spp), 1.); r = k.sc.render; y = k.sc.cycles; r.resolution_x, r.resolution_y = FW, FH; r.resolution_percentage = int(round(100 * float(scale))); r.threads = int(os.environ.get('THR', 2)); r.use_motion_blur = False; r.film_transparent = True; k.world.inputs[1].default_value = 0.; y.max_bounces, y.diffuse_bounces, y.glossy_bounces = 6, 4, 3; y.denoising_quality = 'HIGH'; y.denoising_prefilter = 'ACCURATE'; y.adaptive_threshold = .012; y.sample_clamp_indirect = 4
    k.cam.data.sensor_width = 50 * FW / PXM; k.look(0, (0, 0, 1.05), (0, 1, 1.05), (0, 1.6, 1.05), 2.1, keys=False)
    if layer[:4] == 'hall':
        k.cam.data.dof.use_dof = False; y.use_light_tree = True; t = time.time(); library(k, C, layer == 'hall_strip'); window(k, C); print('built', round(time.time() - t), flush=True)
        if layer == 'hall_soft': night(k, C)
        if layer == 'hall_lamp': C.lampset(k, False)
        if layer == 'hall_depth': depth(k)
    if layer[:5] == 'chair': throne(k)
    if layer[:6] == 'fchair': fore_chair(k)
    if layer in ('chair_lamp', 'fchair_lamp'): l = k.D.lights.new('bl', 'POINT'); l.energy = 3.; l.color = WARM; l.shadow_soft_size = .045; q = k.link(k.D.objects.new('bl', l)); q.location = (-.40, 2.26, 1.36); q.visible_camera = False
    if layer == 'chair_key': k.area((-1.25, .15, 2.0), (0, 1.8, 1.05), .7, .7, 14., (1., .86, .72))
    if layer == 'chair_soft': k.area((1.6, 4.2, 2.2), (.1, 1.86, 1.1), 1.0, 2.2, 40., COOL)
    if layer == 'fchair_lamp': k.area((1.4, 3.2, 2.2), (.2, .7, .8), .8, 1.6, 6., COOL); k.area((-.9, -.3, 1.9), (.25, .7, .8), .5, .5, 1.2, (1., .86, .72))
    if layer in ('lamp_on', 'lamp_soft'): C.OUT = AURA; C.lampset(k, True, layer == 'lamp_on'); (k.area((1.6, 1.2, 2.2), (-.36, 2.3, 1.3), 1.2, 1.2, 8., COOL), k.area((-1.3, 1.5, 1.7), (-.36, 2.3, 1.3), .3, 1.0, 1.2, (.8, .9, 1.))) if layer == 'lamp_soft' else setattr(k.box('wall', (0, 2.9, 1.2), (4, .02, 3), k.pbr('w', (.02, .014, .010), .4), 0), 'visible_camera', False)
    r.filepath = f'{AURA}/{layer}.exr'; t = time.time(); k.b.ops.render.render(write_still=True); print(f'## {layer} {time.time() - t:.0f} s', flush=True)
def depth(k):
    """distance along the view instead of light"""
    m, n, l, o = k.nodes('z'); e = n.new('ShaderNodeEmission'); c = n.new('ShaderNodeCameraData'); l.new(c.outputs['View Z Depth'], e.inputs[1]); l.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; k.sc.view_layers[0].material_override = m; y = k.sc.cycles; y.samples = 4; y.use_denoising = False; y.max_bounces = 0
# ---------------------------------------------------------------- painted: the city, seen from high up
MAST = (905., 462.)                                         # the red light, layout pixels
def paint(seed=41):
    """sky, then five distances of town, between each a veil of haze that is thicker towards the ground; the near towers lose themselves in it. -> city2.npy (town and its small lights), rooms2.npy (the lit rooms of the near towers), both thrown out of focus"""
    import cv2, club_room as C; r = np.random.default_rng(seed); B = lambda c, g=1.: C.lin3(c)[::-1] * g; fn = C.fnoise; w, h, ox, oy, hz = FW, FH, 405, 120, 960 + 120; y = np.arange(h, dtype=np.float32)[:, None]; u = np.clip(y / hz, 0, 1)[..., None]
    I = (B('#070D18') * (1 - u) ** 1.2 + B('#1A2B42') * u ** 1.9) * np.ones((h, w, 1), np.float32); cl = fn(r, h, w, 95, 620, 4) + .5 * fn(r, h, w, 40, 200, 3); bank = np.clip((cl + .15) * .8, 0, 1.4) * np.exp(-((y - oy - 250) / 330) ** 2); I = I * (1 + .16 * np.clip(cl, -1, 1.5))[..., None] + bank[..., None] * B('#28344A', .30) + (bank * np.clip(u[..., 0] - .25, 0, 1))[..., None] * B('#6A4F44', .16)      # a cloud bank, lit from under by the town
    I += np.exp(-((y - hz + 40) / 230) ** 2)[..., None] * B('#54423E', .30) * (1 + .5 * fn(r, h, w, 300, 420, 2))[..., None]; veil = I[hz - 420:hz - 40].mean((0, 1)) * np.float32((.92, .76, .66)); dark = B('#04070D'); warm, cool = B('#E0AE80'), B('#B4C6DE'); pts = np.zeros_like(I); N = np.zeros_like(I)
    Ds = []                                                 # rooms as the lens draws them: round, soft, no two of one size
    def tower(x0, x1, top, f0, cell, lit, g, crown=0, near=False):
        """body with two faces, floors, a foot that drowns in the haze; lit = share of rooms with light, whole floors belong together"""
        x0, x1, t = int(x0), int(x1), int(top + oy); X0, X1 = max(0, x0), min(w, x1)
        if X1 - X0 < 3: return
        yy = np.arange(t, h, dtype=np.float32); f = np.clip(f0 + (1 - f0) * np.clip((yy - oy - 640) / 640, 0, 1) ** 1.3 * .9, 0, 1)[:, None, None]; xs = np.linspace(0, 1, x1 - x0)[X0 - x0:X1 - x0]; cn = r.uniform(.35, .7); side = np.where(xs < cn, 1.25 - .3 * xs / cn, .62)[None, :, None]; I[t:, X0:X1] = np.minimum((dark * side * 1.5) * (1 - f) + veil * f * (.94 + .10 * side), I[t:, X0:X1] * .93); Ds[:] = [q for q in Ds if not (X0 - 4 <= q[0] < X1 + 4 and q[1] >= t - 4)]; pts[t:, X0:X1] = 0; N[t:, X0:X1] = 0
        I[t:t + 2, X0:X1] *= 1.25
        for j in range(crown): a = int((x1 - x0) * (.16 + .13 * j)); q = t - int((j + 1) * r.uniform(9, 22)); I[q:t, max(0, x0 + a):max(0, min(w, x1 - a))] = dark * 1.5 * (1 - f0) + veil * f0
        ch, cw = cell; nx = max(2, int((x1 - x0 - 4) / cw)); cw = (x1 - x0 - 4) / nx
        if near: I[t:, X0:X1] *= (1 - .10 * (np.mod(yy, ch) < ch * .22))[:, None, None]
        for i in range(int((1080 + oy - t) / ch)):
            busy = r.random() ** 3 * 3.2 * lit; c = cool if r.random() < .24 else warm; ya = int(t + 8 + i * ch); fd = float(1 - f[min(len(f) - 1, ya - t), 0, 0]) ** 1.2
            for j in range(nx):
                if r.random() > busy: continue
                xa = x0 + 3 + j * cw; v = c * (g * fd * r.lognormal(0, .55)); p, q = max(0, int(xa)), min(w, int(xa + max(1, cw - 1 - (2 if near else 0))))
                if q > p and cw >= 8: Ds.append(((p + q) / 2, ya + ch * .3, float(r.uniform(7.4, 9.4)), v * .85, 0)); continue
                if q > p: (N if near else pts)[ya:ya + max(1, int(ch * .62)), p:q] = v
    for f0, lo, hi, wd, cell, lit, g in ((.90, 800, 905, 20, (5, 3), .10, .35), (.76, 740, 890, 30, (6, 4), .11, .60), (.58, 650, 880, 44, (8, 5), .10, .80)):       # three skylines
        x = 300.
        while x < w: ww = wd * r.uniform(.6, 1.7); tower(x, x + ww, r.uniform(lo, hi) - (90 if r.random() < .10 else 0), f0, cell, lit, g); x += ww * r.uniform(.8, 1.2)
    tower(ox + 880, ox + 930, 566, .50, (9, 6), .10, .8, 1); x, t = ox + int(MAST[0]), oy + int(MAST[1]); m = np.zeros((h, w), np.float32); cv2.line(m, (x, t), (x, oy + 566), 1., 3, cv2.LINE_AA); I[:] = I * (1 - .8 * m[..., None]) + (dark * .6 + veil * .4) * (.8 * m[..., None])
    tower(ox + 596, ox + 682, 512, .34, (21, 14), .10, .8, 1); tower(ox + 1150, ox + 1246, 470, .34, (21, 14), .10, .8, 1); tower(ox + 1440, w, 520, .34, (21, 14), .10, .8)
    for x0, x1, top, cr, n in ((716, 842, 330, 2, 15), (972, 1120, 396, 1, 13), (1270, 1408, 345, 2, 10)):      # the near ones: single rooms, two or three neighbours, then nothing for a while
        tower(ox + x0, ox + x1, top, .06, (27, 24), 0., 0., cr, True); nx = int((x1 - x0) / 25); cw = (x1 - x0) / nx; got = []
        while len(got) < n:
            i, j = int(26 * r.random() ** 1.35), int(r.integers(nx)); c = cool * .8 if r.random() < .25 else warm; L_ = r.lognormal(0, .5)
            for e in range(1 + (r.random() < .45) + (r.random() < .15)):
                if j + e >= nx or any(abs(i - a) + abs(j + e - b) < 2 and False for a, b in got): break
                ya, xa = int(oy + top + 12 + i * 27), int(ox + x0 + (j + e) * cw + 3); Ds.append((xa + cw / 2 - 3 + r.normal(0, 1.2), ya + 9 + r.normal(0, 1.2), float(r.uniform(9.0, 12.2)), c * min(1.3, .55 * L_ * r.uniform(.7, 1.25)), 1)); got.append((i, j + e))
    P = [disc(np.maximum(I, 0) + pts, 9.5), np.zeros_like(I)]; yy, xx = np.mgrid[-15:16, -15:16].astype(np.float32)
    for a, b, q, c, near in Ds:
        a0, b0 = int(a), int(b)
        if not (15 <= a0 < w - 16 and 15 <= b0 < h - 16): continue
        e = np.hypot(xx - (a - a0), yy - (b - b0)); P[near][b0 - 15:b0 + 16, a0 - 15:a0 + 16] += (np.clip((q - e) / 3.2 + .5, 0, 1) ** 1.2 * (.86 + .14 * (e / q) ** 2))[..., None] * c
    np.save(AURA + '/city2.npy', P[0].astype(np.float16)); np.save(AURA + '/rooms2.npy', P[1].astype(np.float16)); m = np.zeros((h, w), np.float32); cv2.circle(m, (x, t), 4, 1., -1, cv2.LINE_AA); np.save(AURA + '/mast.npy', disc(m, 9.)[t - 24:t + 25, x - 24:x + 25])
def npy(n):
    if n not in _M: _M[n] = np.load(f'{AURA}/{n}.npy').astype(np.float32)
    return _M[n]
# ---------------------------------------------------------------- the picture of one frame
_M = {}
def Y_():
    import study; return study
def exr(n, blur=0.):
    """layer -> BGRA premultiplied, thrown out of focus by a round disc of blur layout pixels"""
    q = (n, blur)
    if q not in _M:
        import OpenEXR, cv2; a = OpenEXR.File(f'{AURA}/{n}.exr').channels()['RGBA'].pixels.astype(np.float32)[..., [2, 1, 0, 3]]; a[..., :3] = np.maximum(a[..., :3], 0); f = a.shape[1] / FW; _M[q] = disc(a, blur * f)
    return _M[q]
def disc(P, r):
    import cv2
    if r < .6: return P
    n = int(np.ceil(r)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype(np.float32); return cv2.filter2D(P, -1, k / k.sum(), borderType=cv2.BORDER_REPLICATE)
def seat(d, cam):
    """a point d metres away: x' = 540 + (x - 540) k + sx, y' = 760 + (y - 760) k + sy (as in study.seat, d may be a picture)"""
    tz, tx = float(cam.get('tz', 0.)), float(cam.get('tx', 0.)); return d / np.maximum(.25, d - tz), tx * PXM * (1 / (HE - tz) - 1 / np.maximum(.25, d - tz)) + float(cam.get('dx', 0.)), float(cam.get('dy', 0.))
def far(a, zmap, cam, x0=-405., y0=-120.):
    """a picture with a depth for every pixel, seen from where the camera stands: each pixel looks up the point that has moved to it (four steps are enough, the walls run evenly)"""
    import cv2; Y = Y_(); Q = Y.Q; h, w = Y.OH // (2 * Q), Y.OW // (2 * Q); y, x = np.mgrid[0:h, 0:w].astype(np.float32) * 2 + .5; fz = zmap.shape[1] / FW; z = np.full((h, w), YE, np.float32)
    for _ in range(5): k, sx, sy = seat(z, cam); u = (x - 540 - sx) / k + 540; v = (y - 760 - sy) / k + 760; z = cv2.remap(zmap, ((u - x0) * fz).astype(np.float32), ((v - y0) * fz).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = a.shape[1] / FW; up = lambda m: cv2.resize(m.astype(np.float32), (Y.OW, Y.OH), interpolation=cv2.INTER_LINEAR); return cv2.remap(a, up((u - x0) * f - .5), up((v - y0) * f - .5), cv2.INTER_LINEAR if f * 1.05 > Q * .9 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def zmap():
    if 'z' not in _M: import OpenEXR, cv2; a = OpenEXR.File(f'{AURA}/hall_depth.exr').channels()['RGBA'].pixels.astype(np.float32); z = np.where(a[..., 3] > .5, a[..., 0] / np.maximum(a[..., 3], .5), YE + .2); _M['z'] = cv2.GaussianBlur(cv2.medianBlur(np.clip(z, 2.7, 9.5).astype(np.float32), 5), (0, 0), 2.)
    return _M['z']
GAIN = dict(shelf=.060, fc=4., air=1., ch_lamp=.8, ch_key=.35, ch_soft=.10, strip=1., soft=.42, lamp=1.5, blur=9.5)
def graze():
    """the light under the boards, evened out: what the bench renders is far too hot in the first two centimetres. Its fall down a row is measured (mean of all books of that height) and replaced by a thin graze that dies after a hand's breadth; what differs from book to book stays"""
    if 'graze' not in _M:
        a = exr('hall_strip').copy(); f = a.shape[1] / FW; h, w = a.shape[:2]; x0, x1 = int((405 + 50) * f), int((405 + 551) * f); s_ = PXM / YE; y = np.arange(h) / f - 120; row = np.full(h, -1.)
        for z in [.10 + .355 * i for i in range(1, 9)] + [GZ + .15 + .355 * i for i in range(1, 4)]: yb = 960 - s_ * (z - .012 - 1.05); m = (y >= yb) & (y < yb + s_ * .331); row[m] = (y - yb)[m]
        L_ = a[:, x0:x1, :3].max(-1).mean(1); u = np.arange(0, 110, 2.); ok = row >= 0; M = np.array([L_[ok & (np.abs(row - q) < 3)].mean() if (ok & (np.abs(row - q) < 3)).any() else L_[ok].mean() for q in u]); T = .20 + .80 * np.exp(-np.maximum(u - 6, 0) / 34.); k_ = int(M.argmax()); G1 = T / np.maximum(M, M.max() * .05); G1[:k_ + 1] = G1[k_]; g0 = .55 / M.max(); g = np.full((h, w), g0, np.float32); X = np.arange(w) / f - 405; inb = np.zeros(w, np.float32)
        for p, q in ((-1.50, -.62), (-.50, .055)): inb = np.maximum(inb, np.clip((X - (540 + s_ * p) - 3) / 5, 0, 1) * np.clip((540 + s_ * q - 3 - X) / 5, 0, 1))
        inb = np.where((X < 234)[None] & (y < 330)[:, None], 0., inb[None]); g[ok] = g0 * (1 - inb[ok]) + np.interp(row[ok], u, G1)[:, None] * inb[ok]; c = a[..., :3] * (g * GAIN['shelf'])[..., None]; l = c.mean(-1, keepdims=True); a[..., :3] = np.maximum(l + (c - l) * 1.15, 0); _M['graze'] = disc(a, GAIN['blur'] * f)
    return _M['graze']
def lampl(n):
    """the lamp of club_room.py, drawn finer for 4K; its own old layer as long as the new one is missing"""
    if not all(os.path.exists(f'{AURA}/{q}.exr') for q in ('lamp_on', 'lamp_soft')): return Y_().bench().layer(n)
    q = ('lampl', n)
    if q not in _M: import cv2; a = exr(n).copy(); a[..., 3] = cv2.GaussianBlur(cv2.medianBlur(a[..., 3], 5), (0, 0), 1.6); _M[q] = a
    return _M[q]
def soft(P, t):
    """deeper shadows between the books, no highlight in the far room much above t"""
    l = P.max(-1, keepdims=True); return P * (np.clip(l / .05, .02, 1.5) ** .25 / (1 + np.maximum(l - t * .4, 0) / t))
def lampfar():
    """what the lamp still gives to the far library, on the pixels of the other layers"""
    if 'lf' not in _M: import cv2; a, b = exr('hall_strip', GAIN['blur']), exr('hall_lamp', 0.)[..., :3]; _M['lf'] = cv2.resize(cv2.GaussianBlur(cv2.medianBlur(b, 5), (0, 0), 2.2), a.shape[1::-1], interpolation=cv2.INTER_CUBIC) * np.float32((1.5, 1.02, 1.))
    return _M['lf']
def slide(P, d, move):
    """what the shutter makes of a sideways way of the camera: move = (camera at n - .25, camera at n + .25)"""
    import cv2; Y = Y_()
    if move is None: return P
    n = int(abs(seat(d, move[1])[1] - seat(d, move[0])[1]) * Y.Q) | 1; return cv2.blur(P, (n, 1)) if n > 2 else P
def beacon(P, st, cam, n):
    """the red light on the far mast: breathes once in 4.3 seconds, never quite out"""
    import cv2; Y = Y_(); k, sx, sy = seat(95., cam); a = npy('mast'); v = (.5 - .5 * math.cos(2 * math.pi * (n - 38) / 103.)) ** 1.6; h = a.shape[0]; x, y = 540 + (MAST[0] - 540) * k + sx - h / 2 * k, 760 + (MAST[1] - 760) * k + sy - h / 2 * k; return P + cv2.warpAffine(a, Y.S.place_(k, x, y), (Y.OW, Y.OH), flags=cv2.INTER_LINEAR)[..., None] * (Y.S.bgr(1., .10, .07) * ((.10 + .90 * v) * 1.0 * st.get('city', 1.)))
def spots(P, L, d_blur=None):
    """round discs of light, added: L = list of (x, y, radius, colour) in layout pixels"""
    import cv2; Q = Y_().Q
    for x, y, r, c in L:
        n = int(math.ceil((r + 1.5) * Q)); cx, cy = x * Q, y * Q; x0, y0 = int(cx) - n, int(cy) - n; x1, y1 = x0 + 2 * n + 1, y0 + 2 * n + 1; a0, b0, a1, b1 = max(0, x0), max(0, y0), min(P.shape[1], x1), min(P.shape[0], y1)
        if a1 <= a0 or b1 <= b0: continue
        yy, xx = np.mgrid[b0:b1, a0:a1].astype(np.float32); P[b0:b1, a0:a1] += np.clip((r * Q + .5 - np.hypot(xx - cx + .5, yy - cy + .5)) / max(1., .35 * r * Q), 0, 1)[..., None] * np.float32(c)
    return P
def beam(x, y, d):
    """light in the air at (x, y) metres round the bulb, d metres nearer or farther: strong at the shade, wide under it, cut by its rim"""
    r = np.sqrt(x * x + y * y + d * d + .004); s_ = np.sqrt(x * x + d * d); low = np.clip((-y - .036 - .423 * (s_ - .085)) / (.030 + .10 * s_) + .5, 0, 1); high = np.clip((y - .03 - 1.25 * (s_ - .045)) / (.03 + .10 * s_) + .5, 0, 1); return (low + .4 * high) / (r + .10) ** 1.9
_D = np.random.default_rng(17).random((90, 9))
def air(P, st, cam, n):
    """the air round the lamp: a cone one feels more than sees, dust that sinks and turns in it"""
    import cv2; Y = Y_(); g = st.get('lamp', 0.) * GAIN['air'] * st.get('air', 0.)
    if g <= .002: return P
    k, sx, sy = seat(2.3, cam); y, x = np.mgrid[0:Y.H // 8, 0:Y.W // 8].astype(np.float32) * 8 + 3.5; m = PXM / 2.3; X = ((x - 540 - sx) / k + 540 - 540) / m + .363; Z = -(((y - 760 - sy) / k + 760) - 960) / m + 1.05 - 1.350; b = sum(beam(X, Z, q) for q in (-.25, -.1, 0., .12, .3)) / 5; b = cv2.GaussianBlur(b.astype(np.float32), (0, 0), 1.4); P = P + Y.up(b)[..., None] * (Y.S.bgr(1., .66, .40) * (.0023 * g)); L = []; t = n / 23.976
    for q in _D:
        X, Zz, d = -.80 + 1.05 * q[0] + .012 * math.sin(t * (.25 + .3 * q[4]) + 6.3 * q[5]) + .006 * t * (q[6] - .5), 1.0 + .85 * ((q[1] - t * (.003 + .009 * q[7])) % 1.), 1.75 + 1.1 * q[2]; k, sx, sy = seat(d, cam); r = max(.75, 33.2 * abs(1 / d - .625)) * (.8 + .4 * q[3]); i = float(beam(X + .363, Zz - 1.35, d - 2.3)) * (.35 + .65 * (.5 + .5 * math.sin(t * (.6 + .5 * q[8]) + 6.3 * q[3]))); L.append((540 + PXM * X / d * k + sx, 760 + (960 - PXM * (Zz - 1.05) / d - 760) * k + sy, r, Y.S.bgr(1., .74, .50) * (.030 * g * i * (.3 + q[3] ** 3 * 2.2) / (1 + .30 * r * r))))
    return spots(P, L)
def lay(a, d, cam, oy=0., move=None):
    """one flat layer at its depth, moved down by oy pixels"""
    import cv2; Y = Y_(); k, sx, sy = seat(d, cam); f = a.shape[1] / FW; return slide(cv2.warpAffine(a, Y.S.place_(k / f, 540 + (-405. - 540) * k + sx, 760 + (-120. - 760) * k + sy + oy), (Y.OW, Y.OH), flags=cv2.INTER_LINEAR if k / f * Y.Q <= 1.01 else cv2.INTER_CUBIC), d, move)
def over(P, v): return P * (1 - np.clip(v[..., 3:], 0, 1)) + np.maximum(v[..., :3], 0)
def chair_at(n):
    """the chair moved in the picture (right, down) in the shot of the forty windows: it must not hide one of them"""
    return (-96., 84.) if 395 <= n < 476 else (0., 0.)
def chair(P, st, cam, ex=.86, move=None, at=(0., 0.)):
    """the leather back of his chair. It belongs to him: it stands where his face is (cam['face']), only its own depth moves it against him. ex = his light"""
    if 'face' not in cam or not st.get('chair', 1.): return P
    bg = Y_().S.bgr; a, b, c = (exr(q) for q in ('chair_lamp', 'chair_key', 'chair_soft')); v = np.concatenate([a[..., :3] * bg(1., .92, 1.25) * (st.get('lamp', 0.) * GAIN['ch_lamp']) + b[..., :3] * (ex * GAIN['ch_key']) + c[..., :3] * ((st.get('soft', 1.) if st.get('X', 0.) > .2 else 0.) * st.get('city', 1.) ** .5 * GAIN['ch_soft']), np.maximum(a[..., 3:], b[..., 3:])], -1); c2 = {**cam, 'dx': cam.get('dx', 0.) + at[0]}; return over(P, lay(v, CH, c2, at[1] + cam['face'][1] - (760 + (FY0 - 760) * seat(CH, cam)[0]), move))
def room(st, cam, n=0, tower=None, move=None, ex=.86, parts=None):
    """everything behind him, linear, output size: the same arguments and the same state as study.room"""
    import cv2; Y = Y_(); B = Y.bench(); Q = Y.Q; X = st.get('X', .003); P = np.zeros((Y.OH, Y.OW, 3), np.float32); shown = st.get('show_lamp', 1.) > 0; G_ = B.GAIN; g = lambda k, d=1.: st.get(k, d); smo = B.smooth
    if X > .01:
        w_ = npy('city2') * G_['city'] + npy('rooms2') * (g('win') * G_['win']); l = w_ @ Y.LUM; P = B.sheet(w_ * (g('city') * np.where(l > .14, (.14 + .18 * (1 - np.exp(-np.maximum(l - .14, 0) / .20))) / np.maximum(l, 1e-4), 1.))[..., None], cam, B.D['city'])
        P = beacon(P, st, cam, n)
        if tower is not None: P = P * (1 - tower[1][..., None]) + tower[0]
        P = slide(P, 95., move); a, b = graze(), exr('hall_soft', GAIN['blur']); v = np.concatenate([soft(a[..., :3] * GAIN['strip'], .16) * Y.S.bgr(1.10, .77, .80) * g('strip') + b[..., :3] * (g('soft') * GAIN['soft']) + lampfar() * (g('lamp', 0.) * GAIN['lamp']), b[..., 3:]], -1); v = slide(far(v, zmap(), cam), YE, move); P = P * (1 - np.clip(v[..., 3:], 0, 1)) + np.maximum(v[..., :3], 0)
        if parts is not None: parts['hall'] = P.copy()
        k, ax, ay = B.at(cam, B.D['panel']); xx = ((np.arange(Y.OW, dtype=np.float32) + .5) / Q - .5 - ax - st.get('off', 0.)) / k; e2 = PXM / (B.D['panel'] + .04) * X; rr = np.abs(xx - 540); th = np.clip((rr - e2) * Q + .5, 0, 1)[None, :, None]; P = P * (1 - th) + Y.hx('#0C0705') * .5 * th
    if X < .56 + abs(cam.get('tx', 0.)): P = Y.panels(P, st, cam)
    if shown and (g('lamp', 0.) > 0 or X > .01):
        q = lambda c, a, d: B.sheet(np.concatenate([c, a], -1), cam, d); v = q(lampl('lamp_on')[..., :3] * Y.S.bgr(1., 1.02, 1.75) * (g('lamp', 0.) * G_['lamp']) + lampl('lamp_soft')[..., :3] * (G_['lamp_soft'] * g('soft')), lampl('lamp_soft')[..., 3:], B.D['lamp']); a = cv2.resize(np.maximum(v[..., :3], 0), (270, 480), interpolation=cv2.INTER_AREA) * Y.S.bgr(1., .74, .62); a = Y.up(cv2.GaussianBlur(a, (0, 0), 5) * .10 + cv2.GaussianBlur(a, (0, 0), 26) * .16); P = (P + .75 * a) * (1 - np.clip(v[..., 3:], 0, 1)) + np.maximum(v[..., :3], 0) + .25 * a
    return np.maximum(chair(air(P, st, cam, n), st, cam, ex, move, st.get('chair_at', chair_at(n))), 0)
def front(P, st, cam, n, move=None):
    """what passes between him and the lens, after study.stage and before the captions: the shoulder of the visitor's chair, only where the camera travels sideways (205-228); it leaves the picture by itself"""
    if not 205 <= n < 279: return P
    v = exr('fchair_lamp').copy(); v[..., :3] *= Y_().S.bgr(1., .92, 1.1) * (st.get('lamp', 0.) * GAIN['fc']); return over(P, lay(v, .72, cam, 0., move))
# ---------------------------------------------------------------- test picture: the film's own frame with this room in it
def test(n, words=True, now=False):
    sys.path.insert(0, HERE + '/../reels_motion'); os.environ['LOOSE'] = '1'; import r_pro5_impossible as R; Y = R.Y
    if '_room' not in _M: _M['_room'] = Y.room
    a_, b_ = R.shot(n)[1:3]; c0, c1 = R.camera(max(a_, n - .25)), R.camera(min(b_ - .01, n + .25)); keep = Y.room; Y.room = _M['_room'] if now else (lambda st, cam, tw=None: room(st, cam, n, tw, (c0, c1), R.expose(n)))
    ks = Y.stage
    if not now:
        def stage(R_, him, cam, te, x, foot, s, cs, st, face, exposure=1., contact=.42, wrap=.38, letters=None): return front(ks(R_, him, cam, te, x, foot, s, cs, st, face, exposure, contact, wrap, letters), st, cam, n, (c0, c1))
        Y.stage = stage
    try: return R.frame(n, words)
    finally: Y.room, Y.stage = keep, ks
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'blend': blend(a[1], *(float(v) for v in a[2:]))
    if a[0] == 'paint': paint()
    if a[0] == 'test': import cv2; cv2.imwrite(a[1], np.hstack([test(float(x)) for x in a[2:]]))
