#!/bin/sh
# render_all.sh SCENE WORK OUTDIR NFRAMES [scale] [blur] [workers] : separate browser processes (parallel tabs flicker), interleaved in blocks, resumable
S=$1 W=$2 O=$3 N=$4 SC=${5:-1} B=${6:-9} K=${7:-4}; mkdir -p $O; H=$(dirname $0)
for w in $(seq 0 $((K-1))); do
 ( for a in $(seq $((w*12)) $((K*12)) $((N-1))); do b=$((a+12)); [ $b -gt $N ] && b=$N; [ "$(for i in $(seq $a $((b-1))); do printf "$O/f_%05d.jpg\n" $i; done | xargs ls 2>/dev/null | wc -l)" = $((b-a)) ] || echo $a $b; done | while read a b; do node $H/render.mjs $S $W $O $a $b --scale $SC --blur $B --resume </dev/null; done ) &
done; wait
