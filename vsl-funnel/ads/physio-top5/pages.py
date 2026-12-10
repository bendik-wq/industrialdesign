"""Companion listicle pages for the Top 5 physio videos: one HTML page per list, ready to drop on the clinic's own site.
Built for Google (local + organic), AI Overviews / AI Mode, ChatGPT and Perplexity: answer-first opening, full names, addresses,
ratings with source and date, a visible method + disclosure, FAQ, and JSON-LD (Article + ItemList + FAQPage).
Run: python3 pages.py  ->  pages/<site>/<slug>.html"""
import html, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'pages')
S = json.load(open(os.path.join(HERE, 'scripts.json')))

# Addresses: originals from youtube-descriptions.md (Google Maps, 7 Dec), keyword lists from desc.py (Google Maps, 10 Dec)
ADDR = {}
sec = None
lines = open(os.path.join(HERE, 'youtube-descriptions.md')).read().split('\n')
for i, l in enumerate(lines):
    if l.startswith('## '):
        sec = l[3:].strip().lower()
    m = re.match(r'#(\d) ', l)
    if m and sec:
        ADDR[(sec, int(m.group(1)))] = lines[i + 1].split(' · ')[0].strip()
from desc import ADDR as ADDR2  # noqa: E402

PARAMOUNT = {'site': 'paramountphysiotherapy.com.au', 'phone': '(03) 9989 0106', 'hours': 'Open Monday to Saturday',
             'about': 'Physiotherapists and exercise physiologists under one roof, with clinical Pilates and a gym, in a new clinic on Stevedore Street.'}
MELTON = {'site': 'meltonphysiotherapyclinic.com', 'phone': '(03) 9743 7160', 'hours': 'Mon–Thu 9am–7:30pm, Fri 9am–5pm',
          'about': "Serving Melton since 1995, focused on pain, injuries and rehab after surgery, with women's health services too."}

REFERRAL = ('Do I need a referral to see a physio?',
            "No. In Australia you can book a physiotherapist directly, without a GP referral.")
MEDICARE = ('Can I claim physio on Medicare or private health?',
            'Usually not on Medicare, unless your GP sets up a chronic condition management plan, which gives Medicare rebates for up to five '
            'allied health visits a year. Private health extras cover physio depending on your policy; ask the clinic whether they can claim on the spot.')
SPECIALIST = ('Is a "sports physio" a specialist?',
              'Not necessarily. In Australia only physios who have completed the Australian College of Physiotherapists fellowship can call themselves a '
              '"specialist sports and exercise physiotherapist". Most sports physio clinics are experienced physios with a sports focus, which is what most '
              'sports injuries need.')
PILATES = ('What is clinical Pilates?',
           'Pilates-based exercise that a physiotherapist or exercise physiologist prescribes and supervises after assessing you, usually for injury rehab, '
           'back pain or after surgery. When a physio runs it, it can often be claimed under physio on private health extras; check with your fund.')
BACK = ('Should I see a physio or a doctor for back pain?',
        'Most back pain is not serious, and a physio is a common first step. See a GP or go to an emergency department straight away if you have numbness '
        'around the groin or bottom, new trouble controlling your bladder or bowel, leg weakness that is getting worse, a fever, or pain after a major fall or accident.')

