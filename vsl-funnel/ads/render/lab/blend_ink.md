# blend_ink: build anything in Blender, the pen draws it

Real 3D geometry (Blender, by script) becomes marker lines with true hidden-line removal and dark paper faces, in the engine's own pen. Nothing is rendered by Blender: it hands over points, faces and motion, numpy/numba draws. Blender's Freestyle and Grease Pencil line art need seconds a frame and boil; this needs 5 to 40 ms and does not flicker.

| File | What |
|---|---|
| `blend_ink_make.py` | runs in `$BPY`: makers (box, prism, lathe, tube, skin, ball, text, sheet, cut, join, mod), physics (`physics()`, `solid()`), `key()`, `export(name)` -> `$LF/sims/bi_NAME.npz` (3 to 180 KB) |
| `blend_ink.py` | draws: `item`, `draw`, `crowd`, `aim`, `look`, `swap`, `along`, `window`, `pools`, `lamp` |
| `blend_ink_models.py`, `../longform/sims/blend_ink_maths.py` | about 30 finished models: clinic, garage, cafe, people sitting / standing / lying, rocking chair, three-storey house that opens, easel, brush, palm, deckchair, front door with knocker, machine that collapses |
| `../reels_motion/r_maths.py` | nine worked shots |

```python
# models.py, run with $BPY
from blend_ink_make import *
new(); w = box('wall', (4, .2, 3), (0, 0, 1.5)); cut(w, box('hole', (1, 1, 2), (0, 0, 1)))
box('door', (.96, .08, 1.96), (0, 0, 1), org=(-.5, 0, 0), col='g'); export('shop')
# in a shot
B.aim(c, (0, 0, 1.5), 14, up=.2, yaw=.3, z=4.6)                      # stand 14 units away, put that point 4.6 above the middle of the frame
B.draw(c, [B.item('shop', p=ease(t / .8), parts=dict(door=B.mat(rot=(0, 0, 1.2 * open_), piv=B.model('shop').piv[1])))])
```

## How it works (and why it is steady)
1. All items of one `draw` call go into one small depth buffer (a quarter of the frame, always the same size, so preview and final show the same lines).
2. **Edges are chained once, on the model.** Creases and borders are joined into long strokes where they go on straight. A stroke is the same stroke in every frame, with the same seed, so the hand never jumps.
3. Round things get their outline fresh each frame, interpolated inside the triangles (it glides), linked, started at the top left, smoothed.
4. Each stroke is tested against the depth buffer every 5 px. An edge also counts as visible when one of its own two faces is seen next to it: that removes the crumbs and dashes other line renderers show.
5. **Lines give way instead of piling up.** Every line knows the lines that run beside it. If a stronger one (outer profile first, then longest) is nearer than about 3 pen widths on screen, the weaker one gets thinner until it is gone. That is the whole level-of-detail system: no hairball, no popping, no thresholds to tune. `lod=` on a part makes its lines give way sooner.
6. Ink is painted as capsules straight into one layer (numba), pixels go to the stroke that covers them most. Same wobble, taper and boil as `Canvas.pen`.

## Techniques to reuse
- **`swap`: one thing becomes another.** Build both from the same named parts. The parts hang apart, each turns on its own axis and shows the other thing's part once it stands edge on, and they close up as something else. Clinic -> garage -> cafe in 2.3 s. 12 ms a frame.
- **`crowd`: 23,000 of anything**, near ones with doors and windows, then simple boxes, then a plus sign each. One continuous camera from one clinic to all of them. 30 to 37 ms.
- **Plain to planet**: give the instances their own matrices (`mats=`) and bend the ground (`planet()` in `r_maths.py`). Bend 0 is a field, 1 a globe. 31 ms.
- **`window`: the picture is a place.** Draw a real 3D scene inside a frame. From the front it is a flat drawing; when the camera moves, it turns out to be deep.
- **`along`**: a rope, pipe or knot along any curve. A tangle that pulls itself straight is one `lerp` between two curves.
- **Cutaway houses**: open the front with `parts`, numbers painted across the two doors open with them.
- **People from `skin()`**: 18 joints and radii, subdivided, only the outline drawn. They look hand-drawn, not like 3D.
- **Collapse**: build the thing out of parts that do not overlap, knock one foot out, then tip the hidden floor backwards so the rubbish falls behind what stays.
- **The room as panels** (`set_apart` in `r_maths.py`): the office photo is cut into about 40 panels, each with its true plane; they get a pen outline, turn edge on and leave. The last pillar lies down and is a minus sign.

## Learned the hard way
- Blender's `BOX` collision shape sits on the object's origin. If the pivot is not in the middle use `CONVEX_HULL`, or everything is thrown in the air. The same happens when two parts overlap by a hair: check before you bake.
- Round tubes need `crease` above 45 degrees or their sides are drawn as edges (the makers do it).
- A pull-back must move the camera's target late (`g = ((d - d0) / (d1 - d0)) ** 1.6`), or you fly through the ground.
- Pull-backs are exponential in distance. Linear looks like a rocket start.
- Dim whatever comes within about 60 units of a fast camera. Eight motion-blur samples show as eight thin lines otherwise.
- Fast camera moves need nothing extra: wobble and line choice stay put.
- Things that light up: draw them in a second `draw(key='lit')` with `wmin=6.5` and no fog, or they drown in the crowd.
- For windows and doors that sit on a wall leave 0.02 to 0.05 units of depth, more on big models.

## Tried and dropped
- Lines from depth and normal discontinuities (image-space edges): fast, but they crawl and have no beginning or end, so nothing can draw itself on.
- One global width limit by distance: far houses turned into grey noise. The "give way to the stronger neighbour" rule replaced it.
- Fixed line ranking on the model: the roof edge vanished whenever the wall edge below ranked higher. Strength is now measured in every view.
- Rooftop letters modelled in 3D: hollow, bloated type. The approved lettering on a drawn board reads better.
- The 150 green clinics scattered over the field: pretty, but you cannot see that it is 150 or that it is few. Ten streets of fifteen, then the pull-back.

## Needs from the engine
- `compose` measures motion on 1/8 size pictures and switches from 1 to 8 samples at a threshold. Sixteen samples (or samples spread by the size of the move) would remove the comb look in fast flights.
- `vert.capy`: a way for a shot to say "my drawing ends here" so the caption sits under it (now only `CAPY` with fixed seconds).
- `flow_meter` sees these strokes (draw() reports them), but not the photo panels at the end of `maths`.
