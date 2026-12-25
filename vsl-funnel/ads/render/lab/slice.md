# SLICE: the running video is a pie

A round piece of the live picture lies on the table as a solid pie. Its top is the footage (room and light keep running), the rim a drawn crust, the inside green with coins. The knife goes through the real room: through the stool, through the window. Every wedge is a real solid that slides out, hangs on a fork, is bitten off, lands in a face and drops back into its gap, while its own piece of the room keeps running on top. He is never cut and never warped: he stands in front, whole.
First used in `../reels_motion/r_pie.py` ("Never give away a piece of the pie").

## How it works (`slice.py`)
1. **His room without him.** Live picture everywhere, the rebuilt plate only where he stands (plus 13 px, soft). The plate takes over the light of this very frame (a very soft ratio live / plate), so nothing pops when a wedge with "his" shadow side lifts off.
2. **The projection is the trick.** The top of the pie is drawn exactly as filmed (plan oblique: the top face keeps its true shape, the height goes straight down). So he and his room need no perspective change at all, and a cut still shows a true wall. Wedges in flight get real perspective from the same formula, so there is no jump when they leave.
3. **Only cuts that look down show the filling.** With this view a wall is visible under the piece that is *above* the gap. Choose the wedges left and right of him, not the one over his head. `a0` turns all cuts: here 10 degrees, so that they run through the stool and the window.
4. **The slab.** The top 40 px of every cut face take the colours of the real picture along the cut, 20 % darker. That thin strip is what makes the room thick.
5. **The untouched picture** is the source, not the one `matte.hair_gaps` has worked on (it colours the wall beside his hair: a grey ring). `install()` keeps it. Where a gap is behind him, `_him` cleans only that part of his edge.
6. **The close-ups are the original pixels**, one single `@shot` covers the whole reel and `SL.ON[0](T)` says when the picture is a pie. No fade-in at cuts.

```python
import slice as SL; SL.install(); PIE = SL.Pie(1080, 2830, 930, a0=.17, crust=(168, 192, 208))      # canvas px; the circle must lie inside his picture
PIE.dish(c); PIE.rest(c, [1, 1, 0, ...])                        # what is still there
PIE.piece(c, i, SL.G(d=, turn=, tilt=, k=), bite=.4)            # one wedge anywhere; pose_of() in the reel puts a point of it on a canvas pixel
m = SL.Man(c, x, y, half_head_px); m.pose(napkin=1, **m.hold(x, y, direction, side)); m.draw(only=...); SL.tool(c, 'fork', ...)
```
**The investor** (`../longform/sims/slice_cast.py`) sits on the rig of the banker from `giant_ink`: longer face, slick dark hair, thin moustache, monocle, napkin. Same pose words. Faces and hands of both men are light paper with black lines (`SKIN`, `INK`), suits dark with white lines, the napkin a tone darker than the face. Never fill a face dark with white eyes: on black that reads as a racist caricature. `$BPY slice_cast.py` once per LF.

**Cost.** Preview 0.4 to 0.9 s a frame, 1080x1920 about 2 s; fast frames are drawn eight times for motion blur.

## The reel
| s | what he says | picture |
|---|---|---|
| 0 | I prefer lending over investing | a slice of the real room (stool on it) is already on the fork; bite on "investing", gone on "investors" |
| 6.5 | you give up equity | the knife goes through the picture twice, on "equity" the slice leaves |
| 9.7 | diluting yourself | the third slice, with the window; mouth open, cut to his face |
| 11.3 | burdened by oversight | he leans over the rim, on "oversight" the glass is up: one huge eye |
| 14.7 | burdened by someone else's bullshit | three flags on toothpicks in the real wall, the last says MY IDEA |
| 17.4 | if you're looking to build a company | his face |
| 23.0 | they want money back, focusing on the money | he picks the coins out of the filling and holds one in front of his monocle |
| 29.7 | you might want to have fun | a candle; he blows it out; "who knows?": he shrugs |
| 31.4 | the reason why we like lending | his face |
| 35.0 | you don't have to dilute yourself | the slices come home one by one, the bank waits politely, hat in hand |
| 38.0 | a bank can just give you the money | over the edge of the picture, into **his own real hand**; the candle burns again and the bank looks the other way |
| 41.6 | interest, pay them back every month | one crumb into the hat, hat up, gone; next month again |
| 44.6 | at least you don't have someone | his face |
| 46.4 | who's taken a piece of the pie | he takes it, ties the napkin in the pause, dictates with a finger, red portion lines on "eaten" |
| 54.6 | pied | his own slice, in his own face. Silence. It drops back into its gap, a coin stays where the monocle was |
| 56.8 | the bank's not a manager | his face |
| 58.3 | the bank is your debt owner | crumb, hat, gone; fork and knife rise behind the pie: frame 1 |

One label (MY IDEA), no numbers. Nobody throws the pie: he does it to himself, that keeps him funny.

## What I looked up
- The first face of an oblique drawing keeps its true shape, only the receding ones are skewed: [LibreTexts, oblique projections](https://eng.libretexts.org/Courses/Illinois_Institute_of_Technology/Introduction_to_Engineering_Drawing_and_Design/03%3A_Module_C_-__Auxiliary_views_section_views_isometric_and_oblique_projections/3.04%3A_Oblique_projections). Turned so that the *top* is that face, the footage stays untouched.
- A slice sells the pie, not the whole pie: food photographers build the plate round the cut: [Two Loves Studio, pastry](https://twolovesstudio.com/blog/food-styling-tips-pastry/). Hence the filling in frame 1.
- By 1927 one pie in the face was already a stale gag and needed a reason: [The Battle of the Century](https://en.wikipedia.org/wiki/The_Battle_of_the_Century). Here the reason is his own word. (I found no source on the timing; the pause after the hit is judged by eye.)

## Tried and dropped
- Wedge over his head missing: black behind his hair and no filling to be seen.
- Dark crust: reads as a lace doily. The pale crust has the tone of his own real wall, with dark crimps.
- Filling that drips from the face: a necklace. Coins that stick: a joke.
- Fork holes in the bottom of the slice: a watermelon at phone size. It stays plain.
- The bank man walking on the rim, a tie round the pie, the pie cut by a knife that glints: one thing too many each.
- The hat held open while he waits: a mixing bowl. It is now the right way up until he collects.

## Traps
- `Room.pose` works on the plate with the added ceiling: add `room.EXT` when you warp `plate.png` yourself.
- The camera follows him in this shoot: his track is not constant, although it is filed as a stand.
