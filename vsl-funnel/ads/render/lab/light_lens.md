# light_lens: light, shadow and lens for drawings in his room

`import light_lens as LL` in a reel or act. It hooks itself into `motion.HOOKS` and costs nothing on frames that do not use it. The header of `light_lens.py` lists every call. Worked example: `../reels_motion/r_bragging.py` (ten shots).

## The one idea
The office is 11 flat planes, a drawing is a flat sheet at a known depth, he is a flat cut-out at a known depth. So **light + sheet + wall = one 3x3 matrix**. Shadows, light shafts and reflections are all the same small sum. They break over the pillar, stretch over the ceiling and get softer with distance because the geometry says so. Nothing is painted, so nothing has to be animated by hand: move the lamp and the picture tells the story.

## What is there, best first
| Call | What it does | Where it is used |
|---|---|---|
| `LL.ghost(c, y)` + `LL.light()` | **A shadow that lies.** An invisible object throws the shadow of what somebody believes: a tiny shop has the shadow of a tower, a small man has the shadow of a king. Raise the lamp and the shadow shrinks to the truth | 0 to 7 s, 51 to 57 s, 58.6 to 60 s, last second |
| `LL.light(spot=, haze=)` | **A beam in the air**, cut by him and by the drawings. `LL.click / LL.clunk` are real switch-on and switch-off curves. `reach=` keeps it inside a small space, such as a thought bubble | three lamps going out one by one, 63 to 66.5 s |
| `LL.light(him=True)` walking round him | **His shadow walks round the room** like a lighthouse while a line draws itself | an earlier ten-years shot (commit `b5dcd2e`). The ten strips of the tag said it better, so it is free for another reel |
| `LL.dim(c, .8)` | Everything the lamp does not reach goes darker, so one lamp throws a black shadow | frame 1 |
| `LL.house(far, mid, near)` + `LL.sun()` | The office's own lights go out in three banks, from the back wall to the ceiling over his head | "ain't no one going to buy it", 14 to 16 s |
| `LL.lens()` + `with LL.layer(c, y)` | **Rack focus** with real blur discs on drawings and room. He always stays sharp | focus walks from year 1 to year 10, 23 to 24 s; from the white tag to the green one in strips, 73.7 s |
| `LL.level(c, y)` | A laser level: one true height on every surface it meets, with a step at the pillar | "above market rate" |
| `LL.trail`, `LL.run` | Light painting: where a light has been, thinning and cooling. A line drawn by a moving lamp | payments, the shop in the toilet, the knife |
| `LL.gloss` | The ink mirrored softly in the pillar and counters | under the big green pile |
| `LL.wall(c, 'pillar').rect()/.px()`, `LL.board()` | Write ON a real surface; the pillar becomes a blackboard | tested, looks good, not needed in this reel |
| `LL.cut`, `LL.decal` | Shapes with holes that let light through (lit windows in a shadow); lettering that can be sliced with the thing it is written on | tower, the ten slices |

## Cost (CPU time per frame, both passes together, measured while the machine was twice overbooked: read it as an upper limit)
| | 540x960 | 1080x1920 |
|---|---|---|
| one lamp with shadows | 45 ms | 60 ms |
| two lamps, king's shadow, beam in the air | 85 ms | 115 ms |
| four lamps with beams, one after the other going out | 75 ms | 85 ms |
| house lights in three banks | 95 ms | 120 ms (first frame 400 ms more) |
| rack focus, room part | 20 ms | 40 ms, plus 5 to 15 ms per blurred sheet |
| worst: four beams inside the growing thought bubble, 0.9 s long | 160 ms | 160 ms |

The target was 80 ms at 540x960. Single lamps and the row of lamps make it, the house lights and the two heaviest shots do not.

