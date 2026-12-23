# flow: transitions, camera, smoothness

## 1. The meter (`flow_meter.py`): run it on every reel before you call it done
```
. /tmp/claude-0/s/215722619794/scratchpad/lf/env.sh
nice python3 lab/flow_meter.py YOUR_REEL            # whole reel, 5 to 40 ms a frame, no footage needed
nice python3 lab/flow_meter.py YOUR_REEL 12.5 19 --png $LF/lab/x.png    # part of it, with graphs over time
```
It follows every pen stroke from frame to frame and prints the second, the place and the shot of each problem: POP (ink there or gone in one frame), JUMP, STUTTER, HARD START, DEAD STOP, FIGHT (three things travelling at once), STROBE (motion blur breaks into separate lines), DEAD HOLD, EMPTY (dark room, no drawing), CAMERA (tripod bump). `jerk x` = 1 is the smoothest possible move.

**Is it right?** I looked at 13 flagged moments in the approved film. 7 were real: a green funnel gone in one frame at 499.21, the text falling off a page at 506.80, a row of dominoes simply there at 42.67, a fallen card gone at 20.06, speech bubbles switching off at 40.58, a tap handle gone at 437.77, digits smeared into combs at 444.15. 6 were harmless (things coming in fast from the frame edge or from behind his shoulder, or two strokes mixed up). Filters for those went in afterwards and removed three; the rest can still turn up. So: look at the frame before you fix it.
Two more filters since then: ink stacked on itself counts once, and a shot that swaps cameras without moving the ink is no longer a camera bump. A set that spins edge-on still shows up as POP/JUMP/STROBE and is fine.
**How to read the score:** first run on the film: act_1 averaged 62, act_2 73, single shots 0 to 100. google_1000 went from 53 to 84 (part of that is the filters above, which were added on the way). Aim for 85+. A POP or JUMP is almost always a mistake (it found windows hidden by their own paper, a map that was gone while still in frame, and several drawings that ended with their shot). A HARD START is right when something is hit, a DEAD STOP when something lands: leave those if the picture explains them.
**Not covered:** `marks()` and custom drawing through `c._do` (only seen in the "calm" number), and whether the idea is any good.

Usual fixes: POP -> draw it (`p`), let it come from behind him, from the frame edge, or out of another drawing. Vanish -> write it off (`e` in words, `p0` in pen), shrink it into something, or have something cover it. STROBE -> `flow.shutter`. HARD START -> `flow.antic`.

## 2. The techniques (`flow.py`)
Cost: every one of them is far below the price of a frame (preview check: 3 to 18 ms a shot). A finished 1080x1920 frame of google_1000 took 0.6 to 1.0 s on the shared, busy machine, 0.8 to 1.5 s in the fastest flights with `shutter(3)`.

