"""BOARDROOM: our own wide, squared, extra-heavy capitals, drawn from rules (stem, bar, corner), two weights and a slanted cut.
Nothing is traced: every letter is a list of corners (x, y, radius); y runs down from the cap line (0) to the baseline (1). `python3 neon_font.py` writes the three TTFs into ../../remotion/public/fonts (SIL OFL, licence beside them)."""
import math, os, sys
OUT = os.path.dirname(os.path.abspath(__file__)) + '/../../remotion/public/fonts'
K = .60                                              # corner fullness: .55 = circle, more = squarer
E = .010                                             # the hard corners are eased a hair, so they do not shimmer
UPM, CAPU = 1000, 700
def lerp(a, b, t): return a + (b - a) * t
class M:
    """one weight. t = 0 bold, 1 black"""
    def __init__(s, t): s.t = t; s.V = lerp(.310, .365, t); s.B = lerp(.252, .314, t); s.R = lerp(.255, .275, t); s.r = lerp(.062, .058, t); s.g = lerp(.155, .105, t); s.D = lerp(.335, .395, t)
def P(*v): return [(p[0], p[1], p[2] if len(p) > 2 else E) for p in v]
def box(x0, y0, x1, y1, r=E): return P((x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r))
def rr(x0, y0, x1, y1, a, b, c, d): return P((x0, y0, a), (x1, y0, b), (x1, y1, c), (x0, y1, d))
def hole(p): return ('-', p)
def rot(p, W): return [(W - x, 1 - y, r) for x, y, r in p]
# every function returns (advance shape list, width, class left, class right)   classes: s straight, o round, d diagonal, t open
def bowl(m, W, extra=0): V, B, R, r = m.V, m.B, m.R, m.r; return [rr(0, 0, W, 1, R, R, R, R), hole(rr(V, B, W - V, 1 - B, r, r, r, r))]
def ess(m, W, y0=0., y1=1.):
    V, B, R, r, t = m.V, m.B, m.R, m.r, m.t; b = lerp(.215, .240, t); tm = lerp(.345, .310, t); tw = lerp(.330, .345, t); c = lerp(.375, .355, t); sl = lerp(.050, .055, t); q = lerp(.045, .040, t)
    h = [(0, 0, R), (W, 0, R * .92), (W, tm, E), (W - tw, tm, .022), (W - tw, b, q), (V * 1.04, b, q), (V * 1.04, c, q), (W, c + sl, R * .92)]
    return [P(*h, *[(x, y, r_) for x, y, r_ in rot(P(*h), W)])]
def bar3(m, W, mid=.97):
    V, g = m.V, m.g; b = (1 - 2 * g) / 3; e = b + .006; n = b - .012
    return P((0, 0), (W, 0), (W, e), (V, e, .03), (V, e + g, .03), (W * mid, e + g), (W * mid, e + g + n), (V, e + g + n, .03), (V, 1 - e, .03), (W, 1 - e), (W, 1), (0, 1))
def A(m, y=None):
    D = m.D; W = 1.18 + .06 * m.t; a = lerp(.40, .44, m.t); x = (W - a) / 2; bt, bb = lerp(.625, .605, m.t), lerp(.835, .845, m.t); sl = x                                    # x run over the full height
    f = lambda yy: sl * (1 - yy); hx = m.D * .98
    i0 = lambda yy: f(yy) + hx                                                                                                                                        # inner left edge
    yt = 1 - (W / 2 - hx) / sl if W / 2 - hx > 0 else 1.
    top = max(.26, yt + .012)
    return [P((x, 0, .02), (x + a, 0, .02), (W, 1), (W - hx, 1), (W - i0(bb), bb, .03), (i0(bb), bb, .03), (hx, 1), (0, 1)), hole(P((W / 2 - max(.004, W / 2 - i0(top)), top, .004), (W / 2 + max(.004, W / 2 - i0(top)), top, .004), (W - i0(bt), bt, .02), (i0(bt), bt, .02)))], W