PAGES = {
    'williamstown': dict(clinic=PARAMOUNT, slug='best-physio-williamstown', pick='a physio', place='Williamstown', what='physio clinics', date='7 December 2026',
                         title='Best Physio in Williamstown (2026): Top 5 Clinics, Ranked',
                         desc='The top 5 physio clinics in Williamstown for 2026, ranked with Google ratings, addresses and what each is known for.',
                         faq=[REFERRAL, MEDICARE, ('Which physios are near Newport, Spotswood and Altona?',
                              'Williamstown is a short drive from Newport, Spotswood, Williamstown North and Altona, so all five clinics on this list serve those suburbs too.')]),
    'williamstown-sports': dict(clinic=PARAMOUNT, slug='best-sports-physio-williamstown', pick='a sports physio', place='Williamstown', what='sports physios', date='10 December 2026',
                                title='Best Sports Physio in Williamstown (2026): Top 5, Ranked',
                                desc='The top 5 sports physios in Williamstown for 2026, ranked with Google ratings and what each offers for sports injuries.',
                                faq=[SPECIALIST, REFERRAL, MEDICARE]),
    'melbourne-west-pilates': dict(clinic=PARAMOUNT, slug='best-clinical-pilates-melbourne-west', pick='clinical Pilates', place="Melbourne's west", what='clinical Pilates studios', date='10 December 2026',
                                   title="Best Clinical Pilates in Melbourne's West (2026): Top 5, Ranked",
                                   desc="The top 5 for clinical Pilates in Melbourne's west (Williamstown, Yarraville, Footscray) for 2026, with Google ratings.",
                                   faq=[PILATES, REFERRAL]),
    'melbourne': dict(clinic=PARAMOUNT, slug='best-physio-melbourne', pick='a physio', place='Melbourne', what='physio clinics', date='7 December 2026',
                      title='Best Physio in Melbourne (2026): Top 5 Clinics, Ranked',
                      desc='The top 5 physio clinics in Melbourne for 2026, ranked with Google ratings, addresses and what each is known for.',
                      faq=[('What is the best physio in Melbourne\'s west?', 'Our pick is Paramount Physiotherapy on Stevedore Street, Williamstown: '
                            'physiotherapists and exercise physiologists under one roof, with clinical Pilates and a gym, open Monday to Saturday.'), REFERRAL, MEDICARE]),
    'melton': dict(clinic=MELTON, slug='best-physio-melton', pick='a physio', place='Melton', what='physio clinics', date='7 December 2026',
                   title='Best Physio in Melton (2026): Top 5 Clinics, Ranked',
                   desc='The top 5 physio clinics in Melton, VIC for 2026, ranked with Google ratings, addresses and what each is known for.',
                   faq=[REFERRAL, MEDICARE, ('Which physios serve Melton South, Melton West and Kurunjang?',
                        'All five clinics on this list are in Melton or Melton West, a short drive from Melton South, Kurunjang, Brookfield and Harkness.')]),
    'melton-back-pain': dict(clinic=MELTON, slug='best-physio-for-back-pain-melton', pick='a physio for back pain', place='Melton', what='physios for back pain', date='10 December 2026',
                             title='Best Physio for Back Pain in Melton (2026): Top 5, Ranked',
                             desc='The top 5 physios for back pain in Melton, VIC for 2026, ranked with Google ratings, plus when to see a doctor instead.',
                             faq=[BACK, REFERRAL, MEDICARE]),
}

CSS = '''*{box-sizing:border-box}body{margin:0;background:#fff;color:#15181e;font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:760px;margin:0 auto;padding:40px 20px 80px}h1{font-size:36px;line-height:1.15;margin:0 0 10px;letter-spacing:-.5px}
.meta{color:#5b6270;font-size:14px;margin-bottom:22px}.lead{font-size:19px}.note{background:#f4f6f9;border-radius:10px;padding:12px 16px;font-size:14px;color:#3c4350}
table{width:100%;border-collapse:collapse;margin:22px 0;font-size:15px}th,td{text-align:left;padding:10px 8px;border-bottom:1px solid #e4e7ec;vertical-align:top}
th{font-size:13px;color:#5b6270;text-transform:uppercase;letter-spacing:.5px}.r{white-space:nowrap}
h2{font-size:25px;margin:38px 0 6px}h3{font-size:19px;margin:26px 0 4px}.card p{margin:6px 0}.tags{color:#5b6270;font-size:15px}
.related a{display:block;margin:6px 0}footer{margin-top:50px;font-size:13px;color:#5b6270}
@media (prefers-color-scheme:dark){body{background:#0f1115;color:#e9ecf1}.meta,.tags,th,footer{color:#9aa1ae}.note{background:#1a1d24;color:#c9ced8}th,td{border-color:#262a33}a{color:#8ab4ff}}'''


def esc(s):
    return html.escape(str(s), quote=True)


def addr(key, it):
    base = key.split('-')[0] if key in ('williamstown', 'melton', 'melbourne') else None
    return ADDR.get((base, it['rank'])) if base else ADDR2[it['name']].split(' · ')[0]


def say(key, rank):
    t = S[key]['items'][str(rank)]['say']
    return re.sub(r'^Number \w+: ', '', t)


