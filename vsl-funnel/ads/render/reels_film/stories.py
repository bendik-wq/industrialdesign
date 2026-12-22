"""One entry per reel: his real lines (source seconds), the drawings, and when the lights change. at(i, s) = output time of source second s in clip i."""
from math import sin, exp
soft = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))
def I(ink, x, y, on, off=None, k=1., **o): return dict(ink=ink, x=x, y=y, on=on, off=off, k=k, **o)
def build(name): return globals()[name]()

def dark():
    d = lambda a, b, dd, **o: dict(a=a, b=b, d=dd, w='dark', **o)
    C = [d(384.02, 390.75, 'c0', d0=384.02), d(392.55, 400.4, 'c1', d0=392.55), d(401.75, 403.05, 'c1', d0=392.55, z=1.14), d(369.4, 372.95, 'c2', d0=369.4), d(376.5, 382.0, 'c3', d0=376.5), d(479.8, 489.3, 'c4', d0=479.8), d(359.85, 365.6, 'c5', d0=359.85)]
    def light(at):
        a, b, c, e = at(0, 388.3), at(3, 369.4), at(5, 485.0), at(6, 359.85)
        return lambda t: 0. if t < a else soft((t - a) / .16) if t < b else 0. if t < c else soft((t - c) / .5) if t < e else 0.
    def items(at):
        b3, b5, b6 = at(3, 369.4), at(5, 479.8), at(6, 359.85); out = at(0, 388.3); L = [I('clinic', 540, 480, (-.9, 2.0), (b3 - .02, b3), k=1.05, mv=lambda t: (0, 0, 1, 1 - .8 * soft((t - at(1, 399.0)) / .5))), I('lights', 540, 480, (1.7, 2.6), (out, out + .06), k=1.05),
            I('sign', 540, 490, (at(1, 399.1), at(1, 399.9)), (b3 - .02, b3), k=1.45), I('closed', 540, 490, (at(2, 402.05), at(2, 402.5)), (b3 - .02, b3), k=1.45)]
        for j, (x, y, s, z) in enumerate(((300, 330, 370.2, 379.5), (760, 440, 371.5, 380.6), (380, 580, 374.0, 381.1))):
            q = at(3, s) if j < 2 else at(4, 377.0); L += [I('offer', x, y, (q, q + .55), (b5 - .3, b5), k=1.12), I('x', x, y, (at(4, z), at(4, z) + .3), (b5 - .3, b5), k=1.2)]
        for j, (dg, s) in enumerate((('2', 482.42), ('3', 482.74), ('4', 482.94))): nx = (482.72, 482.92, 484.5)[j]; L.append(I('y' + dg, 380, 400, (at(5, s) - .12, at(5, s) + .06), (at(5, nx), at(5, nx) + (.02 if j < 2 else .3)), k=1.1))
        L += [I('years', 700, 440, (at(5, 483.05), at(5, 483.5)), (at(5, 484.5), at(5, 484.8))), I('zero', 540, 400, (at(5, 484.75), at(5, 485.3)), (b6 - .02, b6), k=1.)]
        L.append(I('string', 540, 400, (at(6, 360.3), at(6, 361.6)), k=1.02))
        for j in range(10): u = j / 9; y = 272 + 60 * (1 - (2 * u - 1) ** 2) + 76; s = at(6, 360.95) + j * .17; L.append(I('strip', 90 + u * 900, y + 4, (s, s + .2), k=.86))
        L.append(I('overtime', 590, 600, (at(6, 362.4), at(6, 363.4)), k=.78)); return L
    return dict(kind='wall', src='oct23', clips=C, dark=light, items=items, tail=14, fix=[("I had been", "I've been"), ("walk up with nothing", "walk up with nothing"), ('closed', "we're closed"), ("It's it's a sign", "it's a sign"), ("It's a sign", "it's a sign")])

def missing():
    d = lambda a, b, dd, **o: dict(a=a, b=b, d=dd, w='missing', **o); C = [d(66.28, 70.95, 'c0'), d(71.65, 77.0, 'c1'), d(98.25, 100.5, 'c2', z=1.1, cy=1000), d(109.55, 113.0, 'c3'), d(114.3, 119.35, 'c4'), dict(a=535.6, b=538.45, d='c5', w='vendor')]
    def items(at):
        X = (205, 530, 850); Y = 510; e5 = at(5, 535.6)
        return [I('shop', X[2], Y + 20, (-.9, 1.5), (e5 - .02, e5 + .25), k=.92), I('money', X[1], Y, (at(0, 69.6), at(0, 70.5)), (at(2, 99.3), at(2, 99.8))), I('you', X[0], Y + 14, (at(1, 72.5), at(1, 73.5)), (e5 - .02, e5 + .25)),
            I('arrow', 350, Y, (at(1, 75.0), at(1, 75.3)), (e5 - .02, e5 + .2), k=.8), I('arrow', 694, Y, (at(1, 75.7), at(1, 76.0)), (e5 - .02, e5 + .2), k=.6),
            I('gap', X[1], Y, (at(2, 99.7), at(2, 100.3)), (at(4, 115.1), at(4, 115.4))), I('what', X[1], Y, (at(3, 112.0), at(3, 112.6)), (at(4, 114.9), at(4, 115.2))), I('moneyg', X[1], Y, (at(4, 115.1), at(4, 116.0)), (e5 - .02, e5 + .25)),
            I('opm', 540, 272, (at(4, 117.2), at(4, 118.9)), k=.88), I('investor', 540, 420, (at(5, 535.62), at(5, 536.15)), k=.95), I('lender', 540, 545, (at(5, 536.3), at(5, 536.65)), k=.95), I('vendor', 540, 680, (at(5, 537.3), at(5, 538.0)), k=1.05)]
    return dict(kind='wall', src='oct23', clips=C, dark=lambda at: lambda t: 0., items=items, tail=20, fix=[('business and the medium', 'business and the medium')])

