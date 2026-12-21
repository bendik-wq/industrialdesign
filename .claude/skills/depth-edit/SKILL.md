---
name: depth-edit
description: Edit Josh's talking-head videos in the signature depth style - crisp hand-drawn marker lettering and doodles (the thumbnail style) that draw themselves in 3D behind and in front of his head, with one continuous camera move, motion blur and an original sound-designed score. Use for a new intro / cold open, a hero moment inside a long-form, or any request for "3D", "layered", "behind the head", "insane editing", "best intro" or "make it premium" on Josh's footage.
---

# Depth edit

The shot is rebuilt as a small 3D set: Josh is cut out (z = 0), the real empty room is reconstructed behind him (z = -900), and drawings, lettering and data live between, behind and in front. A virtual camera flies through it. Occlusion, parallax, shadow and motion blur are real, which is why it reads as expensive.

Code: `vsl-funnel/ads/render/depth/`. Worked examples: `sellers_thread.*` (v2, the current standard) and `sellers_doodle.*` (v1, simpler and faster to render). Sources behind the rules: `references.md` next to this file.

## 1. Write the cold open before touching a tool
- **Use Josh's strongest real lines from later in the video**, then hand off to the start. Never synthesise his voice, and never cut a line so its meaning changes.
- Shape that works, 20-30 s: **claim that stings -> twist -> number -> scale of the opportunity -> what this video gives you.** Sellers: "No one's gonna pay the price you're after" -> "I might buy it... if we change the structure" -> "$10M over 10 years" -> "23,000 clinics, I only need 150" -> "how to contact and negotiate".
- Drop greetings, name intros and logo stings. The first word is on screen at frame 0, with the camera already moving.
- Pay off the thumbnail inside 15 s. Leave one question open going into the video.
- Get cut points from word timings, then **check the waveform**: Whisper stretches a word across a pause. Cut inside silence; a camera move covers the jump.

## 2. The look: marker on the room (matches the thumbnails, see `vsl-funnel/ads/THUMBNAILS.md`)
- **Everything is drawn by hand and draws itself.** Caveat Brush capitals and simple doodles (price tag, shop, clinic, phone, tally marks, arrows). `ink.py` finds the pen path inside each letter, so words are written stroke by stroke, never wiped or faded in.
- **Crisp and small.** Cap height about 60-90 px at 1080p, up to about 130 for one number. Lots of empty room. No extruded, chunky or bevelled type.
- White ink. Colour only when it means something: **red = no, green = yes / the deal, blue = underline.** One coloured thing at a time.
- **Rejected by Bendik (Dec 2026): gold or metallic type ("looks cheap") and big bloated 3D letters.** Never bring them back. `sellers_intro.*` is that version, kept only as engine reference.
- Lines breathe: redrawn 8 times a second with a 1-2 px wobble. More than that looks nervous.
- Drawings live in the scene's depth: most sit behind his shoulders, one or two pass in front of his shirt.
- Room behind: neutral, dark, softly out of focus, returning to natural light at the end. No bloom, no coloured lamps. Skin stays natural.

## 3. Moves (use 4-6 per intro, never the same twice in a row)
| Move | How | For |
|---|---|---|
| Write | `wr(item, t, start, end, eraseStart, eraseEnd)`: writing finishes as he finishes the phrase | every line |
| Strike / un-strike | red X slashed over a tag, then erased when he changes his mind | a claim, then the twist |
| Wrap line | `S.line3()`: one marker line loops behind his head, across his chest, and lands as an arrow on the key word | the idea he explains |
| Fly past the shoulder | camera passes z = 0 at x of about 560, beside him, with roll | leave the room |
| Data world | real count of real things (23,000 dots = 23,000 clinics) | scale |
| Pull back out | reverse of the fly, Josh re-enters in front of the world | return |
| Populate | small clinic doodles stand up on the map, a few get a green circle | the answer |
| Settle | camera returns exactly to [0,0,D0], grade to 0 | hand-off |

