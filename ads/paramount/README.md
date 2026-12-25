# Paramount Physiotherapy ad creatives

This folder holds Meta ad creatives in Paramount's own brand (Bebas Neue and Poppins, in teal, sand and sage), built from the clinic's real photos and logo:
- five creatives: 3 statics and 2 five-card carousels, all 1080×1350
- one 34-second 9:16 stickman animation in the G&L editing style

The copy, frameworks, review-loop scores, targeting and pre-launch checks are in [COPY.md](COPY.md).

There's also a condition series: 10 statics, one each for meniscus, ACL, knee arthritis, hip, lower back, neck, shoulder, elbow, plantar heel pain and running. Its research and voice rules are in [CONDITIONS.md](CONDITIONS.md).

The Meta text fields for all 15 ads (primary text, hook variants, headline, description, CTA) are in [AD-COPY.md](AD-COPY.md), written from Alen's Copy Templates: Master Library (Hook → Problem → Mechanism → Proof → Offer → Close, with each paragraph's template named). That copy is on the images in `v7` (core set) and `cond3` (conditions). `tpl1` adds 8 creatives built on the PDF's templates, and `sul1` adds 10 built on the Sultanic copy skill's frameworks (Two-Types, Not-Your-Fault, the After Close and so on), as extra images for existing ads. AD-COPY.md maps every ad to its images.

```
scrape.py             pulls every image off paramountphysiotherapy.com.au -> assets/scraped/
slots.json            which photo goes in which ad slot
reviews.json          Google rating for the ads: currently null (pulled pending clinic sign-off; old values kept under "pulled")
assets/fonts/         Bebas Neue + Poppins (OFL, self-hosted so renders are deterministic)
assets/edited/        locally retouched photo copies: logos / a background arm removed (git-ignored)
src/creatives-v7.html the 13 core frames with the templates-library copy (v2–v6 kept for the review history)
src/creatives-cond3.html the 10-frame condition series with the new copy (cond1–2 = earlier rounds)
src/creatives-tpl1.html 8 creatives, one per PDF copy template (creative B for an existing ad)
src/creatives-sul1.html 10 creatives, one per Sultanic skill framework (creative C)
src/anim.html         the animation (deterministic: renderAt(t)); src/stick.js is the stick-figure engine
render.mjs            renders stills (PNG) and the animation (MP4 via ffmpeg)
sheet.py              contact sheet of a render folder
```

Rebuild:

```bash
python3 -I scrape.py                 # needs www.paramountphysiotherapy.com.au allowed
node render.mjs stills v7            # -> out/v7/<creative>/*.png
python3 -I sheet.py out/v7           # -> out/v7/contact-sheet.png
node render.mjs stills cond3         # -> out/cond3/<condition>/*.png
node render.mjs stills tpl1          # -> out/tpl1/<creative>/*.png
node render.mjs stills sul1          # -> out/sul1/<creative>/*.png
node render.mjs anim                 # -> out/animation/paramount-stickman.mp4
```

This repo is public, so `assets/scraped/`, `assets/edited/` and `out/` are git-ignored. The photos show the clinic's real clients and are only for the clinic's own ads.
