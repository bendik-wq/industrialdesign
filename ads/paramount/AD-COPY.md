# Paramount Physiotherapy: Meta ad copy (all 15 ads)

This file is the single source for every Meta text field: the 5 core creatives, the animation and the 10 condition ads. It's written from **Alen's Copy Templates: Master Library** (the copy templates PDF). The on-image text now carries the same copy (sets `v7` and `cond3`), `tpl1` adds 8 creatives built on the PDF's templates, and `sul1` adds 10 built on the Sultanic skill's frameworks. The table below maps each ad to its images. The earlier review history is in [COPY.md](COPY.md) for the core set and [CONDITIONS.md](CONDITIONS.md) for the condition series.

## How to use it

- **Template stack:** the library says to stack templates in order: Hook → Problem → Mechanism → Proof → Offer → Close. The **Stack** line above each primary text names the template behind each paragraph by its library number (¶1 is the first paragraph). The PDF itself isn't in this repo; the numbers are enough to find each template in it.
- **Primary text:** paste the quoted block as is. Nothing in it needs deleting.
- **Hook variants:** Meta shows roughly the first 125 characters before "…See more", so the opening does most of the work. To A/B test, swap a hook variant in for the paragraphs named next to it ("replaces ¶1" or "replaces ¶1–2") and keep the rest as written. Each variant is checked to read cleanly into what follows.
- **Headline, description and CTA:** from the table under each ad.

## Images for each ad

Each ad runs its creative A. The other columns are extra images for the same ad: add them so Meta can test images against one primary text. Renders go to `out/<set>/<id>/` (git-ignored).
- **Creative B** (set `tpl1`) is built on a template from the copy templates PDF.
- **Creative C** (set `sul1`) is built on a framework from the Sultanic copy skill (the FF Swipe File), and its on-image lines follow that framework's structure.

| Ad | Creative A | Creative B (PDF template) | Creative C (skill framework) |
|---|---|---|---|
| Static 1 | `v7-1-stopped-asking` | `tpl1-1-countdown` (10.48 Eulogy, as a chat thread; pair it with hook B as the opening, because the image repeats ¶1) | `sul1-2-not-your-fault` (Not-Your-Fault frame), `sul1-6-how-come-dad` (How Come opener; pair with the default countdown text, so the image asks and the text answers), `sul1-3-thirty-days` (the After Close; for retargeting, its kicker can read "Still thinking about it?") |
| Static 2 | `v7-2-not-a-plan` | none | `sul1-1-two-types` (Two-Types opener, as "Two dads. Same bad back."), `sul1-4-from-to` (From-To opener), `sul1-7-what-it-cost` ("What did it cost" frame) |
| Static 3 | `v7-3-sixty-minutes` | `tpl1-6-why-sixty` (12.09 Why One-on-One) | `sul1-5-not-for-everyone` (X opener, used as a qualifier) |
| Carousel 4 | `v7-4-quiet-list-1` … `-5` | none | none |
| Carousel 5 | `v7-5-next-weekend-1` … `-5` | none | `sul1-3-thirty-days` also fits here |
| Animation | `out/animation/paramount-stickman.mp4` | none | none |
| 01 Meniscus | `c3-01-meniscus` | none | `sul1-10-not-how-it-works` ("That's Not How It Works" belief shift) |
| 02 ACL | `c3-02-acl` | none | none |
| 03 Knee (GLA:D) | `c3-03-knee` | `tpl1-3-three-things` (16.03 Fear Ad, fear line dropped) | none |
| 04 Hip | `c3-04-hip` | `tpl1-2-how-come` (16.01 How Come trio) | none |
| 05 Lower back | `c3-05-lower-back` | `tpl1-7-disc-bulge` (02.23, flipped) | none |
| 06 Neck | `c3-06-neck` | none | none |
| 07 Shoulder | `c3-07-shoulder` | none | `sul1-8-why-not-her` (Inviting close) |
| 08 Elbow | `c3-08-elbow` | `tpl1-4-if-work-can-wait` (06.16 "It All Works… IF") | `sul1-9-tradie` (Identity close) |
| 09 Plantar | `c3-09-plantar` | `tpl1-8-heel-pattern` (16.04 Diagnostic Ad, as an illustration) | none |
| 10 Running | `c3-10-running` | `tpl1-5-two-runners` (10.15 two-character contrast) | none |

The holds on 02, 03 and 10 cover their extra images too.

**Skill frameworks not used, and why:**
- The Shame opener and the Eulogy's "maybe a life you know" line read as shame and scare (AHPRA).
- The Secret Keeper and 16.02's "what other experts won't tell you" knock other providers.
- The 7-Minute Promise and Emotional Spending close promise outcomes.
- The Jesus close is for faith audiences only.

## Where the templates had to bend

The library is written for "you" and for offers with testimonials and scarcity. A health ad can't use either, so each section is adapted:

| Library section | What the templates do | How it's adapted for Meta and AHPRA |
|---|---|---|
| 10 Hooks, 16 Ad Formulas | Mostly second person, often a question about the reader's own problem | Every hook is a scene about someone else. 16.01's lead questions are asked about her hip or his back, never the viewer's. 16.04's diagnostic shape describes her pattern and ends "often points to", never "you have". 16.05 isn't used: it asks about the reader's symptoms. |
| 02 Problems | Agitation addressed to the reader | Third person. The cost shows up in the family (the footy, the floor, the school run), not as a threat. 16.03 Fear Ad is used once (knee) with its fear line dropped, because AHPRA's guidelines warn against scare tactics. |
| 05 Mechanism | A hidden cause, sometimes stated as an absolute | Hedged ("often", "usually"), and the cause is clinical (gluteal tendon, load, a neck-driven headache), backed by a care standard or trial. |
| 06 Contrast, 10.15 two characters | Old way vs new way, sometimes knocking other providers | Contrasts what people try at home (rest, painkillers, a strap, waiting) and says what each doesn't do. Never another clinic or treatment. The two runners are unnamed and neither is presented as a patient. |
| 07 Objections | "I already know what you're thinking" | The objections are quoted as things people think, then answered with checkable facts: no referral, fund rebates, what's included. |
| 08 Proof | Case studies and testimonials ([NAME] is "a real customer") | AHPRA bans testimonials, so proof is a clinical care standard, a published trial or a checkable clinic fact. No patient results. No star ratings until the clinic clears the badge. |
| 11 Future pacing | "Once you…, you'll be able to…" | Paces the plan, not the outcome: first, next, then. "Help" sits on every treatment step, and timeframes are marked typical. |
| 12 Offer | Value stacks, ROI, discounts | Real prices and inclusions only. No discounts and no "worth $X". |
| 14 Closes | Urgency, scarcity, "you'll be 30 days older" | No false scarcity. 14.04 After Close is used in 3 ads only and ends on "a month into a plan", never pain-free. 14.06 No Choice Close ends on the plan, not a threat. |
| "You" | Everywhere | Not used in any primary text. |

