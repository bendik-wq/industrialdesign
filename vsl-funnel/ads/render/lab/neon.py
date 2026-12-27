"""Type and graphics in the look of the reference: wide squared capitals with a glow that lights him, glass cards, keys, bars. Vectors (skia, half float), sub-pixel motion, every piece placed by time. How-to: neon.md
A piece is a function f(tau, dur, ...) -> layer dict: rgba (premultiplied, BGRA), glow (light picture, lay it on with screen), light (240 x 135 x 3, linear light on what is around), z. All float32, BGR, 1080 x 1920, display-referred 0..1. Colours in the arguments are RGB 0..255."""
import functools, math, os
import cv2, numpy as np, skia, uharfbuzz as hb
W, H = 1080, 1920; FPS = 24000 / 1001; Q = int(os.environ.get('OUT', 1)); OW, OH = W * Q, H * Q      # everything is written in the pixels of a 1080 x 1920 frame; OUT=2 draws the same at 2160 x 3840 (true vectors, not enlarged). light maps stay 135 x 240
FONTS = os.path.dirname(os.path.abspath(__file__)) + '/../../remotion/public/fonts/'
FACE = dict(bold=('Boardroom-Bold.otf', None, .7), black=('Boardroom-Black.otf', None, .7), slant=('Boardroom-BlackSlant.otf', None, .7), boldslant=('Boardroom-BoldSlant.otf', None, .7),
    quiet=('Figtree-var.ttf', {'wght': 660}, .7), quietbold=('Figtree-var.ttf', {'wght': 760}, .7), ui=('Figtree-var.ttf', {'wght': 520}, .7), uilight=('Figtree-var.ttf', {'wght': 420}, .7), hand=('AnnieUseYourTelescope.ttf', None, .74, .048))      # 4th value: made bolder by this share of the capitals, all round
FACE.update(claim=('StudyClaimL.ttf', None, .710), claims=('StudyClaimS.ttf', None, .710), claimh=('StudyClaimH.ttf', None, .710), caption=('StudyCaption.ttf', None, .729), written=('StudyWritten.ttf', None, .7615), text=('StudyText.ttf', None, .7615), textbold=('StudyTextBold.ttf', None, .7615))      # the study look (study.py): cuts of Roboto Serif, Mona Sans, Libre Caslon Text
FEAT = {k: {'lnum': True} for k in ('claim', 'claims', 'claimh', 'caption', 'written', 'text', 'textbold')}                                 # figures as high as capitals
CX, CY = 540, 1020                                                     # middle of the letters on his chest
# colour of a keyword: top, bottom, rim, what it throws as light
TONE = dict(red=((233, 50, 68), (198, 23, 42), (238, 92, 110), (255, 26, 44)), hot=((238, 4, 20), (228, 2, 16), (244, 84, 98), (255, 10, 26)),
    white=((255, 255, 255), (250, 249, 251), None, (255, 250, 255)), green=((92, 246, 132), (18, 196, 74), (170, 255, 190), (40, 255, 104)), yellow=((255, 242, 70), (246, 212, 16), (255, 250, 180), (255, 222, 24)),
    blue=((112, 206, 255), (22, 128, 246), (180, 230, 255), (40, 150, 255)), violet=((206, 146, 255), (124, 62, 246), (226, 190, 255), (142, 72, 255)), mint=((120, 255, 226), (20, 206, 164), (190, 255, 240), (40, 246, 196)))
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
        fn, var, cap = FACE[face][:3]; fc = hb.Face(hb.Blob.from_file_path(FONTS + fn)); f = hb.Font(fc)
        if var: f.set_variations(var)
        _FT[face] = (f, fc.upem, cap)
    return _FT[face]
def _fat(q, d):
    if q.isEmpty(): return q
    p = skia.Paint(); p.setStyle(skia.Paint.kStrokeAndFill_Style); p.setStrokeWidth(d); p.setStrokeJoin(skia.Paint.kRound_Join); S = 64.; b = skia.Path(q); b.transform(skia.Matrix.Scale(S, S)); p.setStrokeWidth(d * S); o = skia.Path(); p.getFillPath(b, o); o = skia.Simplify(o) or o; w = skia.AsWinding(o) or o; w.transform(skia.Matrix.Scale(1 / S, 1 / S)); return w
@functools.lru_cache(4096)
def letters(s, face='bold', cap=100., track=0.):
    """-> ([(path, x, width)], full width) ; cap = height of the capitals in pixels, origin at the left end of the baseline"""
    if not s: return [], 0.
    f, upm, c = _font(face); k = cap / c / upm; b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(f, b, {'kern': True, 'liga': False, **FEAT.get(face, {})}); r = []; x = 0.
    for g, p in zip(b.glyph_infos, b.glyph_positions):
        sp = .62 if face == 'hand' and s[g.cluster] == ' ' else 1.; pen = _Pen(); f.draw_glyph_with_pen(g.codepoint, pen); q = skia.Path(); q.addPath(pen.p, skia.Matrix().setAll(k, 0, x + p.x_offset * k, 0, -k, -p.y_offset * k, 0, 0, 1)); r.append((_fat(q, FACE[face][3] * cap) if len(FACE[face]) > 3 else q, x, p.x_advance * k * sp)); x += p.x_advance * k * sp + track * cap / 100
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
VIEW = None                                                           # a similarity (3 x 3, frame pixels) laid over everything that is drawn: words that belong to a paper which lies askew or comes closer
class Sheet:
    """a crop of the frame (x0..x1, y0..y1 in final pixels, may reach over the edge) to draw on"""
    def __init__(s, box):
        s.x0, s.y0 = int(math.floor(box[0] / 8) * 8), int(math.floor(box[1] / 8) * 8); s.w, s.h = int(math.ceil((box[2] - s.x0) / 8) * 8), int(math.ceil((box[3] - s.y0) / 8) * 8)
        s.info = skia.ImageInfo.Make(s.w * Q, s.h * Q, skia.kRGBA_F16_ColorType, skia.kPremul_AlphaType); s.sf = skia.Surface.MakeRaster(s.info); s.cv = s.sf.getCanvas(); s.cv.clear(skia.Color4f(0, 0, 0, 0)); s.cv.scale(Q, Q); s.cv.translate(-s.x0, -s.y0); VIEW is not None and s.cv.concat(skia.Matrix(np.float32(VIEW)))
    def pix(s): a = np.zeros((s.h * Q, s.w * Q, 4), np.float16); s.sf.readPixels(s.info, a, s.w * Q * 8, 0, 0); return cv2.cvtColor(a.astype(np.float32), cv2.COLOR_RGBA2BGRA)
# ---------------------------------------------------------------- light
# measured on the stills, see neon.md: blur radius in pixels, share of the letters' own (linear) light
BLOOM = ((3.5, .030), (9, .022), (15, .030), (29, .052), (58, .026)); SPILL = ((60, .45), (150, .40))
def _soft(e, s):
    """wide blurs on a smaller picture, same result"""
    if s > 8: k = 2 if s < 16 else 4; q = cv2.resize(e, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / k), (e.shape[1], e.shape[0]), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(e, (0, 0), s)
