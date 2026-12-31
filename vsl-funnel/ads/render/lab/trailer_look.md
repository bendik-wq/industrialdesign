# trailer_look: look and type for a hard channel intro

`lab/trailer_look.py` (numpy, OpenCV, Pillow). Any resolution, 24 fps on twos, no files read except the font.
Used by `reels_motion/r_yt_intro.py`. Every picture is float32 BGR 0..1; lengths are parts of the frame height.

## Order of work
`grade` (one world for the whole picture) -> compose -> `film` (softness, halation, lens, weave, fall of light, grain) -> `ink` (letters, after the film, so they stay hard).

| part | calls | notes |
|---|---|---|
| worlds | `grade(p, world, mask, keep, gain, gamma, contrast)` | archive, green, heat, amber, negative, real. Luminance to ink; all blacks (2,8,6), all whites cream #F2F4E4, so the worlds cut together. `real` keeps his colours and takes the blue out of dark cloth |
| person | `mask=` in heat and negative | heat: wall sinks to wine red, body burns; negative: he stays pale before the dark. Always the whole picture, never a grey skin |
| even light | `level(p, mean)` | gain and gamma for a wanted mean: pictures that change fast must match |
| wall | `lit_wall`, `wall_shadow` | his own outline as his shadow. Shoot the scene once, grade it three times: negative, red, real stay in register |
| film | `film(p, n, world)` | n = number of the drawing, everything is repeatable |
| camera | `cover`, `put`, `push`, `slam`, `streak` | |
| type | `set_type`, `letters`, `slam_type`, `ink` | `ink(..., 'auto')` turns letters dark where they cross light |
| hard landings | `hit`, `zoom_blur`, `sliced`, `holes` | nearly there and blurred in drawing 0, dead in drawing 1; from a side, from huge, from small; words cut in two by a picture; the middle of a 0 as a window to the next shot |
| tiles | `tiles_open` | each tile comes from its nearest edge, one drawing at 72 %, then dead |
| safety | `Strobe` | 10 % relative luminance on a quarter of the picture = one large change, limit 3 in any second |

## Numbers that make it
- Grain: gaussian, 0.92 px at 1080 plus a third of 2.3 px clumps; strength by luminance: 0.9 / 255 at 16, 3.9 at 80, 6 at 118, 3 at 176, 0.7 at 240. Black and light stay clean. Over a face 0.75 of it.
- Halation: 7, 24 and 95 px at 1080 (.30, .20, .13), only from what is brighter than .62, tinted by the world.
- Lens: red 0.11 % larger, blue 0.11 % smaller. Weave: sd 0.5 px, never more than 1.1.
- Type: Inter Display Black (opsz 32, wght 900), tracking -0.044 em, word space +0.035 em, few pairs by hand (`PAIR`), lead 1.2 to 1.24 cap heights. Of the open fonts tried (Inter Display, Inter text, Inter Tight, Hanken Grotesk, Figtree, Archivo Black) it is the heaviest that keeps open counters at this tracking.
- Slam: 36 %, 90 %, 100 % of the way in three drawings, blur as long as the step; then dead; then 1.3 % growth a second. It must LAND on the beat: start two drawings before. Two drawings are enough for a very short way: (.42, 1.).
- From small to full size: average of many sizes, at most 5 px apart at the outer edge, or the steps show.

## Cost
1920x1080, two threads: 0.4 to 1.0 s a drawing, the first with a new cut-out 1.5 s (reading the 4K file). 3840x2160: 1.4 to 3.7 s.

## Lessons
- Do not cut bright and dark pictures against each other in the fast part: hands and archive are levelled to the same mean, the first real picture of him stands before green, not before the white wall. The bright wall gave 4 large changes in one second.
- `invert_map` needs a blur of 0.6 % of the height, otherwise letters get torn by small lights.
- Makers' marks on a clip microphone are readable in 4K: `BRAND` in the edit removes only the mark.
- A key or brass in the amber world looks like gold: such pictures belong in archive or green.
- Slam blur longer than about a fifth of the height turns into speed lines: short travel (.24 to .5 heights).
- `SETS=folder` lets the edit run on stand-ins while the 3D sets render; run `check` again with the real ones.

## Upright (added with `reels_motion/r_glory.py`)
- Set `T.REF = 1920` once. All "px at 1080" are then counted on the 1920 height, otherwise softness, grain and glow come out 1.8 times too coarse.
- Selfie footage ends just under the collar. He stands with his chin at about y 1480 and the frame below about y 1610 runs into black: his own black shirt carries it, and that is where Instagram lays its text. Never extend the shirt.
- Where his hair leaves the filmed picture, the ground is a strip that ends at the same edge (`window`), so it reads as framing. A head with a flat top before a wall looks broken.
- Windows leave blue in black hair: `warm` takes blue out of everything dark, as a grade of the whole picture, before `grade('real')`.
- `lab/cast_wall.py`: shadows of strangers on his wall. Heads in profile, a hand with one finger, free air between them and him; two are enough, four are a grey mass. Lamp size .017 keeps noses readable.
- Letters over busy archive pictures: `say(..., calm=.6)` darkens the ground widely round the word instead of a shadow or outline.
- A film on twos can use ones once, as an effect: in glory he runs smoothly only from "glory." on.
- Long version (`r_yt_intro2.py`): `Strobe.report()['calm']` is the test there: fewer than 3 flashes a second, a flash being two opposite large changes. Fast rows of archive share one mean luminance (`MEAN`).
- Words larger than the picture are drawn at up to 15000 / letters px, not at twice their size: otherwise one 4K word needs a gigabyte.
