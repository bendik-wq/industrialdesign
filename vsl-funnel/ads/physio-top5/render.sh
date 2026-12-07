#!/bin/bash
# Renders the 4 Top-5 physio videos (1080x1920, 30fps) and lays an original ambient bed under them.
cd "$(dirname "$0")/../remotion"
OUT=../out/physio_top5; mkdir -p $OUT
for k in williamstown melton melbourne australia; do
  npx remotion render src/index.ts TopFive $OUT/_${k}_silent.mp4 --props=../physio-top5/$k.json --concurrency=3 --crf=18 --log=error || exit 1
  D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT/_${k}_silent.mp4)
  python3 ../render/ambient.py $OUT/_${k}_bed.wav $D
  ffmpeg -y -v error -i $OUT/_${k}_silent.mp4 -i $OUT/_${k}_bed.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
    -af "volume=0.8,afade=t=out:st=$(python3 -c "print($D-2)"):d=2" -shortest -movflags +faststart $OUT/top5_physio_${k}_2026.mp4
  rm -f $OUT/_${k}_silent.mp4 $OUT/_${k}_bed.wav; echo "done $k"
done