def shine(emit, x0, y0, power=1., wide=1., spill=1., drop=46):
    """emit: linear light of the piece (h, w, 3) -> (glow picture 1920 x 1080, light map 240 x 135)"""
    pad = 256; h, w = emit.shape[0] // Q, emit.shape[1] // Q; q = cv2.resize(emit, (w // 4, h // 4), interpolation=cv2.INTER_AREA); q = cv2.copyMakeBorder(q, pad // 4, pad // 4, pad // 4, pad // 4, cv2.BORDER_CONSTANT); acc = np.zeros_like(q)
    for s, a in BLOOM: acc += _soft(q, s * (wide if s > 20 else 1) / 4) * a * power
    g = cv2.resize(enc(acc), None, fx=4 * Q, fy=4 * Q, interpolation=cv2.INTER_LINEAR if Q == 1 else cv2.INTER_CUBIC); G = np.zeros((OH, OW, 3), np.float32); _paste(G, g, (x0 - pad) * Q, (y0 - pad) * Q)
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
    k = (1 - p) ** 2.2; h, w = q.shape[:2]; b = (12 if p < .3 else 8 if p < .55 else 4) * Q; amp *= Q; y = np.arange(h) // b; n = int(y[-1]) + 1; rng = np.random.RandomState(7); a = np.where(np.arange(n) % 2 == 0, 1., .30) * (.55 + .45 * rng.rand(n)); L = np.maximum(1., a * amp * k)[y]
    if b > 4 * Q: s = cv2.resize(q, (w, max(1, h // b)), interpolation=cv2.INTER_AREA); q = lerp(q, cv2.resize(s, (w, h), interpolation=cv2.INTER_NEAREST), cl(1.5 * k))
    c = np.zeros((h, w + 1, 4), np.float32); np.cumsum(q, 1, out=c[:, 1:]); x = np.arange(w)[None]; lo = np.zeros((h, 1)) - (L[:, None] * .06); hi = L[:, None] * 1. ; lo, hi = (lo, hi) if side < 0 else (-hi, -lo)
    yy = np.repeat(np.arange(h, dtype=np.float32)[:, None], w, 1)
    def at(t): return cv2.remap(c, np.clip(t, 0, w).astype(np.float32), yy, cv2.INTER_LINEAR)
    d = (hi - lo); s = (at(x + hi + (d < 1) * (1 - d)) - at(x + lo)) / np.maximum(d, 1)[..., None].astype(np.float32)
    return s * min(1., .55 + p)
def mosaic(q, p, big=30):
    """big blocks that resolve: 30, 20, 13, 8, 5, 3 pixels"""
    b = big * (1 - p) ** 1.5; b = int(round(max(2, b))) * Q; h, w = q.shape[:2]; H2, W2 = -(-h // b) * b, -(-w // b) * b; s = cv2.copyMakeBorder(q, 0, H2 - h, 0, W2 - w, cv2.BORDER_CONSTANT); s = cv2.resize(cv2.resize(s, (W2 // b, H2 // b), interpolation=cv2.INTER_AREA), (W2, H2), interpolation=cv2.INTER_NEAREST)[:h, :w]; return s * min(1., .45 + p)
def hblur(q, L):
    """true motion blur of a sideways move by L pixels"""
    L = abs(L) * Q
    if L < .6: return q
    n = int(math.ceil(L)) | 1; k = np.ones(n, np.float32)
    if n > 1: k[0] = k[-1] = max(0., (L - (n - 2)) / 2)
    return cv2.filter2D(q, -1, (k / k.sum())[None], borderType=cv2.BORDER_CONSTANT)
def alive(tau, dur, amp=1.):
    """what a piece does while it stands: 1 to 2 px of float, 1.5 % growth -> dx, dy, scale"""
    return .9 * amp * math.sin(2 * math.pi * tau / 4.3 + .8), 1.5 * amp * math.sin(2 * math.pi * tau / 3.1), 1 + .015 * amp * cl(tau / max(dur, .01))
IN = dict(smear=6, mosaic=6, drift=8, letters=9, fade=5, press=5, cut=0); OUT = dict(smear=4, mosaic=4, drift=4, fade=4, cut=0)
def piece(tau, dur, box, ink, emit=None, inn='smear', out='smear', nin=None, nout=None, power=1., wide=1., spill=1., z='front', amp=1., side=-1, centre=None, sh=None, keep=0., pulse=1., tilt=0.):
    """the one way everything here reaches the frame. ink(cv, tau, f, n) draws the piece, emit(cv, ...) draws only what shines (default: the ink). box = the area it needs, standing still"""
    f = tau * FPS + 1e-4; left = (dur - tau) * FPS - 1e-4; ni = IN[inn] if nin is None else nin; no = OUT[out] if nout is None else nout
    if ni + no > .6 * dur * FPS and inn != 'letters': q = .6 * dur * FPS / (ni + no); ni, no = max(2, round(ni * q)) if ni else 0, max(2, round(no * q)) if no else 0      # a short word: shorter ways, so that it stands long enough to be read
    pin = 1. if f >= ni else (math.floor(f) + .6) / ni; po = 1. if left > no else (math.ceil(left) - .1) / no; po = max(0., po)
    moving = pin < 1 or po < 1; px = 340 if moving and ((pin < 1 and inn in ('smear', 'drift', 'press')) or (po < 1 and out in ('smear', 'drift'))) else 16
    pv = 90 if pin < 1 and inn == 'press' else 0
    if VIEW is not None: c_ = [VIEW @ np.array([x, y, 1.]) for x in (box[0], box[2]) for y in (box[1], box[3])]; B = (min(q[0] for q in c_), min(q[1] for q in c_), max(q[0] for q in c_), max(q[1] for q in c_))
    else: B = box
    B = (max(-240, B[0] - px), B[1] - 28 - pv, min(W + 240, B[2] + px), B[3] + 28 + pv); dx, dy, s = alive(tau, dur, amp); cx, cy = centre or ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2); mv = 0.
    if pin < 1 and inn == 'drift': g = lambda q: -side * 190 * (1 - cl(q)) ** 3; dx += g(pin); mv = abs(g(pin + .25 / ni) - g(pin - .25 / ni))
    if po < 1 and out == 'drift': g = lambda q: side * 150 * (1 - cl(q)) ** 2; dx += g(po); mv = abs(g(po + .25 / no) - g(po - .25 / no))
    def sheet(d, m=1.): S = Sheet(B); S.cv.translate(cx + dx, cy + dy); S.cv.scale(s * m, s * m); S.cv.rotate(tilt); S.cv.translate(-cx, -cy); d(S.cv); return S
    if pin < 1 and inn == 'press':                                      # comes from the front, blurred along its way, stands still at once
        big = lambda v: 1 + .42 * (1 - cl(v)) ** 2.6; us = [pin + (i / 4 - .5) * .5 / ni for i in range(5)]; mean = lambda d: sum(sheet(d, big(u)).pix() for u in us) / 5 * cl(.35 + .75 * pin)
        S = Sheet(B); q = mean(lambda cv: ink(cv, tau, f, ni)); e = q if emit is None else mean(lambda cv: emit(cv, tau, f, ni))
    else: S = sheet(lambda cv: ink(cv, tau, f, ni)); q = S.pix(); e = q if emit is None else sheet(lambda cv: emit(cv, tau, f, ni)).pix()
    same = e is q
    def fx(q):
        if pin < 1:
            if inn == 'smear': q = smear(q, pin, side=side)
            elif inn == 'mosaic': q = mosaic(q, pin)
            elif inn == 'drift': q = hblur(q, mv * 1.0) * min(1., .25 + 1.1 * pin); g = 15 * (1 - pin) ** 2; q = cv2.GaussianBlur(q, (0, 0), g * Q) if g > .4 else q
            elif inn == 'fade': g = 9 * (1 - pin) ** 1.5; q = cv2.GaussianBlur(q, (0, 0), g * Q) * ease(pin) if g > .3 else q * ease(pin)
        if po < 1:
            if out == 'smear': q = smear(q, po, 220, -side) * ease(po * 1.15)
            elif out == 'mosaic': q = mosaic(q, po, 22) * ease(po * 1.2)
            elif out == 'drift': q = hblur(q, mv) * ease(po); q = cv2.GaussianBlur(q, (0, 0), Q * (1 + 9 * (1 - po)))
            elif out == 'fade': q = cv2.GaussianBlur(q, (0, 0), Q * (.5 + 7 * (1 - po))) * ease(po)
        return q
    if moving: q = fx(q); e = q if same else fx(e)
    shadow = None
    if sh and sh[0] > 0: a = q[..., 3]; k = cv2.resize(a, None, fx=.25 / Q, fy=.25 / Q, interpolation=cv2.INTER_AREA); k = cv2.GaussianBlur(np.pad(k, 24), (0, 0), sh[1] / 4); shadow = cv2.resize(k, None, fx=4 * Q, fy=4 * Q, interpolation=cv2.INTER_LINEAR)
    a = e[..., 3:4]; E = lin(np.clip(e[..., :3] / np.maximum(a, 1e-4), 0, 1.2)); mx = E.max(2); E *= (1 + 1.15 * (mx - E.min(2)) / np.maximum(mx, 1e-3))[..., None] * a * pulse; G, L = shine(E, S.x0, S.y0, power, wide, spill)
    R = np.zeros((OH, OW, 4), np.float32)
    if shadow is not None: _paste(R[..., 3], np.clip(shadow, 0, 1) * sh[0], (S.x0 - 96) * Q, (S.y0 - 96 + sh[2]) * Q)
    X0, Y0, X1, Y1 = max(0, S.x0), max(0, S.y0), min(W, S.x0 + S.w), min(H, S.y0 + S.h); r = q[(Y0 - S.y0) * Q:(Y1 - S.y0) * Q, (X0 - S.x0) * Q:(X1 - S.x0) * Q]; t = R[Y0 * Q:Y1 * Q, X0 * Q:X1 * Q]; t *= 1 - r[..., 3:4]; t += r; G[Y0 * Q:Y1 * Q, X0 * Q:X1 * Q] *= 1 - r[..., 3:4] * (1 - keep)
    p = 96 if shadow is not None else 0; return dict(rgba=R, glow=G, light=L, z=z, box=tuple(v * Q for v in (max(0, X0 - p), max(0, Y0 - p), min(W, X1 + p), min(H, Y1 + p))))
# ---------------------------------------------------------------- words
def _ink(cv, path, x, y, cap, tone, a=1., sheen=None, rim=2.2, w=None, up=1.):
    """letters: gradient light to deep, a thin light edge inside, a soft light that wanders over them (sheen = place 0..1)"""
    c0, c1, edge, _ = TONE[tone] if isinstance(tone, str) else tone; cv.save(); cv.translate(x, y); cv.drawPath(path, paint(a=a, shader=grad((0, -cap), (0, 0), [(0, c0, 1), (1, c1, 1)])))
    if sheen is not None and edge: q = w * lerp(-.35, 1.35, sheen); cv.drawPath(path, paint(a=a, shader=grad((q - w * .30, -cap), (q + w * .30, 0), [(0, edge, 0), (.5, tuple(lerp(v, u, .35) for v, u in zip(edge, c0)) if tone != 'hot' else edge, .62 if tone != 'hot' else .86), (1, edge, 0)])))
    if rim and edge: cv.save(); cv.clipPath(path, skia.ClipOp.kIntersect, True); cv.drawPath(path, paint(a=.80 * a, stroke=2 * rim, shader=grad((0, -cap), (0, 0), [(0, edge, 1), (1, edge, .72)]) if tone != 'hot' or sheen is None else grad((q - w * .34, -cap), (q + w * .34, 0), [(0, edge, .18), (.5, tuple(lerp(v, 255, .25) for v in edge), 1), (1, edge, .18)]))); cv.restore()
    cv.restore()
def _lines(rows, tau, dur, inn, sheen, hotpower=1.):
    """rows = [(text, face, cap, x, baseline, tone, track)] -> ink(cv, tau, f, n)"""
    def ink(cv, tau, f, n):
        g = cl(tau / max(dur, .01)); total = sum(len(r[0]) for r in rows); k = 0
        for s, face, cap, x, y, tone, tr in rows:
            path, w = word(s, face, cap, tr)
            if inn == 'letters' and f < n + 1:
                ls, _ = letters(s, face, cap, tr); b0 = min([p.computeTightBounds().left() for p, _, _ in ls if not p.isEmpty()] or [0])
                for i, (p, _, _) in enumerate(ls): t0 = (k + i) / max(1, total) * (n - 2); q = cl((math.floor(f) + 1 - t0) / 2.2); q > 0 and _ink(cv, p, x - b0, y, cap, tone, a=ease(q), rim=0 if face == 'hand' else min(2.2, cap * .024))
            else: _ink(cv, path, x, y, cap, tone, sheen=(sheen + g * .55) if sheen is not None else None, rim=0 if face in ('hand', 'quiet', 'quietbold') else min(2.2, cap * .024), w=w)
            k += len(s)
    return ink
def title(tau, dur, top, bottom, tone='red', hot=0, width=880, cx=CX, cy=CY, gap=14, inn='smear', out='smear', face='bold', justify=True, caps=(112, 112), sheen=.08, power=1., spill=1., shadow=.30, z='front', **kw):
    """two lines set to one width: hot = 0 colours the upper line, 1 the lower one. cy = middle of the block"""
    t = [str(top).upper(), str(bottom).upper()]; c = [min(caps[i], fit(t[i], face, width)) for i in (0, 1)]; w = [word(t[i], face, c[i])[1] for i in (0, 1)]; h = c[0] + gap + c[1]; y0 = cy - h / 2; tn = [tone if i == hot else 'white' for i in (0, 1)]
    rows = [(t[0], face, c[0], cx - w[0] / 2, y0 + c[0], tn[0], 0.), (t[1], face, c[1], cx - w[1] / 2, y0 + h, tn[1], 0.)]
    return piece(tau, dur, (cx - max(w) / 2, y0, cx + max(w) / 2, y0 + h), _lines(rows, tau, dur, inn, sheen), inn=inn, out=out, power=power, spill=spill, z=z, sh=(shadow, 14, 8), **kw)
def caption(tau, dur, text, tone='white', key=None, cap=84, width=900, cx=CX, cy=CY, lead=.11, face='bold', inn='smear', out='smear', sheen=.08, power=.85, spill=.9, shadow=.38, z='front', **kw):
    """one to three words, '|' breaks the line. key = the word or line in the message colour `tone` (without it everything takes `tone`)"""
    L = str(text).upper().split('|'); key = key and str(key).upper(); cap = min([cap] + [fit(s, face, width) for s in L]); lead = max(6, cap * lead); h = len(L) * cap + (len(L) - 1) * lead; y = cy - h / 2 + cap; rows = []; wd = 0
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
# ---------------------------------------------------------------- parts of the interface: one radius, one hairline, one light
RAD, DARK, INKC, MUTE = 26, (14, 15, 18), (246, 247, 250), (150, 154, 164)
def txt(cv, s, x, y, cap, face='ui', c=INKC, a=1., align='l', track=0.):
    """interface text; cap = height of the capitals. -> width"""
    p, w = word(s, face, cap, track) if s.strip() else (skia.Path(), 0); cv.save(); cv.translate(x - (w if align == 'r' else w / 2 if align == 'c' else 0), y); cv.drawPath(p, paint(c, a)); cv.restore(); return w
def reveal(cv, s, x, y, cap, face, c, p, a=1., align='l'):
    """the same text out of a mosaic (p 0..1)"""
    if p <= 0: return
    if p >= 1: txt(cv, s, x, y, cap, face, c, a, align); return
    w = word(s, face, cap)[1]; x -= w if align == 'r' else w / 2 if align == 'c' else 0; S = Sheet((x - 24, y - cap * 1.5 - 24, x + w + 24, y + cap * .5 + 24)); txt(S.cv, s, x, y, cap, face, c, a); q = (np.clip(mosaic(S.pix(), p, max(8, cap * .55)), 0, 1) * 255).round().astype(np.uint8)
    cv.save(); cv.translate(S.x0, S.y0); cv.scale(1 / Q, 1 / Q); cv.drawImage(skia.Image.fromarray(np.ascontiguousarray(q), skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType) if _PM else skia.Image.fromarray(np.ascontiguousarray(_unpre(q)), skia.kBGRA_8888_ColorType), 0, 0); cv.restore()
_PM = False
def _unpre(q): a = q[..., 3:4].astype(np.float32); o = q.copy(); o[..., :3] = np.clip(q[..., :3] * 255. / np.maximum(a, 1), 0, 255); return o
def glass(cv, x, y, w, h, r=RAD, a=.93, c=DARK, tone=None, lit=0., edge=1.):
    """a sheet of near-black glass: a little lighter on top, a soft light in the upper corner, one hairline that is brightest above and catches the message colour below"""
    R = rrect(x, y, w, h, r); up = tuple(min(255, v * 1.55 + 5) for v in c); cv.drawRRect(R, paint(a=1, shader=grad((0, y), (0, y + h), [(0, up, a), (.45, c, a), (1, tuple(v * .82 for v in c), a)])))
    cv.save(); cv.clipRRect(R, skia.ClipOp.kIntersect, True); cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(shader=spot(x + w * .18, y - h * .10, max(w, h) * .75, [(0, (255, 255, 255), .085), (1, (255, 255, 255), 0)])))
    u, v = x + w * .66, w * .13; cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(shader=grad((u, y), (u + v * 1.6, y + v * .9), [(0, (255, 255, 255), 0), (.35, (255, 255, 255), .022), (.8, (255, 255, 255), .014), (1, (255, 255, 255), 0)])))      # faint reflection
    if tone: k = TONE[tone][3]; cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), paint(shader=spot(x + w / 2, y + h * 1.12, w * .62, [(0, k, .10 + .22 * lit), (1, k, 0)])))
    cv.restore(); g = grad((0, y), (0, y + h), [(0, (255, 255, 255), .27 * edge), (.35, (255, 255, 255), .13 * edge), (.8, (255, 255, 255), .10 * edge), (1, TONE[tone][2] if tone and TONE[tone][2] else (255, 255, 255), (.22 + .5 * lit if tone else .20) * edge)]); cv.drawRRect(rrect(x + .9, y + .9, w - 1.8, h - 1.8, r - .9), paint(stroke=1.8, shader=g))
