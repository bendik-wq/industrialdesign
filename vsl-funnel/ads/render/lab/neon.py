"""Type and graphics in the look of the reference: wide squared capitals with a glow that lights him, glass cards, keys, bars. Vectors (skia, half float), sub-pixel motion, every piece placed by time. How-to: neon.md
A piece is a function f(tau, dur, ...) -> layer dict: rgba (premultiplied, BGRA), glow (light picture, lay it on with screen), light (240 x 135 x 3, linear light on what is around), z. All float32, BGR, 1080 x 1920, display-referred 0..1. Colours in the arguments are RGB 0..255."""
import functools, math, os
import cv2, numpy as np, skia, uharfbuzz as hb
W, H = 1080, 1920; FPS = 24000 / 1001
FONTS = os.path.dirname(os.path.abspath(__file__)) + '/../../remotion/public/fonts/'
FACE = dict(bold=('Boardroom-Bold.otf', None, .7), black=('Boardroom-Black.otf', None, .7), slant=('Boardroom-BlackSlant.otf', None, .7), boldslant=('Boardroom-BoldSlant.otf', None, .7),
    quiet=('Figtree-var.ttf', {'wght': 620}, .7), quietbold=('Figtree-var.ttf', {'wght': 760}, .7), ui=('Figtree-var.ttf', {'wght': 520}, .7), uilight=('Figtree-var.ttf', {'wght': 420}, .7), hand=('CoveredByYourGrace.ttf', None, .7))
CX, CY = 540, 1020                                                     # middle of the letters on his chest
# colour of a keyword: top, bottom, rim, what it throws as light
TONE = dict(red=((233, 50, 68), (198, 23, 42), (238, 92, 110), (255, 26, 44)), hot=((240, 6, 22), (226, 2, 16), (246, 70, 84), (255, 10, 26)),
    white=((255, 255, 255), (243, 242, 245), None, (255, 250, 255)), green=((92, 246, 132), (18, 196, 74), (170, 255, 190), (40, 255, 104)), yellow=((255, 232, 74), (236, 186, 8), (255, 246, 170), (255, 212, 30)),
    blue=((112, 206, 255), (22, 128, 246), (180, 230, 255), (40, 150, 255)), violet=((200, 140, 255), (118, 58, 244), (226, 190, 255), (142, 72, 255)), mint=((120, 255, 226), (20, 206, 164), (190, 255, 240), (40, 246, 196)))
cl = lambda x: min(1., max(0., x)); lerp = lambda a, b, p: a + (b - a) * p
def out3(x): return 1 - (1 - cl(x)) ** 3
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def lin(x): return np.where(x <= .04045, x / 12.92, ((np.maximum(x, 0) + .055) / 1.055) ** 2.4).astype(np.float32)
def enc(x): return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055).astype(np.float32)
# ---------------------------------------------------------------- letters
class _Pen:
    def __init__(s): s.p = skia.Path()
    def moveTo(s, p): s.p.moveTo(*p)
    def lineTo(s, p): s.p.lineTo(*p)
    def qCurveTo(s, *q):
        for i, a in enumerate(q[:-1]): b = q[i + 1]; e = b if i == len(q) - 2 else ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); s.p.quadTo(*a, *e)
    def curveTo(s, a, b, c): s.p.cubicTo(*a, *b, *c)
    def closePath(s): s.p.close()
    endPath = closePath
_FT = {}
def _font(face):
    if face not in _FT:
        fn, var, cap = FACE[face]; fc = hb.Face(hb.Blob.from_file_path(FONTS + fn)); f = hb.Font(fc)
        if var: f.set_variations(var)
        _FT[face] = (f, fc.upem, cap)
    return _FT[face]
@functools.lru_cache(4096)
def letters(s, face='bold', cap=100., track=0.):
    """-> ([(path, x, width)], full width) ; cap = height of the capitals in pixels, origin at the left end of the baseline"""
    if not s: return [], 0.
    f, upm, c = _font(face); k = cap / c / upm; b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(f, b, {'kern': True, 'liga': False}); r = []; x = 0.
    for g, p in zip(b.glyph_infos, b.glyph_positions):
        pen = _Pen(); f.draw_glyph_with_pen(g.codepoint, pen); q = skia.Path(); q.addPath(pen.p, skia.Matrix().setAll(k, 0, x + p.x_offset * k, 0, -k, -p.y_offset * k, 0, 0, 1)); r.append((q, x, p.x_advance * k)); x += p.x_advance * k + track * cap / 100
    return r, x - track * cap / 100
