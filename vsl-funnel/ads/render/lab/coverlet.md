# coverlet: a cloth whose length is a number

Real cloth, computed, whose length is given as a share of the sleeper it has to cover. 0.6 leaves his feet out, 1.0 covers him until he moves, 1.5 tucks in. The pen draws it: hem, one stripe for every tenth, a round fold over each foot. First used in `reels_motion/r_two_sec.py` (bakes: `longform/sims/coverlet_two_sec.py`, things: `longform/sims/coverlet_parts.py`). Called coverlet because `reels_motion/cover.py` already exists.

```python
import coverlet as C
s = C.Sim(1.5, drag=.9, air=2.6, g=22.)                          # 1.5 = one and a half times the sleeper
s.run(2.5, body=lambda t: C.sleeper(breath(t)), each=lambda s, t: ..., name='cv_long')      # about 5 s of one core per second of film, 113 x 49 points
X = C.take('cv_long').at(t)
h, _ = C.head_items(mouth=.3, lid=(1, 1)); G.ink(c, C.bed_items() + h + C.feet_items(curl_l=.., curl_r=..) + [C.cloth_item(X, 1.5)])
```
| | |
|---|---|
| `Sim.hold(row, col, point, k)`, `free()` | hands: a fist that pulls it up, the hem that is tucked under |
| `sleeper(breath)`, `feet_pose()` | what it lies on. Feet for the cloth and feet for the pen come from the same numbers |
| `feet_items(curl_l, curl_r, fan, rub, lift)` | two big soles with ten toes that act |
| `head_items(lid, gaze, brow, browz, mouth, ...)` | the banker of giant_ink in bed: bowler (`hat_up` 0 = slipped over his eyes, 1 = it sits), thin curled moustache, monocle, all his face words |
| `moth_items(X)` | holes that lie in the cloth and go where it goes |
| `stripes(length)` | one line per tenth of the sleeper, counted from the hem: you see how long it is |

Drawing: about 60 to 150 ms a pose; a whole preview frame with the room .3 to 1 s on a free machine.

## What it took
- **One number, one body.** 1.0 is measured on him (chin, belly, tips of his toes). Then 0.6 and 1.5 are right by themselves and nobody has to explain them.
- **Paper white skin** (`SKIN`, `INK`): face, hands and feet are light with dark lines, moustache dark; nightshirt, bowler and bed dark with white lines. A black face with solid white eyes can be read as a racist caricature: never. It also makes the feet the first thing one sees.
- **Tinted paper.** The cloth is a dark green. Without that the bed is one black lump.
- **Stripes instead of shading.** They bend with every fold, never flicker (they are points of the cloth), and say "blanket" at 270 px.
- Pulling only the edge does not bare the feet: three rows have to be pulled (a fist takes the bulk).
- Lowered like a sheet when you make a bed (flat above him, the rest hanging in front), not dropped from the sky: otherwise it lies on the lens or piles up on the floor.
- **Down the drain:** points vanish by their distance *on the cloth* from the middle of the hem, so the drain eats it at one speed.
- **Knitting:** rows that do not exist yet wait on the needles; each one is let go when the cloth in front of it has moved on by one row. The last throw is a blend between two computed cloths, the hem last and in the highest arc.
- The room and the drawn bed have one camera: `zoom(T)` moves both, the room by the square root (it is further away).
- The empty studio exists only from the takes upstairs (`REF` on a studio frame, own folder with only these takes, `longform/sims/coverlet_stage.py` paints the carpet on under the bed where he was sitting). Two other places in the cut are only seen as the untouched picture.

## Three things taken from others
1. Many small steps with little work in each instead of few big ones: https://diglib.eg.org/items/322424d5-a24f-490a-a6bb-542233852032/full
2. Cloth moves on for three or four frames after the body has stopped: https://origin-www.lynda.com/3D-Animation-tutorials/Animating-hair-clothing/480958/2818071-4.html
3. Light cloth pushes air and settles late (`air`): https://www.lynda.com/3D-Animation-tutorials/Drag/677099/705208-4.html
Read from search extracts, not from the full pages.

## The reel
| words | picture |
|---|---|
| every deal ... two seconds to find out | BANK sleeps, the blanket is much too short, ten toes in the cold, a stop watch on a toe: red cross |
| net profit, EBITDA, free cash flow | his face |
| covers debt service | a blanket exactly as long as he is. He pulls it up to his nose: feet out |
| at least 1.5 times or more | the long one comes down over everything |
| they want monthly payments | the giant behind the real head opens one eye, a hand comes out: principal, interest |
| (because if) | closer: the hand shuts and goes home with the money, the eye falls shut. It also covers .7 s of the garage take in which an old burned-in title is still fading out |
| pay back the bank, every month | his face |
| the asset has the cash flow that can pay for itself | **the picture of the reel**: a little shop at the foot of the bed knits the blanket itself, throws it over his toes and jumps off the bed |
| we cannot afford to buy sh*t businesses | his face |
| going down the toilet | a blanket full of holes, a plug hole in the bed beside his feet |
| businesses that we need to save | the shop with plasters: two rows, then the wool runs out, the bank watches |
| non-profitable, non-cash-flowing | nothing on the needles, bare feet, he shivers |
| golden rule with debt acquisition | a tape measure on the mattress beside him: 1 at his soles, over the edge and on along the carpet to 1.5 |
| free cash flow covering debt service, 1.5 times | the long blanket lands, tucks itself in, green tick on the watch. Same camera as frame 1 |

## Tried and dropped
He turns over on his side (a dark heap, no feet to read): pulling it up to his nose says the same with two bare soles. Nailing the giant to the concrete wall of the garage takes: another place, no bed. A night cap with a big white moustache (Father Christmas, with or without the ball): now the bowler of the series, slipped over his eyes. Legs apart with things standing, running or draining between them (rude at first glance): both feet are together, everything else lies beside or in front of them. A tape that follows one leg. Holes as missing threads (square, ragged). Hands on his belly (they lay in front of his mouth).

`$LF` needs, in this order: `platebuild.py` in `$LF/alt`, `coverlet_stage.py`, `$BPY coverlet_parts.py`, `coverlet_two_sec.py`. `TALL` changes the stripes: run the last two again.
