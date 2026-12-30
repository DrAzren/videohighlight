#!/bin/bash
# Renders the whole film in parallel parts, joins them and adds the sound.  ./master.sh [parts at a time]
cd "$(dirname "$0")"; J=${1:-4}; D=../work/bte/parts; mkdir -p $D ../work/out
seq 0 240 4253 | xargs -P $J -I{} sh -c 'A={}; Z=$((A+240)); [ $Z -gt 4254 ] && Z=4254; F=$(printf "'$D'/%05d.mp4" $A); [ -s "$F.ok" ] || { python3 render.py range "$F" $A $Z > "$F.log" 2>&1 && touch "$F.ok" && echo done > "$F.ok"; }'
for A in $(seq 0 240 4253); do F=$(printf "$D/%05d.mp4" $A); [ -s "$F.ok" ] || { echo "part $A is not finished, see $F.log"; exit 1; }; done
ls $D/*.mp4 | sort | sed "s/.*\//file '/;s/$/'/" > $D/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/list.txt -i ../work/bte/mix_bte.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart ../work/out/Dr_Azren_2026_Behind_the_Edit.mp4
ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration -of compact ../work/out/Dr_Azren_2026_Behind_the_Edit.mp4
