"""GUEST BOOK: an open book on his desk whose ink is laid on after the render. Blender gives light on blank paper (one picture a lamp) and, for every half pixel, which page it is and where on that page (u, v). So one render is the empty and the full book, a line can be written at any speed, a turning page can carry anything. How-to: guest_book.md
    python3 guest_book.py ink                               pages, lines, numbers, unreadable handwriting -> $LF/tmp/book/ink/*.png
    $BPY    guest_book.py render VIEW FRAMES SCALE SPP      VIEW = see VIEWS -> $LF/tmp/book/VIEW/FFFFF.exr (light), FFFFF_d.exr (page, u, v, distance)
    python3 guest_book.py clean VIEW FRAMES                 the denoiser on every lamp apart -> FFFFF.npz
Numbers are plain, names are nobody's: strokes without letters."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LF = os.environ['LF']; T = LF + '/tmp/book'
PW, PH, ROWS, COLS, TOP, PITCH = .210, .300, 25, 2, .020, .0108                 # a page in metres, lines in a column, columns on a page, first line, step
LAMPS = ['key', 'rake', 'cold', 'front', 'env']
PUSH, TURN = 30, 14                                         # frames of the push, frames of a turning page
# view: focal length in layout pixels, eye above the desk, metres in front of the middle of the book, horizon in the picture (the lens looks level and is shifted), side, stretch that is rendered
VIEWS = dict(desk=dict(f=3007., e=1.0, D=1.5, hz=-732., y=(960, 1920)), push=dict(f=3007., e=1.0, D=1.5, hz=-732., y=(960, 1920)), turn=dict(f=3007., e=1.0, D=1.5, hz=-732., y=(660, 1920)), pen=dict(f=3007., e=1.0, D=1.5, hz=-732., y=(560, 1920)),
             near=dict(f=2600., e=.30, D=.235, hz=-2130., x=-.158, cy=.118, y=(0, 1920)), edge=dict(f=3000., e=.150, D=.62, hz=560., x=.02, y=(560, 1920)))
BOOK = dict(thin=dict(t=.011, crest=.0015, a=.012), thick=dict(t=.040, crest=.005, a=.020))
STILL = ['desk', 'thin', 'pen', 's1', 's2', 's3', 'thick']   # frames of the view 'desk'
SHEET = [(-.045, .030, 4.), (.060, -.022, -5.5), (-.012, -.004, 2.)]; SW, SH = .280, .196      # the three papers: right, up, turned
def smo(x): x = min(1., max(0., x)); return x * x * x * (x * (6 * x - 15) + 10)
def way():
    """the push: where both books are, frame by frame. The thick one comes from the right with a hand's weight behind it; when it slows down the thin one slides on alone and leaves the picture"""
    gap = PW * 2 + .024; X, E = [], []; e = 0.; v = 0.
    for i in range(PUSH + 1):
        u = i / PUSH; q = (.10 + .90 * u) ** 1.35; x = .56 * (1 - (smo(q) - smo(.10 ** 1.35)) / (1 - smo(.10 ** 1.35))); X.append(x); want = x - gap
        n = min(want, e + min(0., v + .00035), e); v = n - e; e = n
        E.append(e)
    return X, E
def rise(x, b, w=PW):
    """height of the paper x metres from the fold"""
    x = np.abs(x); return b['t'] * (1 - np.exp(-x / b['a'])) + b['crest'] * np.exp(-((x - .050) / .042) ** 2) - b['t'] * .10 * (x / w) ** 2
