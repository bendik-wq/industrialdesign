#!/bin/bash
# Renders the premium liquid-glass elements (render_hologram.py) the reels need, then composites them.
# Usage: holo_pipeline.sh [reel-prefix]   e.g. "01" to finish just the top reel first
cd "$(dirname "$0")"
R=../out/josh_top_reels; A=$R/holo_assets
render() {  # text, subtext
  key=$(echo "$1" | tr -cd 'A-Za-z0-9'); d=$A/$key
  [ -f $d/0060.png ] && return
  /opt/bpyenv/bin/python render_hologram.py --text "$1" --subtext "$2" --out $d --frames 60 --width 656 --height 416 --samples 16 2>&1 | grep -E "validate|rror"
}
if [ "$1" = "01" ]; then
  render '$100M' 'Exit value'; render '$200M' 'Exit to private equity'; render 'ROLL-UP' 'Buy · integrate · exit'
  render '20 UNITS' 'One head office'; render 'OWNER' 'Comment below'
  ONLY=01 python3 holo_overlay.py $R $R/dramatic $A $R/holo; exit
fi
render 'OWNER' 'Comment below'; render '$100M' 'Exit value'; render '$200M' 'Exit to private equity'
render 'ROLL-UP' 'Buy · integrate · exit'; render '20 UNITS' 'One head office'; render '$3M' 'Deal size'
render '3C MODEL' 'Capabilities · Capital · Closing'; render '$150K' 'Cash out, year one'
render 'DSCR 1.5x' 'Free cash flow ÷ debt service'; render '8–15x' 'Exit multiple'; render '$85K' 'First client'
render '$300K' 'Vendor finance + rollover'; render '$500K' 'First acquisition'
render '$0 → $2M' 'In a few years'; render 'MONOPOLY' 'Buy the ones around you'
python3 holo_overlay.py $R $R/dramatic $A $R/holo
