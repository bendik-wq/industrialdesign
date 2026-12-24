# impossible: one object, two places to stand

An impossible triangle hangs over his head. The camera swings and it is *still* impossible. Then we step to his side and the very same beams are an open door, with real daylight in it. No morph, no swap, no cut: straight beams that never bend. First used in `reels_motion/r_impossible.py`.

```python
import impossible as I
D = I.Door(n=7, th=35, wd=6.6)                       # beam length in beam widths, degrees between the two places, width of the door in beam widths
@shot(t0, t1)
def turn(c, t):
    flow.still(c); y = 35 * ease((t - 1) / 2.1)
    D.draw(c, y, 0, 2.6, .86)                        # yaw 0 = the triangle, 35 = the door. x, z, size of a beam width (room units)
    D.draw(c, 18 * math.sin(t), 0, 2.6, .86, lock=True)      # it follows you: impossible from everywhere (up to about 20 degrees to both sides)
    c.words('100% VENDOR FINANCE', D.quad('sign', -2.4, 3.9, y, 0, 2.6, .86), 1)      # on the lintel, both places read it
    c.words('IMPOSSIBLE', D.quad('left', 1.9, 6.7, y, 0, 2.6, .86), 1, RED)           # on the side only the first place sees: it goes by itself
    q = D.hole(y, 0, 2.6, .86)                       # canvas px of the opening: show something behind it
```
`python3 lab/impossible.py OUT.jpg` draws ten views and prints how exactly the joint fits.

## How it works
1. **A picture fixes two of three numbers.** Depth is free. Every beam gets exactly the depth that stands it upright in the second picture, so the first picture cannot change (0.0000 px at every joint, checked by the script).
2. **The posts lean**, one away from us, one towards us. From the first place their feet fall on one spot and the near one hides the far one. Nothing is cut away (that is where the sculptures in public squares have to cheat).
3. **The hidden fourth beam.** The sill points straight at the first place. It is there from frame one, behind the foot, and nobody standing there can know. At the door it is what everything stands on, so it is the green one. All four corners at the bottom close as true mitres; that fell out of the geometry, it was not drawn in.
4. **The only lie** is one missing line at each corner, between two papers of the same tone. One degree off the spot the pen draws it. That crack is how the opening begins, and people see it before they understand it.
5. **Impossible from everywhere** (`lock`): the sections of the beams and the lintel turn like a solid, only the lean of the posts is solved again for each yaw. At yaw 0 locked and unlocked are the same picture, that is the moment to let go.
6. On the last 14 degrees the end of the lintel slides over the left post. In strict geometry the post stands in front of it there; it looks like a mistake, so the lintel wins. This is the one place where the drawing is kinder than the maths.

No perspective anywhere in the object: with it the two pictures are not both exact. The room behind it has the perspective, and it swings a third as far.

## Cost
Processor time, measured while eight people shared the machine: object with writing 12 ms a frame at 540x960, 14 ms at 1080x1920. A whole shot with puppets 36 to 73 ms and 57 to 87 ms. In the few frames of a fast flight the engine takes up to 24 pictures of it. The daylight in the door is one more view of the room, about 30 ms at preview size.

