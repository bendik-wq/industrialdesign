# Round two: ink in the real world

Round one built five reels in one rebuilt office. Now every shoot is a stage: a cafe, a street, a garage, a Pilates studio, a treatment room, a marble boardroom. You own **one reel and one new technique**. The technique must be something nobody has seen on a talking-head video, and it must be the *meaning* of the reel, not a decoration on it.

You are the director, the motion designer and the VFX artist. Your treatment (in your task) is a strong first idea. Beat it if you can, keep its heart if you cannot.

## Read first (20 minutes, it saves hours)
1. `.claude/skills/film-craft/SKILL.md`: craft, taste, what was tried and rejected (from the repo root).
2. `vsl-funnel/ads/render/longform/motion.py`: the engine (Canvas, timing helpers, hooks).
3. `vsl-funnel/ads/render/reels_motion/vert.py` (header + `cam`, `at`, `end`, `CAPY`, `MUTE`) and one finished reel close to yours: `r_maths.py` (Blender ink), `r_ghosted.py` (physics), `r_bragging.py` (light), `r_google_1000.py` (one flowing line), `r_hope_well.py` (letters that act).
4. The `.md` of the lab tools you will use: `blend_ink.md`, `physics.md`, `light_lens.md`, `flow.md`, `type_ink.md`. They are finished, tested tools: use them, do not rebuild them.
5. Handheld reels: the header of `reels_motion/world.py`. Locked reels: the header of `longform/stage.py`.

## Your folder
```
. /tmp/claude-0/s/215722619794/scratchpad/lfx/env.sh NAME        # LF, SRC, BPY (Blender 5.3 as a module), MPV and everything else for this reel
cd /home/user/industrialdesign/vsl-funnel/ads/render/reels_motion
python3 vert.py plan NAME                                        # the cut, every word with its reel time
python3 vert.py still NAME T,T,T OUT.jpg 6      strip NAME T0 T1 N OUT.jpg 8      clip NAME T0 T1 OUT.mp4      check NAME      hq NAME T,T OUT.jpg (full size, real cut-out)
```
`$LF` holds only this reel's footage (`clean.mp4`), his cut-out, `head.npz`, `face.npz` (478 face points a frame), `hands_*.npz`, exact words, clean voice. You write **`reels_motion/r_NAME.py`** (the reel), **`lab/TECH.py` + `lab/TECH.md`** (your technique, reusable, short), `longform/sims/TECH_*.py` (bakes), nothing else. If the engine is in your way, say so in your report; do not edit motion.py, vert.py, room.py, stage.py, world.py or another lane's files.

## Two kinds of place
**Locked** (`stage.json` kind `plate`): the empty room was rebuilt from the footage. He stands in front of it and the room has true parallax when the camera pulls back. Give it real planes (floor, walls, ceiling: `platebuild.py grid`, then `planes` in `$LF/stage.json`, format in `stage.py`) so lamps, shadows and writing on walls are true.

**Handheld** (kind `live`): the camera is in his hand and the running picture is the room. The camera was solved in 3D for every frame, so ink can be *nailed to the real place*:
```python
import world; W = world.get()
wall = W.wall(T, [(x, y), ...])                  # a real wall from an outline in source pixels (3840x2160) at reel second T
p = W.pick(T, (900, 330), wall)                  # the real 3D point behind that pixel
with W.on(c): c.path(...); c.say(...); B.draw(c, [...]); T.draw(c, ...)       # any tool, now standing in the garage or the street
with W.behind(c, mask): ...                      # real things in front hold the ink out
```
It slides, turns and is hidden by him exactly like the real walls. **This has never been done in our edits. It is the headline of this round.** Check it on a strip of ten frames: ink that swims by three pixels is worse than no ink.

**Light.** `@shot(dim=0)` keeps full daylight, `dim=.5` is dusk (the place stays real, the ink is crisp: the best look on handheld footage), `dim=1` is the dark set. Above the top edge of his picture the place melts into the dark by itself, in daylight too, so a tall frame with him natural at the bottom and ink above him always works. `"lift"` in `stage.json` sets how much light the dark set keeps (1 for bright rooms, up to 3 for dim ones).

**Sizes.** 1.78 fills the frame with his picture. On sit-down shots 1.0 is wide. On selfies his head is already big: .75 to .9 is the working size, 1.78 is a brutal close-up (use it once or twice, for a line that deserves it).

## New direction since 25 Dec 2026: aura
Read "The look from now on: aura" at the top of the film-craft skill before you design anything. Calm, deep, slow, one world, few drawings, long holds. It beats every example reel you will look at.

## Taste (the owner's words; these beat everything)
- White marker line, green = yes and money, red = no and loss, dark paper fill. Same style as before: **"I don't want to compromise on the previous style."** Blender builds and moves, the pen draws.
- Natural colour on him and on the place. No black and white, no outline round him, no flashes, no speed lines, no camera kicks, no gold, no glossy plastic 3D, no big bloated type. No sound effects, no music.
- **"Too messy" is the failure to fear most.** One thing to look at. Three colours. At most three labels. Capitals only in drawings.
- Nothing over his face. **Never alter, warp, relight or generate his face or body, never invent frames of him.** Drawn things may pass in front of his chest or arms.
- Only his real words and the numbers he says. A drawing may never claim more than he does.
- People who happen to be in the footage are not part of the show: never point at them, never draw on them.

## What makes it world class
- **Frame 1 is already the absurd thing.** Somebody scrolling with the sound off must stop.
- One object carries the reel from the first frame to the last. The last picture answers the first (best: it *is* the first, so the reel loops).
- Every key sentence has a picture that does the verb he says, on the word. Then rest. His face alone about every 9 seconds.
- One shot people send to a friend. Build to it, clear the frame for it, hold it 1.2 s or more.
- Anticipation, follow-through, weight. Things start before they move and settle after they stop. Thought first, then the body.
- When in doubt take something away.

## The loop
1. **Look up how the best do it** (30 minutes at most): breakdowns by title and motion studios, game developers, Houdini and After Effects artists, papers. Generic searches only: never a name or anything about this project in a search. Write three things you will steal into your `.md`, with links.
2. **Prove the technique in one still, then in one strip, before you design the reel around it.** If it does not amaze you in the still, change it now.
3. Build the whole reel rough, end to end. Look at it as one long strip (`strip NAME 0 END 48`). Fix the story first, then the shots, then the polish.
4. At least three rounds of: look, write one honest sentence about what a top designer would say is wrong, fix that. Then look at five random single frames at full size (`hq`) and fix what you see.
5. `vert.py check NAME`, `lab/flow_meter.py NAME`, `lab/retain.py NAME`: they find spots, they do not judge ideas.

## The machine
Four cores and 15 GB for everybody. One heavy process at a time, `nice -n 10`, single-threaded, nothing longer than about a minute (split it). `still` and `strip` cost a quarter second a frame. Bakes in `$LF/sims/` with your prefix. Scratch in `$LF/tmp/`. Under 300 MB. pip works, huggingface.co does not. Do not render the final reel: the lead does.

**Commit early and often, only your own paths** (`git add <files> && git commit -m "..." -- <files>` from the repo root; retry if the index is locked). Do not push, never `git add -A`, never stash, reset or switch branch. End messages with the two trailer lines from your task. The repository is public: nothing private in it.

## Report back (short)
What the viewer sees, shot by shot in one line each; the technique and its cost per frame; what you tried and dropped; what you are least sure about; a sheet of the whole reel (`strip NAME 0 END 48 $LF/tmp/sheet.jpg 12`) and the path of your best 5 second clip.
