# glass: the professional look, drawn

Real vector interface on real footage: near-black glass, hairlines, one level line, one type family (Archivo with its width axis), a room at night, hair cut out strand by strand. Worked example: `../reels_motion/r_five_to_ten.py`. No marker, no icons, no invented figures.

Needs `pip install skia-python uharfbuzz pymatting`. Font: `../../remotion/public/fonts/Archivo-var.ttf` (SIL OFL, licence beside it).

## How it plugs into the bench
The reel file replaces the engine's picture assembly: `M.compose = compose`, `V.MUTE.append((-9, 9999))` (own captions), one `@M.shot(0, END + 9, dim=1.)` that draws nothing (it makes the engine cut him out in every frame), own `V.view` / `V.viewr` / `M.VIEW` / `M.VIEWR`. `plan`, `still`, `strip`, `hq`, `clip`, `render`, `join` work as before. `stage.json` stays `"kind": "live"`; run `platebuild.py track` and `plate` first and put `kind` back to `live` afterwards (keep `ox`, `oy`).

Order in one frame: room, shadows and glass, a shade round him, him, falling light and black table edge, type, dither. Everything is float until the last line.

## Parts (sizes in final pixels, 1080 x 1920)
| Want | Call |
|---|---|
| a sheet to draw on | `l = G.Layer(k, y0, y1)`, draw on `l.cv`, `l.over(bg)`; k = 1 final, .5 preview |
| panel | `G.shadow(cv, x, y, w, h)` then `G.panel(cv, x, y, w, h, (top radius, bottom radius), .92, tint, tint_a)` |
| text | `G.write(cv, '$5M', x, baseline, 92, wght=650, wdth=100, track=-20, align='l', tab=True)`; key words 800 / 125 / -14 in capitals, running text 500 / 100 |
| level line | `G.level(cv, xs, ys, base)`: line, light under it where it leaves its base, dot at the right end. Rises: `G.swell(xs, centre, half width)` |
| goal | `G.target(cv, x0, x1, y, close)`: dashes; `close` 0 to 1 shuts the gaps until it is one line |
| moving part | `G.move(x, a)`: short start, long landing. `G.shutter(draw, k, moving, n)` averages n moments; n = pixels moved in half a frame / 3.5 or the digits show as steps |
| depth | transform the panel with `skia.Matrix().setPolyToPoly` to four projected corners: same drawing, true perspective, still sharp (see `project`, `row`) |
| he stands in front | `G.behind_him(bg, m, k)`: a wide soft shade and a tight one; loose hair sinks into it |
| his hair | `G.hair(im, m, face outline, k)`: closed-form matting in a band round the head |
| edge does not breathe | `G.steady(m, face, frame number, k)`: mixes with the frame before, carried along with his head; stills work without it |
| no banding | `G.dither(bg, frame number)`, always last |

## Docking (why it reads without sound)
One company is a piece of glass **exactly** 248 px high, its upper edge is the level line, the goal is dashed at twice that height. So the empty gap has the size of the missing piece from the first second. The second piece waits at the right (94 % size, 80 % light), slides over (22 frames), stands still for 8 frames, then takes its place (10 frames): it grows to 100 %, the two facing pairs of corners become square, the dashes close, the line turns green from left to right and the number lights up. Nothing overshoots.

## What was learned
- **The room:** rebuilt plate, gamma 2.15, 36 % down, blue window light taken out, blur 7 px. Lamps must be removed from the plate and drawn back as clean soft points, or they turn into flat grey discs. Where he always sat the plate is a guess: make it dark. The plate may be moved sideways behind him, nobody sees it, and it takes a bright window out of the frame.
- **Cream clothes:** do not darken him; let the light fall off from just under his chin to black at the caption. It must be black before the lower edge of his picture (`floor_`).
- **Hair in front of glass:** the net (RVM) keeps a finger of the wall round his hair. Dark marble does not show, its bright veins do. Closed-form matting decides from the real colours; lit marble that hangs together with the wall outside is declared wall first. Exceptions that cost time: the crown under a lamp (there the net is right, if the spot has texture), a head turned towards the wall (loose temple curls: the net again), an open mouth in profile (below the eyes the net is right), pinholes between ear and hair (closed). Look at 1:1 at a turned head, a bowed head and a lamp behind the crown.
- **The panel does not move or scale** while he is pushed in and cut between two sizes: text stays on whole pixels, margins stay 72 px. He is placed so that he never covers the number (`him`: at most 64 px off centre).
- Tried and dropped: comparing with the empty plate to find wall pixels (black hair equals dark wall), a big frame round both panels (hides the room), a chart with a time axis (nobody says a time), text on the light cloth.

Cost: about 1.6 s a frame at full size on one core (hair .9), .15 s in the preview.
