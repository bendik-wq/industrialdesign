"""The dive: the empty line under the contract is print. From above, 9 pixels a millimetre; twelve frames later 369, and the line is a sentence: WHO SIGNS THIS?
    python3 dive3d.py tile                       the sentence as a picture that repeats every STEP mm          -> $C3D/micro.png
    $BPY    dive3d.py mat LEVEL [SCALE SPP]      the paper under the lens: every cotton fibre is a curve, LEVEL = 123 or 369 pixels a mm   -> $C3D/dive/LEVEL.exr
    $BPY    contract3d.py render line 9,27,81    the sheet itself at three distances                          -> $RAW/line/, move to $C3D/dive/
    python3 dive3d.py run 297-341 SCALE OUTDIR   frames, linear light, half a shutter
Every level is evenly lit; the lamp is laid on in page millimetres, so nothing jumps between them. One mat of fibres for both levels, so they fit to the thread."""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contract3d as C
T = C.T; D_ = T + '/dive'; LX, LY, CX, CY = 91., C.LINEY, 540., 900.; WIDE, STEP = 935 / 369., 118 / 39.          # the sentence is 935 px wide in the end and stands 39 times on the line
FROM, TO, S0, S1 = 304, 316, 9., 369.; LEVELS = (9, 27, 81, 123, 369); TPM = 740                       # TPM = pixels a mm of the tile
def zoom(t): u = min(1., max(0., (t - FROM) / (TO - FROM))); return S0 * (S1 / S0) ** (u * u * (3 - 2 * u))
def tile():
    import cv2; from PIL import Image, ImageDraw, ImageFont
    w, h = int(round(STEP * TPM)), int(.40 * TPM); p = C.FONTS + 'StudyClaimS.ttf'; s = 'WHO SIGNS THIS?'; f = ImageFont.truetype(p, 400); b = f.getbbox(s, anchor='ls'); f = ImageFont.truetype(p, 400 * WIDE * TPM / (b[2] - b[0])); b = f.getbbox(s, anchor='ls'); cap = -f.getbbox('H', anchor='ls')[1]
    im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).text(((w - b[2] - b[0]) / 2, (h + cap) / 2), s, font=f, fill=255, anchor='ls'); a = np.asarray(im, np.float32); cv2.imwrite(T + '/micro.png', cv2.GaussianBlur(a, (0, 0), 1.5)); print('cap mm', cap / TPM, 'tile', w, h)
def fibres(w=9.4, h=16.6, cover=6.5, seed=5):
    """cotton as it settles on the wire: one fibre after the other lies down on those that are there. mm, middle at 0 -> points, radius, points per fibre"""
    r = np.random.default_rng(seed); g = 60.; gw, gh = int(w * g), int(h * g); Hm = np.zeros((gh, gw), np.float32); out, rad, num = [], [], []; area = 0.; k_ = np.exp(-np.linspace(-2, 2, 9) ** 2); k_ /= k_.sum()
    while area < cover * w * h:
        fine = r.random() < .45; ra = r.uniform(.0011, .0019) if fine else r.uniform(.0026, .0048); L = .12 + r.gamma(3., .20) if fine else .30 + r.gamma(3., .30); st = .030; n = max(6, int(L / st)); a = r.uniform(0, 2 * math.pi) + np.cumsum(r.normal(0, .060, n)) + np.cumsum(np.full(n, r.normal(0, .040))) + .34 * np.sin(np.arange(n) * r.uniform(.05, .22) + r.uniform(0, 6)); p = np.cumsum(np.stack([np.cos(a), np.sin(a)], 1) * st, 0); p += (r.uniform(-w / 2, w / 2), r.uniform(-h / 2, h / 2)) - p[n // 2]
        ix = np.clip(((p[:, 0] + w / 2) * g).astype(int), 0, gw - 1); iy = np.clip(((p[:, 1] + h / 2) * g).astype(int), 0, gh - 1); u = Hm[iy, ix]; q = np.pad(u, 4, mode='edge'); s = np.convolve(q, k_, 'valid'); z = np.maximum(s, u * .55 + s * .45) * (.80 if not fine else .92) + ra * .9          # it bends over what lies there and sinks in a little: wet cotton is pressed
        Hm[iy, ix] = np.maximum(Hm[iy, ix], z + ra * .8); Hm *= 1.; out.append(np.c_[p, z]); tw = 1 + .30 * np.sin(np.arange(n) * r.uniform(.25, .7) + r.uniform(0, 6)); rad.append(ra * tw * np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 3 + .3, 0, 1)); num.append(n); area += 2 * ra * L
    P = np.concatenate(out); P[:, 2] = P[:, 2] * .19 + .004 * np.cos(2 * math.pi * P[:, 1]) + .006          # pressed between rollers: a fifth of the relief; under it the wires of the mould, 1 mm apart, as on the whole sheet
    top = np.percentile(P[:, 2], 97); return P.astype(np.float32), np.concatenate(rad).astype(np.float32), np.array(num), float(np.percentile(P[:, 2], 90))          # calendered: the top is rolled flatter
