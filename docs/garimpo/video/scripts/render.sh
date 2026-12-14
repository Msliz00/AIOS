#!/bin/bash
# render.sh <dir com video.html, timing.json, mix-norm.wav> <out.mp4>
A=/tmp/claude-0/-home-user-AIOS/128eee2b-1115-5272-9904-0ef1480ad4f9/scratchpad; D=$1; OUT=$2
mkdir -p $D/fr && rm -f $D/fr/*
F=$(python3 -I -c "import json;t=json.load(open('$D/timing.json'))['scenes'];print(round((t['hook']+t['intro']+sum(t['p'])+t['grupo']+t.get('sz',0)+t['cta'])*30))")
pids=()
for w in 0 1 2 3; do
  list=$(python3 -I -c "print(','.join(str(i) for i in range($F) if i%4==$w))")
  node $A/scripts/frames.js $D/video.html $D/fr 30 "$list" > $D/w$w.log 2>&1 &
  pids+=($!)
done
wait "${pids[@]}"
cat $D/w*.log; ls $D/fr | wc -l
ffmpeg -y -loglevel error -framerate 30 -i $D/fr/f%04d.jpg -i $D/mix-norm.wav -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart $OUT && ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT && echo DONE