# ---------------------------------------------------------------- ink
PPM = 9600                                                  # pixels a metre of a page picture
def hand(r, L, h):
    """one name nobody has: (x, y, pressure) along the pen's way, L long, h high. Loops that run on, now and then a tall or a deep one, a lift between two words"""
    o = []; x = 0.; words = 2 if L > .022 else 1; cut = [0., r.uniform(.36, .58), 1.] if words == 2 else [0., 1.]
    lean = r.uniform(.15, .5); tight = r.uniform(.0021, .0031); wild = r.uniform(.6, 1.2)
    for a, b in zip(cut, cut[1:]):
        x0, x1 = a * L + (.0022 if a else 0), b * L; n = max(3, int((x1 - x0) / tight)); m = 26; t = np.linspace(0, n, n * m)
        amp = np.interp(t, np.arange(n + 1), np.where(r.random(n + 1) < .24, r.uniform(.75, 1.05, n + 1), r.uniform(.26, .46, n + 1))); amp = np.where(t < 1, np.interp(t, [0, 1], [1.15, amp[m]]), amp); low = np.interp(t, np.arange(n + 1), np.where(r.random(n + 1) < .14, r.uniform(.3, .5, n + 1), 0.))
        wd = np.interp(t, np.arange(n + 1), r.uniform(.2, .75, n + 1)) * tight * wild; ph = 2 * np.pi * t + .5 * np.sin(1.7 * t + r.uniform(0, 6)); y = (.5 - .5 * np.cos(ph)) * amp - low * (.5 + .5 * np.cos(ph)); xx = x0 + (x1 - x0) * (t / n + .02 * np.sin(2.3 * t)) + wd * np.sin(ph) + lean * y * h * .55
        up = np.gradient(y); p = np.clip(.72 - up * 5.5, .34, 1.15); p[:4] *= np.linspace(.4, 1, 4); p[-8:] *= np.linspace(1, .35, 8); o.append(np.stack([xx, y * h, p], 1)); o.append(np.full((1, 3), np.nan))
    return np.concatenate(o)
def draw(A, S, x, y, pen, upto=None, k=8):
    """strokes on a page picture (0..255, ink = high), x y = start in metres from the upper left corner; upto = metres of ink that are there"""
    import cv2
    q = 0.
    for a, b in zip(S, S[1:]):
        if np.isnan(a[0]) or np.isnan(b[0]): continue
        q += math.hypot(b[0] - a[0], b[1] - a[1])
        if upto is not None and q > upto: return (x + b[0], y - b[1])
        cv2.line(A, (int((x + a[0]) * PPM * 16), int((y - a[1]) * PPM * 16)), (int((x + b[0]) * PPM * 16), int((y - b[1]) * PPM * 16)), 255, max(1, int(round(pen * (a[2] + b[2]) / 2 * PPM))), cv2.LINE_AA, 4)
    s = S[~np.isnan(S[:, 0])]; return (x + s[-1, 0], y - s[-1, 1])
def length(S): d = np.hypot(np.diff(S[:, 0]), np.diff(S[:, 1])); return float(np.nansum(d))
def first(): return hand(np.random.default_rng(19), .062, .0088)           # the name in line 1
def cell(i):
    """line i (0..49 of a page): left end of its column, its base, metres on the page"""
    c, r_ = divmod(i, ROWS); return .012 + c * (PW - .012) / COLS, TOP + (r_ + 1) * PITCH
