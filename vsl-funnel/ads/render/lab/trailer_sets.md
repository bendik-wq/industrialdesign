# trailer_sets: dark rooms for a hard 16:9 intro

A door, a boardroom, a 0, 100%, two streets, a steel door: one light idea each, built in code (Blender Cycles on the processor, nothing in a .blend). `trailer_sets.py`. On twos: 24 fps numbers, only the even ones exist; door and table carry the numbers of the first film, all others count from 0.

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

# The sets of the longer intro
| set | drawings | what | a picture, 3 threads |
|---|---|---|---|
| `own` | 0-22 | "Own it." across a wet street of small shops that switch on towards us | 120 to 300 s |
| `zero` | 0-18 | a 0 as high as its hall, light grows behind and through it, one small man | 105 s |
| `hundred`, `hundred:two` | 0-18 | "100%", the lens runs along it from the 1 to the %; two = from the % back to the 1, light from the other side; folder `hundred_two`, only tested small | 50 s |
| `shops` | 0-14 | a shutter goes up, light, the lens flies back: one of a whole row | 80 to 110 s |
| `vault` | 0-10 | steel leaves slam open towards us (0 closed, 2, 4, 6 open, then still) | 50 to 65 s |
| `low` | 0-10 | the boardroom from close over the wood; only tested small | |

Mask of zero and hundred: R only the FRONT of the numerals (`stone`), so that pictures can run inside while the sides stay stone; G the man; B the wall of light.

- **The street** is one model: `Shop` takes the shop of `figures3d.py` (112 mm wide) 70 times larger and sets it up again and again as instances. Each has its own switch (object colour for the bulbs, own lamps), brick (alpha of the object colour), width, height, left or right. Lamps of a model grow with the square of the scale. Keys of a switch are `hold`, not a fade.
- The street in perspective with the word across it beats the row seen from the front: shops, reflections and town all run to the word.
- **Wet road**: puddle and dry stone must flow into each other (ramp .46 wide), hard borders look like brown plates on the water. Under big letters nearly all water (`puddle` .64), else they smear.
- **Town**: towers from 230 m away. At 95 m their windows are as large as those of the shops, and paper.
- **The hall**: walls nearly black (.034), light as a glow with a fall (`power`), not a lit wall: a rectangle of light makes a room of it. The 0 has a lamp of its own (light linking), so the man stays black before it. Nothing behind the holes of the numerals: pillars there look like mistakes.
- Blender sets a capital smaller than the font's numbers say: numerals are measured and scaled to their height.
- **Steel**: one cold lamp from each side; a warm one turns it into brass.
- After a long run compare the brightness of neighbours: in the steel door one picture of six had its mirror lights wrong (Blender keeps the scene between pictures; switched off there). Rendered alone it was right.
