# aura_sets: five calm, dark pictures with one hard light each

`aura_sets.py` (Blender Cycles on the processor; kit and helpers from `trailer_sets.py`). True 24 fps, 16:9, 4K. One enormous, quiet thing, nearly all of the picture black.

```
. env.sh yt_intro2                                    # models in $LFX/lib3d (Poly Haven, Innerscene: CC0), only read as data
printf 'king proxy\nking final\n' > todo ; echo 2 > threads
python3 aura_sets.py loop todo                        # 1080p proxies and 4K, can be stopped and started again, reads both files anew before every chunk
WRITTEN=1 $BPY aura_sets.py render bust 2,24,46 1 32 ; python3 aura_sets.py finish bust 2,24,46       # stills in written time
```
Run the loop on a copy of the code: an edit in the middle of a run breaks it.

Output `$LF/aura_sets/NAME/`: `NNNNN.exr` linear half float without glow or grain (grade from this), `NNNNN.jpg` as the film will look, `mask/` (G the thing, R the fallen king or the lamps of the car). `proxy/` the same in 1080p.

| shot | film frames | light |
|---|---|---|
| `bust` | 26 | from behind the profile, round the face, then it sinks: the eye gets light in the last third |
| `lion` | 14 | over the crown, down the brow, into the eyes |
| `chair` | 24 | one shaft from far above and behind; the tracery falls towards us as a shadow |
| `king` | 34 | warm, low, from behind; the focus is on the black king from frame 18 |
| `car` | 10 | a line grows from tail to nose, then the lamps (stills only, not used) |

Shots are written in 48 frames; `TAKE` says how many film frames run through which part, `tau` translates. Lion: middle of the eyes in 4K pixels: frame 0 (1652, 871) and (2179, 872), frame 13 (1645, 865) and (2186, 866).

## What makes it heavy and not a product picture
- **The lamp must be seen in reflections.** Excluded from them (to avoid noise), blackened metal looks like grey plaster. The lamp is small (5 cm at 1.3 m): hard shadows, narrow shine.
- Light comes from behind first and never from the lens. Nothing fills the shadow side.
- Expose for the lit edge: a marble head that is one stop too bright turns to wax, and its skin light (subsurface) to orange.
- **Blank eyeballs weaken a statue.** They became black glass that gives back only the lamp (`eyes`), the sockets round them sink.
- Macro: scanned chess wood is far too coarse; the board is made of single squares with their own grain. Light wood next to the lamp was the brightest thing in the picture: the board gets half of the lamp and does not mirror it. Seams of .1 mm: wider ones draw bright threads when out of focus.
- **Haze is not in the renderer** where a thing stands in it: a glowing volume turns every surface white that cuts it. `air` goes along each line of sight through the depth picture; `gobo` is what the lamp sees, so the haze behind the chair lies in its shadow. No noise, seconds a frame. Two volumes must not cross either (`beams`: both headlamps in one).
- Dust: few points, half of them soft and dim. Many sharp ones are stars.
- A bright floor pulls the eye from the chair: the floor has a third of what is right for it, the chair gets its edges from two lamps that light nothing else.
- Judge with numbers: median under 6 per cent, and a thumbnail that reads at once.

## Cost of 4K
Native 3840 x 2160 with 5 samples, denoiser FAST / BALANCED, only the box round the thing is rendered (`BOX`, measured on the proxies): 80 to 105 s a picture with 2 threads. In 1:1 crops under grain it cannot be told from 64 samples (2 to 3 of 255 off). Half of the time went into black background and into the careful denoiser pass. Rendering 2880 x 1620 and enlarging saves a quarter to a third more and is softer in the mane.
