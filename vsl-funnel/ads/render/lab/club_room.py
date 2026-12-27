"""The study at night behind him: two book-matched walnut panels that open on bookshelves, a lamp and a cold city. How-to: club_room.md
    python3 club_room.py paint                        veneer, desk top, city (numpy)            -> $LF/tmp/club
    $BPY    club_room.py blend LAYER [SCALE SPP]      LAYER = shelf_strip shelf_lamp shelf_soft lamp_on lamp_soft panel_lamp panel_gloss
    P = room(state, cam)                              linear BGR, S.W x S.H;  I = frame(...)    test picture with him and the desk
Metres, camera of studio_room.py: (0, 0, 1.05) looking along +y, 2787 layout pixels a metre at one metre. x = 540 + 2787 X / d, y = 960 - 2787 (Z - 1.05) / d"""
import sys, os, math
import numpy as np
LF = os.environ['LF']; OUT = os.environ.get('CLUB', LF + '/tmp/club'); PXM = 1742 * 1.6; HERE = os.path.dirname(os.path.abspath(__file__))
D = dict(city=95., shelf=3.0, post=2.95, panel=2.60, lamp=2.30); LAMP = (-.363, 2.30, 1.314)          # lower edge of the shade
VP = 2500                                                   # pixels a metre of the veneer
# ---------------------------------------------------------------- painted wood
def lin3(h): c = np.float32([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
def fnoise(r, h, w, cy, cx, oct=1, gain=.5):
    """smooth noise, one cell = cy x cx pixels, mean 0, about -1..1"""
    import cv2; o = np.zeros((h, w), np.float32); a = 1.; s = 0
    for _ in range(oct): q = r.standard_normal((int(h / cy) + 4, int(w / cx) + 4)).astype(np.float32); o += a * cv2.warpAffine(q, np.float32([[cx, 0, -1.5 * cx * r.random()], [0, cy, -1.5 * cy * r.random()]]), (w, h), flags=cv2.INTER_CUBIC); s += a * a; a *= gain; cy, cx = max(1, cy / 2), max(1, cx / 2)
    return o / math.sqrt(s) * .75
def leaf(seq, w=750, h=4500, seed=3, flip_heart=False):
    """one leaf of crown-cut walnut, .30 x 1.80 m. The log is sliced: leaf number seq lies seq x .6 mm deeper, so neighbours are alike and never the same. -> colour (linear BGR), relief, sheen (which way the fibres lean)"""
    import cv2; r = np.random.default_rng(seed); q = np.random.default_rng(seed * 100 + seq); z = np.arange(h, dtype=np.float32)[:, None] / VP; x = np.arange(w, dtype=np.float32)[None] / VP
    n1 = np.interp(np.arange(h) / VP * 1.7, np.arange(8), r.standard_normal(8)); n1 = cv2.GaussianBlur(n1.astype(np.float32)[:, None], (1, 0) if 0 else (0, 0), 160); n2 = cv2.GaussianBlur(np.interp(np.arange(h) / VP * 2.3, np.arange(9), r.standard_normal(9)).astype(np.float32)[:, None], (0, 0), 120)
    dx = x - .300 + .005 * n1; dep = .012 + .105 * (1.72 - z) + .0040 * n2 + .0006 * seq; wob = fnoise(r, h, w, 1100, 190, 3) * .0017 + fnoise(q, h, w, 420, 60, 2) * .0007
    R = np.sqrt((dx * 1.0) ** 2 + (dep * 1.25) ** 2) + wob; rr = R + .0016 * np.sin(R * 330.) + .0011 * np.sin(R * 811. + 1.3); k = rr / .0046; i = np.floor(k).astype(np.int32); t = (k - i).astype(np.float32); amp = np.random.default_rng(seed + 9).uniform(.25, 1., 400).astype(np.float32); A = amp[np.clip(i, 0, 399)]; A2 = amp[np.clip(i + 1, 0, 399)]; A = A * (1 - t) + A2 * t
    late = np.clip(t, 0, 1) ** 2.6 * np.clip((1 - t) / .07, 0, 1); late = late * A                                                    # each year ends in a dark thin line, then starts light again
    broad = np.sin(R * 172. + .8 + .8 * np.sin(R * 47.)) * .6 + np.sin(R * 71. + 2.) * .5 + .4 * fnoise(r, h, w, 1500, 90, 2)                                    # dark and light zones of the heartwood follow the years
    fib = fnoise(q, h, w, 260, 1.6) * .55 + fnoise(q, h, w, 700, 5, 2) * .45; fine = fnoise(q, h, w, 24, 1.) 
    pore = np.zeros((h, w), np.float32); m = int(w * h / 210); px, py, pl, pd = q.integers(0, w, m), q.integers(0, h, m), q.gamma(2.2, 9., m) + 5, q.uniform(.12, 1., m) ** 2; tt = t[py, px]; keep = q.random(m) < (.22 + .78 * (1 - tt) ** 1.5); g = np.zeros((h, w), np.uint8)
    for a, b, l, d in zip(px[keep], py[keep], pl[keep], pd[keep]): cv2.line(g, (int(a * 8), int(b * 8)), (int((a + q.normal(0, .9)) * 8), int((b + l) * 8)), int(255 * d), 1, cv2.LINE_AA, 3)
    pore = cv2.GaussianBlur(g, (0, 0), .42, sigmaY=1.4).astype(np.float32) / 255 * 1.35
    curl = (np.sin(z * 2 * np.pi / .034 + 3.4 * fnoise(r, h, w, 200, 190, 2) + 9. * x) * .5 + .8 * fnoise(r, h, w, 46, 300, 2)) * np.clip(.15 + .9 * fnoise(r, h, w, 900, 260), 0, 1)       # faint curl across the grain: only seen in the gloss
    sheen = .42 * curl + .45 * fnoise(r, h, w, 1100, 70, 2) + .10 * fib
    smoke = np.clip(np.sin(R * 118. + 1.1 + .7 * fnoise(r, h, w, 1900, 200)) * .5 + .5, 0, 1) ** 9 * (.35 + .65 * t) * np.clip(.55 + .6 * fnoise(r, h, w, 1500, 240), 0, 1)      # the smoky dark streaks of old walnut
    v = 1 + .13 * broad - .58 * late - .46 * smoke + .11 * fib + .05 * fine; v *= 1 - .50 * np.clip(pore, 0, 1); c = lin3('#4A3020')[::-1]; warm = np.clip(.5 + .28 * broad + .15 * fnoise(r, h, w, 1700, 260), 0, 1)[..., None]
    col = c * np.clip(v, .12, 1.7)[..., None] * (np.float32((1.16, 1.0, .92)) * (1 - warm) + np.float32((.90, 1.0, 1.07)) * warm); col *= (1 - late[..., None] * np.float32((.06, .10, .02)))
    rel = -.8 * np.clip(pore, 0, 1) - .10 * late + .05 * fib; return col.astype(np.float32), rel.astype(np.float32), np.clip(sheen, -1.5, 1.5).astype(np.float32)
def panels():
    """left and right panel, .90 x 1.80 m each, the joint of the room is a joint of the book: leaf n and its mirror image"""
    for side in (0, 1):
        C, B, Sh = [], [], []
        for j in range(3):                                  # j = 0 lies at the middle joint
            c, b, s = leaf(2 * j + side); m = (j % 2 == 0)      # heart at the middle joint, then heart away, then heart again
            if not m: c, b, s = c[:, ::-1], b[:, ::-1], -s[:, ::-1]
            c = c * (.95 if j == 1 else 1.); C.append(c); B.append(b); Sh.append(s)
        c, b, s = (np.concatenate(v[::-1], 1) for v in (C, B, Sh))
        if side: c, b, s = c[:, ::-1] * .96, b[:, ::-1], -s[:, ::-1]; c, b, s = (np.roll(v, 7, 0) for v in (c, b, s))
        np.save(f'{OUT}/veneer{side}_col.npy', c.astype(np.float16)); np.save(f'{OUT}/veneer{side}_rel.npy', np.stack([b, s], -1).astype(np.float16))
def disc(P, r):
    import cv2; n = int(np.ceil(r)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype(np.float32); return cv2.filter2D(P, -1, k / k.sum(), borderType=cv2.BORDER_REPLICATE)
def city(seed=23):
    """a cold city far away, seen from high up: sky, haze, skylines one behind the other, the town's points of light under the horizon, a few near towers; each lit window a room. Layout pixels of the layer, thrown out of focus by the round disc of the lens. -> city.npy (without the lit windows of the near towers), windows.npy (those alone)"""
    import cv2; sys.path.insert(0, HERE); import studio_tower as TW; r = np.random.default_rng(seed); w, h = 1890, 2160; ox, oy = 405, 120; hz = 960 + oy; y = np.arange(h, dtype=np.float32)[:, None]; B = lambda c, g=1.: lin3(c)[::-1] * g
    u = np.clip(y / hz, 0, 1)[..., None]; I = (B('#090F1A') * (1 - u) ** 1.3 + B('#1B2C42') * u ** 1.6) * np.ones((h, w, 1), np.float32); cl = fnoise(r, h, w, 130, 700, 4) + .6 * fnoise(r, h, w, 50, 260, 2); I *= (1 + .30 * cl * np.clip(y / 600, .3, 1))[..., None]
    I += np.exp(-((y - hz + 60) / 260) ** 2)[..., None] * B('#4A3A38', .34) * (1 + .4 * fnoise(r, h, w, 300, 420, 2))[..., None]                                                 # the town's own light in the haze over the roofs
    tiny = np.zeros_like(I); warm, cool = B('#D8A066'), B('#B9C9DC'); haze = I[hz - 330].mean(0) * 1.15
    def block(x0, x1, t, c, top=1.1, foot=1.0, corner=None):
        """a tower: two faces, the one turned to the sky lighter; its foot goes under in the haze"""
        x0, x1, t = int(max(0, x0)), int(min(w, x1)), int(t); n = x1 - x0
        if n < 3: return
        f = np.linspace(1.10, .92, n); cn = int(n * (corner or .62)); f[cn:] *= .62; v = np.linspace(0, 1, h - t)[:, None, None]; I[t:, x0:x1] = c * f[None, :, None] * (top * (1 - v) + foot * v); tiny[t:, x0:x1] = 0
    def lights(x0, x1, y0, y1, n, g, rad):
        for _ in range(n): c = (cool if r.random() < .26 else warm) * r.lognormal(0, .8) * g; cv2.circle(tiny, (int(r.uniform(x0, x1)), int(r.uniform(y0, y1))), rad + int(r.random() < .3), tuple(float(v) for v in c), -1, cv2.LINE_AA)
    dark = B('#050910')
    for k, (step, a, lo, hi, nl) in enumerate(((34, .85, 700, 860, 2.2), (52, .62, 660, 900, 2.4), (78, .40, 720, 980, 2.6))):          # three skylines that close the view, each nearer and darker
        x = 940.
        while x < w: ww = step * r.uniform(.6, 1.7); t = oy + r.uniform(lo, hi); block(x, x + ww + 2, t, haze * a + dark * (1 - a), 1.08, .80 - .15 * k); lights(x + 4, x + ww - 4, t + 10, t + 520, int(r.poisson(nl * ww / 40)), (2.6, 2.4, 2.2)[k], 1 + (r.random() < .5)); x += ww * r.uniform(.8, 1.15)
    N = np.zeros_like(I)                                    # near towers: x, x, top, lit rooms, how much haze still lies before them, where the corner stands
    for q, (x0, x1, top, nw, hz_, cn) in enumerate(((596, 676, 505, 7, .30, .7), (858, 926, 640, 6, .30, .4), (716, 838, 318, 15, .10, .66), (968, 1112, 402, 11, .04, .58), (1140, 1236, 520, 5, .25, .5), (1262, 1400, 350, 6, .08, .6), (1424, 1484, 610, 3, .3, .5))):
        x0, x1, t = x0 + ox, x1 + ox, top + oy; fh = (25, 23, 28, 30, 24, 28, 24)[q]; col = haze * hz_ + dark * (1 - hz_); m = int((x1 - x0) * r.uniform(.12, .3)); block(x0 + m, x1 - int(m * r.uniform(.3, 1.2)), t - r.uniform(16, 46), col * .96, corner=cn); block(x0, x1, t, col, 1.12, .55, cn); cols = max(3, round((x1 - x0) / 26)); cwid = (x1 - x0) / cols; cells = []
        for f in range(int((h - t) / fh) - 1):
            yy = t + 12 + f * fh; I[yy + fh - 6:yy + fh - 4, x0:x1] *= 1.35
            for c in range(cols):
                xx = int(x0 + c * cwid + 3); ww = int(cwid - 6); I[yy:yy + fh - 7, xx:xx + ww] *= r.uniform(.62, 1.30)
                if yy < 1300 + oy: cells.append((yy, xx, ww, fh - 7))
        pick = []; tries = 0
        while len(pick) < nw and tries < 999:                # neighbours belong together: two or three rooms of one floor, then nothing for a while
            tries += 1; a = cells[int(len(cells) * r.random() ** 1.7)]
            c_ = r.random() < .25
            for j_ in range(1 + (r.random() < .40) + (r.random() < .12)):
                b_ = (a[0], int(a[1] + j_ * cwid), a[2], a[3], c_)
                if b_[1] + b_[2] < x1 and all(abs(b_[0] - p[0]) + abs(b_[1] - p[1]) > 8 for p in pick): pick.append(b_)
        for yy, xx, ww, hh, c_ in pick[:nw]:
            a = TW.office(ww * 6, hh * 6, r, int(r.integers(0, 5))); a = a / a.mean(); g = a @ np.float32((.07, .72, .21)); a = (.30 * a + .70 * g[..., None]) ** 1.25 * (cool * .9 if c_ else B('#C9A17C') * 1.3); N[yy:yy + hh, xx:xx + ww] = cv2.resize(np.minimum(a, 9.), (ww, hh), interpolation=cv2.INTER_AREA) * min(1.7, .72 * r.lognormal(0, .50)) * (1 - .5 * hz_)
    P = disc(np.maximum(I, 0) + tiny * 2.2, 10.); np.save(OUT + '/city.npy', P.astype(np.float16)); np.save(OUT + '/windows.npy', disc(N, 9.5).astype(np.float16))
# ---------------------------------------------------------------- Blender: shelves, lamp, and the lamp's light on the wall
FW, FH = 1890, 2160                                         # layer in layout pixels, x -405 .. 1485, y -120 .. 2040
def X_(px, d): return (px - 540) / PXM * d
def Z_(py, d): return 1.05 + (960 - py) / PXM * d
def wood(k, name, tint=1., rough=.28, up=True):
    """lacquered veneer for the carcass of the shelves (object coordinates, metres)"""
    a = np.load(f'{OUT}/veneer0_col.npy')[::2, ::2, ::-1].astype(np.float32) * tint; m, n, l, o = k.nodes(name); p = n.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value = .55; p.inputs['Coat Weight'].default_value = .8; p.inputs['Coat Roughness'].default_value = rough; l.new(p.outputs[0], o.inputs[0]); t = n.new('ShaderNodeTexImage'); t.image = k.D.images.get('ven') or k.img('ven', a); t.extension = 'MIRROR'; c = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); b = n.new('ShaderNodeCombineXYZ'); l.new(c.outputs['Object'], s.inputs[0])
    for i, (ax, sc) in enumerate(((0, 1 / .9), (2, 1 / 1.8)) if up else ((2, 1 / .9), (0, 1 / 1.8))): q = n.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = sc; q.inputs[2].default_value = .37; l.new(s.outputs[ax], q.inputs[0]); l.new(q.outputs[0], b.inputs[i])
    l.new(b.outputs[0], t.inputs[0]); l.new(t.outputs[0], p.inputs['Base Color']); return m
def shelves(k, strip=False):
    r = np.random.default_rng(12); V = wood(k, 'v'); H_ = wood(k, 'h', up=False); dark = k.pbr('dk', (.010, .008, .007), .7); yf = D['shelf']; x0, x1 = -1.12, X_(500, D['post']); boards = [Z_(-40 + 190 * i, yf) for i in range(-1, 9)]
    k.box('back', ((x0 + x1) / 2, yf + .30, 1.1), (x1 - x0, .01, 2.6), V); k.box('post', ((X_(500, 2.95) + X_(590, 2.95)) / 2, 2.95 + .19, 1.1), (X_(590, 2.95) - X_(500, 2.95), .38, 2.8), V, .0015); k.box('up', (-.83, yf + .15, 1.1), (.022, .29, 2.6), V, .0012)
    cl = [(.020, .021, .024), (.034, .034, .036), (.036, .014, .013), (.045, .018, .015), (.016, .022, .038), (.020, .028, .046), (.042, .032, .024), (.026, .022, .020)]
    cloth = [k.pbr(f'c{i}', tuple(np.array(c) * 1.), .88, bump=.5, scale=2400, cvar=.12, dist=.0002) for i, c in enumerate(cl)]; hide = [k.pbr(f'l{i}', c, .42, bump=.35, scale=900, cvar=.25, rvar=.10, dist=.0003, coat=.15) for i, c in enumerate(((.040, .015, .012), (.020, .019, .020), (.034, .022, .015), (.014, .019, .030)))]; page = k.pbr('page', (.26, .22, .17), .9)
    def book(x, w, h, z, m, y, bands=False, lean=0., flat=False):
        n = 9; dp = r.uniform(.105, .135); a = np.linspace(-1, 1, n); P = [(w / 2 * q, -w * .16 * (1 - q * q)) for q in a] + [(w / 2, dp), (-w / 2, dp)]; q = len(P); v = [(px, py, zz) for zz in (0, h) for px, py in P]; f = [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)] + [tuple(range(q))[::-1], tuple(range(q, 2 * q))]; o = k.mesh('book', v, f, m); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.6); b = o.modifiers.new('b', 'BEVEL'); b.width = .0012; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = 1.0
        if flat: o.rotation_euler = (0, math.pi / 2, r.normal(0, .05)); o.location = (x, y, z + w / 2)
        else: o.rotation_euler = (0, lean, 0); o.location = (x, y, z)
        if bands and not flat and lean == 0:
            for u in np.linspace(.14, .80, 5): b_ = [(px * 1.03, (py - .0011) if py < .02 else .004) for px, py in P[:n]] + [(w / 2 * 1.0, .006), (-w / 2, .006)]; k.mesh('band', [(px, py, zz) for zz in (0, .0032) for px, py in b_], f, m).location = (x, y, z + h * u)
    for i, zb in enumerate(boards):
        k.box('board', ((x0 + x1) / 2, yf + .15, zb), (x1 - x0, .30, .018), H_, .0014); k.box('lip', ((x0 + x1) / 2, yf + .006, zb - .009 - .013), (x1 - x0, .012, .030), H_, .0012)
        if strip:                                           # warm light behind the lip, along the whole board
            for j in range(4): a, b = x0 + (x1 - x0) * j / 4, x0 + (x1 - x0) * (j + 1) / 4; k.area(((a + b) / 2, yf + .0165, zb - .0125), ((a + b) / 2, yf + .024, zb - .3), (b - a) * .985, .004, .16 * r.uniform(.86, 1.12), (1., .60, .29))
        if i == len(boards) - 0: continue
        z = zb + .009; x = x0 + .01; top = .2045 - .018 - .012
        while x < x1 - .012:
            if abs(x + .83) < .03: x = -.79
            if r.random() < .095: x += r.uniform(.03, .075); continue
            if r.random() < .05 and x < x1 - .19: 
                zz = z
                for _ in range(r.integers(2, 5)): w = r.uniform(.016, .032); book(x + .003, w, r.uniform(.145, .172), zz, (cloth + hide)[r.integers(12)], yf + .036, flat=True); zz += w + .0004
                x += .182; continue
            run = r.integers(1, 7) if r.random() < .35 else 1; m = cloth[r.integers(8)] if r.random() < .70 else hide[r.integers(4)]; w0, h0 = r.uniform(.015, .034), r.uniform(.140, .172); bd = r.random() < .5         # a set of volumes now and then
            for _ in range(run):
                w = w0 * r.uniform(.94, 1.06) if run > 1 else w0; h = min(top - .004, h0 + r.normal(0, .0007))
                if x + w > x1 - .004: x = 9; break
                le = 0.
                if run == 1 and r.random() < .06: le = r.uniform(.06, .14); 
                book(x + w / 2 + (h * math.sin(le) * .0), w, h, z, m, yf + .036 + r.normal(0, .0035), bd and m in hide, -le); x += w + .0006 + h * math.sin(le)
