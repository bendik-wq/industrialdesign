# contract3d: the contract, the stamp, the pen

One paper, one scene, five cameras (Blender Cycles). `contract3d.py` builds everything in code, nothing is stored in a .blend. First used in `pro_impossible` (shots 1, 6, 7, 9, 15).

```
. env.sh pro_impossible
python3 contract3d.py tex                                   # 15 s: print, ink, fibre, signature, lacquer -> $LF/tmp/c3d. Needs tmp/room of studio_room.py
python3 contract3d.py run stamp 0-31                        # 1080x1920, 8 samples -> $LF/hero/stamp/FFFFF.png (16 bit). Can be stopped and resumed
python3 contract3d.py run sign 824-868 .25 10 $LF/tmp/try    # small and quick (frame range, size, samples, folder)
CROP=0,1,.4,.6 $BPY contract3d.py render stamp 31 1 14      # a piece at full size, for the look (x0,x1,y0,y1 from below)
```
Shots: `stamp` 0-31, `line` 303-341, `slide` 339-372, `deal` 487-521 (the last three of line and deal are handles), `sign` 830-868. `finale` 830-952 takes the place of `sign`. Frame numbers are those of the reel. `state(shot, t)` says where everything is at time t, `setframe` puts it there with keys at quarter frames, so motion blur is true.

## What makes it a photograph
- **Light is cut, not even.** `slab()` is a small lamp behind a flag (a plane with a hole, seen by that lamp only): a sheet of light w x h mm on the page. `band()` takes the brightness on the page, wherever the lamp hangs.
- **Colour falls off.** `glow()` is one round soft lamp: strongest beside the white, nearly gone at the edge of the picture. An even red or green looks like a green screen; colour over the white looks pink or mint. It throws no shadow of stamp and pen (in the white that is a stain in the opposite colour).
- **A narrow soft lamp boils:** Cycles picks lamps by their watts and this one has few. It pretends to have `BOOST` times as many, its own shader takes them away again.
- `key` and the two strips `m1 m2` reach stamp and pen only (light linking), the paper would go flat.
- **Low light from the side** (`RAKE`, 34 degrees) shows the fibre. Bump in mm: fibre .095, print pressed in .075, stamp .20.
- **Ink**: density -> colour by absorption (thin = pink, thick = deep red), uneven pressure, pinholes where the paper is low, darker rim. Wet = roughness .055 and the fibre levelled out. If the wet surface keeps the fibre or roughness goes over .1, the shine becomes a milky veil over the whole word. The shine (`sheen`) is a strip lamp reckoned in the shader: where does the mirrored ray cross the height of the strip. It has its own smooth relief. A real lamp that thin boils: at 12 samples up to 19 grey levels of noise between two seeds inside the letters.
- Real lens in real metres: 50 to 85 mm, f/3.2 to f/5.6, focus is pulled from the printed line to the stamp.
- Print is not pure black and not even, sheets do not lie exactly on each other, corners curl, lacquer has haze, wiping arcs and a little dust.

## The seam 868 -> 0
Both shots call `opening(0)`, the same camera `SEAM` and `pose_stamp` with t = frame - 869. The stamp comes in from the right (`dx dy` in `pose_stamp`), under a lamp that hangs high behind it, so its whole shadow, block and handle, crosses the lit page in 861-865. Green goes out before red comes (mixed they are olive). The lit sheet closes from below; impression and signature are taken away (`gone`) only where it is already dark.

## Finale: ink that goes back
One take, 830-952: signature; the camera comes closer until the stamp fills the width; I and M leave the paper (866-880); back to the last picture, locked 900-940; light out by 942, the camera swings in the black, red from 947, frame 0 (t = frame - 953; camera, light and stamp of `opening`).
- `back.png` says when the ink leaves each spot (`rev` runs over it): middle of the strokes first, rims last, little noise (much noise = flaking paint, many holes = a wound). Before that the pale letters get wet and dark again, a rounded bulge (`lip`) runs ahead of the edge, behind it a pink stain stays in the fibres a moment. The dent of the letters stays at 14 per cent.
- `im` = ink left in I and M: .5 in `deal` and at the start of `finale` (the plant), 1 everywhere else.
- Last picture: one pool on POSSIBLE that dies through the signature (`band` narrower than the page, lamp 42 mm, so a fall-off of 80 mm), green nearly gone. The empty line is black print on black paper, so it gets a gleam (`gleam`): glossy ink that mirrors a strip.
- `python3 contract3d.py buyer 896-900` writes the ends of the buyer's line to hero/finale/line.json (1080 x 1920) for the words of the edit.
- Frame 900 stands for 900-940: four times the samples, not averaged with its neighbours. Final run: `830-900,941-952`.
- The page now has the line "Buyer" (y 268) instead of the small print at the foot. What lies in hero/ (not hero4k/) was rendered before that.

## Held to the light
`held` 476-518: one clean still from the front (`render held 476 2 16`), then `held 476-518` lays the lamp behind it, in linear light and page coordinates: front * its lamp + lamp on the back * what the sheet lets through (`lookthrough`). That is: pulp in clouds of 0.7 to 8 mm, single fibres, the same relief as on the front, print and stamp as optical densities (I and M 1.3, the rest 2.0; red ink lets more red through). The sheet lies flat to the lens (curl 0), so front and back fit without tracking. Outside the sheet nothing glows. Large or strong clouds look like old parchment.

## Beside a running render
`RAW=folder` puts the raw frames elsewhere. Without it a test overwrites the raw frames of a long run of the same shot.

## 200 %
`run finale 830-900,941-952 2 4 $LF/hero4k/finale` writes jpg (4:4:4, quality 97, dithered, 1.4 to 1.7 MB); no steps to be seen in the dark at four times the contrast. 4 samples at 2160 x 3840: 155 to 195 CPU seconds a frame, less noise than 8 samples at 1080 (57 to 108 s); 6 samples 290 s, a little more fibre.

## Few samples without boiling
`steady()` (part of `grade`): the camera and the page are ours, so the exact map from page to pixel is known for every frame. Two neighbours on each side are laid on the frame along the page and averaged where they agree (difference blurred over 3.5 px under .035); moving shadows stay alone. Where stamp and pen stand (`cover()`, worked out from their place, one hull each) nothing is averaged at all: dark wood over dark red looked alike enough to let the title of the page shine through the stamp. So `run` keeps raw frames until their neighbours are done. Outside the page (lacquer, room) nothing is averaged.

## Slide
Nothing of a sheet that lies flat shows in the table. So its near edge is bent up while it comes (`front`, 17 mm, 4.5 at rest), a strip just over the table lights the underside, and the lacquer gets a higher index (`ior` 2.1). The room picture is let down (`bz`) so that its lights stand over the paper; its blur is painted in, so the lens may be stopped down (f/30) and the sheets stay sharp.

## Cost
57 to 108 CPU seconds a frame at 8 samples; `run` takes two threads while figures3d.py renders, else four (or `THR`).
Paper shader: bump evaluates everything in it three times, so only fibre, press and stamp relief are in it; pen ink pictures only in `sign`. OIDN prefilter FAST (ACCURATE costs 20 CPU seconds more a frame).