def glyphs(t):
    m = M(t); V, B, R, r, g, D = m.V, m.B, m.R, m.r, m.g, m.D; G = {}; c0, c1 = .5 - B * .5 - .012, .5 + B * .5 - .012
    def add(ch, s, W, l='s', rt=None): G[ch] = (s, W, l, rt or l)
    a, w = A(m); add('A', a, w, 'd')
    W = .99 + .05 * t; e = (1 - 2 * g * .93) / 3
    add('B', [rr(0, 0, W * .975, .525, E, R * .86, .14, E), rr(0, .475, W, 1, E, .14, R * .90, E), hole(rr(V, e, W - V * 1.02, e + g * .93, .02, .05, .05, .02)), hole(rr(V, 1 - e - g * .93, W - V, 1 - e, .02, .05, .05, .02))], W, 's', 'o')
    W = 1.04 + .03 * t; tm = lerp(.385, .370, t)
    add('C', [P((0, 0, R), (W, 0, R), (W, tm), (W - V, tm), (W - V, B, r), (V, B, r), (V, 1 - B, r), (W - V, 1 - B, r), (W - V, 1 - tm), (W, 1 - tm), (W, 1, R), (0, 1, R))], W, 'o', 't')
    W = 1.03 + .03 * t; add('D', [rr(0, 0, W, 1, E, R, R, E), hole(rr(V, B, W - V, 1 - B, .025, r, r, .025))], W, 's', 'o')
    W = .885 + .055 * t; add('E', [bar3(m, W)], W, 's', 't')
    W = .865 + .055 * t; b = B * .98; g2 = lerp(.150, .105, t)
    add('F', [P((0, 0), (W, 0), (W, b), (V, b, .03), (V, b + g2, .03), (W * .955, b + g2), (W * .955, b * 1.95 + g2), (V, b * 1.95 + g2, .03), (V, 1), (0, 1))], W, 's', 'T')
    W = 1.045 + .035 * t; tm = lerp(.350, .335, t); by = lerp(.435, .430, t); bh = lerp(.205, .215, t); bx = lerp(.525, .53, t) * W
    add('G', [P((0, 0, R), (W, 0, R), (W, tm), (W - V, tm, .012), (W - V, B * .96, r), (V, B * .96, r), (V, 1 - B * .96, r), (W - V, 1 - B * .96, r), (W - V, by + bh, .015), (bx, by + bh), (bx, by), (W, by), (W, 1, R), (0, 1, R))], W, 'o', 'o')
    W = 1.00 + .03 * t; add('H', [P((0, 0), (V, 0), (V, c0, .03), (W - V, c0, .03), (W - V, 0), (W, 0), (W, 1), (W - V, 1), (W - V, c1, .03), (V, c1, .03), (V, 1), (0, 1))], W)
    add('I', [box(0, 0, V + .005, 1)], V + .005)
    W = .93 + .04 * t; add('J', [P((W - V, 0), (W, 0), (W, 1, R), (0, 1, R), (0, .60), (V * .98, .60), (V * .98, 1 - B, r), (W - V, 1 - B, r))], W, 'j', 's')
    W = 1.07 + .06 * t; d = D * 1.14
    add('K', [P((0, 0), (V, 0), (V, .415), (W - .04 - d, 0), (W - .04, 0), (W * .665, .492, .015), (W, 1), (W - d, 1), (V, .575), (V, 1), (0, 1))], W, 's', 'k')
    W = .82 + .06 * t; add('L', [P((0, 0), (V, 0), (V, 1 - B * 1.03, .03), (W, 1 - B * 1.03), (W, 1), (0, 1))], W, 's', 'L')
    W = 1.27 + .07 * t; q = V * .97; add('M', [P((0, 0), (V * 1.13, 0), (W / 2, lerp(.475, .42, t), .015), (W - V * 1.13, 0), (W, 0), (W, 1), (W - q, 1), (W - q, .455 - .02 * t), (W / 2 + .115, .845, .02), (W / 2 - .115, .845, .02), (q, .455 - .02 * t), (q, 1), (0, 1))], W)
    W = 1.06 + .02 * t; add('N', [P((0, 0), (V * 1.02, 0), (W - V, .535 + .02 * t), (W - V, 0), (W, 0), (W, 1), (W - V * 1.02, 1), (V, .465 - .02 * t), (V, 1), (0, 1))], W)
    W = 1.05 + .025 * t; add('O', bowl(m, W), W, 'o')
    W = 1.02 + .04 * t; pb = lerp(.735, .765, t)
    add('P', [P((0, 0), (W, 0, R), (W, pb, R), (V, pb, .02), (V, 1), (0, 1)), hole(rr(V, B, W - V, pb - B * .96, .02, r * .9, r * .9, .02))], W, 's', 'P')
    W = 1.05 + .025 * t; add('Q', [rr(0, 0, W, 1, R, R, R, R), hole(rr(V, B, W - V, 1 - B, r, r, r, r)), P((W * .52, .70), (W * .52 + .30, .70), (W + .015, 1.07), (W - .30, 1.07))], W, 'o')
    W = 1.04 + .05 * t; pb = lerp(.70, .715, t)
    add('R', [P((0, 0), (W * .975, 0, R), (W * .975, pb - .055, R * .72), (W * .79, pb - .035, .03), (W, 1), (W - V * 1.13, 1), (W * .505, pb, .02), (V, pb, .02), (V, 1), (0, 1)), hole(rr(V, B * .98, W * .975 - V, pb - B * .96 - .02, .02, r * .9, r * .9, .02))], W, 's', 'k')
    W = 1.02 + .02 * t; add('S', ess(m, W), W, 'o')
    W = .955 + .02 * t; add('T', [P((0, 0), (W, 0), (W, B * 1.02), (W / 2 + V / 2, B * 1.02, .02), (W / 2 + V / 2, 1), (W / 2 - V / 2, 1), (W / 2 - V / 2, B * 1.02, .02), (0, B * 1.02))], W, 'T')
    W = 1.00 + .03 * t; add('U', [P((0, 0), (V, 0), (V, 1 - B, r), (W - V, 1 - B, r), (W - V, 0), (W, 0), (W, 1, R), (0, 1, R))], W, 's')
    W = 1.17 + .05 * t; a = lerp(.40, .45, t); x = (W - a) / 2; vy = lerp(.66, .60, t); add('V', [P((0, 0), (D * .995, 0), (W / 2, vy, .012), (W - D * .995, 0), (W, 0), (x + a, 1, .015), (x, 1, .015))], W, 'v')
    W = 1.60 + .05 * t; f = .265 + .01 * t; a = lerp(.375, .41, t); q = lerp(.150, .172, t); cy = lerp(.47, .575, t)
    add('W', [P((0, 0), (D, 0), (W * .318, lerp(.60, .47, t), .012), (W / 2 - q, 0), (W / 2 + q, 0), (W * .682, lerp(.60, .47, t), .012), (W - D, 0), (W, 0), (W - f + .03, 1, .012), (W - f + .03 - a, 1, .012), (W / 2, cy, .012), (f - .03 + a, 1, .012), (f - .03, 1, .012))], W, 'v')
    W = 1.12 + .05 * t; d = D * 1.17; add('X', [P((.02, 0), (.02 + d, 0), (W / 2, .325 - .03 * t, .012), (W - .02 - d, 0), (W - .02, 0), (W * .705, .49, .012), (W, 1), (W - d, 1), (W / 2, .665 + .03 * t, .012), (d, 1), (0, 1), (W * .295, .49, .012))], W, 'x')
    W = 1.10 + .05 * t; d = D * 1.10; add('Y', [P((0, 0), (d, 0), (W / 2, .395 - .03 * t, .012), (W - d, 0), (W, 0), (W / 2 + V / 2, .655, .015), (W / 2 + V / 2, 1), (W / 2 - V / 2, 1), (W / 2 - V / 2, .655, .015))], W, 'Y')
    W = .97 + .04 * t; add('Z', [P((0, 0), (W, 0), (W, B * 1.08, .02), (V * 1.33, 1 - B, .015), (W, 1 - B), (W, 1), (0, 1), (0, 1 - B * 1.08, .02), (W - V * 1.33, B, .015), (0, B))], W, 'x')
    # figures: one height with the capitals, a little narrower
    W = .99 + .03 * t; add('0', [rr(0, 0, W, 1, R, R, R, R), hole(rr(V * .97, B, W - V * .97, 1 - B, r, r, r, r))], W, 'o')
    W = .72 + .08 * t; q = (W - V) / 2 + .015; add('1', [P((q, 0), (q + V, 0), (q + V, 1 - B * .82, .02), (W, 1 - B * .82), (W, 1), (0, 1), (0, 1 - B * .82), (q, 1 - B * .82, .02), (q, B * 1.12, .02), (0, B * 1.12), (0, B * .52), (q * .72, B * .42, .03))], W, 'x')
    W = .99 + .03 * t; tm = lerp(.345, .315, t); b = lerp(.225, .250, t); c = lerp(.385, .365, t)
    add('2', [P((0, 0, R), (W, 0, R), (W, 1 - c + .035, R * .80), (V * 1.06, 1 - c + .075, .035), (V * 1.06, 1 - b, .02), (W, 1 - b), (W, 1), (0, 1), (0, c + .015, R * .85), (W - V, c - .015, .035), (W - V, b, .04), (V, b, .04), (V, tm), (0, tm))], W, 'o')
    W = .98 + .03 * t; e = lerp(.222, .250, t); n = lerp(.225, .245, t); xm = .34 * W
    ye = lerp(.33, .305, t)
    add('3', [P((0, 0, R), (W * .98, 0, R * .92), (W * .98, .525, .14), (xm, .525), (xm, .5 - n / 2), (W - V * 1.02, .5 - n / 2, .045), (W - V * 1.02, e, .045), (V, e, .035), (V, ye, .012), (0, ye)), P((xm, .475), (W, .475, .14), (W, 1, R * .95), (0, 1, R), (0, 1 - ye), (V, 1 - ye, .012), (V, 1 - e, .035), (W - V, 1 - e, .045), (W - V, .5 + n / 2, .045), (xm, .5 + n / 2))], W, 'o')
    W = 1.05 + .04 * t; sx = W - V - .085; add('4', [P((sx - .30, 0), (sx + V, 0), (sx + V, .80 - B * .92, .02), (W, .80 - B * .92), (W, .80), (sx + V, .80, .02), (sx + V, 1), (sx, 1), (sx, .80, .02), (0, .80), (0, .555, .03)), hole(P((V * .93, .80 - B * .92, .015), (sx, .80 - B * .92, .015), (sx, lerp(.20, .23, t), .01)))], W, 'x')
    W = .99 + .03 * t; add('5', [P((0, 0), (W * .955, 0), (W * .955, b), (V * .95, b, .02), (V * .95, c - .02, .02), (W, c - .02, R * .92), (W, 1, R), (0, 1, R), (0, 1 - tm), (V, 1 - tm, .012), (V, 1 - b, .045), (W - V, 1 - b, .045), (W - V, 1 - c + .01, .045), (0, 1 - c + .01, .02))], W, 'o')
    ty = lerp(.335, .325, t); u = lerp(.365, .345, t); b6 = lerp(.225, .245, t)
    six = [P((0, 0, R), (W * .985, 0, R), (W * .985, ty), (W * .985 - V, ty, .012), (W * .985 - V, b6, .04), (V, b6, .045), (V, u, .02), (W, u, R * .9), (W, 1, R), (0, 1, R)), hole(rr(V, u + b6 * .97, W - V, 1 - b6, .045, .045, .045, .045))]
    add('6', six, W, 'o'); add('9', [hole(rot(s[1], W)) if s[0] == '-' else rot(s, W) for s in six], W, 'o')
    W = .92 + .04 * t; add('7', [P((0, 0), (W, 0), (W, B * 1.08, .03), (V + .20, 1), (.17, 1), (W - V * 1.24, B, .015), (0, B))], W, 'x', 'T')
    W = 1.01 + .03 * t; e = lerp(.222, .250, t); h = (1 - 3 * lerp(.214, .245, t)) / 2; k = lerp(.214, .245, t)
    add('8', [rr(.014, 0, W - .014, .525, R * .92, R * .92, .14, .14), rr(0, .475, W, 1, .14, .14, R * .95, R * .95), hole(rr(V, k, W - V, k + h, .045, .045, .045, .045)), hole(rr(V * .98, 1 - k - h, W - V * .98, 1 - k, .045, .045, .045, .045))], W, 'o')
    # signs
    W = 1.02 + .02 * t; z = .23; add('$', ess(m, W) + [box(W / 2 - z / 2, -.13, W / 2 + z / 2, .05), box(W / 2 - z / 2, .95, W / 2 + z / 2, 1.13)], W, 'o')
    rw = .60 + .02 * t; rh = .535; v2, b2 = lerp(.195, .215, t), lerp(.155, .175, t); W = 1.62 + .05 * t
    ring = lambda x, y: [rr(x, y, x + rw, y + rh, .165, .165, .165, .165), hole(rr(x + v2, y + b2, x + rw - v2, y + rh - b2, .04, .04, .04, .04))]
    add('%', ring(0, 0) + ring(W - rw, 1 - rh) + [P((W * .5 + .10, 0), (W * .5 + .355, 0), (W * .5 - .10, 1), (W * .5 - .355, 1))], W, 'o')
    q = V * .92; add('.', [box(0, 1 - q * .88, q, 1, .03)], q, 'p'); add(':', [box(0, 1 - q * .88, q, 1, .03), box(0, .24, q, .24 + q * .88, .03)], q, 'p')
    add(',', [P((.045, 1 - q * .88, .02), (.045 + q, 1 - q * .88, .02), (q * .72, 1.19), (0, 1.19))], q + .045, 'p')
    ap = P((.055, 0, .015), (.055 + q, 0, .015), (q * .86, .39), (.0, .39)); add("'", [ap], q + .055, 'p'); add('’', [ap], q + .055, 'p')
    add('“', [P((q * .16, 0), (q * .84 + .0, 0), (q, .37, .015), (0, .37, .015)), P((q * 1.16 + .07, 0), (q * 1.84 + .07, 0), (2 * q + .07, .37, .015), (q + .07, .37, .015))], 2 * q + .07, 'p'); add('”', [ap, [(x + q + .07, y, r_) for x, y, r_ in ap]], 2 * q + .125, 'p')
    add('!', [P((0, 0), (V, 0), (V * .90, .635), (V * .10, .635)), box(V * .04, 1 - .27, V * .96, 1, .02)], V)
    W = .95 + .03 * t; add('?', [P((0, 0, R), (W, 0, R), (W, .575, R * .85), (W / 2 + V / 2, .59, .02), (W / 2 + V / 2, .665), (W / 2 - V / 2, .665), (W / 2 - V / 2, .395, .04), (W - V, .385, .04), (W - V, b, .04), (V, b, .04), (V, tm), (0, tm)), box(W / 2 - V / 2, 1 - .265, W / 2 + V / 2, 1, .02)], W, 'x')
    add('-', [box(0, .5 - B * .46, .52, .5 + B * .46)], .52, 'T'); add('–', [box(0, .5 - B * .46, .80, .5 + B * .46)], .80, 'T')
    W = .82; add('+', [P((W / 2 - B / 2, .09), (W / 2 + B / 2, .09), (W / 2 + B / 2, .5 - B / 2), (W, .5 - B / 2), (W, .5 + B / 2), (W / 2 + B / 2, .5 + B / 2), (W / 2 + B / 2, .91), (W / 2 - B / 2, .91), (W / 2 - B / 2, .5 + B / 2), (0, .5 + B / 2), (0, .5 - B / 2), (W / 2 - B / 2, .5 - B / 2))], W, 'T')
    add('/', [P((.42, 0), (.42 + V * .86, 0), (V * .86, 1), (0, 1))], .42 + V * .86, 'x')
    W = 1.20 + .05 * t; add('&', [P((.09, 0, R * .85), (.90, 0, R * .85), (.90, .43, R * .7), (.80, .50, .02), (.885, .60, .01), (.885, .44), (W - .02, .44), (W - .02, .66, .06), (1.07, .80, .02), (W, 1), (W - V * 1.12, 1), (.80, .945, .02), (.72, 1, .1), (0, 1, R), (0, .53, R * .72), (.09, .46, .06)), hole(rr(.09 + V * .86, .19, .90 - V * .86, .36, .04, .04, .04, .04)), hole(P((V * .92, .60, .04), (.50, .60, .02), (.70, .80, .02), (V * .92, .80, .04)))], W, 'o', 'k')
    return m, G