Also kept from the library: short lines, payoffs in threes and contrast. Ellipses are capped at 1–2 per ad, because one person in Williamstown will see several of these.

**Not used, and why:** 16.02 Ad Opener, 10.29, 10.42 and 02.19 (they knock other experts or providers); 14.05, 14.09 and 14.16 (discounts and limited slots); 08's case-study templates (testimonials); 16.05 (a question about the reader's health).

**Close rotation**, so a viewer who sees several ads doesn't get the same ending twice in a row:

| Close | Ads |
|---|---|
| 14.04 The After Close | Static 1, 05, 09 (and the decision line only in Carousel 5) |
| 14.06 No Choice Close | Static 2, 10 |
| 14.20 Already Made the Decision (identity) | 03, 08 |
| 14.26 Qualifying Close | Static 3 |
| 14.03 Inviting Close | 01 |
| 14.07 Timeline Close | 02 |
| 14.11 'Paid the Price' Close | 04 |
| 14.14 Copy to Sprinkle In a Close | 06 |
| 06.19 "What are the options?" | 07 |

---

# Core set

## Static 1 · "He stopped asking Dad to play."

**Stack:** ¶1–2 Hook: 10.48 Eulogy Opening · ¶3 Mechanism: 05.26 Mechanistic Setup · ¶4 Mechanism: 06.03 Try It On Your Own (the GPS line) · ¶5 Offer: 12.08 Tailored Plan Offer · ¶6 Close: 14.04 The After Close

**Primary text**
> Four Saturdays ago: "Dad, kick the footy?" "Not today, mate."
> Three Saturdays ago: "Next weekend."
> Two Saturdays ago: "When my back's better."
> Last Saturday, he didn't ask.
>
> So today we say goodbye to footy in the backyard. It's a goodbye plenty of families live through quietly, one "not today" at a time.
>
> It isn't because Dad's soft. It isn't just because he's getting older. Most of the time, it's because nobody has worked out what's actually driving his back pain.
>
> Rest and painkillers can get someone through a bad week. But working on it without knowing what's driving it is like following a GPS with no starting point.
>
> That's why Paramount's Comprehensive Initial Assessment runs 60 minutes, not 30.
> First, we work out what's driving it, and which movements keep setting it off.
> Then hands-on treatment to help settle it.
> Then a step-by-step plan built around what Dad wants back. In this case, the backyard.
>
> 30 days from now, Dad's 30 days older either way. Still saying "next weekend"… or a month into a plan and knowing exactly what he's working on.
>
> 60-minute Comprehensive Initial Assessment · $220
> No GP referral needed · All private health funds
> 2/83 Stevedore St, Williamstown · Book online in under 30 seconds

**Hook variants**
- A (replaces ¶1–2), 10.48 compressed: `Four Saturdays of "not today, mate". Then he stopped asking.`
- B (replaces ¶1–2), 16.01 How Come Ad: `How come a nine-year-old stops asking Dad to kick the footy? Not because he's outgrown it.`

| Headline | Description | CTA |
|---|---|---|
| 60 minutes. One clear plan. | Physio in Williamstown · No GP referral | Book now |

## Static 2 · "Rest, painkillers and 'next weekend, mate' aren't a plan."

**Stack:** ¶1 Hook: 10.25 Still Doing Opener, in third person · ¶2 Problem: 02.14 "It Used To Be" · ¶3–4 Mechanism: 06.12 Looks Great on the Surface · ¶5 Offer: 12.13 "Here's What We Do" · ¶6 Close: 14.06 No Choice Close

**Primary text**
> He's still resting it. Still taking something before bed. Still saying "next weekend, mate."
> Same back, three months on.
>
> It used to be that Dad's sore back meant one quiet weekend. Rest it, and by Monday it was gone.
> But now it's the third time this year. And "it's just my back" has become part of the family routine.
>
> Rest, painkillers and waiting are what most people try first. On the surface, they look great. They're cheap. They're easy. For a bad week, fair enough.
>
> But:
> ✕ they don't find what's driving it
> ✕ they don't include hands-on treatment
> ✕ they don't build the strength to help stop it coming back
>
> Here's what Paramount does instead, under one roof in Williamstown:
> ✓ a 60-minute assessment of what's driving it
> ✓ hands-on treatment to help settle it
> ✓ a step-by-step strength plan in our gym and Clinical Pilates studio
>
> He can keep resting it. Keep taking something. Keep saying "next weekend, mate."
> Or he can book 60 minutes and find out what's driving it.
>
> No GP referral needed · All private health funds · Open 6 days

**Hook variants**
- A (replaces ¶1), 16.01 How Come Ad: `How come his back "goes" every few months? Rest, painkillers and waiting were never built to find out.`
- B (replaces ¶1): `Most back plans have three steps: rest it, take something, wait.`

| Headline | Description | CTA |
|---|---|---|
| Waiting it out vs. a plan | Physio, gym & Clinical Pilates · Williamstown | Book now |

## Static 3 · "60 minutes. One clear plan." (offer-first, retargeting)

**Stack:** ¶1 Hook: 10.03 "What If I Told You… WITHOUT…" (the "without" stack) · ¶2 Offer: 12.08 Tailored Plan Offer · ¶3 Mechanism: 12.09 Why One-on-One · ¶4 Objections: 07.04 "I Already Know What You're Thinking" · ¶5 Close: 14.26 Qualifying Close