@functools.lru_cache(4096)
def word(s, face='bold', cap=100., track=0.):
    """-> (path with the ink starting at x = 0, ink width)"""
    p = skia.Path(); [p.addPath(q, 0, 0) for q, _, _ in letters(s, face, cap, track)[0]]; b = p.computeTightBounds(); o = skia.Path(); o.addPath(p, -b.left(), 0); return o, b.width()
def fit(s, face, width, track=0.): return width / word(s, face, 100., track)[1] * 100
# ---------------------------------------------------------------- drawing
def col(c, a=1.): return skia.Color4f(c[0] / 255, c[1] / 255, c[2] / 255, cl(a))
def paint(c=(255, 255, 255), a=1., stroke=None, blur=0., shader=None, mode=None):
    p = skia.Paint(AntiAlias=True); p.setColor4f(col(c, a))
    if stroke is not None: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur > 0: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if shader is not None: p.setShader(shader); p.setAlphaf(cl(a))
    if mode is not None: p.setBlendMode(mode)
    return p
def grad(p0, p1, stops): return skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [skia.Color(int(c[0]), int(c[1]), int(c[2]), int(round(255 * cl(a)))) for _, c, a in stops], [q for q, *_ in stops])
def spot(x, y, r, stops): return skia.GradientShader.MakeRadial(skia.Point(x, y), r, [skia.Color(int(c[0]), int(c[1]), int(c[2]), int(round(255 * cl(a)))) for _, c, a in stops], [q for q, *_ in stops])
def rrect(x, y, w, h, r): return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
class Sheet:
    """a crop of the frame (x0..x1, y0..y1 in final pixels, may reach over the edge) to draw on"""
    def __init__(s, box):
        s.x0, s.y0 = int(math.floor(box[0] / 8) * 8), int(math.floor(box[1] / 8) * 8); s.w, s.h = int(math.ceil((box[2] - s.x0) / 8) * 8), int(math.ceil((box[3] - s.y0) / 8) * 8)
        s.info = skia.ImageInfo.Make(s.w, s.h, skia.kRGBA_F16_ColorType, skia.kPremul_AlphaType); s.sf = skia.Surface.MakeRaster(s.info); s.cv = s.sf.getCanvas(); s.cv.clear(skia.Color4f(0, 0, 0, 0)); s.cv.translate(-s.x0, -s.y0)
    def pix(s): a = np.zeros((s.h, s.w, 4), np.float16); s.sf.readPixels(s.info, a, s.w * 8, 0, 0); return cv2.cvtColor(a.astype(np.float32), cv2.COLOR_RGBA2BGRA)
# ---------------------------------------------------------------- light
# measured on the stills, see neon.md: blur radius in pixels, share of the letters' own (linear) light
BLOOM = ((4, .030), (11, .030), (28, .034), (62, .040)); SPILL = ((60, .55), (150, .45))
def _soft(e, s):
    """wide blurs on a smaller picture, same result"""
    if s > 8: k = 2 if s < 16 else 4; q = cv2.resize(e, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / k), (e.shape[1], e.shape[0]), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(e, (0, 0), s)
