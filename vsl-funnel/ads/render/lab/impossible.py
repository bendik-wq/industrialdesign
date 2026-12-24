"""impossible: an impossible triangle that is a real thing. Straight beams, true joints, no morph and no swap. From one place it is the triangle that cannot exist, from the other place the same beams are an open door.
    python3 lab/impossible.py OUT.jpg          eleven views on black, and how exactly the lie fits (in pixels)
IN A SHOT
    D = impossible.Door(n=7, th=35, wd=6.6)            n = length of a beam in beam widths, th = degrees between the two places, wd = width of the door in beam widths
    D.draw(c, yaw, x, z, u, lock=False, roll=0, w=15)  yaw 0 = the first place, th = the second. x, z = the middle of its box in room units, u = one beam width in units. No perspective: the two pictures are only exact without it
        lock=True: it follows whoever looks. The feet are led together again for this very yaw, so it stays impossible while the camera swings (good for 20 degrees to both sides). At yaw 0 locked and unlocked are the same picture: that is where you let go
    D.quad('sign' | 'left' | 'right', a, b, yaw, x, z, u, ...)      four corners for c.words(). 'sign' = the lintel, seen from both places. 'left', 'right' = the sides that only the first place sees: what is written there is gone at the door
    D.hole(yaw, x, z, u)                               the opening as canvas pixels, to show something behind it (r_impossible.py: his real daylight)
    D.place(x, z, u)((X, h))                           a point on the front of the finished door -> canvas pixels
HOW  a picture fixes two of the three numbers of every point; the third, the depth, is free. The beams of the triangle are given exactly the depth that puts them upright in the second picture. The two posts lean, one away from us, one towards us, so that from the first
place their feet fall on the same spot; the near one hides the far one, nothing has to be cut away. A fourth beam, the sill, points straight at the first place: it hides behind the foot, nobody there can know about it. It is what the door stands on.
The lie is only this: where the near foot covers the far one both show the same paper, and the line between them is not drawn while you stand on the spot. One degree further the pen draws it. That is the crack through which the door opens."""
import math, os, sys
import cv2, numpy as np
sys.path[:0] = [p for p in (os.path.dirname(os.path.abspath(__file__)) + '/../longform',) if p not in sys.path]
import motion as M
from motion import WH, GRN, RED, ease, cl, mix
S = math.sqrt(3) / 2
TONE = dict(a=(40, 33, 28), b=(17, 13, 11), c=(62, 53, 46), g=(34, 58, 20))    # the directions a face can look in (BGR paper), g = the sill, s = the underside of the lintel if it should differ from b (light from the opening)
def inside(a, b, poly, eps):
    """the stretch (u0, u1) of the straight line a-b that lies inside a convex outline, or None"""
    P = np.asarray(poly, float); c = P.mean(0); u0, u1 = 0., 1.
    for p, q in zip(P, np.roll(P, -1, 0)):
        e = q - p; L = math.hypot(*e)
        if L < 1e-9: continue
        n = np.array((-e[1], e[0])) / L; n = n if n @ (c - p) > 0 else -n; f0, f1 = (a - p) @ n - eps, (b - p) @ n - eps
        if f0 < 0 and f1 < 0: return None
        if f0 < 0: u0 = max(u0, f0 / (f0 - f1))
        elif f1 < 0: u1 = min(u1, f0 / (f0 - f1))
        if u1 - u0 < 1e-9: return None
    return u0, u1
def seen(a, b, polys, eps):
    """what is left of the line a-b behind these outlines"""
    o = [(0., 1.)]
    for q in polys:
        r = inside(a, b, q, eps)
        if r: o = [z for u, v in o for z in ((u, min(v, r[0])), (max(u, r[1]), v)) if z[1] - z[0] > 1e-3]
    return o