**Primary text**
> 60 minutes. One clear plan.
> Without a day off work: open 6 days, till 7pm Mon–Thu.
> Without leaving the first appointment still guessing.
>
> In those 60 minutes, Paramount's team will work out what's driving it, find the weak links (the movements and muscles that keep setting it off), and hand over a step-by-step plan for getting back to what matters. Whether that's sport, the school run or a full night's sleep.
>
> It's 60 minutes because a handout can't watch how someone moves, and an exercise video can't feel which muscle is guarding. A plan that fits needs one-on-one time to meet someone where they're at. So it runs twice the length of Paramount's standard 30-minute first visit.
>
> Three thoughts usually come up before booking.
> "I need a GP referral first." Not for private physio.
> "It'll cost too much." All private health funds are accepted, usually 30–50% back depending on cover. WorkCover, TAC, DVA and NDIS too.
> "They'll just hand me a sheet of exercises." The 60 minutes includes hands-on treatment, exercises for home and a plan built around the person.
>
> This hour isn't for everyone. It's for people who'd rather know than keep guessing.
>
> $220 · Book online in under 30 seconds
> 2/83 Stevedore St, Williamstown · Open till 7pm Mon–Thu

**Hook variants**
- A (replaces ¶1): `A 60-minute first appointment. Here's what fits in it.`
- B (replaces ¶1), 10.03 without stack: `No GP referral. All private health funds. One clear plan in 60 minutes.`

| Headline | Description | CTA |
|---|---|---|
| 60-minute assessment · $220 | No GP referral · Health fund rebates | Book now |

## Carousel 4 · "The quiet list" (5 cards)

**Stack:** ¶1 Hook: 10.21 Something Strange Is Happening (its "It used to be… Now…" ladder) · ¶2 Problem: 02.22 "There's a point in every [AVATAR]'s life where something changes" · ¶3 Mechanism: 05.21 Root Cause Chain · ¶4 Close: 16.03's last line (the hand-off to the next page), turned into the swipe

**Primary text**
> It used to be he could kick the footy till dark.
> It used to be he'd scoop the little one up without thinking.
> It used to be the Sunday walk went the length of the Strand.
> It used to be he slept through the night.
> Now each one has quietly dropped off the list.
>
> There's a point where something changes. For some, back pain starts with an old footy injury. For others, long days at a desk. But it shows up the same way: in the list of things that stop happening, one quiet week at a time.
>
> The answer isn't to cross more things off the list. It's to work out what's driving it, and build back from there.
>
> The next cards show how Paramount builds the plan, under one roof in Williamstown. Then bring the list to the first appointment. →

**Hook variants**
- A (replaces ¶1): `First the footy. Then the piggybacks. Then the Sunday walk. Back pain doesn't take it all at once.`
- B (replaces ¶1): `Back pain doesn't take everything at once. It takes one thing at a time.`

| Headline | Description | CTA |
|---|---|---|
| Find it. Settle it. Build it back. | Physio + gym + Clinical Pilates · Williamstown | Book now |

## Carousel 5 · "Next weekend, mate." (5 cards)

**Stack:** ¶1 Hook: the line on the first card · ¶2–4 Contrast: 06.06 Two Paths, with ¶4 paced by 14.07 Timeline Close (first, next, then) · ¶5 Close: 14.04's decision line only · ¶6 swipe to the FAQ card

**Primary text**
> "Next weekend, mate."
> Four weekends running.
>
> From here, the next 30 days usually go one of two ways.
>
> The first way: still "next weekend". Still sitting out. Still guessing what's wrong.
>
> The other way starts with one booking. First, 60 minutes to find what's driving it. Next, hands-on treatment to help settle it. Then strength work in the gym, with the backyard as the goal.
>
> The difference between the two isn't toughness. It's one decision.
>
> Swipe for how a plan usually runs, and the questions people ask before they book. →
>
> No GP referral needed · All private health funds · Open 6 days

**Hook variant**
- A (replaces ¶1–2): `Two versions of the next 30 days. Only one starts with a booking.`

| Headline | Description | CTA |
|---|---|---|
| Book the 60 minutes | Comprehensive Initial Assessment · $220 | Book now |

## Animation · "Back pain never stays in the back" (9:16, Reels and Stories)

**Stack:** ¶1 Hook: 10.33 Something Interesting Happens ("Something happens when…") · ¶2 Mechanism: 05.26 Mechanistic Setup · ¶3 Future pacing: 11.01 Timeline Language, cut to three beats, then the CTA. Kept short because Reels and Stories show only about two lines.

**Primary text**
> Something happens when back pain moves in…
> It never stays in the back. It ends up in the backyard, the car and the school run.
>
> It's rarely just age. Most of the time, nobody's built a plan.
>
> Find it. Settle it. Build it back.
> 60-minute assessment at Paramount Physiotherapy, Williamstown. No GP referral needed.

| Headline | Description | CTA |
|---|---|---|
| It benches Dad. | 60-min assessment · No GP referral | Book now |

---

# Condition series

Each ad names the condition as a service ("Physio for…") and keeps the scene third person. Pre-launch gates for ACL, knee and running are in [CONDITIONS.md](CONDITIONS.md).

## 01 · Meniscus

**Stack:** ¶1 Hook: 10.20 Timeline Opener (by season) · ¶2 Problem: 10.19 "Here's something that no one will ever tell you…", softened to what people don't realise · ¶3 Proof: clinical guidelines · ¶4 Mechanism and offer: 11.01 Timeline Language · ¶5 Close: 14.03 Inviting Close, turned into a statement so it doesn't invite the viewer's own knee

**Primary text**
> Last summer, she was on the floor building train tracks.
> By autumn, kneeling had started to hurt.
> By winter, getting up off the bathroom floor after bath time was a two-hand job.
> These days, she watches from the couch.
>
> Here's what plenty of people don't realise about a meniscus tear: it doesn't automatically mean surgery first.
>
> For many tears, especially the wear-and-tear kind, clinical guidelines start with exercise therapy. Some tears do need a surgeon's opinion, and that's exactly why the first step is a proper assessment, not a guess.
>
> At Paramount, it starts with squat, kneel and twist testing, plus quad and hip strength, measured.
> Once that's mapped, hands-on treatment to help settle it.
> Then a staged plan built around the floor, the garden and the court.
>
> Before deciding what a knee needs, it's worth 60 minutes of testing.
>
> Physio for meniscus tears in Williamstown. 60-minute assessment. No GP referral needed. All private health funds.

