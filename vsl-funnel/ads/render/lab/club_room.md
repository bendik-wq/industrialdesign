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

## How it is made
- **Veneer** is a log cut in numpy: distance to the heart gives the years, a slow change of depth gives the cathedral arches, dark late wood, smoky streaks, pores; leaves are neighbours from the same log, .6 mm apart, folded open like a book. The arch stands over his head.
- **Light on it** is real: Blender renders the lamp's two pools on a plain wall and its mirror image in the gloss; numpy multiplies with the wood. A sheen map lets neighbouring leaves answer differently to the same lamp.
- **Shelves and lamp** are Cycles with the true lens (f/2.1, focus on him). Books without titles, some in sets, some lying, a gap now and then. The lip of every board hides a thin lamp.
- **City**: three skylines in haze, near towers, rooms painted one by one, round disc of the lens. Nothing in it may be brighter than his forehead (`room` bends the peaks).

Soft dark bands down the wood read as a theatre curtain, most of all in red: what helped was years that arch, and thin sharp lines instead of soft ones.