def lampset(k, seen=True, bulb=True):
    """black spun shade with a rolled rim, ivory inside, on a slim blackened stem with one joint; a frosted bulb. seen = False: only its light"""
    x, y, z = LAMP; blk = k.pbr('lblk', (.014, .0135, .013), .46, 0., bump=.06, scale=1500, rvar=.05, coat=.0); met = k.pbr('lmet', (.05, .048, .047), .30, 1., rvar=.06, bump=.05, scale=900); iv = k.pbr('ivory', (.76, .70, .59), .8, spec=0.); O = []
    P = [(.0850, 0.), (.0835, .006), (.0790, .020), (.0715, .036), (.0620, .050), (.0530, .060), (.0450, .065)]; O.append(k.lathe('shade', P, blk, (x, y, z), n=128)); O.append(k.lathe('inner', [(a - .0012, b - .0002) for a, b in P][::-1], iv, (x, y, z), n=128)); O.append(k.lathe('rim', [(.0850 + .0014 * math.cos(t), .0014 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)], blk, (x, y, z), n=128))
    O.append(k.lathe('collar', [(.0165, .062), (.0165, .083), (.0150, .0855), (.0, .0862)], met, (x, y, z), n=64)); O.append(k.lathe('spider', [(.0455, .0640), (.0455, .0652), (.0400, .0652), (.0400, .0640)], met, (x, y, z), n=64)); [O.append(k.box('spoke', (x + .029 * math.cos(t), y + .029 * math.sin(t), z + .0646), (.036, .003, .0012), met, 0, rot=(0, 0, t))) for t in (0.5, 0.5 + 2.094, 0.5 + 4.189)]
    ys = y + .100; O.append(k.cyl('stem', .0045, 1.1, met, (x + .030, ys, z + .075 - .55), n=48)); O.append(k.cyl('arm', .0040, .104, met, (x + .015, y + .050, z + .075), rot=(math.pi / 2, 0, -.29), n=32)); O.append(k.lathe('knuckle', [(0, -.007), (.0060, -.007), (.0070, -.006), (.0070, .006), (.0060, .007), (0, .007)], met, (x + .030, ys, z + .075), (0, math.pi / 2, 0), 48))
    if bulb:
        b, _ = k.emit('bulb', (1., .63, .26), 60.); o = k.lathe('bulbm', [(.019 * math.cos(t), .036 + .019 * math.sin(t)) for t in np.linspace(-1.57, 1.0, 24)] + [(.010, .056)], b, (x, y, z), n=48); o.visible_shadow = False; O.append(o); o.visible_diffuse = False
        l = k.D.lights.new('bl', 'POINT'); l.energy = 1.; l.color = (1., .63, .26); l.shadow_soft_size = .019; q = k.link(k.D.objects.new('bl', l)); q.location = (x, y, z + .036); q.visible_glossy = False; q.visible_camera = False
    if not seen: [setattr(o, 'visible_camera', False) for o in O]
    return O
