#!/bin/sh
# sheet.sh SCENE WORK OUT.jpg "t,t,t" [cols] : quick half-res look at chosen output times
T=$(mktemp -d); SC=$(python3 -c "print(1/2)"); node $(dirname $0)/render.mjs $1 $2 $T 0 0 --scale .5 --draft --blur ${BLUR:-1} --at $4 && ffmpeg -y -v error -pattern_type glob -i "$T/*.jpg" -vf "$(sed "s|W:H|960:540|" ${FIN:-$(dirname $0)/finish_doodle.txt}),tile=${5:-3}x$(python3 -c "print(-(-len('$4'.split(','))//${5:-3}))"):padding=6" -frames:v 1 $3
