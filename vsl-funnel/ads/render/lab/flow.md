# flow: transitions, camera, smoothness

## 1. The meter (`flow_meter.py`): run it on every reel before you call it done
```
. /tmp/claude-0/s/215722619794/scratchpad/lf/env.sh
nice python3 lab/flow_meter.py YOUR_REEL            # whole reel, 5 to 40 ms a frame, no footage needed
nice python3 lab/flow_meter.py YOUR_REEL 12.5 19 --png $LF/lab/x.png    # part of it, with graphs over time
```
It follows every pen stroke from frame to frame and prints the second, the place and the shot of each problem: POP (ink there or gone in one frame), JUMP, STUTTER, HARD START, DEAD STOP, FIGHT (three things travelling at once), STROBE (motion blur breaks into separate lines), DEAD HOLD, EMPTY (dark room, no drawing), CAMERA (tripod bump). `jerk x` = 1 is the smoothest possible move.

**Is it right?** I looked at 13 flagged moments in the approved film. 7 were real: a green funnel gone in one frame at 499.21, the text falling off a page at 506.80, a row of dominoes simply there at 42.67, a fallen card gone at 20.06, speech bubbles switching off at 40.58, a tap handle gone at 437.77, digits smeared into combs at 444.15. 6 were harmless (things coming in fast from the frame edge or from behind his shoulder, or two strokes mixed up). Filters for those went in afterwards and removed three; the rest can still turn up. So: look at the frame before you fix it.
**How to read the score:** the approved acts average 62 to 75, single shots 14 to 100. Aim for 85+. A POP or JUMP is always a mistake. A HARD START is right when something is hit, a DEAD STOP when something lands: leave those if the picture explains them.
**Not covered:** `marks()` and custom drawing through `c._do` (only seen in the "calm" number), and whether the idea is any good.

Usual fixes: POP -> draw it (`p`), let it come from behind him, from the frame edge, or out of another drawing. Vanish -> write it off (`e` in words, `p0` in pen), shrink it into something, or have something cover it. STROBE -> `flow.shutter`. HARD START -> `flow.antic`.
