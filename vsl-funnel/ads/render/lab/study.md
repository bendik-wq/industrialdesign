# study.py: the study at night, letters as things in the room

Used by `reels_motion/r_pro5_impossible.py`. Linear light until the last step; only captions lie on top.

- `room(st, cam, tower)`: city, shelves, two walnut panels, lamp. Layers of the 3D bench (`club_room.py`, `$LF/tmp/club`) are used when all of them are there; `PAINTED=1` forces the painted stand-in.
- State `st`: `X` half opening of the panels in metres (.003 shut, .460 at rest), `dX` its change a frame (blur), `off` slide of the joint in pixels, `strip city win lamp soft` lights, `wall` light on the panels alone, `red`, `scam` + `scam_at=(cap, baseline)`, `done`.
- SCAM. is light: it stays in the room, the grain slides under it, the gap swallows it. DONE is enamel: it moves with the panels.
- `stage(...)`: him, one exposure for the whole cut-out, no rim, no colour on skin; then the desk (mirror of him, mirror of the room, streak of the lamp, grain).
- `block(...)`: solid letters on the desk with side, shadow and reflection. `caption(...)`, `soaked(...)`: flat letters, ink that arrives by the fibre.
- `study_line.py`: the dive into the line that is print, from 9 to 369 pixels a millimetre, page art from `$LF/tmp/c3d/b/print.png`.
- Faces: `claim claims caption written text textbold` in `neon.FACE` (cuts of Roboto Serif, Mona Sans under the name Study Caption, Libre Caslon Text; OFL texts beside them).

## Paper shots in `r_pro5_impossible.py`
- Rendered pictures count only when the name of the shot stands in `$LF/tmp/pro5_ready.txt` (names apart by spaces or lines): `stamp` 0-26, `counter` 135-178, `line` 297-341, `turn` 344-374 (its focus pull is in the pictures), `held` 476-518, `verso` 638, `shop` 684-732, `schedule` 755, `finale` 805 and 819-900, `last` 1 (wet) and 2 (dry), `loop` 964-971 (or in `shop_door`), `shop_model` (`shop_table/00690`). The old look used the same folder names, therefore the list. Files: `$LF/hero4k/NAME/FFFFF.png|jpg`, at every size; `$LF/hero` is not read, it holds the old look.
- Until then: at 1080 (and with LOOSE=1) the approved test pictures of `$LF/tmp/c3d/b/report` near their frame, else the page art under a painted lamp. Both carry a small label. `check` lists both as missing, `part` at 4K refuses.
- `schedule` must come evenly lit (Y 128 to 216 mm) and sharp in all five rows: the edit draws the strip of light and the four PAID, and they are sharp.
- 804/805: the strip of light of the empty row stays on the vendor's line for a frame, then opens to 819. Row and line lie on each other within 1 px.
- The film grade (`grade.py`) comes after the picture and before the captions; `NOGRADE=1` leaves it out, for comparison with the pictures of `club_room.py`.
- The room is `club_aura.room` (library, chair) with `study.stage` in front; `move` = the camera a quarter frame before and after, never across a cut. `state()['strip']` may be a factor for every line of the shelf layer (`storeys(n)`: 584-613, a quarter of the normal light, lower storey first).
- `push(P, n)`: slow moves on papers that lie still, about 1 % a second; captions are not in it. The shop's 1.5 % of `figures3d.door` is divided out there: if `door` changes its growth, change it in `push` too.
- `TRIM`: corners that are cut out of the mask of single frames of the take (door frame of the real room beside his finger, frames 847, 848, 856, 857).
- `ranges W/N 36-134,182-296` draws only these frames of the draft.

## The finished film (27 December 2026)
`$LF/out/impossible_pro5_4k.mp4` and `_1080.mp4`, rendered from a frozen copy of the code (`$LF/tmp/fz`) by two workers (`$LF/tmp/render5.py`): 3D shots 2 to 4 s a frame, him 11 to 13 s, 70 minutes in all, 4.5 GB a worker with its encoder. `$LF/tmp/verify5.py FILM` looks for doubled frames, flicker and stretches without an interrupt; `$LF/tmp/hear5.py FILM` writes down what is heard and when.
