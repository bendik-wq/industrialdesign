# contract3d: the contract, the stamp, the pen

One paper, one scene, five cameras (Blender Cycles). `contract3d.py` builds everything in code, nothing is stored in a .blend. First used in `pro_impossible` (shots 1, 6, 7, 9, 15).

```
. env.sh pro_impossible
python3 contract3d.py tex                                   # 15 s: print, ink, fibre, signature, lacquer -> $LF/tmp/c3d. Needs tmp/room of studio_room.py
python3 contract3d.py run stamp 0-31                        # 1080x1920, 8 samples -> $LF/hero/stamp/FFFFF.png (16 bit). Can be stopped and resumed
python3 contract3d.py run sign 824-868 .25 10 $LF/tmp/try    # small and quick (frame range, size, samples, folder)
CROP=0,1,.4,.6 $BPY contract3d.py render stamp 31 1 14      # a piece at full size, for the look (x0,x1,y0,y1 from below)
```
Shots: `stamp` 0-31, `line` 303-338, `slide` 339-372, `deal` 487-518, `sign` 830-868. Frame numbers are those of the reel. `state(shot, t)` says where everything is at time t, `setframe` puts it there with keys at quarter frames, so motion blur is true.

## What makes it a photograph
- **Light is cut, not even.** `slab()` is a small lamp behind a flag (a plane with a hole, seen by that lamp only): a sheet of light w x h mm on the page. The colour of the mood comes from two low strips and fills only the shadows. Colour over the whole page = pink or mint paper, looks cheap.
- The `key` lamp reaches stamp and pen only (light linking), the paper would go flat.
- **Low light from the side** (`RAKE`, 34 degrees) shows the fibre. Bump in mm: fibre .095, print pressed in .075, stamp .20.
- **Ink**: density -> colour by absorption (thin = pink, thick = deep red), uneven pressure, pinholes where the paper is low, darker rim. Wet = roughness .055 and the fibre levelled out. If the wet surface keeps the fibre or roughness goes over .1, the shine becomes a milky veil over the whole word. The shine (`sheen`) is a strip lamp reckoned in the shader: where does the mirrored ray cross the height of the strip. It has its own smooth relief. A real lamp that thin boils: at 12 samples up to 19 grey levels of noise between two seeds inside the letters.
- Real lens in real metres: 50 to 85 mm, f/3.2 to f/5.6, focus is pulled from the printed line to the stamp.
- Print is not pure black and not even, sheets do not lie exactly on each other, corners curl, lacquer has haze, wiping arcs and a little dust.

## The seam 868 -> 0
Both shots call `opening(0)`, the same camera `SEAM` and `pose_stamp` with t = frame - 869. Green goes out before red comes (mixed they are olive). The lit sheet closes from below; impression and signature are taken away (`gone`) only where it is already dark.

## Few samples without boiling
`steady()` (part of `grade`): the camera and the page are ours, so the exact map from page to pixel is known for every frame. Two neighbours on each side are laid on the frame along the page and averaged where they agree (difference blurred over 3.5 px under .035); stamp, pen and their shadows stay alone. So `run` keeps raw frames until their neighbours are done. Outside the page (lacquer, room) nothing is averaged.

## Cost
Paper shader: bump evaluates everything in it three times, so only fibre, press and stamp relief are in it; pen ink pictures only in `sign`. OIDN prefilter FAST (ACCURATE costs 20 CPU seconds more a frame).
