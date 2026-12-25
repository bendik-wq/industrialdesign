# trenchcoat: three small shops in one long coat

Small shops with two legs that act (lit windows look, blinds are lids, no faces), a doorman of whom only one arm fits into the picture, and a tower of three that really keeps its balance under a cloth coat. First used in `reels_motion/r_too_small.py`.

```python
import trenchcoat as TC
P = TC.on(c, A)                                   # A: (source x, height above the table edge, 1) -> canvas. Everything is nailed to the real place by this one matrix
TC.shop(P, x, z, w, h, 'gable', look=(-.5, 0), T=T)                    # gable, step, flat, round, clinic; lean, sq, feet, arms, margin (share of the front that is green), glasses, tache
TC.glove(P, x, z, ang, curl=[...])                # fingertips at (x, z), lower side = the measure
tw = TC.Tower('name', t0, t1, hs, ws, X=[(t, x), ...], on=(0, t2, t3), coat=t4, kicks=[(t, joint, push)])
tw.draw(P, T, coat=0..1, hat_={}, arms={'l': (x, z), 'r': (x, z)}, own=fn)     # own(j, T): where shop j is while it still climbs
```

**Balance.** Three stacked pendulums. Each feels its own lean .17 s late and corrects too much; the upper ones push the lower ones; the feet run after the centre of mass. `kicks` = a landing, a hat, a fright. `LIM` = nobody leans further than this (keeps the hat out of a real face). **Coat.** 9 x 18 cloth points hung from the collar, kept outside the walls, lagging. Solved once (a few seconds), cached in `$LF/sims/tc_*`; the key holds all settings.
**Cost.** The ink of the whole reel is about 22 ms per draw at check size.

## Decisions in the reel
- Kind `live`: the running picture is the room, so his hair keeps its real edge. The phone re-frames when he moves (up to 270 source px in one take, although it is filed as a stand), so the reel has its own `view`: `platebuild.py track` ($LF/room/tk_*.npz, needed) locks the marble on the screen, and the table edge keeps its height through every cut.
- One scale: 260 source px = 1M. Notch at 5, ten-storey house 10, queue 1 to 4.85, tower 5.7. Margins 10 to 25 % are shares of the front. One coin = 100 grand.
- No rope. The arm itself is the barrier: it opens for ten millions at 3 s (rule), and for the coat at 71 s (payoff).
- Limbs have a dark core, or white lines vanish on his white jumper.
- The first frame is a jump; the last jump of the reel runs into it.

## Tried and dropped
Rope, shoes and trousers of the doorman (too many things beside the board). A palm-up "after you" (read as a knife). Smoke rings (read as the letter C). Awning under the moustache. A first balance that was only a hidden explosion under a clamp: it looked fine on stills and snapped from side to side in one frame. Print the largest step per frame of the top joint (now 40 source px at the very worst, 6 on average). Smoke out of the collar (dirt on the sleeve). A wild wobble: the hat ran over his eye.

## Looked up
- Delay is what makes balancing look alive, and too much delay makes it impossible: [stick balancing, review](https://math.uwaterloo.ca/~sacampbe/preprints/miltonetal09.pdf); switched control ends in limit cycles: [PMC3243384](https://pmc.ncbi.nlm.nih.gov/articles/PMC3243384). Read from search results, not in full.
- The gag is old and known, everybody sees through it except the doorman: [Two kids in a trenchcoat](https://knowyourmeme.com/memes/two-kids-in-a-trenchcoat). So the audience must see the climb first.