def bank():
    d = lambda a, b, dd, **o: dict(a=a, b=b, d=dd, w='bank', **o); C = [d(66.2, 74.0, 'c0'), d(75.65, 77.85, 'c1', z=1.12), d(79.0, 85.95, 'c2'), d(86.55, 90.0, 'c3', z=1.12), d(97.2, 103.5, 'c4'), d(104.45, 112.0, 'c5', z=1.08), d(118.65, 124.7, 'c6')]
    def items(at):
        q1, q6 = at(1, 75.65), at(6, 118.65); J = (330, 510); B = lambda y: J[1] + 259 - y
        return [I('bank', 540, 470, (-.7, 2.1), (at(0, 70.4), at(0, 70.9))), I('m100', 540, 400, (at(0, 70.85), at(0, 71.75)), (q1 - .3, q1), k=1.25), I('than', 540, 580, (at(0, 71.95), at(0, 72.6)), (q1 - .3, q1)), I('m1', 540, 710, (at(0, 73.35), at(0, 73.85)), (q1 - .3, q1)),
            I('jar', J[0], J[1], (at(1, 75.75), at(1, 76.6)), (q6 - .3, q6)), I('target', 560, 330, (at(1, 76.7), at(1, 77.7)), (q6 - .3, q6), k=.95), I('bonus', 740, 470, (at(3, 89.0), at(3, 89.6)), (at(4, 97.2), at(4, 97.5))),
            I('b1', J[0] + 15, B(28), (at(4, 98.7), at(4, 99.4)), (at(4, 100.3), at(4, 100.6))), I('l1', 700, 720, (at(4, 99.0), at(4, 99.9)), (at(4, 100.3), at(4, 100.6))), I('b50', J[0] + 15, B(18), (at(4, 101.8), at(4, 102.2)), (at(5, 106.6), at(5, 106.8))), I('l50', 700, 720, (at(4, 102.0), at(4, 102.8)), (at(5, 106.2), at(5, 106.6))),
            I('bigblock', J[0] + 15, B(253), (at(5, 106.9), at(5, 107.9)), (q6 - .3, q6)), I('lbig', 720, 620, (at(5, 106.95), at(5, 107.8)), (q6 - .3, q6)), I('bonus', 740, 455, (at(5, 111.2), at(5, 111.7)), (q6 - .3, q6)),
            I('m100', 540, 400, (at(6, 120.3), at(6, 121.5)), k=1.25), I('than', 540, 580, (at(6, 118.9), at(6, 119.6))), I('m1', 540, 710, (at(6, 122.7), at(6, 123.3)))]
    return dict(kind='street', src='oct21', clips=C, dark=lambda at: lambda t: 1., items=items, tail=10, capy=880, fix=[('for you them to', 'for them to'), ('100 million dollars', '$100 million'), ('a million dollars', 'a million dollars'), ('million dollar loan', 'million-dollar loan'), ('$50 000', '$50,000'), ('multi million dollar', 'multi-million dollar')])

def dropdead():
    d = lambda a, b, dd, **o: dict(a=a, b=b, d=dd, w='dropdead', **o); C = [d(426.45, 428.95, 'c0'), d(430.3, 434.05, 'c1', z=1.1), d(434.4, 439.5, 'c2'), d(440.3, 442.65, 'c3', z=1.1), d(419.9, 422.85, 'c4')]
    def items(at):
        X, Y = 540, 555; L = [I('store', X, Y, (-1.6, .5), k=1.), I('man', X + 130, Y + 100, (-.5, .25), (at(0, 427.05), at(0, 427.2)), k=.92, mv=lambda t: (0, 0, 1, 1)), I('still', 540, 285, (at(0, 428.1), at(0, 428.75)), (at(2, 435.3), at(2, 435.5)), k=.8)]
        for j in range(5): s = at(2, 435.45) + j * .62; L.append(I('cash', 220 + j * 160, 290 + (14 if j % 2 else -10), (s, s + .32), (at(4, 420.6), at(4, 420.9)), k=.9))
        L.append(I('runs', 540, 285, (at(4, 421.3), at(4, 422.5)), k=1.02)); return L
    return dict(kind='street', src='oct21', clips=C, dark=lambda at: lambda t: 1., items=items, tail=16, capy=880, fix=[('for me', 'for me')])
