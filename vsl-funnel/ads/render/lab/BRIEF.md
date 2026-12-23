# The lab: make this the best editing system in the world

You own one lane. Two jobs, in this order:
1. **Invent.** Build techniques nobody uses on a talking-head video, as reusable code in `lab/<lane>.py`. Aim past After Effects, not at it: we have his cut-out, the whole empty office as a 3D set, true depth, his hands, every word's time, Blender, and full control of every pixel.
2. **Prove it on a real reel** (lanes 1 to 5 each own one, see your task). A technique that does not make a reel better does not count.

Then write down what you learned in `lab/<lane>.md`, so the next film starts from here.

## Read first (15 minutes, it saves hours)
- `../../../../.claude/skills/film-craft/SKILL.md` (craft rules, taste rules, what was tried and rejected)
- `../longform/motion.py` (engine: Canvas, timing helpers, hooks), `../longform/acts/fx_layer.py` and `moves.py` (ramps, bullet time, shocks, morphs, room peel), two or three acts for the level already reached (`act_1.py`, `act_3.py`, `act_7.py`)
- `../reels_motion/vert.py` (the vertical stage: `at('his words')`, `cam()`, previews), `stories.py` (the five cuts)
- `../longform/bake.py` and `../longform/sims/*.py` (how Blender physics gets in)

## The machine
- Start every shell with `. /tmp/claude-0/s/215722619794/scratchpad/lf/env.sh`. It sets `$LF` (work folder), `$BPY` (Blender 5.3 as a Python module, no screen, CPU only), `$MPV` (mediapipe).
- **4 cores and 15 GB are shared by six agents and a renderer.** One heavy process at a time, always `nice -n 10`, single-threaded. Previews are cheap (`still`, `strip`: seconds). A `clip` costs about 0.3 s a frame: 5 seconds at a time, not whole reels. No command longer than about a minute; split it.
- Scratch goes in `$LF/lab/<lane>/`. Bakes go in `$LF/sims/` with your lane's prefix. Disk is tight: under 300 MB per lane. No installs without checking it is really missing (pip works, huggingface.co is blocked).

## The stage
1 unit = 200 px at depth 0, x right, z up, y back into the room. Vertical frame: 2160x3840 px = 10.8 x 19.2 units, centre (0,0,0).
In the wide camera (`cam(t, 1.0)`) the top of his hair is at about z = +0.7, his head is 4.75 units wide, captions sit just above his hair (z about 1.2). **Drawings live from z = 2.2 up to z = 7.6, x from -4.9 to 4.9**, and pass behind his head, down to the floor, and (with `c.front()`) in front of his chest. In `cam(t, .84)` he is smaller and you get about 1.6 more units. The top 200 px (of 1920) and the bottom 380 px belong to Instagram's own buttons.
Shots are pure functions of time. Never hard-code 3840x2160: use `M.W, M.H, M.LW, M.LH`.
Finishing passes on real pixels plug into `M.HOOKS['room' | 'ink' | 'final']` (see motion.py): they get depth, normals, his cut-out, the ink light and the lamps.

## Taste (the owner's words; these beat everything)
- Marker drawings in the approved style: white line on dark, green = yes/money, red = no/loss, dark paper fill. **"I don't want to compromise on the previous style."** Blender builds, moves and lights things; the pen draws them. No plastic, clay, metal, gold, glossy 3D, no big bloated type.
- Natural colour on him. No black and white, no outline round him, no flashes, no speed lines, no camera kicks. No sound effects or music.
- **"Too messy" is the failure to fear most.** One thing to look at, three colours, at most three labels. Capitals only in drawings.
- Nothing over his face. **Never alter, warp, relight or generate his face or body, and never invent frames of him.** Work on the room, the drawings, the light and shadow around him.
- Only his real words and the numbers he says. No testimonials, no results, no scarcity.
- An effect is the consequence of something in the picture, never decoration.

## Quality bar for a reel
- Something meaningful to see in frame 1. No empty dark beat longer than 0.4 s.
- Every key sentence has a picture that *does the verb he says*, landing on the exact word. Then rest.
- Alternate: close on his face in daylight (truth, attitude) and wide in the dark set (idea). Never more than about 9 seconds without a change of size. Reels run 60 to 80 seconds.
- One object carries the story from first to last shot; the last picture answers the first.
- One moment that makes people send it to a friend. Give it room.
- `vert.py check NAME` clean. Then read every shot as a strip of 8 to 10 frames and fix what is unclear in one second.

## The loop (this is the self-improvement)
Build small. Look at it. Write one honest sentence: what would a top motion designer say is wrong? Fix that. At least three rounds per technique, and drop techniques that lose. Compare with the best work you can find (search the web for how it was done: papers, title-sequence breakdowns, AE and Houdini talks), and keep searches generic: never put names or anything about this project in a search.

## Working together
- Write only in your own files: `lab/<lane>.py`, `lab/<lane>.md`, `lab/<lane>_*.py`, `../reels_motion/r_<reel>.py`, `../longform/sims/<lane>_*.py`. Do not edit motion.py, room.py, vert.py, stories.py or another lane's files: put requests in your `.md` under "Needs from the engine" and in your report.
- **Commit early and often, only your own paths**, so nothing is lost if a usage limit stops you: `git add <your files> && git commit -m "..." -- <your files>` from the repo root, retry if the index is locked. Do not push, never `git add -A`, never stash, reset or switch branch. End messages with the two trailer lines in your task.
- Other lanes publish as they go: before designing your reel, read what is in `lab/*.md` and use it.
- The repository is public. Nothing private goes in it: no names besides Josh Li's own, no client data, no keys.

## Report back (short)
Files, the three best techniques with cost per frame, what you tried and dropped, anything the engine needs, and the path of a preview sheet or 5-second clip that shows your best moment.
