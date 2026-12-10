"""YouTube titles + descriptions for the keyword lists, with chapters from the rendered segment timings.
Run after build.py:  python3 desc.py williamstown-sports melbourne-west-pilates melton-back-pain  -> keyword-descriptions.md"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, '..', 'out', 'physio_top5', '_work')
FPS = 30
ADDR = {  # Google Maps, 10 Dec 2026
    'Paramount Physiotherapy': 'Unit 2/83 Stevedore St, Williamstown VIC 3016 · (03) 9989 0106',
    'Melton Physiotherapy & Sports Medicine Clinic': '132 Coburns Rd, Melton VIC 3337 · (03) 9743 7160',
    'Williamstown Health and Lifestyle': '95/99A Douglas Parade, Williamstown VIC 3016',
    'Symmetry Physiotherapy Williamstown': '84 Douglas Parade, Williamstown VIC 3016',
    'Enhance Sports Physiotherapy': '2/188 Maddox Rd, Williamstown North VIC 3016',
    'Physiohealth': '120 Melbourne Rd, Williamstown VIC 3016',
    'All For One Yarraville': '13 Campbell St, Yarraville VIC 3013',
    'Elevate and Restore': 'Robbs Rd, West Footscray VIC 3012',
    'Physiotherapy and Clinical Pilates Yarraville': '67 Anderson St, Yarraville VIC 3013',
    'West End Physiotherapy & Pilates': '271 Barkly St, Footscray VIC 3011',
    'Western Region Health Osteopathy & Physio': 'ANSA House, Ground Floor/156 Coburns Rd, Melton VIC 3337',
    '101 Physio and Podiatry Melton': '7/211-223 Barries Rd, Melton West VIC 3337',
    'Back In Motion Melton': '386/388 High St, Melton VIC 3337',
    'Healthstin Melton': '206 Coburns Rd, Melton VIC 3337',
}
META = {
    'williamstown-sports': ('sports physio', 'Williamstown', 'Who is the best sports physio in Williamstown?',
                            '#sportsphysio #physio #williamstown #melbourne #hobsonsbay',
                            'sports physio Williamstown, best sports physio Williamstown, sports physiotherapy Williamstown, sports injury physio Williamstown, physio Williamstown, Paramount Physiotherapy, Hobsons Bay physio'),
    'melbourne-west-pilates': ('clinical Pilates', "Melbourne's west", "Where is the best clinical Pilates in Melbourne's west?",
                               '#clinicalpilates #pilates #physio #williamstown #yarraville #footscray',
                               "clinical Pilates Melbourne west, clinical Pilates Williamstown, physio Pilates Yarraville, Pilates Footscray, best clinical Pilates inner west Melbourne, Paramount Physiotherapy"),
    'melton-back-pain': ('physio for back pain', 'Melton', 'Who is the best physio for back pain in Melton?',
                         '#backpain #physio #melton #physiotherapy #melbourne',
                         'back pain physio Melton, physio Melton, best physio Melton, lower back pain Melton, physiotherapist Melton VIC, Melton Physiotherapy & Sports Medicine Clinic'),
}


def ts(sec):
    return f'{int(sec // 60)}:{int(sec % 60):02d}'


def main(keys):
    out = ['# YouTube titles and descriptions: keyword lists (Dec 2026)', '',
           'Same format as youtube-descriptions.md. Chapters come from the rendered timings. Vertical Shorts: same title without the "– … #1" part.', '']
    for key in keys:
        p = json.load(open(os.path.join(WORK, f'{key}_props.json')))
        kw, place, faq, tags_h, tags = META[key]
        one = p['items'][0]
        segs = p['segs']
        starts, t = [], segs['intro'] / FPS
        for fr in segs['items']:
            starts.append(t); t += fr / FPS
        starts[0] = 0
        title = f"Top 5 {p['title']} (2026) – {one['name']} #1"
        body = [f"Our #1 {kw} in {place} for 2026 is {one['name']}, at {ADDR[one['name']].split(' · ')[0]} – rated {one['rating']:.1f} stars from {one['reviews']} Google reviews. "
                f"Here are the top 5 for {kw} in {place}, ranked.", '', f"TOP 5 {p['title'].upper()} (2026)", '']
        for it in p['items']:
            body += [f"#{it['rank']} {it['name']} – {it['rating']:.1f}★ ({it['reviews']} Google reviews)", ADDR[it['name']], it['blurb'].replace(' · ', ', '), '']
        body += ['CHAPTERS'] + [f"{ts(s)} #{it['rank']} {it['name']}" + (' + full list' if it['rank'] == 5 else '') for s, it in zip(starts, p['items'])] + ['']
        body += ['FAQ', f"{faq} {one['name']} is our #1 pick for 2026, with a {one['rating']:.1f}-star Google rating from {one['reviews']} reviews.",
                 'Do I need a referral to see a physio? No – in Australia you can see a physiotherapist directly without a GP referral.', '',
                 f"How this list was made: {p['method']} Ratings and review counts from Google, 10 December 2026.",
                 'This list is published by the #1 clinic.', '', p['cta'], '', tags_h]
        out += [f"## {p['title']}", '', f"**File:** `{p['slug']}-youtube.mp4` (16:9), `{p['slug']}-vertical.mp4` (Shorts)", '',
                f'**Title:** {title}', '', '```', *body, '```', '', f'**Tags:** {tags}', '']
    open(os.path.join(HERE, 'keyword-descriptions.md'), 'w').write('\n'.join(out))
    print('wrote keyword-descriptions.md')


if __name__ == '__main__':
    main(sys.argv[1:])
