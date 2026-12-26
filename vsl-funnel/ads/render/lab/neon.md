# neon: type and graphics of the studio look, drawn
`import neon as N`. Vectors (skia, half float, text by harfbuzz), so everything moves by fractions of a pixel and stays sharp at 1:1. Needs `pip install skia-python uharfbuzz fonttools`.

## Interface
Every piece is `fn(tau, dur, ...) -> dict(rgba, glow, light, z, box)`, float32, BGR, 1080 x 1920, display-referred 0..1:
- `rgba` premultiplied colour + alpha, with a soft shadow under it already in the alpha;
- `glow` light picture: lay it on with **screen** (`out + glow * (1 - out)`), it is already cut out where the letters stand, so their colours stay true;
- `light` 240 x 135 x 3, **linear** light (1 = full lamp) for shirt, shoulders, table. The glow alone already matches the stills; use the map for real relighting, not for a second haze;
- `z` 'back' or 'front'; `box` = (x0, y0, x1, y1), the only part where rgba is not empty.

`N.at(T, plan)`: plan = `[(t0, t1, name, args), ...]`, args a dict, a tuple, or `(tuple, dict)`; T in seconds; returns the layers that stand at T in the order of the plan. `N.comp(bg, layers)` lays them down for tests. `N.FPS` (24000/1001) sets how long "a frame" is.
```
P = [(0., 2.1, 'title', (('100% VENDOR FINANCE', 'IS IMPOSSIBLE'), dict(hot=1))),
     (2.1, 2.9, 'caption', dict(text='IT IS|A SCAM', key='A SCAM', tone='red', inn='mosaic')),
     (3., 5., 'terms', dict(head='My first ever deal', rows=[('100% vendor finance',), ('Cash straight away', 'SIX FIGURES')], lit=[(14, 1, 'green')]))]
```

## Pieces
| Call | What |
|---|---|
| `title(top, bottom, tone, hot=0/1, width=880, face, caps, sheen)` | two lines on one width; `hot` = which one is coloured. Long line white and small, key line big: `hot=1`. `sheen` = where the light that wanders over the letters starts (.25 with tone 'hot' = pink light in the middle) |
| `caption(text, tone, key, cap=84, face)` | `|` breaks the line, `key` alone takes the colour |
| `quiet(text, key)`, `hand(text)` | round sans in lower case; handwritten word |
| `stamp(text, width, tilt)` | word in a neon frame; big one: `width=960, inn='press', tilt=-4` |
| `marker(text, over)` | highlighter bar, dark letters, drawn from the left; `over` = handwritten word on it |
| `strike(w, cx, cy)` | a line through a word that stands in another layer |
| `card(label, value, sub, count=(a, b, frames), fmt)` | glass card with a number |
| `chart(pts, label, value, xl, yl, head)` | glass card, the line draws itself (monotone curve, never past a point) |
| `keys(labels, tones, lit)` | coloured keys; `lit=[(frame, number)]` leaves one on |
| `steps(rows, all)` | numbered lines on dark glass, rows = [(big words, frame, quiet words, frame)], the spoken one shines |
| `bar(p0, p1, a, b, parts)`, `toggle(text, flip)`, `search(text, type0, rate, send)` | progress bar, switch, typed text |
| `camera(x0, y0, x1, y1, start)` | corners and running timecode |
| `terms(rows, head, lit)` | dark screen behind him (z 'back'): room to near black, glass sheet with rows; `dark(d)` = only the dark |

Colours (`tone`): red (letters light to deep), hot (pure red, pink light wanders), green, yellow, blue, violet, mint, white. Faces: bold, black, slant, boldslant, quiet, hand.
Common arguments: `inn` smear 6, mosaic 6, drift 8, letters 9, press 5, fade 5, cut; `out` smear, mosaic, drift, fade 4, cut; `nin` / `nout` = other lengths in frames; `power` glow, `wide` haze radius, `spill` light map; `cx`, `cy`; `side` -1 / 1; `tilt`; `amp` float (0 = still). In the last frame of an entrance it is still unsharp, in the next one it stands: no overshoot, no bounce. Then 1.5 px of float and 1.5 % growth over its life.

## Measured on the stills, built in
- Title: 880 px wide, colour line about 96 px capitals, white about 49, gap 14; middle of the block at y = 1020. Captions 60 to 100 px, lines 7 to 15 % of the capitals apart. Letter gaps .10 of the capitals, word gap .5.
- Red from (233, 50, 68) to (198, 23, 42) with a 2 px lighter edge inside; the other red is flat (238, 4, 20) with a pink light in the middle. White is flat.
- Glow in linear light, share of the letters' own light by blur radius: 3.5 px .030, 9 px .022, 15 px .030, 29 px .052, 58 px .026; saturated colours up to 2.1 times that. Fits both title stills within a few of 255 out to about 90 px.
- Mosaic blocks 30, 20, 13, 8, 5, 3 px; the smear pulls every second thin row out to the left, as in the still with the comb edges. Order and speed of the motion are our reading: nobody has seen the reference move.
- Keys 235 x 126, radius 15, gap 20. Frame of the stamp 19 px. Bar 22 px with 7 px cuts, knob 46 px.

## Typeface
None of 76 free families came close enough (best overlap of the letter shapes: Saira 900 wide .87, Oxanium .90, Archivo .90, and those had to be stretched by 18 to 25 %), so `neon_font.py` draws our own: **Boardroom**, Bold and Black, upright and slanted (13 degrees), capitals, figures, % $ & and the usual signs. It is built from rules (stem .31 / .365 of the capitals, bar .25 / .31, corner .26 / .28, measured proportions), not traced; SIL OFL. Small letters show capitals. Quiet: Figtree 660. Hand: Annie Use Your Telescope, made 5 % bolder. Licences lie beside the files.

## Cost
35 to 110 ms a layer on one core at full size, 'press' about 200 ms during its five frames, `terms` about 140.