**An outline that unrolls into the next drawing: `Loop`, `become`.** An outline is kept as direction and length along the way instead of points, so in between it is a real line that opens at its start point, runs straight and closes again. Phone, pin, bar, card, handset, route: anything closed or open. `A = Loop(pin(4.1)); B = Loop(rect(9.4, 1.4, .7)); q = become(A, B, u, mid=11); path(loft(q, pos))`. u runs evenly in time (no ease on top), 0.6 to 0.85 s. `sym=False, whip=.3` makes it a thrown rope. `direct=True` skips the straight line: good for bar to handset, bad for box to box (it turns into an octagon: for rectangles just blend width, height and corner radius).
**One object carries everything.** One seed, one width, one colour for the hero line in every shot, and shots that touch (t1 of one = t0 of the next, the old one returns nothing after t1). Then there is no cut, no morph effect, only one thing that keeps changing its mind.
**Key the picture, not the camera: `aim`.** Say where on the screen a point must be, how far away, which angle; key the distance as a power (`zoomto`, or glide over log). Every frame of the flight is framed. One pin to a thousand and back is one number.
**Through a hole: two scales, one camera.** The clinic stands exactly on the line of sight through the hole of the pin, so true perspective keeps it inside the hole until the hole passes the lens. The clinic is drawn 8 times bigger and 8 times further away: the same picture, but the near plane is never a problem, and the flight can go on into its door for ever. `npath` cuts lines at the lens instead of smearing them. Let the paper of the thing you fly through fade in the last 3 units, or the room goes black for a frame.
**A whole set on the back of a wall: `set_turn`, `turned`.** Everything drawn inside `with turned(c, pivot, R)` turns as one piece, people and lettering too; R can also be `flat(k)`, which folds a set shut. The receptionist goes round, the boss comes round. `only_above(c, z)` lets people duck behind a counter.
**Letters that land as things.** The typed search term lets go of its letters and each one lands on the map as a pin (strokes from `type_ink.Text`, resampled to the pin outline while they fly).
**The camera on him.** `lift()` cranes his picture and the room with parallax (needs `rig()` at the top of the file); use it together with a drawn camera that rises, 1 to 1.5 units. `ride()` takes the drawings along when the camera goes in to his face. `hide_cuts()` as the last line of a reel file puts a small move, already running, over every jump cut that has none, in the direction his head changes size.
**A close-up in the middle of a drawn scene: `closeup(a, b, back)`** (needs `rig()`). The camera goes in to his face, the room lights up, he says the line, the camera comes out and the drawing is back. `with_him(c, T)` at the top of a shot lets its drawings pass overhead and return with the true move, whatever camera the shot uses. Best version: `through_the_pin`, where the door of the clinic grows round him and passes the lens, so the flight ends on his face. Rule in google_1000: he asks the questions close and in daylight, the drawings answer in the dark. Moves of 0.66 s or longer, otherwise it is a kick. Change shots while the drawing is out of sight.
**Nothing is ever empty.** Squeeze the next set into the frame that is still opening (`opening()` in the reel: `turned` with a stretched matrix), or let one part of the old picture become the first part of the new one: the face on the card becomes the lens of the search bar, the boss's head becomes the first name in the row.
**`clear_band(c, keep, T)`** lets whatever flies past melt away where the caption stands. **`tame(a, b, .33)`** takes a third of the green off the walls and leaves the ink alone (measured: 0.67 of the green on the room).
**Curves.** `glide` passes through poses without stopping (keys() stops at each one, which is what makes a flight look like a slide show). `land` for things that are carried, `antic` before anything heavy, `follow` for what hangs on something else, `toss` for throws.
**`shutter(3)`** under every `@shot` with fast ink: 24 pictures instead of 8 on the frames the engine blurs. Combs are gone at 1080x1920.
**His own voice in the picture: `voice(T, delay)`** is how loud he really is. Used as the wave in the cable while he says "get your calls recorded".

## 3. Learned on google_1000
- A drawing needs an exit as much as an entrance. Most of what the meter found were things that ended with their shot. Order matters: anything with paper covers what was drawn before it.
- The hero line may be on screen the whole time, so everything else can be white and quiet. Two greens in one picture and the eye asks which one counts.
- The gag needs its rests: 0.7 s of nothing on "And boom", then the wall takes a small step back before it swings.
- Pull back to a thousand in the first two seconds: motion in frame 2, the number readable from frame 0.
- Daylight returns with the last picture (`dim=.6`). It reads as the answer to the dark opening.

## Tried and dropped
- A line that draws a skyline at 1.3 units a frame: mud. Half the speed and a slightly raised camera made it a street.
- Ten results as a pile behind each other: unreadable. As a hand of cards it is "ten" at a glance.
- Coloured frames round every contact in the list: a flag. Grey frames, coloured content.
- Straight-line morph for boxes, phone cord in daylight during "it's a grind" (his face is better), a road-flat spreadsheet (starts upright now and tips back as it grows).

## Needs from the engine
- `draw()` could take the number of shutter pictures from the measured speed (it already knows `fast`); then `shutter` is not needed.
- `lit()` takes one `dim` per shot. A `dim` that may be a function of time would let the light follow a sentence.
- `vert.check` counts everything near the caption; it should ignore frames in which the drawing is flying past.
