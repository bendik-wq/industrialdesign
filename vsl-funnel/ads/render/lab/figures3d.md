# figures3d: the counter and the business

Photographed-looking 3D pictures for the study reel (`club_room.md`, `study.md`), one file: `figures3d.py`. Blender 5 as Python module (`$BPY`), Cycles on the processor. Metres, 50 mm lens, frame numbers = frame numbers of the reel, desk = z 0. The older set (green counter with panes, lights on a scale of years, night lacquer) is in git before this version.

```
. env.sh pro_impossible
python3 figures3d.py paint                                 # wheels, desk grain, the study as the picture behind; needs club_room.py paint + blend
THR=4 nice $BPY figures3d.py render counter 135-178 2 8    # SHOT FRAMES SCALE SAMPLES; finished frames are skipped, FORCE=1 renders again, TAG=_x writes to a folder of its own
python3 figures3d.py develop counter 135-178               # steady(), desk, tone -> 4K pictures: $LF/hero4k/counter/NNNNN.jpg, smaller ones: $LF/hero/counter/NNNNN.png
```

| shot | frames | what |
|---|---|---|
| `counter` | 135-178, then stands | six enamel wheels in blackened steel stop on 140 144 150 159 166 174 (`LOCK`), each on a solid black bar, as in a file with a blacked-out figure ($ and six bars, no figure to read); camera level, even in the logarithm of the distance (`CAM`), the row stands at y 860 by lens shift |
| `shop_g` `shop_u` `shop_n` | 684 each | the shop front from the street, one light a picture: the shop, the window upstairs, the street |
| `shop_door` | develop 684-732 | `n + u + g x shop`, dark from 712 to 721, the picture grows 1.5 % until 721 (`door`, `DOOR`). Renders nothing, needs the three above |
| `shop_table` | 690 | the unlit model on the desk before him, right third: RGBA + `_light` |

**Layer** (`shop_table`): `NNNNN.png` premultiplied, display values, model and below it its mirror image (gone after 250 px); `_light` additive. `o = o * (1 - a) + rgb`, `o += light * (1 - o)`.

## What makes it look photographed
- Polished edges are not a second part: where the surface turns away from the front the blackening is worn off (shader by normal). Brushing = noise stretched 100 : 1 in the bump plus anisotropy.
- One lamp front left draws a streak along the brushing; a weak wide one wanders over the plate while the camera goes back; a cold line on the upper edge. They light the counter only.
- Wheels: two rings of print. While it runs a ring full of figures (no 1: it reads even as a streak), for the last 3.4 frames the ring where the bar stands alone (70 % of the figure height, width of a figure, edges waver like ink, duller than the enamel); swapped while everything is a blur.
- Lamp on the counter: the brushing runs from side to side, so a lamp draws a soft upright band on it (`Tangent` = z). One lamp lights only the plate (`only='plate'`) and is moved so that its band goes once from right to left, 133-179 (`SWEEP` = its strength); it ends on the left, the right side is dark.
- The street: pendant lamps with their own pools instead of one flat ceiling light, labels and lids, f/26 so that the inside is a touch softer than the front, wet asphalt (ripples long from side to side draw every light upright, stones and dried patches break it; three small lamps light only the road, because the mirror image of the real ones lies below the picture), mortar nearly flush with the brick. Two upstairs rooms need a wall between them, else the second window glows too.
- Boxes that share a volume and a face turn black at the overlap: window sashes butt, they do not cross.
- Indirect light clamped to .25 in the counter: the desk's light on dark steel made the denoiser draw wrinkles.

## Crawling
`steady()` (inside `develop`) lays two neighbours on each side over the frame, moved along the optical flow, and mixes them in where they agree. Develop only when the neighbours exist.
- Counter in 4K: 6 samples are enough (what crawls on the steel after the motion is taken out stays under 1 of 255), about 135 s a frame with 2 threads. The brushing stands in the colour of the steel as well, not only in its bump: else the denoiser irons it flat. 179-181 are links to 178. Raw pictures are gone, `counter` has to be rendered again for a new development; those of the shop are kept (`shop_g`, `shop_u`, `shop_n`).
