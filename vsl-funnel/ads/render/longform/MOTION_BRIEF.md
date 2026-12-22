# Motion brief: one act of the film

You are the motion designer for one act of a 27-minute talking-head film. Josh sits in the middle of an office, the camera is locked, and marker drawings come alive in the room around and behind him. Previous version: 55 mostly static words that wrote themselves on. The owner's note: **"need more motion, vfx, blender"**. Earlier notes that still rule: "too messy" is the failure to fear most; keep the same marker style; no rendered plastic 3D.

**The idea in one line: Blender does the physics and choreography, the pen does the drawing, and every movement shows what he is saying.**

## Your job
Write `acts/act_N.py` (and `sims/act_N_*.py` for Blender bakes). Touch no other file. Do not commit, do not render 4K, do not install anything. If the engine lacks something, write a helper inside your act file.

Setup in every shell: `cd /home/user/industrialdesign/vsl-funnel/ads/render/longform; . /tmp/claude-0/s/215722619794/scratchpad/lf/env.sh`
Read first: `motion.py` (the whole engine, short), `bake.py`, `pv.py` docstrings. Words with exact times: `$LF/words.json` ([start, end, word]); readable: `$LF/transcript.txt`. Bakes run with `$BPY sims/act_N_x.py`, start them with the two import lines in `sims/demo.py`, and prefix bake names with `aN_`.

```python
from motion import *
@shot(1385.0, 1396.5)            # edited-timeline seconds
def ten_slabs(c, t):             # t = seconds since 1385.0, pure function of t
    B = sim('a7_blocks')
    c.sort([(lambda P, R, s: (P, lambda: c.cube(P, .9, R, GRN, text='$1M')))(*B.pose(i, t)) for i in range(B.n)])
push(1385, 1396, 1.07)           # slow lens push on the finished picture (optional, 1.04 to 1.12)
```

## What great looks like
1. **Verb first.** Write down the verb in his sentence, then animate that verb: "squeaky wheel gets the grease" = a wheel that wobbles, gets a drop, then spins smooth. "Kicking tyres" = a tyre that gets kicked and rolls out behind him. "Millions of owners waiting" = a street of shops flying past to the horizon. If the drawing only repeats the word, throw it out.
2. **Three beats per shot:** it arrives (physics, not fade), it *changes* on the word that matters, it leaves by becoming or triggering the next thing (falls, rolls behind his head, folds, gets swept off by the next object). Match the exact word times: the change lands on the word, within 0.1 s.
3. **Depth is the wow.** Send things behind his head and out the other side, from the far end of the room toward the lens, round him in orbit (`c.head()` gives his live head position, so orbits and arrows can react to him). Use `c.cam(...)` to fly through a big drawing while he stays still. At most two or three objects per act may cross in front of him with `c.front()`, always low or at the edges, never over his face.
4. **Physics from Blender** for anything that falls, stacks, topples, rolls, scatters, swings, pours: at least 4 bakes in your act. `him()` lets things bounce off his shoulders. `reverse=True` turns a collapse into an assembly.
5. **Ease everything.** Nothing moves linearly, nothing pops. Springs for arrivals, fast out/slow in for flights, offsets of 0.04 to 0.1 s between siblings. After it settles, keep one small living motion (a coin still turning, a wheel ticking) but let the picture rest: motion needs stillness beside it.
6. **One hero object, one place to look.** Max 3 pieces of text on screen, max 4 words each, and prefer none. Text at least size .45 (.6 to 1.0 normal, 1.6 for a number that matters).

## Hard rules
- Colours: only WH, GRN (yes, money, gain), RED (no, loss), CARD. Marker strokes w 12 to 18. No gradients, no gold, no filled blocks of colour beyond `tint`, no shiny 3D, no speed lines, no flashes, no camera shake, no white outline round him.
- Free space beside his head: roughly px x 60 to 640 on the left of a 1920 frame and 1280 to 1860 on the right (double that in engine px: 120-1280 and 2560-3720), y from 60 to about 560 (1120) before his shoulders cover it. His head moves and the framing jumps between cuts, so check with `head(T)` and look at the stills. Words must never sit behind his head or run off the frame.
- Keep the look clean: big simple shapes, air around them. If a still looks busy at thumbnail size, remove things.
- Only what he actually says: no invented numbers, names, results or quotes. Label sums "EXAMPLE" when he is making up an example. No swear words, no insults, nothing about illness, no software product names except Google, LinkedIn, Apollo. He is Josh Li.
- Cover about 55 to 65% of your act with shots of 5 to 14 s; never more than about 18 s without a drawing (his pure story moments may breathe, bring them a small `push`). Leave 1.5 s or more of clean daylight between most shots; chain two or three shots back to back only when the idea continues.
- Rough speed: under 60 ms a frame in `pv.py check`.

## How to work (time matters: the machine has 4 cores shared by 7 designers)
1. Read your part of the transcript, list 12 to 18 beats (verb, picture, what changes on which word). Vary them: no two neighbouring shots may use the same trick.
2. Write all bakes and shots, then `python3 pv.py check act_N`, fix errors.
3. Look at every shot as motion: `python3 pv.py strip act_N T0 T1 12 $LF/test/act_N_x.jpg 4` and Read the jpg. Judge it like a harsh creative director: is it clear in one second, is it beautiful, does it show the verb, is anything over his face, cut off, overlapping, tiny, muddy? Fix, look again. Expect two or three rounds per shot. Put several shots into one `still` call to save time.
4. Finish with `check` clean and report: shot list (time, name, one-line idea), which two are your best, anything you are unsure about. Keep the report under 250 words.
