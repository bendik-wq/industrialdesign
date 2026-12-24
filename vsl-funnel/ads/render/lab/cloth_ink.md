# cloth_ink: a piece of clothing that acts, with nobody in it

A shirt points, pokes, folds its arms, shrugs, opens its collar to speak and has nothing to say. Then the air goes out and it is a shirt on a hanger. It can also fly on strings, be a parachute, or get a head. Real cloth, drawn with one white pen. First used in `reels_motion/r_uniform.py` (bakes: `longform/sims/cloth_ink_uniform.py`).

```python
import cloth_ink as C
a = C.Act(S=1.6, hook=lambda T: A(0, 0, 3.8))              # S = room units per pattern unit (the chest is 2 wide). hook = the point it hangs from
a.pose(at('you') - .05, d=.2, arm_r=(.60, -.55, .2), finger_r=1., look=.5, chin=.4)       # key poses, on his words
a.pose(at('for my uniform'), 'fold', d=.26)                # hang, hips, fold, shrug, up
a.pose(at('Why') , open=.5, breath=1.5)                    # opens its collar, takes a breath
a.let_go(at('answer') + .1)                                # the skeleton leaves
a.bake('ci_mine', t0, t1)                                  # once: about one second of one core per second of film -> $LF/sims/ci_mine.npz
@shot(t0, t1)
def boss(c, t): C.take('ci_mine').draw(c, w=16, tie=RED, tag='MANAGER')
```

| | |
|---|---|
| `look, chin, tilt` | the collar is the head: turn, lower, tilt it. It always moves first, the rest follows by itself |
| `arm_l/r, pole, wrist, finger` | where the cuff is, seen from the neck in pattern units; which way the elbow goes; `finger=1` makes a point of the cuff |
| `breath` | how much air is in it. One number for the whole body, that is why it is one person. .85 normal, 1.5 full, .1 nobody |
| `to_l/r` with `a.aim['r'] = fn(T)` | the cuff holds or pokes a real point (his hair, a pipe, a target) |
| `a.stand(fn, drop=T, catch=point)` | it holds itself up behind something; at `drop` it falls and the hook catches the point |
| `a.rod(p, q, r)` | a real bar in the place: the cloth lies on it. With `draw(real=mask)` the bar's own pixels stay in front of the shirt |
| `a.canopy(hands, open)` | it flies: a rag at 0, a full canopy at 1, both cuffs held at one or two points (a tracked real hand) |
| `draw(dress=fn)` | your own lines on the cloth: lapels, a pocket, a badge. `tie=GRN`, `tag=None` for the second life |

**Why it holds still.** Outlines are drawn only where the cloth ends or the depth really steps. A fold is found once, at its strongest moment, and then followed forwards and backwards on the cloth: same fold, same stroke, for its whole life. Six at a time at most. Nothing is searched again per frame, so nothing flickers.

**Why it lives.** The skeleton is a few points and ends a hand's breadth before the cuff. That last piece is only cloth, so it arrives late, every time. The collar leads, then body, elbow, cuff.

**Cost.** One shirt is about 70 ms of one core per draw (preview size), two of them 135. The engine draws a calm frame 4 times and a fast one 27 times (with `@flow.shutter(3)`, which it needs: thin white lines on a fast sleeve show as a comb otherwise). A whole preview frame of the reel, with him and the room, came to 0.5 to 0.9 s of one core when calm, 2.6 to 3.5 s when fast, 1.1 s on average. A bake of 12 seconds took 13 s of one core (60 s on the full machine). The solver always works at the same size, so a giant behaves like a shirt, not like a tent.

## Learned while directing it
- It has to work as a **black shape alone**: shoulders, elbow, cuff. One change after the other. When everything collapses at once it is a potato; collar falls, arm swings out and down, air goes, then it drops: that is a shirt giving up.
- Square to the lens (`a.face`). A shirt seen from the side is laundry.
- Hold a pose six to eight frames at least. The joke is in the pause after the question, not in the movement.
- An arm that has to pass the neck should go **round** it (one key out to the side in between), or the sleeve crumples.
- No lines on the cloth that do not say something. Collar, placket, tie, tag, three folds.
- A rag as a parachute hid the man under it. The shirt stays small and high, the man hangs from its sleeves.

- After a fall `a.damp = .30` lets it settle inside a second (.15 swings on and on, and the name tag is never readable).
- Ink that floats beside hand-held footage gets the tremble of the real camera, but only the tremble: take it step by step from the camera solve and limit it softly. Following one far point through a wide pan jumps when that point leaves the picture.
- `python3 vert.py check NAME` samples a shot up to its end: give the last shot a real end, not 999.

## Three things taken from others
1. **A character without eyes leads with its head** (Lasseter, *Principles of traditional animation applied to 3D*): https://www.evl.uic.edu/aej/527/papers/lasseter.pdf. Here the head is a collar.
2. **Lines that belong to the surface, not to the frame** (DeCarlo, Finkelstein, Rusinkiewicz, *Interactive rendering of suggestive contours with temporal coherence*): https://gfx.cs.princeton.edu/pubs/DeCarlo_2004_IRO/npar04sug.pdf. Here the folds are followed on the cloth itself.
3. **The cloak that was played as horse and rider** (*Doctor Strange*, the cloak of levitation): https://www.yahoo.com/movies/doctor-strange-and-the-scene-stealing-cloak-of-levitation-a-star-is-worn-195628778.html. The collar acts, the hem is only physics. Also used: folds start at points of pull (https://www.proko.com/lesson/a-review-of-the-7-folds) and long tethers so that cloth does not stretch (https://matthias-research.github.io/pages/publications/sca2012cloth.pdf). The pages themselves were closed to this machine; read from search results and abstracts.

## Tried and dropped
The shirt hanging from the ceiling (all the height of the frame wasted, it could not come near him). Collapse on the floor (a heap reads as nothing; a hanger reads as "nobody"). Pure simulation without a skeleton (laundry). Hatching. A flag at the end.

## A by-product: taking a burned-in title out of a finished video
`reels_motion/r_uniform.py`, `plate / patch / reader`. A title plate is not painted over, it is **solved**: its shape is known to the pixel, so each pixel is `seen = picture x keep + add`, with one more factor that is easy to miss: the wide soft shadow round the plate (measured against the last frame before the title came in). Without the shadow there is always a grey trace on skin, whatever you do at the edge. Divide it out and the real cheek behind the glass is back. Only what lies under the letters is filled, from right next to it. It happens inside the frame reader, so the cut-out never sees the title either. About 0.3 s a frame, only while the title is there.