## What the reel taught
- **Write opinions on the sides that turn away and the name on the side that stays.** Nobody has to be told what changed.
- **Behind the door show the untouched footage.** His cut-out then stands on its own background, there is no edge to hide, and the room swings home to exactly the filmed view (`room_yaw`). The door is the frame, reality is the effect.
- The lintel must sit on the upper edge of the real picture (`vert.viewr(T)[1, 2]`), also while the camera goes through. Above it there is only invented ceiling.
- **It stands on his real thumb.** The foot of the triangle is nailed to the fingertip, the top is late (`hand()`): his small movements make it balance. He was looking at his own hand while he said "check out the deal", so now he looks at the deal.
- **Look, what is seen, answer.** The old man looks down, then two seconds of the untouched daylight picture: the same triangle, twice as big, on the same real thumb, with the words on it. He glances at it and then up into the lens. Then back, and the old man frowns. Same function, it only follows the size of the picture (`hand()` multiplies by `VIEW(T)[0, 0]`), leans away from the edge of the frame and never over his face (41 px clear or more).
- **Where his take jumps, the framing must jump too.** The engine gives every second take 7 percent, which two of my own sizes had cancelled out: 1 and 2 percent at a cut is a glitch, 11 to 18 percent is a cut. Print `vert.view(T)[0, 0]` on both sides of every cut. Where the size has to stay (two jumps inside the old man's shot) he blinks exactly on the cut, and the second blink turns the dollar signs back into eyes.
- A face that sways all the time says nothing. His glasses now tilt on "first ever" and straighten on the frown, and hold still in between.
- His arm really sweeps to the left in the last second. The door closes under it, and it looks as if he did it. Look at the footage first, then write the shot.
- A face needs two lenses and two eyebrows. The brows are the whole performance: one up = doubt, both down = no, both up and the glasses slip = amazed.
- A plain crowd seen from behind became four masks and one skull before it became people: any curve in the lower half of a head reads as a mouth. Give them silhouettes (bun, curls, long hair), no lines inside.
- One event per word: "impossible" is stamped on the beam, on the second "impossible" four cards turn to a red cross, "scam" is stamped on the other beam.
- **Bring one thing back into the real picture.** In the close daylight shot he says "impossible" again, and the same four red cards come up behind his real shoulders. Nothing else is drawn there, so one second of it is enough to tie his plain face to the drawn shots.
- The key falls behind his shoulder, and one cut later he really has something small in his hands.
- The loop: the door shuts 0.28 s before the end and what follows already is the first swing of the film, same angle, same speed.

## Taken from others (pages closed to this machine, read from search extracts)
1. **Move the set, not only the camera.** The table in *The Lord of the Rings* slid against the camera so that the trick with the two sizes survived the move: https://petapixel.com/2012/08/04/forced-perspective-shots-with-a-moving-camera-in-lord-of-the-rings/. Here the posts change their lean while the camera swings.
2. **Parts that are each possible, fitted to one view** (Wu, Fu, Yeung, Jia, Tang, *Modeling and rendering of impossible figures*, 2010): https://www.cse.cuhk.edu.hk/~cwfu/papers/ifrender/ifrender.html. They solve for a new view as well, by bending the figure; ours stays straight.
3. **Things only connect when they stand still, and you must think about what is behind** (*Monument Valley*): https://gamedeveloper.com/design/making-the-impossible-possible-in-i-monument-valley-i-. So: rest before, rest after, one move, and the hidden beam.
Also looked at: the triangle in East Perth, https://im-possible.info/english/art/sculpture/mckay.html, two-view wire art, https://cgv.cs.nthu.edu.tw/projects/recreational_graphics/MVWA, and Varini's rooms, where the picture off the spot is as good as the one on it, https://poeticmind.co.uk/?p=411.

## Tried and dropped
- A house as the second picture. It needs bent beams, and people would think of property; he talks about businesses. A door is three beams and an answer.
- The triangle standing on its base. Then the two real joints are at the bottom and it opens into an empty bracket.
- Cutting the near beam at the false joint, as sculptors do: one foot of the door ended in the air.
- The turn in the lenses of his glasses first, then large. It gives the surprise away.
- Half of the old man beside the open door, eyebrows growing with "thirty, forty year career". Funny, and it spoiled the best picture. Now it is forty strokes in the door posts.
- Raised arms and wagging fingers in the crowd: unreadable at phone size. Cards.
- Hatching on the dark sides: the tone of the paper already says which way a face looks.

## The studio as a set
`$LF/stage.json` holds a true box (floor, glass wall, back wall, right wall, two machines in front), solved from three vanishing points of the plate: focal length 2600 px, camera 12.7 degrees down, 1.2 m high. Depths are squeezed with 1/z' = A/z + B, which keeps planes flat and brings the far walls within reach of the lamps. The stairs behind his head, which no frame ever showed, are carried across from their visible half. `longform/sims/impossible_studio.py` builds all of it again from the plate, bit for bit.
