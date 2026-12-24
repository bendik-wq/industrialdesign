# climber: a drawn stuntman who works on the real walls of a real room

A small ink man grips a real brick edge, stands with one sole on each side of a real corner, pulls on a real treadmill and lets a washing machine down on a rope into the place where the real one stands. Size, perspective and shadow come from the room, weight comes from physics. First used in `reels_motion/r_spider.py`.

Files: `lab/climber.py` draws him, `longform/sims/climber_move.py` moves him, `longform/sims/climber_parts.py` is his body (and the washing machine, the cap, the mug), `longform/sims/climber_spider.py` is one whole reel of acts to copy from.

```python
# 1  the place, once, in world units of the solved footage (solve.py, world.py)
BACK = K.Face(K.plane(point, normal), corners);  PIPE = K.Pipe(a, b, r);  TUBE = [((x, y, z), share), ...]        # real wall, real pipe, real lamps
# 2  the act: what he holds and when. Nothing else is posed by hand
a = Act('C1', 4.4, 3.4)                                          # name, his height in world units, seconds
a.hold('hr', 0, 1.80, hand_round(PIPE, 7.5, side, S));  a.hold('hl', 0, 1.0, hand_on(LEFT, u, v, S));  a.hold('fl', 0, .5, toe_on(LEFT, u2, v2, S)) ...
a.carry(LEFT.n, arm=.9, leg=.76, off=.17)                         # hips and shoulders find their own way
a.finish(look=[(0, wall), (.55, lens)]);  a.key('grit', (0, 0, 'step'), (1, 1, 'step'))
rope = swing(hips, 11.5, load=dict(half=(2.2, 2.2, 3.1)), planes=[...])['rope'];  a.save(rope=rope)              # -> $LF/sims/cl_C1.npz
# 3  the picture: a pure function of time, a single frame works without the ones before it
with W.on(c): t = K.take('C1'); R = t.man(sec); K.scene(c, [(R, t.S, 'me')], [K.rope(t.get('rope', sec))], faces=[LEFT, BACK], lamps=TUBE, solid=[PIPE.solid()], w=14)
```

| | |
|---|---|
| `hand_on, palm_on, hand_round, hand_rope` | fingers over a brick edge, flat hand, fist round a real pipe, fist round a rope |
| `sole_on, toe_on` | whole sole against a wall or floor, toes on a brick edge with the heel in the air |
| a hold may be a function of the moment | a hand on a thing that moves (rope, mug, his own hip): `lambda i: hand_rope(P[i], d[i], back, S)` |
| `carry(n, arm, leg, off, lam, hips=, chest=)` | how stretched he likes to be, how far the hips stay from the wall, how lazy he is, a few wishes |
| `swing(A, L, B or load, planes, g)` | rope with true length, a box with true swing, real walls it bumps into. `pull` = how hard it pulls |
| `scene(men, items, faces, lamps, solid, ...)` | everything in one depth buffer: a real pipe in `solid` hides him, `faces` catch his shadow |
| `look` | `me` black hair with a fringe that swings, `mate` white shirt and short hair, `new` a cap he can take off |
| `washer(3x4)` | the washing machine, 1 = its width. Over a real one: fit it in the frames where it lands, not in the whole shot |

## Why he has weight
1. **Holds first, body second, limbs last.** The holds are fixed points of the real wall. The path of hips and shoulders is worked out for the whole act at once (least squares on acceleration), so he leans over *before* a hand lets go, because the next hold already pulls at him. Nobody has to key that.
2. **Every pull is answered.** Rope tight: body leans the other way. A hand takes over: he sinks a little, 60 ms later. The load lands: he is suddenly too light and comes up.
3. **Elbows and knees remember.** Without memory they flip over when an arm gets straight. With it they turn at most a little per moment.
4. **The hair is always late.** One strand on a spring says more about his movement than ten lines.

## What glues him to the wall
- The tight dark line where skin touches brick (`ao`), then the soft shadow from the *real* lamps, sharp near the wall, wide far from it. Without them he floats, whatever else is right.
- Real things in front of him. One arm that goes behind a real pipe is worth all the shading.
- The courses of the wall as his ladder: hands and toes land on real joints (`course(k)`).
- Measure the place in a straightened wall, not in one frame. If the bricks stay sharp when you average 300 straightened frames, the plane is right.