def fr(f, a, b): return cl((f - a) / max(b - a, .01))
def money(v, sign='$'): return sign + format(int(round(v)), ',')
def card(tau, dur, label, value, sub=None, small=(23, 21), tone='white', count=None, fmt=None, w=640, h=None, cx=CX, cy=1080, align='l', cap=72, inn='drift', out='fade', z='front', power=1., spill=.7, **kw):
    """glass card with a word on top and a number. count=(from, to, frames) counts up, fmt(v) writes it. Only numbers he says"""
    h = h or (cap + (188 if sub else 142)); x, y = cx - w / 2, cy - h / 2; pad = 44; X = {'l': x + pad, 'c': cx, 'r': x + w - pad}[align]
    def val(f):
        if not count: return value
        u = fr(f, 4, 4 + count[2]); return (fmt or str)(lerp(count[0], count[1], 1 - (1 - u) ** 4)) if u < 1 else value
    def num(cv, f, a=1.): c0, c1, _, _ = TONE[tone]; p, ww = word(val(f), 'bold', min(cap, fit(value, 'bold', w - 2 * pad))); c = min(cap, fit(value, 'bold', w - 2 * pad)); cv.save(); cv.translate(X - (0 if align == 'l' else ww / 2 if align == 'c' else ww), y + 92 + c * 1.02); cv.drawPath(p, paint(a=a, shader=grad((0, -c), (0, 0), [(0, c0, 1), (1, c1, 1)]))); cv.restore()
    def ink(cv, tau, f, n):
        glass(cv, x, y, w, h, tone=None if tone == 'white' else tone, lit=fr(f, 4, 16)); reveal(cv, label, X, y + 60, small[0], 'ui', MUTE, fr(f, 2, 8), 1, align); num(cv, f)
        if sub: reveal(cv, sub, X, y + h - 40, small[1], 'uilight' if small[1] < 25 else 'quiet', MUTE if small[1] < 25 else INKC, fr(f, 5, 11), .9, align)
    return piece(tau, dur, (x, y, x + w, y + h), ink, lambda cv, tau, f, n: num(cv, f, .9), inn=inn, out=out, z=z, power=power, spill=spill, sh=(.55, 26, 18), **kw)
