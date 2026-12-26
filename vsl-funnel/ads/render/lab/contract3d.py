"""THE CONTRACT: one paper, one stamp, one pen, one lacquer table, five cameras (Blender Cycles). How-to: contract3d.md
    python3 contract3d.py tex                                    prints, ink, fibre, lacquer, backdrop as pictures -> $LF/tmp/c3d
    $BPY contract3d.py render SHOT FRAMES [SCALE SPP]            SHOT = stamp line slide deal sign, FRAMES = 11 or 0-31 or 0,6,11   -> tmp/c3d/raw/SHOT/FFFFF.exr
    python3 contract3d.py grade SHOT FRAMES [OUTDIR]             light -> display, 16 bit png (default $LF/hero/SHOT)
    python3 contract3d.py run SHOT FRAMES [SCALE SPP OUTDIR]     both, resumable, raw files are removed again
Metres. Page A4, x to the right, y to the head of the page, z up, middle of the page at 0, table at z = 0. Page positions in mm from its top left corner."""
import sys, os, math, subprocess
import numpy as np
LF = os.environ['LF']; T = LF + '/tmp/c3d'; RAW = os.environ.get('RAW', T + '/raw'); FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../remotion/public/fonts/')
PW, PH = 210., 297.; K = 28                                 # page mm, pixels per mm of the print
STC, STR, STS = (107., 146.), 4.5, (128., 38.)              # stamp: middle on the page, turn in degrees, picture size in mm
SGO, SGS = (30., 172.), (150., 56.)                         # signature picture: top left corner on the page, size
LINEY, LINE2 = 208., 268.                                   # the vendor's line, the buyer's
TH = .00038; NS = 6                                         # sheet thickness, sheets in the stack
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mixv(a, b, p): return tuple(x * (1 - p) + y * p for x, y in zip(a, b))
# ================================================================ pictures
def tex():
    import cv2; from PIL import Image, ImageDraw, ImageFont
    os.makedirs(T, exist_ok=True); r = np.random.default_rng(7); G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
    def noise(h, w, px):
        a = cv2.resize(r.standard_normal((int(h / px) + 3, int(w / px) + 3)).astype(np.float32), None, fx=px, fy=px, interpolation=cv2.INTER_CUBIC)[:h, :w]; return a / a.std()
    def save(n, a, bits=8): m = 255 if bits == 8 else 65535; cv2.imwrite(f'{T}/{n}.png', np.clip(a * m + .5, 0, m).astype(np.uint8 if bits == 8 else np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    def font(name, mm, k=K, wght=None):
        f = ImageFont.truetype(FONTS + name, int(round(mm * k)))
        if wght: f.set_variation_by_axes([wght])
        return f
    # ---- the page
    im = Image.new('L', (int(PW * K), int(PH * K)), 0); d = ImageDraw.Draw(im); BR, FT = 'Boardroom-Bold.otf', 'Figtree-var.ttf'
    def text(s, x, y, f, v=255, tr=0., right=False):        # baseline at y; tr = tracking in mm
        wd = sum(f.getlength(c) for c in s) + tr * K * (len(s) - 1) if tr else f.getlength(s); X = x * K - (wd if right else 0)
        if not tr: d.text((X, y * K), s, font=f, fill=v, anchor='ls'); return wd / K
        for c in s: d.text((X, y * K), c, font=f, fill=v, anchor='ls'); X += f.getlength(c) + tr * K
        return wd / K
    def rule(x0, x1, y, th, v=255): d.rectangle((x0 * K, (y - th / 2) * K, x1 * K, (y + th / 2) * K), fill=v)
    syl = 'ta re mi on ve sal ter con pu dit am ne ro lis et qua por sen di um fa cor te nal is ob ex ma ri tu'.split()
    def para(x0, x1, y, n, mm=2.55, lead=4.35, last=.6, v=205):     # words that mean nothing, set like a contract
        f = font(FT, mm, wght=400)
        for i in range(n):
            w_ = (x1 - x0) * (last if i == n - 1 else 1.); words = []; L = 0
            while L < w_ - 4: s = ''.join(r.choice(syl, r.integers(1, 5))); words.append(s); L = f.getlength(' '.join(words)) / K
            if len(words) > 1 and L > w_: words.pop()
            if i == 0: words[0] = words[0].capitalize()
            lw = [f.getlength(s) for s in words]; gap = (w_ * K - sum(lw)) / max(1, len(words) - 1) if i < n - 1 else f.getlength(' ') * 1.05; X = x0 * K
            for s, q in zip(words, lw): d.text((X, (y + i * lead) * K), s, font=f, fill=v, anchor='ls'); X += q + gap
            if i == n - 1: d.text((X - gap, (y + i * lead) * K), '.', font=f, fill=v, anchor='ls')
    L0, L1 = 32., 178.
    def fit(s, w, name, mm): f = font(name, mm); return font(name, mm * w * K / f.getlength(s))
    f = fit('BUSINESS PURCHASE AGREEMENT', L1 - L0, BR, 8.); text('BUSINESS PURCHASE AGREEMENT', L0, 33, f); rule(L0, L1, 38.5, .45); para(L0, L1, 46.5, 4)
    h = font(FT, 3.5, wght=700); b = font(FT, 4.1, wght=600); bl = font(FT, 4.1, wght=400)
    text('1', L0, 71, h); para(L0 + 9, L1, 71, 3, last=.8); text('2', L0, 89.5, h); text('Purchase price', L0 + 9, 89.5, h)
    f = fit('100% VENDOR FINANCE', L1 - L0, 'Boardroom-Black.otf', 11.); text('100% VENDOR FINANCE', L0, 105.5, f)
    rule(L0, L1, 111.5, .22, 190); w_ = text('Deposit:', L0, 118.2, bl); text('none', L0 + w_ + 1.6, 118.2, b); w_ = text('Paid:', 108, 118.2, bl); text('over time', 108 + w_ + 1.6, 118.2, b); rule(L0, L1, 122.4, .22, 190)
    text('3', L0, 131, h); para(L0 + 9, L1, 131, 8, last=.45, v=135); text('4', L0, 171, h); para(L0 + 9, L1, 171, 3, last=.55, v=160)
    rule(L0, 150, LINEY, .34); text('Vendor signature', L0, LINEY + 6.4, font(FT, 4.4, wght=500))
    keep_ = im.copy(); para(L0, L1, 240, 7, mm=2.3, lead=3.9, v=180); im.paste(keep_)      # (drawn once and thrown away: the dice of everything after stay as they were)
    r0 = r; r = np.random.default_rng(21); rule(L0, 162, LINE2, .34); text('Buyer', L0, LINE2 + 5.6, font(FT, 3.7, wght=500)); r = r0
    I = np.asarray(im, np.float32) / 255; P = I * np.clip(1.02 - .05 * noise(*I.shape, 9), .8, 1); P = P * .55 + np.clip((G(I, 1.) - .5 + noise(*I.shape, 3) * .04) * 3 + .5, 0, 1) * np.maximum(I, .45) * .45; save('print', P * (G(I, 1.) > .02)); save('press', cv2.resize(G(I, 2.), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 16); del P, I
    # ---- cotton: relief of felt and fibres, 80 mm, tiles
    N = 4096; k = N / 80.; a = np.zeros((N, N), np.float32)
    def wrapn(px): m = int(N / px); q = r.standard_normal((m, m)).astype(np.float32); q = np.pad(q, 4, mode='wrap'); s = N / m; q = cv2.resize(q, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); o = int(4 * s); q = q[o:o + N, o:o + N]; return q / q.std()
    felt = wrapn(k * .9) * .55 + wrapn(k * .42) * .5 + wrapn(k * 2.6) * .35 + wrapn(k * 9) * .25
    for lay in range(5):
        F = np.zeros((N, N), np.uint8)
        for _ in range(17000):
            L = r.gamma(3., .42) * k; an = r.uniform(0, 6.283); cu = r.normal(0, 1.1); t = np.linspace(0, 1, 7); aa = an + cu * t + r.normal(0, .25, 7).cumsum() * .5; pt = np.stack([np.cos(aa), np.sin(aa)], 1).cumsum(0) * L / 7 + r.uniform(0, N, 2)
            for ox in ((0,) if 60 < pt[:, 0].min() and pt[:, 0].max() < N - 60 else (-N, 0, N)):
                for oy in ((0,) if 60 < pt[:, 1].min() and pt[:, 1].max() < N - 60 else (-N, 0, N)): cv2.polylines(F, [((pt + (ox, oy)) * 16).astype(np.int32)], False, int(r.integers(70, 255)), int(r.integers(1, 3)), cv2.LINE_AA, 4)
        a = np.maximum(a * .82, G(F.astype(np.float32) / 255, .8))
    H_ = felt * .34 + a * .9; H_ = (H_ - H_.min()) / (H_.max() - H_.min()); H_ = np.clip((H_ - np.quantile(H_, .001)) / (np.quantile(H_, .999) - np.quantile(H_, .001)), 0, 1); save('fibre', H_, 16)
    # ---- the impression
    ks = 40; w, h = int(STS[0] * ks), int(STS[1] * ks); im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); m_ = 2.; bx = lambda i, th, rad: (d.rounded_rectangle((i * ks, i * ks, w - i * ks, h - i * ks), rad * ks, outline=255, width=int(th * ks)))
    bx(m_, 1.7, 1.6); bx(m_ + 2.6, .45, .7); f = ImageFont.truetype(FONTS + 'Boardroom-Black.otf', 1000); q = (w - 2 * (m_ + 6.6) * ks) / f.getlength('IMPOSSIBLE'); f = ImageFont.truetype(FONTS + 'Boardroom-Black.otf', int(1000 * q)); bb = f.getbbox('IMPOSSIBLE', anchor='ls'); wi = Image.new('L', (w, h), 0); ImageDraw.Draw(wi).text(((w - bb[2] - bb[0]) / 2, (h - bb[3] - bb[1]) / 2), 'IMPOSSIBLE', font=f, fill=255, anchor='ls'); sy = 1.34
    M = np.maximum(np.asarray(im, np.float32), cv2.warpAffine(np.asarray(wi, np.float32), np.float32([[1, 0, 0], [0, sy, h / 2 * (1 - sy)]]), (w, h), flags=cv2.INTER_CUBIC)).clip(0, 255) / 255; save('die', cv2.flip(M, 1)); y, x = np.mgrid[0:h, 0:w].astype(np.float32); x /= w; y /= h
    wob = noise(h, w, 5) * .10 + noise(h, w, 16) * .16 + noise(h, w, 60) * .10; S = np.clip((G(M, 3.2) - .47 + wob * .32) * 4.5 + .5, 0, 1)       # worn rubber: soft, uneven edge
    di = cv2.distanceTransform((S > .5).astype(np.uint8), cv2.DIST_L2, 5) / ks; fib = np.tile(cv2.resize(H_, None, fx=ks / k, fy=ks / k), (2, 2))[:h, :w]
    pr = 1.06 - .50 * smooth(.70, 1.18, x * .8 + y * .42) - .38 * smooth(.16, 0, x) * smooth(.35, .9, y) + noise(h, w, 420) * .13 + noise(h, w, 150) * .07            # pressure: one corner carried less
    rim = np.exp(-di / .16); body = .76 + .08 * noise(h, w, 26) + .04 * noise(h, w, 9) + .09 * noise(h, w, 120); D = S * np.clip(body * pr + .34 * rim * pr, 0, 1.2)
    hole = np.clip((fib + .50 * pr + .10 * noise(h, w, 12) * .5 - .57) * 6, 0, 1); D *= hole; miss = np.clip((noise(h, w, 34) + noise(h, w, 11) * .5 - 2.45) * 3, 0, 1); D *= 1 - .85 * miss
    out_ = np.clip(G(M, 7) - M, 0, 1) * np.clip(noise(h, w, 30) - .6, 0, 1) * .22 * pr; D = np.clip(D + out_, 0, 1.2) / 1.2; save('stamp', D, 16); save('stampress', cv2.resize(G(M, 5.) * np.clip(pr, .3, 1.1) / 1.1, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 16)
    # ---- I and M go back out of the paper: when the ink leaves each spot, 0..1 (half scale, 1 = never). Middle of the strokes first, along fibres, the rims last
    r0 = r; r = np.random.default_rng(33); x0 = (w - bb[2] - bb[0]) / 2; xi, xm = (int(x0 + f.getlength(c) - .02 * ks) for c in ('I', 'IM')); BK = np.ones((h, w), np.float32); TA = np.zeros((h, w), np.float32); mm_ = M > .4; mm_[:int(5.4 * ks)] = 0; mm_[-int(5.4 * ks):] = 0; mm_[:, :int(6 * ks)] = 0; dd = cv2.distanceTransform(mm_.astype(np.uint8), cv2.DIST_L2, 5) / ks; nn = noise(h, w, 74) * .62 + noise(h, w, 34) * .34; fb = G(fib, 5); yy_ = np.mgrid[0:h, 0:w][0] / h
    for a, b, t0, t1 in ((int(6.2 * ks), xi, 0., .60), (xi, xm, .28, 1.)):
        q = np.s_[int(6 * ks):h - int(6 * ks), a:b]; v = (1 - np.clip(dd[q] / 2.1, 0, 1)) ** 1.5 * .95 + nn[q] * .085 + fb[q] * .16 + .16 * (yy_[q] - .5) + .30 * np.linspace(0, 1, b - a)[None]; v = G(v.astype(np.float32), 9); ins = dd[q] > .02; e = np.sort(v[ins]); BK[q] = (t0 + (t1 - t0) * np.interp(v, e, np.linspace(0, 1, len(e)))) / 2
    save('back', cv2.GaussianBlur(BK, (0, 0), 2.), 16); r = r0; print('I ends', xi / ks, 'M ends', xm / ks)
    # ---- the signature: a stroke, no letters. time map (when the nib was there) + ink
    p, tm, wd = sigpath(); ks = 30; w, h = int(SGS[0] * ks), int(SGS[1] * ks); TM = np.ones((h, w), np.float32); DK = np.zeros((h, w), np.float32); pu = np.stack([(p[:, 0] - SGO[0]) * ks, (p[:, 1] - SGO[1]) * ks], 1)
    for i in range(len(p) - 1, -1, -1):
        c = tuple(int(v * 16) for v in pu[i]); R = int(wd[i] / 2 * ks * 16); cv2.circle(TM, c, R + 40, float(tm[i]), -1, cv2.LINE_8, 4); cv2.circle(DK, c, R, 1., -1, cv2.LINE_AA, 4)
    wob = noise(h, w, 4) * .10 + noise(h, w, 13) * .08; DK = np.clip((G(DK, 1.3) - .45 + wob * .4) * 3.5 + .5, 0, 1); di = cv2.distanceTransform((DK > .5).astype(np.uint8), cv2.DIST_L2, 5) / ks; save('sigt', TM / 3, 16); save('sigd', DK * (.90 + .10 * np.exp(-di / .1)), 16); save('sigh', np.clip(di / .45, 0, 1) ** .6, 16)
    # ---- lacquer: wiping arcs, haze, 600 mm
    N = 4096; k = N / .6 / 1000; a = np.zeros((N, N), np.uint8)
    for _ in range(2600): c = r.uniform(-.3, 1.3, 2) * N; R = r.uniform(30, 260) * k; s = r.uniform(0, 360); cv2.ellipse(a, (int(c[0] * 16), int(c[1] * 16)), (int(R * 16), int(R * r.uniform(.8, 1) * 16)), 0, s, s + r.uniform(4, 40), int(r.integers(20, 160)), 1, cv2.LINE_AA, 4)
    hz = noise(N, N, 700) * .5 + noise(N, N, 260) * .35 + noise(N, N, 90) * .2; st = cv2.warpAffine(noise(N, N, 60), cv2.getRotationMatrix2D((N / 2, N / 2), 24, 1), (N, N), borderMode=cv2.BORDER_REFLECT); st = cv2.blur(st, (401, 1)); hz = hz + st / st.std() * .35
    du = np.zeros((N, N), np.uint8)
    for _ in range(520): cv2.circle(du, (int(r.uniform(0, N) * 16), int(r.uniform(0, N) * 16)), int(r.gamma(2., .32) * 16), int(r.integers(40, 150)), -1, cv2.LINE_AA, 4)
    for _ in range(26): t = np.linspace(0, 1, 9); aa = r.uniform(0, 6.28) + r.normal(0, 1.4) * t; pt = np.stack([np.cos(aa), np.sin(aa)], 1).cumsum(0) * r.uniform(1, 3.6) + r.uniform(0, N, 2); cv2.polylines(du, [(pt * 16).astype(np.int32)], False, 110, 1, cv2.LINE_AA, 4)
    cv2.imwrite(f'{T}/lacquer.png', np.dstack([du, a, np.clip(hz * 45 + 110, 0, 255).astype(np.uint8)]))            # R haze, G scratches, B dust
    # ---- the room behind, from the stage
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import studio
    q = sum(studio.load(k) * g for k, g in (('city', 1.05), ('sky', .45), ('warm', .5)))[..., ::-1]; np.save(T + '/back.npy', q.astype(np.float32))
def sigpath():
    """a signature that spells nothing: points in page mm, time 0..1, width in mm"""
    q = np.array([(-4, 1), (6, 6), (20, 17), (29, 26), (27, 29), (20, 22), (12, 9), (8, -3), (12, -6), (21, 3), (30, 15), (34, 18), (33, 11), (30, 3), (33, 2), (38, 7), (41, 7.5), (41, 3.4), (45, 3.2), (50, 5.6), (53, 3.6), (58, 3.2), (63, 5), (70, 14), (77, 26), (76, 28), (70, 17), (62, 1), (54, -9), (44, -11), (40, -7), (52, -2), (72, 2), (92, 6), (112, 12)], float)
    P = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); out = []
    for i in range(1, len(P) - 2):                          # centripetal curve through the points
        a, b, c, e = P[i - 1:i + 3]; t = np.linspace(0, 1, 60, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t ** 2 + (3 * b - a - 3 * c + e) * t ** 3))
    c = np.vstack(out); c[:, 0] += c[:, 1] * .10; s = np.r_[0, np.hypot(*np.diff(c, axis=0).T).cumsum()]; n = 5000; u = np.linspace(0, s[-1], n); c = np.stack([np.interp(u, s, c[:, 0]), np.interp(u, s, c[:, 1])], 1)
    k = np.ones(41) / 41; c = np.stack([np.convolve(np.pad(v, 20, mode='edge'), k, 'valid') for v in c.T], 1); d1 = np.gradient(c, axis=0); d2 = np.gradient(d1, axis=0); cur = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / (np.hypot(*d1.T) ** 3 + 1e-12)
    v = (cur + .035) ** -.36; v = np.convolve(np.pad(v, 60, mode='edge'), np.ones(121) / 121, 'valid'); v *= np.clip(np.linspace(0, 1, n) / .02, .4, 1); t = np.r_[0, (1 / v)[1:].cumsum()]; t /= t[-1]        # a hand is slow in tight turns
    dn = np.clip(-np.gradient(c[:, 1]) / (np.hypot(*d1.T) + 1e-9), 0, 1); w = .80 + .74 * dn - .18 * (v / v.max()); w = np.convolve(np.pad(w, 60, mode='edge'), np.ones(121) / 121, 'valid'); w *= smooth(-.004, .012, np.linspace(0, 1, n)) * (1 - .75 * smooth(.93, 1., np.linspace(0, 1, n)))
    return np.stack([38 + c[:, 0], LINEY - 1.2 - c[:, 1]], 1), t, np.maximum(w, .16)
# ================================================================ light -> display
def frames(s): return [f for q in s.split(',') for f in (range(int(q.split('-')[0]), int(q.split('-')[-1]) + 1))]
def raw(shot, f):
    import OpenEXR; p = f'{RAW}/{shot}/{f:05d}.exr'
    if not os.path.exists(p): return None
    c = OpenEXR.File(p).channels(); return np.clip(np.nan_to_num((c.get('RGB') or c.get('RGBA')).pixels[..., :3].astype(np.float32)), 0, 60)
def camera(o, W, H):
    """3 x 4: world metres -> pixel, for a state"""
    c = o['cam']; e, a = math.radians(c['el']), math.radians(c['az']); z = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); p = np.array(c['aim'], float) + c['d'] * z; x = np.cross((0, 0, 1.), z); x /= np.linalg.norm(x); y = np.cross(z, x); r = math.radians(c['roll']); x, y = x * math.cos(r) + y * math.sin(r), y * math.cos(r) - x * math.sin(r)
    f = o['lens'] / 24 * W; Q = np.stack([x, y, -z]); Q = np.c_[Q, -Q @ p]; return np.stack([f * Q[0] + W / 2 * Q[2], -f * Q[1] + H / 2 * Q[2], Q[2]])
