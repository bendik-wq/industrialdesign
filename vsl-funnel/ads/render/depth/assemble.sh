#!/bin/sh
# assemble.sh FRAMES MIX.wav RAW_PATTERN RAW_START OUT.mp4 [w:h] : finish pass, then dissolve the last 14 frames into the untouched footage so the hand-off is exact
F=$1 A=$2 R=$3 RS=$4 O=$5 SZ=${6:-1920:1080}; H=$(dirname $0); N=$(ls $F/f_*.jpg | wc -l); D=$(python3 -c "print($N*1001/24000)"); X=$(python3 -c "print(($N-14)*1001/24000)")
ffmpeg -y -v error -framerate 24000/1001 -i "$F/f_%05d.jpg" -framerate 24000/1001 -start_number $RS -i "$R" -i "$A" -filter_complex \
 "[0:v]setsar=1,$(sed "s|W:H|$SZ|" ${FIN:-$H/finish_doodle.txt})[x];[1:v]scale=$SZ:in_range=pc:out_range=pc,setsar=1,format=yuv444p,trim=end_frame=14,setpts=PTS-STARTPTS+$X/TB,format=yuva444p,fade=in:st=$X:d=0.5:alpha=1[y];[x][y]overlay=eof_action=pass:format=yuv444,scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p[v]" \
 -map "[v]" -map 2:a -t $D -c:v libx264 -preset slow -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart "$O"