def _curve(pts, x, y, w, h, soft):
    P = [(x + w * a, y + h * (1 - b)) for a, b in pts]; p = skia.Path(); p.moveTo(*P[0])
    if not soft: [p.lineTo(*q) for q in P[1:]]; return p, P
    n = len(P); d = [(P[i + 1][1] - P[i][1]) / max(P[i + 1][0] - P[i][0], 1e-6) for i in range(n - 1)]; m = [d[0]] + [0. if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]                                                      # monotone: never runs past a point
    for i in range(n - 1): u = (P[i + 1][0] - P[i][0]) / 3; p.cubicTo(P[i][0] + u, P[i][1] + m[i] * u, P[i + 1][0] - u, P[i + 1][1] - m[i + 1] * u, *P[i + 1])
    return p, P
def chart(tau, dur, pts, label=None, value=None, head=None, xl=None, yl=None, tone='red', w=740, h=400, cx=CX, cy=1280, draw=22, start=3, grid=3, soft=True, inn='fade', out='fade', z='front', power=1., spill=.8, dot=True, **kw):
    """chart card: pts = [(0..1, 0..1)], the line draws itself in `draw` frames. xl = (left, right) and yl = labels of the grid lines from the top: only if he says them"""
    x, y = cx - w / 2, cy - h / 2; head = head or (118 if label or value else 44); gl = 116 if yl else 44; gx, gy, gw, gh = x + gl, y + head, w - gl - 50, h - head - (82 if xl else 52); path, P = _curve(pts, gx, gy, gw, gh, soft); c0, c1, edge, light = TONE[tone]; ms = skia.PathMeasure(path, False); L = ms.getLength()
    def part(f): u = fr(f, start, start + draw); u = 1 - (1 - u) ** 2.4; q = skia.Path(); ms.getSegment(0, max(.01, L * u), q, True); return q, ms.getPosTan(L * u)[0]
    def line(cv, f):
        q, e = part(f); cv.drawPath(q, paint(c0, 1, 5.)); cv.drawPath(q, paint(edge or c0, .75, 1.8))
        if dot: cv.drawCircle(e, 9.5, paint(c0)); cv.drawCircle(e, 4.2, paint((255, 255, 255), .92))
    def hot_(cv, f): q, e = part(f); cv.drawPath(q, paint(light, .8, 13.))
    def ink(cv, tau, f, n):
        glass(cv, x, y, w, h, tone=tone, lit=.2)
        if label: reveal(cv, label, x + 44, y + 52, 21, 'ui', MUTE, fr(f, 1, 7))
        if value: reveal(cv, value, x + 44, y + 98, 30, 'quietbold', INKC, fr(f, 2, 9))
        for i in range(grid):
            v = gy + gh * i / (grid - 1); cv.drawLine(gx, v, gx + gw, v, paint((255, 255, 255), .13, 1.6))
            if yl: txt(cv, yl[i], gx - 20, v + 8, 17, 'uilight', MUTE, .85, 'r')
        if xl: txt(cv, xl[0], gx, gy + gh + 42, 17, 'uilight', MUTE, .85); txt(cv, xl[1], gx + gw, gy + gh + 42, 17, 'uilight', MUTE, .85, 'r')
        q, e = part(f); u = skia.Path(q); u.lineTo(e.x(), gy + gh); u.lineTo(gx, gy + gh); u.close(); cv.drawPath(u, paint(shader=grad((0, gy), (0, gy + gh), [(0, light, .34), (1, light, .03)]))); line(cv, f)
    return piece(tau, dur, (x, y, x + w, y + h), ink, lambda cv, tau, f, n: hot_(cv, f), inn=inn, out=out, z=z, power=1.5 * power, spill=1.2 * spill, sh=(.55, 26, 18), **kw)