def path():
    global PATH
    if PATH is None: PATH = sigpath()
def page_to_frame(shot, t, W, H):
    """3 x 3: page metres (x, y on the top sheet) -> pixel, and the corners of the page. The camera is ours, so nothing has to be tracked"""
    path(); o = state(shot, float(t)); dx, dy, dr = o['doc']; P = camera(o, W, H) @ np.array([[math.cos(dr), -math.sin(dr), dx], [math.sin(dr), math.cos(dr), dy], [0, 0, TOP], [0, 0, 1]]); q = P @ np.array([(-.105, .1485, 1), (.105, .1485, 1), (.105, -.1485, 1), (-.105, -.1485, 1)]).T; return P, (q[:2] / q[2]).T
def buyer(fr):
    """the two ends of the buyer's line in 1080 x 1920, for the words of the edit -> hero/finale/line.json"""
    import json; path(); X = np.array([(32 - PW / 2) / 1000, (162 - PW / 2) / 1000]); Y = np.full(2, (PH / 2 - LINE2) / 1000); Q = np.c_[X, Y, TOP + curl(X, Y, NS - 1, {}), np.ones(2)]; o = {}
    for f in frames(fr): q = camera(state('finale', float(f)), 1080, 1920) @ Q.T; o[str(f)] = [round(float(v), 2) for v in (q[:2] / q[2]).T.ravel()]
    os.makedirs(LF + '/hero/finale', exist_ok=True); json.dump(o, open(LF + '/hero/finale/line.json', 'w')); print(o)
