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
| `time` | 749-805 | nine lights leave the door and land on nine year marks (`LAND`: 762 ... 793, the beat quickens from five frames to three); the last one lands large before the lens, the lacquer shines green |

**Layers** (`*_table`): `NNNNN.png` = RGBA, premultiplied, display values: the figure and below it its mirror image in the lacquer (alpha .9 running out downwards, so it covers what the table showed there). `NNNNN_light.png` = additive: bloom and light on the table. Put down: `o = o * (1 - a) + rgb`, then `o += light * (1 - o)`. Where the picture stands still, the frame numbers after it are links to the last one (counter 185-210 -> 184, shop 662-706 -> 690). Stage camera of `studio_room.py`: eye 1.05 m, table .795 m, distance to the figure in `STAGE`.

## What makes it look photographed
- Real bevels on every edge, holes cut out of one plate (curve with holes, extruded, rounded), brushed metal = noise stretched 80 : 1 in bump and roughness plus anisotropy along the brush.
- One long lamp behind for the upper edges, one small one low in front: seen from slightly above, a front plate mirrors what lies low before it. A lamp high in front lights the mirror image instead of the thing. These lamps light the figure only (light linking), never the lacquer.
- Digits are emission times a lamp profile fixed in space: brightest in the middle of the window, dying towards its ends. Soft shutter curve; a hard shutter prints steps into square letters. A drum has two rings of print: full of digits while it runs (no 1: so narrow that it reads even as a streak), and one with a wide blank and the dot for the last 3.4 frames; they are swapped while everything is a blur.
- Bricks are single bricks with worn edges, each its own colour; panes sit a hair crooked, so reflections break; paving slabs differ in height.
- The room behind is the painted city of the stage on a far plane, blurred by the lens itself.
- f/2.4 for the counter, f/3.2 for the shop, f/15 closing to f/34 for the years: with more blur the shop at the end of the row is only a lamp.
- The lights of `time` are glass beads: hot core, coloured body, clear skin. As plain glowing balls they are flat discs as soon as one comes near.

## Crawling
At 16 samples the denoiser guesses fine brick a little differently in every frame. `steady()` (runs inside `develop`) lays two neighbours on each side over the frame, moved along the optical flow, and mixes them in only where they agree. Measured on shop 712-719 as what is left between neighbours after the motion is taken out: on the brick 1.4 of 255 before, .5 after; no loss of detail seen at 200 %. Therefore render the handles too, and develop only when the neighbours exist.

## Speed
Still parts are joined into one mesh, no light tree, one diffuse bounce, 16 samples, OpenImageDenoise. Fine ticks and a camera that travels do not go together: month marks became a grey band, so quarters, and a short shutter for `time`.