KEYC = dict(red=((186, 0, 12), (84, 0, 6), (255, 74, 84)), yellow=((236, 206, 16), (150, 122, 0), (255, 246, 120)), blue=((16, 104, 160), (4, 44, 84), (96, 186, 240)), green=((24, 178, 74), (4, 84, 30), (120, 250, 160)), violet=((122, 60, 226), (56, 20, 124), (196, 156, 255)))
def keys(tau, dur, labels=('1', '2', '3'), tones=('red', 'yellow', 'blue'), lit=None, step=4, cx=CX, cy=1080, w=235, h=126, gap=20, inn='fade', out='fade', z='front', power=1., spill=1., **kw):
    """keys with their own colour, lit from inside. They come one after the other (`step` frames). lit = number of the key that stays on, the others sink back; or a list [(frame, number), ...]"""
    n0 = len(labels); X = cx - (n0 * w + (n0 - 1) * gap) / 2; y = cy - h / 2
    def on(i, f):
        if lit is None: return 1.
        L = [(0, lit)] if isinstance(lit, int) else [(0, None)] + list(lit); v = 1.
        for f0, k in L: v = lerp(v, 1. if k is None or k == i else 0., ease(fr(f, f0, f0 + 5)))
        return v
    def one(cv, i, f, light=False):
        p = fr(f, i * step, i * step + 6)
        if p <= 0: return
        x = X + i * (w + gap); c0, c1, e = KEYC[tones[i % len(tones)]]; v = on(i, f); a = ease(p); k = .22 + .78 * v; yy = y + 26 * (1 - out3(p)); R = rrect(x, yy, w, h, 15); d = lambda c, m=1.: tuple(q * m for q in c)
        if light: cv.drawRRect(R, paint(shader=grad((0, yy), (0, yy + h), [(0, c0, .55 * a * v), (1, c1, .55 * a * v)]))); cv.drawRRect(R, paint(e, .55 * a * v, 2.5)); txt(cv, labels[i], x + w / 2, yy + h / 2 + 31, 62, 'slant', (255, 255, 255), .8 * a * v, 'c'); return
        cv.drawRRect(rrect(x, yy + 7, w, h, 15), paint(d(c1, .42 * k), .96 * a)); cv.drawRRect(R, paint(a=1, shader=grad((0, yy), (0, yy + h), [(0, d(c0, k), a * lerp(.62, 1, v)), (1, d(c1, k), a * lerp(.62, 1, v))])))
        cv.save(); cv.clipRRect(R, skia.ClipOp.kIntersect, True); cv.drawRect(skia.Rect.MakeXYWH(x, yy, w, h), paint(shader=spot(x + w / 2, yy + h * .98, w * .56, [(0, e, .20 * v * a), (1, e, 0)]))); cv.drawRect(skia.Rect.MakeXYWH(x, yy, w, h * .5), paint(shader=grad((0, yy), (0, yy + h * .5), [(0, (255, 255, 255), .08 * a * k), (1, (255, 255, 255), 0)]))); cv.restore()
        cv.drawRRect(rrect(x + 1.2, yy + 1.2, w - 2.4, h - 2.4, 14), paint(stroke=2.4, shader=grad((0, yy), (0, yy + h), [(0, e, a * k), (.5, e, .55 * a * k), (1, e, .9 * a * k)]))); txt(cv, labels[i], x + w / 2, yy + h / 2 + 34, 62, 'slant', (0, 0, 0), .35 * a * k, 'c'); txt(cv, labels[i], x + w / 2, yy + h / 2 + 31, 62, 'slant', (255, 255, 255), a * lerp(.30, 1, v), 'c')
    return piece(tau, dur, (X, y - 4, cx * 2 - X, y + h + 34), lambda cv, tau, f, n: [one(cv, i, f) for i in range(n0)], lambda cv, tau, f, n: [one(cv, i, f, True) for i in range(n0)], inn=inn, nin=kw.pop('nin', 1), out=out, z=z, power=.8 * power, spill=.8 * spill, sh=(.6, 18, 12), **kw)