def meet(a, b, p, q):
    """where on a-b (0 = a, 1 = b) it crosses the line through p and q"""
    d, e = b - a, q - p; k = d[0] * e[1] - d[1] * e[0]; return 0. if abs(k) < 1e-9 else float(np.clip(((p - a)[0] * e[1] - (p - a)[1] * e[0]) / k, 0, 1))
hull = lambda P: cv2.convexHull(np.float32(P))[:, 0]
class Door:
    """n = length of a beam in beam widths, th = degrees between the two places, wd = width of the door in beam widths"""
    def __init__(s, n=6., th=40., wd=5.6, lean=.65): s.n, s.th, s.wd, s.lean = float(n), math.radians(th), float(wd), lean; s.W = 1 / math.cos(s.th); s.D = 1 / math.sin(s.th); s.a2 = s.wd / (s.n + 2); s.H = s.n * S; s._c = {}
    # everything lives in the second place's own axes: X right, Y away, z up. from yaw f a point stands at  X cos(th - f) + Y sin(th - f)
    def px(s, P, f): P = np.asarray(P, float); a = s.th - f; return np.stack([P[..., 0] * math.cos(a) + P[..., 1] * math.sin(a), P[..., 2]], -1)
    def at(s, X, x, z, f=0.): a = s.th - f; return np.array((X, (x - X * math.cos(a)) / math.sin(a), z))
    def solid(s, f=0.):
        """corner points of the four beams. The feet fall together as seen from yaw f"""
        k_ = round(f, 6)
        if k_ in s._c: return s._c[k_]
        n, W, D, H = s.n, s.W, s.D, s.H; a = s.th - f; co, si = math.cos(a), math.sin(a); X0, X1 = -s.wd / 2, s.wd / 2; a2 = s.a2; lin = lambda x, z, x1, X_: s.at(X_ + (x - x1) * a2, x, z)      # a point of the lintel by where it stands from the first place
        t = lambda x: lin(x, H + S, .5 * n + .5, X1 - .5 * a2); m = lambda x: lin(x, H, .5 * n + 1, X1); b = lambda x: lin(x, H - S, .5 * n + .5, X1 - .5 * a2 - s.lean); at_x = lambda g, x: (lambda p, q: p + (q - p) * ((x - s.px(p, f)[0]) / (s.px(q, f)[0] - s.px(p, f)[0])))(g(0.), g(1.))      # the point of that edge that stands at x from yaw f
        ml, mr = s.at(X0 + W, -.5 * n, H), s.at(X1, .5 * n, H); xl, xr = float(s.px(ml, f)[0]), float(s.px(mr, f)[0]); x0 = (xl + xr) / 2; k = (xr - xl) / 2 / H; sp = W * co / (2 * k)
        ML = lambda z: np.array((X0 + W, (x0 - k * z - (X0 + W) * co) / si, z)); MR = lambda z: np.array((X1, (x0 + k * z - X1 * co) / si, z)); w, d = np.array((-W, 0, 0)), np.array((0, D, 0))
        L = dict(m0=ML(0), m1=ML(H + S), o0=ML(-sp) + w, o1=ML(H) + w, i0=ML(0) + d, i1=ML(H + S) + d); R = dict(m0=MR(-sp), m1=MR(H), l0=MR(0) + w, l1=MR(H) + w, r0=MR(-sp) + d, r1=MR(H) + d)
        T = dict(m0=m(-.5 * n - 1), m1=m(.5 * n + 1), t0=t(-.5 * n - .5), t1=t(.5 * n + .5), b0=b(-.5 * n - .5), b1=b(.5 * n + .5))
        if abs(f) > 1e-6: r = s.px(np.stack([R['r0'], R['r1']]), f); T['b1'] = at_x(b, r[0, 0] + (r[1, 0] - r[0, 0]) * ((H - S - r[0, 1]) / (r[1, 1] - r[0, 1]))); T['t0'] = at_x(t, s.px(L['m1'], f)[0]); T['m0'] = at_x(m, s.px(L['o1'], f)[0])      # locked: the ends of the lintel follow too
        q = lambda X, z: np.array((X, (x0 + k * z + .06 - X * co) / si, z)); G = dict(a=q(X0, -sp), b=q(X0 + W, 0), c=q(X1 - W, 0), d=q(X1, -sp)); o = dict(L=L, R=R, T=T, G=G, x0=x0, sp=sp, k=k, t=t, m=m, b=b)
        if len(s._c) > 400: s._c.clear()
        s._c[k_] = o; return o
    def place(s, x, z, u, roll=0., yaw=0.):
        """picture (beam widths) -> canvas px. x, z = the middle of the triangle's box in room units (no perspective), u = one beam width in units, roll in radians about the middle of the lintel"""
        k = u * M.Z; cx, cz = M.W / 2 + x * M.Z, M.H / 2 - z * M.Z; zc = s.H / 2; co, si = math.cos(roll), math.sin(roll); py = cz - (s.H - zc) * k
        def f(q):
            q = np.asarray(q, float); X, Y = cx + q[..., 0] * k, cz - (q[..., 1] - zc) * k
            return np.stack([X, Y], -1) if roll == 0 else np.stack([cx + (X - cx) * co - (Y - py) * si, py + (X - cx) * si + (Y - py) * co], -1)
        return f
    def draw(s, c, yaw, x, z, u, lock=False, col=WH, w=15., p=1., tone=TONE, sill=GRN, roll=0., seed=40, tidy=None):
        """yaw in degrees: 0 = the first place, th = the second. lock: it follows whoever looks, whatever the yaw: still impossible. tidy 0..1 = the lintel closes over the left post (it does by itself on the last 12 degrees)"""
        f = math.radians(yaw); B = s.solid(f if lock else 0.); off = 0. if lock else abs(yaw); to = s.place(x, z, u, roll); V = {n: {j: to(s.px(P, f)) for j, P in b.items()} for n, b in B.items() if n in 'LRTG'}; L, R, T, G = V['L'], V['R'], V['T'], V['G']; crack = ease(off / 3.5); td = ease((off - math.degrees(s.th) + 17) / 14) if tidy is None else tidy; e_ = 1.2 * min(1., u); k = u * M.Z
        half = lambda a, b: a + (b - a) * .5; tn = lambda a: tone[a] if a in tone else tone['b']; e_ = 1.2 * min(1., u)
        c.fill([R['l0'], R['m0'], R['m1'], R['l1']], tn('c')); c.fill([R['m0'], R['r0'], R['r1'], R['m1']], tn('b'))
        bl = T['b1'] + (T['b0'] - T['b1']) * meet(T['b1'], T['b0'], L['o0'], L['o1']); c.fill([T['t0'], T['t1'], T['m1'], T['m0']], tn('a')); c.fill([T['m0'], T['m1'], T['b1'], bl], tn('s'))
        c.fill([L['m0'], L['i0'], L['i1'], L['m1']], tn('a')); c.fill([L['o0'], L['m0'], L['m1'], L['o1']], tn('c'))
        # square in front of the door the lintel lies on both posts, as a lintel should: its end slides over the left one
        mb0 = lambda p, q: p + (q - p) * meet(p, q, L['i0'], L['i1']); q0, q1 = mb0(T['m0'], T['m1']), mb0(T['b0'], T['b1']); lb = T['m0']; li = lb + (T['b1'] - T['m1']) * (-1, 1)
        if td > 0: E0, E1, E2 = (p + (q - p) * td for p, q in ((L['i1'], T['t0']), (q0, lb), (q1, li))); c.fill([E0, T['t1'], T['m1'], E1], tn('a')); c.fill([E1, T['m1'], T['b1'], E2], tn('s'))
        if crack > 0: c.fill([G['a'], G['b'], G['c'], G['d']], mix(tn('a'), tn('g'), ease((off / math.degrees(s.th) - .45) / .5)))      # it turns green when it is seen for what it is
        c.fill([R['l0'], R['m0'], half(R['m0'], R['m1']), half(R['l0'], R['l1'])], tn('c')); c.fill([R['m0'], R['r0'], half(R['r0'], R['r1']), half(R['m0'], R['m1'])], tn('b'))
        hL = hull([L[j] for j in ('o0', 'o1', 'm1', 'i1', 'i0', 'm0')]); hR = hull([R[j] for j in ('l0', 'l1', 'r1', 'r0', 'm0')]); hT = hull([T[j] for j in ('t0', 't1', 'm1', 'b1', 'b0', 'm0')]); hG = hull([G[j] for j in 'abcd'])
        def line(a, b, polys, j, q0=0., q1=1., wd=1., cc=None):
            n_ = np.hypot(*(b - a))
            if n_ < 2 or wd <= .02: return
            for u0, u1 in seen(a, b, polys, e_):
                u0, u1 = max(u0, q0), min(u1, q1); e = w * .32 / n_
                if u1 - u0 > 1e-3: c.pen(np.array([a - (b - a) * e, b + (b - a) * e]), cc or col, w * wd, min(p, (u1 + e * (2 if u1 > .999 else 1)) / (1 + 2 * e)), seed + j, (u0 + (0 if u0 < .001 else e)) / (1 + 2 * e), wob=.55)
        # the lintel: behind the left post, in front of the right one
        line(T['t0'], T['t1'], [], 0); line(T['t1'], T['m1'], [], 3); not lock and line(T['t0'], T['m0'], [], 4, wd=crack); mb = 1 - meet(T['b1'], q1, R['m0'], R['m1']); line(T['m1'], T['b1'], [], 5, 0, crack, 1 if crack > .02 else 0)
        if td > 0: line(T['m1'], E1, [], 1); line(T['b1'], E2, [], 2); line(E0, E1, [], 19) if td < 1 else 0; line(E1, E2, [], 20)
        else: line(T['m1'], T['m0'], [hL], 1); line(T['b1'], q1, [hL], 2, 1 - (mb + (1 - mb) * crack))
        # the right post, behind the lintel
        ub = meet(R['l0'], R['l1'], L['m0'], L['m1']) if crack < 1 else 0.; line(R['l0'], R['l1'], [hT], 6, max(0., ub * (1 - crack))); line(R['m0'], R['m1'], [hT], 7); line(R['r0'], R['r1'], [hT] if not lock else [], 8); line(R['m0'], R['r0'], [], 9); line(R['l0'], R['m0'], [], 10, 0, 1, crack)
        # the left post, behind the right one
        cutT = [hull([E0, T['t1'], T['m1'], T['b1'], E2, E1])] if td > 0 else []; line(L['o1'], L['o0'], [hR] if crack > .5 else [], 11); line(L['m0'], L['m1'], [hR] + cutT, 12); ui = meet(L['i0'], L['i1'], T['m0'], T['m1']); line(L['i0'], L['i1'], [hR] + cutT, 13, 0, ui + (1 - ui) * crack); line(L['o1'], L['m1'], cutT, 14)
        if crack > 0:
            line(L['i0'], L['m0'], [hR, hG], 15)
            if sill: sill = mix(WH, sill, ease((off / math.degrees(s.th) - .45) / .5)); line(G['b'], G['c'], [hR], 16, cc=sill); line(G['a'], G['d'], [hR], 17, cc=sill); line(G['a'], G['b'], [hR], 18, cc=sill)
        return V
    def hole(s, yaw, x, z, u, roll=0., wide=0.):
        """the opening behind the beams, canvas px. wide=1: up to the outer edges of the posts"""
        f = math.radians(yaw); B = s.solid(0.); L, R = B['L'], B['R']; mid = lambda a, b: a + (b - a) * (.5 + .4 * wide); return s.place(x, z, u, roll)(s.px(np.stack([mid(L['m1'], L['o1']), mid(R['l1'], R['m1']), mid(R['l0'], R['m0']), mid(L['m0'], L['o0'])]), f))
    def quad(s, name, a, b, yaw, x, z, u, lock=False, roll=0., lo=.16, hi=.84):
        """four corners (tl tr br bl, canvas px) of a strip of writing. name: sign = the lintel's front (a, b = from .. to in beam widths as the first place sees it, 0 = middle); left, right = the sides that only the first place sees (a, b = heights along the post, 0 = foot, n = lintel)"""
        f = math.radians(yaw); B = s.solid(f if lock else 0.); to = s.place(x, z, u, roll)
        if name == 'sign': g = lambda q, h: B['m'](q) + np.array((0, 0, h * S)); m = np.stack([g(a, hi), g(b, hi), g(b, lo), g(a, lo)])
        else:
            Q = B['L'] if name == 'left' else B['R']; m0, m1 = Q['m0'], Q['m1']; e = np.array((0, s.D, 0)); P_ = lambda h: m0 + (m1 - m0) * ((h * S - m0[2]) / (m1[2] - m0[2]))
            m = np.stack([P_(b) + e * hi, P_(a) + e * hi, P_(a) + e * lo, P_(b) + e * lo]) if name == 'left' else np.stack([P_(a) + e * lo, P_(b) + e * lo, P_(b) + e * hi, P_(a) + e * hi])
        return to(s.px(m, f))
    def error(s, yaw=0., u_px=172.):
        """how far (px of a 2160 wide canvas, beam width u_px) the false joint is from a true one, seen from this yaw with lock"""
        f = math.radians(yaw); B = s.solid(f); q = {n: {j: s.px(P, f) * u_px for j, P in b.items()} for n, b in B.items() if n in 'LRT'}; off = lambda p, a, b: abs(float(((b - a)[0] * (p - a)[1] - (b - a)[1] * (p - a)[0]) / np.hypot(*(b - a)))); L, R, T = q['L'], q['R'], q['T']
        at_h = lambda a, b, h: a + (b - a) * ((h - a[1]) / (b - a)[1]); wide = lambda P, a, b: abs(float(P[0] - at_h(a, b, P[1])[0]))
        return max(off(R['l0'], L['o0'], L['o1']), off(R['m0'], L['o0'], L['o1']), off(T['t0'], L['m1'], T['t1']), off(T['b1'], R['r0'], R['r1']), abs(wide(R['l1'], R['m0'], R['m1']) - wide(L['o1'], L['m0'], L['m1'])))
if __name__ == '__main__':
    D = Door(7, 35, 6.6); K = .25; t = math.degrees(D.th)
    def pic(y, lock):
        im = np.zeros((int(M.H * K), int(M.W * K), 3), np.uint8); im[:] = (16, 13, 11); c = M.Canvas(im, 0., K, 0); D.draw(c, y, 0, 2.6, .86, lock=lock); a = (y, 0, 2.6, .86, lock); c.words('IT STANDS', D.quad('sign', -1.9, 3.6, *a), 1, WH); y < t - 3 and c.words('IT CANNOT', D.quad('left', 1.9, 6.4, *a), 1, RED); cv2.putText(im, f"{y:.0f}{' locked' if lock else ''}", (10, 120), 0, .8, (0, 220, 255), 2, cv2.LINE_AA); return im[90:620]
    r1 = [pic(y, True) for y in (-20, -10, 0, 10, 20)]; r2 = [pic(y, False) for y in (2, 9, 18, 27, t)]; cv2.imwrite(sys.argv[1], np.vstack([np.hstack(r1), np.hstack(r2)]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print('the lie fits to', ', '.join(f'{D.error(y):.4f} px at {y}' for y in (-20, -10, 0, 10, 20)))
