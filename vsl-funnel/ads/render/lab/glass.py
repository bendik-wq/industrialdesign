"""Quiet interface graphics for the professional look: near-black glass, hairlines, one level line, one type family. Real vectors (skia, half float), text shaped by harfbuzz and drawn as outlines, so it moves by fractions of a pixel without shimmer. How-to: glass.md
All sizes are final pixels of a 1080 x 1920 frame; a Layer carries the preview scale k by itself. Colours are RGB 0..255 here, pictures BGR float32 0..255."""
import math, os
import cv2, numpy as np, skia, uharfbuzz as hb
FONT = os.path.dirname(os.path.abspath(__file__)) + '/../../remotion/public/fonts/Archivo-var.ttf'
INK, GLASS, GREEN, RED = (244, 246, 248), (14, 16, 19), (70, 214, 132), (236, 84, 80)
cl = lambda x: min(1., max(0., x)); lerp = lambda a, b, p: a + (b - a) * p
def ease(x): x = cl(x); return x * x * x * (x * (6 * x - 15) + 10)
def glide(x, n=4): """fast off the mark, very long landing, never past the end"""; return 1 - (1 - cl(x)) ** n
def move(x, a=.24): """a heavy thing on a rail: short start, long landing (x 0..1). Speed has no jump at either end"""; x = cl(x); u = ease(min(1., x / (2 * a))) if a > 0 else 1.; g = glide(x, 4); return g * u + ease(x) * (1 - u)
# ---------------------------------------------------------------- type
_blob = hb.Blob.from_file_path(FONT); _face = hb.Face(_blob); _F = {}; _P = {}; UPM = _face.upem
class _Pen:
    def __init__(s): s.p = skia.Path()
    def moveTo(s, p): s.p.moveTo(*p)
    def lineTo(s, p): s.p.lineTo(*p)
    def qCurveTo(s, *q):
        for i, a in enumerate(q[:-1]): b = q[i + 1]; e = b if i == len(q) - 2 else ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); s.p.quadTo(*a, *e)
    def curveTo(s, a, b, c): s.p.cubicTo(*a, *b, *c)
    def closePath(s): s.p.close()
    endPath = closePath
def text(s, size, wght=400, wdth=100, track=0., tab=False):
    """-> (skia.Path with its origin on the baseline at the left, advance width). track in 1/1000 em. Cap height of Archivo = .686 em"""
    key = (s, size, wght, wdth, track, tab)
    if key not in _P:
        if (wght, wdth) not in _F: f = hb.Font(_face); f.set_variations({'wght': wght, 'wdth': wdth}); _F[wght, wdth] = f
        f = _F[wght, wdth]; b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(f, b, {'kern': True, 'tnum': tab}); o = skia.Path(); x = 0.; k = size / UPM
        for g, p in zip(b.glyph_infos, b.glyph_positions): pen = _Pen(); f.draw_glyph_with_pen(g.codepoint, pen); o.addPath(pen.p, skia.Matrix().setAll(k, 0, x + p.x_offset * k, 0, -k, -p.y_offset * k, 0, 0, 1)); x += p.x_advance * k + track * size / 1000
        _P[key] = (o, x - track * size / 1000)
    return _P[key]
CAP = .686
# ---------------------------------------------------------------- layers
def rgba(c, a=1.): return skia.Color4f(c[0] / 255, c[1] / 255, c[2] / 255, cl(a))
def paint(c=INK, a=1., stroke=None, blur=0., cap=True, shader=None):
    p = skia.Paint(AntiAlias=True); p.setColor4f(rgba(c, a))
    if stroke is not None: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); cap and p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur > 0: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if shader is not None: p.setShader(shader)
    return p
def fade(p0, p1, stops):
    """linear gradient; stops = [(pos, rgb, alpha), ...]"""
    return skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [rgba(c, a).toColor() if False else skia.Color(int(c[0]), int(c[1]), int(c[2]), int(round(255 * cl(a)))) for _, c, a in stops], [q for q, *_ in stops])
