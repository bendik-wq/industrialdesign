# block_words: steel letters that read two words

`block_words.py`. Every block is the front letter pushed through in depth AND the side letter pushed through in width (exact boolean). A quarter turn, left to right, and MONEY is OWNER. Nothing is swapped; run backwards it is the way home.

```
WORDS=MONEY,OWNER python3 block_words.py check flat.png     # outlines, pieces, collisions -> $LF/tmp/blocks/shape.json (Blender reads it)
THR=1 $BPY block_words.py render 0,20,42 .5 20              # 0 = first word, 42 = second word stands ; FIGURE=him.npz puts him behind it (stills)
python3 block_words.py develop 0,20,42 OUTDIR               # tone of figures3d, the desk's mirror fades
```
Needs `$LF/tmp/fig/study.npy` and `desk.npy` (`figures3d.py paint`).

- Measured for MONEY/OWNER: 0 wrong pixels from the front and from the side in all five, each one piece, closed meshes, 2.2 to 4.4 kg of steel. Narrowest gap during the turn 5.9 mm (starts 6 frames apart, 18 frames each, 42 in all). 2 x 5 different letters only work if every row of both has material: any two capitals do, small letters with dots do not.
- Letters 90 mm wide, 134 high, 121 apart, weight 660 (Archivo, width axis chosen per letter). Heavier ones close their openings in perspective. The word is 968 px wide, letters 225 px high.
- Every block looks at the lens (a slight arc, up to 8 degrees), camera low (150 mm) with a shifted lens: otherwise the sides of the outer letters show and the word gets fat.
- E after the turn shows its arms in front and the stem deep behind: it needs the lamp beside the lens, or the stem falls into black. The top of M and W mirrors the cold window.
- Bevel is done in the shader (1.1 mm), not in the mesh.
- 70 s a picture at half size, 20 samples, one busy thread.
