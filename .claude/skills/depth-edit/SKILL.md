---
name: depth-edit
description: Edit Josh's talking-head videos in the premium 3D depth style - type, rings, data worlds and light that pass behind and in front of his head, with one continuous camera move, motion blur and an original sound-designed score. Use for a new intro / cold open, a hero moment inside a long-form, or any request for "3D", "layered", "behind the head", "insane editing", "best intro" or "make it premium" on Josh's footage.
---

# Depth edit

The shot is rebuilt as a small 3D set: Josh is cut out (z = 0), the real empty room is reconstructed behind him (z = -900), and type, light and data live between, behind and in front. A virtual camera flies through it. Occlusion, parallax, shadow and motion blur are real, which is why it reads as expensive.

Code: `vsl-funnel/ads/render/depth/`. Worked example: `sellers_intro.*` (24.6 s cold open). Sources behind the rules: `references.md` next to this file.

## 1. Write the cold open before touching a tool
- **Use Josh's strongest real lines from later in the video**, then hand off to the start. Never synthesise his voice, and never cut a line so its meaning changes.
- Shape that works, 20-30 s: **claim that stings -> twist -> number -> scale of the opportunity -> what this video gives you.** Sellers: "No one's gonna pay the price you're after" -> "I might buy it... if we change the structure" -> "$10M over 10 years" -> "23,000 clinics, I only need 150" -> "how to contact and negotiate".
- Drop greetings, name intros and logo stings. The first word is on screen at frame 0, with the camera already moving.
- Pay off the thumbnail inside 15 s. Leave one question open going into the video.
- Get cut points from word timings, then **check the waveform**: Whisper stretches a word across a pause. Cut inside silence; a camera move covers the jump.

## 2. The look
- **One accent per video.** Default: champagne `#FFCB8A` metal + pearl white, on charcoal. White carries the sentence, the accent carries the word that matters.
- Inter Tight 700, sentence case, tight tracking, thin extrusion (0.13). Inter 500 for the small second line. All caps, 900 weight or fat extrusion looks like a template.
- Metal needs something to reflect: keep the softbox studio environment. No flat yellow.
- Room behind: desaturated, about 35% brightness, soft focus. It returns to natural light as the intro ends, so the hand-off is invisible.
- **One light source per film.** A warm lamp glows behind him (`lamp` track) and swells on the biggest number. No second colour of light.
- Air: `S.dust()` puts motes behind him and a few soft ones near the lens. Never sharp specks over his face.
- Leave space. Launch films hold small, calm type on a mostly empty dark frame; go big only when he makes the claim.
- Bloom on highlights only, light vignette, fine grain (`finish.txt`). Blend glow in RGB (`format=gbrp`); blending in YUV turns the picture purple.

## 3. Moves (use 4-6 per intro, never the same twice in a row)
| Move | How | For |
|---|---|---|
| Split headline | two words either side of the head, inner letters tucked behind it | the hook |
| Orbit ring | `S.ring()`: high behind the head, low across the neck; the spoken word is front-centre as he says it | a phrase he explains |
| Rise | `pop()`: letters swing up from the floor, 0.42 s, 28 ms apart | every headline |
| Fly past the shoulder | camera passes z = 0 at x of about 560, beside him, with roll | leave the room |
| Data world | real count of real things (23,000 dots = 23,000 clinics) | scale |
| Pull back out | reverse of the fly, Josh re-enters in front of the world | return |
| Skyline | instanced beams rise behind him on the number | the answer |
| Settle | camera returns exactly to [0,0,D0], grade to 0 | hand-off |

Rules:
- One camera path for the whole intro. It never stops dead and never cuts to black.
- 2-4 words on screen. **Nothing ever crosses his eyes or mouth.** Whole words stay readable; at most one or two letters tuck behind him.
- Something new every 1.5-3 s, but one focal thing at a time.
- A word lands on the frame he says it (up to 2 frames early, never late).
- Hold a headline at least 0.7 s after it settles.
- Every number on screen is one he says. Label illustrations as examples.

## 4. Sound (`sound.py`, all original)
Voice first, then hits, then music. Whooshes **peak on** the cut. Hits land on the word. Cut the music for about 0.3 s before the biggest hit: that silence is what makes it big. Ticks climb in pitch when things count up. Master around -14 LUFS.

## 5. Build it
```
cd vsl-funnel/ads/render/depth && npm i --prefix $WORK/eng three@0.170.0
export DEPTH_MODULES=$WORK/eng RVM=$MODELS/rvm_r50.onnx     # github.com/PeterL1n/RobustVideoMatting, release v1.0.0
python3 prep.py SPEC.json frames && python3 prep.py SPEC.json plate
THREADS=1 python3 prep.py SPEC.json matte clipA clipB &     # one process per core; about 6-15 s a frame, so start it first
./sheet.sh X.scene.js $WORK look.jpg 0,0.5,1.1,...          # stills at any output time; works while mattes are still running
python3 sound.py X.cues.json $WORK/mix.wav
./render_all.sh X.scene.js $WORK $WORK/f1 NFRAMES 1 8 4     # resumable; scale 2 = 4K
./assemble.sh $WORK/f1 $WORK/mix.wav HANDOFF_FRAMES_DIR FIRST_FRAME OUT.mp4
```
- Copy `sellers_intro.{json,scene.js,cues.json}` and change the lines, words and `track()` keys.
- `plate` needs a locked-off camera and 20+ moments where he sits in different places. If the camera moves, use a blurred frame as the plate and keep moves under about 5% of frame.
- Only cut out clips where he is on screen.
- Render in separate browser processes. Parallel tabs in one browser flicker.

## 6. Check before anyone sees it
1. Stills every 0.5 s: no cropped words, nothing on his face, hair edges clean, no typos.
2. Difference between neighbouring frames: no single-frame spikes (flicker) away from planned moves.
3. Watch each transition as a strip of consecutive frames.
4. Last intro frame against the first frame of the video: same framing and light.
5. Loudness, and that every word of his is audible over the music.
6. After publishing, compare the 0:30 retention against his last three videos. That number, not taste, decides what stays in this file.
