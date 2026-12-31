#!/bin/bash
# Renders the whole film in parallel parts, joins them and adds the sound.  ./master.sh [parts at a time]
# A part that is finished is kept; remove its .ok file to render it again. A part that is already being drawn elsewhere is waited for.
cd "$(dirname "$0")"; J=${1:-4}; D=../work/bte/parts2; O=../work/out/Dr_Azren_2026_Behind_the_Edit_v2.mp4; mkdir -p $D ../work/out
seq 0 120 3599 | xargs -P $J -I{} sh -c 'A={}; F=$(printf "'$D'/%05d.mp4" $A); while pgrep -f "range $F " > /dev/null; do sleep 3; W=1; done; [ -n "$W" ] && sleep 1; [ -s "$F.ok" ] || { python3 render.py range "$F" $A $((A+120)) > "$F.log" 2>&1 && grep -q DONE "$F.log" && echo done > "$F.ok"; }'
for A in $(seq 0 120 3599); do F=$(printf "$D/%05d.mp4" $A); [ -s "$F.ok" ] || { echo "part $A is not finished, see $F.log"; exit 1; }; done
ls $D/*.mp4 | sort | sed "s/.*\//file '/;s/$/'/" > $D/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/list.txt -i ../work/bte/mix_bte.wav -map 0:v -map 1:a -c:v copy -af atrim=end_sample=2879488 -c:a aac -b:a 320k -movflags +faststart $O          # whole sound packets, so the file is not longer than its 3600 pictures
ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration -of compact $O
