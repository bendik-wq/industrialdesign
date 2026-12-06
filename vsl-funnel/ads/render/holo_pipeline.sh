#!/bin/bash
# Waits for the base renders, renders any extra holo elements the transcripts call for, then composites.
cd "$(dirname "$0")"
R=../out/josh_top_reels; A=$R/holo_assets
busy() { pgrep -f "[b]lender_holo.py" >/dev/null || pgrep -f "[d]ramatic_reels.py" >/dev/null || pgrep -f "[w]hisper" >/dev/null; }
while busy || [ "$(grep -c done $R/words.json.log)" -lt 10 ]; do sleep 30; done
for T in '$100M' '$200M' 'OWNER' '3C MODEL' '20 UNITS' 'ROLL-UP' '$3M' '$150K' 'DSCR 1.5x' '8-15x' '$85K'; do
  key=$(echo "$T" | tr -cd 'A-Za-z0-9'); d=$A/$key
  [ -f $d/0060.png ] && continue
  case "$key" in 100M|200M|OWNER|3CMODEL) ;; *) python3 holo_needed.py "$key" || continue ;; esac
  /opt/bpyenv/bin/python blender_holo.py "$T" $d 60 760 24 2>&1 | grep -E "rendered|rror"
done
python3 holo_overlay.py $R $R/dramatic $A $R/holo
