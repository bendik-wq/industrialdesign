# marker: his own marker strokes come alive

He draws on a real whiteboard. The strokes are lifted off the board pixel by pixel, the board is empty again, and the same ink lies down along any new line: a stick man looks up at the real hand that is drawing him. In daylight it *is* the marker (it multiplies with the board, so shadows and reflections fall on it), in the dark the same strokes are chalk. First used in `reels_motion/r_billy.py`.

Files: `lab/marker.py` (lifting, board, the man, his acting), `longform/sims/marker_billy.py` (what one reel bakes from its footage, copy it for the next board).

## Use it on another board
What goes in: `clean.mp4`, `px/` (cut-out), one frame in which the drawing is complete and he stands clear of it.
What comes out in `$LF/room/`: `board.npz` (where the board stands in every frame), `ink.npz` (the strokes), `writing.npz` (masks of writing that has to go), `plate.png` + `top.png` (the empty board, the wall above it).

```python
# once: python3 marker.py track 0/2 & python3 marker.py track 1/2; python3 marker.py join
ink, bare = K.lift(picture, dict(ring=[(2153, 1013), (1970, 1110), (2110, 1160)], eye=[(2239, 423)], name=('box', 2378, 214, 2712, 436)))      # a few points along each stroke, one point = a dot, a box = a word
B = K.Board(ink); B.own('ring eye', t0); B.foreign(mask, f0, f1)      # from t0 on these real strokes are gone from the footage; mask = K.writing(...) takes other writing away
B.put(c, 'ring', path=new_line)                                       # inside a @shot: the same ink along a new line, in pixels of the reference frame
```
The reference frame and the boxes that hold the board's frame are arguments of `track(ref=, rails=)`. The numbers in there belong to the board of "billy". "estate" shows the same room, but the board may stand a few pixels off: choose a reference frame in its own footage and print the errors that `track` reports (0.3 to 0.5 px of 4K is normal).

| | |
|---|---|
| `lift(im, guides)` | guides in pixels of the picture. `['dense', ...]` = the points are the line itself, for places where strokes run into each other |
| `B.put(c, stroke, path, w=, p0=, p1=, a=, green=, least=)` | p0..p1 draws a part of it, `least` = thinnest line on the finished 1080 picture (a real stroke is only 3 to 5 px wide there, Billy gets 7.5, the diagram 5.5: the ink is widened, its edge stays crisp), `green` turns blue ink into green ink by day and money green at night |
| `B.fill(c, polygon)` | bare board inside a shape: what lies behind it is hidden, like paper |
| `B.thing(c, 'eraser', x, y, angle)` | a real thing cut out with the shadow it throws |
| `Man(ink)`, `man.draw(B, c, **pose)` | nine strokes. With no pose at all he stands exactly as he was drawn (every line within a quarter pixel of 4K, measured), so nobody sees the moment he is taken over |
| `Act().go(t, d, ease, **pose)` | acting from pose to pose, a pure function of time |

## Why it looks real
1. **A ribbon, not a brush.** Every stroke keeps its own ink along and across the line: the thick start, the dry end, the wobble of his hand.
2. **Taken over without a seam.** The first pose is the drawing itself.
3. **The board wobbles when he writes on it** (up to 14 px of 4K). The ink is nailed to the board, not to the picture.
4. **He stays in front.** The cut-out hides the ink behind his hand and sleeve. That costs nothing and does more than anything else.
5. Two coats of ink are not darker than one: the darker of the two wins, they do not multiply.

## What makes a man of nine strokes think
- **The face slides in the head.** Two dots and a mouth moved as one piece turn the head. Nothing else is needed for left, right, up, down.
- **The smallest sign first.** Only the dots move, then the head, then a hand.
- **A look at us needs half a second at least**, with a blink in it, and it is best while something large happens next to him.
- **React too late.** The pen has struck past his chin and is gone, then he ducks.
- The smile goes slowly, over a second, while he reads his own name.
- Short shutter: thin lines vanish in motion blur when he runs (0.23 of a frame here).

## Traps, all of them met here
- **The cut-out is wrong next to a hand that writes.** It takes the bare board between fresh lines and the fist for a part of him, and it has a hole where the blue cap of his pen is. So `Board.room` first closes the outline of what is really him (skin, dark hair, shirt). Inside nothing is ever touched, outside the cut-out goes to zero.
- **Wipe a closed shape as a whole.** Between the lines of a head the soft edge of the ink stays, and he has two smiles.
- **Look at a figure large and alone, on a bare board, pose by pose.** In the small strips nobody saw that his feet went up instead of down through three rounds.
- Fast hands over a white board turn to fog on a dark set. See the next section, or leave him out of that scene.
- Two caption heights, chosen per shot. A connecting line through a caption reads as a mistake.

## Hands on a dark board
The blur of a fast hand has the bright board mixed into it. The clean board is tracked, so the mixture can be undone: `dark_hands` in `reels_motion/r_billy.py`, a hook on him, first scene only.
1. **Board first.** Clean plate in place, times the light of this moment (blurred ratio on sure board, so his shadow is in it). The metal rail may stand a pixel or three off: try the shifts, keep the best.
2. **How much hand?** Not a fixed distance: skin was 150 to 170 away from the board here, in shadow only 80. Project the pixel on the line from the board to the nearest solid skin. For shining finger tips and in front of the rail use warmth (red minus blue) instead.
3. **Colour:** (picture - (1 - a) * board) / a, kept near the local skin colour. The inside of hands and arms, face, hair and shirt stay as they are.
4. **Start from the picture as filmed.** The engine cleans his edge too (`clean_edge`). A board taken out twice leaves thin black lines. A test on frames saved before that step looked perfect and the real picture did not: always look at `vert.py hq` itself.
5. **A white pen on a white board is invisible to every cut-out.** `marker_billy.py pen` follows its blue cap and lets all frames vote on the direction. The barrel is then kept as filmed from the cap to the first finger.

Left over: where the pen whips round (about 0.5 s) it can be missing for a frame.

## Taken from others (read from search extracts, most pages are closed to this machine)
1. **A picture as ink along a backbone** (Hsu and Lee, *Drawing and Animation Using Skeletal Strokes*, SIGGRAPH 1994): https://history.siggraph.org/?p=119685
2. **The hand that draws is the second actor** (Osvaldo Cavandoli, *La Linea*): https://en.wikipedia.org/wiki/La_Linea_(TV_series)
3. **The pause between the look and the crash is the joke**, and its exact length matters (on Wile E. Coyote): https://boingboing.net/2010/03/25/the-other-side-of-ch.html

## Tried and dropped
Pulses running down the connecting lines (clutter). Two wheels for two jobs: he drew only one clock, so one clock between one note and fifty says "same amount of time" better. Legs dangling into frame one from above (they read as a pause sign). The full motion blur of the engine. Counting on the clean plate to erase ink: the live picture around the stroke is better, it already has his shadow in it.