def cover(shot, f, W, H, w, h, ox, oy):
    """1 where stamp or pen may stand before the page during the shutter, with their blur"""
    import cv2; path(); m = np.zeros((h, w), np.uint8); k = W / 1080
    def hull(o, X, r):
        q = camera(o, W, H) @ np.c_[X, np.ones(len(X))].T; ok = q[2] > .02
        if ok.sum() > 2: q = (q[:2, ok] / q[2, ok]).T - (ox, oy); q = np.concatenate([q + (r * math.cos(a), r * math.sin(a)) for a in np.arange(8) * math.pi / 4]); cv2.fillConvexPoly(m, cv2.convexHull(np.round(np.clip(q, -9000, 9000)).astype(np.int32)), 1)
    for t in (f - .27, f, f + .27):
        o = state(shot, t)
        if o['stamp']:
            g = o['stamp']; a, b = -math.radians(g['tilt']), math.radians(STR); R = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); c = at(*STC, TOP + g['h'] - g['dent']) + (g['dx'], g['dy'], 0) + np.array([0, .019 * (1 - math.cos(a)), .019 * math.sin(-a) * (g['tilt'] > 0)]); r = (10 + 260 * g['h']) * k
            hull(o, np.array([(x, y, z) for x in (-.065, .065) for y in (-.020, .020) for z in (0, .0265)]) @ R.T + c, r); hull(o, np.array([(.018 * math.cos(u), .018 * math.sin(u), z) for u in np.arange(8) * math.pi / 4 for z in (.02, .1)]) @ R.T + c, r)
        if o.get('rev', -9.) > -.4 and o['rev'] < 1.1: b = math.radians(STR); hull(o, np.array([(math.cos(b) * u_ - math.sin(b) * v_, math.sin(b) * u_ + math.cos(b) * v_, 0) for u_ in (-.0585, -.0275) for v_ in (-.0125, .0125)]) + at(*STC, TOP), 2 * k)      # letters on their way out: every frame its own
        if o['pen']:
            g = o['pen']; le, tu = math.radians(g['lean']), math.radians(g['turn']); ax = np.array([math.cos(tu) * math.sin(le), math.sin(tu) * math.sin(le), math.cos(le)])
            for z0, z1 in ((0, .022), (.02, .05), (.05, .145)): hull(o, np.array([np.array(g['p']) + ax * z + np.array(v) * (.001 + .008 * min(z / .02, 1)) for z in (z0, z1) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]), (12 + 260 * z1) * k)
    return m
def steady(shot, f, n=2):
    """few samples boil, most of all in the wet ink. The neighbours are laid on this frame along the page and averaged where they agree; what moves over the page (stamp, pen, their shadows) stays alone"""
    import cv2; x = raw(shot, f); h, w = x.shape[:2]; W, H, ox, oy = w, h, 0., 0.
    if os.environ.get('CROP'): a, b, c, d = (float(v) for v in os.environ['CROP'].split(',')); W, H = w / (b - a), h / (d - c); ox, oy = a * W, (1 - d) * H
    S = np.array([[1, 0, -ox - .5], [0, 1, -oy - .5], [0, 0, 1.]]); P0, q = page_to_frame(shot, f, W, H); P0 = S @ P0; page = np.zeros((h, w), np.float32); cv2.fillConvexPoly(page, np.round(q - (ox, oy)).astype(np.int32), 1.); page = np.clip(cv2.GaussianBlur(cv2.erode(page, np.ones((9, 9))), (0, 0), 3) * 2 - 1, 0, 1); en = lambda v: np.sqrt(np.minimum(v, 1.5)); e0 = en(x); free = lambda g: 1 - cover(shot, g, W, H, w, h, ox, oy).astype(np.float32); F0 = free(f); sg = .010 + .03 * np.minimum(cv2.GaussianBlur(e0.max(2), (0, 0), 3.5 * W / 1080), .9); A = x.copy(); B = np.ones((h, w), np.float32)
    for k in range(-n, n + 1):
        y = raw(shot, f + k) if k and state(shot, float(f + k)).get('gone', 0.) == state(shot, float(f)).get('gone', 0.) else None
        if y is None or y.shape != x.shape: continue
        M = P0 @ np.linalg.inv(S @ page_to_frame(shot, f + k, W, H)[0]); fr = F0 * (cv2.warpPerspective(free(f + k), M, (w, h)) > .99); y = np.maximum(cv2.warpPerspective(y, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(-9, -9, -9)), -1); ok = (cv2.erode(y.min(2), np.ones((5, 5))) > -.5).astype(np.float32); y = np.maximum(y, 0)
        d = np.abs(cv2.GaussianBlur(en(y) - e0, (0, 0), 3.5 * W / 1080)).max(2); g = page * ok * fr * np.exp(-(d / sg) ** 2); g = cv2.erode(g, np.ones((5, 5))); A += y * g[..., None]; B += g
    return A / B[..., None]
