# roof_ink: drawn things that stand on a real place, seen from a camera that never was there

Handheld selfie, he fills half the picture, and yet the reel shows the whole empty rooftop with ten drawn chairs on it. Four small tools, one finished reel: `reels_motion/r_new_boss.py`.

| File | What |
|---|---|
| `roof_plate.py` | the empty place: some 45 frames of the take turned onto one by the far background (SIFT, he is masked out), median of what he does not cover. Here he covers everything in some frame but only a patch of floor stayed hidden |
| `roof_ink.py` | the place as a stage: `View(q, x, h)` is a window into the filmed picture (a shift lens, uprights stay upright); below the filmed edge the deck is painted on, board by board, in true perspective; light bars of the slats; soft shadows; `pen()` draws Blender models (`chair_ink_make.py`) as ivory paper with dark lines through `blend_ink.solve`; `front()` puts the near post back in front of them |
| `known_cut.py` | his cut-out when the background is known: hair against bright sky is a mix of two known colours, so it is solved, not guessed. 1 to 2 s a frame |
| `bare_room.raw` with the plate | close shots: the roof goes on above the filmed picture without his flying hair being repeated |

## What made it work
- **Bend the scale, not the picture.** The real lens hung at face height, chairs would have hidden each other. Nobody can measure a deck: with `HC = 2.4` the same pixels are seen from 2.4 m and every chair at a table of ten is visible.
- **Dark ground behind his hair.** He is set lower than he was filmed, so his hair ends before deck and shadow, never before sky or white paper. Table legs are thin for the same reason. Tufts that catch the sun are cut a few pixels outside the hair.
- **White paper, dark line** instead of white line on black paper: in daylight on dark wood this is what reads at 6 cm. No dimming of the place needed.
- **The post in front** (2 m from the lens, its foot is below the frame) gives depth for nothing.
- Chairs are discs on castors with a wish, a spin and a lean (`World` in the reel). Running chairs lean into the run and look where they go: that is the whole acting.
- Shutter: six drawings a fast frame, a third of the frame long. Fewer show as separate ghosts.
- The strongest moment has nobody in it but the chairs. Then even the push of the lens and the hand of the pen stop.

## Traps
- A hand with something in it hides at the edge for five frames. Look at EVERY frame he is seen in, at the whole source picture, then at the crop.
- Previews of close shots must be made at 1080 and reduced: `bare_room` blends over a fixed number of pixels.
- `caption` lines: `read` prints the seconds a word. Fast speech: two lines, the first stays while the second arrives.

## Added for the final
- **Instagram covers the lowest 380 pixels.** A selfie ends just below his chin, there is no chest to raise him on and none may be invented. `ledge()`: a piece of the filmed cedar wall with its steel rail, large and out of focus, stands in front of him from y 1490 down. His chin stays above 1500, the post text gets a quiet ground, the wide shot gets a foreground.
- Check the chin in every frame (landmark 152 of `face.npz`): where he bends so low that it leaves the filmed picture, cut to the chairs.
- `known_cut` with the 478 points: his face is never touched. Round it, what equals the known place becomes transparent; strands in the sun lose the colour of the sky; sun on the seam of the shirt goes. Above the brows only hair may stand outside the face, and hair is dark. The forehead is kept as one smooth piece with the face: a rule by skin colour cut holes into it.
- His shadow (`kind='him'` in `shade`) falls back along the light bars, soft.
- Words over a bright lattice: the lattice above his head goes out of focus and a little darker, no box behind the letters.