class Layer:
    """a transparent sheet over the frame. with Layer(K) as c: draw on c.cv in 1080 x 1920 pixels; then c.over(bg) lays it on a float picture"""
    def __init__(s, k=1., y0=0, y1=1920):
        s.k, s.y0 = k, int(y0 * k); s.w, s.h = round(1080 * k), round(y1 * k) - s.y0; s.info = skia.ImageInfo.Make(s.w, s.h, skia.kRGBA_F16_ColorType, skia.kPremul_AlphaType); s.sf = skia.Surface.MakeRaster(s.info); s.cv = s.sf.getCanvas(); s.cv.clear(skia.Color4f(0, 0, 0, 0)); s.cv.translate(0, -s.y0); s.cv.scale(k, k)
    def pix(s): a = np.zeros((s.h, s.w, 4), np.float16); s.sf.readPixels(s.info, a, s.w * 8, 0, 0); return a.astype(np.float32)
    def over(s, bg, a=1., soft=0.): put(bg, s.pix(), s.y0, a, soft * s.k)
def put(bg, q, y0=0, a=1., soft=0.):
    """premultiplied RGBA 0..1 over a BGR float picture, in place"""
    if soft > .3: q = cv2.GaussianBlur(q, (0, 0), soft)
    if a < 1: q = q * a
    r = bg[y0:y0 + len(q)]; r *= 1 - q[..., 3:4]; r += q[..., 2::-1] * 255.
def shutter(draw, k, moving, n=9, y0=0, y1=1920):
    """moving things: average n moments of draw(canvas, u) with u = -.5...5 of the open shutter (half a frame)"""
    if not moving: l = Layer(k, y0, y1); draw(l.cv, 0.); return l.pix(), l.y0
    acc = 0.
    for i in range(n): l = Layer(k, y0, y1); draw(l.cv, ((i + .5) / n - .5) * .5); acc = acc + l.pix()
    return acc / n, l.y0
# ---------------------------------------------------------------- parts
def rrect(x, y, w, h, r):
    """r = radius, or (top, bottom)"""
    t, b = (r, r) if np.isscalar(r) else r; q = skia.RRect(); q.setRectRadii(skia.Rect.MakeXYWH(x, y, w, h), [skia.Point(t, t)] * 2 + [skia.Point(b, b)] * 2); return q
def shadow(cv, x, y, w, h, r=30, a=.55, soft=44, dy=26): cv.drawRRect(rrect(x + 10, y + dy, w - 20, h - 6, r), paint((0, 0, 0), a, blur=soft))
def panel(cv, x, y, w, h, r=30, a=.91, tint=None, tint_a=0., edge=.13, light=1.):
    """a piece of dark glass: body, a breath of light from above, a hairline that is a little brighter at the top. tint = colour that hangs under the top edge (area under a level)"""
    q = rrect(x, y, w, h, r); cv.drawRRect(q, paint(GLASS, a)); cv.drawRRect(q, paint(shader=fade((0, y), (0, y + h), [(0, (255, 255, 255), .040 * light), (.55, (255, 255, 255), .012 * light), (1, (255, 255, 255), 0)])))
    if tint is not None and tint_a > 0: cv.drawRRect(q, paint(shader=fade((0, y), (0, y + h), [(0, tint, tint_a), (.35, tint, tint_a * .42), (1, tint, tint_a * .06)])))
    i = .75; cv.drawRRect(rrect(x + i, y + i, w - 2 * i, h - 2 * i, (r if np.isscalar(r) else r[0], r if np.isscalar(r) else r[1])), paint(stroke=1.5, cap=False, shader=fade((0, y), (0, y + h), [(0, (255, 255, 255), edge * 1.25 * light), (1, (255, 255, 255), edge * .7 * light)])))
