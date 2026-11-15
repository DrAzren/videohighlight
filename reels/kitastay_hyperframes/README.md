# Kitastay Forest Heights reel (HyperFrames)

45 s, 1080x1920, 30 fps. "Baru sampai… dah rasa nak tambah semalam."

Rebuild (album clips downloaded to SRC as v01..v44.mp4, album order):

    python3 tools/build_base.py reels/kitastay_cuts.json SRC work/base.mp4
    python3 tools/make_homestay_music.py work/music.wav
    ffmpeg -i work/music.wav -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 48000 reels/kitastay_hyperframes/assets/music.wav
    ffmpeg -i work/base.mp4 -c:v libx264 -crf 14 -g 30 -pix_fmt yuv420p reels/kitastay_hyperframes/assets/base.mp4
    cd reels/kitastay_hyperframes && npx hyperframes@0.9.49 render -q delivery -o out.mp4

Brand and place text are composition variables (`brand`, `place`), e.g.
`--variables '{"brand":"Kitastay"}'`.

Fonts: Fraunces and Plus Jakarta Sans (SIL Open Font License, Google Fonts).
Music: original, synthesised by tools/make_homestay_music.py (no samples).
