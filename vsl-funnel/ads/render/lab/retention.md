# Retention: what is measured, what is folklore, and what we do about it

**How I read the sources.** This machine cannot open the papers (only search works), so every number below comes from abstracts, press releases and summaries. Good enough to choose a direction, not to quote in public. Nothing here was measured on our own reels.

Grades: **A** measured on short video at scale. **B** measured well, on something close (TV ads, articles, lectures, brand Reels). **C** plausible, nobody has shown it.

## What is measured, and the decision it changes

| Finding | Grade | So we |
|---|---|---|
| Leaving is front-loaded. TikTok data donations: 24% of views skipped before 20% of the video, 40% before half, median attention 82% of the video. [1] | A | spend the most care on seconds 0 to 5, and accept that the curve always falls there |
| Longer can win. 1.1 million TikToks: over 60 s reached about 43% more people and got 64% more watch time than shorter ones. On Instagram, views climb with length. Correlation: people with a story to tell also make longer videos. [2, 3] | A- | keep 60 to 80 s, if every second has a job. Length is not a goal |
| Instagram names three signals: watch time, likes, sends. Sends matter slightly more for people who don't follow you. [4] | A (their own statement, second hand) | give each reel ONE moment you would forward, and let it stand still long enough |
| Speech in the first 3 s: about 25% better retention at 10 s. A person in the first 3 s: about 10%. The person's effect is gone by 30 s (-2.4%). 10,110 Facebook Reels of 704 brands. [5] | B | he speaks and is visible in frame 1; after that his face alone does not hold them |
| Drawn or on-screen text on top of speech: slightly LOWER retention in the same study. [5] | B- | never show the spoken words twice (caption and drawing) |
| When people's gaze scatters over the picture, they zap. Eye tracking, nearly 2,000 people, 31 TV ads. [6] | B | one thing to look at. This is the best evidence behind "too messy" |
| Uncertainty and easy words keep people reading; certainty and hard words lose them. 600,000 reading sessions. [7] | B | always leave one question open; answer it only when the next one is on the table |
| Stories with more and bigger reversals are better liked. 30,000 films, shows, books, pitches. Correlation. [8] | B- | BUT and THEREFORE, not AND THEN |
| Cuts and camera changes raise attention and memory without overload, even fast ones (TV, lab). [9] | B | change the picture when the thought changes. No proof of a "best" number of seconds |
| 61% of rewatch peaks in 862 lectures sit on a visual change. Talking head mixed with drawings, and drawing by hand, hold better than slides. [10, 11] | B | our style is on the right side of this |
| Viewers read subtitles at 20 characters a second and still follow the picture; faster is untested here. [12] | B (reading, not leaving) | keep captions under 20 a second where he allows it |
| Simple headlines and negative words get more clicks (about 2.3% per negative word). Huge headline experiments. [13] | B | plain cover lines; "stop writing", "ghosted" are fine because they are true |
| Technical picture quality barely predicts engagement (90,000 Snapchat videos); sound and content add more. [14] | A- | do not burn hours on polish nobody sees at phone size |

## Folklore (use as taste, never as proof)
- "You have 3 seconds" (or 1.7, or 8). The curve falls smoothly; there is no cliff with a number on it.
- "65% of those who watch 3 seconds watch 10." I could not find a source.
- "Cut every 2 to 3 seconds." No study shows a best rate for leaving.
- "Sends count 3 to 5 times a like", "70% retention makes you viral". Vendor blogs, no method.
- "A perfect loop doubles watch time." Loops help very short clips (up to 7 s) in one study. For 70 s nobody knows. A clean loop costs us nothing, so we do it.
- "Silence kills." Plausible. A pause before a punchline is not silence.

## retain.py
`python3 retain.py NAME` (draft) or `VIDEO.mp4`. It gives an index per second and names what pushes it up. 100 is the average second of our ten older reels.

**It cannot know:** if the story is interesting, if a drawing is understood, if he is funny, who gets shown the reel, or the real percentage who stay. The ten reels came without retention curves, so they only teach it what is normal, not what works. Open questions and payoffs are marked by hand (`retention_story.json`), so that part is my reading of the story with a number on it. Use it to compare two versions of ONE reel and to find seconds to look at. Never use it to rank ideas.

**What it told us, honestly.** The measurable faults of the five drafts are x0.95 to x1.02 of the older reels: no real difference. What is better about the new ones (story, drawing, a joke) is exactly what it cannot measure. It was useful for finding seconds: it named the 38 seconds without a close-up in google_1000, the empty opening of bragging and the captions lying on drawings in maths. It also marked the greeting ring in hope_well as its worst moment (movement everywhere); I disagree and would keep it.
Compare drafts with drafts and mp4 with mp4: in a draft it sees the drawings alone, in an mp4 it has to guess from the top of the picture.

**How it becomes real:** after posting, copy the retention curve from Instagram's insights into a CSV (`second,percent`), then `python3 retain.py fit curve.csv NAME ...`. It moves the weights towards what happened. Tested on made-up curves with known causes: five reels were enough to find two strong causes (true 1.8 and 1.5, found 1.52 and 1.37), two reels were not. So collect five before believing it.

## What all five drafts taught me
1. **The words are on screen twice.** HOW IS YOUR WEEKEND drawn round his head with the same caption under it. Either the pen says it or the caption does.
2. **The best picture gets half a second.** The open door in maths stands 0.3 s, the green 4 0.4 s, the BOSS in google_1000 0.9 s. hope_well now holds its key question for 2.5 s and is better for it. The build gets the time, the result does not. Build faster, hold 1.2 s or more.
3. **Frame 1 is the quietest frame.** An empty sign, a tiny shop, a small wheel. The opening picture should be the finished absurd thing, moving.
4. **Big crowds turn into carpet.** 23,000 dots are a grey texture on a phone. If the number is the point, write the number, and make it the brightest thing.
5. **Faces come in lumps.** 6 s of close-up in a row, or none for 38 s. Size should change at least every 9 s.

## Needs from the engine
- `vert.mute(t0, t1)`: no caption while the pen writes the same words.
- Cut-out: keep only the piece that is connected to his head. In hope_well a passer-by is cut out with him (source frames about 22055 to 22072).

Sources (as found by search): [1](https://arxiv.org/pdf/2301.04945) [2](https://buffer.com/resources/longer-tiktoks-get-more-views-data/) [3](https://www.socialinsider.io/blog/social-media-video-statistics/) [4](https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-for-2025/738034/) [5](https://emplifi.io/resources/facebook-reels-data/) [6](https://research.tilburguniversity.edu/en/publications/moment-to-moment-optimal-branding-in-tv-commercials-preventing-av/) [7](https://www.eurekalert.org/news-releases/983503) [8](https://www.eurekalert.org/news-releases/1055874) [9](https://scholars.cityu.edu.hk/en/publications/the-effects-of-edits-on-arousal-attention-and-memory-for-televisi/) [10](https://iis.seas.harvard.edu/papers/kim14video.pdf) [11](https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf) [12](https://pmc.ncbi.nlm.nih.gov/articles/PMC6007935) [13](https://www.nature.com/articles/s41562-023-01538-4) [14](https://arxiv.org/abs/2410.00289)