def steps(tau, dur, rows, x=90, y=965, w=900, rowh=146, gap=6, tone='green', start=0, step=3, out='fade', z='front', power=.8, spill=.9, **kw):
    """numbered lines on dark glass: a square in the message colour with the number, the words beside it. rows = [(big words, frame, quiet words, frame), ...]; every word comes at its own frame, the row that is spoken shines, the others wait or sink back. all=frame lights all of them"""
    n0 = len(rows); H0 = n0 * rowh + (n0 - 1) * gap; end = kw.pop('all', 1e9); c0, c1, e, k = TONE[tone]; first = [min(r[1], r[3] if len(r) > 3 else 1e9) for r in rows]
    def on(i, f): v = ease(fr(f, first[i] - 1, first[i] + 5)); nx = first[i + 1] if i + 1 < n0 else 1e9; return max(v * lerp(1., .34, ease(fr(f, nx, nx + 7))), v * ease(fr(f, end, end + 8)))
    def row(cv, i, f, light=False):
        p = ease(fr(f, start + i * step, start + 7 + i * step)); Y = y + i * (rowh + gap) + 22 * (1 - out3(p)); v = on(i, f); big, f1, q, f2 = (tuple(rows[i]) + (None, 1e9))[:4]
        if p <= 0: return
        a = p * (.10 + .90 * v); d = lambda c, m: tuple(u * m for u in c)
        if light: cv.drawRect(skia.Rect.MakeXYWH(x, Y, rowh, rowh), paint(k, .62 * p * v)); 
        else:
            cv.drawRect(skia.Rect.MakeXYWH(x + rowh, Y, w - rowh, rowh), paint(a=1, shader=grad((0, Y), (0, Y + rowh), [(0, (44, 45, 50), .90 * p), (1, (24, 25, 29), .93 * p)]))); cv.drawRect(skia.Rect.MakeXYWH(x + rowh, Y, w - rowh, 1.6), paint((255, 255, 255), (.10 + .12 * v) * p))
            m = lerp(.17, 1., v); cv.drawRect(skia.Rect.MakeXYWH(x, Y, rowh, rowh), paint(a=1, shader=grad((0, Y), (0, Y + rowh), [(0, d(c0, m), p), (1, d(c1, m), p)]))); txt(cv, str(i + 1), x + rowh / 2, Y + rowh / 2 + 32, 64, 'black', (255, 255, 255), p * lerp(.38, 1, v), 'c')
        X, wm = x + rowh + 44, w - rowh - 88; cb = min(52, fit(big, 'bold', wm)); yb = Y + (rowh / 2 + 2 if q else rowh / 2 + cb / 2); reveal(cv, big, X, yb, cb, 'bold', (255, 255, 255), fr(f, f1 - 1, f1 + 6), (.36 + .64 * v) * (1 if not light else .8))
        if q and not light: reveal(cv, q, X + 2, Y + rowh - 29, min(28, fit(q, 'quiet', wm)), 'quiet', (206, 208, 214), fr(f, f2 - 1, f2 + 6), .40 + .60 * v)
    return piece(tau, dur, (x, y, x + w, y + H0 + 24), lambda cv, tau, f, n: [row(cv, i, f) for i in range(n0)], lambda cv, tau, f, n: [row(cv, i, f, True) for i in range(n0)], inn='cut', out=out, z=z, power=power, spill=spill, amp=.5, sh=(.5, 24, 14), **kw)
def bar(tau, dur, p0=0., p1=.55, a=2, b=22, parts=(.76, 1.), tone='red', w=880, h=22, cx=CX, cy=1150, rest=(168, 168, 172), inn='fade', out='fade', z='front', power=1., spill=.8, **kw):
    """progress bar with a knob, runs from p0 to p1 between frames a and b. parts = where the rail is cut"""
    c0, c1, e, k = TONE[tone]; x, y = cx - w / 2, cy - h / 2; P = lambda f: lerp(p0, p1, 1 - (1 - fr(f, a, b)) ** 3); G = 7
    def rail(cv, u, v, c, al, sh=None): v > u and cv.drawRect(skia.Rect.MakeLTRB(x + u * w, y, x + v * w, y + h), paint(c, al, shader=sh))
    def cuts(cv, u0, v0, c, al, sh=None):
        s = 0.
        for q in parts: rail(cv, max(u0, s + (G / w if s > 0 else 0)), min(v0, q - (G / w if q < 1 else 0)), c, al, sh); s = q
    fill = grad((0, y), (0, y + h), [(0, c0, 1), (1, c1, 1)])
    def ink(cv, tau, f, n): u = P(f); cuts(cv, u, 1, rest, .96); cuts(cv, 0, u, c0, 1, fill); cv.drawCircle(x + u * w, cy, 23, paint((255, 255, 255))); cv.drawCircle(x + u * w, cy, 13, paint(c1))
    return piece(tau, dur, (x - 24, cy - 26, x + w + 24, cy + 26), ink, lambda cv, tau, f, n: (cuts(cv, 0, P(f), c0, 1), cv.drawCircle(x + P(f) * w, cy, 23, paint((255, 255, 255), .5))), inn=inn, out=out, z=z, power=power, spill=spill, sh=(.5, 14, 10), **kw)
def toggle(tau, dur, text, flip=12, to=True, tone='blue', w=820, h=108, cx=CX, cy=1160, inn='fade', out='fade', z='front', power=1., spill=.7, **kw):
    """a row with a switch that is thrown at frame `flip` (to on or off); the text comes out of a mosaic"""
    x, y = cx - w / 2, cy - h / 2; sw, shh = 122, 62; sx, sy = x + w - sw - 34, cy - shh / 2; c0, c1, e, k = TONE[tone]
    def sw_(cv, f, light=False):
        u = ease(fr(f, flip, flip + 6)); u = u if to else 1 - u; R = rrect(sx, sy, sw, shh, shh / 2); kx = sx + shh / 2 + u * (sw - shh)
        if light: cv.drawRRect(R, paint(k, .8 * u)); return
        cv.drawRRect(R, paint((66, 70, 78))); cv.drawRRect(R, paint(a=u, shader=grad((0, sy), (0, sy + shh), [(0, c0, 1), (.4, c1, 1), (1, c1, 1)]))); cv.drawRRect(R, paint((255, 255, 255), .12, 1.5)); cv.drawCircle(kx, cy + 3, 27, paint((0, 0, 0), .35, blur=5)); cv.drawCircle(kx, cy, 26, paint(shader=grad((0, cy - 26), (0, cy + 26), [(0, (255, 255, 255), 1), (1, (214, 217, 223), 1)])))
    def tx(cv, f, a=1.): reveal(cv, text, x + 44, cy + 14, min(29, fit(text, 'quiet', w - sw - 130)), 'quiet', INKC, fr(f, 1, 9), a)
    return piece(tau, dur, (x, y, x + w, y + h), lambda cv, tau, f, n: (glass(cv, x, y, w, h, 22, c=(24, 27, 31)), tx(cv, f), sw_(cv, f)), lambda cv, tau, f, n: (tx(cv, f, .55), sw_(cv, f, True)), inn=inn, out=out, z=z, power=power, spill=spill, sh=(.55, 22, 14), **kw)