def write(cv, s, x, y, size, c=INK, a=1., wght=400, wdth=100, track=0., align='l', tab=False, glow=0.):
    """text with its baseline at y; returns its width"""
    p, w = text(s, size, wght, wdth, track, tab); x = x - {'l': 0, 'c': w / 2, 'r': w}[align]
    if a <= .003: return w
    cv.save(); cv.translate(x, y); glow > 0 and cv.drawPath(p, paint(c, a * glow, blur=size * .16)); cv.drawPath(p, paint(c, a)); cv.restore(); return w
def curve(xs, ys):
    p = skia.Path(); p.moveTo(float(xs[0]), float(ys[0]))
    for a, b in zip(xs[1:], ys[1:]): p.lineTo(float(a), float(b))
    return p
def swell(xs, x0, half): """a smooth rise with flat feet, 1 in the middle, 0 from half outwards"""; u = np.clip(np.abs((np.asarray(xs) - x0) / half), 0, 1); return (1 - u * u) ** 2 * (1 - .0 * u)
def level(cv, xs, ys, base, c=INK, a=1., w=3.5, under=.10, dot=1., glow=.16):
    """the line. Where it leaves its base a little light hangs under it. dot = the reading at its right end"""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); p = curve(xs, ys)
    if under > 0 and base - ys.min() > .5: q = curve(xs, ys); q.lineTo(float(xs[-1]), base); q.lineTo(float(xs[0]), base); q.close(); cv.drawPath(q, paint(shader=fade((0, ys.min()), (0, base), [(0, c, under * a), (1, c, under * .25 * a)])))
    glow > 0 and cv.drawPath(p, paint(c, glow * a, stroke=w * 2.6, blur=9)); cv.drawPath(p, paint(c, a, stroke=w))
    if dot > 0: cv.drawCircle(float(xs[-1]), float(ys[-1]), 15 * dot, paint(c, .16 * a)); cv.drawCircle(float(xs[-1]), float(ys[-1]), 7 * dot, paint(c, a))
def target(cv, x0, x1, y, close=0., c=INK, a=.5, w=2.5, dash=14., gap=12.):
    """the thin dashed line. close 0..1: the gaps shut until it is one solid line"""
    n = max(1, round((x1 - x0 + gap) / (dash + gap))); pit = (x1 - x0 + gap) / n; d = pit - gap * (1 - close); P = paint(c, a, stroke=w)
    if close >= .999: cv.drawLine(x0, y, x1, y, P); return
    for i in range(n): b = x0 + i * pit; cv.drawLine(b + w / 2, y, min(x1, b + d) - w / 2, y, P)
# ---------------------------------------------------------------- finishing
_BN = {}
def _blue(n=256):
    """white noise pushed to the fine end and spread evenly: a grain without clouds"""
    g = np.random.default_rng(3); o = []
    for _ in range(3):
        z = g.random((n, n)).astype(np.float32)
        for _ in range(12): z = z - cv2.GaussianBlur(np.tile(z, (3, 3)), (0, 0), 1.4)[n:2 * n, n:2 * n]; z = (np.argsort(np.argsort(z.ravel())).reshape(n, n) / (n * n)).astype(np.float32)
        o.append(z)
    return np.dstack(o)