def grade(shot, fr, out=None):
    """16 bit png; into a folder below hero4k: 8 bit jpg, dithered, no colour subsampling"""
    import cv2; out = out or f'{LF}/hero/{shot}'; os.makedirs(out, exist_ok=True)
    for f in frames(fr):
        y = develop(steady(shot, f, 0 if shot == 'finale' and f == 900 else 2) if shot != 'lab' else raw(shot, f))[..., ::-1]
        if 'hero4k' in out: r = np.random.default_rng(f); y = y * 255 + r.random(y.shape, np.float32) - r.random(y.shape, np.float32); cv2.imwrite(f'{out}/{f:05d}.jpg', np.clip(y + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        else: cv2.imwrite(f'{out}/{f:05d}.png', (y * 65535 + .5).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 3])
def lookthrough(W, H):
    """what a sheet lets through when a lamp stands behind it, in the pixels of the shot `held`: paper (cloudy, fibres), print and stamp as optical densities. W x H x 3, 1 = clear paper"""
    import cv2; r = np.random.default_rng(77); M = np.linalg.inv(np.array([[1, 0, -.5], [0, 1, -.5], [0, 0, 1.]]) @ page_to_frame('held', 476, W, H)[0]); X, Y = np.meshgrid(np.arange(W, dtype=np.float64), np.arange(H, dtype=np.float64)); q = np.stack([X, Y, np.ones_like(X)], -1) @ M.T; mx, my = (q[..., 0] / q[..., 2] * 1000 + PW / 2), (PH / 2 - q[..., 1] / q[..., 2] * 1000); ppm = W / 150.
    def pic(n, u, v, k, wrap=False):                        # k = pixels a mm in the picture
        a = cv2.imread(f'{T}/{n}.png', -1); a = a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255); s = k / ppm
        if s > 1: a = cv2.GaussianBlur(a, (0, 0), .45 * s)
        return cv2.remap(a, (u * k - .5).astype(np.float32), (v * k - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP if wrap else cv2.BORDER_CONSTANT).clip(0, 1.2)
    P = pic('print', mx, my, K); t = math.radians(STR); a, b = mx - STC[0], -(my - STC[1]); su, sv = a * math.cos(t) + b * math.sin(t) + STS[0] / 2, STS[1] / 2 - (-a * math.sin(t) + b * math.cos(t)); D = pic('stamp', su, sv, 40) * 1.2; im = pic('back', su, sv, 40) < .55; im &= (su > 6) & (su < 30) & (sv > 5.6) & (sv < STS[1] - 5.6); HS = pic('stampress', su, sv, 20)
    c, s_ = math.cos(.5), math.sin(.5); fx, fy = mx + 185, my + 265; fu, fv = (c * fx - s_ * fy), (s_ * fx + c * fy); fib = pic('fibre', fu % 80, (-fv) % 80, 4096 / 80., True)          # the same relief as on the front
    def cloud(mm): n = max(4, int(W / ppm / mm) + 4); a = r.standard_normal((int(n * H / W) + 4, n)).astype(np.float32); a = cv2.resize(a, None, fx=mm * ppm, fy=mm * ppm, interpolation=cv2.INTER_CUBIC)[int(ppm * mm):, int(ppm * mm):][:H, :W]; return a / a.std()
    fl = cloud(.7) * .34 + cloud(1.5) * .42 + cloud(3.2) * .34 + cloud(8.) * .30; fl = (fl + .16 * fl ** 2); fl -= fl.mean()                       # flocs: the pulp never lies evenly
    fi = np.zeros((H, W), np.float32)
    for _ in range(int(2.6 * W / ppm * H / ppm)):               # single fibres in the depth of the sheet, unsharp
        L_ = r.gamma(3., .8) * ppm; an = r.uniform(0, 6.283); aa = an + r.normal(0, 1.3) * np.linspace(0, 1, 8) + r.normal(0, .3, 8).cumsum() * .4; pt = np.stack([np.cos(aa), np.sin(aa)], 1).cumsum(0) * L_ / 8 + r.uniform(0, 1, 2) * (W, H); cv2.polylines(fi, [(pt * 16).astype(np.int32)], False, float(r.uniform(.2, 1.) * r.choice((1, 1, -.6))), max(1, int(round(.05 * ppm))), cv2.LINE_AA, 4)
    fi = cv2.GaussianBlur(fi, (0, 0), max(.4, .055 * ppm)); mass = .073 * fl + .12 * (fib - .5) + .15 * fi - .10 * HS          # natural log; where the stamp pressed, the sheet is thinner
    base = np.stack([np.exp(-mass * k) for k in (1., 1.015, 1.04)], -1); lg = math.log(10); D = np.clip(D * 1.25, 0, 1.08) * np.where(im, 1.25, 2.0); print('density I M / rest', round(float(np.median(D[im & (D > .8)])), 2), round(float(np.median(D[~im & (D > 1.4)])), 2))
    return (base * np.exp(-lg * 2.3 * P ** 1.25)[..., None] * np.stack([np.exp(-lg * D * k) for k in (.37, 1.06, 1.)], -1)).astype(np.float32), mx, my
def held(fr, scale=1, out=None):
    """the still of `held` and the lamp that moves in behind it, in linear light: front * its lamp + what comes through. No pixel outside the sheet is touched"""
    import cv2, OpenEXR; c = OpenEXR.File(f'{RAW}/held/00476.exr').channels(); F = np.clip((c.get('RGB') or c.get('RGBA')).pixels[..., :3].astype(np.float32), 0, 60); F = F if float(scale) == 1 else cv2.resize(F, None, fx=float(scale), fy=float(scale), interpolation=cv2.INTER_CUBIC); H, W = F.shape[:2]; Tr, mx, my = lookthrough(W, H); out = out or f'{LF}/hero/held'; os.makedirs(out, exist_ok=True)
    for f in frames(fr):
        a = (1 - smooth(484.5, 493.5, f)) ** 1.2; q = smooth(483.5, 498.5, f) * .8 + np.clip((f - 483.5) / 15, 0, 1) * .2; lx, ly = 8 + 97 * q, 160 - 13 * q; h = 62 - 8 * q; e = smooth(484, 488, f)                      # lamp: place behind the page, distance, how far it is up
        d2 = (mx - lx) ** 2 + ((my - ly) * 1.38) ** 2; E = (1 + d2 / h ** 2) ** -3.1 * (54 / h) ** 1.4 + .42 * np.exp(-d2 / (2 * 16. ** 2)); E = np.maximum(E - .007, 0)
        X = F * (a + .006 * (1 - a)) + (E * e * 1.45)[..., None].astype(np.float32) * Tr * np.float32((1., .945, .865)); s = 1 + .010 * smooth(497, 520, f)
        y = develop(X)[..., ::-1]; M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H * .469 * (1 - s)]]); y = cv2.warpAffine(y, M, (W, H), flags=cv2.INTER_CUBIC) if s > 1.0001 else y; r = np.random.default_rng(f); y = np.clip(y, 0, 1)
        if 'hero4k' in out: cv2.imwrite(f'{out}/{f:05d}.jpg', np.clip(y * 255 + r.random(y.shape, np.float32) - r.random(y.shape, np.float32) + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        else: cv2.imwrite(f'{out}/{f:05d}.png', (y * 65535 + .5).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 3])
def run(shot, fr, scale=1, spp=8, out=None):
    """six frames at a time: light, then display, raw files go once their neighbours are done. What is there already is skipped"""
    out = out or f'{LF}/hero/{shot}'; al = frames(fr); os.makedirs(out, exist_ok=True); done = lambda f: os.path.exists(f'{out}/{f:05d}.' + ('jpg' if 'hero4k' in out else 'png')); ex = lambda f: f'{RAW}/{shot}/{f:05d}.exr'
    need = [f for f in al if any(g in al and not done(g) for g in range(f - 2, f + 3)) and not os.path.exists(ex(f))]
    for i in range(0, len(need) + 1, 6):
        q = need[i:i + 6]
        if q: subprocess.run([os.environ['BPY'], os.path.abspath(__file__), 'render', shot, ','.join(map(str, q)), str(scale), str(spp)], check=True, stderr=subprocess.DEVNULL, env=dict(os.environ, THR=os.environ.get('THR') or ('3' if subprocess.run(['pgrep', '-f', 'figures3d.py render|studio_cut.py|r_pro'], capture_output=True).stdout else '4')))
        for f in al:
            if not done(f) and all(os.path.exists(ex(g)) or g not in al for g in range(f - 2, f + 3)): grade(shot, str(f), out)
        for f in al:
            if os.path.exists(ex(f)) and all(g not in al or done(g) for g in range(f - 2, f + 3)): os.remove(ex(f))
def develop(x):
    """a lens and a film: a little bloom, soft shoulder, deep but open blacks"""
    import cv2; h, w = x.shape[:2]; k = w / 1080; x = np.clip(np.nan_to_num(x), 0, 60); hi = np.minimum(x, 6.); q = cv2.resize(hi, (w // 4, h // 4), interpolation=cv2.INTER_AREA); up = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
    x = x * .93 + cv2.GaussianBlur(hi, (0, 0), 1.6 * k) * .03 + up(cv2.GaussianBlur(q, (0, 0), 3.5 * k)) * .022 + up(cv2.GaussianBlur(q, (0, 0), 16 * k)) * .018
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x *= (1 - .22 * np.clip(np.hypot((xx / w - .5) * 1.1, (yy / h - .5) * 1.25) - .30, 0, 1) ** 1.4)[..., None]
    x = np.maximum(x * .92, 0); y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); y = .72 * y + .28 * (1 - np.exp(-1.55 * x)); y = np.clip(y, 0, 1); l = y @ np.float32((.2126, .7152, .0722)); y = np.clip(l[..., None] + (y - l[..., None]) * 1.06, 0, 1)
    return np.where(y <= .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - .055).astype(np.float32)
# ================================================================ the scene (Blender)
def at(px, py, z=0.): return np.array([(px - PW / 2) / 1000, (PH / 2 - py) / 1000, z])
TOP = NS * TH
def curl(X, Y, i, st):
    """height of sheet i over the flat stack, metres. X Y = page position in metres from the middle; st = paper state"""
    x, y = X / .105, Y / .1485; g = .35 + .65 * (i / (NS - 1)) ** 1.5; r = np.random.default_rng(100 + i); a, b, c, d = r.uniform(.75, 1.25, 4); e = .30 + .70 * (i + 1) / NS
    z = .0046 * a * np.clip(.5 * x - .62 * y - .52, 0, 2) ** 1.9 + .0040 * b * np.clip(-.6 * x + .60 * y - .60, 0, 2) ** 1.8 + .0016 * c * np.clip(-.8 * x - .5 * y - .62, 0, 2) ** 1.6 + .0020 * d * np.clip(.7 * x + .5 * y - .70, 0, 2) ** 1.7
    edge = np.clip(np.maximum(np.abs(x), np.abs(y)) - .55, 0, 1); z += edge * .0007 * (np.sin(5.1 * x + 3.3 * y + a * 9) * .6 + np.sin(9.3 * y - 2.1 * x + b * 9) * .4 + .8) * e; z = z * g
    z = z * st.get('curl', 1.) + st.get('front', 0.) * (np.clip(-y - .42, 0, 1) / .58) ** 2.2; c_ = at(*STC); t = math.radians(STR); u = (X - c_[0]) * math.cos(t) + (Y - c_[1]) * math.sin(t); v = -(X - c_[0]) * math.sin(t) + (Y - c_[1]) * math.cos(t); q = np.hypot(np.maximum(np.abs(u) - .058, 0), np.maximum(np.abs(v) - .013, 0))      # how far from the die
    z -= st.get('dent', 0.) * e * np.exp(-(q / .009) ** 1.5); far = smooth(.018, .10, q); z += st.get('lift', 0.) * far * (.55 + .45 * np.sin(4 * x + 5 * y)) * e; return z
def pose_stamp(t):
    """height of the die over the paper, tilt, dent, trembling of the free edges. t = reel frame, impact at 11; t < 0 = the end of the reel"""
    if t < 11: h = .128 + .16 * (.19 * (min(-t, 14) / 12) + .81 * (min(-t, 14) / 12) ** 1.6) if t <= 0 else .128 * (1 - .22 * t / 11 - .78 * (t / 11) ** 3.1)
    else: h = 0.
    dent = .0018 * smooth(10.95, 11.9, t) - .0013 * smooth(12.1, 14.2, t) + .00012 * math.sin((t - 13) * 1.9) * math.exp(-max(t - 13, 0) / 1.6) * (t > 13) - .00036 * smooth(15, 18, t)
    up_ = max(t - 15, 0) / 6; h += .24 * up_ ** 2.; tilt = 26 * smooth(15, 19, t); lift = .0024 * math.exp(-max(t - 11.6, 0) / 3.4) * math.sin(max(t - 11.3, 0) * 1.15) if t > 11.3 else 0.
    return dict(h=h, tilt=tilt, dent=dent if t > 10.9 else 0., lift=lift, dx=.25 * smooth(-5.2, -12.5, t), dy=.075 * smooth(-.6, -4.2, t))
SEAM = dict(cam=dict(aim=at(105, 131, TOP), el=57, az=0., d=.492, roll=0.), lens=70, f=5.6)
WARM, COLD, RED, GREEN = (1., .93, .84), (.62, .76, 1.), (1., .018, .022), (.03, 1., .30)
def L(loc, aim, size, e, col, spread=100, gloss=True): return dict(loc=loc, aim=aim, size=size, e=e, col=col, spread=spread, gloss=gloss)
def slab(loc, aim, w, h, turn, e, col, soft=.045, gloss=True): return dict(loc=loc, aim=aim, size=(soft, soft), e=e, col=col, spread=150, gloss=gloss, gobo=(w / 1000, h / 1000, turn))        # a sheet of light w x h mm on the page, cut by a flag
RAKE, HIGH = (-.52, .30, .39), (-.10, .36, 1.)             # the slab light: low from the side (fibre, relief), or high from behind (the shadow of the stamp falls towards us)
def band(loc, y0, y1, turn, lux, x=105., w=188., soft=.045, col=WARM, gloss=True):
    aim = at(x, (y0 + y1) / 2); d = np.array(loc) - aim; r = np.linalg.norm(d); return slab(tuple(loc), aim, w, y1 - y0, turn, lux * r ** 3 / d[2], col, soft, gloss)     # as bright on the page wherever the lamp hangs
def glow(x, y, lux, col, loc=(.24, .34, .52), spread=34):
    aim = at(x, y); d = np.array(loc) - aim; r = np.linalg.norm(d); return L(loc, aim, (.10, .10), lux * r ** 3 / d[2] / GL, col, spread, gloss=False)     # the colour of the mood: a round soft light, strongest beside the white, gone at the edge of the picture
GL, BOOST, PENIN = 15., 40., .092
def opening(t):
    """light round the impact: t = reel frame, 0 = first frame; also used for the last frame of the film, so the seam is one picture"""
    hit = smooth(3, 11, t); lo = mixv(HIGH, RAKE, smooth(1, 10, t))
    return dict(key=L((-.46, .34, .46), at(100, 128), (.30, .20), .9 * (.35 + .65 * hit), WARM, 70), pool=band(lo, 81 - 5 * hit, 121 + 53 * hit, 5 - 4 * hit, 8.0 - 2. * hit), glow=glow(104, 126 + 6 * hit, .46, RED, spread=31),
                m1=L((-.52, .10, .15), at(80, 150), (.60, .06), .34, RED, 110), m2=L((.50, .28, .20), at(140, 130), (.50, .05), .46, RED, 110), fill=L((0, -.35, .9), at(105, 150), (.8, .8), .008, COLD))
def state(shot, t):
    """everything that moves, at reel time t (may be a fraction)"""
    o = dict(stamp=None, pen=None, doc=(0., 0., 0.), ink=1., wet=.25, sign=-1., paper={}, lens=70, f=5.6, back=.5, bk=(0., 0.))
    if shot == 'stamp':
        p = pose_stamp(t); o['stamp'] = p; o['paper'] = p; k = smooth(2, 31, t); c = SEAM['cam']; o['cam'] = dict(c, d=c['d'] * (1 - .105 * k), aim=c['aim'] * (1 - k) + at(106, 129, TOP) * k); fz = smooth(7, 15, t); o['focus'] = at(105, 103, TOP) * (1 - fz) + at(107, 139, TOP) * fz
        o['lens'], o['f'] = SEAM['lens'], SEAM['f']; o['ink'] = float(t > 11.5); o['wet'] = 1. - .35 * smooth(16, 40, t); o['lights'] = opening(t); o['sheen'] = (at(78 + 60 * smooth(15, 26, t), 143, TOP), .38 * smooth(15, 18, t) * (1 - .88 * smooth(20, 25, t)), (.050, .020))
    elif shot == 'line':
        k = smooth(298, 338, t) * .75 + min((t - 298) / 42, 1) * .25; a0, a1 = at(88, 158, TOP), at(66, 202.5, TOP); aim = a0 * (1 - k) + a1 * k; o['cam'] = dict(aim=aim, el=37 - 3 * k, az=-15 + 7 * k, d=.285 - .02 * k, roll=0.); o['lens'], o['f'] = 85, 5.; o['focus'] = aim * (1 - k) + at(62, 210.5, TOP) * k; o['wet'] = .4
        g = smooth(303, 319, t); dn = 1 + .22 * smooth(322, 336, t); o['lights'] = dict(key=L((-.40, .36, .34), at(90, 150), (.20, .10), .50 * (1 - .93 * g), WARM, 60), pool=slab((-.40, .30, .27), at(68, 206.5), 84, 23, -2, 6.0 * g * dn, (1., .94, .85), .022), glow=glow(100, 146, .55 * (1 - .78 * g), (1., .045, .04), (-.20, .40, .50), 30), fill=L((0, -.3, .8), aim, (.6, .6), .006, COLD)); o['back'] = .25
    elif shot == 'slide':
        T0, Ts = 336.5, 27.; q = np.clip((t - T0) / Ts, 0, 1); s = .62 * (1 - q) ** 2 - .026; o['doc'] = (.035 * (1 - q) ** 2, s, math.radians(-3.2 + 13 * (1 - q) ** 2.)); k = np.clip((t - 339) / 33, 0, 1)
        o['cam'] = dict(aim=np.array([.0, -.030, 0]), el=24.5 - .8 * k, az=3.5 - 2.0 * k, d=.350 - .02 * k, roll=0.); o['lens'], o['f'] = 50, 30.; fz = smooth(357, 367, t); o['focus'] = np.array([0, s - .140, TOP]) * (1 - fz) + np.array([0, -.075, TOP]) * fz; o['back'] = .75 + 1.1 * smooth(339, 354, t); o['ior'] = 2.1; o['bz'] = -.02; o['wet'] = .4
        o['paper'] = dict(curl=1.6, front=.0045 + .0125 * (1 - smooth(352, 366, t)), lift=.0014 * (1 - smooth(357, 367, t)))
        o['lights'] = dict(pool=band((-.24, .50, .66), 36, 214, 7, 10.5, w=215, soft=.12, gloss=False), glow=L((.03, -.50, .022), (0, -.13, .008), (.50, .02), .17, mixv(COLD, WARM, .5), 46, gloss=False), fill=L((0, -.5, 1.), (0, 0, 0), (.8, .8), .02, COLD))
    elif shot == 'held':                                        # the sheet from the front, flat to the lens, one still. The lamp behind it: held()
        o['cam'] = dict(aim=at(105.4, 154.4, TOP), el=89.5, az=0., d=.4375, roll=0.); o['lens'], o['f'] = 70, 11.; o['focus'] = at(107, 146, TOP); o['wet'] = .3; o['im'] = .625; o['paper'] = dict(curl=0.); o['back'] = 0.; o['amb'] = .05
        o['lights'] = dict(pool=dict(band((-.36, .36, .34), 124, 158, 2, 11.5, x=106, w=165, soft=.062, col=(1., .97, .93), gloss=False), shape='ELLIPSE', round=1.), fill=L((0, -.35, .9), at(105, 150), (.8, .8), .006, COLD))
    elif shot == 'deal':
        o['im'] = .5                                            # the plant: I and M have already lost half their ink
        k = np.clip((t - 487) / 31, 0, 1); o['cam'] = dict(aim=at(107, 146, TOP), el=74, az=-4 + 3 * k, d=.60 - .025 * k, roll=-10 + 4 * k); o['lens'], o['f'] = 60, 4.; o['focus'] = at(107, 128, TOP); o['wet'] = .45; w = smooth(490, 513, t)
        o['pen'] = dict(p=at(112, 216, TOP + .0070), lean=90.2, turn=-17)
        o['lights'] = dict(key=L((-.40, .40, .40), at(100, 130), (.30, .16), .5, WARM, 80), pool=slab((.22 - .44 * w, .44, .62), at(107, 128), 200, 88, 14 - 26 * w, 3.9, WARM, .075, gloss=False), glow=glow(118 - 26 * w, 128, .90 * (1 - smooth(0, .58, w)) if w < .5 else .64 * smooth(.42, 1., w), RED if w < .5 else GREEN, (.30, .30, .40) if w < .5 else (-.30, .30, .40), 34),
                           m1=L((.42, .30, .10), at(120, 100), (.40, .04), .5 * (1 - smooth(0, .6, w)), RED, 110), m2=L((-.42, .26, .10), at(90, 100), (.40, .04), .4 * smooth(.4, 1., w), GREEN, 110), fill=L((0, -.35, .9), at(105, 150), (.8, .8), .006, COLD))
    elif shot == 'sign':
        T0, T1 = 832., 856.; p, tm, wd = PATH; q = np.clip((t - T0) / (T1 - T0), 0, 1); o['sign'] = (t - T0) / (T1 - T0); x = np.interp(q, tm, p[:, 0]); y = np.interp(q, tm, p[:, 1]); a = max(t - T1, 0); b = max(T0 - t, 0)
        if t < 864: o['pen'] = dict(p=at(x + 1.4 * a ** 1.7 * 1.6 - 2 * b, y - 1.0 * a ** 1.7 - .6 * b, TOP + .00004 + .0030 * a ** 1.55 + .0016 * b ** 1.4), lean=43 + .5 * math.sin(t * .5), turn=-14 + 3 * q)
        k = smooth(846, 868.6, t); k = k * k * (3 - 2 * k) * .35 + k * .65; u = np.clip((t - 824) / 30, 0, 1); u = u * u * (3 - 2 * u) * .5 + u * .5; a0 = at(70 + 32 * u, 197, TOP); c = SEAM['cam']; cl = dict(aim=a0, el=40., az=-10 + 6 * u, d=.27 - .01 * u, roll=0.); o['cam'] = {h_: cl[h_] * (1 - k) + c[h_] * k for h_ in c}; o['lens'] = 70; o['f'] = 5. * (1 - k) + SEAM['f'] * k
        fk = smooth(857, 868, t); o['focus'] = at(66 + 34 * u, 202, TOP) * (1 - fk) + at(105, 103, TOP) * fk; tt = t - 869; g = smooth(834, 852, t); gc = mixv(COLD, GREEN, smooth(832, 843, t)); lo = opening(0.); dip = 1 - smooth(855, 864, t); red = smooth(863.5, 868, t); o['lights'] = lo
        for n_, e0, e1 in (('m1', .12 + .05 * g, .34), ('m2', .14 + .08 * g, .46), ('glow', .14 + .28 * g, .46)):      # green goes out, then red comes: never a mixture
            z_ = lo[n_]; z_.update(e=z_['e'] / e1 * (e0 * dip if t < 863.7 else e1 * red), col=gc if t < 863.7 else RED)
        gl = glow(92, 190, 1., gc, (.24, .22, .48), 30); m_ = smooth(853, 864, t); lo['glow'].update(loc=mixv(gl['loc'], lo['glow']['loc'], m_), aim=gl['aim'] * (1 - m_) + lo['glow']['aim'] * m_)
        v = smooth(852, 859, t); lo['pool'] = band(mixv(RAKE, HIGH, v), 173 - 92 * smooth(851, 859, t), 219 + 2 * smooth(853, 859, t) - 100 * smooth(861.5, 866.8, t), 3 + 2 * v, 5.9 + 2.1 * v)      # opens up to the printed line; the shadow of the stamp crosses, then the dark closes from below
        o['wet'] = .4 - .34 * smooth(851, 858, t)
        o['sheen'] = (at(x - 6, y + 1, TOP), .5 * (1 - smooth(852, 860, t)), (.10, .05))
        if t > 856: o['stamp'] = pose_stamp(tt)
        o['gone'] = smooth(865.4, 866.9, t)                       # impression and signature go while the paper there is in the dark: at 868 it is the paper of frame 0
    elif shot == 'finale':                                      # one take: signature, closer for the two letters, back to the last picture (locked 900-940), the dark
        T0, T1 = 832., 856.; p, tm, wd = PATH; q = np.clip((t - T0) / (T1 - T0), 0, 1); o['sign'] = (t - T0) / 24; x = np.interp(q, tm, p[:, 0]); y = np.interp(q, tm, p[:, 1]); a = max(t - T1, 0); b = max(T0 - t, 0); tt = t - 953; o['im'] = .5; o['rev'] = (t - 866) / 14.
        if t < 868: o['pen'] = dict(p=at(x + 2.2 * a ** 1.75 - 2 * b, y - 1.0 * a ** 1.6 - .6 * b, TOP + .00004 + .0030 * a ** 1.5 + .0016 * b ** 1.4), lean=43 + .5 * math.sin(t * .5), turn=-14 + 3 * q)
        if t < 830:                                         # 819 without pen; it comes in along its own axis and is in pose and speed of 830 at 830
            e_ = 830 - t; ax = np.array([.660, -.165, .731]); o['pen']['p'] = np.array(at(p[0, 0] - 4, p[0, 1] - 1.2, TOP + .00004 + .0016 * 2 ** 1.4)) + np.array([-.002 * e_, .0006 * e_, .00296 * e_]) + ax * PENIN * (e_ / 11) ** 2.1
            if t < 819.3: o['pen'] = None
        u = np.clip((t - 824) / 30, 0, 1); u = u * u * (3 - 2 * u) * .5 + u * .5; u = u if t >= 830 else .152 - .0327 * 5.5 * (1 - max((t - 819) / 11, 0) ** 2); k = smooth(847, 865.5, t); br = np.clip((t - 862) / 24, 0, 1); k2 = smooth(884.5, 900, t); c = SEAM['cam']; m_ = smooth(941.4, 948.4, t)
        C_ = [dict(aim=at(70 + 32 * u, 197, TOP), el=40., az=-10 + 6 * u, d=.27 - .01 * u, roll=0.), dict(aim=at(106.5 - .5 * br, 149, TOP), el=57., az=-4 + 2. * br, d=.398 - .012 * br, roll=1.8), dict(aim=at(99, 211.5, TOP), el=68., az=0., d=.477, roll=0.), c]
        W_ = ((1 - k) * (1 - m_), k * (1 - k2) * (1 - m_), k * k2 * (1 - m_), m_); mx = lambda *v: sum(w_ * np.asarray(v_, float) for w_, v_ in zip(W_, v)); o['cam'] = {h_: mx(*(q_[h_] for q_ in C_)) for h_ in c}; o['lens'] = 70; f2 = smooth(942, 947, t)
        o['f'] = float(mx(5., 4.5, 16., 16.)) * (1 - f2) + SEAM['f'] * f2; o['focus'] = mx(at(66 + 34 * u, 202, TOP), at(84, 148, TOP), at(100, 172, TOP), at(100, 172, TOP)) * (1 - f2) + at(105, 103, TOP) * f2
        lo = opening(0.); g = smooth(834, 852, t); gc = mixv(COLD, GREEN, smooth(832, 843, t)); dip = 1 - smooth(940, 941.8, t); red = smooth(947.4, 952.3, t); o['lights'] = lo; gn = t < 945; o['amb'] = dip + smooth(947.4, 952., t); o['back'] = .5 * o['amb']; lo['fill'].update(e=lo['fill']['e'] * o['amb'] + 1e-6)
        for n_, e0, e1 in (('m1', .12 + .05 * g, .34), ('m2', .14 + .08 * g, .46), ('glow', (.14 + .28 * g) * (1 - .55 * k - .07 * k2), .46)): z_ = lo[n_]; z_.update(e=z_['e'] / e1 * (e0 * dip if gn else e1 * red), col=gc if gn else RED)
        if gn: gl = glow(92 + 12 * k, 190 - 36 * k + 8 * k2, 1., gc, (.24, .22 + .08 * k, .48), 30 - 6 * k); lo['glow'].update(loc=gl['loc'], aim=gl['aim'])
        lamp = mixv(RAKE, (-.30, .30, .30), k)          # one sheet of light: signature, then the word alone, in the last picture the word with the signature in its fall-off
        lo['pool'] = band(lamp, 173 - 50 * k + 17 * k2, 219 - 48 * k - 3 * k2, 3 + 1.5 * k - 1.5 * k2, (5.9 + 1.6 * k + 8. * k2) * dip + 1e-5, x=105 + 12 * k2, w=188 - 23 * k2, soft=.045 - .021 * k + .038 * k2) if gn else band(HIGH, 81, 121, 5, 8. * smooth(947.6, 952.6, t) + 1e-5)
        if gn: lo['pool'].update(shape='ELLIPSE', round=k2)      # a round fall-off, nobody may see the shape of the flag
        o['wet'] = .4 - .34 * smooth(851, 858, t)
        o['sheen'] = (at(x - 6, y + 1, TOP), .5 * (1 - smooth(850, 857, t)), (.10, .05)) if t < 858 else (at(58 + 16 * smooth(860, 880, t), 148.5, TOP), .24 * smooth(857, 863, t) * (1 - smooth(878, 881, t)), (.030, .016))
        if t > 944: o['stamp'] = dict(pose_stamp(tt), dy=.075 * smooth(-.6, -5., tt))
        o['gleam'] = .11 * smooth(886, 899, t) * dip      # the empty line catches a little light in the dark half
        o['gone'] = smooth(942.5, 944, t)                     # signature and POSSIBLE go in the dark
    return o
PATH = None
def build(sign=True, rev=False):
    import bpy; from mathutils import Vector, Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'; sc = bpy.context.scene; D = bpy.data; B = dict(sc=sc)
    def link(o): sc.collection.objects.link(o); return o
    class N:                                                # short hand for shader nodes
        def __init__(s, name): s.m = D.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new('ShaderNodeOutputMaterial')
        def put(s, sock, v):
            if hasattr(v, 'is_output'): s.t.links.new(v, sock)
            elif isinstance(v, (tuple, list)): sock.default_value = (*v, 1) if len(v) == 3 and sock.type == 'RGBA' else v
            else: sock.default_value = v
        def n(s, kind, ins=(), **pr):
            q = s.t.nodes.new('ShaderNode' + kind); [setattr(q, k, v) for k, v in pr.items()]
            for k, v in (ins.items() if isinstance(ins, dict) else enumerate(ins)): v is not None and s.put(q.inputs[k], v)
            return q
        def math(s, op, a, b=None, c=None, clamp=False): return s.n('Math', (a, b, c), operation=op, use_clamp=clamp).outputs[0]
        def mul(s, a, b): return s.math('MULTIPLY', a, b)
        def add(s, a, b): return s.math('ADD', a, b)
        def sub(s, a, b): return s.math('SUBTRACT', a, b)
        def ramp(s, x, a, b, c=0., d=1.): return s.n('MapRange', {0: x, 1: a, 2: b, 3: c, 4: d}, interpolation_type='SMOOTHSTEP').outputs[0]
        def mix(s, f, a, b): q = s.n('Mix', data_type='RGBA'); s.put(q.inputs[0], f); s.put(q.inputs[6], a); s.put(q.inputs[7], b); return q.outputs[2]
        def mulc(s, a, b): q = s.n('Mix', data_type='RGBA', blend_type='MULTIPLY'); s.put(q.inputs[0], 1.); s.put(q.inputs[6], a); s.put(q.inputs[7], b); return q.outputs[2]
        def uv(s, name): return s.n('UVMap', uv_map=name).outputs[0]
        def scale(s, v, k, rot=0., off=(0, 0, 0)): return s.n('Mapping', {'Vector': v, 'Scale': (k, k, k), 'Rotation': (0, 0, rot), 'Location': off}).outputs[0]
        def img(s, f, v, ext='CLIP', raw=True):
            i = D.images.get(f) or D.images.load(f'{T}/{f}'); i.name = f; i.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'; q = s.n('TexImage', {'Vector': v}, image=i, extension=ext, interpolation='Linear'); return q.outputs[0]
        def val(s, name, v=0.): q = s.n('Value'); q.name = name; q.outputs[0].default_value = v; return q.outputs[0]
        def bump(s, h, st=1., nrm=None): return s.n('Bump', {'Strength': st, 'Distance': .001, 'Height': h, 'Normal': nrm}).outputs[0]          # height in mm
        def noise(s, v, sc_, det=3., r=.5): return s.n('TexNoise', {'Vector': v, 'Scale': sc_, 'Detail': det, 'Roughness': r}).outputs[0]
        def bsdf(s, **k): q = s.n('BsdfPrincipled'); [s.put(q.inputs[a.replace('_', ' ')], v) for a, v in k.items()]; s.t.links.new(q.outputs[0], s.out.inputs[0]); return s.m
    # ---- paper
    def paper(top):
        m = N('paper' if top else 'under'); uv = m.uv('uv'); mm = m.uv('mm'); fib = m.img('fibre.png', m.scale(mm, 1 / 80, .5), 'REPEAT')
        base = m.mix(fib, (.675, .655, .610), (.80, .783, .738))
        if not top: return m.bsdf(Base_Color=base, Roughness=.9, Specular_IOR_Level=.25, Normal=m.bump(m.mul(fib, .085)))
        P = m.ramp(m.img('print.png', uv), .04, .82); pr = m.img('press.png', uv); st = m.uv('st'); on = m.val('ink'); gone = m.val('gone'); wet = m.val('wet'); sp = m.val('sign', -1.); keep = m.sub(1., gone)
        ds = m.img('stamp.png', st); DS = m.mul(ds, m.mul(on, m.mul(keep, 1.2))); HS = m.mul(m.img('stampress.png', st), m.mul(on, keep)); lip = 0.; wi_ = 0.
        if rev:                                             # ink of I and M: paler (im), then wet and dark again, then it draws back into nothing
            ta = m.mul(m.img('back.png', st), 2.); fl = m.math('LESS_THAN', ta, 1.2); z = m.sub(m.val('rev', -9.), ta); wr = m.ramp(z, -.80, -.24); go = m.ramp(z, -.022, .022); q = m.math("DIVIDE", m.add(z, .075), .070); st_ = m.mul(m.sub(1., m.ramp(m.add(z, m.mul(m.sub(fib, .5), .16)), .0, .24)), m.mul(go, .30))        # the film draws back, a stain stays in the fibres a moment longer
            lip = m.mul(fl, m.mul(m.math('EXPONENT', m.mul(m.mul(q, q), -1.)), m.sub(1., go)))
            am = m.mul(m.add(m.n('MapRange', {0: wr, 1: 0., 2: 1., 3: m.val('im', 1.), 4: 1.12}).outputs[0], m.mul(lip, .35)), m.sub(1., go)); am = m.add(am, st_); DS = m.mul(DS, m.add(m.sub(1., fl), m.mul(fl, am))); wi_ = m.mul(m.mul(m.mul(fl, wr), m.sub(1., go)), m.ramp(DS, .10, .45)); HS = m.mul(HS, m.sub(1., m.mul(m.mul(fl, go), .86))); lip = m.mul(lip, m.ramp(ds, .2, .5))
        w_ = m.mul(m.ramp(DS, .30, .75), wet); w_ = m.math('MAXIMUM', w_, wi_) if rev else w_; h = m.add(m.sub(m.mul(fib, m.sub(.095, m.mul(w_, .091))), m.add(m.mul(pr, .075), m.mul(HS, .20))), m.mul(w_, .005)); h = m.add(h, m.mul(lip, .055)) if rev else h
        ink = m.n('CombineColor', (m.math('EXPONENT', m.mul(DS, -.50)), m.math('EXPONENT', m.mul(DS, -5.8)), m.math('EXPONENT', m.mul(DS, -5.0)))).outputs[0]
        base = m.mix(m.mul(P, .992), base, (.009, .009, .010)); base = m.mulc(base, ink)
        hw = m.add(m.mul(ds, .010), m.mul(lip, .075)) if rev else m.mul(ds, .010)
        if sign:                                            # the pen's ink costs three more pictures, only where it is needed
            sg = m.uv('sg'); tw = m.mul(m.img('sigt.png', sg), 3.); GD = m.mul(m.mul(m.ramp(m.img('sigd.png', sg), .08, .70), m.math('LESS_THAN', tw, sp)), keep); gw = m.mul(m.mul(wet, 2.5), m.mul(m.ramp(m.math('EXPONENT', m.mul(m.sub(sp, tw), -2.2)), 0., 1., .45, 1.), m.ramp(GD, .3, .8)))
            base = m.mix(m.math('MINIMUM', GD, .994), base, (.004, .0045, .008)); w_ = m.math('MAXIMUM', w_, gw); hs_ = m.mul(m.mul(m.img('sigh.png', sg), GD), .07); h = m.sub(m.add(h, m.mul(hs_, 1.5)), m.mul(fib, m.mul(m.ramp(GD, .3, .8), .080))); hw = m.add(hw, hs_) if rev else hs_
        gle = 0.
        if rev: sy = m.n('SeparateXYZ', (uv,)).outputs; gx = m.math('DIVIDE', m.sub(sy[0], .46), .34); gle = m.mul(m.mul(P, m.val('gleam')), m.mul(m.math('LESS_THAN', sy[1], 1 - 262 / PH), m.add(.35, m.mul(.65, m.math('EXPONENT', m.mul(m.mul(gx, gx), -1.))))))      # glossy print in the dark half mirrors a strip
        rough = m.mix(m.math('MULTIPLY', w_, 1.35, clamp=True), m.mix(P, (.86,) * 3, (.70,) * 3), (.055,) * 3); nb = m.bump(h); nw = m.bump(m.add(m.mul(fib, .005), m.sub(hw, m.add(m.mul(pr, .010), m.mul(HS, .20)))))          # a liquid is smooth: its own relief
        # the shine of the wet ink: a strip lamp reckoned in the shader (where does the mirrored ray cross the height of the strip), a real lamp that small boils at few samples
        g = m.n('NewGeometry').outputs; rv = m.n('VectorMath', {0: m.n('VectorMath', {0: g['Incoming'], 1: (-1, -1, -1)}, operation='MULTIPLY').outputs[0], 1: nw}, operation='REFLECT').outputs[0]; r3, p3 = m.n('SeparateXYZ', (rv,)).outputs, m.n('SeparateXYZ', (g['Position'],)).outputs; up = m.math('DIVIDE', .55, m.math('MAXIMUM', r3[2], .05))
        q = [m.math('POWER', m.math('DIVIDE', m.sub(m.add(p3[a], m.mul(r3[a], up)), m.val('sh' + 'xy'[a])), m.val('sw' + 'xy'[a], .1)), 2.) for a in (0, 1)]; sheen = m.mul(m.mul(m.math('EXPONENT', m.mul(m.add(*q), -1.)), m.val('she')), m.math('POWER', w_, 1.5))
        mt_ = m.bsdf(Base_Color=base, Roughness=rough, Specular_IOR_Level=m.add(m.sub(.26, m.mul(P, .20)), m.mul(w_, .10)), Normal=nb, Emission_Color=(1., .95, .90), Emission_Strength=m.add(sheen, gle) if rev else sheen); mt_.cycles.emission_sampling = 'NONE'; return mt_
    mt, mu = paper(True), paper(False); nx, ny = 106, 150; B['sheets'] = []; doc = link(D.objects.new('doc', None)); B['doc'] = doc
    for i in range(NS):
        r = np.random.default_rng(40 + i); xs, ys = np.linspace(-.105, .105, nx), np.linspace(.1485, -.1485, ny); X, Y = np.meshgrid(xs, ys); top = i == NS - 1
        jit = lambda n: np.convolve(r.normal(0, 1, n + 8), np.ones(5) / 5, 'same')[4:-4] * .00006
        X[:, 0] += jit(ny); X[:, -1] += jit(ny); Y[0] += jit(nx); Y[-1] += jit(nx); idx = np.arange(nx * ny).reshape(ny, nx); ring = np.r_[idx[0, :-1], idx[:-1, -1], idx[-1, :0:-1], idx[:0:-1, 0]]; nr = len(ring); fx, fy = X.ravel(), Y.ravel()
        out_ = np.stack([np.sign(np.round(fx[ring] / .105, 3) * (np.abs(fx[ring]) > .1048)), np.sign(np.round(fy[ring] / .1485, 3) * (np.abs(fy[ring]) > .1483))], 1); fx = fx.copy(); fy = fy.copy(); ex, ey = fx[ring] + out_[:, 0] * .00007, fy[ring] + out_[:, 1] * .00007
        VX, VY = np.r_[fx, ex, ex, ex], np.r_[fy, ey, ey, ey]; dz = np.r_[np.zeros(nx * ny), np.full(nr, -.00007), np.full(nr, -.00007), np.full(nr, -TH)]; q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); a, b = np.arange(nr), np.roll(np.arange(nr), -1); o1, o2, o3 = nx * ny, nx * ny + nr, nx * ny + 2 * nr
        F = np.vstack([q, np.stack([ring[a], ring[b], o1 + b, o1 + a], 1), np.stack([o2 + a, o2 + b, o3 + b, o3 + a], 1)]); me = D.meshes.new(f'sheet{i}'); me.from_pydata(np.stack([VX, VY, dz], 1).tolist(), [], F.tolist()); me.shade_smooth(); me.materials.append(mt if top else mu); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); ux, uy = VX[lv] * 1000 + PW / 2, PH / 2 - VY[lv] * 1000
        def lay(n, u, v): l = me.uv_layers.new(name=n); l.data.foreach_set('uv', np.stack([u, v], 1).astype(np.float32).ravel())
        lay('uv', ux / PW, 1 - uy / PH); lay('mm', ux + 37 * i, uy + 53 * i)
        if top: t = math.radians(STR); u, v = ux - STC[0], -(uy - STC[1]); lay('st', (u * math.cos(t) + v * math.sin(t)) / STS[0] + .5, (-u * math.sin(t) + v * math.cos(t)) / STS[1] + .5); lay('sg', (ux - SGO[0]) / SGS[0], 1 - (uy - SGO[1]) / SGS[1])
        ob = link(D.objects.new(f'sheet{i}', me)); ob.parent = doc
        if not top: ob.location = (*(r.normal(0, .0005, 2)), 0); ob.rotation_euler[2] = math.radians(r.normal(0, .16))
        B['sheets'].append((me, VX, VY, dz))
    # ---- table
    m = N('lacquer'); co = m.n('TexCoord').outputs['Object']; tx = m.img('lacquer.png', m.scale(co, 1 / .6, .3, (.1, .2, 0)), 'REPEAT'); sp = m.n('SeparateColor', (tx,)).outputs; sr = m.ramp(sp[1], .0, .8); peel = m.noise(co, 160., 2.); du = m.ramp(sp[2], .25, .8)
    B['table'] = m.bsdf(IOR=m.val('ior', 1.5), Base_Color=m.mix(du, (.0035, .0034, .0040), (.22, .21, .20)), Roughness=m.add(m.add(.045, m.mul(m.ramp(sp[0], .3, .85), .085)), m.add(m.mul(sr, .10), m.mul(du, .5))), Specular_IOR_Level=.5, Normal=m.bump(m.add(m.mul(peel, .010), m.mul(sr, .0012))))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, .6, 0)); tb = bpy.context.object; tb.scale = (4, 3.2, 1); bpy.ops.object.transform_apply(location=True, scale=True); tb.data.materials.append(B['table'])
    # ---- stamp: lathe and blocks. bottom of the die at 0
    def lathe(name, pr, mat, seg=96, sub=0):
        pr = np.array(pr, float); n = len(pr); a = np.linspace(0, 2 * math.pi, seg, endpoint=False); V = np.stack([np.outer(np.cos(a), pr[:, 0]), np.outer(np.sin(a), pr[:, 0]), np.tile(pr[:, 1], (seg, 1))], -1).reshape(-1, 3); F = [(i * n + j, ((i + 1) % seg) * n + j, ((i + 1) % seg) * n + j + 1, i * n + j + 1) for i in range(seg) for j in range(n - 1)]
        me = D.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.shade_smooth(); me.materials.append(mat); return link(D.objects.new(name, me))
    def spline(p, n=14):
        p = np.array(p, float); P = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * P[i] + (P[i + 1] - P[i - 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t ** 2 + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * t ** 3) for i in range(1, len(P) - 2)]; return np.vstack(o + [p[-1:]])
    def block(name, sx, sy, z0, z1, mat, bev, seg=5):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, (z0 + z1) / 2)); o = bpy.context.object; o.name = name; o.scale = (sx, sy, z1 - z0); bpy.ops.object.transform_apply(location=False, scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.harden_normals = False; o.data.shade_smooth(); w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = False; o.data.materials.append(mat); return o
    m = N('steel'); co = m.n('TexCoord').outputs['Object']; br = m.noise(m.n('Mapping', {'Vector': co, 'Scale': (40, 2600, 2600)}).outputs[0], 1., 3.); wr = m.noise(co, 55., 5.); steel = m.bsdf(Base_Color=m.mix(wr, (.20, .20, .21), (.34, .34, .35)), Metallic=1., Roughness=m.add(.24, m.mul(m.ramp(wr, .35, .75), .16)), Normal=m.bump(m.mul(br, .0035)))
    m = N('wood'); co = m.n('TexCoord').outputs['Object']; w1 = m.noise(m.n('Mapping', {'Vector': co, 'Scale': (150, 150, 9)}).outputs[0], 1., 5., .6); w2 = m.noise(m.n('Mapping', {'Vector': co, 'Scale': (900, 900, 26)}).outputs[0], 1., 3.); g = m.add(m.mul(w1, .65), m.mul(w2, .35)); wood = m.bsdf(Base_Color=m.mix(m.ramp(g, .36, .66), (.010, .0045, .0025), (.075, .030, .014)), Roughness=.36, Normal=m.bump(m.mul(w2, .012)), Coat_Weight=.85, Coat_Roughness=m.add(.05, m.mul(m.ramp(m.noise(co, 60., 4.), .4, .7), .12)))
    m = N('woodx'); co = m.n('TexCoord').outputs['Object']; w1 = m.noise(m.n('Mapping', {'Vector': co, 'Scale': (9, 150, 150)}).outputs[0], 1., 5., .6); w2 = m.noise(m.n('Mapping', {'Vector': co, 'Scale': (26, 900, 900)}).outputs[0], 1., 3.); g = m.add(m.mul(w1, .65), m.mul(w2, .35)); woodx = m.bsdf(Base_Color=m.mix(m.ramp(g, .36, .66), (.010, .0045, .0025), (.075, .030, .014)), Roughness=.36, Normal=m.bump(m.mul(w2, .012)), Coat_Weight=.85, Coat_Roughness=m.add(.05, m.mul(m.ramp(m.noise(co, 60., 4.), .4, .7), .12)))
    m = N('rubber'); co = m.n('TexCoord').outputs['Object']; rubber = m.bsdf(Base_Color=(.030, .010, .010), Roughness=m.add(.42, m.mul(m.noise(co, 400.), .2)), Normal=m.bump(m.mul(m.noise(co, 900.), .02)))
    m = N('dieface'); dt = m.img('die.png', m.uv('UVMap')); dieface = m.bsdf(Base_Color=m.mix(dt, (.035, .008, .008), (.32, .004, .008)), Roughness=m.n('MapRange', {0: dt, 3: .5, 4: .14}).outputs[0], Coat_Weight=dt, Coat_Roughness=.06, Normal=m.bump(m.mul(dt, 1.2)))
    S = link(D.objects.new('stamp', None)); S.rotation_mode = 'XYZ'; parts = [block('pad', .1265, .0365, .0002, .0050, rubber, .0006), block('plate', .1300, .0400, .0050, .0088, steel, .0007), block('body', .1240, .0345, .0088, .0255, woodx, .0042, 8)]
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0), rotation=(math.pi, 0, 0)); o = bpy.context.object; o.scale = (STS[0] / 1000 - .003, STS[1] / 1000 - .003, 1); o.data.materials.append(dieface); parts.append(o)
    z = .0255; parts.append(lathe('collar', spline([(.0001, z + .0006), (.0125, z + .0006), (.0139, z + .0004), (.0143, z + .0012), (.0143, z + .0036), (.0139, z + .0045), (.0126, z + .0048), (.0100, z + .0049)], 6), steel, 128))
    parts.append(lathe('handle', spline([(.0092, z + .004), (.0094, z + .008), (.0088, z + .014), (.0092, z + .021), (.0118, z + .031), (.0150, z + .041), (.0168, z + .050), (.0166, z + .058), (.0142, z + .066), (.0096, z + .0715), (.0045, z + .0737), (.0001, z + .0741)]), wood, 160))
    for v in (-1, 1): bpy.ops.mesh.primitive_cylinder_add(radius=.0031, depth=.0016, vertices=48, location=(v * .049, 0, .0258)); o = bpy.context.object; b = o.modifiers.new('b', 'BEVEL'); b.width = .0004; b.segments = 3; o.data.shade_smooth(); o.data.materials.append(steel); parts.append(o); bpy.ops.mesh.primitive_cube_add(size=1, location=(v * .049, 0, .02665)); o = bpy.context.object; o.scale = (.0052, .0007, .0003); o.rotation_euler[2] = .5 + v; o.data.materials.append(rubber); parts.append(o)
    for o in parts: o.parent = S
    B['stamp'] = S; B['stamp_parts'] = parts
    # ---- pen: nib tip at 0, axis +z
    m = N('penlac'); co = m.n('TexCoord').outputs['Object']; pl = m.bsdf(Base_Color=(.0035, .0035, .004), Roughness=.32, Coat_Weight=1., Coat_Roughness=m.add(.025, m.mul(m.ramp(m.noise(co, 90., 5.), .45, .75), .10)), Normal=m.bump(m.mul(m.noise(co, 700.), .0015)))
    m = N('nib'); co = m.n('TexCoord').outputs['Object']; nbm = m.bsdf(Base_Color=m.mix(m.noise(co, 300., 4.), (.42, .42, .43), (.62, .62, .63)), Metallic=1., Roughness=m.add(.13, m.mul(m.ramp(m.noise(co, 260., 5.), .4, .7), .16)))
    m = N('feed'); feed = m.bsdf(Base_Color=(.006, .006, .006), Roughness=.35); Q = link(D.objects.new('pen', None)); pp = []
    pp.append(lathe('grip', spline([(.0036, .0205), (.0044, .0207), (.0049, .0213), (.0047, .0225), (.0046, .028), (.0049, .036), (.0055, .044), (.0058, .0465)], 8), pl, 128)); pp.append(lathe('ring', spline([(.0056, .0466), (.0063, .0467), (.0066, .0471), (.0066, .0488), (.0063, .0492), (.0056, .0493)], 5), steel, 128))
    pp.append(lathe('barrel', spline([(.0060, .0494), (.0065, .0498), (.0068, .055), (.0072, .075), (.0072, .100), (.0068, .122), (.0060, .1345)], 10), pl, 160)); pp.append(lathe('ring2', spline([(.0058, .1346), (.0061, .1347), (.0062, .1352), (.0062, .1362), (.0060, .1366), (.0055, .1367)], 5), steel, 128)); pp.append(lathe('end', spline([(.0057, .1368), (.0058, .139), (.0050, .1425), (.0030, .1445), (.0001, .1450)], 8), pl, 128))
    nu, nv = 90, 25; u = np.linspace(0, 1, nu); hw = np.interp(u, [0, .02, .05, .25, .5, .68, .80, 1.], [.00028, .00036, .00042, .00135, .0028, .0037, .0040, .0036]); hw = np.convolve(np.pad(hw, 6, mode='edge'), np.ones(13) / 13, 'valid'); hw[0] = .00030; rad = np.interp(u, [0, .3, 1.], [.0040, .0040, .0043]); V = []; F = []
    for a in range(nu):
        for b in range(nv): t = -1 + 2 * b / (nv - 1); th = t * hw[a] / rad[a]; V.append((rad[a] * math.sin(th), rad[a] * math.cos(th) - rad[a] + .0004 + .0032 * smooth(0., 1., u[a]) , .023 * u[a]))
    for a in range(nu - 1):
        for b in range(nv - 1):
            zc, xc = (a + .5) / nu, (V[a * nv + b][0] + V[a * nv + b + 1][0]) / 2
            if math.hypot(xc, (zc - .56) * .023) < .00062 or (b in (nv // 2 - 1, nv // 2) and 0): continue
            F.append((a * nv + b, a * nv + b + 1, (a + 1) * nv + b + 1, (a + 1) * nv + b))
    me = D.meshes.new('nib'); me.from_pydata(V, [], F); me.shade_smooth(); me.materials.append(nbm); o = link(D.objects.new('nib', me)); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .00022; q.offset = -1; pp.append(o)
    V = [(sx * .000028, float(np.interp(z_ / .023, u, .0004 + .0032 * smooth(0., 1., u))) + .000012, z_) for z_ in np.linspace(.0004, .0123, 60) for sx in (-1, 1)]; me = D.meshes.new('slit'); me.from_pydata(V, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(59)]); me.materials.append(feed); pp.append(link(D.objects.new('slit', me)))
    fd = lathe('feed', spline([(.0001, .0035), (.0007, .0045), (.0016, .010), (.0026, .017), (.0034, .0215)], 8), feed, 48); fd.location = (0, .0002, 0); fd.scale = (1, .62, 1); pp.append(fd); bpy.ops.mesh.primitive_uv_sphere_add(radius=.00036, location=(0, .00030, .0001), segments=24, ring_count=12); o = bpy.context.object; o.data.shade_smooth(); o.data.materials.append(nbm); pp.append(o)
    for o in pp: o.parent = Q
    B['pen'] = Q; B['pen_parts'] = pp
    # ---- room behind, camera, lights
    a = np.load(T + '/back.npy')[::-1]; h, w = a.shape[:2]; i = D.images.new('back', w, h, float_buffer=True); i.colorspace_settings.name = 'Linear Rec.709'; q = np.ones((h, w, 4), np.float32); q[..., :3] = a; i.pixels.foreach_set(q.ravel()); i.update()
    m = N('back'); t = m.n('TexImage', {'Vector': m.uv('UVMap')}, image=i, extension='EXTEND'); e = m.n('Emission', (t.outputs[0], m.val('gain', 1.))); m.t.links.new(e.outputs[0], m.out.inputs[0]); m.m.cycles.emission_sampling = 'NONE'; B['back'] = m.m
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2.4, .80), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (1.60, 1.60 * h / w, 1); o.data.materials.append(m.m); o.visible_diffuse = False; B['backo'] = o
    c = link(D.objects.new('cam', D.cameras.new('cam'))); sc.camera = c; c.data.sensor_fit = 'HORIZONTAL'; c.data.sensor_width = 24; c.data.clip_start = .005; c.data.clip_end = 50; c.data.dof.use_dof = True; c.data.dof.aperture_blades = 9; c.data.dof.aperture_rotation = .3; c.rotation_mode = 'QUATERNION'; B['cam'] = c; B['L'] = {}
    for n in ('key', 'pool', 'glow', 'm1', 'm2', 'fill'): l = D.lights.new(n, 'AREA'); l.shape = 'RECTANGLE'; o = link(D.objects.new(n, l)); o.visible_camera = False; B['L'][n] = o
    me = D.meshes.new('gobo'); me.from_pydata(flag(1., 1., 0.).tolist(), [], [(i, (i + 1) % 64, 64 + (i + 1) % 64, 64 + i) for i in range(64)]); g = link(D.objects.new('gobo', me)); m = N('gobo'); me.materials.append(m.bsdf(Base_Color=(0, 0, 0), Roughness=1.)); B['gobo'] = g
    g.visible_camera = g.visible_glossy = g.visible_diffuse = False; col = D.collections.new('cast'); [col.objects.link(o) for o in D.objects if o.type == 'MESH' and o.name != 'gobo']
    rs = D.collections.new('sheets'); [rs.objects.link(o) for o in D.objects if o.name.startswith('sheet')]      # the mood throws no second shadow of stamp and pen: in the white it would be a stain in the opposite colour
    for n in ('key', 'glow', 'm1', 'm2', 'fill'): B['L'][n].light_linking.blocker_collection = col if n != 'glow' else rs            # only the slab light sees the flag
    # Cycles picks lamps by their watts. The narrow soft one has few and would boil: it says it has forty times as many, its own shader takes them away again
    l = B['L']['glow'].data; l.use_nodes = True; t = l.node_tree; e = t.nodes['Emission']; g = t.nodes.new('ShaderNodeNewGeometry'); d = t.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; t.links.new(g.outputs['Incoming'], d.inputs[0]); d.inputs[1].default_value = (1e-6, 0, 0); a = t.nodes.new('ShaderNodeMath'); a.inputs[1].default_value = 1 / BOOST; t.links.new(d.outputs['Value'], a.inputs[0]); t.links.new(a.outputs[0], e.inputs['Strength'])
    rc = D.collections.new('metal'); [rc.objects.link(o) for o in parts + pp]; [setattr(B['L'][n].light_linking, 'receiver_collection', rc) for n in ('key', 'm1', 'm2')]     # these model stamp and pen, flagged off the paper
    B['L']['fill'].visible_glossy = False; w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.0035, .0045, .0075, 1); return B
