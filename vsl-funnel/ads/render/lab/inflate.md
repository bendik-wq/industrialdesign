# inflate: rubber with real air in it

Closed skins that blow up, push each other flat, press against real walls, get dented, are held by a real pipe, and let the air out again. One pen, dark paper. First used in `reels_motion/r_security.py` (bakes: `longform/sims/inflate_security.py`, places of the real things: `longform/sims/inflate_pipes.py`).

```python
import inflate as I
a = I.Air(g=10, sub=30, mu=.4)                                   # bake (stage units: x right, z up)
b = a.skin('bag', I.oval(0, 0, 2, 2, 80, 2.3), mass=1.6, soft=6e-4, limp=0, give=4e-4, bend=.15, neat=True)
a.wall((1, 0), -5.3)                                              # a real flat thing: n.x >= d. Change a.Wl[i][2] in each() and the wall moves
def each(a, t): a.blow('bag', .05 + .95 * t, 1.1); a.guide('bag', (0, 1), 1.5e-3)
a.run(3, each, 'if_bag', pre=2, rate=3)
k = I.take('if_bag'); q = k.at(t)['bag']; I.round_(q)             # play back: points, a smooth outline, k.press('bag', t) = how hard each point is pushed
```
| | |
|---|---|
| `blow(name, size, full)` | size of the skin, and air in it: 1 = a taut circle, .6 limp, more = tight |
| `guide`, `pull`, `solid` | the director's hand: middle of a body, one point, a thing nobody can push |
| `wear`, `baffles`, `tie`, `cord` | a skin round a limb; quilting; rods, straps and props; arms and legs |
| `keep` | a body that holds its form (head, helmet, a sign that is thrown) |

## What it took
- **Growing rubber may only pull, not push** (`limp=0`), with more air than it needs (`full` 1.6 falling to 1.1) and `rate=3`. Otherwise small cushions crumple into stars.
- **Softness must shrink with the size** (`give` about size to the 2.5), or little bags never fill.
- **Under hard pressure the two sides of a skin pass through each other.** Props inside did not help. `neat=True` looks after every step and lays a crossing skin out again as its own outer outline.
- Start a figure as a whole in the place where the scene begins. A ring dragged through cushions during the pre-roll knots them for the whole scene.
- Deep overlaps are pressed apart at a limited speed, never shot apart; only solid things act at once.

## So that cushions are not petals
All drawn on the finished bake (`r_security.py`: `laid`, `carried`, `square`, `stitched`), no new simulation:
- **A person first:** shoulders, tie, and two arms that stick out between the bags. This does most of the work. One bag lies in front of his chest, the ring round his head is only grey.
- **A word on three bags**, laid out once at a reference moment (`REF`) in the part of the skin that is inside the picture, then carried by it. It leans at most 17 degrees more than the whole figure, and leaves when the skin is squeezed or the picture goes close.
- Dashed seam all round, corners that stand out where nothing presses (pressure averaged over 15 frames, or they twitch), valves with caps on free edges, a strap with a buckle ACROSS a bag: petals only have lines that run outwards.

## Contact with the real place
- **Pillar:** its edge is measured in every frame and is the wall in the bake. He turns the phone, the pillar squeezes the bags.
- **Pipe:** the bag is drawn behind the pipe's own red pixels, its outline gives way there and swells on both sides, two lines close over the edges.
- **His hand:** the swing of the phone (camera solve) pushes on everything soft (`hand_moves`).
- The ceiling goes on above the picture in its own tone, with a soft shadow round the rubber.

## Taken from others
1. One pass, many small steps: https://diglib.eg.org/items/322424d5-a24f-490a-a6bb-542233852032/full
2. Seams are pulled tight, folds sit next to them: https://studios.disneyresearch.com/wp-content/uploads/2019/03/Designing-Inflatable-Structures.pdf
3. Strip out every movement that is not needed (Baymax): https://animationmagazine.net/2014/11/an-animated-marvel
Read from search extracts, not from the full pages.

## Tried and dropped
Rolls on top of each other (a burger). Two cushions over his head (two eyes). Two at the bottom (a behind). One armband growing seven times its size (chaos). Gloves, a tie and a form alone: seven cushions round a round face were still a flower.
