---
name: film-craft
description: Film-making principles from the greatest films ever made, turned into working rules, camera moves and an automatic checker for Josh's videos. Use when planning, storyboarding, cutting or reviewing any video (cold open, long-form, VSL, reel, ad), when an edit feels messy, flat, cheap or busy, or when asked for "cinematic", "like a movie", "best in the world", better transitions, pacing or storytelling. Decides WHAT happens and WHY; `depth-edit` is how it is drawn and rendered.
---

# Film craft

The great films do less, on purpose, and then one thing hits hard. This file is the order of work, the rules, and the checks. Where each rule comes from, how sure we are, and all measurements: `films.md`.
Worked example: `vsl-funnel/ads/render/depth/sellers_film.scene.js` (24.6 s cold open).

## Standing taste rules (Bendik, Dec 2026: these beat any film principle)
Natural colour on Josh from first frame to last: no black and white, no drawing effect. No white outline. No flashes, speed lines or camera kicks. No sound effects or music unless asked: his voice and the room. No gold, no big bloated type. "Too messy" is the failure to fear most.

## The look from now on: aura (Bendik, 25 Dec 2026: "need more aura in the next edits, more immersive, smooth and professional")
Applies to every new edit; where an older rule or an older reel is busier, this wins. The ten business reels of December 2026 were made before it.
- **He is the picture.** Josh calm, big, in beautiful natural light. The world moves around him, he does not compete with it. Choose takes where he is still, looks into the lens and means it. Keep his silences.
- **One world per edit.** One real place that grows and changes, not a new gag every five seconds. At most three or four big pictures a minute, each developing out of the last without a visible seam.
- **Slow and certain.** Camera moves last 2 to 6 seconds, one direction at a time, eased at both ends, never two moves in a row without rest. No snaps, pops, bounces or wobble. If a drawing enters, it was already there and the light or the camera finds it.
- **Hold.** The strongest picture of the reel stays at least 2.5 seconds, and at least once nothing but he and the room is on screen for 4 seconds.
- **Depth on every wide shot:** something close to the lens and soft, him sharp, a deep background that fades. Real perspective, real contact shadows, light that belongs to the place. Ink takes the light of the room.
- **Less drawn, better drawn.** One object with weight and scale instead of five symbols. Figures are elegant, never clownish. At most one label in the whole reel, small and well set. No cartoon jokes unless he makes the joke himself.
- **Grade like film, not like an app:** natural skin, deep but open blacks, quiet colour, one accent. The old bans stay: no black and white, no gold, no flashes, no outline round him, no music or effects.
- **Test:** pause anywhere. Is it a frame you would hang on a wall? Play it without sound: do you feel calm and pulled in? If it feels busy, take the weakest thing out and look again.
- **No faces that can be read as a caricature of a people.** Drawn people get paper-white faces and hands with dark lines, never a face filled black with white eyes and mouth.

## The professional look (Bendik, 26 Dec 2026: "more professional, like devinjatho, focus on quality")
Fewer edits, each one finished. Judged from 30 full-size stills of ten of his Shorts (stills only: pacing, moves and sound were not seen). Take the finish, not the logo: Josh keeps his own words, rooms and calm.
- **A dark, expensive room.** Half to four fifths of the frame is darker than 40 of 255. He is warm and clearly lit, wears black, sits at a dark table; behind him the room is out of focus with a few small warm or cold lights. Our best footage for it: the black marble boardroom, the glass studio at dusk. In a bright room take the room down (`dim`), never him.
- **Interface, not cartoon.** The picture is a real-looking screen, card, chart, table, map or document: thin lines, 24 to 40 px corners, one soft shadow, real spacing. No doodles, no figures, no faces, no marker lettering in this look. Only numbers and facts he says; never an invented screenshot, message, review or result.
- **One graphic at a time, and it has a place:** behind his head at 25 to 45 % brightness with him cut out in front; or the upper half with a soft fade into him in the lower half; or one card at chest height.
- **Type.** Wide, heavy, clean sans in capitals for the two or three words that matter, 80 to 110 px, tight lines, centred on his chest just under the chin. The rest in a light, normal-width sans, sentence case, about 60 px. White; red only for the loss, green only for the gain. A faint soft glow on dark ground at most. Never two type styles in motion at once.
- **Depth:** screen or room behind, him sharp, table edge soft in front.
- **Motion:** everything slides or fades 6 to 14 frames with a long ease out and lands without bounce; the camera pushes in very slowly all the time (2 to 4 % over a sentence); a cut or a size change every 2 to 4 s, on a word. No flashes, no shake, no spin.
- **Length 25 to 45 s.** One claim, one proof, one consequence.
- **Finish check at full size:** hair edge clean, text margins equal, lines on whole pixels, no banding in the dark, every frame could be a thumbnail.