**Hook variants**
- A (replaces ¶1): `Getting up off the bathroom floor after bath time became a two-hand job.`
- B (replaces ¶1): `Last summer she was on the floor building train tracks. Now she watches from the couch.`

| Headline | Description | CTA |
|---|---|---|
| Physio for meniscus tears | 60-min assessment · Williamstown | Book now |

## 02 · ACL (hold until the clinic confirms reconstruction rehab and force-plate testing)

**Stack:** ¶1 Hook: the scene · ¶2 Contrast: 06.06 Two Paths · ¶3 Proof: the research · ¶4 Close: 14.07 Timeline Close (first, next, then, finally) · ¶5 07.02's "even if" line

**Primary text**
> His surgeon said nine months. His team's already counting.
>
> After an ACL reconstruction, the road back usually goes one of two ways.
> The first goes by the calendar alone.
> The other goes by the calendar and by testing.
>
> The research backs the second. After ACL reconstruction, two things are linked with a lower re-injury risk: waiting until around nine months before pivoting sport, and getting quad strength close to the other leg first.
>
> So at Paramount, the road back is measured, not guessed.
> First, settle the swelling and get the knee straight (weeks 0–6).
> Next, rebuild quad and hip strength (months 2–4).
> Then running, landing and changing direction (months 4–8).
> Finally, once he reaches month 9, hop and strength testing on our force plates, before the footy or netball.
>
> Strength work can start before surgery too, even during a long public wait.
>
> Typical stages. Every plan is built around the person. No GP referral needed. All private health funds.

**Hook variants**
- A (replaces ¶1): `The calendar isn't a return-to-sport test.`
- B (replaces ¶1): `Nine months is a date. It isn't a test.`

| Headline | Description | CTA |
|---|---|---|
| Physio for ACL rehab | Force-plate return-to-sport testing · Williamstown | Book now |

## 03 · Knee arthritis (GLA:D) (hold until GLA:D registration, the booking link and fund cover are confirmed)

**Stack:** ¶1 Hook: the belief on the creative ("Bone on bone") · ¶2 Problem: 10.21's ladder, as what people stop doing · ¶3 Problem and mechanism: 16.03 Fear Ad ("the top things [AVATARS] don't know about…"), without the fear line · ¶4 Offer: 12.04 Introducing Product (the program stack) · ¶5 Close: 14.20 Already Made the Decision, in third person · ¶6 alternative offer

**Primary text**
> "Bone on bone."
> Three words that make plenty of people stop moving the knee that needs it most.
>
> They stop the walk to the shops.
> They stop taking the stairs two at a time.
> They stop getting down to the grandkids, because getting back up is the hard part.
>
> Three things plenty of people with knee arthritis don't know:
> 1. An X-ray doesn't always match how a knee feels, or what it can do.
> 2. Australia's Knee Osteoarthritis Clinical Care Standard puts education and exercise first.
> 3. There's a program built on exactly that, in Williamstown.
>
> It's called GLA:D®, and this is how it runs at Paramount:
> First, a 60-minute GLA:D initial assessment ($125): sit-to-stand, walking and strength.
> Then 2 education sessions on what's actually going on in the joint.
> Then 6 weeks of classes, twice a week, in groups of 5.
> And a check-in 3 months later.
>
> If he's the bloke who takes the stairs one at a time… if she's the grandparent who stopped getting down on the rug, this was built for them.
>
> Prefer 1-on-1? Book the 60-minute Comprehensive Initial Assessment instead. No GP referral needed.

**Hook variants**
- A (replaces ¶1): `"Bone on bone" makes plenty of people stop moving the knee that needs it most.`
- B (replaces ¶1–2): `"Bone on bone," the X-ray said. So he stopped walking to the shops.`

| Headline | Description | CTA |
|---|---|---|
| "Bone on bone" isn't the whole story | GLA:D initial assessment · 60 min · $125 | Book now |

## 04 · Hip

**Stack:** ¶1 Hook: time stamp · ¶2 Hook and problem: 16.01 How Come Ad (its three lead questions, asked about her hip) · ¶3 Mechanism: 05.24 Hidden Cause Reveal · ¶4 Proof: the LEAP trial, then the offer · ¶5 Close: 14.11 'Paid the Price' Close

**Primary text**
> 3:12am. Awake again.
>
> How come a hip that's fine all day won't let her lie on it at night?
> How come the pillow between her knees stopped helping?
> How come the other side's started aching too?
>
> When it's on the outside of the hip, and worse lying on it, on the stairs or getting out of the car, it's often not just "bursitis". It's often the gluteal tendons. And tendons usually respond to the right kind of load, not just rest.
>
> The LEAP trial (Mellor et al., BMJ 2018), run in Brisbane and Melbourne, tested education and targeted exercise for this kind of hip pain. That's the approach Paramount builds on:
> → hip and tendon load testing
> → a glute and hip strength check
> → what to change at night first: how she sleeps, sits and stands
> → a step-by-step strength plan
>
> She's already paid the price: a pillow, a mattress topper and a whole winter of 3am. What the hip hasn't had yet is a proper assessment, and a plan.
>
> Physio for hip pain in Williamstown. 60-minute assessment. No GP referral needed. All private health funds.

**Hook variants**
- A (replaces ¶1–2): `How come a hip that's fine all day won't let her lie on it at night?`
- B (replaces ¶1): `3:12am. Awake again. Same hip, same side.`

| Headline | Description | CTA |
|---|---|---|
| Physio for outer hip pain | Education + exercise · Williamstown | Book now |

## 05 · Lower back and sciatica

**Stack:** ¶1 Hook: 10.20 Timeline Opener (by the day) · ¶2 Problem: 02.23 Depersonalized Bad News, flipped (the age fact carries good news) · ¶3 Proof: the clinical care standard · ¶4 Mechanism: 04.02 "Has everything to do with…", hedged · ¶5 Offer: 11.01 Timeline Language · ¶6 Close: 14.04 The After Close

