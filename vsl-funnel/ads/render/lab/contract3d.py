"""THE CONTRACT: one paper, one stamp, one pen, one walnut desk (Blender Cycles). How-to: contract3d.md
    python3 contract3d.py tex                                    prints, ink, fibre, walnut, backdrop as pictures -> $C3D or $LF/tmp/c3d/b
    $BPY contract3d.py render SHOT FRAMES [SCALE SPP]            SHOT = stamp loop turn held verso schedule finale last, FRAMES = 11 or 0-31 or 0,6,11   -> $RAW/SHOT/FFFFF.exr
    python3 contract3d.py grade SHOT FRAMES [OUTDIR]             light -> display, 16 bit png (default $LF/hero/SHOT)
    python3 contract3d.py run SHOT FRAMES [SCALE SPP OUTDIR]     both, resumable, raw files are removed again
Metres. Page A4, x to the right, y to the head of the page, z up, middle of the page at 0, table at z = 0. Page positions in mm from its top left corner."""
import sys, os, math, subprocess
import numpy as np
LF = os.environ['LF']; T = os.environ.get('C3D', LF + '/tmp/c3d/b'); RAW = os.environ.get('RAW', T + '/raw'); FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../remotion/public/fonts/')
PW, PH = 210., 297.; K = 28                                 # page mm, pixels per mm of the print
STC, STR, STS = (107., 146.), 4.5, (128., 38.)              # stamp: middle on the page, turn in degrees, picture size in mm
SGO, SGS = (30., 172.), (150., 56.)                         # signature picture: top left corner on the page, size
LINEY, LINE2 = 208., 268.                                   # the vendor's line, the buyer's
TH = .00038; NS = 6                                         # sheet thickness, sheets in the stack
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mixv(a, b, p): return tuple(x * (1 - p) + y * p for x, y in zip(a, b))
# ================================================================ pictures
FOOT = 'Specimen prepared for film. Not an offer and not legal advice.'
TEXT = dict(                                                # every word is read; *bold*
    pre="This Agreement is between the person who signs below as *Vendor* and the person who signs below as *Buyer*. The Vendor owns the business described in Schedule 1 (the *Business*). The Vendor wishes to sell it and the Buyer wishes to buy it, on these terms.",
    c1="*Sale.* On completion the Vendor sells and the Buyer buys the Business as a going concern, with its goodwill, equipment, stock and records, clear of any other claim. Cash in the bank and debts from before completion stay with the Vendor.",
    c2="*Payment.* Nothing is payable on or before completion. From completion the Buyer owes the whole price to the Vendor and pays it by instalments, on the dates and with the interest set out in Schedule 2. The Buyer may pay early without penalty.",
    c3="*Security.* Until the last instalment is paid, the Vendor holds a first charge over the Business. If an instalment stays unpaid after written notice and the period for remedy in Schedule 2, the Vendor may call for the balance and enforce the charge.",
    c5="*The Vendor.* The Vendor has decided to step back from the Business, has taken independent advice, and accepts payment over time instead of the whole price at completion.")