### Studio reels: how the first one was built (`reels_motion/r_pro2_impossible.py`, Dec 2026)
- **One object, one trick, one light.** Write the film as a sentence about a thing (a stamped contract) that changes once, and one light that goes out on the accusation and for the wait and comes on where the answer is. Only two real blackouts in a film; a third is an invitation to swipe.
- **Chain of open questions:** the next one opens before the last is answered; each is answered truthfully; repeat a long one on screen every 8 to 10 s. The hidden clue must really be in the picture (paler letters), so that a second viewing pays.
- **Always say what goes OUT** for a new idea. Let one person attack the plan before anything is built. Order: ending, first three seconds, the middle.
- **The request:** the word alone and large, one quiet line under it, fully lit for more than two seconds, on screen only (never a made-up voice).
- **Numbers as he says them** ("30, 40 years", not "40"); an amount he does not name stays dots.
- **A vanish** needs the eye already on it, a clear before, a camera that stands still and a real process run backwards (wet ink leaving fibre), never a fade.
- **4K:** he comes from the 4K take (`studio_cut.py` at full size), letters and room are drawn at 4K (`OUT=2`), 3D at 200 % with half the samples costs about twice 1080. The 1080 copy is made from the master. No AI on his face.

| Idea in the sentence | Use |
|---|---|
| him in a dark room with true depth, light that travels, words behind him | `studio`, `studio_deep`, `studio_cut`, `neon` |
| a document, a decision, a signature, a word that changes | `contract3d` |
| money, a count, a business, money over time | `figures3d` |
| years, a career, waiting | the forty office windows in `r_pro2_impossible.py` |
| glass cards and panels | `glass` |
Research behind it: `lab/unskippable.md`, `lab/retention.md`.

## 1. Story before pictures (write this down first, six lines)
1. **Who wants what, and what is in the way?** Seller wants their price. Nobody pays it.
2. **Join every beat with BUT or THEREFORE, never AND THEN** (Parker and Stone). "No one pays your price" BUT "I might, if the structure changes" THEREFORE "$10M over 10 years" BUT "there are 23,000 of these" THEREFORE "I only need 150" THEREFORE "here is how to contact and negotiate". A beat that only fits "and then" gets cut.
3. **One lead object.** Pick the thing the video is about and let it live the story: the price tag is refused, reopened, cut into ten strips, paid year by year, and comes back with a tick. Everything else on screen has to serve it.
4. **What does the viewer know that they want resolved?** (Hitchcock: suspense is information.) Show the problem early and hold the answer back. Never answer the title in the first line.
5. **Give 2 + 2, not 4** (Stanton). If a picture can say it, do not also write it. Ten strips turning green IS "over ten years".
6. **First image, last image.** The last picture answers the first (The Searchers): crossed-out tag -> same tag, same place, ticked.

Never bend Josh's meaning to fit a story shape. Only his real words, only numbers he says.

## 2. Plan each shot
Fill in one row per beat. If a column is empty, the shot is not ready.

| Beat | He says | The one thing to look at | Where the eye is before the cut | Camera: why does it move? | Light | What is held back |
|---|---|---|---|---|---|---|

- **Size = importance** (Hitchcock). The thing that matters most right now is the biggest or the only thing.
- **One thing to look at.** One text at a time, one accent colour at a time, one thing moving at a time. Colour is a verdict: red no, green yes.
- **Place him with intent.** Centre when he speaks to you; left or right third when he shares the frame with an idea. Leave the empty side truly empty.
- **Use depth.** Something in front of him, him, something behind (Citizen Kane). Two layers doing something, not three.

