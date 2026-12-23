# twoview: one drawing, two pictures

A house turns like a sign in the wind, and the very same lines are a key. Both ends are exact: no wrong ink, no missing ink. In between it is one real solid thing.

```python
import twoview; from motion import *
S = twoview.Sculpture('house', 'key')                      # solved once (about a second), then kept in $LF/sims
@shot(at('house') - .3, at('key') + 2)
def deal(c, t):
    u = twoview.turn(t, .3 + at('key') - at('house') - .8) # the picture stands still again ON the word
    S.draw(c, u, (0, 3, 4.6), 4.4, col=(WH, GRN), p=seg(t, .05, .9), e=seg(t, 3., .6))
```

| | |
|---|---|
| `u` | 0 = first picture, 1 = second. Always move it with `twoview.turn(t, t0, d=.85)`: a small breath the other way, a quick turn, a dead stop. No overshoot: the picture is only right when it stands exactly square |
| `pos, size` | room point of its middle, height in units. Works in the set, and nailed to the street inside `with W.on(c):` |
| `p`, `e` | writes it stroke by stroke in the order you gave, `e` takes it away the same way |
| `col` | one colour, or (first, second). White while it turns, so green lands with the word |
| `paper=True` | dark card behind a closed first stroke while it stands still |
| `way=-1` | near and far swapped: it seems to turn the other way round, the lines are the same |

**Drawings in `DRAW`:** house, key, clinic, phone, envelope, coin, door, crown, person, shop, bank, bulb, cup. Any name of `motion.ICON` works too, and so does your own list of strokes `[[(x, z), ...], ...]` (long strokes, closed outlines, no hatching, no crumbs; both are brought to the same height).

**Pairs that read best halfway:** key/envelope, house/envelope, house/person, envelope/shop (a real shop with an envelope for a side wall), key/person, envelope/door, house/door, phone/door, phone/envelope, house/key.
**Leave alone:** anything with bank, and coin, crown or cup together with a busy picture (clinic, shop). Too many short lines meet at the same height and it becomes a hairball.
`python3 lab/twoview.py sheet OUT.jpg 16` draws the ranking, `pair house key OUT.jpg` shows every step of one pair. Look at the pair before you use it.

**Cost:** 3 ms a frame while it turns (times 8 in the few frames with motion blur), under 1 ms at rest.
**Limits:** it is a flat view without perspective, that is why both ends are exact, so do not orbit the camera round it. Where one picture has nothing at a height where the other has a line (the gap under a floating dot), that line belongs to one picture only and grows or shrinks during the turn. Give it 1.5 seconds of silence round the turn, and never two of them at once.