def dither(im, i=0, amp=1.):
    """float picture -> uint8 with less than one step of blue noise, another corner of the tile every frame"""
    if 'z' not in _BN: _BN['z'] = _blue()
    h, w = im.shape[:2]; z = np.roll(_BN['z'], ((i * 97) % 256, (i * 57) % 256), (0, 1)); z = np.tile(z, (h // 256 + 1, w // 256 + 1, 1))[:h, :w]; return np.clip(im + (z - .5) * amp + .5, 0, 255).astype(np.uint8)
def behind_him(bg, m, k, a=.42, soft=46, dy=14, near=.5):
    """he stands in front of the glass and takes some of its light: a wide soft shade round him, and a tight one that lets the last loose hairs sink into the dark"""
    q = cv2.resize(m, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA); w = cv2.GaussianBlur(q, (0, 0), soft * k * .125); w = cv2.warpAffine(w, np.float32([[1, 0, 0], [0, 1, dy * k * .125]]), q.shape[::-1], borderMode=cv2.BORDER_REPLICATE); n = np.clip(cv2.GaussianBlur(cv2.dilate(q, np.ones((3, 3), np.uint8)), (0, 0), max(.6, 13 * k * .125)) * 1.25, 0, 1); bg *= cv2.resize((1 - a * w) * (1 - near * n), m.shape[::-1], interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None]
def hair(im, m, face, k=1.):
    """his hair cut out strand by strand. The net's cut-out (m) only says where the edge must be looked for; there the closed-form matting of Levin et al. (pip: pymatting) decides from the real colours, so that bright marble veins between and beside the strands go and the strands stay. Only above his jaw: cloth and hands keep the net's edge. im = the untouched picture on the screen (uint8 BGR), face = tracked face outline on the screen, k = preview scale -> (float picture with the wall's light taken out of the edge, cut-out). 0.9 s for a full-size frame"""
    from pymatting import estimate_alpha_cf, estimate_foreground_ml
    o = im.astype(np.float32); h, w = m.shape
    if face is None: return o, m
    fx0, fy0 = face.min(0); fx1, fy1 = face.max(0); fw, fh = fx1 - fx0, fy1 - fy0; x0, x1, y0, y1 = int(max(0, fx0 - fw * .55)), int(min(w, fx1 + fw * .55)), int(max(0, fy0 - fh * .62)), int(min(h, fy1 + fh * .12))
    if x1 - x0 < 24 or y1 - y0 < 24: return o, m
    I, a = im[y0:y1, x0:x1], m[y0:y1, x0:x1]; E = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(n * k)) | 1,) * 2); u = fw / k / 330; q = np.round((face - (x0, y0)) * 16).astype(np.int32); f = np.zeros(a.shape, np.uint8); cv2.fillPoly(f, [q], 1, cv2.LINE_AA, 4)
    fg = cv2.erode(np.pad(np.uint8(a > .95), 40, 'edge'), E(41 * u))[40:-40, 40:-40] | cv2.erode(f, E(7)); far = cv2.dilate(np.uint8(a > .03), E(13 * u)) == 0; t = np.full(a.shape, .5); t[fg > 0] = 1; t[far] = 0; c = I[..., ::-1] / 255.
    try: al = estimate_alpha_cf(c, t)
    except Exception: return o, m
    F = estimate_foreground_ml(c, al)[..., ::-1].astype(np.float32) * 255; al = np.clip((al.astype(np.float32) - .16) / .68, 0, 1); al = al * al * (3 - 2 * al) * .6 + al * .4
    i_ = I.astype(np.float32); l = i_ @ np.float32((.114, .587, .299)); solid = np.uint8((l > 118) | ((i_[..., 2] - i_[..., 0] > 24) & (l > 58))) | f; solid = cv2.morphologyEx(np.pad(solid, 30, 'edge'), cv2.MORPH_OPEN, E(23 * u))[30:-30, 30:-30]; solid[:max(1, int(fy0 - y0 + .12 * fh))] = 0; solid = cv2.GaussianBlur(cv2.dilate(solid, E(9 * u)).astype(np.float32), (0, 0), max(.6, 2 * k))      # skin and cloth are whole things with a clear edge: there the net is right
    y = (np.arange(y0, y1) - fy0) / fh; g = np.clip((1.10 - y) / .10, 0, 1); g = np.float32(g * g * (3 - 2 * g))[:, None] * (1 - solid); m = m.copy(); m[y0:y1, x0:x1] = a * (1 - g) + al * g; e = (np.clip((1 - al) * 12, 0, 1) * g)[..., None]; r = o[y0:y1, x0:x1]; r[:] = r * (1 - e) + F * e; return o, m
