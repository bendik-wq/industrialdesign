# Physio keyword map + plan to rank #1 (Williamstown, Melton, Melbourne)

Clinics: **Paramount Physiotherapy** (Unit 2/83 Stevedore St, Williamstown, paramountphysiotherapy.com.au) and **Melton Physiotherapy & Sports Medicine Clinic** (132 Coburns Rd, Melton, meltonphysiotherapyclinic.com).

Method: built from the open-source skills [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) (local SEO + GEO references, Sept 2026) and [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude), checked against Google's own AI optimization guide (developers.google.com/search/docs/fundamentals/ai-optimization-guide).
Search volumes are **not** included: the keyword tools (DataForSEO/Serper) are paid and the credit ran out. Priority below is judgement (how commercial the search is and how likely we can win it), not measured volume. Re-run with a keyword tool before spending money on any one term.

---

## 1. What actually decides "#1 for physio Williamstown"

There are three different #1s, and they're won in different places:

| Where | What decides it | What we control |
|---|---|---|
| **Google Maps / local pack** ("physio Williamstown", "physio near me") | Google Business Profile (GBP) signals ~32%, reviews ~20%, distance from the searcher (one ML study: 55% of the variance) | GBP category, name, services, review count and recency |
| **Organic results + AI Overviews / AI Mode** | The same ranking systems as normal Search (Google: "optimizing for generative AI search is still SEO"). AI answers cite indexed pages that answer the question plainly | The listicle pages and the clinic's own service pages |
| **ChatGPT, Perplexity, Copilot** | Bing index + Bing Places, Foursquare, directories, and pages that name the clinic with numbers and sources | Bing Places, citations, the listicle pages |

Honest limits:
- **Distance** is the biggest Maps factor, and nobody can change it. Paramount won't win "physio near me" for someone in Altona against an Altona clinic.
- **Paramount has 79 reviews.** The other top-rated Williamstown clinics have 109–334, so reviews are the main gap to close.
- **A clinic ranking itself #1 on its own site is a self-published claim**, and engines discount it. The pages say so up front, which is also what Ahpra requires. They make the clinic easy to cite; they don't guarantee the #1 slot.
- **Things Google says don't help:** `llms.txt`, "chunking" content for AI, and writing near-duplicate long-tail pages ("physio Williamstown", "physiotherapist Williamstown", "Williamstown physiotherapy"…). Mass-produced location or keyword pages are treated as scaled-content spam, so we build one strong page per real search intent.

---

## 2. Keyword map

Pages marked ✅ are built (`pages/<site>/<slug>.html`) with a matching video. Pages marked ➕ should be written by the clinic, with first-hand detail; they're on-site service pages, not listicles.

### Paramount Physiotherapy (Williamstown)

| Priority | Search people type | Intent | Target page |
|---|---|---|---|
| A | physio Williamstown · physiotherapist Williamstown · best physio Williamstown · Williamstown physiotherapy | Choose a clinic | ✅ `/best-physio-williamstown` + homepage + GBP |
| A | physio near me (from Williamstown, Williamstown North, Newport, Spotswood) | Choose a clinic | GBP (distance + reviews); homepage |
| A | sports physio Williamstown · sports injury physio Williamstown | Choose a clinic | ✅ `/best-sports-physio-williamstown` |
| A | clinical Pilates Williamstown · physio Pilates Williamstown · reformer Pilates physio | Service | ✅ `/best-clinical-pilates-melbourne-west` + ➕ `/clinical-pilates` |
| B | physio Newport · physio Spotswood · physio Altona · physio Seaholme | Nearby suburb | ➕ one "Physio for Newport & Spotswood" section on the homepage (no separate thin pages) |
| B | exercise physiologist Williamstown · EP Williamstown | Service | ➕ `/exercise-physiology` |
| B | back pain physio Williamstown · neck pain physio · sciatica physio | Condition | ➕ `/back-and-neck-pain` |
| B | knee / shoulder / ankle physio Williamstown · ACL rehab · running injury physio | Condition | ➕ one condition page each, written by the treating physio |
| B | post-surgery rehab Williamstown · knee replacement rehab | Condition | ➕ `/post-surgery-rehab` |
| B | physio open Saturday Williamstown · weekend physio | Hours | GBP hours, plus "Open Monday to Saturday" on every page (already in the listicles) |
| C | physio gym Williamstown · strength rehab | Service | ➕ `/gym` |
| C | TAC physio · WorkCover physio · DVA physio Williamstown | Funding | ➕ `/tac-workcover-dva` (only if the clinic does these) |
| C | NDIS physio / NDIS exercise physiology Hobsons Bay | Funding | ➕ only if registered or doing plan-managed NDIS work |
| C | physio cost Williamstown · private health physio · HICAPS | Price | ➕ `/fees` with real prices (AI answers love a plain price) |

