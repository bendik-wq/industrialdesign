# studio: him in a night room that never existed

Three files: `studio_room.py` builds the room (Blender), `studio_cut.py` cuts him out of the real take, `studio.py` puts both together with the letters of `neon.py`. Worked example: `../reels_motion/pro_cut.py` (the cut) and `../reels_motion/r_pro_impossible.py` (the reel).

Needs `pip install OpenEXR pymatting onnxruntime skia-python uharfbuzz`, Blender as Python module (`$BPY`), and one more net for the hair line: unpack `npm pack @imgly/background-removal-node`, put the chunks of `/models/medium` from `dist/resources.json` together, point `ISNET` at the file (used here as a tool only; read its LICENSE.md before anything with it is passed on). Footage must be tracked first: `platebuild.py track 0/4 .. 3/4`, `platebuild.py plate`.

## 1 Room
```
python3 studio_room.py paint $LF/tmp/room
for p in city sky warm lamp glow soft wall; do THR=2 $BPY studio_room.py room $LF/tmp/room $p .6 220; done      # 1 to 2 minutes each
```
Real metres, real lens: 50 mm, f/2.1, focus on him at 1.6 m; window at 6 m, near tower at 47 m, the city to 700 m. The city is painted as HDR pictures by numpy (rooms with lamps, curtains, furniture), so lit windows become true round discs. Every light is its own linear picture; `wall` is a second set (dark wall, black screen with light behind it).

**Moods** (`MOOD` in studio.py): `blue` normal, `red`, `green`, `violet` (the same room, colour in the hidden strips), `calm` (lamp on), `dim` (for a screen), `wallred / wallblue / wallgreen / wallviolet`. `mix(a, b, p)` goes from one to the other. Glow and wall take any linear colour.

## 2 Him
`python3 studio_cut.py W/N 355-400 611-620 ...` writes `$LF/cut/FRAME.jpg / .png / .npy` (colour without old light, edge, corner), .4 MB a frame, 8 s a frame and core, can be stopped and resumed. Order: video net (RVM r50) for steadiness and hands, still-picture net (ISNet) on a close crop for hair and shoulders and once more for the gaps between arm and body; the empty room is laid under the frame (track, soft flow, soft colour); in a band of 4 to 11 px closed-form matting, held by the room; then the old light is taken out.
What mattered, in this order: the second net (no more black gym gear on the shoulders), `F <= I / alpha` (he cannot have been brighter than the picture: no red or white flecks), near black hair before a black room the net decides, not the colours; arms and hands get no thin things; a gap is taken whole or not at all.

## 3 Frame
`studio.frame(him, layers, mood, s, x, y, table, rz, n, face)`: s = frame pixels per 4K pixel (.62 wide, .71 mid, .82 close); him = (F, alpha, pixel that lands on x, y): use the lower edge of the take and put it 6 px under the table edge. About 1.6 s a frame with letters.
- he is graded as a whole (`GRADE`): exposure, warmth, contrast, saturation; the black shirt a little more open; soft falloff from the face outwards. Nothing local on the face.
- `light` of a layer: up to a third of display white on cloth, times the shirt's own folds; on skin only a third of that.
- table = the picture above it upside down, softer and weaker with distance, plus the light of the letters, plus a thin light edge.
- room light wraps 2 px on his edge, the room is darker right round him; one grain on everything, dither last.

## Placing
Chin at 45 % of the height, table edge at 73 to 83 %, letters at y 1020 (1112 when he is close). Graphic above him: `low=1832` pushes him down so that his head starts at 36 %. Cuts land 3.5 % wide and close in within ten frames, then the push goes on without end at 1.1 % a second.

## Forty windows (studio_tower.py)
A slim office tower 95 m away, five bays, eight lit floors = 40 rooms, each painted apart and blurred with the disc of the lens, so each can be switched like a lamp. `studio_deep.room(mood, cam, wave, tower=(P, A))` puts it where the near tower was; cam key `foff` slides the window frame alone, so that a post does not stand in front of the windows. Used in `reels_motion/r_pro2_impossible.py` with `WINDOWS=1` (frames 395-660); without it the tunnel of light stays.
