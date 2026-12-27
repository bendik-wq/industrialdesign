# contract3d: the contract, the stamp, the pen, the desk

One paper, one scene (Blender Cycles). `contract3d.py` builds everything in code, nothing is stored in a .blend. Used in `pro_impossible`. Look since 27 December: ivory laid cotton, real contract text, blackened steel stamp, polished walnut, one warm lamp with straight edges, night around it. No coloured light.

```
. env.sh pro_impossible
python3 contract3d.py tex ["page stamp ..."]                 # page fibre stamp sign walnut -> $C3D (default $LF/tmp/c3d/b). Fonts: Study*.ttf in remotion/public/fonts
python3 contract3d.py run stamp 0-26                        # 1080x1920, 8 samples -> $LF/hero/stamp/FFFFF.png (16 bit). Can be stopped and resumed
CROP=0,1,.4,.6 $BPY contract3d.py render stamp 24 2 6       # a piece in 4K, for the look (x0,x1,y0,y1 from below)
```
Shots, frame numbers of the reel (972 frames): `stamp` 0-26 (hold 26 to 35), `turn` 344-366, `held` 476-518, `verso` 638-660 (one still), `schedule` 755-804 (one still, camera of `finale` 805), `finale` 805-900, `last` 1 and 2, `loop` 964-971. `state(shot, t)` says where everything is at time t, `setframe` puts it there with keys at quarter frames, so motion blur is true. Older shots (line, slide, deal, sign) are in the history before a0bb579.

## The page
- Words are in `TEXT` and `SCHED`: every one is read, none is filler. No names, sums, dates.
- `Page` sets lead: justified over all possible breaks, not line by line. The claim face has small figures by default: `lnum`, else 100% is lower than VENDOR FINANCE.
- `press*.png` holds everything that is relief: bite of the print, laid lines (1 mm, .02 mm deep, chains 26 mm apart), the buyer's line, which is pressed without ink. The stamp irons the laid lines flat, else they stripe the red.
- Red: absorption `REDINK` (.78 4.7 4.0) = #A3161C on this paper in this lamp. Dry ink must not shine (specular down with the ink), else it turns pink under the lamp.
- Schedule: its empty row is the vendor's line, same place, length and weight: the cut fits to 0 px.

## Last picture
Mix in linear light: `finale` 900 * .35 + `last` 1 (ink wet) or 2 (ink dry). `last` is lit on the buyer's line alone, black where the captions stand (y 1400 and below). The red ink in the groove: `fill` = how far it has run (page mm), `dry` 0..1.

## Steel that is not a black hole
Blackened steel mirrors what is where the camera looks after the bounce: for the top that is up and behind (`m3`), for the round handle low on both sides (`m1` warm, `m2` cold, at table height). Lamps elsewhere do nothing.

## What makes it a photograph
- **Light is cut, not even.** `slab()` is a small lamp behind a flag (a plane with a hole, seen by that lamp only): a sheet of light w x h mm on the page. `band()` takes the brightness on the page, wherever the lamp hangs.
- `key` and the strips `m1 m2 m3` reach stamp and pen only (light linking), the paper would go flat.
- **Low light from the side** (`RAKE`, 34 degrees) shows the fibre. Bump in mm: fibre .095, print pressed in .075, stamp .20.
- **Ink**: density -> colour by absorption (thin = pink, thick = deep red), pressure even to 3 per cent, a hair darker at the rim. Wet = roughness .055 and the fibre levelled out. If the wet surface keeps the fibre or roughness goes over .1, the shine becomes a milky veil over the whole word. The shine (`sheen`) is a strip lamp reckoned in the shader: where does the mirrored ray cross the height of the strip. It has its own smooth relief. A real lamp that thin boils: at 12 samples up to 19 grey levels of noise between two seeds inside the letters.
- Real lens in real metres: 50 to 85 mm, f/3.2 to f/5.6, focus is pulled from the printed line to the stamp.
- Print is not pure black and not even, sheets do not lie exactly on each other, corners curl, lacquer has haze, wiping arcs and a little dust.

## Finale: ink that goes back
- `back.png` says when the ink leaves each spot (`rev` runs over it, 868 + 10.5 frames): from left to right inside each letter, M first, then I; the two rules shorten in one sweep up to the P. Little noise, broad, hardly any fibre: much of it looks like flaking paint, a map from the middle to the rim leaves outlines. Before that the pale letters get wet and dark again, a low bulge (`lip`, over .03 mm it draws a white crack) runs ahead, a pink stain stays in the fibres a moment.
- `im` = ink left in I and M: .625, letters only, not the rules.
- Frames 900 and `last` stand for many: four times the samples, not averaged.

## Held to the light
`held` 476-518: one clean still from the front (`render held 476 2 16`), then `held 476-518` lays the lamp behind it, in linear light and page coordinates: front * its lamp + lamp on the back * what the sheet lets through (`lookthrough`). That is: pulp in clouds of 0.7 to 8 mm, single fibres, the same relief as on the front, print and stamp as optical densities (I and M 1.1, the rest 2.0; red ink lets more red through). The sheet lies flat to the lens (curl 0), so front and back fit without tracking. Outside the sheet nothing glows. Large or strong clouds look like old parchment.

## Beside a running render
`RAW=folder` puts the raw frames elsewhere. Without it a test overwrites the raw frames of a long run of the same shot.

## 200 %
`run finale 830-900,941-952 2 4 $LF/hero4k/finale` writes jpg (4:4:4, quality 97, dithered, 1.4 to 1.7 MB); no steps to be seen in the dark at four times the contrast. 4 samples at 2160 x 3840: 155 to 195 CPU seconds a frame, less noise than 8 samples at 1080 (57 to 108 s); 6 samples 290 s, a little more fibre.

## Few samples without boiling
`steady()` (part of `grade`): the camera and the page are ours, so the exact map from page to pixel is known for every frame. Two neighbours on each side are laid on the frame along the page and averaged where they agree (difference blurred over 3.5 px under .035); moving shadows stay alone. Where stamp and pen stand (`cover()`, worked out from their place, one hull each) nothing is averaged at all: dark wood over dark red looked alike enough to let the title of the page shine through the stamp. So `run` keeps raw frames until their neighbours are done. Outside the page (lacquer, room) nothing is averaged.

## Cost
Adaptive sampling is off in effect (min = all): in a soft edge it stops too early and leaves bright specks.
57 to 108 CPU seconds a frame at 8 samples; `run` takes two threads while figures3d.py renders, else four (or `THR`).
Paper shader: bump evaluates everything in it three times, so only fibre, press and stamp relief are in it; pen ink pictures only in `sign`. OIDN prefilter FAST (ACCURATE costs 20 CPU seconds more a frame).
