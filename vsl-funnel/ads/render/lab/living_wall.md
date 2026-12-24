# living_wall: the real lines of a real wall come alive and become the drawing

Marble veins, brick joints, cracks, wood grain, tiles: the lines are already in the footage. The bake finds them once and lays the wall flat. After that light runs through the photographed stone itself, the pen lies on it to the pixel, and a line can let go of the wall, throw a shadow on it and swing into another drawing. Reel that uses all of it: `../reels_motion/r_fish.py`.

Good for: maps, networks, reach, growth, anything that spreads, "it was there all along". The place becomes the picture; nothing is stuck on top of it.

## Three things stolen
1. **Light arrives by path length, not by distance.** Houdini's shortest path growth: https://entagma.com/?p=717 , https://www.sidefx.com/tutorials/shortest-path-growth/ . Here a fast march over the real veins gives every spot its distance; one number per frame moves the whole front.
2. **A fish is one wave that runs backwards** and grows toward the tail, y = (c1 x + c2 x²) sin(kx − ωt): https://en.wikipedia.org/wiki/Fish_locomotion , https://www.cs.ubc.ca/sites/default/files/tr/2001/TR-2001-19_0.pdf . Five strokes, and it swims.
3. **Deadpan = hold, half a lid, one blink** (3 to 5 frames down, 2 to 4 up): https://www.animationmentor.com/blog/tutorial-animate-blinks-eye-movement/ , https://www.studiobinder.com/blog/what-is-a-deadpan-definition/ . Both eyes on the near side of the head, so it looks at you.

Also read: finding vessel trees in pictures https://pmc.ncbi.nlm.nih.gov/articles/PMC9604711 , dolly zoom https://www.wikipedia.org/wiki/Dolly_zoom .

## A new wall, in this order
`platebuild.py track` and `plate` first (they know how the camera moved). Then copy `../longform/sims/living_wall_fish.py`:
1. `wall` = `gather(ref, frames, zone)`: about 16 frames far apart, laid on one another by the wall itself, middle value of each pixel. He is gone and the stone is sharper than any single frame. 2 to 3 minutes.
2. `flat` = `bake(...)`: 35 s. Give it lines that are level and lines that are upright in the room (table edge, joints, door): from them it knows how the wall stands. `o` = the picture point that becomes (0, 0). `turn` = joints where the slab is mirrored: book-matched stone shows on the other side what he hides.
3. Look at `day`, `night` and `vein` from `$LF/sims/lw_NAME.npz` before going on. Reflections of lamps, doors and windows are not lines: `lamps`, `stripes`, `haze`, `calm`.

## What is in the box
```python
import living_wall as lw
W = lw.Wall('fish')                                               # 1 unit = 100 px of the 4K picture. u right, v up, h off the wall
W.cam = lambda T: dict(at=(0, 1.2), to=(1080, 1000), k=156)       # wall point -> canvas pixel, k = pixels per unit. on=0..1: from the wall as filmed to the wall square behind him (he stays as he is: dolly zoom)
A = W.spread((0, 1.2))                                            # how far everything is for somebody who may only walk on the lines
W.light = lambda T: dict(amb=.7, sat=.45, runs=[dict(A=A, x=3 * T, keep=.2)], focus=lambda u, v: ...)       # the stone at second T. None = footage left alone
sel = W.pick(.19, .3); W.roads(c, A, 3 * T, sel, a=.5)            # the pen on the veins behind the same front
P = W.route((.7, 1.1), (8.6, 1.1), box=(...))                     # the way along real lines from a to b: draw it, drive on it
q, k = W.px(c, P)                                                 # wall -> canvas, for anything of your own
with W.relief(c) as R: R.fill(face); R.line(P3, 14)               # things that stand off the wall: shadow on the stone, mirror image in the polish, then ink
```
`runs` also takes `band` (one wave of light), `mask`, `till`, `col`. `day` + `front`: daylight goes out where the light has passed. `bare`: lines that have left the wall leave plain stone. All functions of time are pure, every frame can be drawn alone.

**A line lets go** (`sea()` in the reel): start = `W.route` at the height of the new line, end = the new line, same number of points. Position goes over with a smooth step; height `h` = a bump in the middle of the way, so the shadow comes off the line and meets it again. Delay by distance from where it begins.

## Cost
At 1080x1920, one core, per draw. Quiet machine: the stone 45 to 145 ms, pen on 5600 branches 30 ms (the first call compiles for half a second). On a full machine (processor time): stone 180 to 330 ms, pen 50 ms, water 20 to 75 ms, one whole draw 230 to 410 ms. The first `spread` or `route` for a new point takes a few seconds, then it lies in `$LF/sims/` (`lw_NAME_*.npy`); draw one strip before starting several renderers. The bake file is 55 MB for 33 x 23 units, all cached ways together 14 MB more.

## Rules that came out of it
- **One bright place.** `focus(u, v)`: outside the working area the wall drops to a fifth. Without it a real wall is a net of lines and nobody knows where to look. This was the biggest step of all.
- **Chalk, never tan.** A lit vein turns into the white of the marker, a touch cool (`CHALK`), and the stone keeps under half of its colour. At full colour the veins read as gold.
- **One vein gives one line.** Several waves born from the same vein braid into a knot. The first one takes the vein, the others come up later on their own.
- **The drawing is a window.** Nothing hangs over the edge of the circle: clip by what is seen on the canvas, lifted lines are shifted by perspective.
- **Hero on top while things swing.** No line across a fish until the lines have settled, then one may pass in front of its belly.
- Coordinates that mean something: his reach is a circle of 4.65, the next town stands exactly two reaches away, five floors are exactly as high as the reach. So every knock, step and stack fits without cheating.
- His real hand can drive the drawing: angle of the hand against a fixed point, smoothed over 11 frames, is the angle of the compass.

## Tried and dropped
- Finding lines in one single frame: grain and compression make hairs. The middle value of 16 frames gives real ones.
- Roads and water outside the circle as well: rich, and unreadable.
- Little cars during the compass: dashes that eat the line. They drive for a second and a half only, before it lands.
- Copying stone over a reflection by hand-made boxes: repeats show as a pattern. Small matched patches (`_quilt`) do not.
- A second mirror axis next to the first: a big letter M in the marble.
