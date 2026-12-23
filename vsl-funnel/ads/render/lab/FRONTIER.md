# Frontier: the ten we build next

84 ideas came in, 24 were short-listed, and many of those were the same idea twice. After merging, these ten are left, in building order.

I tried all ten in small tests before writing this: six on his real picture, four as plain line drawings. Numbers below are measured unless they say "estimate". **Everything was tested as stills. Nothing has been watched as a clip yet**, so timing is the open question for all ten.

The test scripts and pictures are in `$LF/lab/frontier/` (scratch, not in the repository). Run `python3 $LF/lab/frontier/NAME.py`; each takes a few seconds.

| # | Name | Kind of trick | Goes first into | What the stills showed | Script |
|---|---|---|---|---|---|
| 1 | The middle that was never there | his head hides the lie | bragging, 0 to 7 s | works on the real picture, no leak in 122 frames | `middle` |
| 2 | His hand is the gauge | his real gesture is the measurement | bragging, 39 to 43 s | works on the real picture | `gauge` |
| 3 | Two feet under the door | acting with light only | ghosted, 52 to 61 s | works on the real picture | `feet` |
| 4 | The wall kept count | a memory on a real wall | ghosted, all through, paid off at 39.5 s | works on the real picture, but the whole reel must be framed with him further right | `marks`, `marks_in_reel` |
| 5 | The NO that is a YES | one object, two readings | hope_well, 60 to 64 s | works on the real picture | `noyes_cup ny` |
| 6 | The one in front | supply hidden in the line of sight | maths, 29.7 to 39.5 s | nothing shows through, checked by pixel | `lane` |
| 7 | The town that is the number | scale | maths, 3 to 10.5 s | the number reads and the count is right | `town` |
| 8 | One outline: the cup is two friends | figure and ground | bragging, 49 to 57 s | the faces read at once, the cup needs a better outline | `noyes_cup cup` |
| 9 | The question pressed into the page | ink and paper | hope_well, 9 to 15 s and 53 s | reads, in plain pen strokes | `page` |
| 10 | Going in circles was a climb | one viewpoint hides the depth | ghosted, 25.7 to 29.6 s, or the next film | the ring is perfect, the reveal only works when the camera also dips | `climb` |

google_1000 gets none. Its notes ask for three cuts to his face, not for a trick.

## Rules for all ten

