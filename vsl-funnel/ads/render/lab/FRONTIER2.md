# Frontier, round two (23 Dec 2026)

Three research lanes: studios and artists, papers and tools, viewers. (R) = page opened and read, (X) = only a search extract was readable from here, "tested" = we tried it ourselves. Nothing here is from memory.

## Built this round
| Technique | Where |
|---|---|
| Ink nailed to a real, moving place (3D camera solve that ignores him) | `reels_motion/solve.py`, `world.py` |
| Any room as a set, rebuilt empty from the footage | `reels_motion/platebuild.py`, `longform/stage.py` |
| The real place traces its own edges; ink slips behind real things | `place.py` (from `proto/lines3d.py`, `fuse2.py`) |
| One drawing, two pictures | `twoview.py` |
| One new technique per reel: a giant behind real roofs, 500 attempts at once, clothes without a body, a wall that wakes up, a paper flood, a climber on real walls, impossible objects, a chain reaction over fourteen sizes, shadow people, an x-ray of a real building, metronomes that fall out of step | `*_ink.py` and friends, one `.md` each |

## Next to build, best first
1. **The clutter confesses** (our own idea). Every drawing the film uses drops into one dim heap. On the last line a lamp comes on: the heap's shadow on the wall is one clean picture, the film's point. Dark-filled cards, simulated annealing on place and turn. Tested in 2D: 28 props covered 99.4% of a figure; stacking untested. Relatives: a sculpture grown from used frames ("Tender", 2026, directorsnotes.com (X)), a portrait cast by six months of rubbish (imageobjecttext.com (X)).
2. **The wall folds, the sentence changes.** A real wall creases like paper: "THE OWNER IS RETIRED" becomes "TIRED". Hinge the rebuilt plate behind his cut-out, fold a strip back, slide the right side in, shade the crease. One line of text only: what stands above or below the strip loses letters too (tested). After Beck's "Girl" (X).
3. **A drawn rope drags the real chair.** Cut a real object out over the rebuilt room, move the object first, then fit the rope to it, rope 2 to 3 frames late. Never turn the object past the side that was filmed. After "Roger Rabbit" (X).
4. **The tangle's shadow is the picture.** A crumpled line in the air, a perfect picture on the wall: slide each picture point toward the lamp by a smooth random amount. 7 gentle bends read as wire, 16 deep ones as scribble (tested). After Larry Kagan (X).
5. **Scraps that click.** Loose strokes on real walls lock into one picture at one camera position, then break apart. Needs 30 cm of camera travel to split visibly. After OK Go (R).
6. **Time left standing.** A walk stays behind as faint figures, a slit of light replays it. 16% white plus one bright is clean, all white is a hairball (tested). After "Katachi" and "toki" (X).
7. **The house falls around the speaker.** Keaton's falling front, the window drops over him. Let it fall away from the lens, toward the lens it sweeps his face (tested). (R)
8. **Five strokes finish a real shadow.** A real mug's shadow plus five strokes is a creature. After Vincent Bal; ShadowDraw, CVPR 2026 (X).
9. **The line machine that walks.** Jansen's linkage on the real street, body driven by the planted foot. (R)

## Rules to keep
- Contact: drawing on drawing may squash; drawing on a real thing gets real behaviour and a soft contact shadow, a little haze, the camera's own motion blur (R, X).
- Weight: big means slow. Time stretches with the square root of size: a 20 m giant moves about 3.3 times slower than a man (our sum); film robots of 75 m ran at one sixth of human speed (X).
- Timing: move the position every frame, the pose may change every second frame, or tracked figures strobe (X). A hold is six frames at least; four looks like a mistake (X).

## What holds people (vertical, 60 to 90 s)
Measured: about 60% of brand Reel views skip inside 3 s (9.8M Reels); 60 to 89 s costs no reach against the account's own average, 180 s halves it (2.7M Reels); somebody speaking inside 3 s: +25% still there at 10 s; text over a talking person: 5 to 6% fewer; slower videos held 8% better at 30 s (10,110 brand Reels). All (X), all correlations.
Stated by the platform: sends matter most for reaching people who do not follow; since 2 December 2026 undisclosed realistic AI effects can be kept out of recommendations, hand-drawn looks are exempt. Our style is drawn on real footage: it is on the right side of that line, keep it there.
No good evidence, although everybody repeats it: something new every 2 to 3 seconds; word-by-word captions; loops lifting long reels (measured only up to 7 s, for longer ones treat the loop as polish); "85% watch without sound" (2016 number).

## Looked at, not worth it here
See the last lines of `proto/README.md` (licences, weights only on huggingface, or far too slow without a graphics card).