def mat(level, scale=1., spp=48):
    import bpy, time; level = int(level); t0 = time.time(); P, R, num, top = fibres(); print('fibres', len(num), 'points', len(P), 'top', top, '%.0fs' % (time.time() - t0), flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data; cu = D.hair_curves.new('f'); cu.add_curves(num.tolist()); cu.points.foreach_set('position', P.ravel()); (cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', R); o = D.objects.new('f', cu); sc.collection.objects.link(o); sc.cycles_curves.shape = 'THICK'
    def material(name, paper, ink_):
        m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = lambda k, **p: [setattr(q, a, b) for q in (t.nodes.new('ShaderNode' + k),) for a, b in p.items()] and t.nodes[-1] or t.nodes[-1]; ln = t.links.new
        g = n('NewGeometry'); s = n('SeparateXYZ'); ln(g.outputs['Position'], s.inputs[0]); nz = n('TexNoise'); nz.inputs['Scale'].default_value = 22.; nz.inputs['Detail'].default_value = 3.; ln(g.outputs['Position'], nz.inputs['Vector'])
        co = n('CombineXYZ'); u = n('MapRange'); ln(s.outputs[0], u.inputs[0]); [setattr(u.inputs[i], 'default_value', v) for i, v in ((1, -STEP / 2), (2, STEP / 2), (3, 0.), (4, 1.))]; u.clamp = False; v = n('MapRange'); ln(s.outputs[1], v.inputs[0]); [setattr(v.inputs[i], 'default_value', q) for i, q in ((1, -.20), (2, .20), (3, 0.), (4, 1.))]; v.clamp = False; fr = n('Math', operation='FRACT'); ln(u.outputs[0], fr.inputs[0]); ln(fr.outputs[0], co.inputs[0]); ln(v.outputs[0], co.inputs[1])
        im = n('TexImage', extension='CLIP'); im.image = D.images.get('micro') or D.images.load(T + '/micro.png'); im.image.name = 'micro'; im.image.colorspace_settings.name = 'Non-Color'; ln(co.outputs[0], im.inputs[0])
        dp = n('MapRange'); ln(s.outputs[2], dp.inputs[0]); [setattr(dp.inputs[i], 'default_value', q) for i, q in ((1, top * .30), (2, top * .72), (3, .35), (4, 1.))]          # the ink sits on the upper fibres, less of it reaches the depth
        a = n('Math', operation='MULTIPLY_ADD'); ln(nz.outputs[0], a.inputs[0]); a.inputs[1].default_value = .34; a.inputs[2].default_value = -.17; b = n('Math', operation='ADD'); ln(im.outputs[0], b.inputs[0]); ln(a.outputs[0], b.inputs[1]); e = n('MapRange', interpolation_type='SMOOTHSTEP'); ln(b.outputs[0], e.inputs[0]); [setattr(e.inputs[i], 'default_value', q) for i, q in ((1, .34), (2, .66), (3, 0.), (4, .985))]; k = n('Math', operation='MULTIPLY'); ln(e.outputs[0], k.inputs[0]); ln(dp.outputs[0], k.inputs[1])
        c = n('Mix', data_type='RGBA'); ln(k.outputs[0], c.inputs[0]); c.inputs[6].default_value = (*paper, 1); c.inputs[7].default_value = (*ink_, 1); bs = n('BsdfPrincipled'); ln(c.outputs[2], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .55; bs.inputs['Specular IOR Level'].default_value = .30; tr = n('BsdfTranslucent'); ln(c.outputs[2], tr.inputs[0]); mx = n('MixShader'); mx.inputs[0].default_value = .30; ln(bs.outputs[0], mx.inputs[1]); ln(tr.outputs[0], mx.inputs[2]); q = n('OutputMaterial'); ln(mx.outputs[0], q.inputs[0]); return m
    cu.materials.append(material('cotton', (.86, .84, .79), (.012, .011, .012))); bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); bpy.context.object.data.materials.append(material('bed', (.60, .575, .53), (.03, .028, .028)))
    w = 1080 / level; cam = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = w * 1920 / 1080 if 0 else w; cam.location = (0, -(960 - CY) / level, 30); cam.data.clip_end = 100
    def lamp(loc, size, e, col): l = D.lights.new('l', 'AREA'); l.size = size; l.energy = e; l.color = col; q = D.objects.new('l', l); q.location = loc; from mathutils import Vector; q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = (-Vector(loc)).to_track_quat('-Z', 'Y'); sc.collection.objects.link(q)
    lamp((-150, 95, 150), 60, 1.2e6, (1., .955, .895)); lamp((60, -30, 150), 120, 6e4, (1., 1., 1.))
    y = sc.cycles; sc.render.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(spp); y.use_adaptive_sampling = False; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.max_bounces = 5; y.diffuse_bounces = 4; y.transmission_bounces = 4; y.sample_clamp_indirect = 4
    R_ = sc.render; R_.threads_mode = 'FIXED'; R_.threads = int(os.environ.get('THR', 2)); R_.resolution_x, R_.resolution_y = 1080, 1920; R_.resolution_percentage = int(round(100 * float(scale))); R_.image_settings.file_format = 'OPEN_EXR'; R_.image_settings.color_depth = '16'; R_.image_settings.color_mode = 'RGB'; sc.view_settings.view_transform = 'Raw'; os.makedirs(D_, exist_ok=True); R_.filepath = f'{D_}/{level:05d}.exr'; bpy.ops.render.render(write_still=True); print(f'FRAME mat {level} {time.time() - t0:.0f}s')
# ---------------------------------------------------------------- the frames
def level(z, scale):
    """an evenly lit level, linear, paper = 1 -> picture"""
    import OpenEXR, cv2; cv2.setNumThreads(int(os.environ.get('THR', 2))); c = OpenEXR.File(f'{D_}/{z:05d}.exr').channels(); a = np.clip((c.get('RGB') or c.get('RGBA')).pixels[..., :3].astype(np.float32), 0, 9); s = cv2.resize(a, (108, 192), interpolation=cv2.INTER_AREA); m = s.max(2); ok = (m > np.percentile(m, 55) * .8).astype(np.float32); q = [cv2.GaussianBlur(v, (0, 0), 16) for v in [ok] + [s[..., i] * ok for i in range(3)]]; lo = np.stack([v / np.maximum(q[0], 1e-3) for v in q[1:]], -1); a = a / cv2.resize(lo, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
    k = {9: .65, 27: .5, 81: .5}.get(z, .6); lo_ = .45 if z < 100 else .20; w = np.clip((a.min(2, keepdims=True) - lo_) / .30, 0, 1); w *= w * (3 - 2 * w)
    if z > 100: Y = np.abs((np.arange(a.shape[0]) + .5) * 1920 / a.shape[0] - CY) / z; w = np.maximum(w, np.float32(np.clip((Y - .10) / .03, 0, 1))[:, None, None])          # away from the sentence the dark pits between the threads calm down too
    a += (a - 1) * (k - 1) * w          # calmer paper, the ink as it is
    return a
_L = {}
def light(X, Y, z):
    """the lamp on the page, mm: only the empty line; near, only the sentence, brightest at its left half"""
    s = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); far = s(LY - 21, LY - 12, Y) * s(LY + 14, LY + 5, Y) * s(20, 34, X) * (1 - .78 * s(70, 190, X)); w = 1080 / z; u, v = (X - LX) / w, (Y - LY) / w; near = np.exp(-((u + .10) / .52) ** 2 - (v / .46) ** 2) * (1 - .25 * s(.1, .5, u)); q = s(math.log(14), math.log(80), math.log(z)); return .004 + far * (1 - q) + near * q
def view(z, W, H):
    import cv2; k = W / 1080; P = None
    for l in LEVELS:
        if l / z < .30: _L.pop(l, None); continue          # behind us for good, frees memory
        if l / z > 3.4 and P is not None: continue
        a = _L.setdefault(l, level(l, 1)); s = z / l * W / a.shape[1]; M = np.float32([[s, 0, CX * k - CX * a.shape[1] / 1080 * s], [0, s, CY * k - CY * a.shape[1] / 1080 * s]]); w = cv2.GaussianBlur(a, (0, 0), .42 / s) if s < .7 else a; q = cv2.warpAffine(w, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if P is None: P = q; continue
        h_, w_ = 540 * z / l * k, 960 * z / l * k; x = np.arange(W) + .5 - CX * k; y = np.arange(H) + .5 - CY * k; cy = (960 - CY) * z / l * k; e = lambda v, r: np.clip((r - np.abs(v)) / (.30 * r) , 0, 1); m = (e(x, h_)[None] * e(y - cy, w_)[:, None]).astype(np.float32); m = m * m * (3 - 2 * m)
        if h_ >= W / 2 * .999 and w_ >= (H / 2 + abs(cy)) * .99 or z >= l * .999: m[:] = 1          # it fills the picture
        t = min(1., max(0., (math.log(z / l) - math.log(.42)) / math.log(1.6))); P = P * (1 - (m * t)[..., None]) + q * (m * t)[..., None]
    x = LX + (np.arange(0, W, 4) + 2 - CX * k) / (z * k); y = LY + (np.arange(0, H, 4) + 2 - CY * k) / (z * k); X, Y = np.meshgrid(x, y); return P * cv2.resize(light(X, Y, z).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
def frame(n, W, H):
    """linear, half a shutter"""
    a, b = zoom(n - .25), zoom(n + .25); m = 1 if b / a < 1.0005 else int(min(40, 6 + 90 * math.log(b / a)))
    return sum(view(zoom(n - .25 + (i + .5) / m * .5), W, H) for i in range(m)) / m
def run(fr, scale=1, out=None):
    import cv2; W, H = int(1080 * float(scale)), int(1920 * float(scale)); out = out or f'{C.LF}/hero/line'; os.makedirs(out, exist_ok=True); last = None
    for n in C.frames(fr):
        key = (zoom(n - .25), zoom(n + .25)); y = last[1] if last and last[0] == key else C.develop(frame(n, W, H) * np.float32((.66, .619, .558)))[..., ::-1]; last = (key, y)
        if 'hero4k' in out: r = np.random.default_rng(n); cv2.imwrite(f'{out}/{n:05d}.jpg', np.clip(y * 255 + r.random(y.shape, np.float32) - r.random(y.shape, np.float32) + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        else: cv2.imwrite(f'{out}/{n:05d}.png', (np.clip(y, 0, 1) * 65535 + .5).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 3])
        print(n, round(zoom(n), 1), flush=True)
if __name__ == '__main__': dict(tile=tile, mat=mat, run=run)[sys.argv[1]](*sys.argv[2:])
