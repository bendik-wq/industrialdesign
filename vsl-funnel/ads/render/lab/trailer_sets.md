# trailer_sets: a door and a boardroom for a hard 16:9 intro

Two dark rooms, one light idea each, built in code (Blender Cycles on the processor, nothing in a .blend). `trailer_sets.py`. On twos: 24 fps numbers of the film, only the even ones exist.

```
. env.sh yt_intro
python3 trailer_sets.py prep                               # once: the body in its pose (needs sims/shadow_people.npz), the contract (contract3d.py tex)
THR=2 nice $BPY trailer_sets.py render door 0-23 1 24      # 0-23     about 90 s a picture, 2 threads
THR=2 nice $BPY trailer_sets.py render table 48-71 1 24    # 48-71    190 to 280 s a picture; finished pictures are skipped, FORCE=1 renders again, TAG=_x own folder
python3 trailer_sets.py finish door ; python3 trailer_sets.py finish table
```
Other words: `TEXT_='Sell one.' ... render table:sell` (`FACE_BLACK` = another font, `KERN` = room before a full stop).

| file in `$LF/sets/door`, `$LF/sets/table` | |
|---|---|
| `NNNNN.png` | 8 bit, dithered, soft shoulder, no grain, no glow, no grade |
| `exr/NNNNN.exr` | the same linear, half float: grade from this one, the light goes up to about 10 |
| `mask/NNNNN.png` | R letters (without their reflection), G man, B contract; edges with motion blur and focus |

## door, 0-23
Crack of light on 0, a slice on 2, nearly open on 4, open on 6 (`swing`), then dead still, only a small push goes on. Room for type: x 640 to 1490, y 80 to 850 of 1920 x 1080 beside his head, x 440 to 1490 above it. No face is seen.
- **The man** (`tailor`) is cut at the chest by the picture: he stands 2 m from the lens, the door 11 m. Whole figure, hands, legs and gaps between arm and body made a dummy of him; head, neck, collar and shoulder are enough. Suit = one clean outline from collar to sleeve, the armhole is a seam in it, not a second part; shallow breaks in the sleeve, more than a millimetre or two reads as lumps.
- **The hair** (`hair`): 26 000 single curves on our own body's head, short at the sides, parted, 3.5 per cent do not obey and break the outline. This does more for a silhouette than anything else. Ears are drawn out 8 mm, the head is turned 8 degrees, the place of the camera adds about 11.
- **Light**: nearly black man, two small cool lamps from behind draw ear, neck and shoulder. Behind the door is fog with a middle and a fall towards the edges, and the ground out there drowns in the same fog: an even bright wall looks like a white rectangle, a ground with a horizon like a studio. Fog clouds under 2 per cent: words stand on it.
- The leaves swing away from us and vanish behind the frame (116 degrees); at 104 their edge and bar stand in the light as clutter.
- `rays`: light in the air, drawn out from the opening after the render. More than this and black turns grey.

## table, 48-71
Push: 3.4 m in the first eight drawings, 36 per cent of it in the first, then nearly still (`cam`). A long T of walnut, the word stands as solid blocks on its short arm, on a low black step, so that the y can hang down and touch the table: letters and reflection meet there.
- Camera 1.6 m, chairs with low backs (1.08 m): with high backs they cover the ends of the word.
- Faces glow a little (.56) and get a lamp of their own from above, sides do not glow: with glow all round the letters look like foam.
- The cone of light is a volume that only glows. No surface may poke into it (the pen did and turned into a white bar).
- Full stop: moved off the e by hand, in depth the e would lean on it.