def blend(layer, scale=.6, spp=170):
    sys.path.insert(0, HERE); import figures3d as F; k = F.Kit(int(spp), 1.); r = k.sc.render; y = k.sc.cycles; r.resolution_x, r.resolution_y = FW, FH; r.resolution_percentage = int(round(100 * float(scale))); r.threads = int(os.environ.get('THR', 2)); r.use_motion_blur = False; r.film_transparent = True; k.world.inputs[1].default_value = 0.; y.max_bounces, y.diffuse_bounces, y.glossy_bounces = 6, 4, 3; y.use_light_tree = layer == 'shelf_strip'; y.denoising_quality = 'HIGH'; y.denoising_prefilter = 'ACCURATE'; y.adaptive_threshold = .008; y.sample_clamp_indirect = 4
    k.cam.data.sensor_width = 50 * FW / PXM; k.look(0, (0, 0, 1.05), (0, 1, 1.05), (0, 1.6, 1.05), 2.1, keys=False)
    if layer[:5] == 'shelf':
        shelves(k, layer == 'shelf_strip')
        if layer == 'shelf_lamp': lampset(k, False)
        if layer == 'shelf_soft': k.area((2.2, 1.6, 2.3), (-.2, 3.0, 1.2), 1.6, 1.8, 12., (.42, .62, 1.)); k.area((.55, 3.9, 1.6), (.05, 3.0, 1.2), .8, 1.6, 6., (.42, .62, 1.))
    elif layer[:4] == 'lamp':
        lampset(k, True, layer == 'lamp_on')
        if layer == 'lamp_on': k.box('wall', (0, 2.9, 1.2), (4, .02, 3), k.pbr('w', (.02, .014, .010), .4), 0).visible_camera = False      # gives the lamp something warm to stand in
        else: k.area((1.6, 1.2, 2.2), (-.36, 2.3, 1.3), 1.2, 1.2, 8., (.42, .62, 1.)); k.area((-1.3, 1.5, 1.7), (-.36, 2.3, 1.3), .3, 1.0, 1.2, (.8, .9, 1.))
    else:                                                   # a plain wall where the panels run
        k.cam.data.dof.use_dof = False; lampset(k, False); m = k.pbr('grey', (.8,) * 3, 1., spec=0.) if layer == 'panel_lamp' else k.pbr('lacquer', (0, 0, 0), .16, spec=.5); k.mesh('wall', [(-1.4, 2.6, 0), (1.4, 2.6, 0), (1.4, 2.6, 2.6), (-1.4, 2.6, 2.6)], [(0, 1, 2, 3)], m)
    r.filepath = f'{OUT}/{layer}.exr'; import time; t = time.time(); k.b.ops.render.render(write_still=True); print(f'## {layer} {time.time() - t:.0f} s', flush=True)