def pages():
    """rule: hair lines and numbers, one a page; full_K: written pages. Only ink, 8 bit"""
    import cv2; from PIL import Image, ImageDraw, ImageFont
    os.makedirs(T + '/ink', exist_ok=True); w, h = int(PW * PPM), int(PH * PPM); fn = ImageFont.truetype(HERE + '/../../remotion/public/fonts/StudyText.ttf', int(.0066 * PPM)); wc = (PW - .012) / COLS - .010
    for p in range(2):
        A = Image.new('L', (w, h), 0); d = ImageDraw.Draw(A)
        for i in range(ROWS * COLS):
            x, y = cell(i); d.line([(int((x + .0125) * PPM), int((y + .0012) * PPM)), (int((x + wc) * PPM), int((y + .0012) * PPM))], fill=120, width=4); d.text((int((x + .0100) * PPM), int(y * PPM)), str(p * 50 + i + 1), font=fn, fill=225, anchor='rs')
        A.save(f'{T}/ink/rule{p}.png')
    A = Image.new('L', (w, h), 0); d = ImageDraw.Draw(A)      # lines without numbers, for the pages after the first spread
    for i in range(ROWS * COLS): x, y = cell(i); d.line([(int((x + .0125) * PPM), int((y + .0012) * PPM)), (int((x + wc) * PPM), int((y + .0012) * PPM))], fill=120, width=4)
    A.save(f'{T}/ink/lines.png')
    for k in range(6):                                      # six written pages, three pens
        r = np.random.default_rng(100 + k); M = np.zeros((h, w), np.uint8); C = np.zeros((h, w), np.uint8)
        for i in range(ROWS * COLS):
            x, y = cell(i); L = r.uniform(.034, .056); t = np.zeros((h, 1), np.uint8); c = int(r.choice([0, 0, 0, 1, 1, 2])); y0, y1 = int((y - .013) * PPM), int((y + .006) * PPM); y0 = max(0, y0)
            a = np.zeros((y1 - y0, w), np.uint8); off = y0 / PPM
            pen = r.uniform(.00042, .00072); draw(a, hand(r, L, r.uniform(.0062, .0088)), x + .0145 + r.uniform(0, .002), y - off + r.normal(0, .0004), pen); s0 = x + .0145 + .060 + r.uniform(-.001, .001); draw(a, hand(r, min(.020, x + wc - s0 - .001), r.uniform(.006, .0095)), s0, y - off + r.normal(0, .0005), pen * .9)
            M[y0:y1] = np.maximum(M[y0:y1], a); C[y0:y1][a > 0] = c
        cv2.imwrite(f'{T}/ink/full{k}.png', M); cv2.imwrite(f'{T}/ink/pen{k}.png', C); print('page', k, flush=True)
    from PIL import ImageFont
    f1 = ImageFont.truetype(HERE + '/../../remotion/public/fonts/StudyTextBold.ttf', int(.0350 * PPM / 2)); q = PPM / 2; w, h = int(SW * q), int(SH * q)
    for i, t in enumerate(('HIRING', 'ADVERTISING', 'SETTING UP')):
        A = Image.new('L', (w, h), 0); d = ImageDraw.Draw(A); s = min(1., (SW - .040) * q / d.textlength(t, font=f1)); f = ImageFont.truetype(HERE + '/../../remotion/public/fonts/StudyTextBold.ttf', int(.0350 * PPM / 2 * s)); y = int(.060 * q); d.text((int((.046 if i == 0 else .020) * q), y), t, font=f, fill=250, anchor='ls'); d.line([(int(.020 * q), int(.070 * q)), (int((SW - .020) * q), int(.070 * q))], fill=250, width=6)
        rr = np.random.default_rng(i)
        for j in range(7):                                  # a form with nothing in it
            yy = int((.088 + .0140 * j) * q); xm = .020 + (SW - .040) * (.32 + .10 * i); d.line([(int(.020 * q), yy), (int((xm - .008) * q), yy)], fill=105, width=3); d.line([(int(xm * q), yy), (int((SW - .020) * q), yy)], fill=105, width=3)
        A.save(f'{T}/ink/sheet{i}.png')
