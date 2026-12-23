# place: the real place draws itself

Handheld clips only (`stage.json` kind `live`). From the camera solve this makes, per scene, the 30 to 60 strokes an illustrator would choose in the real garage, shop or street, and one steady surface of it. Everything is in world units and nailed to the world.

```
. $LFX/env.sh NAME
nice -n 10 python3 lab/place.py build          # after solve.py; about a minute a scene the first time, seconds after that. Run it again when the solve changes (it warns you)
nice -n 10 python3 lab/place.py show 2,6.5 OUT.jpg     # the strokes on the real picture, numbered
```
```python
import place; P = place.get()
@shot(at('my job'), 12, dim=.5)
def shop(c, t):
    P.trace(c, seg(t, .1, 2.2))                                   # the place draws itself, from its strongest edge outward
    P.trace(c, seg(t, 0, 2), start=(T0, (900, 330)))              # ... from the real thing under that source pixel at reel second T0
    P.trace(c, 1, pick=P.find(T0, poly=[(x, y), ...]), col=GRN)   # only the window. dir='up' | 'level' | 'slope', long=units, n=best
    P.trace(c, 1, e=seg(t, 5, 1.2), order='left')                 # and it goes again
```
| | |
|---|---|
| `p`, `e` | write it, take it away (0..1, same order) |
| `order` | `near` (from `start`), `up`, `down`, `left`, `right`, `long`, or `fn(stroke) -> number` |
| `pick` | numbers from `show` or `find`, or `fn(stroke) -> bool`. A stroke is a dict: i, a, b (world ends), L, dir, score, dist |
| `detail` | .5 = only the better half. **Too messy? Turn this down first** |
| `col`, `w` | colour or `fn(stroke) -> colour`; pen width of something 14 units away (near bolder, far finer) |

**It looks best** at `dim` .35 to .6 with the place still visible under the ink, at camera size 1.0 or below, on places with real edges: shopfronts, doors, garages, streets. Trees and parked cars give few, loose strokes.

**A gift of the tall frame:** strokes that other pictures have seen carry on above the footage, so an awning or a facade keeps growing up into the dark.

## How it works
Straight edges are followed through the pictures by where their 3D line must appear, settled over all pictures, and set parallel to the three directions the place is built along. Then an illustrator's rules: long and sure first, every stroke must bring something to an empty part of the picture, loose slanted lines are few and long, mirror images in glass and leaves drop out, pieces of one edge become one stroke, corners close. A stroke that is covered by something nearer, or whose edge is no longer there, is taken back from its end like a pen stroke unwritten; it never blinks.

## Measured
Trace 8 to 12 ms a frame at 540x960. Ten neighbouring frames: strokes stay on their edges. Build peaks under 1 GB.
