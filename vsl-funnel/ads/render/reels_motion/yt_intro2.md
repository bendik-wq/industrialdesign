# Longer YouTube intro (version 2): plan and state on 31 Dec 2026, paused by the owner

    YOUTUBE INTRO 2: LONGER, RICHER, HARDER (owner, 31 Dec: "need a longer more fruitful intro, harder")
    Version 1 (5.5 s, R/yt_intro/out, reels_motion/r_yt_intro.py) is the base for look, type, twos, rules. Look, colours, RULES, MACHINE, REPOSITORY: treat/yt_intro.txt. Still: no episode, no story about one deal, no spoken line, no invented facts.
    
    LENGTH 16.7 s = 400 frames, 24 fps on twos. GRID: 1 beat = 10 frames (144 a minute), half beat = 4 or 6 frames (always even). Every cut and every landing on the grid. Beat number b starts at frame 10*b.
    
    HARDER means: more cuts (about 75 pictures instead of 25), bigger size jumps (word from 8 % to more than full frame), words so big that they run out of the picture, letters that hit and stop dead in 2 drawings, whole-frame pushes of 30 % in 3 drawings, hard black gaps of 2 drawings before the big hits, deep blacks, one colour jolt per section. NOT shake, flashes, speed lines, clutter. At most 3 light flashes a second: fast rows of pictures share one brightness.
    
    A  b0-7    (0-79)     "Everyone" / "tells you" / "to start" / "a business."
               crowd, megaphone or mouths, presses, city, workers; door set for "to start" (door bursts open on the word). 2 to 3 pictures a beat behind standing type.
    B  b8-14   (80-149)   "From" (small) -> "0" as tall as the picture and taller (numeral set: hall, small man before a giant 0, light behind; then archive running INSIDE the 0) ; "No customers." "No team." "No money." one per beat and a half: empty shop or chairs, one man alone at a lamp, empty till; each word group slams from another side.
    C  b15     (150-159)  black. "Or" small, 3 drawings, then dead black.
    D  b16-20  (160-209)  "Buy one." slam full frame (1 beat), then the boardroom set with a push and one hard step nearer; "Already open." "Already running." : shutter up, lights on, machines, a street with lit shops.
    E  b21-28  (210-289)  the engine of the film, 2 beats each, one verb, 5 to 6 pictures each, type grows with every verb:
               "Find it."  dial, receiver, map or street, Josh looking
               "Fund it."  papers, counting machine, vault wheel, Josh's hands (no coins, no banknotes in the foreground, no gold)
               "Sign it."  pen, contract, handshake, Josh leaning in
               "Own it."   key, door sign or shutter, "Own it." as 3D letters in a new set, longest hold
    F  b29-34  (290-349)  Josh: tiles, negative in green with his shadow, one heat drawing, real, then 10 portraits and details in rising speed (4, 4, 2, 2, 2 frames ...), eye, 2 drawings black
    G  b35-39  (350-399)  "Josh Li" hits: letters first bigger than the picture, back to their place in 3 drawings; he beside it, looking at the name; one push on b37; calm end picture for the last 14 frames.
    
    SOUND: main version with hits, harder than version 1: tight deep drum on the beats, second lower drum and short low tom figures in E, sub drop on b16, b27 and b35, one beat of full silence at C, low tone that climbs a little from A to B and in E. Still clean: own synthesis, no hiss, no whoosh, no risers, nothing harsh above 5 kHz. It has to be audible on a phone: every hit needs a knock at 200 to 900 Hz. Second version silent.
    OUTPUT: 3840x2160 and 1920x1080, each with hits and silent. Also a 1080p contact sheet of all 200 drawings.

## State (1 Jan 2027)
- The owner went on: "add his two 100% seller finance deals to it as well, also more aura music". Now 510 frames, 21.25 s. Section H (beats 29 to 38) between the engine and Josh: He did it. / Twice. / Deal one. 100% seller financed. / Deal two. 100% seller financed. Only these facts.
- `r_yt_intro2.py` follows voice/mix.json. Second half-size draft with both pieces of music is done.
- FINAL rendered 1 Jan 2027: 3840x2160 and 1920x1080, each with music a, music b and silent (R/yt_intro2/out/josh_intro2_*).
- Deal one shows no place: pen on our own contract, standing 100% (set `hundred`) with signature and key on the fronts (`front()` is the camera of the set, `WIDE` its width), handshake from the archive. Never use deals/deal1_front.png (rights not clear).
- Deal two is his own walk through the clinic. Not used because of their licence mark: e12, e14, e15, g4.
- In the engine only parts of him (eyes, hands, collar); his face comes in F. Portraits are placed by his eyes: table `HEAD`, `portrait()`.
- e13_stamp shows JPEG blocks in this grade: g3_paper_stacks (same photograph, wider) is used.
