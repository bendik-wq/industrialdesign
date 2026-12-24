# REAL DOOR: a piece of the real, filmed wall is cut open and swings on hinges

`real_door.py` cuts any outline out of a wall that was filmed by hand in the street, gives the piece real thickness (plaster, grey block, plaster), hangs it on hinges and opens it, in full daylight. The windows, the stains and the light of the real house travel with the slab, real twigs stay in front of it, he stays in front of everything. Nothing glows, nothing is a computer house: the only drawn things are what is *behind* the wall.
First used in the reel `hundred` ("It is easier to borrow 100 million than 1 million", `reels_motion/r_hundred.py`).

## How it works
1. **The front is its own tracker.** The solve of the whole street is good for things near him and 20 to 70 px off on one house far away. So the corners of its windows are marked in six frames (`longform/sims/real_door_walls.py`), level and upright lines give the true shape of the front, and from then on the picture itself says where the camera stood in every single frame (`longform/sims/real_door_pose.py`): half a pixel of 960 in the middle, 2 at worst. Frames in which he hides the front are bridged with the turns of the solved street.
2. **One clean flat picture of the wall** (`longform/sims/real_door_flat.py`): 27 full-size frames laid flat on the plane, he is cut out, of all values per pixel the brighter middle wins, so the bare twigs of the tree drop out. What nobody ever saw is filled from the house itself: it is symmetric and its windows repeat. `bigger()` in the reel sets the same columns and rows once more, so one real front becomes one as large as the shot needs.
3. **Hole, rim, leaf.** `Door(wall, outline, hinge, d)` knows three things to draw, in this order: what is seen through the hole (`inside`, clipped to the outline, `room` = night with nothing in it), the cut edge of the wall (`rim`, only the sides the camera can see, never below the sill), and the slab (`leaf`: outside = the photo, edge = cut block, inside = photo or ink paper).
4. **Light.** A slab that turns gets a little darker and a little bluer (`LUM(normal, wall normal)`), 13 % when it stands at a right angle. That is all the shading there is. More looks like a computer.
5. **Real things in front.** `wall.twigs(outline)` compares every frame with the clean flat picture: what is darker than the clean wall is a twig, and that share of light is multiplied back over slab and hole. The tree of the real street stands in front of the drawn bank.
6. **`wall.moved(o, x, up, n, size)`** sets the same real wall up somewhere else, so the story can go on while he turns round in the street: the house stands above his head like a film set, on a base of its own plaster.

## How to use it
```
import real_door as RD
w = RD.Wall('tower'); w.twigs(outline_of_the_front)
g = RD.Door(w, [(u, v), ...], hinge='l', d=2.0)                              # units on the wall, anticlockwise from outside
with RD.front('tower'), w.on(c):                                             # the camera measured on that front (leave front() out for a wall near the solved street)
    with g.inside(c): g.room(c); ...draw anything...                         # w.at(u, v, -depth) is a point behind the wall
    g.rim(c); at = g.leaf(c, theta, outer=fn, inner=fn)                      # at(u, v, off) = a point on the moving slab: nail things to it
```
Order of work: outline and marks in `real_door_walls.py`, `real_door_pose.py NAME`, `real_door_flat.py NAME`, `real_door_flat.py show NAME OUT.jpg` (the outline must sit still on 12 frames), only then design. Run `solve.py` first. Bakes land in `$LF/sims/rd_*.npz`.

**Cost.** The wall faces themselves (rim, leaf, painted wall) take 40 to 60 ms of a 1080x1920 frame. A whole frame of this reel is 0.8 to 1.8 s: sky, his cut-out, figures, motion blur. Bakes, once: marks to pose a minute, flat picture about ten minutes on a busy machine.

## The reel in one paragraph
Behind the real white walls of a real street sits the bank. For 100 million the whole front of a house stands open, the banker steps aside and lifts his hat. For one million you get stuck in the flap. Why? A glass with 100 marks on it: QUOTA. One million is one mark, nobody gets a bonus for a line. Fifty thousand comes with tweezers and is not there. The wagon with the big one fills the glass to the brim, the glass becomes a floor, he walks across it to his bonus. So the gate opens again, with the small customer still hanging in it. He drops out, straightens his tie, shows one sheet of paper, stands where the big money stands. Then the street is a street again, a thin saw cut runs up the plaster, the wall gives way, and that is the first frame.

