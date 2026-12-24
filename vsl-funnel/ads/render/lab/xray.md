# xray: a lamp whose light shows what is inside a real building

The filmed place lies in dusk. A drawn lamp shines into it, and its light is the only daylight: inside the beam you see the untouched picture. Where the beam lands on a real wall, the wall turns to glass in a true circle, its real mortar joints light up at the rim, and behind it a drawn world is at work. Reel that uses all of it: `../reels_motion/r_fund_asset.py` ("The bank does not care about you").

Good for: what somebody looks at and what they ignore, "what is really inside", inspections, audits, due diligence, before and after an explanation.

## Three things stolen
1. **A lamp has no eyes, so the head leads** and the number of frames before the body follows is how hard it thinks; the cord (here: the name board) goes on moving after the stop: John Lasseter's notes on Luxo Jr., https://en.wikipedia.org/wiki/Luxo_Jr. , https://www.cs.umd.edu/class/fall2022/cmsc828X/LEC/3DAnimPrinciples.pdf
2. **The hole in the wall is made by the light, not by a mask of its own:** a game in which walls vanish where the torch shines, https://jonasmortensen.itch.io/oink/devlog/352582/how-we-did-the-holes
3. **One boat, cut in half, camera glides from room to room:** The Life Aquatic, https://en.wikipedia.org/wiki/The_Life_Aquatic_with_Steve_Zissou . And from finance the order in which money is paid out, called a waterfall: first the lender, then the owner, https://en.wikipedia.org/wiki/Debt_service_coverage_ratio

## A new place, in this order
**First ask whether the camera moves at all.** This footage was called handheld. Tracked points on fence and wall stay within half a pixel of 960 in all seven takes: the phone was propped up. `solve.py` finds nothing there. Instead:
1. Clean plate: median of 36 frames without him (exposure evened out per frame).
2. `../longform/sims/xray_alley.py`: one lens and three directions from 172 straight edges (0.49 px), scale from the concrete blocks (40 x 20 cm). It writes `world.npz`, `world.json`, `stage.json`, so `world.py`, `W.on(c)` and all other tools work unchanged. One set of axes for all takes, nothing can swim.
3. Unroll the wall once (`on`, `ray` in that file) and read the joints, the door, the edges off it.

With a camera that really moves, use `solve.py all` as usual; `xray.py` only needs `W`.

## What is in the box
```python
import xray as X;  X.install()                                       # needs @shot(dim=.7 to .8)
X.BEAMS = lambda T: [LAMP.beam(T)]                                    # where light falls. Room, glass and ink all read these functions, all are pure functions of T
X.GLASS = lambda T: outline                                           # the part of the place that can turn to glass (canvas px)
X.OPEN  = lambda T: X.ring(W, T, y, z, r)                             # how far it has opened: a circle on the real wall x = 3
X.CLEAR = lambda T: 1.                                                # 0 = in the light it is only a wall ("they don't know how to present it")
X.SELF  = lambda T: [(polygon, 0..1)]                                 # rooms that light up by themselves
X.behind(c, draw, W)                                                  # draw(c, T) paints the world behind the wall, in units of the place
with X.in_light(c): X.joints(c, W, y, z, r)                           # the real joints in chalk near the rim; col=GRN without in_light: they glow in the dark
```
| | |
|---|---|
| `Lamp(W, track, base=, sign=, col=)` | a jointed lamp clamped to a real post (two bones find their own bend), `base='left'` reaches in from the edge, `None` hangs on a cord. `beam(T)` comes from its real rim, `col(T)` is its verdict: white looks, red no, green yes. Nearer than about 45 degrees to the lens it is a face with one eye |
| `Track(start, keys, end, how)` | acting by springs: write down poses and seconds, weight and overshoot come by themselves, big moves gather first. `'cut'` puts it there. Worked out once, so every frame can be drawn alone |
| `Section(W, corner)` | a flat cut through the building; also the view that `game_ink.figure` wants |
| `Stream(route, widths)` | a liquid that keeps its volume: runs faster where it is thin, has a round front (`where(t)`), flecks show the speed |

**Cost** (processor time, 1080x1920, cut-out not counted): 0.7 to 1.3 s a finished frame, 3 to 4 s while a lamp swings (24 pictures of motion blur). The inside of the wall is painted once a frame and kept.

## Rules that came out of it
- **The lamp is the actor, the wall is the answer.** Every sentence is one look: at him (nothing), at the wall (everything), at you.
- **Contact opens the glass.** The rim touches the wall, then the circle grows from that spot.
- **Cut where the real thing has an edge.** The section starts exactly at the jamb where the real blocks begin, so the drawing ends on a real line, beside his head, not behind it.
- **A section that faces the lens.** The wall itself is seen at 25 to 40 degrees; a dollhouse in its plane has floors that climb at 50 degrees and nobody can read it.
- **It reads like an income statement**, top to bottom: revenue, history, staff, tax, the bank's cup, profit. The cup is filled first and is not tiny. People who do deals see at once whether you know that.
- Label the empty vessels first, then let the money come. While it runs nobody reads.
- The framing belongs to the place (`fixed_view` in the reel): over his jump cuts the wall stands still and only he jumps. It is also how his hand is kept out of the picture: `hands_*.npz` says when and where it comes in.
- Chalk is laid over a bright stone (real transparency). Mixed into dark first it looks like dirt.
- **His face alone every 5 to 8 seconds**, in full daylight, one second is enough. Cut in on the first word of the sentence that matters ("the asset"), cut out on the next one; the lamp takes up its new pose while nobody sees it.
- **Things that circle him** (the sharks, `swim` and `fin` in the reel): a flat ring in picture space round his shoulders. The front half is drawn with `c.front()` and stays below his chin, the back half runs behind his head. Change from back to front outside the frame, or where the fin does not touch his outline, and it never pops. Head-on a fin is thin, its tip trails, a dark patch with two ripples is all the water it needs.
- A word on a vessel stands lower than the lowest level it will ever have, otherwise the surface crosses it out.
- `spill`: the engine lights the room from every bright drawing. A big red bulb paints the wall pink; .42 of it is enough.

## Tried and dropped
- `solve.py` on this footage: nothing to solve, see above.
- Rooms with real depth: from a low lens every back edge crosses the people and the labels. Flat sections, like an architect's.
- Two columns of rooms: half of them behind his head.
- The four lenders on four arms from the left: a heap. Two reach in, one peeks over the roof.
- The bank's name on the shade: unreadable as soon as it turns. A board that hangs from the arm is always upright and swings a beat late.
- Small fins high up in the dark that turn into lamps: too small, too much black, nobody saw that it was the same thing. Now they are big, close and all round him, they dive, and the stage lights drop from above.
- Turned-out pockets for "no money", coins for sparkle.
- Depending on the camera's follow in close framings (`vert.view` follows his head): the wall slid under the ink.

## What the engine could take over
A framing given as "source pixel at the left edge" that stays over jump cuts. `lit()` with hard cuts. The daylight picture as `ctx['day']` for hooks (here it is asked for a second time).
