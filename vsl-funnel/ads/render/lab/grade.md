# grade: one film grade for the whole reel

`grade.py`, numpy and OpenCV, one thread: .7-.8 s a frame at 4K on the busy machine (first frame of a process 1.7-2.1 s: cube and grain are made), .25 s at 1080. `grade(picture, frame)` takes a display picture (BGR, float 0..1) and gives one back.

## For the editor: where to call it
In `frame(n)` of `reels_motion/r_pro5_impossible.py`, after the picture stands (all three branches: dive, hero, him) and BEFORE `captions`:

```python
import grade                                                   # at the top, with the others of ../lab
...
O = grade.grade(O.astype(np.float32), n)                       # new line, directly before "if w: O = captions(O, n) ..."
...
return S.finish(O, n, 0.)                                      # was S.finish(O, n): the grain is in the grade now; finish still dithers
```

- Everything that stands in the room or on the paper (SCAM., DONE, 100%, PAID, OWNER, ink) is graded; captions and the written words come after it and stay clean and ivory. The shadow at 954-963 may stay after it.
- If the cut moves, change `SCENES` (first frame, name, frames of cross-over) in grade.py. Or give the name: `grade.grade(O, n, scene_='office')`.
- `grade.LOOK` = 'recommended'; 'restrained' and 'strong' are there for comparison.
- Do not grade twice: club_room, contract3d and figures3d deliver without a grade. The vignette in `study.tone` (.26) stays, the falloff here is tuned on top of it.
- H.264: the grain costs bits. Ten still frames at 4K: 2.2 MB at crf 16, 3.4 MB at crf 14 (without the grade .6 MB). So the 4K master is about 45-65 Mbit/s; crf 16 is enough, no bands at either.
- Real pictures (contract, stamp, counter, shop, schedule) did not exist yet: `paper`, `table`, `steel`, `shop` were set on stand-ins. Look at them again when they are there.

## What it does, in the order of light and film
1. **Falloff** of the lens round (540, 860), very mild.
2. **Halation**: light that comes back from the film base, red first. Only round small lights in the dark (lamp, windows, enamel letters), radius about 4, 13 and 34 px at 1080. Skin is kept out by its colour and its neighbourhood, or finger tips begin to glow. The light itself does not get redder.
3. **The print**: a 65-cube per scene, built in OKLab.
   - Curve: toe to real black, shaded side of the face a little deeper, lit side a little more open, long shoulder. Nothing clips.
   - Density: the richer a colour, the darker it gets. Bright reds go to oxblood; the greens are left alone, they have to be read.
   - Wood turns from orange to burnt brown, yellow lamps to ivory (nothing golden), the city to midnight. Never teal.
   - Skin: hues are gathered round OKLab 45 degrees, reds evened, saturation down by a tenth. Lips go part of the way: with a hard edge there they looked painted.
   - Blacks between .1 and 4 % take a breath of midnight (oxblood in the accusation), true black stays black.
4. **Grain** 35 mm, three layers, strongest at display .15-.45, a fifth of it in the lights, almost none in black. It also breaks the bands in the night sky.

## Scenes
paper (0, 297, 476, 638, 755-971): neutral ivory, no care of skin (a pale red stamp has the colour of skin). accused (36): oxblood blacks. office (68, 182, 381, 519, 661, 733): the base. alone (279). city (395): bluer. wait (527, over 14 frames): thin toe, so that the near-black keeps its steps. warm (545): +.16 stop, softer, warmest. proof (561): +.04 stop. table, steel, shop.

## Measured (before -> after; lit shots, 13 frames)
| | forehead | lit cheek | shaded cheek |
|---|---|---|---|
| Lab hue, mean | 42 -> 45 | 52 -> 52 | 43 -> 46 |
| hue, spread between shots (sd) | 1.0 -> .7 | 4.7 -> 3.7 | .8 -> .6 |
| chroma, mean | 34 -> 30 | 27 -> 26 | 33 -> 29 |
| lightness, mean | 58 -> 58 | 75 -> 77 | 49 -> 48 |

The lit cheek still differs by 13 degrees between extremes (17 before): that is where the window hits it as he turns his head, not a colour cast. Levels of his light per scene are the editor's (`expose`), the grade does not even them out.
