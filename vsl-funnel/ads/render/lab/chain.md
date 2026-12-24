# chain: one chain reaction across many sizes, and the last domino is the real place

A drawn envelope as big as a fingernail knocks over something a little bigger, that one the next, and the camera steps back by the same factor at the same pace, so every stone looks as big as the one before. Until the last one: the real wall behind him, laid flat from the footage, standing up as a slab of the same row, and it comes down over him while he goes on talking. Reel that uses all of it: `../reels_motion/r_one_email.py`.

Good for: small cause and big effect, growth, "it all started with", months that drag on, anything that has to fall over.

## Three things stolen
1. **Dominoes that grow by one and a half** (a 5 mm stone ends at one of a metre): https://www.aip.org/inside-science/dominoes-more-powerful-than-you-think . Physics of it, one falling front and everybody leaning on the next: https://arxiv.org/abs/physics/0401018 , largest possible step: https://arxiv.org/abs/1301.0615 .
2. **The house front that falls over the man in the open window**, one take, he does not flinch: https://en.wikipedia.org/wiki/Steamboat_Bill,_Jr. . Here the door stands open exactly where he sits.
3. **Weight is time.** A fall takes the square root of the size longer. It is not animated: it comes out of the solver (step to step 1.224 for a size step of 1.5, whose root is 1.225).

## What is in the box
```python
from chain import *
E = Eye(focus=(x, y), k=2.2, yaw=.87, dist=15, eye=4.6, at=(0, -.3))      # camera with upright verticals. k = units on screen for one unit of the row: a pull-back is k going down
E = glide(T, (t0, view_a), (t1, view_b), ...)                              # sizes move by the same factor every moment, places follow the size
tr = Train(heights, thicknesses, places, widths); t, angles, hits = tr.run(g=60, push=2.7, end=.7)      # true at any size, no noise, no trembling, a second or less
thing(c, E, phone(1.), lean=a, turn=, spin=, z=, extra=[strokes])          # any flat thing that stands on its edge: outline, thickness, dark face, print on the side we see
envelope, phone, note, tile, month, bell                                   # ready; Thing(name, outline, size, face=[(points, weight, colour or None), (points, 'fill', colour)]) for your own
finger(c, F2, joints, radii, nail=1)                                       # a hand from a few joints: every finger its own outline, painter's order does the rest
W = Photo('wall.png', size, x, y); im, alpha = W.warp(E, lean, (w, h), K)  # a real wall as one slab in the same world: stands, leans, falls
```
Knocks land on his words: run the train once, then map reel seconds to train seconds with the hit times as fixed points (`fall3` and `fall4` in the reel).

**A real wall as a prop** (`../longform/sims/chain_wall.py`): about 27 frames far apart, each put on one reference by the wall itself (homography, he is masked), middle value per pixel, perspective taken out with two directions read from the picture. Then `dress`: what he always hides is filled from next door, a frame round it made of his own door frame, and the door he sits in front of is cut out (that is also the part nobody ever saw). 3 minutes on a quiet machine, needs no `platebuild`. `shoulder` in the same file follows a spot on his shirt by the folds of the cloth, so something can stand on his real shoulder.

## Cost
At 1080x1920, one core: a row of six things 6 to 12 ms, the wall 35 ms standing, 16 pictures of it (0.5 s) only in the eight fastest frames of the fall.

## Rules that came out of it
- **Seen from the front left, a little from above, falling away from us** (`yaw=.87`): every fall turns a page. The face of the next thing is uncovered by the fall of the one before, and the fallen ones stay readable.
- **Let things be what he says** and near their true size: envelope, bell, phone, answer, dominoes, months, the wall. The growth is then never noticed.
- Too thick or too close and the row really stops (thickness .14 at a step of 1.6). Thickness .10, gap .74 of the height runs.
- A heavy thing that is hit but does not fall rocks from edge to edge, each swing smaller and quicker (`rock`). A shudder, then nothing, then it comes: the nothing is the joke.
- What leans on the wall is taken along when the wall comes over: same rule as between two stones (`swept`).
- The tops of the giants sink into the dark, and the caption gets that place for itself.
- Start small after something huge: the cut from the wall to one lonely envelope says more than a move.

## Tried and dropped
- The wall seen straight on, falling at the lens: it only looks like a zoom. Turned by fifty degrees with one corner in sight it is a slab at once.
- The falling front drawn in ink: good, but everybody has seen drawn houses. The photographed one is the picture people stop for.
- A row that runs toward us: the big ones hide the small ones.
- One world for all fourteen sizes with a flight back to the envelope: from the envelope's place all big stones look equally big and hide each other. The last picture is a stage set with a gentle growth instead.
