"""Exit 0 if any reel's transcript triggers the given holo element (rule key from holo_overlay.RULES)."""
import json, re, sys
src = open('holo_overlay.py').read()
ns = {'norm': lambda w: re.sub(r'[^a-z0-9$.]', '', w.lower()).strip('.')}
exec(src[src.index('RULES = ['):src.index(']\n\ndef shimmer') + 1], ns)
fn = dict(ns['RULES']).get(sys.argv[1])
for ws in json.load(open('../out/josh_top_reels/words.json')).values():
    w = [ns['norm'](x[0]) for x in ws]
    for i in range(len(w)):
        try:
            if fn and fn(w, i) and ws[i][1] >= 3.5: sys.exit(0)
        except IndexError: pass
sys.exit(1)
