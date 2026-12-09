"""Thumbnails for 'Quit my job and bought two companies' (Dec 2026), navy + gold format from comp.py.
usage: python3 quit.py [quit|zero|banker ...]   frames/masks: scratchpad/thumbs/{clean,mask}_q*.png"""
import sys
import comp
from comp import bbox, build, D

HAND = comp.HAND


def cfg_quit():
    X = 170
    a = (X, 300, 'Quit my job.', 'Playfair.ttf', 330, 700)
    b = (X + 6, 720, 'Bought two', 'PlayfairItalic.ttf', 250, 500)
    c = (X + 6, 990, 'companies.', 'PlayfairItalic.ttf', 250, 500)
    B = bbox(b); two = bbox((X + 6, 720, 'Bought ', 'PlayfairItalic.ttf', 250, 500))[2]
    C = bbox(c)

    def front(p):
        p.ellipse((two + B[2]) / 2 + 5, (B[1] + B[3]) / 2 + 12, (B[2] - two) / 2 + 70, (B[3] - B[1]) / 2 + 48, rot=-5, w=14)
        p.underline(C[0], C[2], C[3] + 40, w=12)
    return dict(zoom=1.5, t='q92', ivory=[b, c], gold=[a], scribble={'front': front},
                note=(X + 20, C[3] + 150, 'with $0 down', HAND, 120, 4))


def cfg_zero():
    X = 180
    a = (X, 330, '$0 down.', 'Playfair.ttf', 450, 700)
    b = (X + 10, 940, 'Two companies.', 'PlayfairItalic.ttf', 230, 500)
    A, B = bbox(a), bbox(b)
    zero = bbox((X, 330, '$', 'Playfair.ttf', 450, 700))[2]
    zw = bbox((X, 330, '$0', 'Playfair.ttf', 450, 700))[2]

    def front(p):
        p.ellipse((zero + zw) / 2, (A[1] + A[3]) / 2 + 5, (zw - zero) / 2 + 65, (A[3] - A[1]) / 2 + 55, rot=8, w=14)
        p.underline(B[0], B[2], B[3] + 45, w=12)
    return dict(zoom=1.5, t='q14067', ivory=[b], gold=[a], scribble={'front': front},
                note=(B[0] + 10, B[3] + 200, 'no money. no experience.', HAND, 110, 3))


def cfg_banker():
    X = 180
    a = (X, 330, 'Banker', 'Playfair.ttf', 340, 600)
    b = (X, 760, 'Owner.', 'PlayfairItalic.ttf', 430, 700)
    A = bbox(a)

    def front(p):
        p.strike(A[0] - 40, A[2] + 50, (A[1] + A[3]) / 2 + 35, w=18)
        p.curve((A[2] + 120, (A[1] + A[3]) / 2), (A[2] + 380, A[3] + 120), (A[2] - 60, 820), w=13, hs=80)
    return dict(zoom=1.5, t='q14067', ivory=[a], gold=[b], scribble={'front': front},
                note=(X + 20, 1400, 'of two companies, $0 down', HAND, 105, 3))


CFG = {'quit': cfg_quit, 'zero': cfg_zero, 'banker': cfg_banker}
if __name__ == '__main__':
    for name in sys.argv[1:] or list(CFG):
        c = CFG[name]()
        comp.ZOOM = c.get('zoom', 1.25)
        comp.plate(c['t'], c.get('jx', 0.70))
        build(c['t'], c['ivory'], c['gold'], c['scribble'], c['note'], D + f'quit_{name}.png', josh_x=c.get('jx', 0.70))
        print('done', name)
