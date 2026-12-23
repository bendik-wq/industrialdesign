# Prototypes from the paper hunt (Dec 2026)

Single-file tests, measured on one CPU core of the shared machine. Judged as stills. Paths inside point at a scratch folder: read them as recipes, the finished tools live one folder up.

| File | What you see | Cost | Status |
|---|---|---|---|
| `lines3d.py` | the real place traces its own edges in marker, locked in 3D while the phone moves | 16 s a clip | -> `../place.py` |
| `fuse.py`, `fuse2.py` | one mesh of the real place from a handheld clip: ink slips behind real things | 1.1 s a key picture, 1.6 s fusion, 0.04 s a frame | -> `../place.py` |
| `twoview.py` | one drawing, two pictures: a house turns and the same lines are a key. Any two drawings of equal height | 0.05 s a pair | -> `../twoview.py` |
| `tribar.py` | an impossible triangle that stays impossible while the camera moves, then falls apart | 0.02 s | reel `impossible` |
| `wire.py` | a limp cable springs into the drawing it remembers | 5 ms a frame | free |
| `hrc.py` | drawn strokes light the wall in 2D, with his soft shadow (holographic radiance cascades, after the MIT reference in TypeGPU) | 0.19 s at 270x480 | free, one flat wall at a time |
| `hatch.py`, `grow.py` | hatching glued to a real wall; surface-filling lines | 0.26 s | close to looks the owner rejected |
| `lampplate.py` | the empty place behind him in handheld footage, from other key pictures | 2.6 s a frame | faint seams |
| `bgm50.py`, `bgmhand.py`, `matte.py`, `fg.py` | finer hair with BackgroundMattingV2 (needs an empty plate: film five empty seconds per shoot) | 0.6 to 0.8 s a frame | small gain |
| `geocal.py`, `planes.py` | gravity and planes from one picture | - | not needed: `world.py` finds up from edges |

Not worth it (licence, weights only on huggingface, or too slow here): MatAnyone, MaGGIe, SAM2Matting, BiRefNet matting (53 s a crop), Video Depth Anything, Depth Anything 3, OpenSplat on CPU, SFU Intrinsic relighting (academic only).