def shine(emit, x0, y0, power=1., wide=1., spill=1., drop=46):
    """emit: linear light of the piece (h, w, 3) -> (glow picture 1920 x 1080, light map 240 x 135)"""
    pad = 256; h, w = emit.shape[:2]; q = cv2.resize(emit, (w // 4, h // 4), interpolation=cv2.INTER_AREA); q = cv2.copyMakeBorder(q, pad // 4, pad // 4, pad // 4, pad // 4, cv2.BORDER_CONSTANT); acc = np.zeros_like(q)
    for s, a in BLOOM: acc += _soft(q, s * (wide if s > 20 else 1) / 4) * a * power
    g = cv2.resize(enc(acc), None, fx=4, fy=4, interpolation=cv2.INTER_LINEAR); G = np.zeros((H, W, 3), np.float32); _paste(G, g, x0 - pad, y0 - pad)
    # the map for the shirt: 1/8, wide, thrown a little downwards
    m = np.zeros((H // 8 + 80, W // 8 + 80, 3), np.float32); _paste(m, cv2.resize(emit, (w // 8, h // 8), interpolation=cv2.INTER_AREA), x0 // 8 + 40, y0 // 8 + 40 + drop // 8); L = sum(_soft(m, s / 8) * a for s, a in SPILL)[40:-40, 40:-40] * spill
    return G, L.astype(np.float32)
def _paste(dst, src, x, y):
    h, w = src.shape[:2]; X0, Y0, X1, Y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if X1 > X0 and Y1 > Y0: dst[Y0:Y1, X0:X1] = src[Y0 - y:Y1 - y, X0 - x:X1 - x]
    return X0, Y0, X1, Y1
# ---------------------------------------------------------------- coming and going
def smear(q, p, amp=210, side=-1):
    """horizontal pixel smear: thin rows, each pulled out to one side by its own length, shorter and thinner every frame. p 0..1, sharp at 1"""
    k = (1 - p) ** 2.2; h, w = q.shape[:2]; b = 12 if p < .3 else 8 if p < .55 else 4; y = np.arange(h) // b; n = int(y[-1]) + 1; rng = np.random.RandomState(7); a = np.where(np.arange(n) % 2 == 0, 1., .30) * (.55 + .45 * rng.rand(n)); L = np.maximum(1., a * amp * k)[y]
    if b > 4: s = cv2.resize(q, (w, max(1, h // b)), interpolation=cv2.INTER_AREA); q = lerp(q, cv2.resize(s, (w, h), interpolation=cv2.INTER_NEAREST), cl(1.5 * k))
    c = np.zeros((h, w + 1, 4), np.float32); np.cumsum(q, 1, out=c[:, 1:]); x = np.arange(w)[None]; lo = np.zeros((h, 1)) - (L[:, None] * .06); hi = L[:, None] * 1. ; lo, hi = (lo, hi) if side < 0 else (-hi, -lo)
    def at(t): t = np.clip(t, 0, w); i = np.minimum(t.astype(np.int32), w - 1); f = (t - i)[..., None].astype(np.float32); r = np.arange(h)[:, None]; return c[r, i] * (1 - f) + c[r, i + 1] * f
    d = (hi - lo); s = (at(x + hi + (d < 1) * (1 - d)) - at(x + lo)) / np.maximum(d, 1)[..., None].astype(np.float32)
    return s * min(1., .55 + p)
def mosaic(q, p, big=30):
    """big blocks that resolve: 30, 20, 13, 8, 5, 3 pixels"""
    b = big * (1 - p) ** 1.5; b = int(round(max(2, b))); h, w = q.shape[:2]; H2, W2 = -(-h // b) * b, -(-w // b) * b; s = cv2.copyMakeBorder(q, 0, H2 - h, 0, W2 - w, cv2.BORDER_CONSTANT); s = cv2.resize(cv2.resize(s, (W2 // b, H2 // b), interpolation=cv2.INTER_AREA), (W2, H2), interpolation=cv2.INTER_NEAREST)[:h, :w]; return s * min(1., .45 + p)
def hblur(q, L):
    """true motion blur of a sideways move by L pixels"""
    L = abs(L)
    if L < .6: return q
    n = int(math.ceil(L)) | 1; k = np.ones(n, np.float32)
    if n > 1: k[0] = k[-1] = max(0., (L - (n - 2)) / 2)
    return cv2.filter2D(q, -1, (k / k.sum())[None], borderType=cv2.BORDER_CONSTANT)
def alive(tau, dur, amp=1.):
    """what a piece does while it stands: 1 to 2 px of float, 1.5 % growth -> dx, dy, scale"""
    return .9 * amp * math.sin(2 * math.pi * tau / 4.3 + .8), 1.5 * amp * math.sin(2 * math.pi * tau / 3.1), 1 + .015 * amp * cl(tau / max(dur, .01))
IN = dict(smear=6, mosaic=6, drift=8, letters=9, fade=5, cut=0); OUT = dict(smear=4, mosaic=4, drift=4, fade=4, cut=0)
def piece(tau, dur, box, ink, emit=None, inn='smear', out='smear', nin=None, nout=None, power=1., wide=1., spill=1., z='front', amp=1., side=-1, centre=None, sh=None, keep=0., pulse=1.):
    """the one way everything here reaches the frame. ink(cv, tau, f, n) draws the piece, emit(cv, ...) draws only what shines (default: the ink). box = the area it needs, standing still"""
    f = tau * FPS + 1e-4; left = (dur - tau) * FPS - 1e-4; ni = IN[inn] if nin is None else nin; no = OUT[out] if nout is None else nout
    pin = 1. if f >= ni else (math.floor(f) + .6) / ni; po = 1. if left > no else (math.ceil(left) - .4) / no; po = max(0., po)
    moving = pin < 1 or po < 1; px = 340 if moving and ((pin < 1 and inn in ('smear', 'drift')) or (po < 1 and out in ('smear', 'drift'))) else 16
    B = (max(-240, box[0] - px), box[1] - 28, min(W + 240, box[2] + px), box[3] + 28); dx, dy, s = alive(tau, dur, amp); cx, cy = centre or ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2); mv = 0.
    if pin < 1 and inn == 'drift': g = lambda q: -side * 190 * (1 - cl(q)) ** 3; dx += g(pin); mv = abs(g(pin + .25 / ni) - g(pin - .25 / ni))
    if po < 1 and out == 'drift': g = lambda q: side * 150 * (1 - cl(q)) ** 2; dx += g(po); mv = abs(g(po + .25 / no) - g(po - .25 / no))
    def sheet(d): S = Sheet(B); S.cv.translate(cx + dx, cy + dy); S.cv.scale(s, s); S.cv.translate(-cx, -cy); d(S.cv); return S
    S = sheet(lambda cv: ink(cv, tau, f, ni)); q = S.pix(); e = q if emit is None else sheet(lambda cv: emit(cv, tau, f, ni)).pix(); same = e is q
    def fx(q):
        if pin < 1:
            if inn == 'smear': q = smear(q, pin, side=side)
            elif inn == 'mosaic': q = mosaic(q, pin)
            elif inn == 'drift': q = hblur(q, mv * 1.0) * min(1., .25 + 1.1 * pin); g = 15 * (1 - pin) ** 2; q = cv2.GaussianBlur(q, (0, 0), g) if g > .4 else q
            elif inn == 'fade': g = 9 * (1 - pin) ** 1.5; q = cv2.GaussianBlur(q, (0, 0), g) * ease(pin) if g > .3 else q * ease(pin)
        if po < 1:
            if out == 'smear': q = smear(q, po, 220, -side) * ease(po * 1.15)
            elif out == 'mosaic': q = mosaic(q, po, 22) * ease(po * 1.2)
            elif out == 'drift': q = hblur(q, mv) * ease(po); q = cv2.GaussianBlur(q, (0, 0), 1 + 9 * (1 - po))
            elif out == 'fade': q = cv2.GaussianBlur(q, (0, 0), .5 + 7 * (1 - po)) * ease(po)
        return q
    if moving: q = fx(q); e = q if same else fx(e)
    shadow = None
    if sh and sh[0] > 0: a = q[..., 3]; k = cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); k = cv2.GaussianBlur(np.pad(k, 24), (0, 0), sh[1] / 4); shadow = cv2.resize(k, None, fx=4, fy=4, interpolation=cv2.INTER_LINEAR)
    a = e[..., 3:4]; E = lin(np.clip(e[..., :3] / np.maximum(a, 1e-4), 0, 1.2)) * a * pulse; G, L = shine(E, S.x0, S.y0, power, wide, spill)
    R = np.zeros((H, W, 4), np.float32)
    if shadow is not None: _paste(R[..., 3], np.clip(shadow, 0, 1) * sh[0], S.x0 - 96, S.y0 - 96 + sh[2])
    X0, Y0, X1, Y1 = max(0, S.x0), max(0, S.y0), min(W, S.x0 + S.w), min(H, S.y0 + S.h); r = q[Y0 - S.y0:Y1 - S.y0, X0 - S.x0:X1 - S.x0]; t = R[Y0:Y1, X0:X1]; t *= 1 - r[..., 3:4]; t += r; G[Y0:Y1, X0:X1] *= 1 - r[..., 3:4] * (1 - keep)
    p = 96 if shadow is not None else 0; return dict(rgba=R, glow=G, light=L, z=z, box=(max(0, X0 - p), max(0, Y0 - p), min(W, X1 + p), min(H, Y1 + p)))
# ---------------------------------------------------------------- words
def _ink(cv, path, x, y, cap, tone, a=1., sheen=None, rim=2.2, w=None, up=1.):
    """letters: gradient light to deep, a thin light edge inside, a soft light that wanders over them (sheen = place 0..1)"""
    c0, c1, edge, _ = TONE[tone] if isinstance(tone, str) else tone; cv.save(); cv.translate(x, y); cv.drawPath(path, paint(a=a, shader=grad((0, -cap), (0, 0), [(0, c0, 1), (1, c1, 1)])))
    if sheen is not None and edge: q = w * lerp(-.35, 1.35, sheen); cv.drawPath(path, paint(a=a, shader=grad((q - w * .30, -cap), (q + w * .30, 0), [(0, edge, 0), (.5, tuple(lerp(v, u, .35) for v, u in zip(edge, c0)), .62), (1, edge, 0)])))
    if rim and edge: cv.save(); cv.clipPath(path, skia.ClipOp.kIntersect, True); cv.drawPath(path, paint(a=.80 * a, stroke=2 * rim, shader=grad((0, -cap), (0, 0), [(0, edge, 1), (1, edge, .72)]))); cv.restore()
    cv.restore()
def _lines(rows, tau, dur, inn, sheen, hotpower=1.):
    """rows = [(text, face, cap, x, baseline, tone, track)] -> ink(cv, tau, f, n)"""
    def ink(cv, tau, f, n):
        g = cl(tau / max(dur, .01)); total = sum(len(r[0]) for r in rows); k = 0
        for s, face, cap, x, y, tone, tr in rows:
            path, w = word(s, face, cap, tr)
            if inn == 'letters' and f < n + 1:
                ls, _ = letters(s, face, cap, tr); b0 = min([p.computeTightBounds().left() for p, _, _ in ls if not p.isEmpty()] or [0])
                for i, (p, _, _) in enumerate(ls): t0 = (k + i) / max(1, total) * (n - 2); q = cl((math.floor(f) + 1 - t0) / 2.2); q > 0 and _ink(cv, p, x - b0, y, cap, tone, a=ease(q), rim=2.2)
            else: _ink(cv, path, x, y, cap, tone, sheen=(sheen + g * .55) if sheen is not None else None, rim=min(2.2, cap * .024), w=w)
            k += len(s)
    return ink
def title(tau, dur, top, bottom, tone='red', hot=0, width=880, cx=CX, cy=CY, gap=14, inn='smear', out='smear', face='bold', justify=True, caps=(112, 112), sheen=.08, power=1., spill=1., shadow=.30, z='front', **kw):
    """two lines set to one width: hot = 0 colours the upper line, 1 the lower one. cy = middle of the block"""
    t = [str(top).upper(), str(bottom).upper()]; c = [min(caps[i], fit(t[i], face, width)) for i in (0, 1)]; w = [word(t[i], face, c[i])[1] for i in (0, 1)]; h = c[0] + gap + c[1]; y0 = cy - h / 2; tn = [tone if i == hot else 'white' for i in (0, 1)]
    rows = [(t[0], face, c[0], cx - w[0] / 2, y0 + c[0], tn[0], 0.), (t[1], face, c[1], cx - w[1] / 2, y0 + h, tn[1], 0.)]
    return piece(tau, dur, (cx - max(w) / 2, y0, cx + max(w) / 2, y0 + h), _lines(rows, tau, dur, inn, sheen), inn=inn, out=out, power=power, spill=spill, z=z, sh=(shadow, 14, 8), **kw)
def caption(tau, dur, text, tone='white', key=None, cap=84, width=900, cx=CX, cy=CY, lead=.15, face='bold', inn='smear', out='smear', sheen=.08, power=1., spill=1., shadow=.38, z='front', **kw):
    """one to three words, '|' breaks the line. key = the word or line in the message colour `tone` (without it everything takes `tone`)"""
    L = str(text).upper().split('|'); key = key and str(key).upper(); cap = min([cap] + [fit(s, face, width) for s in L]); lead = max(8, cap * lead); h = len(L) * cap + (len(L) - 1) * lead; y = cy - h / 2 + cap; rows = []; wd = 0
    for s in L:
        w = word(s, face, cap)[1]; x = cx - w / 2; wd = max(wd, w)
        if key and key in s and key != s:
            a, b = s.index(key), s.index(key) + len(key); ls, _ = letters(s, face, cap); off = min(p.computeTightBounds().left() for p, _, _ in ls if not p.isEmpty())
            for u, v, tn in ((0, a, 'white'), (a, b, tone), (b, len(s), 'white')):
                if s[u:v].strip(): q = s[u:v]; q0 = u + len(q) - len(q.lstrip()); rows.append((q.strip(), face, cap, x + ls[q0][0].computeTightBounds().left() - off, y, tn, 0.))
        else: rows.append((s, face, cap, x, y, tone if key is None or key == s else 'white', 0.))
        y += cap + lead
    return piece(tau, dur, (cx - wd / 2, cy - h / 2, cx + wd / 2, cy + h / 2), _lines(rows, tau, dur, inn, sheen), inn=inn, out=out, power=power, spill=spill, z=z, sh=(shadow, 14, 8), **kw)
def quiet(tau, dur, text, key=None, tone='white', cap=76, width=880, cx=CX, cy=CY, face='quiet', inn='drift', out='fade', lead=.52, power=.8, spill=.7, shadow=.38, z='front', **kw):
    """the quiet words: round sans, lower case as written, '|' breaks the line, `key` is set bolder (and in `tone`)"""
    L = str(text).split('|'); cap = min([cap] + [fit(s, face, width) for s in L]); st = cap * (1 + lead); h = cap + st * (len(L) - 1); y = cy - h / 2 + cap; rows = []; wd = 0
    for s in L:
        if key and key in s:
            a = s.index(key); parts = [(s[:a], face, 'white'), (key, 'quietbold', tone), (s[a + len(key):], face, 'white')]; adv = [letters(q, f_, cap)[1] if q else 0 for q, f_, _ in parts]; x = cx - sum(adv) / 2; wd = max(wd, sum(adv))
            for (q, f_, tn), w in zip(parts, adv): q.strip() and rows.append((q.strip(), f_, cap, x + letters(q[:len(q) - len(q.lstrip())], f_, cap)[1] + cap * .06, y, tn, 0.)); x += w
        else: w = word(s, face, cap)[1]; wd = max(wd, w); rows.append((s, face, cap, cx - w / 2, y, tone if key is None else 'white', 0.))
        y += st
    return piece(tau, dur, (cx - wd / 2 - 8, cy - h / 2 - cap * .3, cx + wd / 2 + 8, cy + h / 2 + cap * .4), _lines(rows, tau, dur, inn, None), inn=inn, out=out, power=power, spill=spill, z=z, sh=(shadow, 14, 8), **kw)
def hand(tau, dur, text, tone='white', cap=92, inn='letters', out='fade', lead=.35, power=.9, **kw): """the handwritten word"""; return quiet(tau, dur, text, None, tone, cap, face='hand', inn=inn, out=out, lead=lead, power=power, **kw)
# ---------------------------------------------------------------- placing by time, laying together
def at(T, plan):
    """plan = [(t0, t1, fn, args)], args a dict, a tuple, or (tuple, dict). -> list of layers that stand at T (seconds)"""
    r = []
    for t0, t1, fn, args in plan:
        if t0 - 1e-6 <= T < t1 - 1e-6:
            a, k = ((), args) if isinstance(args, dict) else args if len(args) == 2 and isinstance(args[0], (tuple, list)) and isinstance(args[1], dict) else (args, {})
            q = (globals()[fn] if isinstance(fn, str) else fn)(T - t0, t1 - t0, *a, **k); r += q if isinstance(q, list) else [q]
    return r
def comp(bg, layers, cloth=.16):
    """how the layers are meant to be laid down (a stage may do better: only on shirt and table). bg float BGR 0..1"""
    out = bg.copy()
    for l in layers:
        m = cv2.resize(l['light'], (W, H), interpolation=cv2.INTER_CUBIC); q = lin(out); out = enc(q * (1 + 1.2 * m) + cloth * m * .35 * (1 - q)); out = out + l['glow'] * (1 - out); a = l['rgba']; out = out * (1 - a[..., 3:4]) + a[..., :3]
    return np.clip(out, 0, 1)
