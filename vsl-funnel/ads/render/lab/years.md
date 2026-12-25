# years: ten years pass in the real room, he stays in the light he was filmed in

`years.py`, worked example `../reels_motion/r_unicorn.py`. The picture stays the filmed picture (no dark set, no rebuilt plate). Only its light is multiplied, never his.

## How
1. **Solve the room.** `G = Y.Room(vpa, vpb, corner, ceil, pane, bar)`: two vanishing points and four clicked pixels give the lens, three axes and metres. `G.px(s, t, h)`: s along the sun wall toward us, t away from it, h up, origin in the corner under the window. Draw the grid over the frame once; it must sit on ledge, skirting and ceiling edge.
2. **Hold the room still.** The stand's head turned after him by up to 5 degrees. `python3 years.py track W/N REEL REFFRAME` (ref = source frame of the clicked pixels) finds the three angles in every 4th frame (0.2 to 0.36 px median of 960). `Y.locked(T, size, left)` is a camera in which the room does not move and only he does; `Y.place(T)` puts ink on the wall exactly, turned lens included. All wide shots then share one stage, so cuts between takes do not jump.
3. **The room goes on above the picture**, in daylight: wall downward lines, ceiling and window frame along their true vanishing lines from the picture's own top rows (`above`). No plate, no dark fade.
4. **Sun.** `clock(T)` = days (`Y.clockwork(keys, start, stop)`: speeds that glide, `stop` lands it on an hour). The panes are projected along the light on to the wall; `cast(c)`, everything the reel draws, is drawn once more small and becomes the shadow (one homography); `ghosts(T)` throws a shadow of something outside the window: the unicorn. `CFG['light'].mood` = one special hour.
5. **No flicker.** Slow days are shown one by one. Beyond that the shutter stays open for one whole day (26 moments of it averaged), opens and closes over a third of a second, one faint sun keeps running so that shadows still sweep, and the light breathes from cold to warm 1.45 times a second (about 13 % swing). Largest step from one frame to the next, average gain of the whole frame: .12 in the first ten years, .20 in the second (the second morning).
6. `Y.install(G, clock, mix, cast, shelf, ghosts, wall)`. `mix(T)` 0 = untouched picture.

Cost at 1080x1920: 0.40 to 0.76 s CPU a frame, light and drawing together, measured on eight frames (matte and reading the 4K source not included). `$LF/room/years_*.npz` must exist (step 2); `stage.json` planes are not used.

## Learned
- White wall: figures need a dark contour and light faces. Dark faces with white eyes and a white moustache read wrong at once.
- `M.lit` must stay under .996 or the bench throws the untouched picture away and his hair gets a black ring (capped at .99).
- Ink that lies on the wall (tally) must not throw a shadow: `if getattr(c, 'shadow', False): return`.
- A shadow is only readable where its light is larger than the shape: for the unicorn the window counts as taller than it is, for two seconds.
- The horse walks on the ledge toward the corner, so its shadow runs the other way and both meet. That is the true geometry and it is also the joke.

## Stolen from
- Holy-grail time-lapse practice: drag the shutter when time gets fast, or the picture strobes.
- The walk through the seasons in "Notting Hill" and the marriage in "Up": one frame, one person, only light and things change.
- Sundials: the thing that is waited for (the price tag) is the hand of the clock.

## Dropped
A hanging shelf parallel to the lens (looked pasted), a cobweb, ribs on the horse (zebra), hair cut by brightness against the white wall (`matte.hair_gaps` is better), a camera that follows his face in wide shots.