## Rules learned
- **One lamp tells the story.** Every shot has one light that moves or switches, on the word. Two moving lights are a disco.
- A shadow needs **a filled shape**. Thin marker lines throw thin, dirty shadows: use a `ghost` with a solid shape and leave the drawn figure without `cast`.
- **The shadow is the same object.** Give the ghost the same moving frame as the drawing (`fr` in `delusion`): the shop leans 2 degrees and a whole skyscraper leans. That keeps the first three seconds alive with almost nothing moving.
- **Black shadows** need two things: `LL.dim`, because a big white drawing lights the room and fills its own shadow, and a very small bulb (`size=.005`), because lit windows blur light into it. Measured in frame 1: 30 grey levels before, 15 after, wall beside it 93.
- **A drop has three parts**: the weight comes off (the shop falls back), the string goes tight (it is yanked over and hops), it settles at a new, worse angle. Without the first part it is only a move.
- **A card that turns over** changes sides when it is edge on to the LENS. At the side of the picture that is up to 17 degrees away from 90, and it pops if you use 90.
- **Same number, other shape**: put both in one picture and nobody has to explain it.
- Lamp close to the object and low = big shadow above it. 1 to 2 units in front, a little lower than its foot. `size` .02 to .05 for a readable shape, .3 and more for mood.
- Let a beam start outside the frame or at a drawn lamp. A beam that starts in empty air looks like a pencil.
- **Something that goes round him**: split it by height on screen, not by depth. Only what is below his chin goes in front (`infront` in `r_bragging.py` at commit `b5dcd2e`); beside and above his head it runs behind him. He leans, and a line that was free in one frame is on his cheek in the next.
- White light at a = .8 to 1.2 on the room. Green light almost none (.02 per item): the engine already lights the room from the ink, and a green room looks cheap.
- **Cut on the jump cut.** `jc(t)` in `r_bragging.py` finds the nearest cut in the footage. A size change one frame beside it shows as a double jump.
- **`stay(size, t, t, ...)`**: over a jump cut inside a wide shot he moves and the room stays. Without it the pillar jumped 200 px under the drawings.
- A shot that ends on a hard cut must draw nothing after it (`if T >= K: return`), otherwise the old ink lingers for 0.4 s over the new picture.
- Things that fall: faster and faster, then the string catches them (`fall`, `catch` in the reel). Constant speed looks like software.
- Hang every cue on a word with `at()`, never on a typed second. The story cut changed halfway through and only a few lines had to move.

## Checking light
`flow_meter.py` does not see light. What found the real faults: `lab/light_lens_check.py bragging 26.8 29.5` (average brightness of 24 room tiles per frame, looking for a tile that jumps and jumps back). It found two things the eye missed on stills:
- a lamp passing through the ceiling: 62 grey levels in one frame. Lamps now glide along under it;
- nine knife cuts with nine short lamps: a flicker of 20 grey levels. Now one lamp sweeps along all nine.

Every drawn part of the reel has been checked: nothing goes there and back by more than 1 to 5 grey levels (5 = the lit windows of the tower sweeping past at 75.5 s), except 7 at 27.78 s, which is the jump cut in the footage. Single big steps are the switch-offs, on purpose.
Run `flow_meter.py` between two cuts (`flow_meter.py bragging 48.5 56.8`). Over a hard cut it counts the new picture as a POP, which drags the score down for no reason. Scores that way: 86 to 100, ten shots.

## Tried and dropped
- `echo()` (long exposure of a whole drawing): 26 copies of a tag make a net of lines, and it costs 100 ms and more. Trails of two or three points read better. It still works, use it for simple shapes.
- Mirror image in a dark floor (`layer(mirror=)`): pretty, but it lands exactly under the captions.
- Reflections in the back windows and the low wall: correct, and invisible. Drawings above eye level reflect out of the frame. Only the pillar shows anything.
- Frosted or refracting glass as a transition: not built. No line in this reel asks for it.
- A lamp per event. Several short lamps close together always flicker.
- Four slow axes at once (tag, light, shadow, camera): messy. The camera now holds still while the light moves.

## Needs from the engine
1. `ctx['albedo']`: the plain room picture before grading. I wrap `Room.view` to get it, which works but is a trick.
2. Shot envelopes for `c.fx`: ink fades at the end of a shot, its lamps do not.
3. A `hard=True` option for `@shot`, so ink ends on the cut without a guard in every shot.
4. `lab/retention_retime.py bragging` stops with `AttributeError: 'list' object has no attribute 'get'` (it replaces `json.load`, and `vert.py` now also reads `retention_words.json` through it).
5. `flow_meter.py`: treat a hard cut in the footage as the end of a scene.