def flag(w, h, rnd):
    """a plane with a hole of half size w x h: rnd 0 = rectangle, 1 = ellipse"""
    a = np.arange(64) * 2 * math.pi / 64; c = np.stack([np.cos(a), np.sin(a)], 1); q = c / np.abs(c).max(1, keepdims=True); return np.float32(np.c_[np.vstack([q * .9, (q * (1 - rnd) + c * rnd) * (w, h)]), np.zeros(128)])
def lookat(loc, aim, roll=0.):
    from mathutils import Vector, Quaternion; q = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y'); return q @ Quaternion((0, 0, 1), math.radians(roll))
def setframe(B, shot, f):
    """all moving things get keys round frame f, so that the shutter sees the true path"""
    from mathutils import Vector, Quaternion, Matrix; import bpy; sc = B['sc']; o = state(shot, float(f)); ss = [(f + d, state(shot, f + d)) for d in (-.5, -.25, 0, .25, .5)]; sc.frame_set(f)
    zoff = lambda i, st, X, Y: (i + 1) * TH + curl(X, Y, i, st)
    for i, (me, X, Y, dz) in enumerate(B['sheets']): me.vertices.foreach_set('co', np.stack([X, Y, zoff(i, o['paper'], X, Y) + dz], 1).astype(np.float32).ravel()); me.update()
    def key(ob, t, **k):
        for n, v in k.items(): setattr(ob, n, v); ob.keyframe_insert(n, frame=t)
    for n in ('cam', 'stamp', 'pen', 'doc'): B[n].animation_data_clear()
    c = B['cam']; c.data.lens = o['lens']; c.data.dof.aperture_fstop = o['f']
    def campos(q): e, a = math.radians(q['el']), math.radians(q['az']); return np.array(q['aim']) + q['d'] * np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    for t, s in ss: p = campos(s['cam']); key(c, t, location=p, rotation_quaternion=lookat(p, s['cam']['aim'], s['cam']['roll'])); key(B['doc'], t, location=(s['doc'][0], s['doc'][1], 0), rotation_euler=(0, 0, s['doc'][2]))
    p = campos(o['cam']); v = np.array(o['cam']['aim']) - p; c.data.dof.focus_distance = float((np.array(o['focus']) - p) @ (v / np.linalg.norm(v)))
    n = B['sheets'][-1][0].materials[0].node_tree.nodes; P_, e_, w_ = o.get('sheen', ((0, 0, 0), 0., (.1, .1))); q = np.array(P_) + (np.array(P_) - p) * (.55 / p[2])          # hung where it mirrors in the wanted point
    for k, v in zip(('shx', 'shy', 'she', 'swx', 'swy'), (q[0], q[1], e_, *w_)): n[k].outputs[0].default_value = v
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = o.get('amb', 1.); B['table'].node_tree.nodes['ior'].outputs[0].default_value = o.get('ior', 1.5); B['backo'].location[2] = o.get('bz', .80); show = o['stamp'] is not None
    for q in B['stamp_parts']: q.hide_render = not show
    if show:
        for t, s in ss: g = s['stamp'] or o['stamp']; b = at(*STC, TOP + g['h'] - g['dent']) + (g['dx'], g['dy'], 0); a = math.radians(-g['tilt']); key(B['stamp'], t, location=b + np.array([0, .019 * (1 - math.cos(a)), .019 * math.sin(-a) * (g['tilt'] > 0)]), rotation_euler=(a, 0, math.radians(STR)))
    show = o['pen'] is not None
    for q in B['pen_parts']: q.hide_render = not show
    if show:
        for t, s in ss:
            g = s['pen'] or o['pen']; le, tu = math.radians(g['lean']), math.radians(g['turn']); ax = Vector((math.cos(tu) * math.sin(le), math.sin(tu) * math.sin(le), math.cos(le))); up = Vector((0, 0, 1)); yv = (up - ax * up.dot(ax)).normalized(); xv = yv.cross(ax); M = Matrix((xv, yv, ax)).transposed(); key(B['pen'], t, location=g['p'], rotation_euler=M.to_euler())
    n = B['sheets'][-1][0].materials[0].node_tree.nodes; n['ink'].outputs[0].default_value = o['ink']; n['wet'].outputs[0].default_value = o['wet']; n['sign'].outputs[0].default_value = o['sign']; n['gone'].outputs[0].default_value = o.get('gone', 0.); [setattr(n[k].outputs[0], 'default_value', o[k]) for k in ('rev', 'im', 'gleam') if k in n and k in o]; B['back'].node_tree.nodes['gain'].outputs[0].default_value = o['back']
    for k, l in B['L'].items():
        g = o['lights'].get(k); l.hide_render = g is None
        if g: l.location = g['loc']; l.rotation_mode = 'QUATERNION'; l.rotation_quaternion = lookat(g['loc'], g['aim']); l.data.size, l.data.size_y = g['size']; l.data.shape = g.get('shape', 'RECTANGLE'); l.data.energy = g['e'] * (BOOST if k == 'glow' else 1); l.data.color = g['col']; l.data.spread = math.radians(g['spread'])
        l.visible_glossy = bool(g and g.get('gloss', True) and k != 'fill')
        if g and k == 'pool' and 'gobo' in g:
            w, h, tu = g['gobo']; p, a = np.array(g['loc']), np.array(g['aim']); q = .45; o_ = B['gobo']; o_.location = p + (a - p) * q; o_.rotation_euler = (0, 0, math.radians(tu)); w, h = w * q / 2, h * q / 2
            o_.data.vertices.foreach_set('co', flag(w, h, g.get('round', 0.)).ravel()); o_.data.update()
        if k == 'pool': B['gobo'].hide_render = not (g and 'gobo' in g)
    sc.frame_set(f)