## 3. Camera
**It is locked off. It moves only when the thought moves, then it stops dead.** This is the biggest change from our earlier intros, and the cure for "messy".

| Move | Means | In the engine | Borrowed from |
|---|---|---|---|
| Locked close-up on a face | this is serious, listen | `camP` z about `D0*.52`, `fov` 21, no graphics, room at 30% light | The Godfather |
| Straight cut back (same line of sight) | here is what I am talking about | two `camP` keys .001 s apart, on his blink | Kurosawa |
| Lens opens while he stays the same size | possibility: the world gets bigger | `S.lens(fov, p)`, 24 -> 40 over about 2 s | Vertigo (the move), 12 Angry Men (the lens plan, used in reverse) |
| Leave him, follow the object | the idea takes over | the object flies ahead of the camera and becomes the next thing | 2001, Lawrence of Arabia |
| Start on one, pull back to all | scale | exponential zoom from one item, count running | our own, built on the "reveal by pulling back" idea |
| Everything dims but the few | choice, focus | dim the crowd to 16%, light the chosen in green | Schindler's List |

- Slow, then suddenly fast (Joe Walker on Sicario). A whip only works after stillness.
- **Match cuts carry shape, place, size and direction.** Say in words why A becomes B ("one payment buys one clinic"). If you cannot, do not do it: a match without a meaning is a trick.
- A jump cut between two takes is hidden best by changing the shot size at the same moment, ideally while his eyes are closed.