SIDE = dict(s=.066, o=.045, t=.036, d=.004, v=.004, T=.026, Y=.004, x=.028, k=.018, L=.026, P=.030, j=.030, p=.050)
# pair corrections in cap heights, by class of the right side of the first and the left side of the second letter
KERN = {('d', 'v'): -.15, ('v', 'd'): -.15, ('d', 'Y'): -.17, ('Y', 'd'): -.17, ('d', 'T'): -.13, ('T', 'd'): -.13, ('L', 'T'): -.14, ('L', 'v'): -.13, ('L', 'Y'): -.17, ('P', 'd'): -.12, ('T', 'o'): -.012, ('o', 'T'): -.012, ('T', 'p'): -.12, ('v', 'p'): -.12, ('Y', 'p'): -.12, ('P', 'p'): -.14, ('Y', 'o'): -.035, ('o', 'Y'): -.035, ('v', 'o'): -.020, ('o', 'v'): -.020, ('d', 'o'): -.022, ('o', 'd'): -.022, ('k', 'o'): -.028, ('k', 'v'): -.03, ('k', 'Y'): -.04, ('k', 'T'): -.03, ('L', 'o'): -.03, ('L', 'p'): -.02, ('T', 'j'): -.10, ('T', 's'): 0.}
def contour(p):
    """rounded corners -> [('M', pt), ('L', pt), ('C', a, b, pt)...]. A radius is cut down when an edge is too short for it"""
    n = len(p); o = []; pt = [(q[0], q[1]) for q in p]; L = [math.dist(pt[i], pt[(i + 1) % n]) for i in range(n)]; cut = []
    for i in range(n):
        a, b, c = pt[i - 1], pt[i], pt[(i + 1) % n]; u = ((a[0] - b[0]) / (L[i - 1] or 1), (a[1] - b[1]) / (L[i - 1] or 1)); v = ((c[0] - b[0]) / (L[i] or 1), (c[1] - b[1]) / (L[i] or 1)); cut.append([p[i][2], u, v])
    for i in range(n):
        j = (i + 1) % n; s = cut[i][0] + cut[j][0]
        if s > L[i]: f = L[i] / s; cut[i].append(f); cut[j].append(f)
    for i in range(n):
        d, u, v, *f = cut[i]; d *= min([1.] + f); b = pt[i]; s = (b[0] + u[0] * d, b[1] + u[1] * d); e = (b[0] + v[0] * d, b[1] + v[1] * d); h = 1 - K
        o.append(('L' if o else 'M', s)); o.append(('C', (b[0] + u[0] * d * h, b[1] + u[1] * d * h), (b[0] + v[0] * d * h, b[1] + v[1] * d * h), e))
    return o
