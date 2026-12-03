#!/bin/bash
# KLINIK NISSA - THE FINAL SHOWDOWN 2026: full build, from the shared album to the delivery files.
#   nissa/build.sh https://photos.app.goo.gl/XXXXXXXX
set -e
cd "$(dirname "$0")/.."
[ -n "$1" ] && python3 nissa/fetch_album.py "$1"       # originals + review proxies -> work/nissa
python3 nissa/timeline.py                              # sanity-check the edit decision list
python3 nissa/compose.py prep                          # cut + tone-map (HLG -> SDR) every shot
python3 nissa/music.py                                 # synthesise the original soundtrack
python3 nissa/track.py                                 # motion-track the fist for the "?" ring
node nissa/gfx/render.js                               # titles -> transparent PNG frames
nissa/render_parallel.sh                               # picture: footage + grade + transitions + titles
python3 nissa/compose.py mux                           # music + natural sound, -14 LUFS -> master
M=output/klinik_nissa_final_showdown_2026
CS="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -pix_fmt yuv420p -profile:v high -g 60"
# TikTok / Reels upload file (1080x1920, ~10 Mbit/s)
ffmpeg -v error -y -i ${M}_master.mp4 -c:v libx264 -preset slow -crf 19 -maxrate 12M -bufsize 24M -level 4.2 $CS \
  -c:a copy -movflags +faststart $M.mp4
# WhatsApp-friendly copy (720x1280)
ffmpeg -v error -y -i ${M}_master.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 22 -maxrate 4M \
  -bufsize 8M $CS -c:a aac -b:a 160k -movflags +faststart ${M}_whatsapp.mp4
ls -la output/