def render(shot, fr, scale=1., spp=8):
    global PATH; import bpy, time, resource; PATH = sigpath(); B = build(shot in ('sign', 'finale'), shot in ('deal', 'finale', 'held')); sc = B['sc']; sc.render.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(spp); y.use_adaptive_sampling = True; y.adaptive_threshold = .02; y.adaptive_min_samples = max(8, int(spp) // 2); y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.denoising_prefilter = os.environ.get('PRE', 'FAST')
    y.max_bounces = 4; y.diffuse_bounces = 2; y.glossy_bounces = 3; y.transmission_bounces = 0; y.transparent_max_bounces = 2; y.sample_clamp_indirect = 3; y.sample_clamp_direct = 30; y.caustics_reflective = y.caustics_refractive = False; y.use_light_tree = True; y.blur_glossy = .5
    R = sc.render; R.threads_mode = 'FIXED'; R.threads = int(os.environ.get('THR', 4)); R.resolution_x, R.resolution_y = 1080, 1920; R.resolution_percentage = int(round(100 * float(scale))); R.use_persistent_data = True; R.use_motion_blur = True; R.motion_blur_shutter = .5; R.motion_blur_position = 'CENTER'
    if os.environ.get('CROP'): R.use_border = R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = (float(v) for v in os.environ['CROP'].split(','))
    R.image_settings.file_format = 'OPEN_EXR'; R.image_settings.color_depth = '16'; R.image_settings.color_mode = 'RGB'; sc.view_settings.view_transform = 'Raw'; os.makedirs(f'{RAW}/{shot}', exist_ok=True)
    for f in frames(fr):
        out = f'{RAW}/{shot}/{f:05d}.exr'
        t = time.time(); c0 = sum(resource.getrusage(0)[:2]); setframe(B, shot, f); y.seed = f + int(os.environ.get('SEED', 0)); y.samples = int(spp) * (4 if shot == 'finale' and f == 900 else 1)      # 900 stands for forty frames
        R.filepath = out + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(out + '.tmp.exr', out); print(f'FRAME {shot} {f} {time.time() - t:.1f}s cpu {sum(resource.getrusage(0)[:2]) - c0:.0f}s', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'tex': tex()
    elif sys.argv[1] == 'grade': grade(*sys.argv[2:])
    elif sys.argv[1] == 'render': render(*sys.argv[2:])
    elif sys.argv[1] == 'run': run(*sys.argv[2:])
    elif sys.argv[1] == 'held': held(*sys.argv[2:])
    elif sys.argv[1] == 'buyer': buyer(sys.argv[2])
