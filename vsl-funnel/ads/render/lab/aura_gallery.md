# aura_gallery: old portraits in black frames, and a last frame that is empty

`aura_gallery.py`, on top of `aura_sets.py` (same loop, same outputs). Two shots in one hall: `walk` glides along the row, `empty` goes into the last frame until its canvas is the picture (frame 40). Somebody's own footage can then sit in that canvas.

```
. env.sh yt_intro4                                   # $LFX/lib3d: fancy_picture_frame_02, herringbone_parquet (Poly Haven, CC0); portraits (CC0) in $LF/portraits
python3 aura_gallery.py paint                        # damask, portraits under their varnish. HANG says who hangs where
$BPY aura_gallery.py corners ; $BPY aura_gallery.py light
printf 'walk proxy 6-35\nempty proxy 0-41\n' > todo ; QUICK=1 python3 aura_gallery.py loop todo
python3 aura_gallery.py inside 0-41 test             # everything for the picture in the canvas
```

## The picture in the canvas
`$LF/gallery/empty/`: `corners.json` (top left, top right, bottom right, bottom left, every frame, 1080p and 4K), `canvas/NNNNN_mask.png`, `canvas/NNNNN_light.exr`, `canvas/NNNNN_gleam.exr`.
In linear light: **picture = plate + footage warped with the corners x light**. The gleam is already in the plate (the canvas is nearly black), its own file is there to make it stronger or weaker. The light is soft (power .45), 1 in the middle, and goes to an even 1 between frames 18 and 38: when he fills the picture nothing lies on him any more.

## What makes it old and heavy
- **One carved frame, every size.** The scan is cut in thoughts: corners and middle ornaments keep their shape, only the plain runs between them are drawn out (`frame`). For 16:9 it is laid on its side first. Its gilding is gone: only light and dark of its texture are used, for black wood.
- **Two lights from one lamp**: paint gets its own, stronger and from one side, frames and wall a fifth. The lamp does not mirror in the varnish: it laid a grey veil over every black coat. What mirrors are two tall windows behind us that nothing else sees; worked out so that their shine crosses the fourth and fifth picture while we pass.
- Old varnish in the paint itself: .4 of the colour, warmer, darker.
- The hall is the cold green night of the other shots, light-linked to wall, wood and floor only, never on a face.
- Lens at .98 m with shift, not tilted: they stand over us and the walls stay upright. Tilted it looked like a slope.
- The eye of a picture lamp must not be seen: a bright tube is an office lamp.
- Three heads in a second and a half are enough; more means running.

Cost: 1080p with 5 samples 30 s a picture (3 threads), not to be told from 8.
