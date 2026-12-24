# shadow_people: people who are only shadows on his real wall

`import shadow_people as SP` in a reel. Worked example: `../reels_motion/r_board.py` (a man with ten arms in a bright treatment room; nine scenes, full daylight). `SP.scene`, `SP.person`, `SP.pose`, `SP.lamp` are all you need; the header of `shadow_people.py` lists the rest.

## The one idea
Nobody is drawn. There are real bodies in the room (skinned, in suits, about 25,000 triangles each), one lamp, and the real wall measured in metres. What you see is what the lamp cannot reach. So everything that makes a composited shadow look fake is simply not there: it breaks over the corner, climbs onto the ceiling, darkens the real trolley, gets large and soft when somebody walks toward the lamp and small and sharp when he touches the wall. He stays in front, untouched.

## How it works
1. **Room.** `SP.room(vl=, vr=, corner=, top=, lens=, ledge=)`: six numbers read off one frame (where the lines of each wall meet, the foot and the top of the corner). They give the focal length, the tilt and six true planes. Check: draw `room.pl` over the frame.
2. **Bodies.** `../longform/sims/shadow_people_cast.py`: MakeHuman base body, morphs, skeleton and weights (all CC0). Clothes are made here: straight trousers, a jacket that hangs from the shoulders, shoes, hair as thickness on the skull, glasses, a bun. A shadow is only outline, nothing else is worth modelling.
3. **Acting.** A pose is a dict: hands and feet are targets, elbows and knees solve themselves. `keys`, `blend`, `alive` (breath, weight, a wandering head), `stroll` (walks a path without sliding feet), hand props (`case`, `card`, `pen`).
4. **Light.** The bodies are painted once from the lamp's eye (a 60-line C core). Edge = lamp size x (1/distance to the body - 1/distance to the wall), so softness is computed, never chosen. Every plane then looks up that one picture with its own 3x3 matrix.
5. **Room paint.** `tall_room` grows the picture upward: same wall, a true ceiling edge, the window frame running on to its vanishing point. The real footage stays the picture wherever it exists.
6. **Contact.** `SP.aim(x, y, lamp, Z)` = where a hand must be so that its shadow touches pixel (x, y): that is how a shadow signs in real ink. `stand(x, scale, lamp)` = where to stand so that the shadow is there and that big.
7. **Real things move.** `../longform/sims/shadow_people_room.py stool`: the stool is cut out in two layers (what stands on the floor, the seat), the place behind it painted in. It rolls by itself; the seat gives 3 cm when nobody sits down on it.

## Cost (CPU per frame, everything about the shadows)
270 x 480: 25 ms. 540 x 960: 80 to 160 ms. 1080 x 1920: 190 to 360 ms (four people, motion blur included). The bodies are the cheap part, wide blurs the dear one, so the light picture is kept at 62% size: every edge is soft anyway.

## Rules learned
- **Silhouette first.** Elbows out, daylight between arm and body, heads in profile. Two bodies that overlap are one blob: give each 500 pixels or let one lean, sit or turn.
- **Same size, whatever the wall does.** Walls run toward the lens, so ask for pixels per metre (`stand`) instead of metres.
- **A low lamp makes them tall.** Lamp at 0.6 m: heads rise above his, feet stay out of sight. Lamp in line with the lens: shadows look as drawn. Lamp to the left: his own shadow appears beside him, which proves the light.
- **One arrival at a time**, on its word, then a hold. The first one gets the picture for himself: 2.6 s in, 2 s of nothing.
- **Fast silhouettes strobe** at 24 frames. Shadows are sharp black shapes: they need real motion blur (built in: bodies between shutter open and close, the whole light when the sun runs).
- Density about 45% of the wall's light, a little bluish, weaker near the window. Darker looks like paint.
- Dashed line = somebody is missing, filled shadow = somebody is there. Dashes of 85, gaps of 40 source pixels, only down to the shoulders.
- Ink on a white wall is near-black, one word at a time, gone when read.
- Limbs only (`only='arms'`): when people stand in line behind him their heads must not show.

## Stolen, with thanks
(X) = only a search extract was read, (M) = from memory, page not reachable from here.
- Bodies in line behind each other become one creature: the dance company Pilobolus, whose shadow work began with five or six bodies and a projector trying to be a car (X): tdf.org/on-stage/tdf-stages/pilobolus-turns-shadows-into-dance
- Distance between lamp and screen is the whole trick, size and softness follow from it (X, said of another shadow group on the same search page).
- A cut-out can only act with its contour, so the poses come first: Lotte Reiniger's cut-out films, "photographed movement by movement" (X): bfi.org.uk/sight-and-sound/features/scissors-make-films-lotte-reiniger-creating-her-magical-animations. The rule about contour is ours, from looking at our own frames.
- Search the blocker, then size the blur: percentage-closer soft shadows, Fernando 2005 (M).

## Checks
`python3 shadow_people.py check NAME [T0 T1]`: pops and flicker of the shadows, frame by frame (`flow_meter.py` sees only ink and will report a dead hold). Fast limbs show up too: read it for single frames far from any movement.

## Tried and dropped
- Giant arms (lamp close): clumsy, hands leave the picture. All eight hands must be visible.
- Five people around one shadow for the four "ifs": a grey mass. One figure that acts, and dashed gaps, say it better.
- His shadow pulling the stool with a third arm: unreadable. The stool that rolls by itself is stronger.
- Thumbs up as a shadow: a duck. An open hand on his shoulder instead.
- The rebuilt set with parallax: not here. In daylight the untouched footage is the best background there is.
