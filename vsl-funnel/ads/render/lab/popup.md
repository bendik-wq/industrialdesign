# popup: the real whiteboard is cut and folds out

The surface of a real board in the footage is cut along ink lines and stands up as a pop-up book: white side = the board itself with his real blue marker, back = dark paper with chalk. Real arm in front, real shadow of that arm on the paper. First used in `reels_motion/r_estate.py`.

Files: `lab/popup.py` (paper, light, hinges), `longform/sims/popup_estate.py` (what the reel bakes from its footage: empty board, his strokes, masks of writing that has to go), `lab/marker.py` (ink, wiping, where the board stands in every frame).

```python
KIT = popup.Kit(empty_board_picture, his_strokes)                 # paper is cut from the real board, drawn with his real pen
c = KIT.card(180, 200, seed); c.poly(outline); KIT.line(c, points) # front; line(chalk=True) for dark paper; c.shine(poly) = a window that is lit
S = popup.Scene(); S.hole(x0, y0, x1, y1)                          # the cut: a pale lip where the board is thick, dark behind it
S.put(c, O, U, V, order=)                                          # top left corner and two directions: every fold is a rigid turn round a hinge
S.live = (ratio, A); S.light(eye, board=...); S.draw(im, M, eye)   # im = float picture that already holds the real board
```
Units are pixels of the board in the reference frame, z comes towards us. `A(angle)` = direction of a leaf hinged on the board (0 flat, 90 ground, 180 up against the board).

## Why it looks as if somebody had cut the board
1. **The board stays the real picture.** Only shadow is added to it. Nothing that lies flat is redrawn.
2. **A shift lens.** The board stays where the camera saw it, everything that stands out of it is seen from a point of our own (higher up): you look down on a street although the real camera is dead level. Moving that point a little = parallax.
3. **Lamps read off the real eraser.** Its three places on the board show two low lamps, left and top right, and a lot of soft light. Shadow edges get wider with the distance.
4. **His shadow falls on the paper too**: live board divided by the empty board, small and soft.
5. Paper has a thickness (a second copy 4 px behind), and a bright side only where it faces the ceiling.

## The mechanisms (all exist in real books)
- **House**: 90 degree origamic architecture. Ground leaf hinged on the board, the front wall stays upright on a parallelogram, the roof is hinged on the slopes of the gable and swings back as the wall comes out. One movement raises everything.
- **The turn**: a page turn. The white ground leaf swings up, the house folds flat behind it; between its dark back and a second leaf underneath, the shop unfolds. White street, dark street, one motion, exact at every angle.
- **Timing**: `slap()` for a leaf thrown against the board (small dip, faster and faster, hits, bounces twice), `fold()` for things that jump up (gone at once, a little too far, soft settle). A fast leaf is laid in three strips so that its free end lags behind.
- The wave follows the real hand: each column turns 0.1 s after his hand has passed it.

## What a reel can do with it (from "estate")
- **Contact is the whole trick.** His pen presses the first house into the board, a paper strip in his fist pulls the turn, his eraser takes the word away, his pen points at letters he really wrote and they turn green, a shop hangs on the real marker by a wire (its front half is drawn over the marker with `c.front()`).
- **Let the footage choose the picture.** Print where his hand is (`hands_*.npz`), look at every eighth frame, then place the paper where he already reaches.
- **One long cut and a little sound from elsewhere**: when only his arm is in the frame, another moment of the same take can carry the last word (`HEAR` in the reel: which source frames are heard under the last piece).
- **Close-up**: raise `KIT.q` and draw the few cards again. The real marker ink holds up at eight times its size.
- **From one page to a globe**: every page keeps its distance and direction from the first page along the surface; only the curvature of the sheet changes, so the flat street of streets curls into a ball in one move (`globe1`).
- When the camera has cut off the top of his head, nothing lit may stand behind that edge: darken the things there, or let him sink out of the frame.

## Cost
Preview (540 x 960) 0.2 to 0.4 s a frame on a busy machine, final size about three times that. Cards are drawn once at the start (about 5 s).

## Taken from others
1. One sheet, one parallelogram, flat at 180 and at 0 degrees, standing at 90 (origamic architecture): https://en.wikipedia.org/wiki/Origamic_architecture and https://mitani.cs.tsukuba.ac.jp/dl/mitani_2004_cgi_oapoly.pdf
2. Every pop-up is two rigid pieces and their hinges, so check that it folds flat at both ends: https://www-ui.is.s.u-tokyo.ac.jp/~takeo/papers/okamura_smartgraphics2009_popup.pdf
3. Art on the front, plain paper on the back, and the shadow is the cut-out silhouette: https://github.com/mileson/chaojifeng-video-design/blob/main/styles/opuscar-paper-popup/STYLE.upstream.md

## Tried and dropped
Extruded houses with closed side walls (toy bricks). Slats that turn one by one (too small on a phone). Small ivy leaves with chalk veins (grey crumbs at phone size): few branches, big dark leaves. A pitched roof fixed at the front and at the back (would have to stretch while it folds).
