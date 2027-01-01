# Long YouTube intro, version 3: "He lifts his head"

`r_yt_intro3.py`, folder `R/yt_intro3`. 510 frames, 24 fps, beat = 10 frames. Version 2 stays as it is.

Why: version 2 was a film about a sentence. This one is a film about a man: about 30 shots instead of 75, he is there in the first half second and in about half of all frames, letters small and standing, one darkness, real skin colour for the first time on the drop.

## How he is made
- `take` cuts only the needed piece of each filmed frame out of the 4K files. `JOSH` holds take, frames, the point that stays fixed, scale, push and grade.
- Only crop, whole-picture grade and one falloff of the room (`fall`, applied before the grade, or dark walls turn pink). No cut-out, no relight, no warp, no interpolation. Filmed frames stand 2 film frames; the lift on the drop runs at true speed and then slows (`seq`).
- `follow`: the crop goes with his smoothed eye position, so a hand-held phone stands still. Use it only where the room is nearly black.
- No oval falloff round a head: it looks like a hole, and on a bright wall like a white outline. Use `side` (light falls off to the left and right) or a very wide, soft `fall`.
- `green`: bright green glass in the room is held down by its colour, over the whole picture, so that his face is the brightest thing.
- Frames are chosen by measuring (face landmarks: mouth opening, eye opening, gaze, height of the brows against the take's own middle) and then by looking. Raised brows ask a question; low brows answer. The last picture must look into the lens.
- On the drop his eyes, the lion's eyes and the close-up share one line, and the heads one size.
- Shadows are lifted three times in a test picture to look for blocks. 38 Mbit/s 4K is clean at 1 to 1.5 times.

## The rest
- Every picture that is not him goes through brightness only, then the green ink. One exception in the whole film: the arch on the sun, dark ember, 4 frames.
- `CHAIN`: one word = one thought = 2 or 3 pictures of the same brightness.
- Eye to eclipse: the middle of the iris is measured in each picture (`EYE`), the disc takes its place and size (`IR`, `ECL`). The filmed ring is cut off above and below, so its outer glow is made by the lens blur.
- 3D shots: the clean linear EXR, finished folder before `proxy` (`shot3d`); `FIRST` = picture of the render on the first film frame. Grain comes once, at the end. Bust 4-23, lion 4-13, chair 0-19, king 0-29.
- Rise: Josh from below, the Roman (`rome`, eyes on Josh's eyes, same distance), one strike (`strike`, its line laid on the strongest vein of the next shot), Josh before the marble.
- Day for night (rocket): square the picture, hold the sun down with the falloff.
- Look through enlarged stock for readable signs before grading. One hotel sign was cropped away that way.

## Type
InterDisplay Black. All small lines: capitals 5 % of the height, same place (`LOW`, lower middle). Only the deal block, "Twice." and the name differ. Never on the same frame as a new picture where there is time, never over his eyes. Under small letters the picture gives way a little.

## Checks
`check`: large light changes, flashes a second, shots that are less than half near black.