## Learned while directing him
- A leg behind a pipe looks like a leg cut off. Take the foot away from there before the body moves on.
- His face has to come to us at least once in every act, open mouth or bared teeth. Turn the chest, not only the head (`a.neck` limits it).
- One clear outline: arms away from the body, one knee out. Look at him as a black shape.
- Hold: look, *then* move. A small sink before every jump. 6 to 8 frames of pause are enough.
- At least a fifth of the picture tall on a wall, half of it when he acts.
- Things close to the lens get fat lines: `fat=1.25` stops them.
- Two on one rope: the lower one holds the feet of the upper one. That reads at once, two on a bare rope do not.
- Somebody who stands under a rope stands *next* to it, or it goes through his head.
- A caption never crosses a drawn face. Move the men, not the caption.
- He looks where he goes, over his shoulder (chest up to 45 degrees out of the wall, then the neck). A climber seen only from behind is a black helmet with legs.
- Two people who talk: each looks half at the other, half at us. Turned fully to each other one of them has no face.
- A cap is recognised by its peak, from the side. Held flat in front of the chest it is a ball. The peak is curved down at its sides, so there is a white wedge also when he stands in profile.
- Flat shade in steps must not sit on the edge of a step: a front that swings between two of them flickers. Light from straight above only.
- What falls needs a finer shutter: `flow.shutter(4)` only inside those few frames, or its lines stand there as a comb.
- On a hard cut of the footage the set must be there in the first frame (start the shot earlier, draw nothing before the cut), and inside the shutter nobody may jump over the cut: decide the room by the frame, not by the moment.

## Cost
CPU of one core for one drawing of everything (man, rope, load, shadows, real things in front), at 540 x 960 / 1080 x 1920: treadmill .08 / .10 s, trolley with two men .09 / .10, three men, rope and machine .11 / .13, up the wall .14 / .18, both walls .14 / .19, machine close to the lens .19 / .25. The engine makes 4 drawings for a calm frame and 9 for a fast one; the two falls (12 frames) take four times that. Soft shadows are worked out at an eighth or a sixteenth of the picture: two to four times quicker, the same to 2 steps of 255.
Bakes: all ten acts 25 seconds of one core (20 of them the 34 seconds of three men on one rope), 3.4 MB. To rebuild: `$BPY climber_parts.py` (topology of man, machine, props), then `python3 climber_spider.py` (acts), both in `longform/sims` with `$LF` set.

## Three things taken from others
1. **The centre of mass is the animation, the body follows it** (procedural movement of climbing and swinging apes in a small game: first a point that swings, then hands that find holds, then the body): https://www.gamedeveloper.com/programming/deep-dive-physics-based-animation-in-gibbon-beyond-the-trees
2. **A drawn figure belongs to a filmed room because of its shadow** (shadow mattes for hand-drawn characters, built from a rough inflated body and the real lights): https://pixl.cs.princeton.edu/proj/cel_shadows/petrovic2000.pdf. Here the rough body is a bundle of fat sticks.
3. **The real prop has to answer him, and two frames too late kills it** (how drawn characters moved real objects on set): https://nofilmschool.com/animated-characters-with-real-props. Here the drawn machine lands exactly in the frames where the real one is measured to a few pixels, and then it *is* the real one.

Also used: weight is effort against effect, not size (animation schools, search extracts); climbers keep three contacts and move the hips first (https://www.mdpi.com/2411-5142/11/1/103). Most of these pages were closed to this machine, read from search extracts.

## Tried and dropped
A tuft of hair on top (looked like a costume). Keyed hips (he slid instead of climbing). A black cap (invisible on black hair, now white). The load swinging in view while he climbs (two things to look at, now only the rope that pulls at him). A drawn machine high in front of the lens for the whole shot (a dark wall, now it hangs lower and its door is in the picture). One shot per room (ink faded across the cuts, now all rooms are one shot). A man standing in the middle of the machine's rope (it went through his head). A loose rope end over his shoulder (a bracket round his neck, nobody misses it). A lathe-turned dial (a corner of a square when it is close, now one round pen stroke).