**The v2 layer: what separates it from a normal motion-graphics intro**
- **The thread.** One marker line lives through the whole film and becomes each next thing: price tag -> loop round Josh -> $10M tag -> coastline -> phone -> underline. `S.thread(shapes, {swirl, bow})` with one `thr` track. Its head leaves first and the tail follows; corners melt while it travels and snap back on arrival. `bow` ([x, y, z] per transition; z grows towards the tail) steers it round his face: check every morph as stills, because the straight path usually crosses his eyes or mouth. It arrives before the word that needs it.
- **Banknote mode.** Josh or the room turns into a money engraving (`josh.u.sk`, `pu.sk`: line weight follows the light). Edge-detection "sketch" looks like an X-ray, so never use it on a face. Use it for the first 0.6 s, the way into the data world, and the way back. Room lines stay under half strength, or the lettering dies.
- **Impact frames.** On the one or two hardest words, exactly two frames of engraving plus `S.burst()` speed lines, then a shake that decays in 0.4 s. Three frames already reads as a glitch. At most two hits per intro.
- **Trace.** A line runs round his outline (`ct`, `ce`) as he turns real.
- **Camera every frame, ink on held drawings.** The camera moves on every frame with real blur, while the ink changes 8 to 12 times a second.
- **Velocity carries over.** A new move starts at the speed the last one ended with; whatever moves out of a scene is what brings in the next.

Rules:
- One camera path for the whole intro. It never stops dead and never cuts to black.
- 2-4 words on screen. **Nothing ever crosses his eyes or mouth.** Whole words stay readable; at most one or two letters tuck behind him.
- Something new every 1.5-3 s, but one focal thing at a time.
- A word lands on the frame he says it (up to 2 frames early, never late).
- Hold a headline at least 0.7 s after it settles.
- The wrap line crosses at the neck or chest, never the face.
- Every number on screen is one he says. Label illustrations as examples.

## 4. Sound (`sound.py`, all original)
Voice first, then hits, then music. Whooshes **peak on** the cut. Hits land on the word. Cut the music for about 0.3 s before the biggest hit: that silence is what makes it big. Marker scribble (`pen` cues) under every write, matched to its start and end. Go easy on booms: one big hit per intro. Master around -14 LUFS.

## 5. Build it
```
cd vsl-funnel/ads/render/depth && npm i --prefix $WORK/eng three@0.170.0
export DEPTH_MODULES=$WORK/eng RVM=$MODELS/rvm_r50.onnx     # github.com/PeterL1n/RobustVideoMatting, release v1.0.0
python3 prep.py SPEC.json frames && python3 prep.py SPEC.json plate
THREADS=1 python3 prep.py SPEC.json matte clipA clipB &     # one process per core; about 6-15 s a frame, so start it first
./hi.sh SPEC.json                                          # 4K colour for a 4K render
python3 ink.py $WORK/ink                                   # lettering and doodles; add new ones in items()
./sheet.sh X.scene.js $WORK look.jpg 0,0.5,1.1,...          # stills at any output time; works while mattes are still running
python3 sound.py X.cues.json $WORK/mix.wav
./render_all.sh X.scene.js $WORK $WORK/f1 NFRAMES 1 8 4     # resumable; about 3 s a frame at 1080p, 20 s at 4K
./assemble.sh $WORK/f1 $WORK/mix.wav HANDOFF_FRAMES_DIR FIRST_FRAME OUT.mp4
```
- Copy `sellers_intro.json` and `sellers_thread.{scene.js,cues.json}` and change the lines, words and `track()` keys.
- `plate` needs a locked-off camera and 20+ moments where he sits in different places. If the camera moves, use a blurred frame as the plate and keep moves under about 5% of frame.
- The travelling line needs blur 20 (`extra` in the scene asks for it only on fast frames). With 8 you see separate copies of the line.
- Only cut out clips where he is on screen.
- Render in separate browser processes. Parallel tabs in one browser flicker.

## 6. Check before anyone sees it
0. Never `git pull --rebase` or switch branch while a render is running: it deletes the folder under the browser.
1. Stills every 0.5 s: no cropped words, nothing on his face, hair edges clean, no typos.
2. Difference between neighbouring frames: no single-frame spikes (flicker) away from planned moves and impact frames.
3. Watch each transition as a strip of consecutive frames.
4. Last intro frame against the raw footage, as a number: mean difference under about 3 (this one: 1.6). Blacks near 10, not 24.
5. Loudness, and that every word of his is audible over the music.
6. After publishing, compare the 0:30 retention against his last three videos. That number, not taste, decides what stays in this file.