**Primary text**
> Day 1, she couldn't sit through dinner.
> Day 4, she stopped driving.
> Day 9, she was sleeping in the recliner.
> For two weeks, she ate dinner standing at the kitchen bench.
>
> Then the scan came back: "disc bulge."
> It sounds terrible. But by 40, disc bulges show up on the scans of plenty of people with no pain at all. So a bulge on its own rarely tells the whole story.
>
> Most back pain isn't caused by serious damage. Australia's Low Back Pain Clinical Care Standard says most people don't need a scan, and to stay active rather than rest in bed.
>
> So it's rarely about the back being fragile. It's usually about knowing what to load, and how much.
>
> At Paramount:
> First, a 60-minute assessment of what's driving it, not just where it hurts.
> Then hands-on treatment to help settle it.
> Then a plan built in our Clinical Pilates studio and gym.
>
> 30 days from now, she'll be 30 days older either way. She can still be eating at the bench… or be a month into a plan that tells her what to load next.
>
> Physio for low back pain and sciatica in Williamstown. No GP referral needed.

**Hook variants**
- A (replaces ¶1): `For two weeks she ate dinner standing at the kitchen bench.`
- B (replaces ¶1): `Day 1, she couldn't sit through dinner. Day 14, she was eating it standing at the kitchen bench.`

| Headline | Description | CTA |
|---|---|---|
| Physio for low back pain & sciatica | Clinical Pilates + gym · Williamstown | Book now |

## 06 · Neck and headaches

**Stack:** ¶1 Hook: 10.11 "From-To" Opener · ¶2 Problem: 02.17 Everything Changed (its "some days feel manageable, while others…" line) · ¶3 Mechanism: 05.24 Hidden Cause Reveal, with the research as proof · ¶4 Offer: 05.31 "We look at everything…" · ¶5 Close: 14.14 Copy to Sprinkle In a Close ("It's about what we make time for")

**Primary text**
> For her, it went from a stiff neck after long days at the desk…
> to reversing out of the driveway on mirrors alone…
> to a shoulder check that's become a whole-body turn.
>
> Some days the neck's manageable. On others, around 3pm, the headache starts. Right at the base of the skull.
>
> It's often not just posture. Some headaches start in the neck (they're called cervicogenic headaches), which is why the assessment checks the neck and the headaches together. Exercise combined with hands-on treatment is what the research supports.
>
> The first thing Paramount does is look at everything:
> → how the neck moves, and how strong it is
> → what's driving the headaches
> → the desk, the car and the pillow
> Then hands-on treatment to help settle it, and a plan to keep it moving.
>
> It's not about having the time. It's about what gets made time for. She can give it another month of 3pm headaches. Or 60 minutes to find out whether her neck is behind them.
>
> Physio for neck pain and headaches in Williamstown. No GP referral needed.

**Hook variants**
- A (replaces ¶1): `She shoulder-checks with her whole body now.`
- B (replaces ¶1–2): `Her 3pm headache starts at the base of the skull. Every time.`

| Headline | Description | CTA |
|---|---|---|
| Physio for neck pain & headaches | Desk, driving, sleep · Williamstown | Book now |

## 07 · Shoulder

**Stack:** ¶1 Hook: 10.33 Something Interesting Happens ("Something happens when…") · ¶2 Problem: 16.01 How Come Ad, then 02.13 "But unfortunately… that's not the case" · ¶3 Mechanism: 05.21 Root Cause Chain ("the solution isn't to stop…") · ¶4 Offer: 11.01 Timeline Language · ¶5 Close: 06.19 "So as a [AVATAR], what are your options?", in third person

**Primary text**
> Something happens when a shoulder starts to go.
> Hanging the washing becomes a one-armed job.
> Doing up her bra takes two minutes.
> Turning over at 2am is what wakes her.
>
> How come it keeps coming back when she's done everything right? She rested it. It settled. It should have stayed that way. Unfortunately, that's not how it went: life asked for the arm again, and it was back.
>
> It's a common cycle. And the answer usually isn't to stop using the arm. It's to work out what's driving it, then build the strength to handle what life asks of it.
>
> At Paramount:
> First, shoulder range and strength testing.
> Then hands-on treatment to help settle it.
> Then a strength plan in our on-site gym, to help stop the cycle starting again.
>
> So what are her options? Rest it again and wait. Another heat pack, another month. Or 60 minutes of testing, and a strength plan.
>
> Physio for shoulder pain in Williamstown, including rotator cuff, frozen shoulder and impingement. No GP referral needed. All private health funds.

**Hook variants**
- A (replaces ¶1–2): `She rested it. It settled. Then life asked for the arm again.`
- B (replaces ¶1): `Hanging the washing became a one-armed job.`

| Headline | Description | CTA |
|---|---|---|
| Physio for shoulder pain | Rotator cuff · frozen shoulder · Williamstown | Book now |

## 08 · Elbow

**Stack:** ¶1 Hook: the list on the creative · ¶2 Problem: where it lives · ¶3 Mechanism: 06.16 "It All Works… IF" · ¶4 Mechanism: what tendons need · ¶5 Offer · ¶6 Close: 14.20 Already Made the Decision (identity), in third person

**Primary text**
> The kettle. The coffee cup. The handshake at the meeting. The hammer drill on site.
>
> Tennis and golfer's elbow live in the grip, so they turn up in every part of the day.
>
> Rest it, strap it, wait it out. A strap can help on the worst days. Rest works too… if work can wait. But neither one builds the tendon's capacity to handle load.
>
> That's what tendons usually need: the right load, not just a break from it.
>
> Paramount's 60-minute assessment:
> → grip and tendon load testing
> → hands-on treatment to help settle it
> → a loading plan built around the job, or the golf swing (we run golf screening too)
>
> If he's the tradie who can't take a week off the tools, or the golfer who winces on the first tee, this is where the plan starts.
>
> Physio for tennis and golfer's elbow in Williamstown. No GP referral needed.

**Hook variants**
- A (replaces ¶1–2): `Tennis elbow lives in the grip. That's why it shows up in the kettle, the coffee cup and the handshake.`
- B (replaces ¶1): `The hammer drill on site. The handshake at the meeting. Same elbow.`

| Headline | Description | CTA |
|---|---|---|
| Physio for tennis & golfer's elbow | Tradies, desk workers, golfers · Williamstown | Book now |

## 09 · Plantar heel pain

**Stack:** ¶1 Hook: 10.20 Timeline Opener (by the hour) · ¶2 Problem: 16.04 Diagnostic Ad, in third person and hedged ("that pattern often points to…"), with its bad-news line turned straight into good news · ¶3 Proof: best-practice guidance · ¶4 Offer · ¶5 Close: 14.04 The After Close

