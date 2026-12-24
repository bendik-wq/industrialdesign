# Paramount Physiotherapy ad creatives

This folder holds Meta ad creatives in Paramount's own brand (Bebas Neue and Poppins, in teal, sand and sage), built from the clinic's real photos and logo:
- five creatives: 3 statics and 2 five-card carousels, all 1080×1350
- one 34-second 9:16 stickman animation in the G&L editing style

The copy, frameworks, review-loop scores, targeting and pre-launch checks are in [COPY.md](COPY.md).

There's also a condition series: 10 statics, one each for meniscus, ACL, knee arthritis, hip, lower back, neck, shoulder, elbow, plantar heel pain and running. Its research and voice rules are in [CONDITIONS.md](CONDITIONS.md).

The Meta text fields for all 15 ads (primary text, hook variants, headline, description, CTA) are in [AD-COPY.md](AD-COPY.md), written from Alen's Copy Templates: Master Library (Hook → Problem → Mechanism → Proof → Offer → Close, with each paragraph's template named).

```
scrape.py             pulls every image off paramountphysiotherapy.com.au -> assets/scraped/
slots.json            which photo goes in which ad slot
reviews.json          Google rating shown on the ads (+ optional non-clinical review quotes)
assets/fonts/         Bebas Neue + Poppins (OFL, self-hosted so renders are deterministic)
assets/edited/        locally retouched photo copies: logos / a background arm removed (git-ignored)
src/creatives-v6.html the final 13 ad frames (v2–v5 kept for the review history)
src/creatives-cond2.html the 10-frame condition series (cond1 = first draft)
src/anim.html         the animation (deterministic: renderAt(t)); src/stick.js is the stick-figure engine
render.mjs            renders stills (PNG) and the animation (MP4 via ffmpeg)
sheet.py              contact sheet of a render folder
```

Rebuild:

```bash
python3 -I scrape.py                 # needs www.paramountphysiotherapy.com.au allowed
node render.mjs stills v6            # -> out/v6/<creative>/*.png
python3 -I sheet.py out/v6           # -> out/v6/contact-sheet.png
node render.mjs stills cond2         # -> out/cond2/<condition>/*.png
node render.mjs anim                 # -> out/animation/paramount-stickman.mp4
```

This repo is public, so `assets/scraped/`, `assets/edited/` and `out/` are git-ignored. The photos show the clinic's real clients and are only for the clinic's own ads.
