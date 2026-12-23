# Paramount Physiotherapy: Meta ad set (5 creatives + 1 animation)

Client: Paramount Physiotherapy, 2/83 Stevedore Street, Williamstown VIC 3016 · (03) 9989 0106 · Mon–Thu 8–8, Fri 8–7, Sat 8–1 (from the site's own schema, Dec 2026).
Look: G&L house style (Inter Display, tight black headlines, grey subheads, light grey gradient, dots and lines). The accent colours come from Paramount's logo: teal `#4B8B8A`, navy `#005582` and sand `#E7D3AF`.
Photos: Paramount's own website photos (112 scraped, see `assets/scraped/manifest.json`). The logo is their SVG.

**Angle.** Back pain is never really about the back. It's about what it quietly takes from family life: the footy in the backyard, picking up the little one, the Sunday walk on the Strand, "not today, mate". Every creative moves from that loss, to a reframe (it's not age, it's no plan), to the mechanism (assess → treat → strengthen, under one roof), to a future-paced picture of getting it back.

**Voice rule (Meta + AHPRA).** The copy tells a third-person story ("same dad", "he lets it roll past"). It never says "your back pain", because Meta rejects ads that assert or imply the viewer's health condition. No outcome promises, no patient testimonials (see the compliance section).

---

## C1 · Static · "Same dad. Two Saturdays."

`out/c1-two-saturdays/c1-two-saturdays.png` (1080×1350, 4:5 feed)

- **Framework:** Sultanic Two-Types opener (binary: two Saturdays, one difference) plus a not-your-fault close in the subhead.
- **D2C precedent:** the split before/after card (Hims, Ro, Manscaped). It works because the eye compares two states without any claim being made.

**Primary text**
> There are two kinds of Saturday morning in Williamstown.
>
> One where Dad's on the sideline with an ice pack. His son kicks him the ball and he lets it roll past. "Not today, mate." Third week running.
>
> And one where the ball's at his feet and the kid's up on his shoulders.
>
> The difference usually isn't age. It's whether anyone ever built him a proper plan.
>
> That's what we do at Paramount: find what's actually driving it, settle it down hands-on, then build back strength in our gym and Clinical Pilates studio. All under one roof, 6 days a week.
>
> Book an assessment online. 2/83 Stevedore St, Williamstown.

**Headline:** Same dad. Two Saturdays. · **Description:** Physio, gym & Clinical Pilates in Williamstown · **CTA:** Book now

---

## C2 · Static · "Waiting it out vs. a real plan."

`out/c2-wait-vs-plan/c2-wait-vs-plan.png`

- **Framework:** Saturated-mechanism opener ("Rest. Painkillers. Hope." is what everyone already tries), then the Third Way. Waiting is path one, painkillers path two, a built plan the third.
- **D2C precedent:** the us-vs-them checklist (AG1, Ridge, Athletic Brewing). It's the most reliably winning static format in DTC because the result is decided in one glance.

**Primary text**
> Rest. Painkillers. Hope.
>
> It's the plan most people run for months before they finally book in. And it's a plan, technically. Just not a very good one.
>
> Here's what waiting it out doesn't do:
> ✕ find what's actually driving it
> ✕ settle it down with hands-on treatment
> ✕ build strength so it stays settled
> ✕ put a physio on your progress every visit
>
> Paramount Physiotherapy does all four, with an on-site gym and Clinical Pilates studio in Williamstown. Open 6 days.
>
> Book online in a minute.

**Headline:** Waiting it out vs. a real plan · **Description:** Assessment → treatment → strength · **CTA:** Book now

---

## C3 · Static · "It's not your age."

`out/c3-not-your-age/c3-not-your-age.png`

- **Framework:** Sultanic Not-Your-Fault frame ("It has nothing to do with ___. It has everything to do with ___."). It takes the shame out before the ask.
- **D2C precedent:** the "it's not you, it's ___" reframe hero (Ritual, Function of Beauty). The photo is real (a Paramount client training with a physio), so the reframe has proof right beside it.

**Primary text**
> It's not age. It's not "just how it is." It's not weakness.
>
> Most of the time it's a body that's never had a plan built for it, only rest, painkillers and hoping.
>
> At Paramount we start by finding what's actually driving it. Then hands-on treatment to settle it down, and a strength program in our gym and Clinical Pilates studio so it stays settled.
>
> Physios and exercise physiologists under one roof in Williamstown. Book an assessment online.

**Headline:** It's not age. It's no plan. · **Description:** Physio + gym + Clinical Pilates · **CTA:** Book now
Meta note: if review flags "your age" as implying a personal attribute, use the alt headline `It's not age.` on the image (one-word edit in `src/creatives.html`).

---

## C4 · Carousel (5 cards) · "The quiet list"

`out/c4-quiet-list/c4-quiet-list-1…5.png`

| Card | Copy beat | Framework |
|---|---|---|
| 1 | Pain doesn't take everything at once. | Curiosity hook, open loop |
| 2 | The list nobody writes down (struck through) | Desire loss / agitation |
| 3 | How the list gets longer: Week 1 → Year 2 timeline | Timeline of Failure |
| 4 | Here's the plan we build instead: assess / treat / strengthen, with real clinic photos | Mechanism reveal |
| 5 | Now picture getting the list back (ticked) + CTA | Future pace + desire stacking |

- **D2C precedent:** the problem-listicle carousel. Swipe-through creates micro-commitments, and the strikethrough-to-tick flip is the payoff.

**Primary text**
> Pain rarely takes everything at once.
>
> First it's the footy in the backyard. Then picking up the little one. Then the Sunday walk along the Strand. Nobody decides to give these up. They just stop happening.
>
> Swipe to see how the list gets longer, and the plan we build to get it back.
>
> Paramount Physiotherapy · Williamstown · open 6 days.

**Card headlines (Meta carousel fields):** 1 "Swipe →" · 2 "The list nobody writes down" · 3 "It'll go away on its own…" · 4 "Assess. Treat. Strengthen." · 5 "Book an assessment"

---

## C5 · Carousel (5 cards) · "30 days from now"

`out/c5-thirty-days/c5-thirty-days-1…5.png`

| Card | Copy beat | Framework |
|---|---|---|
| 1 | 30 days from now, you'll be 30 days older. | Sultanic After-Close (30-day frame) as the hook |
| 2 | Same 30 days. Two versions. | Binary split / no-choice close |
| 3 | What the first 30 days usually look like: Day 1 / Weeks 1–2 / Weeks 3–4 | Timeline language ("first… then… once…") |
| 4 | "I'll just wait and see." + four objections answered | Complaints/doubts as CRO messaging |
| 5 | Pick the version. + rating + CTA | Identity / threshold close |

- **D2C precedent:** the "how it works" plus FAQ carousel (Ridge, Manscaped, Hims). It answers the objections that otherwise kill the click on the landing page.

**Primary text**
> 30 days from now, you'll be 30 days older either way.
>
> Version A: still saying "next weekend". Still sitting out. Still sore after the school run.
>
> Version B: four weeks into a plan. Knows what's driving it. Stronger every week.
>
> Same 30 days. The only difference is the booking.
>
> Paramount Physiotherapy, Williamstown. No GP referral needed. Open 6 days, early and late.

**Card headlines:** 1 "Which version?" · 2 "Same 30 days" · 3 "Your first 30 days" · 4 "Fair questions" · 5 "Book online"

---

## Animation · "It benches you" (stickman, 9:16, 34 s)

`out/animation/paramount-stickman.mp4` (1080×1920, 30 fps, silent with burned-in text, made for Reels and Stories)

| Time | Beat | Framework |
|---|---|---|
| 0–3.6 s | "Back pain doesn't just hurt your back." Dad hunches, red pulse on the lower back | Pattern-interrupt hook |
| 3.6–8.2 s | "His son kicks him the ball." … "He lets it roll past." Dad on the bench | Emotional pain, shown not told |
| 8.2–12.2 s | "Pick me up!" → head shake → "Not today, mate." Kid's arms drop | Emotional gut-punch |
| 12.2–16 s | "So he waits." Week 1 → Year 2 timeline | Timeline of Failure |
| 16–20 s | ~~It's not his age.~~ ~~It's not "just how it is."~~ **Nobody's built him a plan.** | Not-Your-Fault frame |
| 20–25.4 s | Assess → Treat → Strengthen (clipboard, table, kettlebell squat) | Mechanism |
| 25.4–29.6 s | Kid hops onto his shoulders; they walk off. "Down the Strand." | Future pace |
| 29.6–34 s | Logo, "Book an assessment.", address, rating, Book online | CTA end card |

The editing follows the G&L style: no music, word-by-word kinetic headlines, flat ink figures, one accent colour, and a progress bar on top.
**Primary text:** use C1's. **Headline:** It benches you.

---

## Targeting (starting point)

- **Location:** Williamstown + 8 km (Williamstown North, Newport, Spotswood, Altona, Seaholme, Yarraville). Set "people living in this location".
- **Age:** 30–60, all genders. Run the dad story to everyone; mums respond to it as well.
- **Detailed targeting:** go broad (Advantage+ audience) and let the creative do the targeting. Meta has removed most health-condition interests anyway.
- **Placements:** C1–C3 4:5 Feed; C4–C5 carousels in 4:5 Feed; animation in Reels and Stories.
- **Test plan:** one ABO campaign with 5 ad sets × 1 creative at equal budget for 5–7 days. Kill anything under ~0.8% CTR (link). Move the top 2 into a CBO with the animation.

## Reviews

- On the ads now: **★★★★★ 5.0 · 79 Google reviews**, from the 7 Dec 2026 Google Maps pull in Drive ("Top 5 physio videos – SEO + AI search package"). Re-check the live number before launch. It's kept in `reviews.json`.
- **Review quote cards** are built (C5 card 5 renders up to 2) but empty. The clinic's site has no reviews on it, and no Google account or Places API key is connected here, so no review text was pulled, and none was invented. To add them, paste verbatim Google reviews into `reviews.json` → `quotes` (`{"text": "...", "author": "First name L.", "stars": 5}`) and run `node render.mjs stills`.
- **AHPRA (National Law s133):** physio advertising can't use testimonials about clinical outcomes ("fixed my back"). Only quote reviews about the non-clinical experience (staff, booking, the gym, the vibe). AHPRA's guidance is cautious about star ratings as well, so have the clinic sign off on showing the rating. To drop it, set `"rating": null`.

## Checks before launch

1. **Photo consent:** the site photos show real clients. Confirm their releases cover paid ads, not just the website.
2. **Claims are all from the site:** address, phone, hours, "open 6 days", gym and Clinical Pilates. "No GP referral needed" is true for private physio, but Medicare CDM and some health funds still need a referral. Keep the line or soften it to "No referral needed to book".
3. **No outcome promises:** the copy uses "usually" and "timeframes vary", and the future pacing is done with an illustrated character.
4. **Landing page:** point every ad at the booking page, not the homepage.
