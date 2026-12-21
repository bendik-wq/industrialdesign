#!/bin/sh
# hi.sh SPEC.json : 4K colour frames for the solid parts of the speaker (the matte stays 1080p). Same numbering as prep.py frames.
python3 - "$1" <<'P'
import json,subprocess,sys
S=json.load(open(sys.argv[1]));F=24000/1001;h=S.get('handles',12)
ps=[subprocess.Popen(f'ffmpeg -y -v error -ss {c["in"]-h/F:.4f} -i "{S["src"]}" -frames:v {round((c["out"]-c["in"])*F)+2*h} -q:v 2 -start_number 0 {S["work"]}/{n}/hi_%04d.jpg',shell=True) for n,c in S['clips'].items() if n not in S.get('voice_only',[])]
[p.wait() for p in ps]
P
