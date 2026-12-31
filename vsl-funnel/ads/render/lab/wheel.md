# wheel: the year wheel, a zoetrope that carries live speech

`wheel.py`. Twenty flat pictures on a drum. Picture j shows frame j of the cut; in frame n the drum stands at `phi(n)`. One panel a frame: the panel in front always shows the sound's own frame, he speaks in sync, upright, untouched, and the wheel looks as if it stood still. No 3D frames.

```python
phi, v = wheel.speeds([(0, 1.), (388, 1.), (389, .97), ...])       # (frame, panels a frame), straight in between
W = wheel.Wheel(get, phi, size=(1080, 1920), panel=(800, 612), axis='h', dist=3.4); picture = W.frame(n)      # get(j) = graded panel for cut frame j, any size
python3 wheel.py test OUTDIR SRC.mp4 h ; python3 wheel.py flicker FILE.mp4
```

- **Lying drum (`axis='h'`), not standing.** Tested both with him: standing, the frame shows one and two halves and reads as a video wall. Lying, five pictures stand above each other between two wooden rims that run together above and below: a wheel at first sight, and it fills an upright picture.
- **Speeds.** 1 = in sync. Under 1 he plays that much slower than the sound (.97 for a second = one frame late): short stretches only while his mouth is in front. `smear(v)` gives the open shutter.
- **No strobing.** Between .2 and .9 the shutter is open for one whole panel: light and dark of a panel run into even streaks. With an honest shutter (one frame long) 26.8 % of the picture flashed more than three times a second, with this one 4.4 % (danger from 25 %). Last slow stretch: start at .08 or less, faster than that one picture after the other hits the eye. Do not go round the smear with your own shutter.
- Light: each flat panel by its own angle, a lamp on the one in front, .2 left for the others. In the smear the light belongs to the place, not to the panel, else the edges flash.
- `phi` must end on a whole number if one picture shall stand upright in front.
- 0.43 s a frame at 540 x 960 on a busy core with the grade inside `get` (.2 s of work).

## The machine (`wheel_room.py`, `wheel_room.c`): the same wheel as a thing in a dark room
Used by `reels_motion/r_wheel.py`. A small ray tracer in C (compiled by itself into `$LF/tmp`, one thread) for exactly this object: twenty prints on curved paper with a white edge between steel rails, two walnut rims that stand proud of the paper, forty turned spokes, hub, axle, steel stand, boards, panelled wall, one lamp (outside the picture: seen from behind on its cord the shade read as a noose, never show it). True shadows, thin lens, open shutter.

```python
R = wheel_room.Room(); cam = wheel_room.look(yaw=20, pitch=3, dist=2.3, f=1200)      # a circle round the front print, lengths in prints
L = R.render((1080, 1920), cam, {j: [None, half, quarter, eighth]}, phi, k=shutter, kr=1., light=dict(lpow=1.2, lsig=.35), spp=20)      # -> linear BGR
```

- **Prints and spokes stand, the wood runs.** Pictures and spokes turn by a full step a frame and seem to stand (twenty spokes, one step: the wagon wheel everybody knows from films). The rims get the real open shutter (`kr` = speed), so their grain runs to streaks, comes back when the wheel tires and stands still when it is dead. The turned beads stay visible at any speed.
- **Never out of sync.** `content(n)` in the reel says which frame of the take hangs on print j: the one that is spoken when j passes the front. So he stays in sync to half a frame while the wheel creeps at .94. The contents of the strip may only change while a whole print passes in one shutter (`SW1`, `SW2`): nobody can see it.
- **Light:** `lamp`, `aim`, `lpow` (1 = the front print as it is), `lsig` width of the beam in radians (.35 only the front print and its neighbours, .8 the whole machine), `amb` breath of the room, `wallg` pool on the wall (needed behind the spokes, else they are black on black).
- **Views that work:** first frame: yaw 30, pitch -3, dist 4.4, f 1720, the front print in the left half, hub and spokes in the right one. From the front (yaw under 20) one sees a strip of film before one sees a wheel; yaw 31, dist 12.5 (whole machine); yaw 36, pitch -12, dist 5.6 (both hubs and the axle, low); dist 4.2, f 9000 (one print fills the picture).
- **The front print is the brightest:** the lamp hangs above and favours the one over it; `gain` per print (.70 for the neighbours) puts that right, smooth in j - phi, so nothing jumps.
- **Words:** two seats only, over the wheel in the dark or on his chest when he alone fills the picture (lowest ink above y 1530, Instagram covers the rest). Prints wander, so a line over them always ends up on a face.
- **Time:** about 6 to 15 s a frame at 1080 x 1920 with 20 samples on a busy core, 1 to 1.5 s at 270 x 480. A pixel stops after 6 samples if they agree (`tol`).
- Crop prints with the aspect of the paper (1.3608), else he is squeezed: the first test in `wheel.py` did that by 16 %.
