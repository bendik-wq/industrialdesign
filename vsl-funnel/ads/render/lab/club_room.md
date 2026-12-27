# club_room: the study at night behind him

Two book-matched walnut panels one metre behind him; they part and show bookshelves, a black lamp, a cold city. One file, `club_room.py`; it replaces the picture `studio_room.py` + `studio_deep.room` gave. Camera as there.

```
python3 club_room.py paint                                 # veneer, city: 10 s. needs studio_tower.py (it paints the rooms behind the windows)
for l in panel_gloss panel_lamp lamp_on lamp_soft shelf_strip shelf_lamp shelf_soft; do THR=2 $BPY club_room.py blend $l .6 170; done      # 7 minutes in all
```
In Python: `P = club_room.room(state, cam, blur)` = linear BGR picture without him, W x H (OUT=2: 4K, about 2 s more). `cam` as in studio_deep (tx, tz, ty, dx, dy).

`state` (STATE holds the normal values, give only what differs): `X` half opening of the panels in metres (.003 shut, .460 open) | `strip` light under the shelves | `city`, `win` city, its lit windows | `lamp` | `soft` cold light from the window | `red` the oxblood light. For the shut red wall: `dict(X=.003, strip=0, city=0, lamp=0, soft=0, red=1)`. `blur` = pixels the panels travel while the shutter is open.

- The light stays in the room, the wood moves through it. Words: `project(P, mask, colour, state, cam)` throws a word on the walnut as light, its grain stands in the letters (SCAM.); `grain(X, cam)` is the wood alone, to set a word into it (DONE).
- `frame(...)` is only the test picture (him, desk). Its `desk()` holds the mirror: him about the table edge, the room lower because it stands farther back, gone after 250 px.

## For exact use in a compositor of your own (study.py)
**The red wall of frame 60.** `light({**STATE, 'lamp': 0., 'soft': 0., 'red': 1.}, cam)` is made for `red=1`; lower values make it dull, not dark (depth comes from the fall-off, which stays). Multiply it with the wood and nothing else:
- no neutralising factor on E in the red state. `(1.16, 1.02, .90)` in BGR is right for the lamp (it is the 15 % less saturation, `panels_at` here does the same itself: use one of the two) and wrong for red, it takes a tenth of the red away and adds blue.
- keep the sheen: `C = wood * E * (1 + .10 * rel[..., 1:])`; without lamp there is no `dirx` part and no `Gl`.
- do not darken the wall round the word (`dim`), or only a little (.15): the word lies on lit wood, that is what makes it light and not paint.
- `cam` with the picture's own `dy` (239 at frame 60): the pool hangs on the room, it is set for that shift. With another `dy` move it by changing `y + 120` in `light()`.
- his exposure .62, contact .12, wrap .10, rim 0.

**`project(P, mask, col, st, cam, power=.46, spill=.06)`**: P linear BGR picture of the wall without him; mask float 0..1 at output size, sharp (it softens the edge itself, 1.1 px); col = linear RGB, SCAM. of f60 is `(1., .030, .045)`; st needs only `X`; cam the same as for the wall. Order: wall, `project`, then lamp, then him. Inside the letter: `power * (.30 + .70 * grain)`: a third of the light ignores the wood, else thin strokes break on dark years. While the panels part, call it with the current X: `grain` is 0 in the gap, multiply the constant part with `grain > 0` too if the gap has to swallow the word.

**`grain(X, cam)`**: brightness of the wood round 1 at output size, 0 where no wood is, moves with the panels. For enamel set into the wood use it weakly: `body * (1 + .3 * (clip(grain, .45, 1.5) - 1))`, enamel is another material and hides the wood under it.

## How it is made
- **Veneer** is a log cut in numpy: distance to the heart gives the years, a slow change of depth gives the cathedral arches, dark late wood, smoky streaks, pores; leaves are neighbours from the same log, .6 mm apart, folded open like a book. The arch stands over his head.
- **Light on it** is real: Blender renders the lamp's two pools on a plain wall and its mirror image in the gloss; numpy multiplies with the wood. A sheen map lets neighbouring leaves answer differently to the same lamp.
- **Shelves and lamp** are Cycles with the true lens (f/2.1, focus on him). Books without titles, some in sets, some lying, a gap now and then. The lip of every board hides a thin lamp.
- **City**: three skylines in haze, near towers, rooms painted one by one, round disc of the lens. Nothing in it may be brighter than his forehead (`room` bends the peaks).

Soft dark bands down the wood read as a theatre curtain, most of all in red: what helped was years that arch, and thin sharp lines instead of soft ones.
