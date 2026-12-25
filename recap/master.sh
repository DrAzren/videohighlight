#!/bin/bash
# Joins the rendered segments with the mix and encodes the delivery master.
cd "$(dirname "$0")/../work" && ffmpeg -v error -y -f concat -safe 0 -i seg.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset fast -profile:v high -level 4.2 -b:v ${BR:-20M} -maxrate 30M -bufsize 40M -pix_fmt yuv420p -r 30 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t 113.6 "${1:-Dr_Azren_2026_A_Year_of_Impact.mp4}"