**Primary text**
> 5:40am. Slippers on before her feet touch the floor.
> Steps 1 to 10: the worst of the day.
> 12:30pm. She finally sits down for lunch on a 12-hour shift.
> 12:50pm. The first step back up, and it starts again.
>
> Worst first thing, and worse again after sitting: that pattern often points to plantar heel pain. The good news is it's common, and the guidance on where to start is clear. And it's about a lot more than finding the perfect insole.
>
> Best-practice guidance starts with education, calf stretching and taping, with footwear advice and strength work built in.
>
> At Paramount:
> → foot, calf and load assessment
> → taping and footwear advice
> → slow, heavy calf strength work
>
> 30 days from now, the slippers can still be by the bed… or she's a month into a plan built around those first 10 steps.
>
> Physio for plantar heel pain in Williamstown. No GP referral needed. All private health funds.

**Hook variants**
- A (replaces ¶1): `She keeps slippers by the bed so her bare feet never hit the floor first.`
- B (replaces ¶1): `Her first 10 steps of the morning are the worst of the day. So the slippers live by the bed.`

| Headline | Description | CTA |
|---|---|---|
| Physio for plantar heel pain | First-step pain · Williamstown | Book now |

## 10 · Running (hold until the clinic confirms force-plate testing in the running assessment)

**Stack:** ¶1–3 Hook: 10.15 Two-Character Contrast Opener · ¶4 Mechanism: 05.08 "Is it ___? Nope.", without its "one thing only" (load is one common cause, not the only one) · ¶5 Proof · ¶6 Offer · ¶7 Close: 14.06 No Choice Close, ending on the plan

**Primary text**
> Two runners. Same Bay Trail.
>
> The first rests a week every time his knee flares. Buys new shoes. Foam rolls every night. And every comeback ends the same way: the same niggle, at the same 3K.
>
> Then there's the second runner. She doesn't own better shoes. Doesn't foam roll more. Doesn't rest more. Yet she keeps finishing the trail.
>
> How? It isn't the shoes, and it isn't the foam roller. What she does differently is load. Her weeks build gradually, and she's built the strength to handle them.
>
> Load that jumps too fast is one of the most common reasons runners break down. More rest doesn't change that. A plan built around the load is the place to start.
>
> At Paramount:
> → a 60-minute running assessment ($125), including strength and hop testing on our force plates
> → a load plan built around the trail
> → running-specific strength work in our on-site gym
>
> He can rest another week and hope the 3K goes differently this time. Or he can start with the running assessment, and build the load plan first.
>
> Physio for running injuries in Williamstown. No GP referral needed. All private health funds.

**Hook variants**
- A (replaces ¶1): `Two runners. Same Bay Trail. One hasn't finished it since May.`
- B (replaces ¶1): `Two runners. Same 3K mark. Only one keeps stopping there.`

| Headline | Description | CTA |
|---|---|---|
| Physio for running injuries | Running assessment · 60 min · $125 | Book now |

---

## Testing the hooks