# ---------------------------------------------------------------- the room of one frame
_M = {}
def S():
    import studio; return studio
def layer(n, blur=0.):
    """Blender layer -> BGR(A), layout size .6 or better, as rendered"""
    if n not in _M:
        import OpenEXR, cv2; a = OpenEXR.File(f'{OUT}/{n}.exr').channels()['RGBA'].pixels.astype(np.float32)[..., [2, 1, 0, 3]]; a[..., :3] = np.maximum(a[..., :3], 0); f = a.shape[1] / FW; a[..., 3] = cv2.GaussianBlur(cv2.medianBlur(a[..., 3], 5), (0, 0), 1.3); _M[n] = cv2.GaussianBlur(a, (0, 0), blur * f) if blur else a      # Blender takes the grain out of the colour, not out of the outline
        if n == 'shelf_lamp': _M[n][..., :3] = cv2.GaussianBlur(cv2.medianBlur(_M[n][..., :3], 5), (0, 0), 4 * f)
        if n == 'shelf_strip': y = np.arange(a.shape[0], dtype=np.float32) / f - 120; u = np.mod(y - (-40 + 9 * .929 + 28), 190.); _M[n][..., :3] *= cv2.GaussianBlur((.16 + 1.12 * np.exp(-u / 62))[:, None], (1, 0) if 0 else (0, 0), 7 * f)[..., None]      # the light dies quickly down the spines
    return _M[n]
