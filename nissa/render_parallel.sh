#!/bin/bash
# Full-quality picture render in 4 parallel segments, joined without re-encoding.
set -e
cd "$(dirname "$0")/.."
W=work/nissa
B=(0 38.5 76 114 152)
for i in 0 1 2 3; do
  python3 nissa/compose.py render ${B[$i]} ${B[$((i+1))]} $W/seg_$i.mp4 > $W/seg_$i.log 2>&1 &
done
wait
for i in 0 1 2 3; do echo "file 'seg_$i.mp4'"; done > $W/segs.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/segs.txt -c copy $W/picture_full.mp4
rm -f $W/seg_?.mp4 $W/segs.txt
echo "wrote $W/picture_full.mp4"
