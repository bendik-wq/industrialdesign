# figures3d: the counter, the business, money over time

Three photographed-looking 3D shots on the black table of the studio reel (`studio.md`), one file: `figures3d.py`. Blender 5 as Python module (`$BPY`), Cycles on the processor. Lengths in metres, 50 mm lens, frame numbers = frame numbers of the reel, table = z 0.

```
. env.sh pro_impossible
python3 figures3d.py paint                                 # drum strip and the night room as pictures; needs $LF/tmp/room from studio_room.py
THR=4 nice $BPY figures3d.py render counter 129-181 1 16   # SHOT FRAMES SCALE SAMPLES; finished frames are skipped, FORCE=1 renders again, TAG=_s writes to a folder of its own (animatics)
python3 figures3d.py develop counter 129-181               # bloom, tone curve -> $LF/hero/counter/NNNNN.png, 16 bit
```

| shot | frames | what |
|---|---|---|
| `counter` | 129-181 | six drums lock on 140 144 150 159 166 174 (`LOCK`); camera slides from the first drums back until all six stand there |
| `counter_table` | 170-184, 184 holds | the standing counter for the stage camera, layer |
| `shop` | 694-738 | the shop model, slow glide closer |
| `shop_table` | one still | the lit shop on the stage table, right third, layer |
| `time` | 749-805 | a light for every year mark, one landing every five frames from 760 on (`LAND0`, `BEAT`) |

**Layers** (`*_table`): `NNNNN.png` = RGBA, premultiplied, display values: the figure and below it its mirror image in the lacquer (alpha .9 running out downwards, so it covers what the table showed there). `NNNNN_light.png` = additive: bloom and light on the table. Put down: `o = o * (1 - a) + rgb`, then `o += light * (1 - o)`. Stage camera of `studio_room.py`: eye 1.05 m, table .795 m, distance to the figure in `STAGE`.

## What makes it look photographed
- Real bevels on every edge, holes cut out of one plate (curve with holes, extruded, rounded), brushed metal = noise stretched 80 : 1 in bump and roughness plus anisotropy along the brush.
- One long lamp behind for the upper edges, one small one low in front: seen from slightly above, a front plate mirrors what lies low before it. A lamp high in front lights the mirror image instead of the thing. These lamps light the figure only (light linking), never the lacquer.
- Digits are emission times a lamp profile fixed in space: brightest in the middle of the window, dying towards its ends. Soft shutter curve; a hard shutter prints steps into square letters.
- Bricks are single bricks with worn edges, each its own colour; panes sit a hair crooked, so reflections break; paving slabs differ in height.
- The room behind is the painted city of the stage on a far plane, blurred by the lens itself.
- f/2.4 for the counter, f/3.2 for the shop, f/12 for the years: with more blur the shop at the end of the row is only a lamp.

## Speed
Still parts are joined into one mesh, no light tree, one diffuse bounce, 16 samples, OpenImageDenoise. Fine ticks and a camera that travels do not go together: month marks became a grey band, so quarters, and a short shutter for `time`.
