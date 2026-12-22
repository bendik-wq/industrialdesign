#!/bin/sh
# animatic.sh SCENE WORK OUTDIR NFRAMES MIX.wav OUT.mp4 : whole film at half size, no blur. Judge story, rhythm and stillness here, before the long render.
H=$(dirname $0); rm -rf "$3"; sh $H/render_all.sh $1 $2 $3 $4 .5 1 4 >/dev/null; N=$(ls $3 | wc -l); [ "$N" = "$4" ] || echo "only $N of $4 frames"
ffmpeg -y -v error -framerate 24000/1001 -i "$3/f_%05d.jpg" -i "$5" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -shortest "$6" && python3 $H/../film/measure.py "$6" "${6%.mp4}.json"