| s | what he says | picture |
|---|---|---|
| 0 | remember this, it is easier | **the front of a real house stands open**, banker lifts his hat, 100 slabs |
| 1.7 | for a bank, for a banker | his face |
| 5.4 | to give you 100 million than a million | the gate shuts; two legs kick in the flap |
| 9.1 | just think about it | the glass, a third full |
| 10.5 | quotas. | his face |
| 10.9 | they've got quotas to hit | the glass is full up to QUOTA, he cheers |
| 11.7 | every quarter, every year | his face |
| 15.1 | little banker minions, little targets | three full glasses; on "targets" they are empty again; the boss's hand hangs up BONUS |
| 20.7 | hey, hit these numbers | his face, he plays the boss |
| 21.5 | and you'll get a bonus | the envelope swings, three heads look up |
| 23.1 | how are these people gonna get their bonus | he reaches for the envelope, too far away |
| 27.3 | it's not by doing | his face |
| 28.6 | your little million dollar loan | he drops one slab: one line on the glass |
| 31.4 | your shitty | his face, he turns round |
| 31.8 | little fifty thousand | tweezers on a real white wall, a slip as thin as a hair |
| 33.0 | dollar loan | his face |
| 33.6 | multi-million dollar transactions | the wagon empties, the glass is exactly full on "target", he takes the bonus |
| 40.7 | so little business | his face |
| 42.0 | a lot of risk; big business, less risk | chain and two locks round the man in the flap; the gate opens with him on it |
| 45.5 | little money, hard to get | his face |
| 47.4 | big money, easy; just a matter of presenting it properly | the banker beckons, he drops out, tie, one sheet, hat |
| 51.9 | so let's remember this | his face |
| 55.5 | larger amounts, smaller amounts | a plain wall; a large saw cut, a small one inside it; the real wall swings open into second 0 |

**The scale is true.** The glass holds exactly 100 slabs, one slab = one million = one mark (8.5 px of the finished film). The load behind the gate is 4 x 25 = 100 slabs. The wagon is 10 x 10 = 100: 99 of them and the one that is already in the glass fill it. Fifty thousand is a twentieth of a slab: under half a pixel at that size, therefore the tweezers and the close-up. In the last shot the small outline is the large one divided by ten: a hundredth of its area.

## What I took from others
- **The cut goes through the windows, and they travel with the slab.** Richard Wilson, *Turning the Place Over*: an eight metre disc cut out of a real building in Liverpool turned in its own front. A cut that spares the windows looks like a door somebody built, a cut that ignores them looks like violence done to a real house. [biennial.com](https://www.biennial.com/?p=40652), [BLDGBLOG](https://bldgblog.com/2007/06/rotating-liverpool)
- **One rigid real front, one take, and the man in front of it does not flinch.** Buster Keaton, *Steamboat Bill, Jr.* Nobody in the shot comments on it, nothing crumbles, no dust cloud sells it. [Wikipedia](https://en.wikipedia.org/wiki/Steamboat_Bill,_Jr.)
- **Pin at the hole itself, and draw the rim.** Microsoft's notes on looking through holes in real walls: what gives it away is drift at the edge, so anchor on the edge, hide everything behind it, and give the hole a rim that covers the last pixel. [Looking through holes in your reality](https://developer.microsoft.com/windows/holographic/case_study_-_looking_through_holes_in_your_reality)

## Rules I learned on the way
- The slab must be cut *bigger* than feels right. A flap in a wall is a gimmick, a whole house front that stands open is a picture people send to each other.
- A hinge on the side he does not stand on, and the slab opening *towards* us: then the cut block edge runs up the frame, and that grey edge is what makes it real.
- No light effect on him, no glow (`M.FX = False`). In daylight one glowing thing turns the whole street into a screen.
- `blend_ink` figures are drawn without the bend of his lens, the pen with it. High above the picture that is 50 px, and people float. `lens()` in the reel moves a figure until its anchor is where the pen would put it, `grounded()` lets his lower shoe touch the line he stands on.
- Areas above the picture: let the colour reach a little over the soft edge (share 0), otherwise there is a dark seam. The marked edges of awnings are looked up again in every frame (`_measure`).
- A drawn thing never pops up inside a take. It stands there from the cut on, or it comes in with something that carries it.

## Tried and dropped
- Hinge on the right, hinge at the top, two wings, a hatch in the ceiling of an awning. All read as a lid or a shop shutter.
- The whole set flat on roofs on the right with a small flap: correct, and nobody would have stopped for it.
- Trusting the solve of the street for the house (see 1), and one flat picture without mending: the tree left dashes on the slab.
- Glow round the ink and its light on his face, as in the dark rooms: in the sun it looks like a screen.
- Cleaning a grey tree trunk beside his jaw out of the cut-out by colour: the rule bit into his cheek. Only the coloured signs are taken off (`scraps()`), never anything that could be skin.
- Five minions (too small), the envelope over the mouth of the glass (covers the mark that matters), the hand from above (the caption ran through it), the glass growing out of the ground (strobes).
- Starting at "It is easier": in that second his hair leaves the picture and the house is hidden. The reel starts half a second later at "remember this".

## Notes for whoever goes on
- The front is hidden by him for a moment in the first seconds; the pose there comes from the turns of the street. If you cut the take differently, look at the first ten frames at full size.
- His hair leaves the footage at 1.9, 5.3, 10.5 to 10.9, 11.8, 21.2, 33.0 to 33.6 and 46.5 to 47.1 s. In every one of these the reel is on his face, picture edge = frame edge. In a wide shot his hair needs at least 45 source px of air above it, below that the soft edge already looks flat. If you move a cut, check with `flat_top.py`, then with that number.
- Shops, signs and passers-by are never part of the show, and no name is written on a wall.