- **Beat what is there.** Each one replaces a picture in the reel, it never joins it. Put old and new side by side. If the new one does not win, it waits for another film.
- Nothing else moves during the turn or the reveal. Hold at least 0.8 s before it and 1.2 s after it.
- Cut to his face between two of these. At most one turning object in a reel.
- The seconds here are only for finding your way (today's cut). Hang every cue on a word with `at()`.
- `flow.still(c)` in every shot that depends on the viewpoint. The engine's small drift gives the trick away.
- Checks belong in the render. If a leak test or a count fails, stop.
- One file per technique, `lab/frontier_NAME.py`, with a function that takes `(c, T, ...)`. The owner of the reel plugs it in.
- Costs are milliseconds per frame at 540x960, drawing only, on the shared machine, without extra shutter pictures.

## Write this first: `lab/frontier.py`

```python
import numpy as np, motion as M, vert, flow, physics
HANDS = np.concatenate([np.load(f'{M.LF}/hands_{k}.npz')['p'] for k in range(4)])      # frame, hand, point, x/y in source pixels
def tele(c, E=120.):                       # stand 120 units away and zoom in, so one unit stays one unit: depth no longer changes size
    flow.still(c); c.cam(pos=(0, -(E - 14), 0), fov=E / 14)
def edge(q, w):                            # a flat piece seen from its side is one straight stroke, or it folds over itself and leaves hollow corners
    return (q[np.argsort(q[:, 1])[[0, -1]]], w[:2]) if np.ptp(q[:, 0]) < 26 else (q, w)
def covered(T0, T1):                       # grid (left edge x = -5.4, top z = 9.6, cells of .04): below -.05 he hides that spot in every frame
    physics.outlines(T0, T1); return np.max([physics.outline_field(i / M.F)[0] for i in range(vert._i(T0), vert._i(T1))], axis=0)
def rest(a, b):                            # height at which his highest fingertip rests between two seconds of the clean edit
    y = HANDS[round(a * M.F):round(b * M.F), :, 8, 1]; y = np.where(np.isfinite(y), y, 1e9).min(1); return np.median(y[y < 1e8])
```

## 1. The middle that was never there
*Merged: "The middle that was never there" and "The building you imagined".*

**You see** a grand building behind his head under a $10 MILLION sign. The camera pulls back, his head is out of the way, and there is no building: two painted boards on sticks, with a tiny shop between them that was there all along.

**How**
- Start at `cam(0, 1.3, d=0)`. In the wide frame (1.0) it cannot work: he moves his head too much, and at the height of his hair there is no spot he covers in every frame. At 1.3 a roof fits behind him.
- Two boards at depth y = 5. Raw edges at x = -1.15 and 2.55, roof at z = 2.0, ground at z = -0.62 (heights as they look at depth 0, so multiply them by 19/14). The outer ends lie outside the frame.
- Roof, cornice and ground have the same height, width and seed on both boards. Windows run on every 1.15 units across both. That is what makes the eye join them.
- Sticks and shop are drawn from frame 1, hidden.
- Leak test: 14 points down each raw edge, all below -.05 in `covered()`.
- On the word: `cam(at('$500,000') - .12, .84, d=.9)`. Only his picture gets smaller, the set stands still. The edges come out first, then the sticks, then the shop. Caption on his shirt from there (`vert.CAPY`).

**First test** passed: from 0.1 to 5.3 s no raw edge shows in any frame, the closest is .17 units inside his outline. *Next:* a 7-second clip without sound for one person who has not seen it. Stop it at second 3 and ask what is behind him.
**Kill it if** they say "two houses" or notice an edge.
**Cost** 15 ms, about 70 lines, no Blender.
**Earned by** somebody who believes in more than there is: "They want $10 million for a $500,000 business." It also gives the reel the first frame its notes ask for: the absurd thing, finished, with the number on it. It replaces the shop with the tower shadow.

## 2. His hand is the gauge
*Merged: "His hand is the gauge", then "He paints it with his own hand" as a second step.*

**You see** him show "market rate" with a flat hand, and a line runs out of his fingertip at exactly that height. He lifts his hand and a green line rides up on it. The hand goes, the gap stays.

**How**
- Find the rests: fingertip (point 8) within 45 source pixels for 9 frames or more, then a second rest at least 230 pixels away within 1.6 s. In all five reels this finds one clean pair that means a level.
- `y1 = rest(1410.1, 1411.1)` is 704, `y2 = rest(1412.0, 1412.62)` is 188.
- Height on screen: `z = (M.H / 2 - (v[1, 1] * y + v[1, 2])) / 200` with `v = M.VIEW(T)` fresh in every frame.
- White line: starts at `ti.finger(T, 8)`, reaches both frame edges in 0.4 s. Green line: the fingertip's own height, kept between the two rests, frozen on y2 from 41.95 s on.
- Slanted strokes fill the gap beside his head. One label, MARKET RATE. All of it is behind him, so his cut-out ends the lines at his face.
- Size 1.3 with his head at x = .42. In the wide frame half the picture was empty and his head cut the label.
- **Second step, only if the first is loved:** he mimes painting (maths, 23.3 to 25.6 s). The hand is seen in 91% of those frames, 90 frames in a row without a gap, with 17 changes of direction. Each pass leaves a `ti.stroke` at the fingertip (fast = thin), hangs there 0.35 s, then `flow.become(direct=True)` bends it into one stroke of the beach picture. Match passes to strokes by direction and length. Never more than three in the air.

**First test** passed: six frames, hand and line meet. *Next:* clip 39.2 to 43.4 s, then check line against fingertip frame by frame.
**Kill it if** the line is more than 12 pixels (at 1080) off the finger, or trembles. Second step: if strokes must be reversed to fit.
**Cost** 5 ms, about 45 lines. Second step: estimate 10 ms, 120 lines.
**Earned by** a comparison he shows with his hand: "They've got above market rate for their business." Never where a hand only rests.

## 3. Two feet under the door
*Takes its rule from "He can only step on what is said": a foot lands only on a stressed word, and a pause is a hold.*

**You see** the bottom of a shut door, a strip of light under it, and two shoes standing in it. The light goes out: nobody home. An envelope slides under. The light comes back, and the shoes are right at the door.

**How**
- Frame the bottom of the door, not the door. With the whole door in the picture the feet were ten pixels wide. `flow.still(c); B.aim(c, (0, 0, 0), 14, up=.36, z=4.15)`, door 7.8 wide, gap .52 high, shoes .95 wide.
- The whole performance is one row of 520 numbers: how much light gets out at x. `L = lamp * product over shoes of (1 - step((w / 2 - |x - foot|) / (.02 + .05 * behind)))`. `behind` is his distance from the door: far is soft, close is sharp.
- Light on the floor: 80 rows. The row at distance d is L blurred by `.03 + .20 * d`, times `exp(-.62 * d)`. `LL.decal` lays it down. Nothing is painted by hand.
- Shoes are dark shapes in the lit gap. Their width says which way he faces. A thin line of light under one shoe says the weight is on the other.
- Acting: he walks in on "I always turn". Light out on "off" (53.84). Envelope on "emails" (54.92). Light on at "but" (55.54), shoes at the door. Weight left, right, left on "keep sending it through". His face for "I just need to see". On "what is this" (60.16) the door opens and `LL.light(spot=, him=True)` throws the first real light on the real pillar.

**First test** passed: seven stills. *Next:* clip 51.8 to 57.5 s without sound. Somebody should say "he is hiding".
**Kill it if** anyone says barcode or horror film.
**Cost** 11 ms, and about 60 ms for the second in which the door opens. About 110 lines, no Blender.
**Earned by** somebody who is there and pretends not to be: "I always turn your calls off. I don't read your emails, but ... you keep sending it through." It replaces the ringing phone and the letter box.

## 4. The wall kept count
*Merged: "The wall kept count" and "It was there the whole time".*

**You see** a small pen stroke appear on the real pillar behind him every time he says "calls". Nobody mentions it. Then the office lights go out, only the pillar stays lit, and there are seven.

**How**
- Count from the word list, never by hand: "calls" at 3.33, 5.66, 15.83, 17.60, 19.16 and 20.57, "phone call" at 34.3. That is seven before "all of a sudden" (39.47). The eighth is "spam calling" (41.97), drawn live, in green.
- Space: the same patch of pillar must be free in all those shots. With today's framing it is 65 x 200 pixels (of 1080 x 1920). With his close-ups at x = .58 instead of .5 it is 106 x 405 in the wide shots and 158 x 600 in the close-ups. Without this step the idea is dead.
- `S = ti.Surface('pillar', (636, 560), (690, 560))`. Upright strokes 1.35 `S.len` long, .17 `S.len` apart, every fifth one across, the second group below the first. `S.line(..., p=ease((T - word - .05) / .25))`, fixed seeds.
- Dark marker in daylight, white ink in the dark set. Daylight shots need a `@shot(dim=0)`; then his cut-out covers the wall by itself.
- Reveal: nothing is drawn. `LL.house()` goes out in three banks, one `LL.light(spot=)` stays on the pillar, camera 1.35 with his head at x = .66.
- In the wide shots the wheel's rope hangs right there: at x = .5 it runs through the marks from 20.6 s on. With his head at x = .61 in the wide shots too, the marks stand clear of it in all of them.

**First test** passed: stills from all the shots, also together with today's drawings. The strokes sit on the paint and his hair covers them. *Next:* the whole reel for one person. They should not mention the marks before 39 s, and should find them when they go back.
**Kill it if** it is taken for dirt, or the left edge gets messy.
**Cost** 1.3 ms, plus 95 ms for the house lights during the reveal. About 80 lines, plus new framing for all of ghosted.
**Earned by** a claim about repetition that the film proves on itself: "It takes 7 to 17 times for someone to ... understand something."

## 5. The NO that is a YES

**You see** a NO over his head. It turns a quarter like a sign in the wind, and the very same lines say YES.

**How:** `tele(c)`, then everything inside `flow.turned(c, (0, 0, z0 + S / 2), rot(yaw=-u * pi / 2))`. S = 1.9, pen weight .72 of the lettering. x is left to right, y is depth, xl and xr are the two posts of the N.

| Piece | Where | From the front | After the turn |
|---|---|---|---|
| flat Y, depth from -(its width + .1) S to -.1 S | sheet x = xl | left post of the N | Y |
| flat S, depth from .58 S on | sheet x = xr | right post of the N | S |
| the N's diagonal, (xl, .93) to (xr, .07), and the O | sheet y = 0 | themselves | stem of the E |
| three bars, depth 0 to .42 S, at heights .93, .5, .07 and x = xl, middle, xr | pointing at the lens | three points on the diagonal | bars of the E |

- Pass every piece through `edge()`.
- The turn: `flow.antic`, 0.8 s, landing on "yes" (62.63), under `flow.shutter(3)`. No overshoot in the angle, let the string swing instead. Red, white while it turns, green when it lands.

**First test** passed: five stills over his picture, both words read at once. From the normal 14 units the letters came out at different heights, from 120 they are right. *Next:* clip 60.3 to 63.7 s.
**Kill it if** a stranger cannot read both words from two stills, or the middle looks like a tangle at real speed.
**Cost** 2 ms, about 60 lines.
**Earned by** no and yes in one breath: "If it's a no, see you later, bye. If it's a yes, oh, tell me more." It replaces the two-sided sign in the owner's hand. Once in a film.

## 6. The one in front

**You see** a clinic say no and drop away. The same clinic is standing there. Again. Then the camera rises: a whole line has been waiting behind the first one the entire time.

**How**
```python
lane = [(0, 9 * k, 0) for k in range(153)]; flow.still(c); B.aim(c, (0, 0, 1.87), 14, up=0, z=4.6)
items, n = B.crowd(c, lane, ('clinic', 'clinic_mid', 'clinic_far')); B.draw(c, items)
```
- All of them stand on the line of sight at half the height of a clinic, so each hides the next. Only the place of the lens counts. Tilting it to put the clinic above his head changes nothing.
- First no on "see you later" (29.73): it turns red and falls straight down behind his head. Then 0.6 s of rest, because nothing has changed. The others close up: clinic k starts `.12 + .018 * k` seconds later (`flow.land`), so a step runs back down the line. Two quicker ones before "thousands".
- Rise on "thousands" (34.92): up 0 to .30, yaw 0 to .22, distance 14 to 80 on a log scale, under `flow.shutter(3)`. That was the best picture: a street of roofs to the horizon. After that only drift on.
- On "millions" (36.15) more lanes slide out sideways from behind it, at a third of the brightness.
- The door that opens at 39.5 s is the door of the clinic in front.

**First test** passed: everything behind the first one painted red, 0 red pixels in the frame. *Next:* the rise as a strip of ten frames over his picture.
**Kill it if** a roof edge shows during the hold at 1080x1920, or the drops feel like a slot machine.
**Cost** 8 to 13 ms for one line, estimate 40 ms with all lanes out. About 60 lines, the clinics exist.
**Earned by** a loss that does not matter because the next one is already there: "If people don't want to sell their business, see you later ... there are thousands, if not millions, of these prospects waiting for you." It replaces the café, the plain and the planet.

## 7. The town that is the number

**You see** one clinic, then streets of them. The camera keeps pulling away until the town turns out to be the handwritten number 23,000. The 150 he needs are the green tip where the pen first touched the paper.

**How**
- Take the pen strokes of `ti.Text('23,000', size)`. Every 6.6 units along a stroke put a row of clinics across it, 8.4 apart, as many as the pen pressure allows. Drop doubles nearer than 5 units, because strokes overlap where they meet.
- Bisect the size until the count is right. Size 925 gives 23,011: leave out the last eleven. The number is 3,334 units wide.
- Numbers 1 to 150 along the pen are green: a block of about 120 x 180 units at the top of the 2.
- `B.crowd(c, P, ('clinic', 'clinic_mid', 'clinic_far'), p=...)`. `p` follows the place along the pen, so the town writes itself.
- `B.aim`: distance 14, then 96 on the 150, then 4,700 on the number, the same factor every second. `up` from .56 to 1.3. Target = tip * (1 - g ** 1.6) with g = (distance - 96) / (4,700 - 96). With that the green tip never leaves the frame.
- Past distance 1,800 the clinics are closer than two pixels. Fade in the same strokes solid (`Text.draw(shape=)`, laid on the ground), or it shimmers.
- Hold the finished number 1.2 s with the caption off (`vert.MUTE`).

**First test** passed: count, reading from 4,300 and 6,500 units, and a green tip of 22 x 32 pixels at 540 wide. *Next:* a 5-second clip of the pull-back.
**Kill it if** a viewer does not say by himself that the houses are the number.
**Cost** 23 to 37 ms (measured in `blend_ink.md` for 23,000), more in the fast part. About 80 lines, one table built once.
**Earned by** a small number inside a big one: "I only need a hundred or 150 or so of these clinics. There are over 23,000 clinics in Australia." It replaces the field with the number written above it.

## 8. One outline: the cup is two friends
*Merged: "The cup that starts talking" and "What his friends see".*

**You see** the winner's cup with 10X on it. Two eyes open beside it, and the edges of the cup are two friends, face to face, saying wow.

**How**
- One function r(z): the left edge is -r, the right edge is +r. Two `c.path` strokes with fixed seeds, never redrawn. First version, height and half width in cup heights, smooth curve (PCHIP) between the points: `(0,.40) (.07,.38) (.13,.30) (.18,.205) (.235,.165) (.275,.175) (.305,.145) (.335,.125) (.355,.150) (.375,.125) (.41,.115) (.44,.140) (.465,.135) (.50,.050) (.53,.060) (.58,.115) (.64,.165) (.70,.175) (.76,.20) (.84,.27) (.92,.36) (1,.42)`.
- Cup: dark paper between the strokes, a rim and a foot. Faces: rim and foot write off (`p0`), the paper moves to the outside, then eyes, brows, one ear line each. The 10X stays where it is. Now it is the thing they look at.
- Mouths: open a notch between z = .37 and .45 and push everything below it down by the same amount.
- Words: 10X at 51.26, eyes on "oh my God" (54.4), left mouth 56.18, right 56.32, both 56.84.
- "What his friends see" turned a trophy into an hourglass. The sum is easy (x = ±r1(z), y = ±r2(z), no solver) and does not tangle. But this cup already looks like an hourglass, so it needs no turn: on "I need to wait for all my money" a few green grains run through the neck. Third meaning, same line. Only if the faces are loved.

**First test** half passed: the faces read at once, the cup reads as a goblet. *Next:* five outlines side by side, each as cup and as faces, one second each.
**Kill it if** none of the five is both, or it does not beat the man with the crown shadow that stands there now, which is good.
**Cost** 2 to 4 ms, about 80 lines. Most of the work is the outline.
**Earned by** a prize that is made of what other people say: "And then all their friends and all the people go, oh my God, that's crazy, wow, wow, wow."

## 9. The question pressed into the page

**You see** a page with one polite line on it. A marker shades the empty part, and the question he never dared to send stands there as gaps in the shading.

**How**
- The idea came with paper grain, which would leave our style. So the shading is plain pen strokes, and the pen lifts wherever the page has a dent.
- Dents: draw the strokes of the hidden `ti.Text` lines into a map G, 40 pixels per unit, at .62 of their width, softened by one pixel.
- Shading: slanted strokes (slant .5), .05 to .075 units apart, .045 wide. Along each stroke the width is `.045 * (1 - 1.25 * G)`. Below 12% the pen is off the paper, so one stroke becomes several.
- One zigzag hand movement lays them in order, with `ti.marker` at the front. Finished strokes go into one picture (`LL.decal`), only the last 14 stay live.
- It starts on "question" (9.85), clears HAVE YOU EVER and THOUGHT ABOUT, and stops on "asking" (14.31). The third line stays blank on purpose. SELLING? comes up with one last sweep when he finally asks it (about 53.5).
- Never shade over the polite line.

**First test** passed at spacings of .105 and .075, failed at .15. *Next:* one second at 1080x1920 through the real export, looked at on a phone.
**Kill it if** it turns grey or shimmers after compression, or takes more than a second to read.
**Cost** about 100 ms with all 550 strokes live, estimate 10 ms with the finished ones stored. About 90 lines.
**Earned by** something unsaid under something polite: "Because you have a question that needs answered ... and you feel bad for ... asking." It replaces the desk scene, which is right but slow.

## 10. Going in circles was a climb

**You see** a phone run round and round a ring, past the same door every time. The camera dips and swings to the side, and the ring is a road that winds up to that door.

**How**
- Each lap is 1.10 times further away and 1.10 times larger than the last. With `s = 1.10 ** k` and `a = pi / 2 - 2 * pi * k`: `P = (1.5 * cos(a) * s, 14 * (s - 1), (4.9 + 1.5 * sin(a)) * s)`. Seen from the lens all laps are one circle, exactly. No pen wobble on them.
- Seven laps. With 17 it is a bed spring.
- The door stands on the last lap. From the front it stands on top of the ring, and the phone passes it once per lap.
- Draw far laps first, each with a dark line three times as wide under it, so you see what passes in front.
- Camera: turn the world about the middle of the path, yaw 0 to .55 and pitch 0 to .4 together, step back from 14 to 20 units and keep that middle where the ring was. `flow.glide`, 1.3 s, on "understand" (29.19). The dip makes the climb: with the swing alone it is a spring lying on its side.
- The office follows by a third of the swing. Take some back with `M.ROOM` if the edge of the plate shows.

**First test** passed as lines only. *Next:* show the last frame to three people: road or spring?
**Kill it if** two of them say spring.
**Cost** 12 ms, about 70 lines.
**Earned by** work that seems to lead nowhere: "It takes 7 to 17 times for someone to ... understand something." The head full of envelopes that stands there now is clear and funny. If this does not beat it, it opens the next film.

## Waiting, and why

If one of the ten dies, the first two here take its place.

- **He can only step on what is said:** its rule already lives in number 3. The full bridge is first reserve, for the six seconds of plain face in ghosted (30.2 to 36.5).
- **The same ten million:** the right argument (same amount, other shape), but squashed it is a bar chart. Second reserve, changed: a tower of ten $1M blocks too tall for the picture simply lies down and fits under the $1.5M line.
- **Same sheet, new structure:** true and cheap, but a number on folding paper looks like a presentation, and the tower says the same thing.
- **Same wire, two deals ($10M, 10 YRS):** the cleanest of six ideas that turn one word into another. It waits until we know how people react to NO and YES.
- **One wire, two prices ($10M, 10 YEARS):** the same trick with more pieces. Keep its exact sum for two viewpoints for whoever builds the wire.
- **One price, two chairs ($10M, $500K):** sharp meaning, but forty small pieces, and it would compete with number 1 for the same sentence.
- **Same ink, other side ($10M, WHEN):** WHEN alone says less than 10 YEARS.
- **Same ink, other side of the table:** the camera steps sideways instead of the word turning. Halfway it is a pile of sticks. Try it as the camera for the wire, not on its own.
- **One step to the side:** the same, with the room sliding along. The engine moves the office by only a third of the drawing's swing, so that has to be solved first.
- **The one-metre empire:** the owner leans on the roof of his own headquarters. A real joke, but it needs a model and a walking figure, and number 1 tells it faster.

## What the masters know

Mostly read as search summaries, not full papers. A star means it is our own conclusion.

1. Decide what must not change: the ink, the length, the amount. The strongest change is the one where only the viewpoint moves.*
2. Every illusion is built for one spot. Plan first how you leave it, because leaving it is the reveal.
3. A zoom shows no depth. A small step to the side does.*
4. What covers what convinces more than any shadow. A cut-out must also cut the shadows and everything you add later.
5. Pull back at a fixed pace, the same factor every second, and keep the starting point in the picture.
6. Let one number drive everything: an angle, a distance, a load. Work out the rest from it and nothing drifts apart.*
7. Hold still before the move and after it. Hand over to the next motion where the speed is already zero.*
8. The thing that is hit answers within one frame. Pause while the two still touch, and only for hits that matter.
9. Weight is in what carries, waits or keeps a mark, not in a shaking camera.*
10. A smear is one solid shape, not many copies.*
11. Decide which piece of ink appears first. That matters more than the easing.*
12. Thought comes first: the look or the head turns, then the body, then you wait. The laugh is in the wait. A figure without a face acts by where it points.
13. Eyes rest on his face and see sharply only about a sixth of the phone's width. Put the thing where he looks, just after he looks.*
14. Slow changes go unseen, and changes hide inside movement.
15. A trick that uses what a body hides survives being watched again. A trick that only distracts does not. Reels loop.
16. Things that move together are seen as one thing, even without line or colour.
17. What the viewer fills in behind something is real to him, even when he knows the trick.
18. Move light, do not add it: what is dark is dark because its light went elsewhere. One small lamp in a dark room makes a shadow you can read.
19. Cheat the timing, never the physics. Let the material's own rule make the point: paper folds, a dent stays, a rope sags.*
20. Nobody feels a big number, and above about 20 dots we guess too low. Show one, let people trust it, then move away from it without changing it.
21. Show the evidence early and in the open. Let light, viewpoint or his position reveal it later.*
22. The best graphic measures what he just did, stays where it was put, and is one line, not five.*
23. A match of shapes must carry the meaning too. Swap on the frame where both pictures are the same.
24. Give the film one physical rule. Show it in frame one, never explain it, never break it.*
25. Fix by hand what must be exact: the word, the letter, the count. Let the machine try thousands of the rest, and let a person choose between the last two.


# The skeptic's verdict (read before building anything above)

**Result: 0 BUILD as written, 5 CHANGE, 5 DROP. Build first: 7, then the first half of 3, then 2.**

The plan is partly out of date. Its "now" picture of bragging is from 02:13. bragging and hope_well were rebuilt at 02:22, and ghosted was committed at 02:30. Several pictures the plan wants to replace are now better than the ones it compared against.

I read the code, looked at the existing stills and ran small read-only checks. I wrote no files and watched nothing as a clip. "Reads as" and "better" are my judgement; the numbers are measured.

## Per technique

1. **The middle that was never there: CHANGE (new slot).** The trick is sound: the raw edge stayed hidden in all 127 frames, including frame 0 and the cut.
   - **Slot:** keep it out of bragging 0-7 s. That now opens on a $10M tag hanging from a tiny shop, and a still, motel-like strip for 5.3 s is weaker. Save it as the opener of the next film.
   - **Fixes:** raise the outer ends of the boards so it looks grand. Mute the caption and draw $500K, because at size .84 y = 3000 is on his face and his shirt is under Instagram's buttons. Hold 1.2 s after the reveal; today's cut leaves 0.8 s.

2. **His hand is the gauge: CHANGE.**
   - **Framing:** do not use size 1.3 with his head at .42. His raised fingertip lands at x = -32, outside the picture. Keep the tested 1.0 / .5 and set the label in two rows.
   - **Line:** do not glue it to the finger. His hand bobs, so the line would change direction 6 times. `ti.finger` is also typically 19 px off the raw tracking in height at 1080, and the plan's own limit is 12. Let the line only rise, never fall, and freeze it at about 41.46 s. From 41.9 s his hand melts to about 2/3 opacity at the picture edge.
   - **Test:** it must beat the seller standing on his pile above the market line. The medal at 42.5 s is made from that pile, so the pile has to come back on the cut at 42.46.

3. **Two feet under the door: CHANGE (first half only, about 51.8-55.5 s).** He walks in, the light goes out on "off", and one envelope slides under on "emails".
   - **Then:** cut inside to today's letterbox scene, where letters pour in and the owner picks one up. The plan's second half has no picture for "keep sending it through".
   - **Fixes:** the lens looks down 37 degrees, so the door splays like a stage. Use a level camera and shift the picture up. Lower the knob, which now sits at z 9.57 with the frame ending at 9.6. Without it the door is a black slab.

4. **The wall kept count: DROP.** The wall shows 7 while he says, and the reel draws, 10 calls. It is a puzzle nobody explains. The reveal lands on top of "3 MONTHS" and the snap, the reel's biggest moment. The marks change from black to white between shots, hair hides some at 34.75 s, and all of ghosted needs new framing.

5. **The NO that is a YES: DROP.** The reel already turns a NO sign into YES in the owner's hand, and LONG flips into MUCH 3.2 s later. This breaks the plan's own rule of one turning object per reel. `antic` also swings back 9 degrees, just enough to start opening the hidden Y before the turn.

6. **The one in front: CHANGE, and only after 7.** Both are "very many" pictures in the same reel, so build it only if 7 fails or goes elsewhere.
   - **Start:** at 32.4 s, with the drop on "don't give a f*ck". Leave "see you later" on his face.
   - **Models:** raise `near` in `B.crowd`. At the end of the rise 131 of the 153 clinics are plus signs, and the front one changes model twice in full view.
   - **Camera:** stop at about distance 40, not 80, where the first clinic is only 81 px wide. Use almost no yaw, so the line climbs the tall frame.
   - **Expect:** the second clinic appears at 61% size, so it has to step forward. "Nothing has changed" is not true.

7. **The town that is the number: CHANGE (small), then build.** It fits the reel's main point best: the crowd is the number.
   - **Spacing:** the doubles filter does not work. 1,579 clinics stand closer than one clinic's width, and 45 white ones stand in or right against the green block. Use a true minimum distance of about 6 units, then find the size for 23,000 again.
   - **The 150:** keep today's ten streets of fifteen as the pen's first mark. The plan's rows of 28 cannot be counted, and `blend_ink.md` already dropped a version for that reason.
   - **Distance:** end at 5,200, not 4,700, for a 91 px margin instead of 43.
   - **Test:** use real clinics. The still used dots.

8. **The cup is two friends: DROP.** The cup reads as an hourglass, the faces need big grey slabs, and the illusion is an old one. It would replace one of the reel's best pictures (10X and the crown shadow). The next shot starts from that same man and shadow, so it would need rebuilding too.

9. **The question pressed into the page: DROP.** Not for technical reasons: it survived the engine's glow and an H.264 test at 2.5 Mbit/s. It takes effort to read, and it is a big, bright, busy block. It also removes the first appearance of the green "?", which carries the whole reel. The slow desk scene it was meant to fix has since been reworked.

10. **Going in circles was a climb: DROP.** Every still reads as a spring, including the plan's best angle. The head filling with envelopes is clear and funny, and carries his 7 and 17.

## Build first

1. **Number 7** in maths, 3-10 s. First test: a 5-second pull-back with real clinics, ending on a 1.2 s hold.
2. **Number 3, first half**, in ghosted, about 51.8-55.5 s. First test: a silent clip that includes the cut to the letterbox. Someone should say "he is hiding".
3. **Number 2** in bragging, 39.1-42.5 s. First test: a clip with the rising-only line, side by side with the seller on his pile. If it does not win, leave the reel alone.

Before building, compare each one with the reels as they are now, not with the `now_*.jpg` sheets.
