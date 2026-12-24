"""Join finished H.264 pieces without re-encoding, giving every frame its exact time (concat leaves small steps at the seams).  python3 stitch.py LIST.txt OUT.mp4   (LIST: ffmpeg concat list; all pieces share encoder headers)"""
import os, sys, av
from fractions import Fraction
P = [l[6:-2] for l in open(sys.argv[1]) if l.startswith('file')]; TS, ST = map(int, os.environ.get('FPS', '24000/1001').split('/')); TB = Fraction(1, TS); o = av.open(sys.argv[2], 'w', options={'video_track_timescale': str(TS)}); st = None; base = 0; ex = None
for p in P:
    c = av.open(p); v = c.streams.video[0]
    if st is None: st = o.add_stream_from_template(v); ex = bytes(v.codec_context.extradata)
    assert bytes(v.codec_context.extradata) == ex, p
    k = [q for q in c.demux(v) if q.size]; assert k[0].is_keyframe, p; rank = {i: r for r, i in enumerate(sorted(range(len(k)), key=lambda i: k[i].pts))}
    for i, q in enumerate(k): q.time_base = TB; q.pts = (base + rank[i]) * ST; q.dts = (base + i - 2) * ST; q.duration = ST; assert q.pts >= q.dts, (p, i); q.stream = st; o.mux(q)
    base += len(k); c.close()
o.close(); print(len(P), 'pieces', base, 'frames')