def shape(parts):
    """-> skia.Path in cap heights, all parts joined, the holes cut"""
    import skia
    def one(p):
        q = skia.Path()
        for c in contour(p):
            if c[0] == 'M': q.moveTo(*c[1])
            elif c[0] == 'L': q.lineTo(*c[1])
            else: q.cubicTo(*c[1], *c[2], *c[3])
        q.close(); return q
    S = 1000.; o = skia.Path(); big = skia.Matrix().setScale(S, S)
    for p in [x for x in parts if x[0] != '-']: q = one(p); q.transform(big); o = skia.Op(o, q, skia.kUnion_PathOp)
    for p in [x[1] for x in parts if x[0] == '-']: q = one(p); q.transform(big); o = skia.Op(o, q, skia.kDifference_PathOp)
    o.setFillType(skia.PathFillType.kEvenOdd) if not hasattr(skia, 'AsWinding') else None; w = skia.AsWinding(o) if hasattr(skia, 'AsWinding') else None; return w if w is not None else o
def build(t, name, style, slant=0.):
    from fontTools.fontBuilder import FontBuilder; from fontTools.pens.t2CharStringPen import T2CharStringPen; import skia
    m, G = glyphs(t); fb = FontBuilder(UPM, isTTF=False); order = ['.notdef', 'space'] + ['g%04X' % ord(c) for c in G]; cm = {32: 'space'}; cs = {}; adv = {}; k = CAPU / 1000.; tn = math.tan(math.radians(slant))
    pen = T2CharStringPen(500, None); cs['.notdef'] = pen.getCharString(); adv['.notdef'] = (500, 0); cs['space'] = T2CharStringPen(300, None).getCharString(); adv['space'] = (int(.375 * CAPU), 0)
    for ch, (parts, W, l, r) in G.items():
        gn = 'g%04X' % ord(ch); w = round((W + SIDE[l] + SIDE[r]) * CAPU); pen = T2CharStringPen(w, None); f = lambda p: (p.x() * k + SIDE[l] * CAPU + ((CAPU / 2 * 0 + (1000 - p.y()) * k) * tn), (1000 - p.y()) * k); started = False
        for verb, pts in shape(parts):
            if verb == skia.Path.kMove_Verb:
                if started: pen.closePath()
                pen.moveTo(f(pts[0])); started = True
            elif verb == skia.Path.kLine_Verb: pen.lineTo(f(pts[1]))
            elif verb == skia.Path.kQuad_Verb: a, b, c = map(f, pts); pen.curveTo((a[0] + (b[0] - a[0]) * 2 / 3, a[1] + (b[1] - a[1]) * 2 / 3), (c[0] + (b[0] - c[0]) * 2 / 3, c[1] + (b[1] - c[1]) * 2 / 3), c)
            elif verb == skia.Path.kCubic_Verb: pen.curveTo(*map(f, pts[1:]))
        if started: pen.closePath()
        cs[gn] = pen.getCharString(); adv[gn] = (w, 0); cm[ord(ch)] = gn
        if ch.isalpha(): cm[ord(ch.lower())] = gn
    cm[34] = cm[0x201D]; cm[0x2018] = cm[39]
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cm); fb.setupCFF(name + '-' + style, {'FullName': name + ' ' + style, 'FamilyName': name, 'Weight': style}, cs, {}); fb.setupHorizontalMetrics(adv); fb.setupHorizontalHeader(ascent=900, descent=-200)
    fb.setupNameTable({'familyName': name, 'styleName': style, 'psName': name + '-' + style, 'copyright': 'Copyright 2026 the Boardroom authors. Drawn from rules in vsl-funnel/ads/render/lab/neon_font.py', 'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1.', 'licenseInfoURL': 'https://openfontlicense.org'}); fb.setupOS2(sTypoAscender=900, sTypoDescender=-200, usWinAscent=950, usWinDescent=250, sCapHeight=CAPU, usWeightClass=900 if t > .5 else 800); fb.setupPost(italicAngle=-slant)
    L, R = {}, {}
    for ch, (_, _, l, r) in G.items(): L.setdefault(r, []).append('g%04X' % ord(ch)); R.setdefault(l, []).append('g%04X' % ord(ch))
    cl = {'t': 'o', 'O': 'o'}
    fea = 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nfeature kern {\n  pos g0054 g0027 26;\n' + ''.join(f'  pos [{" ".join(L[a])}] [{" ".join(R[b])}] {round(v * CAPU)};\n' for (a, b), v in KERN.items() if a in L and b in R and v) + '} kern;\n'
    fb.addOpenTypeFeatures(fea); o = f'{OUT}/{name}-{style}.otf'; fb.save(o); return o
if __name__ == '__main__':
    for t, st, sl in ((0., 'Bold', 0), (1., 'Black', 0), (0., 'BoldSlant', 13.), (1., 'BlackSlant', 13.)): print(build(t, 'Boardroom', st, sl))