## 4. Cutting
Priority when a cut is hard (Walter Murch): feeling, then story, then rhythm, then where the eye is, then screen direction, then space. Give up from the bottom.
- **Best delivery beats perfect continuity** (Schoonmaker). Choose the take where he means it.
- **Cut on a blink or just before a movement finishes.** `face.mjs` lists every blink in a clip.
- **Keep the eye where it already is** across a cut (Fury Road keeps it near the centre). Big jumps only on purpose.
- **Uneven shot lengths.** Great films mix 1-second shots with 30-second ones. Never cut on a fixed beat.
- **After every big number or line: at least half a second where nothing new happens** (Miyazaki's "ma"). Cutting this is what makes edits feel cheap.
- Hold longer than is comfortable when he is being honest or thinking. Do not cover it with graphics.

## 5. Light and sound
- **Give the light a plot.** Dark and close while the answer is no, opening up as the deal does, full daylight at the hand-off. `light`, `dark` tracks.
- Light must look as if it comes from the real room (Deakins).
- **Silence is a tool.** No Country for Old Men keeps music almost absent. Real room tone under everything, so quiet never sounds broken. `voice.py`.

## 6. Order of work
1. Six story lines, then the shot table. Show Bendik if the idea is new.
2. `node face.mjs CLIP_DIR rgb_ CLIP_DIR/face.json` for each clip: blinks and head position.
3. Build the scene (`depth-edit`), look at 20 stills across the timeline.
4. **`./animatic.sh SCENE WORK OUTDIR FRAMES MIX.wav OUT.mp4`**: the whole film, half size, about 2 minutes. Watch story and rhythm here. Fix here. Only then do the long render.
5. `python3 ../film/check.py OUT.mp4 X.spec.json`: every LOOK gets watched again.
6. **Take one thing out.** Then full render, check again, deliver.

## 7. What the checker measures (`vsl-funnel/ads/render/film/check.py`)
Stillness (want 12%+ of frames), contrast between busy and quiet, calm after each number (0.5 s+), eye jump and blink at each cut, one accent colour at a time, light arc, quiet opening. `measure.py` gives the same numbers for any film or competitor video, so new references can be added to `films.md` with data instead of opinions.
These are guides. A LOOK can be right if you can say why. No checker can tell whether it moves anyone: compare 0:30 retention against Josh's last three videos.

## 8. Other formats
- **Long-form (10-30 min):** cinema at the opening, at each chapter turn and at the one line people should remember, and a plain, locked shot of Josh in between. Pillow shot between chapters (Ozu): one quiet image, 1-2 s, no text. Each chapter opens a question before it answers the last one.
- **VSL:** same story lines. The lead object is the buyer's problem. Never fake proof, numbers or scarcity to build tension.
- **Reels (under 60 s):** one principle, not seven. Face first, one object, one match cut, last frame answers the first so it loops.

## 9. Film-style reels (`vsl-funnel/ads/render/reels_film/`)
- **Pick by story, not by topic.** Transcribe every solo shoot, choose moments that have an object to draw and a turn in them. Never use client calls or coaching recordings.
- **White wall behind him: draw on it in black marker, natural light.** It reads as a real whiteboard. Darken the room only when the story does ("his clinic was dark": the drawn windows and the room go out on that word).
- **Street or handheld footage:** keep him in the lower 45%, fade the top into charcoal, white ink above. No camera moves, because there is no clean background.
- **Layout (1080x1920):** drawings 230-760, captions on his shirt (about 1420) or, if his face is low, between drawing and head. Captions and drawings never touch his eyes or mouth. Keep 70 px side margins.
- `stories.py` holds the lines and timings, `ink_items.py` the drawings, `reel.py NAME WORK OUT --still t,t` previews in seconds. The film cut has its own vertical scene: `VERTICAL=1`, `sellers_film_v.scene.js`, then `cap_film.py`.
- Check captions against his words by hand: automatic ones break numbers ("23 ,000").

## Full-length videos (the whole video in the film style)

Tools: `vsl-funnel/ads/render/longform/`. The intro sets a promise: if the style stops after it, viewers and the owner notice at once. Carry it to the end.

- **Rhythm:** one drawn scene per key idea, about two a minute, 5 to 15 seconds each. Between ideas the room goes back to daylight and he just talks. Do not decorate every sentence.
- **Storyboard as data:** `scenes_*.py` lists (drawing, side, spoken phrase it lands on). Timings come from the words, never from guessed seconds. `film_long.py plan` prints it; split any scene over about 15 seconds.
- **Placement is measured:** `subject.py` maps where he is through the whole video, and every drawing is fitted into the clear space beside his head. Never place by eye for a long video.
- **Big moments get depth, not a new style:** `ink3d.py` moves the same marker drawings through the room and behind him (a price cut into ten, blocks changing sides, 23,000 clinics). Rendered 3D (Blender clay, plastic, extruded type) was tried and rejected by the owner: "I don't want to compromise on the previous style".
- **Quiet the crowd:** when showing thousands of things, make each a faint plus sign and draw only the few that matter.
- **Hands at the lens** break the cut-out for a frame or two. `skin()` in the renderer catches it; run `misses.py` on the result anyway.
- **Assemble** with `film_long.py join` (writes the list) and then `stitch.py`, which copies untouched stretches and stamps exact frame times. Plain concat drifted 2.7 s over 153 pieces. Check: frame count, zero odd gaps, sound shift at seven points, one still per scene, one-frame glitch scan (`qc_film.py scan` in four parts, then `look`: black, white, frozen and odd frames, window blue showing between his fingers; a hand sweeping past the lens also flags, so look before fixing). 27 minutes of 4K with every effect renders in about 2.7 hours on four cores and is resumable.

## Motion engine (the "insane" level): Blender does the physics, the pen does the drawing

Files in `vsl-funnel/ads/render/longform/`: `motion.py` (engine), `bake.py` (Blender rigid bodies to data), `pv.py` + `review.py` (fast previews and contact sheets on a small footage copy made by `proxy.py`), `acts/act_1..7.py` (115 worked examples, read a few before writing new shots), `film_motion.py` (4K render), `MOTION_BRIEF.md` (the brief for each designer), `DIRECTOR_NOTES.md` (what got cut and why).

**The look that was approved:** marker lines only, but everything has weight and depth. Boxes fall and stack, a rope goes slack, dominoes grow, a thousand phones pour in, a street becomes a city, and all of it passes behind his head.

**How to make one**
1. Proxy once (`proxy.py 0/4..3/4`, then `proxy.py head 4`): previews then take a blink and drawings know where his head is.
2. Per beat: find the *verb* in his sentence and animate the verb. Three beats: arrives, changes on the exact word, leaves by causing the next thing.
3. Anything that falls, topples, swings, pours or scatters comes from a Blender bake (local `bpy`, free, under a second). A collapse baked backwards is an assembly.
4. `check`, then read every shot as a strip of 8 to 10 frames over the real footage. Look for: empty dark beats before the first object, words touching his hair or the frame edge, objects visible before their cue, neighbours drawn over each other.
5. Split a long film into acts and give each act to one designer agent with the same brief. Commit every draft: agents can be stopped by usage limits.

**Then review it twice and cut**
- *Villeneuve lens:* is there one image, is it big, is there silence around it? Cut the weakest tenth so the rest lands.
- *Nolan lens:* is it clear in one second, does it have weight, does it set up or pay off something? Give the film one object that carries it (here the price tag) and rhyme the others (rope, dominoes, tangle to arrow).
- Typical cuts: the same trick twice within a minute, five symbols in one picture, puzzles, anything his hands hide.

**Limits that keep it clean:** three colours, at most three labels, capitals only, nothing over his face, daylight between ideas, a rest after every change.

## The 3D set: effects nobody does on a talking head (`longform/room.py`, `motion.py`, `acts/fx_layer.py`, `acts/moves.py`)

**The discovery:** a locked camera plus a person who moves means the video contains the whole empty room. `plate.py` locks every keyframe to one reference (SIFT + similarity) and keeps the median of what he does not cover, on a canvas wider than the shot. `track.py`, `cuts_refine.py` and `refine.py` give the exact framing of every frame. `room.py` cuts the plate into its real flat pieces (pillar, ceiling, glass, desks, floor), each with a plane in 3D. After that the room is a set: it can be seen from a moved camera, lit, crumbled, or taken away, while he stays live in the middle. For a new location: rebuild the plate, redraw the polygons and three distances per piece in `L_`.

What it buys, and when to use it:
- **Light (always on):** every drawing is a lamp. Distance and wall angle are true, so green ink rakes the pillar and the beams. Keep it low; a room that turns fully green looks cheap.
- **The room comes apart** (`away`): when the idea is bigger than the room (a thousand calls, a city, 23,000 clinics). Best use in the film: "it's minus", and every piece of the office is subtracted until only he and the plus are left.
- **The room crumbles to dust and rebuilds** (`crumble`): softer version, for a flight to the horizon.
- **Bullet time** (`remix(ramp=, orbit=)`): time nearly stops at the most crowded instant and the world swings round him. Three or four per film.
- **Ink re-forms** (`morph`): the old drawing breaks into strokes that stream behind his head and settle as the next one. Only between ideas that follow from each other.
- **Shock** and **splat:** a wave runs over floor, wall and ceiling from the exact frame of a Blender impact (`hits()` finds it).
- **Hand wake:** MediaPipe hands (`hands.py`); drawings and dust are dragged along when his hand sweeps past.
- **Rays:** only at the moment something succeeds.

**Rules learned:** an effect is the consequence of something in the picture, never decoration. Nothing touches his face. Check room against live picture (under 2 px), no pose steps between cuts, every frame scanned for errors, then one sheet with two frames of every shot before the 4K render. Make a one-minute preview with sound first; it takes five minutes and shows the whole idea.

## Any footage is a stage (selfie, tour, walk, office): one folder per reel

The set no longer needs a locked camera. One reel = one folder `R/NAME/` made by `reels_motion/shoot.py` (recipes in `shoots.json`), `. env.sh NAME`, then design in `r_NAME.py` as before. The brief for each designer is `lab/BRIEF2.md`; the research behind it `lab/FRONTIER.md` and `lab/FRONTIER2.md`.

1. **Cut from the original once.** Take the used moments (plus 16 frames each side) into `clean.mp4`; nothing else is needed afterwards. `shoot.py cut`, `px` (small copy + cut-out), `words` (his exact words with times).
2. **Know him in every frame:** `face.py` (478 points, works in any framing), hands. `only_him` keeps the shape that carries his face and hands, passers-by drop out.
3. **Camera on a stand or gimbal** ("plate"): `platebuild.py track`, `plate`, `grid` rebuild the empty room; write 3 to 6 true planes into `stage.json`. **Camera in his hand** ("live"): `solve.py all` finds the real 3D camera path while ignoring him (half a pixel error on a 960 picture is normal), several scenes per take. Then ink is nailed to the world: `W.on(c)` on any wall or floor, `W.behind(c, mask)` behind a real pipe or roof.
4. **Light:** daylight, dusk (`dim=.5`, best for handheld), dark set. Above the picture the room goes on and melts into dark; the room closes behind his head by itself.
5. **Hair is where cut-outs die.** The engine splits every strand from the bright room behind it, lifts window glare off black hair and calms the rim as the set goes dark. The tracked face outline is never touched. Always look at one `hq` frame per place, at full size, against a black drawing.
6. **Keep his pauses.** Only gaps over a second are trimmed. They are where the picture acts.
7. **Sources that are already edited** may carry burned-in titles: look at the whole clip before choosing it.
8. **Phone footage has 30 pictures a second:** give the shoot `fps='30000/1000'` in `shoots.json`; the whole engine follows (`F` from `motion.py`, never typed numbers).
9. **Read only the seconds you need.** Drive refuses whole downloads of a big file after a few times a day. Byte ranges still work and are faster: a small local bridge that fetches 8 MB blocks lets ffmpeg seek in the original (`shoot.py` uses it when the source file is not on disk).
10. **The top of his hair.** Phone shots often cut it off. In a wide shot that ends as a flat line on his head. `python3 flat_top.py NAME` lists those shots. Cures: come closer, put something dark behind his head, or let the light above him fall off (`vert.dusk_above`, on by itself on dimmed sets). Never paint new hair or put a shape on top: it reads as a hat.
11. **Captions against the sound, twice.** A word list misses small words ("so", "because", "we are, we are") and repeats. After the render `hear.py` lists doubtful places, then listen to each with a second speech model. When a word is added, keep it a separate entry: cues such as `at('this was off')` search for his words one by one.

**Which new tool for which idea** (all in `vsl-funnel/ads/render/lab/`, each with a how-to `.md` and one finished reel)
| Idea in the sentence | Tool | Worked example |
|---|---|---|
| trying again and again, rejection, "one out of n" | `game_ink`: a platform game that plays itself, every failed try piles up until you can walk on it | `r_boss_level.py` |
| a big institution that wants something from you | `giant_ink`: a drawn giant behind the real roofs, the street goes on above the picture | `r_more.py` |
| maps, reach, growth, "it was there all along" | `living_wall`: the real lines of a real wall light up and become the drawing | `r_fish.py` |
| a person who is only a role (boss, uniform) | `cloth_ink`: a piece of clothing that acts, nobody in it | `r_uniform.py` |
| too much of something (requests, mails, tasks) | `paper_flood`: falling sheets, a wave, a hill you are buried in | `r_feedback.py` |
| "impossible", two ways to see one thing | `impossible`: one object with two places to stand, no morph | `r_impossible.py` |
| small cause, big effect, months that drag on | `chain`: dominoes across many sizes, the last one is the real wall | `r_one_email.py` |
| physical work, madness, partners on one rope | `climber`: a drawn stuntman on the real walls | `r_spider.py` |
| what is inside a business | `xray`: a real building becomes a cut-open model | `r_fund_asset.py` |
| who is behind him, one person who is many (a board, a team) | `shadow_people`: real bodies and one lamp, only their shadows fall on his real wall, in full daylight | `r_board.py` |
| in step or out of step, a newcomer who disturbs, somebody who leaves | `pendulum`: metronomes whose tips write their own history upward, so one still shows before and after | `r_wavelength.py` |
| he draws on a whiteboard in the footage | `marker`: his own strokes are lifted off the board, the board is empty again, the same ink acts | `r_billy.py` |
| swapping one thing for another, "flip it" | `popup`: the real whiteboard is cut along lines and folds out as paper, his real hand passes in front | `r_estate.py` |
| doors, gates, "who are you knocking on" | `real_door`: a piece of the filmed wall is cut out with its thickness and swings on hinges | `r_hundred.py` |
| hot air, pride, pressure, somebody who shrinks | `inflate`: skins filled with real air that press on each other and on the walls | `r_security.py` |
| any real place | `place`: it traces itself in ink, ink can stand behind real things | |
| one thing becomes another | `twoview`: one solid drawing, two pictures, exact at both ends | |

**What the ten best shots have in common:** a real thing takes part (a pipe carries the coat hanger, a wall falls, a treadmill refuses to move); the drawn thing thinks before it moves; the joke is his own word taken literally ("cover the debt" is a blanket, "ruminate" is a cow); the numbers are true to scale; and frame 1 already shows it.

**Order that worked for a batch of ten:** cut and check words against the sound (two speech models, listen again where they differ) → treatment on one page (idea, his words in order with one picture each, technique, what to be careful with) → builder makes it rough from end to end, commits, then polishes → lead looks at the whole strip and three full-size frames → render → frame check, loudness, captions against the sound of the finished file → upload. Fixing one caption costs one five-second piece, not a new render.

## Motion reels, 60 to 80 seconds (`vsl-funnel/ads/render/reels_motion/` and `lab/`)

The current best level. Five worked examples: `r_hope_well.py`, `r_bragging.py`, `r_maths.py`, `r_google_1000.py`, `r_ghosted.py`. This replaces section 9 for footage where the room has been rebuilt as a set.

**The stage (`vert.py`):** close on his face in daylight, then a true pull-back into a tall dark set, room moving less than he does. Design with `at('his words')` and `cam()`, preview with `still` / `strip`, check single full-size frames with `hq`, then `render NAME W/N` (resumable) and `join`.

**Order of work**
1. Story cut from his real words (`lab/retention_cuts.md` shows how): the first line stops a stranger, every line joins by BUT or THEREFORE, the last picture is the first. Check every edge against the sound: 49 of 79 cuts made from a word list clipped speech.
2. One object carries the reel (a price tag, a letter H, a green line, a cross, a rope). `lab/BRIEF.md` is the brief for each designer.
3. Review as strips, then `lab/retain.py` and `lab/flow_meter.py` for seconds to look at. They find spots, they do not judge ideas.
4. Render, `join`, then `qc_reel.py` on the finished files. Look at every flagged frame.

**Which tool for which idea** (details in the `.md` of each)
| Idea in the sentence | Use |
|---|---|
| huge numbers, buildings, things turning into other things | `blend_ink`: Blender geometry with hidden lines, drawn by the pen (`crowd`, `swap`, `window`, cutaways) |
| ego, truth, being refused | `light_lens`: a shadow that lies, lamps that go out, the office lights in banks |
| a process, a how-to | `flow`: one line that never lifts (`become`, `aim`, `set_turn`, `closeup`) |
| things people say or write | `type_ink`: letters as pen strokes that act, cords from his real hand, writing on the ceiling |
| weight, waiting, pressure | `physics`: ropes, piles, soft things, paper |

**Rules that earned their place**
- Frame 1 already shows the absurd thing, with its number. No empty dark set for more than 0.4 s.
- His face every 9 seconds or so. A size change sits on a cut in the footage.
- Hold the best picture 1.2 s or more. Draw one sum, not two.
- Where the drawing says the words, mute the caption (`MUTE`). Caption and ink never share a place.
- Two example businesses stay two different drawings: never let a picture change what he claims.

**Traps found in the final checks, look for them every time**
- Somebody walking behind him gets cut out with him: add the frames to `GUESTS`.
- Light and camera switching one frame apart is a flash. Compare with plain `T < b` in both.
- A drawing that needs an earlier frame to have run crashes or changes when rendered in pieces: test single frames with `hq`.
- In daylight stay on his real picture: the ceiling above it is rebuilt and only holds up in the dark.

**Next ideas:** `lab/FRONTIER.md` has ten designs and the skeptic's verdict. Start with "the town that is the number". A thousand agents are not needed: 33 gave 84 ideas and five worth building.