def paint_(n):
    if n not in _M: _M[n] = np.load(f'{OUT}/{n}.npy').astype(np.float32)
    return _M[n]
def at(cam, d):
    """layout place of a point that stands at (x, y) with the camera at rest, d metres away: scale k, then x' = kx + a, y' = ky + b"""
    cam = cam or {}; tz, tx, ty = (cam.get(q, 0.) for q in ('tz', 'tx', 'ty')); k = d / max(.3, d - tz); sh = PXM * (1 / (1.6 - tz) - 1 / (d - tz)); return k, 540 * (1 - k) + tx * sh + cam.get('dx', 0.), 760 * (1 - k) - ty * sh + cam.get('dy', 0.)
def warp(a, s, x, y, box=None):
    import cv2; st = S(); return cv2.warpAffine(a, st.place_(s, x, y), (st.W, st.H), flags=cv2.INTER_CUBIC if s * st.Q > .9 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if box is None else cv2.BORDER_CONSTANT)
def sheet(a, cam, d):
    """a layer (x -405, y -120) at its depth"""
    k, x, y = at(cam, d); f = FW / a.shape[1]; return warp(a, k * f, x - 405 * k, y - 120 * k)
def wood_tex(side):
    """veneer reduced to the size it has in the picture: colour, relief + sheen"""
    q = ('ven', side)
    if q not in _M: import cv2; f = PXM / D['panel'] * S().Q / VP * 1.08; f = min(1., f); c = paint_(f'veneer{side}_col'); g = paint_(f'veneer{side}_rel'); n = (round(c.shape[1] * f), round(c.shape[0] * f)); _M[q] = (cv2.resize(c, n, interpolation=cv2.INTER_AREA), cv2.resize(g, n, interpolation=cv2.INTER_AREA)); _M.pop(f'veneer{side}_col'); _M.pop(f'veneer{side}_rel')
    return _M[q]
