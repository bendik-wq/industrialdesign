"""Old reel seconds -> new reel seconds after the clip lists changed, so nobody has to retime a finished shot by hand.
    python3 retention_retime.py NAME                 every hard-coded second in ../reels_motion/r_NAME.py (@shot, cam, T - 12.3, NAME = 12.3, the 'after' in at(...); sizes can slip in, use your eyes) with its new value
    python3 retention_retime.py NAME T T T ...       these seconds
Old cut = first commit of stories.py (07b187c), or any later one with --from COMMIT; new cut = lab/retention_cuts.json. 'gone' = that moment is no longer in the reel. Needs $LF/env.sh."""
import json, os, re, subprocess as sp, sys
os.environ['VERT'] = '1'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../reels_motion', HERE + '/../longform', HERE + '/../longform/acts', HERE]
import stories, vert
COMMIT = sys.argv.pop(sys.argv.index('--from') + 1) if '--from' in sys.argv else '07b187c'; sys.argv = [x for x in sys.argv if x != '--from']; name = sys.argv[1]; F = vert.F; g = {}; exec(sp.run(['git', '-C', HERE, 'show', COMMIT + ':vsl-funnel/ads/render/reels_motion/stories.py'], capture_output=True, text=True, check=True).stdout, g)
def fr(clips, exact=True):
    stories.REELS[name] = dict(st, clips=clips); old = json.load
    if not exact: json.load = lambda f, **k: {} if str(getattr(f, 'name', '')).endswith('retention_words.json') else old(f, **k)
    try: return list(map(int, vert.load(name, design=False)['fr']))
    finally: json.load = old
st = dict(stories.REELS[name]); O = fr(g['REELS'][name]['clips'], COMMIT != '07b187c'); N = fr([c[:2] for c in json.load(open(HERE + '/retention_cuts.json'))[name]]); at = {}; [at.setdefault(f, i) for i, f in enumerate(N)]
def new(t):
    if t <= 0: return f'{t:g}'
    f = O[min(len(O) - 1, round(t * F))]
    if f in at: return f'{at[f] / F:.2f}'
    k = min(at, key=lambda q: abs(q - f)); return f'{at[k] / F:.2f} (moved {abs(k - f) / F:.2f} s)' if abs(k - f) < 20 else 'gone'
if len(sys.argv) > 2: [print(f'{float(t):7.2f} -> {new(float(t))}') for t in sys.argv[2:]]
else:
    print(f'{name}: old {len(O) / F:.1f} s, new {len(N) / F:.1f} s')
    for i, l in enumerate(open(HERE + f'/../reels_motion/r_{name}.py'), 1):
        T = re.findall(r'@shot\((-?[\d.]+)', l) + re.findall(r'@shot\([^)]*?, *(-?[\d.]+)\)', l) + re.findall(r'cam\((-?[\d.]+)', l) + re.findall(r"(?:at|end|A|E)\('[^']*', *\d+, *([\d.]+)\)", l) + re.findall(r'\bT *(?:[-<>=]=?) *([\d.]+)', l) + re.findall(r'\b[A-Z][A-Z0-9_]*(?:, [A-Z][A-Z0-9_]*)* = ([\d.]+)\b', l)
        T = [t for t in dict.fromkeys(T) if float(t) > 3]; T and print(f'{i:4d}  ' + '   '.join(f'{t} -> {new(float(t))}' for t in T))