def search(tau, dur, text, type0=5, rate=1.1, send=None, tone='violet', w=860, h=116, cx=CX, cy=1000, inn='fade', out='fade', z='front', power=1., spill=.8, **kw):
    """a bar in which the text is typed (`rate` letters a frame from frame type0), the arrow lights up when it is done or at frame `send`"""
    x, y = cx - w / 2, cy - h / 2; done = type0 + len(text) / rate; go = send if send is not None else done + 2; c0, c1, e, k = TONE[tone]; bw = 126; bx, by, bh = x + w - bw - 14, y + 14, h - 28; cap = min(34, fit(text, 'quiet', w - bw - 150))
    def body(cv, f, a=1.):
        n = int(cl((f - type0) / max(done - type0, .01)) * len(text) + 1e-6); s = text[:n]; ww = letters(s, 'quiet', cap)[1] if s else 0
        if s: txt(cv, s, x + 50, cy + cap / 2, cap, 'quiet', INKC, a)
        if f < go and (f < done or int((f - done) // 9) % 2 == 0): cv.drawRect(skia.Rect.MakeXYWH(x + 50 + ww + (5 if s else 0), cy - 29, 4, 58), paint(e, a))
    def button(cv, f, light=False):
        u = ease(fr(f, go, go + 5)); R = rrect(bx, by, bw, bh, 26)
        if light: cv.drawRRect(R, paint(k, .15 + .65 * u)); return
        cv.drawRRect(R, paint((54, 56, 64))); cv.drawRRect(R, paint(a=.25 + .75 * u, shader=grad((0, by), (0, by + bh), [(0, c0, 1), (1, c1, 1)]))); cv.drawRRect(R, paint((255, 255, 255), .16, 1.6)); mx = bx + bw / 2; p = skia.Path(); p.moveTo(mx, cy + 20); p.lineTo(mx, cy - 19); p.moveTo(mx - 17, cy - 3); p.lineTo(mx, cy - 20); p.lineTo(mx + 17, cy - 3); cv.drawPath(p, paint((255, 255, 255), .5 + .5 * u, 5.2))
    return piece(tau, dur, (x, y, x + w, y + h), lambda cv, tau, f, n: (glass(cv, x, y, w, h, 40, c=(25, 25, 29)), body(cv, f), button(cv, f)), lambda cv, tau, f, n: (body(cv, f, .6), button(cv, f, True)), inn=inn, out=out, z=z, power=power, spill=spill, sh=(.55, 22, 14), **kw)
def camera(tau, dur, x0=160, y0=270, x1=920, y1=1650, start=0., arm=180, lw=6, draw=7, rec=True, out='fade', z='front', power=.5, spill=.15, **kw):
    """camera frame: four corners that draw themselves outwards, running timecode (his own reel time: start + tau)"""
    def ink(cv, tau, f, n):
        u = out3(fr(f, 0, draw)); a = ease(fr(f, 0, 3))
        for X, Y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): p = skia.Path(); p.moveTo(X + sx * arm * u, Y); p.lineTo(X, Y); p.lineTo(X, Y + sy * arm * 1.18 * u); q = paint((255, 255, 255), .96 * a, lw); q.setStrokeCap(skia.Paint.kSquare_Cap); q.setStrokeJoin(skia.Paint.kMiter_Join); cv.drawPath(p, q)
        t = start + tau; fps = round(FPS); s = int(t); tc = f'{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}:{int((t - s) * FPS) % fps:02d}'; X = x1 - 24
        for ch in reversed(tc): cw = 13 if ch == ':' else 25; txt(cv, ch, X - cw / 2, y1 - 30, 29, 'ui', (255, 255, 255), .96 * ease(fr(f, 3, 7)), 'c'); X -= cw
        if rec: cv.drawCircle(x0 + 38, y0 + 40, 11, paint((236, 20, 36), a * (.35 + .65 * (.5 + .5 * math.cos(2 * math.pi * tau / 1.2)))))
    return piece(tau, dur, (x0 - 6, y0 - 6, x1 + 6, y1 + 6), ink, inn='cut', out=out, z=z, power=power, spill=spill, amp=0, **kw)
def stamp(tau, dur, text, tone='hot', width=600, cap=None, cx=CX, cy=CY, lw=19, pad=(56, 52), fill=.62, tilt=0., face='black', inn='mosaic', out='smear', z='front', power=1., spill=1.25, flick=False, **kw):
    """word in a neon frame. width = outer width of the frame. tilt in degrees; stamp(text='IMPOSSIBLE', width=940, inn='press', tilt=-4) is the big one"""
    s = str(text).upper(); iw = width - 2 * lw - 2 * pad[0]; cap = cap or fit(s, face, iw); h = cap + 2 * pad[1] + 2 * lw; x, y = cx - width / 2, cy - h / 2; c0, c1, e, k = TONE[tone]; p, w = word(s, face, cap)
    def rim(cv, a=1.): q = paint(a=a, stroke=lw, shader=grad((x, 0), (x + width, 0), [(0, c0, 1), (.45, c0, 1), (1, tuple(lerp(u, v, .60) for u, v in zip(c0, e)), 1)])); q.setStrokeJoin(skia.Paint.kMiter_Join); cv.drawRect(skia.Rect.MakeXYWH(x + lw / 2, y + lw / 2, width - lw, h - lw), q)
    def word_(cv, a=1.): cv.save(); cv.translate(cx - w / 2, cy + cap / 2); cv.drawPath(p, paint(a=a, shader=grad((0, 0), (w, 0), [(0, c0, 1), (1, tuple(lerp(u, v, .52) for u, v in zip(c0, e)), 1)]))); cv.restore()
    def ink(cv, tau, f, n): cv.drawRect(skia.Rect.MakeXYWH(x + 4, y + 4, width - 8, h - 8), paint(shader=grad((0, y), (0, y + h), [(0, tuple(v * .20 for v in k), fill), (1, tuple(v * .36 for v in k), fill)]))); rim(cv); word_(cv)
    d = abs(math.sin(math.radians(tilt))) * width / 2 + 4
    return piece(tau, dur, (x - 6, y - d, x + width + 6, y + h + d), ink, lambda cv, tau, f, n: (rim(cv), word_(cv)), inn=inn, out=out, z=z, power=power, spill=spill, tilt=tilt, sh=(.35, 20, 10), **kw)
def marker(tau, dur, text, over=None, tone='yellow', cap=62, width=None, cx=CX, cy=CY, wipe=6, out='smear', z='front', power=.85, spill=.9, **kw):
    """highlighter bar with dark letters; it is drawn from left to right in `wipe` frames. over = a handwritten word that stands on it"""
    s = str(text).upper(); p, w = word(s, 'black', cap); bw = width or w + 2 * cap * 1.05; bh = cap * 1.72; x, y = cx - bw / 2, cy - bh / 2; c0, c1, e, k = TONE[tone]; c = tuple(lerp(u, v, .25) for u, v in zip(c0, c1))
    def ink(cv, tau, f, n):
        u = out3(fr(f + .4, 0, wipe)); cv.save(); cv.clipRect(skia.Rect.MakeXYWH(x - 2, y - 2, 4 + bw * u, bh + 4), True); cv.drawRect(skia.Rect.MakeXYWH(x, y, bw, bh), paint(a=1, shader=grad((x, 0), (x + bw, 0), [(0, c1, 1), (.5, c, 1), (1, c1, 1)]))); cv.save(); cv.translate(cx - w / 2, cy + cap / 2); cv.drawPath(p, paint((9, 9, 10), .97)); cv.restore(); cv.restore()
        if over:
            hc = cap * 1.30; ls, hw = letters(over, 'hand', hc); q0 = fr(f, wipe - 3, wipe + 7)
            for i, (q, _, _) in enumerate(ls): a = ease(cl(q0 * (len(ls) + 2) - i)); cv.save(); cv.translate(cx - hw / 2, y - cap * .40); cv.drawPath(q, paint((255, 255, 255), a)); cv.restore()
    def em(cv, tau, f, n): u = out3(fr(f + .4, 0, wipe)); cv.drawRect(skia.Rect.MakeXYWH(x, y, bw * u, bh), paint(k, .85))
    return piece(tau, dur, (x, y - (cap * 2.2 if over else 0), x + bw, y + bh), ink, em, inn='cut', out=out, z=z, power=power, spill=spill, sh=(.35, 16, 8), centre=(cx, cy), **kw)
def veil(l, d, c=(7, 7, 9)):
    """lays a dark sheet under a layer: the room goes nearly black"""
    R = l['rgba']; k = (1 - R[..., 3]) * d; R[..., 3] += k
    for i, v in enumerate(c[::-1]): R[..., i] += k * (v / 255)
    l['box'] = (0, 0, OW, OH); return l
def dark(tau, dur, d=.9, n=6, z='back', **kw): """only the dark: the room behind him goes down"""; f = tau * FPS + 1; return veil(dict(rgba=np.zeros((OH, OW, 4), np.float32), glow=np.zeros((OH, OW, 3), np.float32), light=np.zeros((H // 8, W // 8, 3), np.float32), z=z), d * ease(fr(f, 0, n)) * ease(fr((dur - tau) * FPS, 0, n)))
def terms(tau, dur, rows, head=None, lit=(), size=(27, 24), x=84, y=150, w=912, rowh=112, tone='red', room=.94, step=3, start=0, out='fade', z='back', power=.7, spill=.5, r=RAD, **kw):
    """the dark screen behind him: the room goes nearly black, a sheet with rows comes up. rows = [(left text, right text or None)], only his words. lit = [(frame, row number, tone)] turns a row on while the others sink back"""
    hh = 92 if head else 0; h = hh + rowh * len(rows) + 22; lit = sorted(lit)
    def st(i, f):
        v, tn = .62, None
        for f0, k, *t in lit: u = ease(fr(f, f0, f0 + 5)); v = lerp(v, 1. if k == i else .26, u); tn = (t[0] if t else tone) if k == i and f >= f0 else (tn if k != i or f < f0 else None); tn = None if k != i and f >= f0 else tn
        return v, tn
    def row(cv, i, f, light=False):
        p = fr(f, start + 2 + i * step, start + 9 + i * step); v, tn = st(i, f); Y = y + hh + i * rowh + 6; c = TONE[tn][0] if tn else INKC; k = ease(fr(f, min([f0 for f0, q, *_ in lit if q == i] or [1e9]), 5 + min([f0 for f0, q, *_ in lit if q == i] or [1e9]))) if tn else 0.
        if tn: cv.drawRRect(rrect(x + 16, Y + 6, w - 32, rowh - 12, 16), paint(TONE[tn][3], (.10 if not light else .16) * k)); cv.drawRRect(rrect(x + 16.8, Y + 6.8, w - 33.6, rowh - 13.6, 15), paint(TONE[tn][2] or INKC, (.75 if not light else .9) * k, 2.2))
        if light and not tn: return
        l, q = rows[i][0], rows[i][1] if len(rows[i]) > 1 else None; b = Y + rowh / 2 + 13; reveal(cv, l, x + 50, b, min(size[0], fit(l, 'quiet', w - 110 - (word(q, 'bold', size[0])[1] + 40 if q else 0))), 'quiet', c, p, v)
        if q: reveal(cv, q, x + w - 50, b, size[0], 'bold', c, p, v, 'r')
    def ink(cv, tau, f, n):
        a = ease(fr(f, start, start + 6)); q = paint((255, 255, 255), a); cv.saveLayer(None, q); cv.translate(0, 34 * (1 - out3(fr(f, start, start + 8)))); glass(cv, x, y, w, h, r + 6, .96, (19, 20, 24))
        if head: reveal(cv, head, x + 50, y + 60, size[1], 'ui', MUTE, fr(f, start + 1, start + 8))
        for i in range(len(rows)): (i or head) and cv.drawLine(x + 50, y + hh + i * rowh + 6, x + w - 50, y + hh + i * rowh + 6, paint((255, 255, 255), .085, 1.4)); row(cv, i, f)
        cv.restore()
    l = piece(tau, dur, (x, y, x + w, y + h + 34), ink, lambda cv, tau, f, n: [row(cv, i, f, True) for i in range(len(rows))], inn='cut', out=out, z=z, power=power, spill=spill, amp=.4, **kw)
    d = room * ease(fr(tau * FPS + 1, 0, 5)) * ease(fr((dur - tau) * FPS, 0, 5)); return veil(l, d)
def strike(tau, dur, w, cx=CX, cy=CY, tone='red', h=11, a=5, tilt=-1.2, z='front', out='fade', **kw):
    """a line drawn through a word in `a` frames"""
    c0, c1, e, k = TONE[tone]
    def ink(cv, tau, f, n): u = out3(fr(f + .5, 0, a)); cv.drawRRect(rrect(cx - w / 2, cy - h / 2, w * u, h, 2), paint(shader=grad((0, cy - h / 2), (0, cy + h / 2), [(0, c0, 1), (1, c1, 1)])))
    return piece(tau, dur, (cx - w / 2, cy - h / 2 - 14, cx + w / 2, cy + h / 2 + 14), ink, inn='cut', out=out, z=z, tilt=tilt, power=1.2, **kw)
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
        m = cv2.resize(l['light'], (OW, OH), interpolation=cv2.INTER_CUBIC); q = lin(out); out = enc(q * (1 + 1.2 * m) + cloth * m * .35 * (1 - q)); out = out + l['glow'] * (1 - out); a = l['rgba']; out = out * (1 - a[..., 3:4]) + a[..., :3]
    return np.clip(out, 0, 1)