STATE = dict(strip=1., city=1., win=1., lamp=1., soft=1., red=0., X=.460)
GAIN = dict(strip=3.1, shelf_lamp=4., shelf_soft=.28, lamp=.42, lamp_soft=.05, wall=1.1, gloss=.8, city=1.5, win=1.0)
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def light(st, cam):
    """what falls on the walnut, fixed in the room: (diffuse, gloss), linear BGR. The two pools of the lamp, above and below its shade; what the ceiling gives back; in the red room one long lamp over the top edge"""
    import cv2; s_ = S(); k, ax, ay = at(cam, D['panel']); h, w = s_.H // s_.Q, s_.W // s_.Q; x = ((np.arange(w, dtype=np.float32) - ax) / k)[None]; y = ((np.arange(h, dtype=np.float32) - ay) / k)[:, None]; E = np.zeros((h, w, 3), np.float32); Gl = E.copy(); big = lambda a: a if s_.Q == 1 else cv2.resize(a, (s_.W, s_.H), interpolation=cv2.INTER_CUBIC)
    q = s_.Q; s_small = lambda a: cv2.resize(sheet(a, cam, D['panel']), (w, h), interpolation=cv2.INTER_AREA) if q > 1 else sheet(a, cam, D['panel'])
    if st['lamp'] > 0:
        E += s_small(layer('panel_lamp', 9.)[..., :3]) * s_.bgr(1., 1.16, 1.90) * st['lamp'] * GAIN['wall'] * 15.; E += (.44 / (1 + ((x - 170) / 680) ** 2 + ((y - 430) / 620) ** 2) ** 1.25)[..., None] * s_.bgr(1., .72, .49) * st['lamp'] * GAIN['wall']; Gl += s_small(layer('panel_gloss', 13.)[..., :3]) * s_.bgr(1., .96, 1.5) * st['lamp'] * GAIN['gloss']
    if st['soft'] > 0: E += (.030 * smooth((x - 100) / 1100))[..., None] * s_.bgr(.45, .65, 1.) * st['soft']
    if st['red'] > 0: v = 1 / (1 + (np.maximum(y + 120, 0) / 210) ** 2) * np.exp(-np.abs((x - 540) / 470) ** 2.6) + .30 / (1 + ((y - 560) / 330) ** 2 + ((x - 540) / 430) ** 2) ** 2; E += v[..., None] * s_.bgr(1., .19, .20) * st['red'] * 1.2
    return big(E), big(Gl)
def panels_at(st, cam, blur=0.):
    """both panels at half opening X: colour and alpha"""
    import cv2; s_ = S(); k, ax, ay = at(cam, D['panel']); m = PXM / D['panel']; E, Gl = light(st, cam); C = np.zeros((s_.H, s_.W, 3), np.float32); A = np.zeros((s_.H, s_.W, 1), np.float32); xx = ((np.arange(s_.W, dtype=np.float32) + .5) / s_.Q - .5 - ax) / k; Xw = (xx - 540) / m; dirx = np.tanh((LAMP[0] - Xw) / .22)[None, :, None] if st['lamp'] > 0 else np.zeros((1, s_.W, 1), np.float32)
    for side in (0, 1):
        col, rel = wood_tex(side); f = VP * col.shape[1] / 2250; x0 = -st['X'] - .90 if side == 0 else st['X']; sc = k * m / f; X0, Y0 = k * (540 + m * x0) + ax, k * (960 - m * (2.25 - 1.05)) + ay; c = warp(col, sc, X0, Y0, 0); g = warp(rel, sc, X0, Y0, 0); e = (xx - (540 + m * x0)) * k * s_.Q; wd = .90 * m * k * s_.Q; a = (np.clip(e + .5, 0, 1) * np.clip(wd - e + .5, 0, 1))[None, :, None]
        inner = wd - e if side == 0 else e; arris = np.exp(-((inner - 1.6 * s_.Q) / (1.0 * s_.Q)) ** 2)[None, :, None] * (.35 if side == 0 else 1.)                      # the broken edge of the panel takes a line of light
        p = c * E * (1 + .30 * g[..., 1:] * dirx + .10 * g[..., 1:]) + Gl * np.clip(1 + .9 * g[..., :1] + .30 * g[..., 1:], .1, 2) + E * arris * .035
        l = (p @ s_.LUM)[..., None]; p = l + (p - l) * (1 - .15 * min(1., st['lamp']))                                                                  # walnut under the lamp, not teak
        if blur > 1: n = int(min(18, blur) * s_.Q) | 1; p = cv2.blur(p * a, (n, 1)); a = cv2.blur(np.repeat(a, s_.H, 0), (n, 1))[..., None]; C = C * (1 - a) + p; A = A * (1 - a) + a
        else: C = C * (1 - a) + p * a; A = A * (1 - a) + a
    return C, A
