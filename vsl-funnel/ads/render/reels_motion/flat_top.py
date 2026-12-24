"""Where does a wide shot show that the original picture cuts off his hair?   python3 flat_top.py NAME [NAME ...]
In the footage his hair often leaves the top of the picture. Close up nobody sees it (the picture's edge is the frame's edge); as soon as the set goes on above the picture, his head ends in a flat line. Prints the reel seconds where that happens: go close there, cut later, or let a drawing stand in front."""
import sys, os, json
import numpy as np
name = sys.argv[1]; sys.argv = ['vert.py', 'x', name]
import vert as V
V.load(name); R, F = V.R, V.F; bad = []
for i in range(0, R['n'], 2):
    T = i / F; v = V.view(T); y = v[1, 2]                                   # where the top edge of his picture lies on the 2160x3840 canvas
    if R['top'][i] < 7 and y > 60: bad.append((T, y, v[0, 0]))
out = []
for T, y, s in bad:
    if out and T - out[-1][1] < .3: out[-1][1] = T
    else: out.append([T, T, y, s])
print(name, 'flat top:', ', '.join(f'{a:.1f}-{b:.1f} (edge at y {y / 2:.0f}, size {s:.2f})' for a, b, y, s in out) or 'none', f'| {sum(b - a for a, b, *_ in out):.1f} s of {R["len"]:.0f}')