LETS = (17.2, 32.6)                                         # I and M end here in the stamp picture, mm from its left edge (tex prints them)
def tex(what='page fibre stamp sign walnut'):
    import cv2; from PIL import Image, ImageDraw, ImageFont
    os.makedirs(T, exist_ok=True); r = np.random.default_rng(7); G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); L0, L1 = 32., 178.
    def noise(h, w, px):
        a = cv2.resize(r.standard_normal((int(h / px) + 3, int(w / px) + 3)).astype(np.float32), None, fx=px, fy=px, interpolation=cv2.INTER_CUBIC)[:h, :w]; return a / a.std()
    def save(n, a, bits=8): m = 255 if bits == 8 else 65535; cv2.imwrite(f'{T}/{n}.png', np.clip(a * m + .5, 0, m).astype(np.uint8 if bits == 8 else np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    TXT, BLD, CLS, CLL = (FONTS + n + '.ttf' for n in ('StudyText', 'StudyTextBold', 'StudyClaimS', 'StudyClaimL'))
    LN = ['lnum']                                           # figures as tall as the capitals: the claim face sets small ones by default
    class Page:                                             # a sheet set in lead, drawn at twice the size
        def __init__(s): s.S = 2 * K; s.im = Image.new('L', (int(PW * s.S), int(PH * s.S)), 0); s.d = ImageDraw.Draw(s.im)
        def f(s, p, mm): return ImageFont.truetype(p, mm * s.S)
        def wid(s, t, p, mm, tr=0.): f = s.f(p, 100); return (f.getlength(t, features=LN) / 100 / s.S * mm if not tr else sum(f.getlength(c, features=LN) for c in t) / 100 / s.S * mm + tr * mm * (len(t) - 1))
        def text(s, t, x, y, p, mm, tr=0., right=False):    # baseline at y, tr = tracking as a part of the size
            f = s.f(p, mm); X = (x - (s.wid(t, p, mm, tr) if right else 0)) * s.S
            if not tr: s.d.text((X, y * s.S), t, font=f, fill=255, anchor='ls', features=LN); return x + f.getlength(t, features=LN) / s.S
            for c in t: s.d.text((X, y * s.S), c, font=f, fill=255, anchor='ls', features=LN); X += f.getlength(c, features=LN) + tr * mm * s.S
        def fit(s, t, x0, x1, y, p, tr=0.):                 # ink from x0 to x1, not the box of the letters
            mm = 5.
            for _ in range(4): f = s.f(p, mm); a = f.getbbox(t[0], anchor='ls', features=LN)[0] / s.S; b = (f.getlength(t[-1]) - f.getbbox(t[-1], anchor='ls')[2]) / s.S; mm *= (x1 - x0) / (s.wid(t, p, mm, tr) - a - b)
            s.text(t, x0 - a, y, p, mm, tr); return -s.f(p, mm).getbbox('H', anchor='ls')[1] / s.S
        def rule(s, x0, x1, y, th): s.d.rectangle((x0 * s.S, (y - th / 2) * s.S, x1 * s.S - 1, (y + th / 2) * s.S - 1), fill=255)
        def para(s, t, x0, x1, y, mm=3.05, lead=4.4):       # justified, word gaps as even as the text allows (least squares over all breaks)
            W_ = [[(p, b) for b, p in zip((0, 1) * 9, w.split('*')) if p] for w in __import__('re').sub(r'\*([^*]+)\*', lambda q: ' '.join(f'*{v}*' for v in q[1].split()), t).split()]; fo = s.f(TXT, mm), s.f(BLD, mm); wl = [sum(fo[b].getlength(p) for p, b in w) / s.S for w in W_]; sp = fo[0].getlength(' ') / s.S; n = len(W_); best = [(1e9, 0)] * n + [(0., n)]
            for i in range(n - 1, -1, -1):
                for j in range(i + 1, n + 1):
                    nat = sum(wl[i:j]) + sp * (j - i - 1); sl = (x1 - x0 - nat) / max(1, j - i - 1) / sp
                    if sl < -.22: break
                    c = (0. if j == n and sl >= 0 else sl ** 2 * (4 if sl < 0 else 1)) + best[j][0]
                    if c < best[i][0]: best[i] = (c, j)
            i = q = 0
            while i < n:
                j = best[i][1]; gap = sp if j == n and sum(wl[i:j]) + sp * (j - i - 1) < x1 - x0 else (x1 - x0 - sum(wl[i:j])) / max(1, j - i - 1); X = x0
                for w, l in zip(W_[i:j], wl[i:j]):
                    X_ = X
                    for p, b in w: s.d.text((X_ * s.S, (y + q * lead) * s.S), p, font=fo[b], fill=255, anchor='ls'); X_ += fo[b].getlength(p) / s.S
                    X += l + gap
                i = j; q += 1
            return y + (q - 1) * lead
        def ink(s): a = np.asarray(s.im.resize((int(PW * K), int(PH * K)), Image.BOX), np.float32) / 255; return a
    def laid(h, w, k):                                      # laid paper: wires 1 mm apart, chains 26 mm apart, a mould is never quite even. 0..1
        y, x = np.mgrid[0:h, 0:w].astype(np.float32) / k; q = r.standard_normal((h // k + 3, 9)).astype(np.float32); am = np.clip(1 + .22 * cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC), .3, 1.6); wv = cv2.resize(r.standard_normal((7, 6)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .10
        ch = np.exp(-(((x + 5 + wv * 2) % 26 - 13) / .32) ** 2); return ((.5 + .5 * np.cos(2 * math.pi * (y + wv))) ** 1.6 * am * (1 - .7 * ch) + .55 * ch) / 1.6
    def put(name, pg, groove=False):                        # ink with the breath of a press; its bite; laid lines; the buyer's line pressed without ink
        I = pg.ink(); q = I * np.clip(1.0 - .025 * np.abs(noise(*I.shape, 11)) - .012 * np.abs(noise(*I.shape, 90)), .85, 1); save(name, q); B = G(I, 2.2); h, w = I.shape; Z = np.clip(B, 0, 1) / 1.3
        if groove: y, x = np.mgrid[0:h, 0:w].astype(np.float32) / K; e = np.clip((.23 - np.abs(y - LINE2)) / .09 + .5, 0, 1) * np.clip((x - 32) / .15 + .5, 0, 1) * np.clip((162 - x) / .15 + .5, 0, 1); Z = np.maximum(Z, e * e * (3 - 2 * e) * .98)
        lo = cv2.resize(Z, (w // 2, h // 2), interpolation=cv2.INTER_AREA); lo = np.clip(lo + .29 * laid(h // 2, w // 2, K // 2) * (1 - .6 * np.clip(lo * 2, 0, 1)), 0, 1); save(name.replace('print', 'press'), lo, 16); return I
    if 'page' in what:
        p = Page(); print('title cap', p.fit('BUSINESS PURCHASE AGREEMENT', L0, L1, 25, TXT, .10)); p.rule(L0, L1, 29.6, .18); ends = [p.para(TEXT['pre'], L0, L1, 37)]
        for n, k, y in (('1', 'c1', 51.6), ('2', 'c2', 66.2), ('3', 'c3', 80.8), ('5', 'c5', 177.)): p.text(n, L0, y, TXT, 3.05); ends.append(p.para(TEXT[k], L0 + 9, L1, y))
        p.text('4', L0, 95.4, TXT, 3.05); p.text('Purchase price', L0 + 9, 95.4, BLD, 3.05); print('claim cap', p.fit('100% VENDOR FINANCE', L0, L1, 106.5, CLS, .012), 'last lines', ends)
        for y in (111.5, 122.4): p.rule(L0, L1, y, .12)
        for x, a, b in ((L0, 'Deposit: ', 'none'), (108., 'Paid: ', 'over time')): p.text(b, p.text(a, x, 118.2, TXT, 4.1), 118.2, BLD, 4.1)
        p.rule(L0, 150, LINEY, .25); p.text('Vendor', L0, LINEY + 6.2, TXT, 3.8); p.text('Buyer', L0, LINE2 + 6.2, TXT, 3.8); p.text(FOOT, L0, 289, TXT, 2.3); front = put('print', p, True)
        # Schedule 2: the empty row at 208 is the vendor's line of the next picture, so the rules have its length and its weight
        p = Page(); mm = 146 / p.wid('BUSINESS PURCHASE AGREEMENT', TXT, 1., .10); p.text('SCHEDULE 2', L0, 25, TXT, mm, .10); p.rule(L0, L1, 29.6, .18); p.text('Payments', L0, 41.5, BLD, 5.6)
        y = 52.
        for n, t in enumerate(SCHED, 1): p.text(str(n), L0, y, TXT, 3.05); y = p.para(t, L0 + 9, L1, y) + 5.8
        for y, t in ((97, 'Price: '), (110, 'Date of completion: ')): x = p.text(t, L0, y, TXT, 3.6); p.rule(x + .6, 150, y + .6, .18)
        for x, t in ((66., 'Date'), (97., 'Amount'), (128., 'Interest')): p.text(t, x, 140.4, TXT, 3.6)
        p.rule(L0, 150, 143, .25)
        for y, t in zip((156, 169, 182, 195, 208), ('First instalment', 'Second instalment', 'Third instalment', 'Fourth instalment', '')): p.rule(L0, 150, y, .25); t and p.text(t, L0, y - 4., TXT, 3.6)
        x = p.text('Period for remedy: ', L0, 232, TXT, 3.6); p.rule(x + .6, 150, 232.6, .18); p.text(FOOT, L0, 289, TXT, 2.3); put('print_schedule', p)
        # the back of the sheet: two numbers, two empty lines; the front shows through as little as good paper allows
        p = Page()
        for n, y in (('1', 128.), ('2', 176.)): f_ = 12 / (-p.f(CLL, 100).getbbox('1', anchor='ls', features=LN)[1] / p.S / 100); p.text(n, L0, y, CLL, f_); p.rule(58, L1, y, .25)
        I = put('print_verso', p); save('through', G(front[:, ::-1].copy(), 4.))
    if 'fibre' in what:                                     # cotton: relief of felt and fibres, 80 mm, tiles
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
        H_ = felt * .34 + a * .9; H_ = np.clip((H_ - np.quantile(H_, .001)) / (np.quantile(H_, .999) - np.quantile(H_, .001)), 0, 1); save('fibre', H_, 16)
    if 'stamp' in what:                                     # the impression: one word, a rule above, a rule below, solid ink
        r = np.random.default_rng(11); H_ = cv2.imread(T + '/fibre.png', -1).astype(np.float32) / 65535; ks = 40; w, h = int(STS[0] * ks), int(STS[1] * ks); f = ImageFont.truetype(CLL, 1000); q = 10 * ks / -f.getbbox('H', anchor='ls')[1]; f = ImageFont.truetype(CLL, 1000 * q); bb = f.getbbox('IMPOSSIBLE', anchor='ls'); x0, x1 = (w - bb[2] + bb[0]) / 2, (w + bb[2] - bb[0]) / 2
        im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); d.text((x0 - bb[0], h / 2 + 5 * ks), 'IMPOSSIBLE', font=f, fill=255, anchor='ls'); [d.rectangle((x0, h / 2 + a * ks, x1, h / 2 + b * ks), fill=255) for a, b in ((-9.4, -8.2), (8.2, 9.4))]; M = np.asarray(im, np.float32) / 255; save('die', cv2.flip(M, 1))
        fib = np.tile(cv2.resize(H_, None, fx=ks * 80 / 4096, fy=ks * 80 / 4096), (2, 2))[:h, :w]; S = np.clip((G(M, 1.6) - .46 + (fib - .5) * .20 + noise(h, w, 6) * .02) * 3.6 + .5, 0, 1); di = cv2.distanceTransform((S > .5).astype(np.uint8), cv2.DIST_L2, 5) / ks          # ink creeps a hair into the fibres at the edge
        pr = 1 + np.clip(noise(h, w, 420) * .012 + noise(h, w, 140) * .007, -.03, .03); x = np.mgrid[0:h, 0:w][1].astype(np.float32); mid_ = np.clip((di - .22) / .75, 0, 1); mid_ = mid_ * mid_ * (3 - 2 * mid_); D = S * (pr + .030 - .075 * np.clip((x - x0) / (x1 - x0), 0, 1)) * (1.05 + .16 * np.exp(-(di / .20) ** 2) - mid_ * np.clip(.19 + .06 * noise(h, w, 60) - .20 * (fib - .5), 0, .38))      # steel on cotton: the ink is pushed to the edges, thinner in the middle of a broad stroke, and the hand leaned to the left
        vo = np.zeros((h, w), np.float32); qy, qx = np.nonzero((di > .16) & (fib < .42)); pk = r.choice(len(qy), 120, replace=False)
        for a, b in zip(qx[pk], qy[pk]): cv2.ellipse(vo, (int(a * 16), int(b * 16)), (int(r.gamma(3., .95) * 16) + 14, int(r.gamma(3., .6) * 16) + 12), r.uniform(0, 180), 0, 360, float(r.uniform(.35, .95)), -1, cv2.LINE_AA, 4)
        D = D * (1 - G(vo, 1.1)) / 1.2; save('stamp', D, 16); save('stampress', cv2.resize(G(M, 5.) * np.clip(pr, .3, 1.1) / 1.1, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 16)
        print('word %.1f mm' % ((x1 - x0) / ks), 'letters end', *(round((x0 - bb[0] + f.getlength(c)) / ks, 2) for c in ('I', 'IM', 'IMP')), 'P starts', round((x0 - bb[0] + f.getlength('IM') + f.getbbox('P', anchor='ls')[0]) / ks, 2)); xi = int(round((x0 - bb[0] + (f.getlength('I') + f.getbbox('I', anchor='ls')[2] + f.getbbox('M', anchor='ls')[0]) / 2) / 1))
        # when the ink leaves each spot, 0..1 (half scale, 1 = never): from left to right inside each letter, uneven, along the fibres. First M, then I; the two rules in one sweep up to the P
        a_i, a_m = x0, x0 - bb[0] + f.getlength('I') + f.getbbox('M', anchor='ls')[0]; b_i, b_m = x0 - bb[0] + f.getbbox('I', anchor='ls')[2], x0 - bb[0] + f.getlength('I') + f.getbbox('M', anchor='ls')[2]; ap = x0 - bb[0] + f.getlength('IM') + f.getbbox('P', anchor='ls')[0]; BK = np.ones((h, w), np.float32); cut = int((b_i + a_m) / 2); X = np.mgrid[0:h, 0:w][1].astype(np.float32); nn = np.clip(noise(h, w, 130) * .33 + noise(h, w, 60) * .06 + .5, 0, 1); fb = np.clip(G(fib, 4) * 1.6 - .3, 0, 1); mid = np.s_[int(h / 2 - 6.6 * ks):int(h / 2 + 6.6 * ks)]
        for a, b, lo, hi, t0, t1 in ((0, cut, a_i, b_i, .45, 1.), (cut, int((b_m + ap) / 2), a_m, b_m, 0., .60)): q = (mid, np.s_[a:b]); v = .80 * (X[q] - lo) / (hi - lo) + .10 * nn[q] + .04 * G(fb, 9)[q]; ins = M[q] > .4; e = np.sort(v[ins])[::97]; BK[q] = (t0 + (t1 - t0) * np.interp(v, e, np.linspace(0, 1, len(e)))) / 2
        for q in (np.s_[:int(h / 2 - 6.6 * ks)], np.s_[int(h / 2 + 6.6 * ks):]): v = (X[q] - x0) / (ap - x0); BK[q] = np.where(v < 1, np.clip(.04 + .92 * v + .05 * (nn[q] - .5) + .05 * (fb[q] - .5), 0, 1) / 2, 1.)
        save('back', BK, 16)
    if 'sign' in what:                                      # the signature: a stroke, no letters. time map (when the nib was there) + ink
        r = np.random.default_rng(12); p, tm, wd = sigpath(); ks = 30; w, h = int(SGS[0] * ks), int(SGS[1] * ks); TM = np.ones((h, w), np.float32); DK = np.zeros((h, w), np.float32); pu = np.stack([(p[:, 0] - SGO[0]) * ks, (p[:, 1] - SGO[1]) * ks], 1)
        for i in range(len(p) - 1, -1, -1): c = tuple(int(v * 16) for v in pu[i]); R = int(wd[i] / 2 * ks * 16); cv2.circle(TM, c, R + 40, float(tm[i]), -1, cv2.LINE_8, 4); cv2.circle(DK, c, R, 1., -1, cv2.LINE_AA, 4)
        wob = noise(h, w, 4) * .10 + noise(h, w, 13) * .08; DK = np.clip((G(DK, 1.3) - .45 + wob * .3) * 3.5 + .5, 0, 1); di = cv2.distanceTransform((DK > .5).astype(np.uint8), cv2.DIST_L2, 5) / ks; save('sigt', TM / 3, 16); save('sigd', DK * (.90 + .10 * np.exp(-di / .1)), 16); save('sigh', np.clip(di / .45, 0, 1) ** .6, 16); print('signature', pu.min(0) / ks + SGO, pu.max(0) / ks + SGO)
    if 'walnut' in what:                                    # polished walnut, 600 mm: B growth rings with their figure, G pores along the grain, R wiping arcs and haze of the polish
        r = np.random.default_rng(13); N = 4096; k = N / 600.; y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N
        def warp(sx, sy): a = cv2.resize(r.standard_normal((max(4, int(sy)), max(4, int(sx)))).astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC); return a / a.std()
        lev = y * 13 + .50 * warp(3, 5) + .13 * warp(5, 14) + .03 * warp(9, 60) + 1.3 * np.exp(-((y - .46) / .10) ** 2) * np.exp(-((x - .4) / .5) ** 2); ring = (lev * 2.3 + .10 * warp(6, 90)) % 1; ring = np.minimum(ring / .82, (1 - ring) / .18) ** 1.4 * np.clip(.55 + .30 * warp(3, 26), .1, 1.1);          # early wood turns slowly into late wood, then breaks off
        st = warp(26, 1700) * .55 + warp(60, 700) * .45; fig = ring * .34 + .34 * (st * .3 + .5) + .32 * np.clip(warp(3, 34) * .3 + .5, 0, 1); fig = np.clip(fig, 0, 1)
        po = np.zeros((N, N), np.uint8)
        for _ in range(42000): c = r.uniform(0, N, 2); L = r.gamma(3., 1.1) * k; a = r.normal(0, .035) + .10 * math.sin(c[0] / N * 6); cv2.line(po, (int(c[0] * 16), int(c[1] * 16)), (int((c[0] + L * math.cos(a)) * 16), int((c[1] + L * math.sin(a)) * 16)), int(r.integers(40, 230)), 1, cv2.LINE_AA, 4)
        a = np.zeros((N, N), np.uint8)
        for _ in range(900): c = r.uniform(-.3, 1.3, 2) * N; R = r.uniform(30, 260) * k; s = r.uniform(0, 360); cv2.ellipse(a, (int(c[0] * 16), int(c[1] * 16)), (int(R * 16), int(R * r.uniform(.8, 1) * 16)), 0, s, s + r.uniform(4, 40), int(r.integers(12, 70)), 1, cv2.LINE_AA, 4)
        hz = noise(N, N, 700) * .5 + noise(N, N, 260) * .35 + noise(N, N, 90) * .2; cv2.imwrite(f'{T}/walnut.png', np.dstack([(fig * 255).astype(np.uint8), po, np.clip(hz * 38 + 100 + a * .6, 0, 255).astype(np.uint8)]))
    if not os.path.exists(T + '/back.npy'):                 # the room behind, from the stage
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import studio
        q = sum(studio.load(k) * g for k, g in (('city', 1.05), ('sky', .45), ('warm', .5)))[..., ::-1]; np.save(T + '/back.npy', q.astype(np.float32))
SCHED = ("This Schedule belongs to clauses 2 and 3 of the Agreement.",
         "The Buyer pays the price to the Vendor by the instalments below, each on its date and with the interest beside it.",
         "Interest is charged only on the part of the price that is still unpaid.",
         "If an instalment is unpaid on its date, the Vendor may give written notice. The Buyer then has the period for remedy below to pay it.")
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
    return np.stack([38 + c[:, 0], LINEY - 1.2 - .72 * c[:, 1]], 1), t, np.maximum(w, .16)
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
    """the two ends of the buyer's line in 1080 x 1920, for the words of the edit -> hero4k/finale/line.json"""
    import json; path(); X = np.array([(32 - PW / 2) / 1000, (162 - PW / 2) / 1000]); Y = np.full(2, (PH / 2 - LINE2) / 1000); Q = np.c_[X, Y, TOP + curl(X, Y, NS - 1, {}), np.ones(2)]; o = {}
    for f in frames(fr): q = camera(state('finale', float(f)), 1080, 1920) @ Q.T; o[str(f)] = [round(float(v), 2) for v in (q[:2] / q[2]).T.ravel()]
    os.makedirs(LF + '/hero4k/finale', exist_ok=True); json.dump(o, open(LF + '/hero4k/finale/line.json', 'w')); print(o)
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
        if o.get('rev', -9.) > -.45 and o['rev'] < 1.2: b = math.radians(STR); hull(o, np.array([(math.cos(b) * u_ - math.sin(b) * v_, math.sin(b) * u_ + math.cos(b) * v_, 0) for u_ in (-.054, -.031) for v_ in (-.0098, .0098)]) + at(*STC, TOP), 2 * k)      # letters on their way out: every frame its own
        if 32 < o.get('fill', 0.) < 161.9: hull(o, np.array([at(x_, y_, TOP) for x_ in (o['fill'] - 8, o['fill'] + 3) for y_ in (LINE2 - 1, LINE2 + 1)]), 2 * k)      # the front of the ink in the buyer's line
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
FAST = {'finale': set(range(849, 860)) | set(range(889, 897))}     # the camera runs, everything is blurred by far more than a pixel: half the size, a quarter of the time
def grade(shot, fr, out=None):
    """16 bit png; into a folder below hero4k: 8 bit jpg, dithered, no colour subsampling"""
    import cv2; out = out or f'{LF}/hero/{shot}'; os.makedirs(out, exist_ok=True)
    for f in frames(fr):
        z_ = steady(shot, f, 0 if shot == 'last' or (shot, f) in (('finale', 900), ('finale', 805), ('stamp', 26)) else 2) if shot != 'lab' else raw(shot, f)
        if 'hero4k' in out and f in FAST.get(shot, ()) and z_.shape[1] == 1080: z_ = np.maximum(cv2.resize(z_, (2160, 3840), interpolation=cv2.INTER_CUBIC), 0)
        y = develop(z_)[..., ::-1]
        if 'hero4k' in out: r = np.random.default_rng(f); y = y * 255 + r.random(y.shape, np.float32) - r.random(y.shape, np.float32); cv2.imwrite(f'{out}/{f:05d}.jpg', np.clip(y + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        else: cv2.imwrite(f'{out}/{f:05d}.png', (y * 65535 + .5).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 3])
def lookthrough(W, H):
    """what a sheet lets through when a lamp stands behind it, in the pixels of the shot `held`: paper (cloudy, fibres), print and stamp as optical densities. W x H x 3, 1 = clear paper"""
    import cv2; r = np.random.default_rng(77); M = np.linalg.inv(np.array([[1, 0, -.5], [0, 1, -.5], [0, 0, 1.]]) @ page_to_frame('held', 476, W, H)[0]); X, Y = np.meshgrid(np.arange(W, dtype=np.float64), np.arange(H, dtype=np.float64)); q = np.stack([X, Y, np.ones_like(X)], -1) @ M.T; mx, my = (q[..., 0] / q[..., 2] * 1000 + PW / 2), (PH / 2 - q[..., 1] / q[..., 2] * 1000); ppm = W / 150.
    def pic(n, u, v, k, wrap=False):                        # k = pixels a mm in the picture
        a = cv2.imread(f'{T}/{n}.png', -1); a = a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255); s = k / ppm
        if s > 1: a = cv2.GaussianBlur(a, (0, 0), .45 * s)
        return cv2.remap(a, (u * k - .5).astype(np.float32), (v * k - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP if wrap else cv2.BORDER_CONSTANT).clip(0, 1.2)
    P = pic('print', mx, my, K); t = math.radians(STR); a, b = mx - STC[0], -(my - STC[1]); su, sv = a * math.cos(t) + b * math.sin(t) + STS[0] / 2, STS[1] / 2 - (-a * math.sin(t) + b * math.cos(t)); D = pic('stamp', su, sv, 40) * 1.2; im = pic('back', su, sv, 40) < .55; im &= (su > 10.4) & (su < 32.9) & (sv > 13.5) & (sv < 24.5); HS = pic('stampress', su, sv, 20)
    c, s_ = math.cos(.5), math.sin(.5); fx, fy = mx + 185, my + 265; fu, fv = (c * fx - s_ * fy), (s_ * fx + c * fy); fib = pic('fibre', fu % 80, (-fv) % 80, 4096 / 80., True)          # the same relief as on the front
    def cloud(mm): n = max(4, int(W / ppm / mm) + 4); a = r.standard_normal((int(n * H / W) + 4, n)).astype(np.float32); a = cv2.resize(a, None, fx=mm * ppm, fy=mm * ppm, interpolation=cv2.INTER_CUBIC)[int(ppm * mm):, int(ppm * mm):][:H, :W]; return a / a.std()
    fl = cloud(.7) * .34 + cloud(1.5) * .42 + cloud(3.2) * .34 + cloud(8.) * .30; fl = (fl + .16 * fl ** 2); fl -= fl.mean()                       # flocs: the pulp never lies evenly
    fi = np.zeros((H, W), np.float32)
    for _ in range(int(2.6 * W / ppm * H / ppm)):               # single fibres in the depth of the sheet, unsharp
        L_ = r.gamma(3., .8) * ppm; an = r.uniform(0, 6.283); aa = an + r.normal(0, 1.3) * np.linspace(0, 1, 8) + r.normal(0, .3, 8).cumsum() * .4; pt = np.stack([np.cos(aa), np.sin(aa)], 1).cumsum(0) * L_ / 8 + r.uniform(0, 1, 2) * (W, H); cv2.polylines(fi, [(pt * 16).astype(np.int32)], False, float(r.uniform(.2, 1.) * r.choice((1, 1, -.6))), max(1, int(round(.05 * ppm))), cv2.LINE_AA, 4)
    fi = cv2.GaussianBlur(fi, (0, 0), max(.4, .055 * ppm)); la = pic('press', mx, my, K / 2) - pic('print', mx, my, K) / 1.3; mass = .073 * fl + .12 * (fib - .5) + .15 * fi - .10 * HS - .42 * np.clip(la, 0, .3)          # natural log; where the stamp pressed, the sheet is thinner
    base = np.stack([np.exp(-mass * k) for k in (1., 1.015, 1.04)], -1); lg = math.log(10); D = np.clip(D, 0, 1.08) * np.where(im, 1.10, 2.0); print('density I M / rest', round(float(np.median(D[im & (D > .8)])), 2), round(float(np.median(D[~im & (D > 1.4)])), 2))
    return (base * np.exp(-lg * 2.3 * P ** 1.25)[..., None] * np.stack([np.exp(-lg * D * k) for k in (.37, 1.06, 1.)], -1)).astype(np.float32), mx, my
def held(fr, scale=1, out=None):
    """the still of `held` and the lamp that moves in behind it, in linear light: front * its lamp + what comes through. No pixel outside the sheet is touched"""
    import cv2, OpenEXR; c = OpenEXR.File(f'{RAW}/held/00476.exr').channels(); F = np.clip((c.get('RGB') or c.get('RGBA')).pixels[..., :3].astype(np.float32), 0, 60); F = F if float(scale) == 1 else cv2.resize(F, None, fx=float(scale), fy=float(scale), interpolation=cv2.INTER_CUBIC); H, W = F.shape[:2]; Tr, mx, my = lookthrough(W, H); out = out or f'{LF}/hero/held'; os.makedirs(out, exist_ok=True)
    for f in frames(fr):
        a = (1 - smooth(484.5, 493.5, f)) ** 1.2; q = smooth(483.5, 498.5, f) * .8 + np.clip((f - 483.5) / 15, 0, 1) * .2; lx, ly = 8 + 84 * q, 160 - 13 * q; h = 62 - 2 * q; e = smooth(484, 488, f)                      # lamp: place behind the page, distance, how far it is up
        d2 = (mx - lx) ** 2 + ((my - ly) * 1.38) ** 2; E = (1 + d2 / h ** 2) ** -3.1 * (54 / h) ** 1.4 + .42 * np.exp(-d2 / (2 * 16. ** 2)); E = np.maximum(E - .007, 0)
        X = F * (a + .006 * (1 - a)) + (E * e * 1.45)[..., None].astype(np.float32) * Tr * np.float32((1., .925, .80)); s = 1 + .010 * smooth(497, 520, f)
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

    x = np.maximum(x * .92, 0); y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); y = .72 * y + .28 * (1 - np.exp(-1.55 * x)); y = np.clip(y, 0, 1); l = y @ np.float32((.2126, .7152, .0722)); y = np.clip(y, 0, 1)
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
    dent = .0018 * smooth(10.95, 11.9, t) - .0013 * smooth(12.1, 14.2, t) + .00012 * math.sin((t - 13) * 1.9) * math.exp(-max(t - 13, 0) / 1.6) * (t > 13) * (1 - smooth(14, 15.5, t)) - .00036 * smooth(17, 20, t)
    up_ = max(t - 17, 0) / 6; h += .24 * up_ ** 2.; tilt = 26 * smooth(17, 21, t); lift = .0012 * math.exp(-max(t - 11.6, 0) / 3.4) * math.sin(max(t - 11.3, 0) * 1.15) if t > 11.3 else 0.
    return dict(h=h, tilt=tilt, dent=dent if t > 10.9 else 0., lift=lift, dx=.25 * smooth(-5.2, -12.5, t), dy=.075 * smooth(-.6, -4.2, t))
SEAM = dict(cam=dict(aim=at(105, 131, TOP), el=57, az=0., d=.492, roll=0.), lens=70, f=9.)
WARM, COLD = (1., .945, .875), (1., 1., 1.)                  # one lamp, ivory; the dark is neutral, the colourist (grade.py) makes the night
def L(loc, aim, size, e, col, spread=100, gloss=True): return dict(loc=loc, aim=aim, size=size, e=e, col=col, spread=spread, gloss=gloss)
def cone(sp): a = math.radians(sp / 2); return math.tan(a) / (math.tan(a) - a)      # how bright the middle of a lamp gets when its spread is narrowed
def slab(loc, aim, w, h, turn, e, col, soft=.045, gloss=True, spread=150, point=None): return dict(loc=loc, aim=aim, point=aim if point is None else point, size=(soft, soft), e=e * cone(150) / cone(spread), col=col, spread=spread, gloss=gloss, gobo=(w / 1000, h / 1000, turn))        # a sheet of light w x h mm on the page, cut by a flag
RAKE, HIGH = (-.21, .09, .135), (-.22, .22, .26)             # the slab light: low from the side (fibre, relief), or high from behind (the shadow of the stamp falls towards us)
def band(loc, y0, y1, turn, lux, x=105., w=188., soft=.045, col=WARM, gloss=True, spread=150, at_=None):
    aim = at(x, (y0 + y1) / 2); d = np.array(loc) - aim; r = np.linalg.norm(d); return slab(tuple(loc), aim, w, y1 - y0, turn, lux * r ** 3 / d[2], col, soft, gloss, spread, None if at_ is None else at(*at_))     # as bright on the page wherever the lamp hangs
PENIN = .092; REDINK = (.78, 5.3, 4.6)                      # what one full layer of the red ink takes from red, green, blue: #A3161C on this paper
def opening(t):
    """light round the impact: t = reel frame, 0 = first frame of the film and the last of the loop. One lamp behind a flag, straight edges; what is not in it is night"""
    hit = smooth(3, 11, t); lo = mixv(HIGH, RAKE, smooth(1, 10, t))
    return dict(key=L((-.46, .34, .46), at(100, 128), (.30, .20), .9 * (.35 + .65 * hit), WARM, 70), pool=band(lo, 81 - 17 * hit, 121 + 69 * hit, 5 - 4 * hit, 6.2 - .5 * hit, x=100, w=300, soft=.015, spread=38 + 3 * hit, at_=(98 + 2 * hit, 103 + 35 * hit)),
                m1=L((-.30, .04, .03), (0, .002, .20), (.05, .34), .55, (1., .93, .85), 120), m2=L((.30, .08, .03), (0, .002, .20), (.04, .34), .50, (.74, .85, 1.), 120),
                m3=L((-.24, .36, .54), (0, .002, .15), (.30, .07), .70, (1., .96, .92), 110), fill=L((0, -.35, .9), at(105, 150), (.8, .8), .004, COLD))
def state(shot, t):
    """everything that moves, at reel time t (may be a fraction)"""
    o = dict(stamp=None, pen=None, doc=(0., 0., 0.), ink=1., wet=.25, sign=-1., paper={}, lens=70, f=5.6, back=.5, bk=(0., 0.)); c = SEAM['cam']
    if shot in ('stamp', 'loop'):                               # loop = the eight frames before frame 0 in the camera of frame 0
        if shot == 'loop': t = t - 972
        p = pose_stamp(t); o['stamp'] = p; o['paper'] = pose_stamp(min(t, 26)); k = np.clip(t / 11, 0, 1) ** 2; o['cam'] = dict(c, d=c['d'] * (1 - .06 * k), aim=c['aim'] + np.array([0, .0015, 0]) * k); fz = smooth(5, 11, t); o['focus'] = at(105, 103, TOP) * (1 - fz) + at(107, 139, TOP) * fz        # at the hit the camera stops with the stamp
        o['lens'], o['f'] = SEAM['lens'], SEAM['f']; o['ink'] = float(t > 11.5); o['wet'] = 1. - .35 * smooth(16, 40, min(t, 26)); o['lights'] = opening(max(t, 0)); o['back'] = .15; o['blot'] = True; gl = smooth(17.5, 23.5, t); o['sheen'] = (at(92 + 36 * gl, 146 - 5 * gl, TOP), .34 - .31 * gl, (.045, .018))
        if shot == 'loop': up = smooth(-5.4, -.4, t); o['ink'] = 0.; [q.update(e=q['e'] * up + 1e-6) for q in o['lights'].values()]; o['amb'] = up; o['back'] *= up
        if t > 27: o['stamp'] = None
    elif shot == 'held':                                        # the sheet from the front, flat to the lens, one still. The lamp behind it: held()
        o['cam'] = dict(aim=at(105.4, 154.4, TOP), el=89.5, az=0., d=.452, roll=0.); o['lens'], o['f'] = 70, 11.; o['focus'] = at(107, 146, TOP); o['wet'] = .3; o['im'] = .625; o['paper'] = dict(curl=0.); o['back'] = 0.; o['amb'] = .05
        o['lights'] = dict(pool=band((-.27, .15, .22), 99, 170, 2, 7., x=106, w=300, soft=.022, gloss=False, spread=46, at_=(98, 145)), fill=L((0, -.35, .9), at(105, 150), (.8, .8), .006, COLD))
    elif shot in ('finale', 'schedule', 'last'):                        # one take: signature, closer for the two letters, back to the last picture, then locked. schedule = the table in the camera of 805
        V = t; t = 805. if shot == 'schedule' else 900. if shot == 'last' else t          # last: the locked camera of 900 with the lamp on the buyer's line alone. 1 = ink wet, 2 = ink dry
        T0, T1 = 832., 856.; p, tm, wd = PATH; q = np.clip((t - T0) / (T1 - T0), 0, 1); o['sign'] = (t - T0) / 24; x = np.interp(q, tm, p[:, 0]); y = np.interp(q, tm, p[:, 1]); a = max(t - T1, 0); b = max(T0 - t, 0); o['im'] = .625; o['rev'] = (t - 868) / 10.5
        if t < 868: o['pen'] = dict(p=at(x + 2.2 * a ** 1.75 - 2 * b, y - 1.0 * a ** 1.6 - .6 * b, TOP + .00004 + .0030 * a ** 1.5 + .0016 * b ** 1.4), lean=43 + .5 * math.sin(t * .5), turn=-14 + 3 * q)
        if t < 830:                                             # 819 without pen; it comes in along its own axis and is in pose and speed of 830 at 830
            e_ = 830 - t; ax = np.array([.660, -.165, .731]); o['pen']['p'] = np.array(at(p[0, 0] - 4, p[0, 1] - 1.2, TOP + .00004 + .0016 * 2 ** 1.4)) + np.array([-.002 * e_, .0006 * e_, .00296 * e_]) + ax * PENIN * (e_ / 11) ** 2.1
            if t < 819.3: o['pen'] = None
        u = np.clip((t - 824) / 30, 0, 1); u = u * u * (3 - 2 * u) * .5 + u * .5; u = u if t >= 830 else .152 - .0327 * 5.5 * (1 - max((t - 819) / 11, 0) ** 2); k = smooth(847, 862, t); k2 = smooth(887, 899, t)
        C_ = [dict(aim=at(70 + 32 * u, 197, TOP), el=40., az=-10 + 6 * u, d=.27 - .01 * u, roll=0.), dict(aim=at(104.8, 149, TOP), el=57., az=-3., d=.450, roll=1.5), dict(aim=at(97, 206.24, TOP), el=68., az=0., d=.5106, roll=0.)]
        W_ = ((1 - k), k * (1 - k2), k * k2); mx = lambda *v: sum(w_ * np.asarray(v_, float) for w_, v_ in zip(W_, v)); o['cam'] = {h_: mx(*(q_[h_] for q_ in C_)) for h_ in c}; o['f'] = float(mx(5., 4.5, 45.)); o['focus'] = mx(at(66 + 34 * u, 202, TOP), at(84, 148, TOP), at(100, 172, TOP))
        g = smooth(834, 852, t); o['fill'] = 32 + 130 * smooth(887, 899, t) if t > 887 else 0.; o['dry'] = smooth(901, 910, t)
        o['lights'] = dict(key=L((-.46, .34, .46), at(100, 170), (.30, .20), .32, WARM, 70), m1=L((-.52, .10, .15), at(80, 170), (.60, .06), .20, (1., .93, .85), 110), m2=L((.50, .28, .20), at(140, 150), (.50, .05), .26, (.74, .85, 1.), 110), fill=L((0, -.35, .9), at(105, 150), (.8, .8), .008, COLD),
                           pool=band(mixv(mixv((-.27, .05, .15), (-.26, .11, .17), k), (-.26, .08, .20), k2), 171 - 54 * k - 17 * k2, 221 - 48 * k + 104 * k2, 3 + 1.5 * k - 1.5 * k2, 6.0 - 1.2 * k2, x=100, w=300, soft=.022 - .004 * k, spread=44 - 4 * k + 10 * k2, at_=(75 + 33 * k - 4 * k2, 198 - 55 * k + 30 * k2)))
        o['wet'] = .4 - .34 * smooth(851, 858, t); o['back'] = .3
        o['sheen'] = (at(x - 6, y + 1, TOP), .5 * (1 - smooth(850, 857, t)), (.10, .05)) if t < 858 else (at(58 + 16 * smooth(860, 880, t), 148.5, TOP), .24 * smooth(857, 863, t) * (1 - smooth(878, 881, t)), (.030, .016)) if t < 884 else (at(o['fill'] - 10, LINE2, TOP), .22 * smooth(887, 889, t) * (1 - o['dry']), (.045, .020))
        if shot == 'schedule': o.update(ink=0., sign=-1.); o['f'] = 32.; o['lights']['pool'] = band((-.62, .16, .34), 40, 330, 0, 5.6, x=85, w=600, soft=.01)          # lit all over: the light that glides over the rows is a flag, pay() lays it on
        if shot == 'last': o['dry'] = float(V > 1.5); o['lights']['pool'] = band((-.26, -.05, .16), 225, 273.5, 1.5, 4.3, x=100, w=300, soft=.010, spread=40, at_=(100, 250)); o['sheen'] = (o['sheen'][0], o['sheen'][1] * (V < 1.5), o['sheen'][2])
    elif shot == 'line':                                        # straight down on the vendor's line, evenly lit; t = pixels a mm. A level of dive3d.py, not a frame
        import dive3d as V; t = float(round(t)); o['cam'] = dict(aim=at(V.LX, V.LY + (960 - V.CY) / t, TOP), el=89.99, az=0., d=70 / 24 * 1080 / (t * 1000), roll=0.); o['lens'], o['f'] = 70, 900.; o['focus'] = at(V.LX, V.LY, TOP); o['ink'] = 0.; o['paper'] = dict(curl=0.); o['back'] = 0.; o['micro'] = float(t > 20); o['lights'] = dict(pool=band((-.62, .40, .36) if t < 20 else (-.50, .36, .55) if t < 50 else (-.42, .32, 1.1), 20, 400, 0, 5., x=91, w=600, soft=.02), fill=L((0, -.35, .9), at(105, 150), (.8, .8), .008, COLD))
    elif shot == 'turn':                                        # from his side of the desk: the contract turns round and moves away, to be read from over there
        q = smooth(344, 366, t); v = np.array([.12, -.62, .40]) - (0, .45, -.04); d = np.linalg.norm(v); o['cam'] = dict(aim=np.array([0, .45, -.04]), el=math.degrees(math.asin(v[2] / d)), az=math.degrees(math.atan2(v[0], -v[1])), d=d, roll=0.); o['lens'], o['f'] = 40, 5.; fz = smooth(366, 374, t); o['focus'] = np.array([0, .40 * q - .02, TOP]) * (1 - fz) + np.array([.03, 1.62, 0.]) * fz; o['doc'] = (0., .40 * q, math.pi * q); o['ink'] = 1.; o['wet'] = .1; o['edge'] = .70; o['back'] = 1.; o['bz'] = None
        o['lights'] = dict(pool=band((-.80, .80, .72), -420, 330, 4, 6.4, x=80, w=560, soft=.03, spread=52, at_=(95, -40)), m1=L((1.15, 2.35, .75), (.05, 1.4, -.02), (.08, .9), 7.5, (.62, .78, 1.), 120), m2=L((-.95, 1.9, .55), (-.05, 1.3, .0), (.05, .7), 1.6, (.70, .84, 1.), 120), m3=L((-.35, .1, .55), (0, 1.2, -.1), (.25, .25), 1.1, WARM, 120), fill=L((0, -.35, .9), at(105, 150), (.8, .8), .008, COLD))
    elif shot == 'verso':                                       # straight down on the back of the sheet: two numbers, two empty lines
        o['cam'] = dict(aim=at(105, 152, TOP), el=89.5, az=0., d=.66, roll=0.); o['lens'], o['f'] = 70, 11.; o['focus'] = at(105, 150, TOP); o['ink'] = 0.; o['back'] = .1; o['blot'] = True; o['lights'] = dict(pool=band((-.24, .06, .19), 100, 204, 2, 5.2, x=100, w=460, soft=.022, spread=60, at_=(88, 150)), fill=L((0, -.35, .9), at(105, 150), (.8, .8), .008, COLD))
    return o
PATH = None
def build(sign=True, rev=False, art=''):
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
        base = m.mix(fib, (.72, .702, .655), (.80, .783, .738))
        if not top: return m.bsdf(Base_Color=base, Roughness=.9, Specular_IOR_Level=.25, Normal=m.bump(m.mul(fib, .085)))
        P = m.ramp(m.img(f'print{art if art[:1] == "_" else ""}.png', uv), .04, .86)
        if art == 'line':                                   # seen from nearer, the vendor's line is a sentence: dive3d.py
            import dive3d as V; sy = m.n('SeparateXYZ', (uv,)).outputs; u = m.math('FRACT', m.add(m.math('DIVIDE', m.sub(m.mul(sy[0], PW), V.LX), V.STEP), .5)); v = m.sub(m.mul(m.sub(1., sy[1]), PH), LINEY); im_ = m.img('micro.png', m.n('CombineXYZ', (u, m.sub(.5, m.math('DIVIDE', v, .40)), 0.)).outputs[0]); on_ = m.mul(m.val('micro'), m.mul(m.math('LESS_THAN', m.math('ABSOLUTE', v), .30), m.math('GREATER_THAN', m.mul(sy[0], PW), 31.5))); P = m.add(m.mul(P, m.sub(1., on_)), m.mul(im_, on_))
        pr = m.img(f'press{art if art[:1] == "_" else ""}.png', uv); st = m.uv('st'); on = m.val('ink'); gone = m.val('gone'); wet = m.val('wet'); sp = m.val('sign', -1.); keep = m.sub(1., gone)
        ds = m.img('stamp.png', st); DS = m.mul(ds, m.mul(on, m.mul(keep, 1.2))); HS = m.mul(m.img('stampress.png', st), m.mul(on, keep)); pr = m.mul(pr, m.sub(1., m.mul(HS, .8))); lip = 0.; wi_ = 0.
        if rev:                                             # ink of I and M: paler (im), then wet and dark again, then it draws back into nothing
            ta = m.mul(m.img('back.png', st), 2.); fl = m.math('LESS_THAN', ta, 1.2); z = m.sub(m.val('rev', -9.), ta); wr = m.ramp(z, -.38, -.10); go = m.ramp(z, -.045, .045); q = m.math("DIVIDE", m.add(z, .075), .070); st_ = m.mul(m.sub(1., m.ramp(m.add(z, m.mul(m.sub(fib, .5), .16)), .0, .24)), m.mul(go, .14))        # the film draws back, a stain stays in the fibres a moment longer
            lip = m.mul(fl, m.mul(m.math('EXPONENT', m.mul(m.mul(q, q), -1.)), m.sub(1., go)))
            le = m.math('LESS_THAN', m.math('ABSOLUTE', m.sub(m.n('SeparateXYZ', (st,)).outputs[1], .5)), 7.2 / STS[1]); pal = m.add(m.mul(le, m.val('im', 1.)), m.sub(1., le)); am = m.mul(m.add(m.n('MapRange', {0: wr, 1: 0., 2: 1., 3: pal, 4: 1.12}).outputs[0], m.mul(lip, .35)), m.sub(1., go)); am = m.add(am, st_); DS = m.mul(DS, m.add(m.sub(1., fl), m.mul(fl, am))); wi_ = m.mul(m.mul(m.mul(fl, wr), m.sub(1., go)), m.ramp(DS, .10, .45)); HS = m.mul(HS, m.sub(1., m.mul(m.mul(fl, go), .86))); lip = m.mul(lip, m.ramp(ds, .2, .5))
        w_ = m.mul(m.ramp(DS, .30, .75), wet); w_ = m.math('MAXIMUM', w_, wi_) if rev else w_; h = m.add(m.sub(m.mul(fib, m.sub(.095, m.mul(w_, .091))), m.add(m.mul(pr, .0975), m.mul(HS, .20))), m.mul(w_, .005)); h = m.add(h, m.mul(lip, .022)) if rev else h
        ink = m.n('CombineColor', [m.math('EXPONENT', m.mul(DS, -v)) for v in REDINK]).outputs[0]
        base = m.mix(m.mul(P, .992), base, (.009, .009, .010)); base = m.mulc(base, ink)
        hw = m.add(m.mul(ds, .010), m.mul(lip, .022)) if rev else m.mul(ds, .010)
        if sign:                                            # the pen's ink costs three more pictures, only where it is needed
            sg = m.uv('sg'); tw = m.mul(m.img('sigt.png', sg), 3.); GD = m.mul(m.mul(m.ramp(m.img('sigd.png', sg), .08, .70), m.math('LESS_THAN', tw, sp)), keep); gw = m.mul(m.mul(wet, 2.5), m.mul(m.ramp(m.math('EXPONENT', m.mul(m.sub(sp, tw), -2.2)), 0., 1., .45, 1.), m.ramp(GD, .3, .8)))
            base = m.mix(m.math('MINIMUM', GD, .994), base, (.004, .0045, .008)); w_ = m.math('MAXIMUM', w_, gw); hs_ = m.mul(m.mul(m.img('sigh.png', sg), GD), .07); h = m.sub(m.add(h, m.mul(hs_, 1.5)), m.mul(fib, m.mul(m.ramp(GD, .3, .8), .080))); hw = m.add(hw, hs_) if rev else hs_
        if rev:                                             # the buyer's line: the same red runs along the groove up to `fill` (page mm) and dries nearly black
            sy = m.n('SeparateXYZ', (uv,)).outputs; gx, gy = m.mul(sy[0], PW), m.mul(m.sub(1., sy[1]), PH); wv = m.mul(m.sub(fib, .5), .10); dy = m.math('ABSOLUTE', m.sub(gy, LINE2)); gf = m.mul(m.mul(m.ramp(m.add(dy, wv), .16, .27, 1., 0.), m.ramp(gx, 31.9, 32.1)), m.ramp(m.sub(gx, m.sub(m.val('fill', 0.), m.mul(m.mul(dy, dy), 9.))), -.25, .05, 1., 0.)); dry = m.val('dry', 0.)
            base = m.mulc(base, m.mix(gf, (1., 1., 1.), m.mix(dry, tuple(math.exp(-1.08 * v) for v in REDINK), (.0232, .0095, .0108)))); gw = m.mul(gf, m.sub(1., m.mul(dry, .72))); w_ = m.math('MAXIMUM', w_, gw); h = m.add(h, m.mul(gf, .062)); hw = m.add(hw, m.mul(gf, m.add(.062, m.mul(m.ramp(dy, 0., .23, 1., 0.), .030))))      # wet ink stands level in the groove, a little proud in the middle
        rough = m.mix(m.math('MULTIPLY', w_, 1.35, clamp=True), m.mix(P, (.86,) * 3, (.70,) * 3), (.055,) * 3); nb = m.bump(h); nw = m.bump(m.add(m.mul(fib, .005), m.sub(hw, m.add(m.mul(pr, .013), m.mul(HS, .20)))))          # a liquid is smooth: its own relief
        # the shine of the wet ink: a strip lamp reckoned in the shader (where does the mirrored ray cross the height of the strip), a real lamp that small boils at few samples
        g = m.n('NewGeometry').outputs; rv = m.n('VectorMath', {0: m.n('VectorMath', {0: g['Incoming'], 1: (-1, -1, -1)}, operation='MULTIPLY').outputs[0], 1: nw}, operation='REFLECT').outputs[0]; r3, p3 = m.n('SeparateXYZ', (rv,)).outputs, m.n('SeparateXYZ', (g['Position'],)).outputs; up = m.math('DIVIDE', .55, m.math('MAXIMUM', r3[2], .05))
        q = [m.math('POWER', m.math('DIVIDE', m.sub(m.add(p3[a], m.mul(r3[a], up)), m.val('sh' + 'xy'[a])), m.val('sw' + 'xy'[a], .1)), 2.) for a in (0, 1)]; sheen = m.mul(m.mul(m.math('EXPONENT', m.mul(m.add(*q), -1.)), m.val('she')), m.math('POWER', w_, 1.5))
        mt_ = m.bsdf(Base_Color=base, Roughness=rough, Specular_IOR_Level=m.add(m.sub(.26, m.math('MAXIMUM', m.mul(P, .20), m.mul(m.ramp(DS, .2, .7), .19))), m.mul(w_, .10)), Normal=nb, Emission_Color=(1., .95, .90), Emission_Strength=sheen); mt_.cycles.emission_sampling = 'NONE'; return mt_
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
    m = N('walnut'); co = m.n('TexCoord').outputs['Object']; tx = m.img('walnut.png', m.scale(co, 1 / .6, .02, (.31, .22, 0)), 'REPEAT'); sp = m.n('SeparateColor', (tx,)).outputs; fg, po = sp[2], m.ramp(sp[1], .05, .75); peel = m.noise(co, 160., 2.)          # near black in the shade, brown only where the lamp stands on it: open pores and figure under a deep polish
    B['table'] = m.bsdf(IOR=1.5, Base_Color=m.mix(po, m.mix(m.ramp(fg, .05, .95), (.0030, .0016, .0010), (.052, .0215, .0098)), (.0012, .0007, .0005)), Roughness=.5, Specular_IOR_Level=.10, Coat_Weight=1., Coat_Roughness=m.add(.045, m.mul(m.ramp(sp[0], .3, .85), .075)), Normal=m.bump(m.mul(po, -.018)), Coat_Normal=m.bump(m.sub(m.mul(peel, .008), m.mul(po, .0030))))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, .6, 0)); tb = B['tb'] = bpy.context.object; tb.scale = (4, 3.2, 1); bpy.ops.object.transform_apply(location=True, scale=True); tb.data.materials.append(B['table'])
    # ---- stamp: lathe and blocks. bottom of the die at 0
    def lathe(name, pr, mat, seg=96, sub=0):
        pr = np.array(pr, float); n = len(pr); a = np.linspace(0, 2 * math.pi, seg, endpoint=False); V = np.stack([np.outer(np.cos(a), pr[:, 0]), np.outer(np.sin(a), pr[:, 0]), np.tile(pr[:, 1], (seg, 1))], -1).reshape(-1, 3); F = [(i * n + j, ((i + 1) % seg) * n + j, ((i + 1) % seg) * n + j + 1, i * n + j + 1) for i in range(seg) for j in range(n - 1)]
        me = D.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.shade_smooth(); me.materials.append(mat); return link(D.objects.new(name, me))
    def spline(p, n=14):
        p = np.array(p, float); P = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * P[i] + (P[i + 1] - P[i - 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t ** 2 + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * t ** 3) for i in range(1, len(P) - 2)]; return np.vstack(o + [p[-1:]])
    def block(name, sx, sy, z0, z1, mat, bev, seg=5):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, (z0 + z1) / 2)); o = bpy.context.object; o.name = name; o.scale = (sx, sy, z1 - z0); bpy.ops.object.transform_apply(location=False, scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.harden_normals = False; o.data.shade_smooth(); w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = False; o.data.materials.append(mat); return o
    m = N('blotter'); co = m.n('TexCoord').outputs['Object']; nz = m.noise(co, 900., 4.); q = block('blotter', .56, .42, -.0032, -.0001, m.bsdf(Base_Color=m.mix(nz, (.0042, .0100, .0074), (.0062, .0146, .0110)), Roughness=.88, Specular_IOR_Level=.22, Normal=m.bump(m.mul(nz, .030))), .0012, 3); q.location[1] += .01; B['blot'] = q          # heavy blotting paper, bottle green, only where it is asked for
    m = N('steel'); co = m.n('TexCoord').outputs['Object']; br = m.noise(m.n('Mapping', {'Vector': co, 'Scale': (40, 2600, 2600)}).outputs[0], 1., 3.); wr = m.noise(co, 55., 5.); steel = m.bsdf(Base_Color=m.mix(wr, (.20, .20, .21), (.34, .34, .35)), Metallic=1., Roughness=m.add(.24, m.mul(m.ramp(wr, .35, .75), .16)), Normal=m.bump(m.mul(br, .0035)))
    def black(name, sc_):                                   # steel, brushed, then blackened in oil: neutral, a little lighter where a hand has been
        m = N(name); co = m.n('TexCoord').outputs['Object']; br = m.noise(m.n('Mapping', {'Vector': co, 'Scale': sc_}).outputs[0], 1., 4., .6); cl = m.noise(co, 42., 5., .6); return m.bsdf(Base_Color=m.mix(m.ramp(cl, .35, .72), (.036, .036, .040), (.058, .058, .063)), Metallic=1., Roughness=m.add(.25, m.add(m.mul(m.ramp(cl, .3, .75), .09), m.mul(br, .05))), Specular_IOR_Level=.5, Normal=m.bump(m.mul(br, .0030)))
    wood, woodx = black('blackz', (60, 60, 2600)), black('blackx', (30, 2600, 2600))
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
    turn_ = art == 'turn'
    if turn_: q = LF + '/tmp/club/'; a = (np.load(q + 'city.npy').astype(np.float32) * .55 + np.load(q + 'windows.npy').astype(np.float32) * 1.15)[:, 880:, ::-1]; np.save(T + '/night.npy', a)          # the city of the room behind him (club_room.py)
    a = np.load(T + ('/night.npy' if turn_ else '/back.npy'))[::-1]; h, w = a.shape[:2]; i = D.images.new('back', w, h, float_buffer=True); i.colorspace_settings.name = 'Linear Rec.709'; q = np.ones((h, w, 4), np.float32); q[..., :3] = a; i.pixels.foreach_set(q.ravel()); i.update()
    m = N('back'); t = m.n('TexImage', {'Vector': m.uv('UVMap')}, image=i, extension='EXTEND'); e = m.n('Emission', (t.outputs[0], m.val('gain', 1.))); m.t.links.new(e.outputs[0], m.out.inputs[0]); m.m.cycles.emission_sampling = 'NONE'; B['back'] = m.m
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2.4, .80), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (1.60, 1.60 * h / w, 1); o.data.materials.append(m.m); o.visible_diffuse = False; B['backo'] = o
    if turn_:                                               # over there: glass, the city, a plain black chair with a low back, nobody in it
        k = 1.35 * 30 / 2787; o.location = (-9.3 + w * k / 2, 30, .40 + 30 * math.tan(math.radians(6.6))); o.scale = (w * k, h * k, 1); o.location[2] = .40 + 30 * math.tan(math.radians(6.6)) + 460 * k - h * k / 2; o.visible_glossy = False; q = o.copy(); link(q); q.visible_camera = False; q.visible_glossy = True; q.location[2] += 30 * .27          # the polish of the desk looks higher up than the lens does: it gets a sky of its own with the same lights
        m = N('wall'); dw = m.bsdf(Base_Color=(.004, .0024, .0015), Roughness=.45, Specular_IOR_Level=.3); q = block('wall', 3., .08, -.8, 2.4, dw, .004, 2); q.location[0] -= 2.36; q.location[1] = 2.9; q = block('post', .035, .06, -.8, 2.4, dw, .003, 2); q.location[0] = .50; q.location[1] = 3.1
        m = N('leather'); co = m.n('TexCoord').outputs['Object']; v = m.n('TexVoronoi', {'Vector': co, 'Scale': 520.}, feature='DISTANCE_TO_EDGE').outputs[0]; fo = m.noise(co, 9., 3.); le = m.bsdf(Base_Color=(.0085, .0080, .0080), Roughness=m.add(.36, m.mul(fo, .14)), Specular_IOR_Level=.5, Normal=m.bump(m.add(m.mul(m.ramp(v, 0., .25), .05), m.mul(fo, 1.6))))
        nt, ns = 96, 28; V, F = [], []; th = np.radians(np.linspace(-104, 104, nt))
        for i_, a_ in enumerate(th):
            e_ = smooth(1.02, .55, abs(a_)); zt = -.115 + .215 * e_ + .012 * math.cos(3 * a_) * e_; ro, tk = .315 + .018 * e_, .066 - .010 * (1 - e_); lean = .055 * e_; end = min(1., (min(i_, nt - 1 - i_) + .6) / 4.) ** .5
            for j in range(ns):
                b_ = 2 * math.pi * j / ns; cx, cz = math.copysign(abs(math.cos(b_)) ** .62, math.cos(b_)), math.copysign(abs(math.sin(b_)) ** (.62 if math.sin(b_) < 0 else .85), math.sin(b_)); hh = (zt + .46) / 2; z_ = -.46 + hh + cz * (hh if cz < 0 else hh); z_ = -.46 + hh + (cz * .5 * tk + (hh - .5 * tk) * np.sign(cz) if abs(cz) > 1e-6 else 0); r_ = ro + cx * tk / 2 * end + lean * (z_ + .46) / .5; V.append((r_ * math.sin(a_), r_ * math.cos(a_), z_))
        for i_ in range(nt - 1):
            for j in range(ns): F.append((i_ * ns + j, (i_ + 1) * ns + j, (i_ + 1) * ns + (j + 1) % ns, i_ * ns + (j + 1) % ns))
        F += [tuple(range(ns)), tuple(reversed(range((nt - 1) * ns, nt * ns)))]; me = D.meshes.new('chair'); me.from_pydata([tuple(map(float, q)) for q in V], [], F); me.shade_smooth(); me.materials.append(le); ch = link(D.objects.new('chair', me)); ch.location = (.03, 1.12, 0); ch.rotation_euler[2] = math.radians(-13); q = ch.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1; q = block('cushion', .50, .50, -.44, -.29, le, .035, 6); q.location[:2] = (.02, 1.10); q.rotation_euler[2] = math.radians(-13); B['chair'] = [ch, q]
    c = link(D.objects.new('cam', D.cameras.new('cam'))); sc.camera = c; c.data.sensor_fit = 'HORIZONTAL'; c.data.sensor_width = 24; c.data.clip_start = .005; c.data.clip_end = 50; c.data.dof.use_dof = True; c.data.dof.aperture_blades = 9; c.data.dof.aperture_rotation = .3; c.rotation_mode = 'QUATERNION'; B['cam'] = c; B['L'] = {}
    for n in ('key', 'pool', 'm1', 'm2', 'm3', 'fill'): l = D.lights.new(n, 'AREA'); l.shape = 'RECTANGLE'; o = link(D.objects.new(n, l)); o.visible_camera = False; B['L'][n] = o
    me = D.meshes.new('gobo'); me.from_pydata(flag(1., 1., 0.).tolist(), [], [(i, (i + 1) % 64, 64 + (i + 1) % 64, 64 + i) for i in range(64)]); g = link(D.objects.new('gobo', me)); m = N('gobo'); me.materials.append(m.bsdf(Base_Color=(0, 0, 0), Roughness=1.)); B['gobo'] = g
    g.visible_camera = g.visible_glossy = g.visible_diffuse = False; col = D.collections.new('cast'); [col.objects.link(o) for o in D.objects if o.type == 'MESH' and o.name != 'gobo']
    for n in ('key', 'm1', 'm2', 'm3', 'fill'): B['L'][n].light_linking.blocker_collection = col            # only the slab light sees the flag
    rc = D.collections.new('metal'); [rc.objects.link(o) for o in parts + pp + B.get('chair', [])]; [setattr(B['L'][n].light_linking, 'receiver_collection', rc) for n in ('key', 'm1', 'm2', 'm3')]     # these model stamp and pen, flagged off the paper
    B['L']['fill'].visible_glossy = False; w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.0036, .0036, .0036, 1); return B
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
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = o.get('amb', 1.); B['backo'].location[2] = o.get('bz', .80) if o.get('bz', .80) is not None else B['backo'].location[2]; B['tb'].location[1] = .6 + o['edge'] - 2.2 if 'edge' in o else 0.; B['tb'].location[2] = -.0033 if o.get('blot') else 0.; B['blot'].hide_render = not o.get('blot'); show = o['stamp'] is not None
    for q in B['stamp_parts']: q.hide_render = not show
    if show:
        for t, s in ss: g = s['stamp'] or o['stamp']; b = at(*STC, TOP + g['h'] - g['dent']) + (g['dx'], g['dy'], 0); a = math.radians(-g['tilt']); key(B['stamp'], t, location=b + np.array([0, .019 * (1 - math.cos(a)), .019 * math.sin(-a) * (g['tilt'] > 0)]), rotation_euler=(a, 0, math.radians(STR)))
    show = o['pen'] is not None
    for q in B['pen_parts']: q.hide_render = not show
    if show:
        for t, s in ss:
            g = s['pen'] or o['pen']; le, tu = math.radians(g['lean']), math.radians(g['turn']); ax = Vector((math.cos(tu) * math.sin(le), math.sin(tu) * math.sin(le), math.cos(le))); up = Vector((0, 0, 1)); yv = (up - ax * up.dot(ax)).normalized(); xv = yv.cross(ax); M = Matrix((xv, yv, ax)).transposed(); key(B['pen'], t, location=g['p'], rotation_euler=M.to_euler())
    n = B['sheets'][-1][0].materials[0].node_tree.nodes; n['ink'].outputs[0].default_value = o['ink']; n['wet'].outputs[0].default_value = o['wet']; n['sign'].outputs[0].default_value = o['sign']; n['gone'].outputs[0].default_value = o.get('gone', 0.); [setattr(n[k].outputs[0], 'default_value', o[k]) for k in ('rev', 'im', 'fill', 'dry', 'micro') if k in n and k in o]; B['back'].node_tree.nodes['gain'].outputs[0].default_value = o['back']
    for k, l in B['L'].items():
        g = o['lights'].get(k); l.hide_render = g is None
        if g: l.location = g['loc']; l.rotation_mode = 'QUATERNION'; l.rotation_quaternion = lookat(g['loc'], g.get('point', g['aim'])); l.data.size, l.data.size_y = g['size']; l.data.shape = g.get('shape', 'RECTANGLE'); l.data.energy = g['e']; l.data.color = g['col']; l.data.spread = math.radians(g['spread'])
        l.visible_glossy = bool(g and g.get('gloss', True) and k != 'fill')
        if g and k == 'pool' and 'gobo' in g:
            w, h, tu = g['gobo']; p, a = np.array(g['loc']), np.array(g['aim']); q = .45; o_ = B['gobo']; o_.location = p + (a - p) * q; o_.rotation_euler = (0, 0, math.radians(tu)); w, h = w * q / 2, h * q / 2
            o_.data.vertices.foreach_set('co', flag(w, h, g.get('round', 0.)).ravel()); o_.data.update()
        if k == 'pool': B['gobo'].hide_render = not (g and 'gobo' in g)
    sc.frame_set(f)
def render(shot, fr, scale=1., spp=8):
    global PATH; import bpy, time, resource; PATH = sigpath(); B = build(shot in ('finale', 'last'), shot in ('finale', 'last', 'held'), dict(schedule='_schedule', verso='_verso', line='line', turn='turn').get(shot, '')); sc = B['sc']; sc.render.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(spp); y.use_adaptive_sampling = True; y.adaptive_threshold = .02; y.adaptive_min_samples = 4096; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.denoising_prefilter = os.environ.get('PRE', 'FAST')
    y.max_bounces = 4; y.diffuse_bounces = 2; y.glossy_bounces = 3; y.transmission_bounces = 0; y.transparent_max_bounces = 2; y.sample_clamp_indirect = 3; y.sample_clamp_direct = 30; y.caustics_reflective = y.caustics_refractive = False; y.use_light_tree = True; y.blur_glossy = .5
    R = sc.render; R.threads_mode = 'FIXED'; R.threads = int(os.environ.get('THR', 4)); R.resolution_x, R.resolution_y = 1080, 1920; R.resolution_percentage = int(round(100 * float(scale))); R.use_persistent_data = True; R.use_motion_blur = True; R.motion_blur_shutter = .5; R.motion_blur_position = 'CENTER'
    if os.environ.get('CROP'): R.use_border = R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = (float(v) for v in os.environ['CROP'].split(','))
    R.image_settings.file_format = 'OPEN_EXR'; R.image_settings.color_depth = '16'; R.image_settings.color_mode = 'RGB'; sc.view_settings.view_transform = 'Raw'; os.makedirs(f'{RAW}/{shot}', exist_ok=True)
    for f in frames(fr):
        out = f'{RAW}/{shot}/{f:05d}.exr'
        t = time.time(); c0 = sum(resource.getrusage(0)[:2]); setframe(B, shot, f); y.seed = f + int(os.environ.get('SEED', 0)); y.samples = int(spp) * (4 if shot == 'last' or (shot, f) in (('finale', 900), ('finale', 805), ('stamp', 26), ('held', 476), ('schedule', 755), ('verso', 638)) else 1)      # 900 stands for forty frames
        R.resolution_percentage = int(round(100 * (1 if float(scale) > 1.5 and f in FAST.get(shot, ()) else float(scale)))); R.filepath = out + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(out + '.tmp.exr', out); print(f'FRAME {shot} {f} {time.time() - t:.1f}s cpu {sum(resource.getrusage(0)[:2]) - c0:.0f}s', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'tex': tex(*sys.argv[2:])
    elif sys.argv[1] == 'grade': grade(*sys.argv[2:])
    elif sys.argv[1] == 'render': render(*sys.argv[2:])
    elif sys.argv[1] == 'run': run(*sys.argv[2:])
    elif sys.argv[1] == 'held': held(*sys.argv[2:])
    elif sys.argv[1] == 'buyer': buyer(sys.argv[2])
