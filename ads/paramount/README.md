# Paramount Physiotherapy ad creatives

Five Meta ad creatives (3 statics, 2 five-card carousels, all 1080×1350) and a 34 s 9:16 stickman animation. They're built in the G&L editing style and use Paramount's own logo and photos. The copy, frameworks, targeting and compliance checks are in [COPY.md](COPY.md).

```
scrape.py         pulls every image off paramountphysiotherapy.com.au (WP media library + page crawl) -> assets/scraped/
slots.json        which scraped photo goes in which ad slot (+ crop position)
reviews.json      Google rating shown on the ads; paste verbatim review quotes here to add quote cards
src/stick.js      stick-figure engine (poses, IK, kid-on-shoulders) shared by the ads and the animation
src/creatives.html  the 13 ad frames
src/anim.html     the animation (deterministic: renderAt(t))
render.mjs        renders stills (PNG) and the animation (MP4 via ffmpeg)
```

Rebuild:

```bash
python3 -I scrape.py                 # needs www.paramountphysiotherapy.com.au allowed
node render.mjs stills               # -> out/<creative>/*.png
node render.mjs anim                 # -> out/animation/paramount-stickman.mp4
node render.mjs anim --preview 5 20  # preview frames at given seconds
```

`assets/scraped/` and `out/` are git-ignored because this repo is public. The photos show the clinic's real clients and are only for the clinic's own ads.