# ---------------------------------------------------------------- the things (Blender)
def book(k, name, b, col, ids, seed, wav=.0):
    """cover, two blocks of paper with a real curve, their edges as many thin leaves. ids = page numbers of the left and the right side"""
    r = np.random.default_rng(seed); root = k.link(k.D.objects.new(name, None)); hide = k.pbr(name + '_hide', col, .46, bump=.35, scale=900, cvar=.18, rvar=.10, dist=.0004, detail=5.); O = []
    for s in (-1, 1): O.append(k.box(name + f'_cover{s}', (s * (PW / 2 + .004), 0, .0016), (PW + .010, PH + .012, .0032), hide, .0012, parent=root))
    O.append(k.box(name + '_spine', (0, 0, .0010), (.030, PH + .012, .0018), hide, .0006, parent=root)); z0 = .0034; nx, ny = 64, 36
    top = paper(k, name + '_paper'); edge = leaves(k, name + '_leaves', b['t'])
    for s, pid in zip((-1, 1), ids):
        x = np.concatenate([np.linspace(0, .03, 22, endpoint=False), np.linspace(.03, PW, nx - 21)]); y = np.linspace(-PH / 2, PH / 2, ny + 1); Z = z0 + rise(x, b); V, F, U = [], [], []
        wv = wav * (np.sin(y * 31 + seed) * .6 + np.sin(y * 57 + 2 * seed)) if wav else np.zeros(ny + 1)
        for j in range(ny + 1):
            for i in range(nx + 1): V.append((s * x[i], y[j], Z[i] + wv[j] * (x[i] / PW) ** 2))
        n = nx + 1
        for j in range(ny):
            for i in range(nx): q = (j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i); q = q if s > 0 else q[::-1]; F.append(q); U += [((x[v % n] / PW) if s > 0 else 1 - x[v % n] / PW, .5 + y[v // n] / PH) for v in q]
        o = k.mesh(f'{name}_page{s}', V, F, top, root, uv=U, smooth=True); o['pid'] = pid; O.append(o)
        # edges: near, far, fore. v = how far up the pile, u = along it in metres
        V, F, U = [], [], []; lean = .16 * b['t']
        def strip(P, Zt, a):                                # P = foot points, Zt = height there, a = length along
            m0 = len(V); lv = 6
            for i in range(len(P)):
                for l in range(lv + 1): V.append((P[i][0] + (s * lean * (1 - l / lv) if P[i][0] * s > PW - 1e-6 else 0), P[i][1], z0 + (Zt[i] - z0) * l / lv))
            for i in range(len(P) - 1):
                for l in range(lv): q = (m0 + i * (lv + 1) + l, m0 + (i + 1) * (lv + 1) + l, m0 + (i + 1) * (lv + 1) + l + 1, m0 + i * (lv + 1) + l + 1); F.append(q); U.extend([(a[i], l / lv), (a[i + 1], l / lv), (a[i + 1], (l + 1) / lv), (a[i], (l + 1) / lv)])
        for e, w_ in ((-PH / 2, wv[0]), (PH / 2, wv[-1])): strip([(s * v, e) for v in x], Z + w_ * (x / PW) ** 2, x)
        strip([(s * PW, v) for v in y], Z[-1] + wv, y); o = k.mesh(f'{name}_edge{s}', V, F, edge, root, uv=U); O.append(o)
    return root
def paper(k, name, c=(.80, .785, .745)):
    m, n, l, o = k.nodes(name); p = n.new('ShaderNodeBsdfPrincipled'); I = p.inputs; I['Base Color'].default_value = (*c, 1); I['Roughness'].default_value = .82; I['Specular IOR Level'].default_value = .18; u = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeTexNoise'); s.inputs['Scale'].default_value = 850; s.inputs['Detail'].default_value = 3; l.new(u.outputs['Object'], s.inputs['Vector']); b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .16; b.inputs['Distance'].default_value = .0003; l.new(s.outputs[0], b.inputs['Height']); l.new(b.outputs[0], I['Normal']); l.new(p.outputs[0], o.inputs[0]); return m
def leaves(k, name, t):
    """the cut side of a pile of paper: fine dark lines that run with it, no two alike"""
    m, n, l, o = k.nodes(name); p = n.new('ShaderNodeBsdfPrincipled'); I = p.inputs; I['Roughness'].default_value = .9; I['Specular IOR Level'].default_value = .1; u = n.new('ShaderNodeUVMap'); g = n.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = (.035, 1., 1.); s = n.new('ShaderNodeTexNoise'); s.inputs['Scale'].default_value = max(18, t / .00042); s.inputs['Detail'].default_value = 5; s.inputs['Roughness'].default_value = .75; l.new(u.outputs[0], g.inputs[0]); l.new(g.outputs[0], s.inputs['Vector']); r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = .36, (.20, .165, .125, 1); e[1].position, e[1].color = .60, (.70, .655, .575, 1); l.new(s.outputs[0], r.inputs[0]); l.new(r.outputs[0], I['Base Color']); l.new(p.outputs[0], o.inputs[0]); return m
def pen(k):
    """black lacquer, a steel tip; stands on its point at the origin, leans to the upper right"""
    root = k.link(k.D.objects.new('pen', None)); lac = k.pbr('lacquer', (.006, .006, .007), .16, coat=1., rvar=.03, scale=300); st = k.pbr('tip', (.62, .62, .64), .22, 1.); R = .0056; k.lathe('body', [(.0030, .020), (.0040, .026), (R * .86, .040), (R, .058), (R * 1.04, .100), (R * .98, .140), (R * .80, .151), (0, .1535)], lac, parent=root, n=72); k.lathe('cone', [(0, 0), (.00035, .0002), (.00045, .0016), (.0012, .0052), (.0021, .0125), (.0030, .0202)], st, parent=root, n=48); k.lathe('ring', [(R * 1.03, .0850), (R * 1.09, .0855), (R * 1.09, .0885), (R * 1.03, .0890)], st, parent=root, n=72); return root
def turning(k, b, t):
    """a leaf in the air, t 0..1: it starts from the outer edge, the inner part follows, it lies down on the other side along the same curve"""
    n = 48; s = np.linspace(0, PW, n + 1); L = -.55; a = np.array([math.pi * smo(t * (1 + abs(L)) + L * (1 - v / PW)) for v in s]); x, z, P = 0., 0., [(0., 0.)]; d = PW / n; dz = lambda v: float((rise(v + 1e-4, b) - rise(max(0, v - 1e-4), b)) / 2e-4) if v > 1e-4 else float((rise(2e-4, b)) / 2e-4)
    for i in range(n): m = (s[i] + s[i + 1]) / 2; f = a[i]; g = math.atan(dz(m)); q = f + g * math.cos(f); dx = d / math.cos(g) if abs(math.cos(f)) > .98 else d; x += d * math.cos(q); z += d * math.sin(q); P.append((x, z))
    y = np.linspace(-PH / 2, PH / 2, 25); V, F, U = [], [], []; h = .0034 + .0006
    for j, yy in enumerate(y):
        for i, (X, Z) in enumerate(P): V.append((X, yy, h + max(Z, float(rise(X, b)) if abs(X) < PW else -1.)))
    for j in range(24):
        for i in range(n): q = (j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i); F.append(q); U += [(s[v % (n + 1)] / PW, .5 + y[v // (n + 1)] / PH) for v in q]
    m = k.D.materials.get('leaf') or paper(k, 'leaf'); o = k.D.objects.get('leaf_')
    if o: me = o.data; me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); me.update(); return o
    o = k.mesh('leaf_', V, F, m, uv=U, smooth=True); o['pid'] = 2; return o
def sheet(k, i, z):
    x0, y0, rot = SHEET[i]; r = math.radians(rot); nx, ny = 24, 18; V, F, U = [], [], []
    for j in range(ny + 1):
        for q in range(nx + 1): u, v = q / nx - .5, j / ny - .5; a, b = u * SW, v * SH; xw, yw = a * math.cos(r) - b * math.sin(r) + x0, a * math.sin(r) + b * math.cos(r) + y0; V.append((xw, yw, z + .0050 * (abs(xw) / .2) ** 2.2 + .0030 * max(0., -yw / .15 - .3) ** 2))      # they all bend over the same book: none cuts through another
    for j in range(ny):
        for q in range(nx): e = (j * (nx + 1) + q, j * (nx + 1) + q + 1, (j + 1) * (nx + 1) + q + 1, (j + 1) * (nx + 1) + q); F.append(e); U += [((v % (nx + 1)) / nx, (v // (nx + 1)) / ny) for v in e]
    o = k.mesh(f'sheet{i}', V, F, paper(k, f'sheet{i}', ((.78, .79, .80), (.80, .77, .72), (.76, .78, .79))[i]), uv=U, smooth=True); o['pid'] = 10 + i; return o
def data(k):
    """every object gives page number, u, v instead of light: one ray a half pixel, nothing is mixed"""
    keep = {}
    for o in k.D.objects:
        if o.type != 'MESH': continue
        pid = o.get('pid', 19 if o.parent and o.parent.name == 'pen' else 14); m = k.D.materials.get(f'd{pid}')
        if not m:
            m, n, l, out = k.nodes(f'd{pid}'); e = n.new('ShaderNodeEmission'); u = n.new('ShaderNodeUVMap'); s = n.new('ShaderNodeSeparateXYZ'); l.new(u.outputs[0], s.inputs[0]); c = n.new('ShaderNodeCombineXYZ'); l.new(s.outputs[0], c.inputs[0]); l.new(s.outputs[1], c.inputs[1]); l.new(c.outputs[0], e.inputs[0]); l.new(e.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'
            if pid == 2: g = n.new('ShaderNodeNewGeometry'); a = n.new('ShaderNodeMath'); a.operation = 'ADD'; a.inputs[1].default_value = 3.; l.new(g.outputs['Backfacing'], a.inputs[0]); l.new(a.outputs[0], c.inputs[2])
            else: c.inputs[2].default_value = pid + 1
        keep[o.name] = [q.material for q in o.material_slots]
        for q in o.material_slots: q.material = m
    return keep
def scene(view, fr, scale, spp):
    sys.path.insert(0, HERE); import figures3d as G; v = VIEWS[view]; k = G.Kit(spp, scale); sc = k.sc; vl = sc.view_layers[0]; y = sc.cycles; y.use_light_tree = True; y.use_denoising = False; y.adaptive_threshold = .015; y.adaptive_min_samples = 16; y.max_bounces, y.diffuse_bounces = 4, 2; vl.cycles.denoising_store_passes = True; [vl.lightgroups.add(name=n) for n in LAMPS]; sc.render.use_motion_blur = False
    desk = k.box('desk', (0, -.25, -.01), (3.2, 1.6, .02), k.pbr('white', (.5, .5, .5), .9, spec=0.)); desk['pid'] = -2
    def a(n, p, at, sx, sy, w): o = k.area(p, at, sx, sy, w, (1, 1, 1)); o.lightgroup = n; o.visible_camera = False; return o
    a('key', (-.80, .30, .95), (0, 0, 0), .16, .16, 10.); a('rake', (.85, .55, .16), (0, 0, .02), .10, .30, 6.); a('front', (-.55, -1.25, .55), (0, -.1, .02), .30, .30, 10.); a('cold', (.75, .95, 1.10), (0, 0, 0), .9, .7, 10.); k.world.inputs[0].default_value = (1, 1, 1, 1); k.world.inputs[1].default_value = .30; k.world_light = None; sc.world.lightgroup = 'env'
    thin = book(k, 'thin', BOOK['thin'], (.020, .026, .040), (0, 1), 3); thick = book(k, 'thick', BOOK['thick'], (.050, .014, .012), (4, 5), 7, .0005); pn = pen(k); z = .0034 + BOOK['thin']['t'] + .0045; sh = [sheet(k, i, z + .0016 * i) for i in range(3)]
    def show(root, on):
        for o in ([root] if root.type == 'MESH' else [root, *root.children_recursive]): o.hide_render = not on
    x_, y_ = cell(0); S = first(); s0 = S[~np.isnan(S[:, 0])][0]; px, py = -PW + x_ + .0145, PH / 2 - y_
    off = .021 if view == 'near' else .030; pn.location = (px + off, py + .003, .0034 + float(rise(PW - (x_ + .0145 + off), BOOK['thin'])) + .0002); pn.rotation_euler = (math.radians(-14), math.radians(33), math.radians(18)) if view != 'near' else (math.radians(-20), math.radians(58), math.radians(14))
    from mathutils import Vector
    cx = v.get('x', 0.); k.cam.location = (cx, -v['D'] + v.get('cy', 0.), v['e']); k.cam.rotation_euler = Vector((0, 1, 0)).to_track_quat('-Z', 'Y').to_euler(); c = k.cam.data; c.sensor_width = 50 * 1080 / v['f']; c.shift_y = (v['hz'] - 960) / 1080; c.dof.use_dof = False; c.clip_start = .005
    r = sc.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x = 0, 1; r.border_min_y, r.border_max_y = 1 - v['y'][1] / 1920, 1 - v['y'][0] / 1920; q = r.image_settings; os.makedirs(f'{T}/{view}', exist_ok=True); X, E = way(); import time
    for f in fr:
        t0 = time.time(); show(thin, False); show(thick, False); show(pn, False); [show(s, False) for s in sh]; lf = k.D.objects.get('leaf_'); lf and show(lf, False)
        if view == 'desk':
            w = STILL[f]; show(thin, w not in ('desk', 'thick')); show(thick, w == 'thick'); show(pn, w == 'pen'); [show(s, w in ('s1', 's2', 's3') and i < int(w[1])) for i, s in enumerate(sh)]
        if view == 'push': show(thin, True); show(thick, True); [show(s, True) for s in sh]; thick.location.x = X[f]; thin.location.x = E[f]; [setattr(s.location, 'x', E[f]) for s in sh]
        if view == 'turn': show(thick, True); f < TURN and show(turning(k, BOOK['thick'], (f + 1) / (TURN + 1)), True)
        if view in ('near', 'pen'): show(thin, True); show(pn, f == 1)
        if view == 'edge': show(thick, f == 0)
        q.media_type = 'MULTI_LAYER_IMAGE'; q.file_format = 'OPEN_EXR_MULTILAYER'; q.color_depth = '16'; q.exr_codec = 'ZIP'; y.samples = int(spp); y.use_adaptive_sampling = True; r.resolution_percentage = int(100 * scale); y.pixel_filter_type = 'BLACKMAN_HARRIS'; y.filter_width = 1.4; vl.cycles.denoising_store_passes = True
        r.filepath = f'{T}/{view}/{f:05d}.exr'; k.b.ops.render.render(write_still=True); t1 = time.time()
        keep = data(k); y.samples = 1; y.use_adaptive_sampling = False; r.resolution_percentage = 200; y.pixel_filter_type = 'BOX'; y.filter_width = .01; q.media_type = 'IMAGE'; q.file_format = 'OPEN_EXR'; q.color_mode = 'RGB'; q.color_depth = '32'; vl.cycles.denoising_store_passes = False
        r.filepath = f'{T}/{view}/{f:05d}_d.exr'; k.b.ops.render.render(write_still=True)
        for o, ms in keep.items():
            for s_, m in zip(k.D.objects[o].material_slots, ms): s_.material = m
        print(f'## {view} {f} light {t1 - t0:.0f} s data {time.time() - t1:.0f} s', flush=True)
def clean(view, fr):
    import OpenEXR; import steel_light as SL
    for f in fr:
        p = f'{T}/{view}/{f:05d}'; D = SL.layers(p + '.exr'); g = lambda n, k='RGB': np.dstack([D[n][c] for c in k]); nm = {n.split('.')[-1]: n for n in D}; alb, nrm = np.clip(g(nm['Denoising Albedo']), 0, 1), g(nm['Denoising Normal'], 'XYZ'); O = {}
        for l in LAMPS: O[l], O['m_' + l] = SL.pack(np.maximum(SL.oidn(np.nan_to_num(g(nm['Combined_' + l])), alb, nrm), 0)[..., ::-1])
        c = OpenEXR.File(p + '_d.exr').channels(); a = c['RGB'].pixels if 'RGB' in c else np.dstack([c[q].pixels for q in 'RGB']); O['id'] = np.round(a[..., 2]).astype(np.int8); O['uv'] = (np.clip(a[..., :2], 0, 1) * 65535 + .5).astype(np.uint16); np.savez_compressed(p + '.npz', **O); print(view, f, O['key'].shape, O['id'].shape, round(os.path.getsize(p + '.npz') / 1e6, 1), 'MB', flush=True)
# ---------------------------------------------------------------- for the edit
PENS = np.float32(((.050, .020, .012), (.012, .011, .010), (.150, .040, .012)))      # what is left of the paper under full ink, BGR: blue black, black, blue
_C = {}
def load(view, f):
    q = (view, f)
    if q not in _C:
        import steel_light as SL
        while len(_C) > 5: _C.pop(next(iter(_C)))
        z = np.load(f'{T}/{view}/{f:05d}.npz'); D = {k: (z[k].astype(np.float32) / 255) ** 2.4 * float(z['m_' + k]) for k in LAMPS}; D['id'] = z['id']; D['uv'] = z['uv'].astype(np.float32) / 65535; _C[q] = D
    return _C[q]
def tex(name, ppm):
    """a page picture at ppm pixels a metre"""
    q = ('tex', name, ppm)
    if q not in _T:
        import cv2; a = cv2.imread(f'{T}/ink/{name}.png', 0); w = (SW if name[:5] == 'sheet' else PW); s = min(1., ppm * w / a.shape[1]); _T[q] = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if name[:3] != 'pen' else cv2.INTER_NEAREST)
    return _T[q]
_T = {}
def ink(D, pages, ppm=4200, line=None):
    """pages = {number in the data: list of page pictures}; line = metres of the name in line 1 that are written -> factor on the light, at half the size of the data, and the place of the pen point on the page"""
    import cv2; I, UV = D['id'], D['uv']; h, w = I.shape; O = np.ones((h, w, 3), np.float32)
    for pid, names in pages.items():
        m = I == pid; ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
        if not len(ys): continue
        s = (slice(ys[0], ys[-1] + 1), slice(xs[0], xs[-1] + 1)); uv, ms = UV[s], m[s]
        u_ = 1 - uv[..., 0] if pid == 4 else uv[..., 0]
        for nm in names:
            a = tex(nm, ppm) if isinstance(nm, str) else nm; H, W = a.shape; mx, my = u_ * W - .5, (1 - uv[..., 1]) * H - .5; t = cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255 * ms
            if isinstance(nm, str) and nm[:4] == 'full': c = PENS[np.minimum(2, cv2.remap(tex('pen' + nm[4:], ppm), mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT))]
            else: c = PENS[0] if not isinstance(nm, str) else np.float32((.10, .085, .075)) if nm[:4] in ('rule', 'line') else np.float32((.035, .030, .030))
            O[s] *= 1 - t[..., None] * (1 - c)
    return cv2.resize(O, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
def written(q, ppm):
    """the left page with the first q metres of the name -> page picture, pen point (metres from the upper left corner)"""
    import cv2; x, y = cell(0); S = first(); A = np.zeros((int(.050 * PPM), int(PW * PPM)), np.uint8); at = draw(A, S, x + .0145, y, .00082, q); s = ppm / PPM; B = np.zeros((int(PH * ppm), int(PW * ppm)), np.uint8); a = cv2.resize(A, (B.shape[1], int(.050 * ppm)), interpolation=cv2.INTER_AREA); B[:len(a)] = a; return B, at
if __name__ == '__main__':
    fr = lambda s: [int(v) for p in s.split(',') for v in (range(int(p.split('-')[0]), int(p.split('-')[-1]) + 1))]; m = sys.argv[1]
    if m == 'ink': pages()
    elif m == 'render': scene(sys.argv[2], fr(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]))
    elif m == 'clean': clean(sys.argv[2], fr(sys.argv[3]))
    elif m == 'way': X, E = way(); print(*(f'{i}:{x:.3f}/{e:.3f}' for i, (x, e) in enumerate(zip(X, E))))