### Melton Physiotherapy & Sports Medicine Clinic

| Priority | Search people type | Intent | Target page |
|---|---|---|---|
| A | physio Melton · physiotherapist Melton · best physio Melton · Melton physiotherapy | Choose a clinic | ✅ `/best-physio-melton` + homepage + GBP |
| A | physio near me (Melton, Melton South, Melton West, Kurunjang, Brookfield, Harkness) | Choose a clinic | GBP |
| A | back pain physio Melton · lower back pain Melton · sciatica Melton | Condition | ✅ `/best-physio-for-back-pain-melton` + ➕ `/back-pain` |
| A | sports physio Melton · sports medicine Melton | Choose a clinic | ➕ needs the Maps pull that failed; easy to add once there's credit (`build.py` + `pages.py`) |
| B | women's health physio Melton · pelvic floor physio Melton · pregnancy physio | Service | ➕ `/womens-health` (the clinic already lists women's health) |
| B | post-surgery rehab Melton · knee replacement rehab Melton | Condition | ➕ `/post-surgery-rehab` |
| B | physio Bacchus Marsh · physio Caroline Springs · physio Rockbank | Nearby | Don't build: 15–25 min away, so a "#1" claim would mislead and distance beats it anyway |
| C | physio open late Melton (Mon–Thu to 7:30pm) | Hours | GBP hours + homepage line "Open till 7:30pm Mon–Thu" |
| C | TAC / WorkCover / DVA / NDIS physio Melton | Funding | ➕ only if offered |

### Melbourne (whole city)

| Priority | Search | Target |
|---|---|---|
| A | best physio Melbourne · top physio Melbourne · physio Melbourne | ✅ `/best-physio-melbourne` (on Paramount's site) |
| A | physio Melbourne west · physio inner west Melbourne · physio Hobsons Bay | Homepage + `/best-physio-melbourne` FAQ |
| B | clinical Pilates Melbourne west | ✅ `/best-clinical-pilates-melbourne-west` |
| B | sports physio western suburbs Melbourne | ➕ add once the Maps pull can run |

"physio Melbourne" (citywide) is realistic for **AI answers and organic**, not for the Maps pack: Maps always shows clinics near the searcher.

---

## 3. Do this, in order

1. **GBP (both clinics), this week.** These items are the biggest levers in the ranking studies.
   - Set the primary category to **Physiotherapist**, then add secondary categories that are true (Sports medicine clinic, Pilates studio, Gym, Women's health clinic).
   - Add every service as a GBP service, using the words in the tables above.
   - Hours must be exact, including Saturday for Paramount and late nights for Melton.
   - Add 10+ real photos.
   - Put the clinic's FAQs on its website (GBP Q&A is being phased out).
2. **Reviews.** Ask every patient at discharge, with a link or QR code, every week. Recency matters: rankings drop after about three weeks with no new review. Don't gate reviews (only asking happy patients) and don't incentivise them. Under Ahpra rules the clinic can't reuse reviews as testimonials in its own advertising.
3. **Publish the 6 pages** at the slugs above. Embed each page's YouTube video and link the pages from the homepage footer. Keep name, address and phone identical everywhere.
4. **Bing Places + Apple Business.** Claim both; Bing feeds ChatGPT and Copilot. Then list the clinics on Healthengine, HotDoc, Yellow Pages, the APA "Find a Physio" directory and Hobsons Bay / Melton business directories.
5. **Write the ➕ service pages with first-hand detail.** That means who treats it (name and Ahpra registration), how a first session runs, real prices and real equipment. Google's guide singles out first-hand, non-commodity content as what gets cited.
6. **Videos.** Upload with the titles and descriptions in `youtube-descriptions.md` and `keyword-descriptions.md`, and post each one on the matching clinic's GBP.
7. **Refresh every quarter.** Re-pull ratings, update the pages and descriptions, and change "Updated" only when something actually changed. Faking freshness is a named warning sign.

## 4. Files

- `pages.py` → `pages/paramountphysiotherapy.com.au/*.html`, `pages/meltonphysiotherapyclinic.com/*.html` (Article + ItemList + FAQPage JSON-LD; the `<!-- VIDEO -->` comment marks where the embed goes)
- `build.py` → videos in `out/physio_top5/` (Kokoro open-source voice by default)
- `desc.py` → `keyword-descriptions.md` (YouTube titles, descriptions, chapters)
- `SEO.md`: the original publishing notes and compliance