def room(state=None, cam=None, blur=0., parts=None):
    """linear picture of the room without him. state: STATE with changes; blur = pixels the panels travel while the shutter is open"""
    import cv2; s_ = S(); st = {**STATE, **(state or {})}; X = st['X']; closed = X < .02; P = np.zeros((s_.H, s_.W, 3), np.float32)
    if not closed:
        w_ = paint_('city') * GAIN['city'] + paint_('windows') * (st['win'] * GAIN['win']); l = w_ @ s_.LUM; q = np.maximum(l - .14, 0); P = sheet(w_ * (st['city'] * np.where(l > .14, (.14 + .18 * (1 - np.exp(-q / .20))) / np.maximum(l, 1e-4), 1.))[..., None], cam, D['city'])      # no window brighter than his forehead
        a = np.maximum(layer('shelf_strip')[..., 3:], layer('shelf_soft')[..., 3:]); c = layer('shelf_strip')[..., :3] * s_.bgr(1., .90, .98) * (st['strip'] * GAIN['strip']) + layer('shelf_lamp')[..., :3] * (st['lamp'] * GAIN['shelf_lamp']) + layer('shelf_soft')[..., :3] * (st['soft'] * GAIN['shelf_soft']); q = sheet(np.concatenate([c, a], -1), cam, D['shelf']); P = P * (1 - np.clip(q[..., 3:], 0, 1)) + np.maximum(q[..., :3], 0)
        if parts is not None: parts['far'] = P.copy()
        k, ax, ay = at(cam, D['panel']); xx = ((np.arange(s_.W, dtype=np.float32) + .5) / s_.Q - .5 - ax) / k; e1, e2 = PXM / D['panel'] * X, PXM / (D['panel'] + .04) * X; r = np.abs(xx - 540); th = np.clip((r - e2) * s_.Q + .5, 0, 1)[None, :, None]; P *= (1 - .5 * smooth((r - (e2 - 30)) / 30))[None, :, None]; P = P * (1 - th) + lin3('#0C0705')[::-1] * .5 * th
    if X < .56 + .5 * abs((cam or {}).get('tx', 0.)) * 2:
        C, A = panels_at(st, cam, blur); P = P * (1 - A) + C if blur <= 1 else P * (1 - A) + C
    if parts is not None: parts['panel'] = P.copy()
    if st['lamp'] > 0 or not closed:
        a = layer('lamp_soft')[..., 3:]; c = layer('lamp_on')[..., :3] * s_.bgr(1., 1.02, 1.75) * (st['lamp'] * GAIN['lamp']) + layer('lamp_soft')[..., :3] * (GAIN['lamp_soft'] * st['soft']); q = sheet(np.concatenate([c, a], -1), cam, D['lamp']); g = cv2.resize(np.maximum(q[..., :3], 0), (270, 480), interpolation=cv2.INTER_AREA) * s_.bgr(1., .74, .62); g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 5) * .10 + cv2.GaussianBlur(g, (0, 0), 26) * .16, (s_.W, s_.H), interpolation=cv2.INTER_CUBIC); P += .75 * g; P = P * (1 - np.clip(q[..., 3:], 0, 1)) + np.maximum(q[..., :3], 0) + .25 * g      # the lens and the air round a lamp
    return np.maximum(P, 0)
def grain(X, cam):
    """the wood alone, brightness round 1, 0 where there is none: for words thrown on it as light or set into it"""
    s_ = S(); k, ax, ay = at(cam, D['panel']); m = PXM / D['panel']; g = np.zeros((s_.H, s_.W), np.float32)
    for side in (0, 1): c = wood_tex(side)[0]; f = VP * c.shape[1] / 2250; l = c[..., 2]; x0 = -X - .90 if side == 0 else X; g = np.maximum(g, warp(l / l.mean(), k * m / f, k * (540 + m * x0) + ax, k * (960 - m * 1.2) + ay, 0))
    return g
def project(P, mask, col, st, cam, power=.46, spill=.06):
    """a word as light on the walnut: the grain stands in it, its edge is as soft as that of a good lantern slide, a little of it wanders into the wood round it. Linear in, linear out"""
    import cv2; s_ = S(); Q = s_.Q; g = np.clip(grain(st['X'], cam), 0, 2.2); w = s_.G(mask, 1.1 * Q); b = cv2.resize(mask, (270, 480), interpolation=cv2.INTER_AREA); b = cv2.resize(cv2.GaussianBlur(b, (0, 0), 7) * .55 + cv2.GaussianBlur(b, (0, 0), 24) * .75, (s_.W, s_.H), interpolation=cv2.INTER_CUBIC); return P + s_.bgr(*col) * ((w * power * (.30 + .70 * g) + b * spill * g)[..., None]) + (w * power * .010)[..., None]