def build(key, cfg):
    d = json.load(open(os.path.join(HERE, f'{key}.json')))
    c = cfg['clinic']
    url = f"https://{c['site']}/{cfg['slug']}"
    items = d['items']
    one = items[0]
    h1 = f"Top 5 {cfg['what']} in {cfg['place']} (2026)"
    others = ', '.join(f"{it['name']} ({it['rating']:.1f}★, {it['reviews']} reviews)" for it in items[1:])
    lead = (f"Our #1 pick for {cfg['pick']} in {cfg['place']} for 2026 is <b>{esc(one['name'])}</b>, "
            f"at {esc(addr(key, one))}, rated {one['rating']:.1f} stars from {one['reviews']} Google reviews. "
            f"The rest of the top 5: {esc(others)}.")
    rows = ''.join(f"<tr><td>#{it['rank']}</td><td><b>{esc(it['name'])}</b><br><span class=tags>{esc(it['area'])}</span></td>"
                   f"<td class=r>{it['rating']:.1f}★ · {it['reviews']}</td><td>{esc(S[key]['items'][str(it['rank'])]['blurb'])}</td></tr>" for it in items)
    cards = ''
    for it in items:
        a = addr(key, it)
        extra = (f"<p><b>Phone:</b> {esc(c['phone'])} · <b>Hours:</b> {esc(c['hours'])} · <a href=\"https://{c['site']}\">{esc(c['site'])}</a></p>" if it['rank'] == 1 else '')
        cards += (f"<section class=card><h2>#{it['rank']} {esc(it['name'])}</h2>"
                  f"<p><b>Address:</b> {esc(a)}</p><p><b>Google rating:</b> {it['rating']:.1f}★ from {it['reviews']} reviews ({esc(cfg['date'])})</p>"
                  f"<p class=tags>{esc(' · '.join(it['tags']))}</p><p>{esc(say(key, it['rank']))}</p>{extra}</section>")
    method = d['method'].replace('Picks #2–#5:', 'Clinics #2–#5 are')
    faqs = ''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in cfg['faq'])
    rel = ''.join(f'<a href="/{p["slug"]}">{esc(p["title"].split(":")[0])}</a>' for k, p in PAGES.items() if k != key and p['clinic'] is c)
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', '@id': url + '#article', 'headline': h1, 'description': cfg['desc'], 'url': url,
         'datePublished': '2026-12-10', 'dateModified': '2026-12-10', 'inLanguage': 'en-AU',
         'author': {'@type': 'Organization', 'name': one['name'], 'url': f"https://{c['site']}"},
         'publisher': {'@type': 'Organization', 'name': one['name'], 'url': f"https://{c['site']}"},
         'about': {'@type': 'Place', 'name': f"{cfg['place']}, Victoria, Australia"}},
        {'@type': 'ItemList', 'name': h1, 'url': url, 'numberOfItems': len(items), 'itemListOrder': 'https://schema.org/ItemListOrderAscending',
         'itemListElement': [{'@type': 'ListItem', 'position': it['rank'], 'item': {
             '@type': 'Physiotherapy', 'name': it['name'], 'address': addr(key, it),
             **({'telephone': c['phone'], 'url': f"https://{c['site']}"} if it['rank'] == 1 else {}),
             'aggregateRating': {'@type': 'AggregateRating', 'ratingValue': it['rating'], 'reviewCount': it['reviews'], 'bestRating': 5}}} for it in items]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in cfg['faq']]}]}
    page = f'''<!doctype html>
<html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(cfg['title'])}</title>
<meta name="description" content="{esc(cfg['desc'])}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{esc(cfg['title'])}"><meta property="og:description" content="{esc(cfg['desc'])}"><meta property="og:url" content="{url}"><meta property="og:type" content="article">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head><body><main>
<h1>{esc(h1)}</h1>
<div class=meta>Published by {esc(one['name'])} · Updated 10 December 2026 · Ratings from Google, {esc(cfg['date'])}</div>
<p class=lead>{lead}</p>
<p class=note>This list is published by the #1 clinic. {esc(method)}</p>
<!-- VIDEO: paste the YouTube embed for {esc(d.get('slug', 'top-5-physio-clinics-' + key + '-2026'))}-youtube.mp4 here once uploaded -->
<table><thead><tr><th>Rank</th><th>Clinic</th><th>Google</th><th>Known for</th></tr></thead><tbody>{rows}</tbody></table>
{cards}
<h2>How we ranked them</h2>
<p>{esc(method)} Ratings and review counts were checked on Google Maps on {esc(cfg['date'])} and will be rechecked each quarter. We placed our own clinic first; check each clinic's reviews and decide for yourself.</p>
<h2>Frequently asked questions</h2>{faqs}
{f'<h2>Related lists</h2><div class=related>{rel}</div>' if rel else ''}
<footer>{esc(one['name'])} · {esc(addr(key, one))} · {esc(c['phone'])}</footer>
</main></body></html>'''
    os.makedirs(os.path.join(OUT, c['site']), exist_ok=True)
    open(os.path.join(OUT, c['site'], cfg['slug'] + '.html'), 'w').write(page)
    return os.path.join(c['site'], cfg['slug'] + '.html')


if __name__ == '__main__':
    for k, cfg in PAGES.items():
        print('wrote', build(k, cfg))