- **Week 1:** run each ad with its default opening.
- **Week 2:** for the top 3 by link CTR, add hook A and hook B as extra primary-text options in the same ad (Meta's multiple text options), so Meta rotates them. Each option is the full primary text with the splice made.
- **Keep** a hook that beats the default on link CTR **and** cost per booking. A hook that lifts clicks but not bookings is pulling the wrong people.
- **Worth a direct test:** the two 16.01 How Come hooks (Static 1 B and Static 2 A) against their scene-led defaults. The library treats How Come as an ad formula in its own right, so it's the cleanest read on whether question-led hooks beat scenes for this audience.
- **Expected leaders** (direct-response critic): 05 lower back for bookings at volume. In the core set, Static 1's default Saturday countdown, which now beats its hook A. 09 plantar for the lowest cost per booking, because the 12-hour-shift detail self-selects. And 04 hip, whose How Come trio is the strongest new opening for women 45–65.

## Review

The direct-response and compliance critic reviewed this rewrite: REVISE, with ads scoring 7–9 as written. It checked the template use against the PDF and found it faithful. What it flagged:
- **Viewer-directed lines:** Static 2's opening ("let me guess… same back") and its How Come hook had no owner, so they read as the viewer's back. The meniscus and neck closes invited the viewer's own knee or headache.
- **Overclaims:** running had slipped back to a single cause ("one thing: load"). "Pinpoint" promised more certainty than "work out". The back pain After Close predicted she'd still be in pain without the plan, and the neck close promised to find what's behind the headaches.
- **Splices:** Static 1's two hooks lost every mention of the back once spliced in. Neck hook B was a fragment.
- **Smaller fixes:** "free" painkillers, a doubled No Choice in Static 2, and "with hands-on treatment included" in Static 3, which implied the 30-minute visit has none.

Every fix above is its replacement text, pasted as written, which it scores at 9 for all 15 ads. Two of its fixes were marked optional and were taken too: the hip's "two kinds of hip pain" paragraph is cut, and running's "Then, on the other hand," is trimmed. The holds on 02 ACL, 03 knee and 10 running stand.

## Review of the images (v7, cond3, tpl1)

The direct-response and compliance critic checked every word on the images against this file, AHPRA and Meta's personal-attribute rules: REVISE, with three blockers. All its fixes are in:
- **A former clinician** was in two new photos (tpl1-3 and tpl1-6). They're swapped for 022 (the knee client alone, no face) and Ali on the reformer. No photo slot used by v7, cond3 or tpl1 comes from that shoot.
- **A third-party wordmark** on a client's sleeve (tpl1-4) is retouched out, saved as `assets/edited/043-client-retouched.jpg`.
- **The rating kill switch** left a hard-coded "5.0 · 79 Google reviews" on v7-2, v7-3 and v7-5 card 5. Now, setting `"rating": null` in reviews.json removes every review count, and those tiles fall back to "6 days" and "60 minutes, one-on-one". Tested on all three sets.
- **Copy fixes:** a clearer meniscus sentence, the shoulder ad sells working out what's driving it rather than strength alone, the running ad no longer dismisses footwear, the strap line keeps its hedge, and the DVA footnote now says DVA needs a GP referral (confirm with the clinic). "Book your assessment" and "Before you book" are reworded so no image says "you".

It scores every image 9 after the fixes, with the holds on 02, 03 and 10 standing. It expects `tpl1-1-countdown` to be the strongest new creative and `tpl1-7-disc-bulge` to be the one to watch for lower back. It recommends launching without the rating chips unless the clinic signs off on the star badge: AHPRA can treat an aggregate of reviews about clinical care as a testimonial, and the 7 Dec count is now stale.

The design critic hit a usage limit before reporting on this round, so the layouts were checked by eye on the contact sheets: text fit, dead space, crops and logo contrast.

## Review of the Sultanic-framework images (sul1), and the design pass on every set

**Direct-response and compliance critic:** REVISE, with one blocker and fixes on six frames. All are in, and it scores every frame 9 after them.
- **The blocker:** the first crop on `sul1-2` showed the former clinician's arm. It now uses the crop approved on C5 card 2.
- **"Two types of dads with a bad back"** named a group by its condition, which Meta can read as calling out the viewer. It's now "Two dads. Same bad back.", a scene about two people like "Two runners. Same Bay Trail."
- **Absolutes:** "nothing to do with / everything to do with" now keeps the copy's hedge ("Most of the time, it's…").
- **The struck "Surgery first."** visually knocked surgery. It's now "Automatic surgery.".
- **The Inviting close** is a statement ("Time she gave herself 60 minutes."), so it isn't an invitation to the viewer.
- **The tradie frame** puts the pain in the big type.
- Its expected leaders: `sul1-7` (the cost ledger), `sul1-6` (How Come, paired with the countdown text) and `sul1-10` (the meniscus myth-bust).

**Design critic:** it measured every gap and sent paste-in fixes for all four sets; they're applied.
- **Dead space:** voids cut to 50–95px.
- **Photos:** five of the ten sul1 frames now carry a photo. `sul1-9` uses `assets/edited/045-client-retouched.jpg` (another sleeve wordmark retouched out), so the elbow ad's three images are all different.
- **Footy:** redrawn as a Sherrin.
- **Legibility:** higher-contrast ✕ marks on light frames, balanced line breaks.
- **Heel chart:** axis labels now read WAKE / ON SHIFT / LUNCH / BACK ON FEET / KNOCK-OFF, not clock times, so it reads as an illustration.
- **Copy:** one line it proposed ("just wants a rubdown") was not used, because it knocks massage.

**Still open before launch:**
- **Rating chips: pulled (25 Dec).** `"rating": null` in reviews.json, so no image or the animation shows a star rating or review count. The last figures (5.0 from 79, 7 Dec) are kept under `pulled`. Restore them only after the clinic signs off and the figures are re-checked on Google Maps.
- Paid-use consent from the client in the "Dad" photos and the client in the shoulder photos.
- $220 and $125 to match the fees page.
- Feed-only placements.

---

# Round v8: research moments, Sultanic templates, big book button

**What's new:**
- **Research:** eight new pain moments from patient forums and published research.
- **Copy:** each ad uses one Sultanic template not used before (PDF IDs or skill framework names below).
- **Layout:** one photo or one idea, one headline, one supporting line.
- **Button:** a full-width on-image button with an arrow pointing down at Meta's own button.
- **Call ads:** five ads (`call1`) for the landline.

**Images:** `out/v8/` and `out/call1/`. **Sources:** `src/creatives-v8.html` and `src/creatives-call1.html`.

**Where the moments came from:**
- **Sources read:** patient forums (Mayo Clinic Connect, HealthUnlocked, Mumsnet, Patient.info, allnurses, scoliosis.org, QVC community, Bike Forums, Australian Frequent Flyer), Care Opinion and Healthwatch England reports on physio visits, and patient booking surveys (Phreesia, Zion & Zion, Reengage).
- **Reddit:** blocked from this environment again (direct access, and research that leaned on it, were both refused), so nothing here comes from Reddit.
- **Use of the quotes:** they're insight only. The ads paraphrase and never present a quote as a patient's voice.

| Ad | Moment | Template | Source pattern |
|---|---|---|---|
| v8-1 socks | Putting socks on sitting on the edge of the bed | PDF 02.05 Something Happens | QVC community and Bike Forums sciatica threads |
| v8-2 sneeze | Bracing before a sneeze; bending at the knees for the dishwasher | Skill: How Come opener | scoliosis.org, HealthUnlocked (Pain Concern) |
| v8-3 car seat | Lean in, twist, lift into the car seat, six times a day | PDF 02.11 Two Types of [symptom] | Mumsnet car-seat and lifting threads; CSP research on car-seat lifting |
| v8-4 stairs | One step at a time, gripping the rail; down is worse | PDF 03.06 "Wouldn't it be nice…?" | Mayo Clinic Connect, Creaky Joints |
| v8-5 seatbelt | Reaching back for the seatbelt, then the top shelf, then her hair | PDF 05.22 A Few Key Changes | Clinic blogs on frozen shoulder; Patient.info tips thread |
| v8-6 kettle | Morning hobble that eases, then returns after a long shift | PDF 02.10 "By the time…" chain | allnurses plantar fasciitis threads |
| v8-7 watched | Wanting exercises shown, then watched, not just handed over | PDF 05.16 Designed for Someone Else | Healthwatch England (2026), Care Opinion, HealthUnlocked |
| v8-8 first visit | Extras cover only stretches to a few visits a year | Skill: BAC Pre-Close (investment frame) | Australian Frequent Flyer forum |
| call1-1…5 | Most patients, and far more older patients, prefer to book by phone; people ring to ask "is this a physio thing?", cost and referrals | Inviting close; Assumptive Questions; PDF 05.13 What the [avatar] Hears; PDF 02.21 Everyone Came First | Phreesia patient surveys, Zion & Zion (2019), Reengage "Care on hold" |

## Meta copy: v8 (Book now)

All v8 ads use **CTA: Book now**, linking to the comprehensive initial assessment.

**v8-1 socks.**
- **Primary:** He sits down just to put his socks on now. Then it was the shoelaces. Something changes when a back goes, a little at a time. It isn't always age. Usually nobody has worked out what's driving it yet. Our 60-minute assessment starts there: testing, hands-on treatment and a plan built around his weekends. No GP referral needed.
- **Headline:** Back pain physio in Williamstown
- **Description:** 60 minutes, one-on-one

**v8-2 sneeze.**
- **Primary:** How come a sneeze makes him grab the bench? He braces before every one. Bends at the knees for the dishwasher. Hasn't lifted the esky since last summer. Backs are usually stronger than they feel, and the plan starts with what's driving it. 60 minutes, one-on-one, in Williamstown.
- **Headline:** Find what's driving it
- **Description:** No GP referral needed

**v8-3 car seat.**
- **Primary:** Some back pain comes and goes. Some waits for her at the car seat: lean in, twist, lift 12 kilos into the back seat, six times a day. When it's still there after a few weeks, it's worth finding out what's driving it. Our 60-minute assessment works it out, then builds strength around the lifting she can't avoid.
- **Headline:** Back pain physio for busy parents
- **Description:** Open 6 days, till 7pm Mon–Thu

**v8-4 stairs.**
- **Primary:** One step at a time, handrail the whole way down. Wouldn't it be nice to know where to start? For knee arthritis, Australia's care standard puts education and exercise first. So her plan starts with strength, measured, and a program built around the stairs she takes every day.
- **Headline:** Knee arthritis physio, Williamstown
- **Description:** Education and exercise first

**v8-5 seatbelt.**
- **Primary:** Her shoulder didn't go all at once. First, reaching back for the seatbelt. Then the top shelf. Now, doing up her hair. A shoulder that slowly stops reaching is worth checking, not just resting. Our 60-minute assessment works out what's stuck and why, then builds the plan.
- **Headline:** Shoulder physio in Williamstown
- **Description:** Testing, hands-on, a plan

**v8-6 kettle.**
- **Primary:** Hobble to the kettle. Walk it off. Repeat. By the time the kettle's boiled, it's eased. By the end of the shift, it's back. That pattern often points to plantar heel pain, and care usually starts with education, calf strength, taping and load advice, built around her shifts.
- **Headline:** Heel pain physio, Williamstown
- **Description:** Worst first thing? Book in

**v8-7 watched.**
- **Primary:** Shown. Watched. Adjusted. Her plan is built around her body, her week and her goals. At her first visit, every exercise is shown, watched and adjusted before she leaves, and the plan is built around what she wants back. That's why the first visit is 60 minutes, one-on-one.
- **Headline:** The 60-minute first visit
- **Description:** One-on-one, no GP referral

**v8-8 first visit.**
- **Primary:** Her extras cover only stretches so far, so the first visit has to count. 60 minutes, one-on-one: testing to find what's driving it, treatment, and a plan to take home. $220, usually 30–50% back from private health funds.*
- **Headline:** Make the first visit count
- **Description:** *Depending on fund and cover

## Meta copy: call1 (Call now)

All call ads run with **CTA: Call now** on a call objective, so the button dials the landline.

**call1-1 ring.**
- **Primary:** Rather ring than click? Call Paramount Physiotherapy on (03) 9989 0106. Ask anything first: what it costs, whether a referral's needed, appointment times, or which physio to see. Open 6 days, till 7pm Mon–Thu. 2/83 Stevedore St, Williamstown.
- **Headline:** Call (03) 9989 0106
- **Description:** Open 6 days

**call1-2 ask.**
- **Primary:** Not sure it's a physio thing? Ring and ask. Back, knee, heel or shoulder: one call to check times, who to see and what it costs. (03) 9989 0106.
- **Headline:** Not sure? Ring and ask
- **Description:** (03) 9989 0106

**call1-3 out loud.**
- **Primary:** Some questions are quicker to ask out loud. What will it cost? Is a referral needed? Can she come after work? One call usually sorts it: (03) 9989 0106. Open till 7pm Mon–Thu.
- **Headline:** Questions? Call the clinic
- **Description:** Williamstown physio

**call1-4 three questions.**
- **Primary:** The three things people ring to ask. Is a GP referral needed? No, book direct (Medicare and DVA need one). What comes back from health funds? Usually 30–50%, depending on fund and cover. Appointments after work? Till 7pm Mon–Thu, open 6 days. Anything else, ring (03) 9989 0106.
- **Headline:** Call (03) 9989 0106
- **Description:** No GP referral needed

**call1-5 for Dad.**
- **Primary:** Booking for Mum or Dad? Ring the clinic. Questions about a knee, a health fund or the best time to come in are easier on the phone. Paramount Physiotherapy, 2/83 Stevedore St, Williamstown. (03) 9989 0106.
- **Headline:** Booking for a parent?
- **Description:** Call (03) 9989 0106

**Check with the clinic before the call ads run:**
- Who answers the phone, and during which hours. The ads say only "Call the clinic" and give the clinic's opening hours.
- That the reception staff in photos 078 and 027 are current staff, and consent to paid ads.
- Whether a missed call goes to voicemail. If it does, say so in the primary text, or run the call ads in staffed hours only (Meta ad scheduling).

## Review of v8 and call1

**Direct-response and compliance critic:** REVISE. Its fixes are applied:
- **Socks headline:** the doubled "on" is gone, and "Most of the time it isn't age" became "It isn't always age".
- **Stairs:** "let go of the handrail" implied an outcome, so the line now asks where to start.
- **Shoulder:** "needs more than rest" overstated it, because frozen shoulder often improves on its own.
- **Watched:** the "plan written for anyone" line could read as a dig at other clinics, so it's out.
- **Call ads:** they no longer promise clinical triage over the phone.
- **"No GP referral" chip:** it now carries the Medicare and DVA footnote.

Its expected leaders: the kettle ad (v8-6), the car seat ad (v8-3) and "Booking for Mum or Dad?" (call1-5).

**Design critic:** its patch is applied.
- **Button:** bigger, 156px tall with a 58px arrow, which comes out at about 52px on a phone.
- **Spacing:** a hairline above the fact chips and a steady gap under the story.
- **Layout:** type-only frames are centred, and the body copy is lighter.
- **Feed mix:** two frames are now on sand, to break up the run of navy.
- **Figures:** bigger on the first-visit ad.
- **Call ads:** the phone number is now the hero.

**Before launch:**
- The same client appears in v8-1 and call1-5 (photos 023 and 024), so don't run those two in one ad set.
- Confirm that every initial visit is 60 minutes, one-on-one.
- The phone checks listed above.