# ---------------------------------------------------------------- test picture: him, desk
def desk(P_him, A, far, te, cam):
    """near-black walnut, polished: he is mirrored at the edge, the room lower down because it stands farther back; gone after 250 px"""
    import cv2; s_ = S(); Q = s_.Q; tb = int(round(te * Q)); h = s_.H - tb; G = s_.G; t = np.arange(h, dtype=np.float32) / Q; yf = lambda d: 960 + 2787 * .255 / d; mr = (te + 945) / 2
    def flip(a, about, n): yy = (2 * about * Q - (tb + np.arange(h))).astype(np.float32); m1 = np.repeat(np.arange(s_.W, dtype=np.float32)[None], h, 0); return cv2.remap(a, m1, np.repeat(yy[:, None], s_.W, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    him = flip(np.concatenate([P_him, A[..., None]], -1), te, h); bg = flip(far, mr, h); a = him[..., 3:]; M = bg * (1 - a) + him[..., :3]; sm = cv2.resize(M, (540, max(2, h // (2 * Q))), interpolation=cv2.INTER_AREA); b1, b2 = (cv2.resize(cv2.GaussianBlur(sm, (0, 0), u / 2, sigmaY=v / 2), (s_.W, h), interpolation=cv2.INTER_LINEAR) for u, v in ((1.5, 3), (6, 22))); q = np.clip(t / 20, 0, 1)[:, None, None]; M = b1 * (1 - q) + b2 * q
    y = 960 + t + (te - 960); d = (te - 960) * 1.45 / (y - 960); X = (np.arange(s_.W, dtype=np.float32) / Q - 540)[None] * d[:, None] / PXM; ve = paint_('veneer1_col'); g = ve.mean(-1); g = g / g.mean(); T_ = cv2.remap(cv2.GaussianBlur(g, (0, 0), 1.2), np.repeat(((1.45 - d) * VP * 1.0 + 300)[:, None], s_.W, 1).astype(np.float32), ((X + .9) * VP).astype(np.float32), cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
    base = lin3('#0A0706')[::-1] * T_[..., None] * (1 - .35 * np.clip(t / 500, 0, 1))[:, None, None]; fr = .18 * (1 - smooth(t / 250)); o = base + M * fr[:, None, None] * (.75 + .25 * T_[..., None])
    ed = np.exp(-((t - 1.3) / 1.3) ** 2)[:, None, None]; free = 1 - cv2.GaussianBlur(A[max(0, tb - 6 * Q):tb].mean(0, keepdims=True), (0, 0), 8 * Q); o += ed * lin3('#6B4630')[::-1] * .35 * np.clip(free, 0, 1)[..., None]; return tb, o
def him_at(f, s, px, te, ex, face=None, foot=None):
    """cut-out of the take as studio.frame grades it, without rim: (linear picture, alpha, skin)"""
    import cv2; s_ = S(); p = f'{LF}/cut_full/{f:05d}'; F = cv2.imread(p + '.jpg'); a = cv2.imread(p + '.png', -1).astype(np.float32) / 255; ox, oy = (float(v) for v in np.load(p + '.npy')); Q = s_.Q; fx = float(np.nanmean(np.load(LF + '/face.npz')['p'][f][:, 0])) if px is None else px; face = face or (540, 640); te = foot or te; G_ = s_.GRADE; g = s_.grade(F) * a[..., None]
    ry = (np.arange(len(F), dtype=np.float32)[:, None] * s + te + 6 - (2160 - oy) * s - face[1]) / (s / .62); lm = cv2.resize(cv2.resize(F, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA).astype(np.float32).max(2), F.shape[1::-1]); c = (np.clip(1 - 1.6 * s_.skin(F), 0, 1) * np.clip((86 - lm) / 34, 0, 1) * np.clip((ry - 60) / 190, 0, 1))[..., None]; g = g + ((g @ s_.LUM)[..., None] * s_.bgr(1.02, .98, 1.06) - g) * (.55 * c); g *= 1 + (G_['cloth'] - 1) * c
    X0, Y0 = (540 - (fx - ox) * s) * Q, (te + 6 - (2160 - oy) * s) * Q; X = np.maximum(s_.put(g, s * Q, X0, Y0), 0); A = np.clip(s_.put(a, s * Q, X0, Y0), 0, 1); SK = s_.put(s_.skin(F) * a, s * Q, X0, Y0); yy, xx = np.mgrid[0:s_.H, 0:s_.W].astype(np.float32) / Q; d = np.hypot((xx - face[0]) / 620, (yy - face[1]) / 900); return X * ((1 - .52 * np.clip((d - .30) / .85, 0, 1) ** 1.2) * ex)[..., None], A, SK
def frame(f, s, te, state=None, cam=None, ex=.92, face=(540, 640), contact=.20, wrap=.10, extra=None, n=0, px=None, blur=0., him=True, foot=None):
    import cv2; s_ = S(); Q = s_.Q; G = s_.G; R = room(state, cam, blur)
    if extra is not None: R = extra(R)
    X, A, SK = him_at(f, s, px, te, ex, face, foot) if him else (np.zeros_like(R), np.zeros(R.shape[:2], np.float32), None); R0 = R.copy()
    sh = cv2.resize(G(cv2.resize(A, (135, 240), interpolation=cv2.INTER_AREA), 6), (s_.W, s_.H), interpolation=cv2.INTER_CUBIC); R = R * (1 - contact * np.clip(sh, 0, 1))[..., None]; wr = np.clip(G(1 - A, 2.2 * Q) * 1.1, 0, 1) * A; X = X + cv2.resize(G(cv2.resize(R, (270, 480), interpolation=cv2.INTER_AREA), 5), (s_.W, s_.H)) * (wrap * wr)[..., None]
    P = R * (1 - A[..., None]) + X; tb, o = desk(X, A, R0, te, cam); P[tb:] = o; yy, xx = np.mgrid[0:s_.H, 0:s_.W].astype(np.float32) / Q; P *= (1 - .26 * np.clip(np.hypot((xx - 540) / 700, (yy - 900) / 1250) - .55, 0, 1) ** 1.5)[..., None]; P = P / (1 + np.maximum(P - .75, 0)); return s_.finish(s_.enc(P), n), R0
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:]
    if a[0] == 'paint': [dict(panels=panels, city=city)[k]() for k in a[1:] or ('panels', 'city')]
    if a[0] == 'blend': blend(a[1], *(float(v) for v in a[2:]))
