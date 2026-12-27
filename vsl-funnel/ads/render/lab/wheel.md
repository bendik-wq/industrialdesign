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
