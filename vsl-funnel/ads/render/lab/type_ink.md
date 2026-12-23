# type_ink: words that act, drawings with feelings

Code: `type_ink.py` (library), `type_ink_read.py` (can it be read on a phone?), proof: `../reels_motion/r_hope_well.py` (13 pictures).

**The discovery.** The approved lettering is a font picture. Its skeleton is the path of the pen, and the distance from skeleton to edge is the pressure of the brush. Put the two together and every letter is 1 to 4 curves that redraw it so exactly that you cannot see the difference, but now the letter can bend, bow, stand up, walk, be pulled out into a thread. Style unchanged, nothing plastic.

## What is in the box
```python
import type_ink as ti
T = ti.Text("HOPE YOU'VE", 1.25)                       # size = cap height in units. T.w = width, T.span(j) = edges of word j
T.draw(c, (0, 0, 5), f=lambda l: dict(bend=.9, sq=1.1, R=rot(pitch=..), d=(0,0,1), k=.8, wk=1, p=1), seed=100)     # l = letter: i, ch, word, x, adv
T.draw(c, shape=ti.onpath(ti.Path(points), s0, up=..., loop=True))          # writing that runs along any 3D curve
```
Costs were measured at 1080x1920 while six other jobs shared the four cores; alone it is roughly half.

