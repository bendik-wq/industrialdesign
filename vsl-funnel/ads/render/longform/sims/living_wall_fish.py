"""The marble wall of the boardroom for the reel fish.  . $LFX/env.sh fish; python3 living_wall_fish.py [wall|flat|words]   (after platebuild.py). wall = the sharp stone, flat = laid flat + road network, words = word times put on the sound, two silent beats kept"""
import json, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../../lab']
import cv2, numpy as np, living_wall_bake as B
LF = os.environ['LF']; do = sys.argv[1:] or ['wall', 'flat', 'words']
if 'wall' in do: B.gather(576, [624, 720, 640, 1456, 1520, 1536, 896, 224, 1360, 752, 272, 1424, 1184, 1008, 1232, 496], [(-412, -58), (-92, -68), (988, 122), (1718, 352), (1788, 1292), (1138, 1792), (-412, 1792)])
if 'flat' in do:
    # the slabs are 8 units wide and every second one is the mirror image of its neighbour (joints at u = -8, 0, 8): what he hides is known from the other side
    B.bake('fish', cv2.imread(LF + '/room/wall.png'), cv2.imread(LF + '/room/wall_n.png', 0), o=(1330, 1450), c=(2320, 1280), win=(-13, -9, 20, 14),
           hor=[(309.5, 1806, 1297.6, 1805.1), (333, 1986.3, 1178.5, 1965.9), (1998, 201.4, 2828, 436.3)], ver=[(1042, 1201.8, 985.2, 1773.5), (1199.8, 1210.4, 1148.7, 1758.2), (2821.9, 715.3, 2871.4, 1548.4), (3041.1, 619.9, 3115.5, 1524.1), (333.2, 1428.6, 278.1, 1748.9)],
           stone=(-13, -3.42, 20, 11), floor=-4.92, turn=[(-8, -13, -8, 99), (-.86, -.86, .1, -3.4), (0, 0, 7.6, 1.9), (None, 6.4, 6.95, 99), (6.95, 6.95, 20, 99)], lamps=[(-7.3, 8.5, -5.9, 9.9, -2.6, .3), (-.8, 8.5, .6, 9.9, -2.3, -.2), (5.8, 8.5, 7.3, 9.95, -3.0, .1)], haze=[(-2.77, -3.3, -1.5, 2.5)], calm=[(-1.35, 6.2, .02, 8.75, .42)], stripes=[(-2.88, -3.3, -2.65, 2.5), (-1.73, -3.1, -1.32, 2.5)])
if 'words' in do:
    # the aligner put the word after a pause at the end of the word before it: these are the times at which the sound really starts and ends (seconds of clean.mp4), looked up in the level of the voice
    FIX = [('For', 0, 1.37, 1.60), ('our', 1, 5.05, 5.60), ('fucking', 0, 5.62, 6.28), ('what', 0, 8.42, 8.47), ('do', 0, 8.47, 8.52), ('you', 0, 8.52, 8.59), ('call', 0, 8.59, 8.76), ('this', 0, 8.76, 9.08), ('diameter', 0, 10.10, 10.52), ('radius', 1, 10.62, 11.12), ('is', 0, 13.05, 13.23), ('water.', 0, 13.25, 13.68), ('ceiling', 0, 26.61, 27.05), ('that', 0, 27.06, 27.30),
           ('you', 1, 27.52, 27.72), ("can't", 1, 27.74, 28.02), ('really', 0, 28.02, 28.32), ('break', 0, 28.34, 28.66), ('quickly.', 0, 29.44, 29.82), ('boom,', 0, 32.92, 33.30), ('take', 0, 33.38, 33.56), ('five', 0, 38.14, 38.36), ('from', 0, 56.18, 56.38), ('25', 0, 64.28, 64.71), ('50', 0, 66.04, 66.40), ('the', -1, 71.54, 71.68), ('kingpin', 0, 71.88, 72.38), ('there', 0, 72.40, 72.82), ('It', 0, 75.02, 75.20), ('millions', 0, 78.54, 78.90), ('your', -1, 79.74, 79.98), ('company.', 0, 80.0, 80.62)]
    for n in ('words_exact.json', 'story.json'):
        if not os.path.exists(f'{LF}/{n}.orig'): open(f'{LF}/{n}.orig', 'w').write(open(f'{LF}/{n}').read())
    W = json.load(open(LF + '/words_exact.json.orig'))['fish']
    for w, k, a, b in FIX: i = [j for j, x in enumerate(W) if x[2] == w][k]; assert abs(W[i][0] - a) < 2.6, (w, W[i], a); W[i] = [a, b, w]
    assert all(p[0] <= q[0] for p, q in zip(W, W[1:])); json.dump({'fish': W}, open(LF + '/words_exact.json', 'w'))
    S = json.load(open(LF + '/story.json.orig')); C = S['clips']; C[0][0] = 1.02; C[1][1] = 19.36; C[-1][1] = 81.34; json.dump(S, open(LF + '/story.json', 'w'), indent=1); print('words put right:', len(FIX), '| the reel starts a third of a second before his first word, the look after "fish" and the end keep 0.6 s of silence')
