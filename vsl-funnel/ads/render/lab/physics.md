# physics: matter that behaves, drawn with a marker

One solver (`physics_core.c`, under 100 long lines, built by itself with gcc the first time) moves ropes, stacks, soft bodies, paper and liquid, and lets them all push each other. His real outline is one of the things they touch. The eight bakes of the reel take 0.4 to 4 seconds each on the busy machine, so you design by trying, not by waiting. Worked example: `../longform/sims/physics_ghosted.py` (eight bakes) and `../reels_motion/r_ghosted.py` (ten scenes).

```python
w = World(g=20)                                     # units a second squared
line = w.rope([(-4, .6, 5), (3, .6, 5)], .1)        # a cable with real tension
b = w.body('phone', (0, .6, 10.5), t0=.4)           # phone | mail | bubble | call | ball | slab; start above z = 9.6 or it pops into view
w.man(14., since=.8)                                # his cut-out from reel second 14 on is solid
w.run(5, each); w.save('ph_name')                   # each(w, t) runs once a frame: drive, cut, kick, stretch anything
k = take('ph_name'); rope_ink(c, k.at(t)[k.rope(0)]); flock(c, k.pose(t), k.kind, k.size, WH, 15)
```

## What is new here
| | how | cost |
|---|---|---|
| **He is solid** `World.man`, `outlines` | his matte becomes a distance field for every frame, in the picture as framed; things land on his hair, bounce, slide down to his shoulders. Never over his face: they stop at his outline and are drawn behind him | bake only (0.02 s a frame) |
| **Cable with real tension** `World.rope` | every span solved together, end to end (tridiagonal), so a tug at one end arrives at the other as a wave, and it can carry forty things. Pay out or pull in by changing `w.rl` | 1 stroke |
| **Casting the take** `cast` | the same stunt is shot 40 to 220 times with small changes, the best is kept. Three calls land on his head at 9.79, 10.21 and 10.84 s; the words "so", "yeah", "f*cked" start at 9.80, 10.22, 10.86. True physics that hits its mark | bake only |
| **A stack that lies still** `calm` + `sleep` | particle stacks tremble. Every track is averaged with its neighbours in time, but only with those it agrees with, so rest is still and hits stay sharp. Median shake of things at rest went from about 2 px to 0.1-0.2 px a frame | bake only |
| **Rubber** cluster with `k=.002` + links + area, `skin` | squashes to 40 %, overshoots to 115 %, settles; the drawing is carried by the lattice | 3 strokes |
| **Paper** `World.sheet`, `letter` | bends over an edge, droops, glides on air, lies on other paper; edge and flap drawn on the bent surface | 2.7 ms a letter |
| **Liquid** `World.fluid`, `liquid`, `drip` | particles -> field -> one height line -> pen. Wraps a hub, merges, drips | 0.8 ms to find the skin, 2.2 ms with drawing (50 particles) |
| **His fingers hold the line** `pinch` | thumb + first finger from the hand tracking, steadied. The drawn rope ends in his real hand, the wheel turns by exactly the length he pulls | 0 |
| **Hundreds of things at once** `flock` | one call, with hand wobble; settled things go grey so the new one is what you see | 8 ms for 46 at preview size, machine busy |
| `zoom_in`, `hang`, `aimed`, `ring`, `Peg` | zoom through a window into the next set; true hanging curve; throw to land at a time; dying swing; things grip a cable like birds | - |

## Rules learned
- **Design the cause, bake the effect.** The weight on the line tips the shop, the snap throws the pile up, the pile comes down on the owner. Cause and effect across a cut needs no transition.
- **Pull on something and what is tied to it must come closer.** My first last shot turned the wheel the wrong way. Turned round, he pulls and the owner's shop slides in: a better ending than the one I had drawn.
- **Stop adding, let it give.** About 25 things on the line; after that every "more" lets the line drop a step and tips the shop further, until it goes over its ledge.
- **Time has to tick.** Moons going over were pretty and nobody saw them. 1, 2, 3 MONTHS, one per swing of the dead line, everything else grey and still, then the snap.
- **Grey what has settled** (0.45 to 1 s after landing). It is the difference between a rich pile and a mess. Whatever passes behind the caption goes almost dark (`flock` in the reel file).
- **A small thing needs its sign inside.** A phone 90 pixels high is an empty box; with a filled handset on it, it is a call.
- **Start everything outside the picture.** The top edge is z = 9.6, not 7.6. At smaller camera sizes his shoulder sinks: carry lines on below it.
- **Pre-roll 0.8 s** (`PRE`) so a cable hangs still in the first frame. Turn `man()` on only after the pre-roll: before the cut he may be in close-up and would shove everything away.
- Limit falling speed with `maxv` 9 to 10. Faster looks violent and strobes.
- If a thing must do an exact squash or path, drive it (`w.pin`) and let the rest react. Slam before the word, spring back ON the word "resilient".
- Hard cuts between him close in daylight and wide in the dark set: he plays both people. `WIDES` in the reel file sets light, camera and ink from one list. Inside a long dark stretch his size changes on the jump cuts.
- `pinch()` and `outline_field()` read the camera: register every `cam()` before anything measures him.
- A stack is chaotic: rounding the winning take to four decimals lost it. The winners are stored in full in the bake file (`WON`); from a clean checkout the bakes come out identical. After changing words or sizes run it with `FRESH=1`, then check the landings.
- `cast` alone got two of three landings; the last tenths came from correcting each throw by its own error, which only works once the three no longer hit each other (own depth lanes).

## Tried and dropped
- 130 things in the pile, all white: a mess. Then 56, still too many (retention lane). Now 25.
- Three crescent moons for three months: see above.
- A counter ticking 1 to 17: flicker. The picture says 7 TO 17 TIMES on his words and the caption is muted.
- A camera whip from the pile to the head: things on his shoulders flew up through the picture. The shop going over its ledge clears the frame by itself, and is funnier.
- Nineteen letters through the slot at once: they jam into one white lump. Thirteen, fanned out.
- A heavy free block on the rubber call: it balanced on it instead of flattening it.
- Two calls riding over the wheel in the last shot: too fast to follow, and one thing too many.

## Thought about, not built
- Liquid rising in a head for "7 to 17 times" (seventeen calls can be counted, a level cannot); the cable draped over his hair (would read as a white outline round him); fracture along drawn cracks (links can tear with `tear=`, but nothing here needed it, so it is unproven); Blender for any of this (this solver was quick enough). Flocks, magnets and folding are not covered by this lane yet.

## What the checkers say about this reel
CHECKERS

## Needs from the engine
- `flow_meter.py`: do not count ink that changes on a clip boundary where the camera cuts too (it already skips those for the camera).
- `motion.lit()`: a way to switch the room light on the frame of a cut. The reel replaces `M.lit` itself for now.
- `flock()` shows its things to the meter as pen strokes when `Canvas.LOG` exists. Other lanes with their own drawing can do the same.