| Tool | What for | Cost a frame |
|---|---|---|
| `Text` | letters as strokes; `bend` = bows like a body, `sq` = squash with constant ink | 0.6 ms a letter |
| `onpath(Path)` | a sentence round him: behind his head at the top, in front of his chest below | 80 ms for 48 letters (the dear one: two path look-ups a letter) |
| `Thread`, `rewrite(c, A, B, u)` | sentence A runs out of its letters along one live line and writes B with the same ink | 11 ms |
| `pull(c, A, a, to)` | unravel a word toward a hand or hook; what just left still remembers its curls | 7 ms |
| `Surface(name, a, b)` | write on the real ceiling, pillar, floor. Names and points: `room.L_`. Follows the tracked shot and the orbit to the pixel | 0.9 ms a letter |
| `Blocks` | letters as drawn boxes, thin outline, hidden lines removed, dark paper | 7 ms a letter |
| `aitch` | the character: letter H. Uprights = eye stalks, crossbar = mouth. look, lid, brow, mouth, open_, bow, sq, lean, dist (walks), hands | 8 ms |
| `walker`, `doll` | any letter on legs; the cast: sender (`hair=2`, loose strand), owner (`hair=1, tie=True`, always on the phone), John (`tash=True`), Jill (`hair=3`); a hand set to `'ear'` keeps the phone on the head when it nods | 3 and 11 ms |
| `gait(dist, S, off)` | feet from distance travelled, so a planted foot never slides | 0 |
| `marker`, `strike`, `through` | the visible pen; `through` = one unbroken hand movement with speeds at the points (no dead stops between strikes) | 2 ms |
| `finger(T, i)` + `cord(...)` | his real fingertip in room units (4 thumb, 8 index), and a curly phone cord that starts in it; `pulse` runs along it when somebody speaks | 2 ms |
| `wire(c, path, tip, coil, pulse)` | a telephone line along any path that can grow, stop, run on and pull back; curly where you want it. The call: thumb, up the wall, along the floor, a person at every stop | 2 ms |
| `rimmed(draw)` | lettering with a dark edge, so it stays readable in front of other white lines (HOPE on the giant's feet) | draws twice |
| `front_blur(c, draw)` | motion blur for ink in FRONT of him (the engine only blurs what is behind him) | x14 on fast frames only |
| `caption_groups`, `captions` | plain captions, see below | 12 ms |

## Rules that came out of it
- **Find the actor in the words.** All five lines he quotes start with H (hope, hi, how, how, have). One letter carries the film. Look for that before drawing anything.
- **Feeling = 4 marks:** where the pupils look, the slope of the brows, the curve of the mouth, how tall it stands. Change the look first, the body 2 to 3 frames later. A blink on every change of thought.
- **Posture is the argument.** Polite words bow, honest words stand up from lying flat (`rot(pitch=1.5 -> 0)`, slightly too far and back). Nobody has to be told.
- Anticipation about 0.3 s, flight 0.36 s, landing `thud` (26 % flat, gone in 0.3 s). Letters of a word leave 1/40 s apart: that is the whole follow-through.
- **His own hands are the best props.** He mimes a phone for 20 seconds: a drawn cord from his real thumb to the owner is the picture people will talk about. He points: the line starts at the fingertip. He sweeps "forget it": the ring breaks where his hand is. Look at the hands first (`hands_*.npz`), then write the shot.
- **A row of the same people comes back.** John, Jimmy, Jill pop up in the call and stand there again thinking SELLING? each for himself. The second time nobody has to be introduced.
- People come up out of the floor line (`flow.only_above`), not out of nothing: gather way, a little too high, sit down, 0.42 s. The wrong ones drop through it.
- His real voice moves the mouth: `open_=.6 * flow.voice(T)` and the H says what he says.
- A word can turn over letter by letter and be another word if both have the same number of letters (LONG, MUCH). One tap of the H starts it.
- Colour as plot: white polite words, red strikes, and one green thing: the question. It hides, shrinks, waits on the empty tenth row, is asked.
- Writing on the ceiling must fit between v = -5 (far, just above the caption) and v = 4 (Instagram's top bar) on `ceiling_r`, about 12 room lengths wide.
- Ring text: up = outward in the plane of the hoop, so it is never mirrored; it is upside down in front, which reads as "it goes all the way round". Hold still on every phrase, move between them.
- **Cuts:** put camera and light changes on the clip cut (`cut()` in r_hope_well.py), and compare with the frame's own time, not the shutter's, or two pictures mix for one frame. With `lit()` there the dark set is simply there after a cut, no half-second of grey.

## Is it readable? (`python3 lab/type_ink_read.py hope_well`)
Lettering 34 to 72 pt on a phone (captions are 21), ring 31, ceiling rows and the three thought bubbles 17, contrast 17 to 18 : 1 in white, 8 : 1 for the ceiling rows (they are dimmed on purpose once the "?" is there), 5.4 : 1 for the red NO. "HOPE YOU'VE BEEN WELL" stands complete for 1.5 s and more, the question 2.6 s, "JUST ASK." (size 1.62, about 58 pt; the tool does not see threads, worked out by hand) 1.3 s. The ring never stands complete: three phrases, each held 0.4 to 1.0 s, and he says them.

## Captions
`vert.caption = ti.captions(vert)`. Same font, size, place. (1) Lines break on sense and on clip cuts, never leave "of", "well" or "stuff" alone: 92 lines became 74 in this reel. `keep=('see you later',)` protects phrases. (2) Words he has not said yet wait at 42 % and come up as he says them, white only. (3) Tighter shadow. (4) `notes=('John',)` crosses a word out in red when he drops it (off by default). (5) `ti.KEEP.append('you just feel bad')` in a reel file keeps a phrase on one line even across a breath. (6) Where the drawing says it word for word, `vert.MUTE` takes the caption out.

## Built, looked at, dropped
- Letters on legs with a long stride: the legs cross and P reads as B. Short steps, both legs of a P from its stem.
- Pulling the ring tight: it crossed his chin. The hoop is now lower in front than it is high at the back.
- A ring with more letters than room (they piled up), and the whole ring visible from the start (nothing left to happen).
- Ten giant ceiling rows: only "HOPE YOU" fitted and the far ones sat under the caption. And all nine at full white once the point is made: they go down to 42 %.
- The pen drawn at true speed while it writes JUST ASK.: a grey comb. Its body now follows the average of the ink over 0.18 s.
- Folding the question while the owner already walks in: two pictures at once. Fold first, then the sign.

Left out on paper, not tested: a hat in hand, sweat drops, a rubber stamp, speech bubbles, a face on the "?", a face on every letter. Each would be a second thing to look at.

## Needs from the engine
- `compose` should blur `later` (in front of him) with the same shutter; until then `front_blur`.
- `lit()` should know hard cuts: light changes on the same frame as `cam(..., d=0)`. My version is `lit` + `scene` in `r_hope_well.py`, ready to move to vert.py.
- `flow_meter.py` counts every hard cut as a POP and a CAMERA jump, so a reel with straight cuts scores 0 to 50 a shot. With the events on the cut frames taken out: envelope 85, sender 92, tiptoe 87, phone 89, map 100, clinic 93, conversation 100; ring 71 (one turning hoop is counted as six things), ceiling 73 (fast handwriting), question 64 and 78 (words standing up in 0.3 s), struck out 0 (it compares the pen's four strikes and loops with one smooth trip from A to B). I looked at those five frame by frame and left them.
- A caption should end at a clip cut when the next clip has no words for more than 0.1 s.
