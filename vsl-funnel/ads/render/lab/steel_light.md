# steel_light: steel letters, every lamp a picture of its own

`steel_light.py`. The blocks of `block_words.py` (MONEY from the front, OWNER after a quarter turn) in better steel, and one render gives 15 pictures: seven places of a small near lamp (`band0..6`), `key side right lens rim behind cold top env`. The edit mixes them: a light wanders over the word, swings behind it, dies letter by letter. No new render for a new light.

```
. env.sh money                                            # LF; needs $LF/tmp/fig (figures3d.py paint) and $LF/tmp/blocks/shape.json (block_words.py check)
THR=1 $BPY steel_light.py render front 0-42 1 24          # VIEW FRAMES SCALE SAMPLES -> $LF/tmp/steel/front/NNNNN.exr
python3 steel_light.py clean front 0-42                   # denoises every lamp alone -> NNNNN.npz; the .exr can go
```
Views (`VIEWS`): `front`, `paper` (a sheet at the feet of the letters), `close` (low, sheet with the shadow of the word), `macro` (first letter from the side: its O can be seen), `back` (from his chair). Example of the mix: `word()` and `letters_light()` in `../reels_motion/r_money.py`.

- **Why it looks like steel**: brushed metal draws a lamp as an upright band, and only a small lamp close by (40 cm) draws a band as narrow as a letter. Big soft lamps far away give the grey of the first test. Two low lamps from the sides do nothing but draw the edges: that is the sharpness.
- All lamps are white, colour is given in the mix. Warmer than (1, .87, .74) and the steel turns to brass.
- Lights add up, so a lamp between two rendered places is a mix of both (16 cm apart is close enough). Every lamp goes through its own soft shoulder before the sum (`softclip`), else a face that meets the lamp square on burns out.
- The denoiser of Cycles only cleans the sum of all lamps. `oidn()` calls the same library (inside Blender's Python module) on each one, with colour and normals as guides.
- Letters carry five masks (AOV `L0..L4`), the sheet one. `top` lights only the sheet, `behind` throws the shadows and is not mirrored in the desk (its image there is a white hole).
- One picture, one light thread on the busy machine: 1080 wide 100 s, half size 25 to 50 s, cleaning 6 to 20 s, 9 to 30 MB a file.
